"""6G deneyi 1 — Federated (dağıtık) öğrenme.

İki tesis, ham trafiğini paylaşmadan ortak bir saldırı tespit modeli eğitir (FedAvg):
her tesis yerelde eğitir, yalnız model ağırlıkları sunucuda ortalanır. Bu, 6G'de öne
çıkan "ağın ucunda işbirlikli / gizlilik-korumalı öğrenme" fikrinin somut sınamasıdır.

Soru: Ham veriyi merkeze göndermeden, merkezî eğitimin başarısına ne kadar yaklaşırız?

G3 (görülmemiş gece) üzerinde dört senaryo karşılaştırılır:
    merkezi : iki tesisin verisi tek yerde (gizlilik yok — üst sınır referansı)
    yerel-A : yalnız Tesis A kendi verisiyle
    yerel-B : yalnız Tesis B kendi verisiyle
    federe  : FedAvg — ham veri paylaşılmaz

    python -m experiments.federated --tur 15
"""
from __future__ import annotations

# torch + matplotlib aynı süreçte OpenMP çakışması yapabiliyor -> importlardan ÖNCE.
import os
os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
os.environ.setdefault("OMP_NUM_THREADS", "1")

import argparse  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import torch  # noqa: E402
import torch.nn as nn  # noqa: E402
from sklearn.metrics import f1_score  # noqa: E402

from model.agir import SaldiriTespit  # noqa: E402
from model.ozellik import OZELLIK_SAYISI, SINIFLAR, csv_oku, pencereler  # noqa: E402

AYGIT = "cpu"


def _pencere(yol: Path, adim: int):
    X, y = pencereler(csv_oku(yol), adim=adim)
    return X, y


def _olcekleyici(bloklar: list[np.ndarray]):
    """Federe istatistik: her tesisin ortalama/varyansını sayıyla birleştirir.
    Yalnız istatistik paylaşılır, ham veri değil."""
    n = sum(len(b) for b in bloklar)
    duzler = [b.reshape(-1, OZELLIK_SAYISI) for b in bloklar]
    ort = sum(len(d) * d.mean(0) for d in duzler) / sum(len(d) for d in duzler)
    var = sum(len(d) * (d.var(0) + d.mean(0) ** 2) for d in duzler) / sum(len(d) for d in duzler) - ort ** 2
    std = np.sqrt(np.maximum(var, 1e-12)) + 1e-6
    return ort.astype(np.float32), std.astype(np.float32), n


def _agirlik(y: np.ndarray) -> torch.Tensor:
    say = np.bincount(y, minlength=len(SINIFLAR)).astype(np.float64)
    ag = (say.sum() / (len(SINIFLAR) * np.maximum(say, 1))).astype(np.float32)
    return torch.tensor(ag, device=AYGIT)


def _toplu(X, y, boy, karistir):
    idx = np.arange(len(X))
    if karistir:
        np.random.shuffle(idx)
    for b in range(0, len(idx), boy):
        j = idx[b:b + boy]
        yield torch.tensor(X[j], device=AYGIT), torch.tensor(y[j], device=AYGIT)


def _devir_egit(model, X, y, agirlik, opt, boy):
    model.train()
    kayip_f = nn.CrossEntropyLoss(weight=agirlik)
    for xb, yb in _toplu(X, y, boy, True):
        opt.zero_grad()
        kayip_f(model(xb), yb).backward()
        opt.step()


def egit_tam(X, y, devir=30, lr=2e-3, boy=64):
    """Sıfırdan tam eğitim (merkezi ve yerel-tek senaryoları için)."""
    model = SaldiriTespit().to(AYGIT)
    opt = torch.optim.Adam(model.parameters(), lr=lr, weight_decay=1e-4)
    ag = _agirlik(y)
    for _ in range(devir):
        _devir_egit(model, X, y, ag, opt, boy)
    return model


def _fed_ortala(durumlar, sayilar):
    """Ağırlıklı FedAvg: her parametreyi örnek sayısına göre ortala."""
    toplam = sum(sayilar)
    cikti = {}
    for anahtar in durumlar[0]:
        if durumlar[0][anahtar].is_floating_point():
            yig = sum(n * d[anahtar] for n, d in zip(sayilar, durumlar)) / toplam
            cikti[anahtar] = yig
        else:                                  # num_batches_tracked gibi tam sayılar
            cikti[anahtar] = durumlar[0][anahtar].clone()
    return cikti


def fedavg(tesisler, tur=15, yerel_devir=2, lr=2e-3, boy=64):
    """tesisler: [(X, y), ...]. Ham veri paylaşılmaz; yalnız ağırlıklar ortalanır."""
    global_model = SaldiriTespit().to(AYGIT)
    for _ in range(tur):
        durumlar, sayilar = [], []
        for X, y in tesisler:
            yerel = SaldiriTespit().to(AYGIT)
            yerel.load_state_dict(global_model.state_dict())
            opt = torch.optim.Adam(yerel.parameters(), lr=lr, weight_decay=1e-4)
            ag = _agirlik(y)
            for _ in range(yerel_devir):
                _devir_egit(yerel, X, y, ag, opt, boy)
            durumlar.append({k: v.detach().clone() for k, v in yerel.state_dict().items()})
            sayilar.append(len(X))
        global_model.load_state_dict(_fed_ortala(durumlar, sayilar))
    return global_model


def makro_f1(model, X, y) -> float:
    model.eval()
    tah = []
    with torch.no_grad():
        for xb, _ in _toplu(X, y, 256, False):
            tah.append(model(xb).argmax(1).cpu().numpy())
    th = np.concatenate(tah) if tah else np.zeros(0, int)
    return f1_score(y, th, average="macro", zero_division=0)


def grafik(sonuc: dict, yol: Path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ad = {"merkezi": "Merkezî\n(gizlilik yok)", "federe": "Federe\n(FedAvg)",
          "yerel-A": "Yerel A\n(tek tesis)", "yerel-B": "Yerel B\n(tek tesis)"}
    sira = ["merkezi", "federe", "yerel-A", "yerel-B"]
    renk = ["#0b4a72", "#23804a", "#9aa7b2", "#9aa7b2"]
    fig, ax = plt.subplots(figsize=(6.2, 3.6))
    cub = ax.bar([ad[s] for s in sira], [sonuc[s] for s in sira], color=renk)
    ax.set_ylabel("Makro-F1 (G3, görülmemiş)")
    ax.set_ylim(0, 1)
    ax.set_title("Federated öğrenme: ham veri paylaşmadan ortak model")
    for c, s in zip(cub, sira):
        ax.text(c.get_x() + c.get_width() / 2, c.get_height() + 0.02,
                f"{sonuc[s]:.3f}", ha="center", fontsize=9)
    fig.tight_layout()
    yol.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(yol, dpi=140)
    print(f"grafik -> {yol}")


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--veri", type=Path, default=Path("data/labeled"))
    a.add_argument("--tur", type=int, default=15, help="FedAvg tur sayısı")
    a.add_argument("--devir", type=int, default=30, help="merkezi/yerel tam eğitim deviri")
    a.add_argument("--tohum", type=int, default=0)
    a.add_argument("--grafik", type=Path, default=Path("docs/model/federated.png"))
    p = a.parse_args()

    torch.manual_seed(p.tohum)
    np.random.seed(p.tohum)

    # Tesis A = G1, Tesis B = G2 (iki ayrı saha). Test = G3 (ikisi de görmez).
    XA, yA = _pencere(p.veri / "G1.csv", adim=8)
    XB, yB = _pencere(p.veri / "G2.csv", adim=8)
    Xte, yte = _pencere(p.veri / "G3.csv", adim=16)
    print(f"Tesis A {XA.shape} | Tesis B {XB.shape} | Test {Xte.shape}")

    # Ortak ölçekleyici: federe istatistik (ham veri değil, ortalama/std paylaşılır).
    ort, std, _ = _olcekleyici([XA, XB])
    olc = lambda X: ((X - ort) / std).astype(np.float32)
    XAs, XBs, Xtes = olc(XA), olc(XB), olc(Xte)

    sonuc = {}
    print("\n[merkezi] iki tesis verisi birlikte...")
    m = egit_tam(np.concatenate([XAs, XBs]), np.concatenate([yA, yB]), devir=p.devir)
    sonuc["merkezi"] = makro_f1(m, Xtes, yte)

    print("[yerel-A] yalnız Tesis A...")
    sonuc["yerel-A"] = makro_f1(egit_tam(XAs, yA, devir=p.devir), Xtes, yte)
    print("[yerel-B] yalnız Tesis B...")
    sonuc["yerel-B"] = makro_f1(egit_tam(XBs, yB, devir=p.devir), Xtes, yte)

    print(f"[federe] FedAvg {p.tur} tur, ham veri paylaşılmadan...")
    gm = fedavg([(XAs, yA), (XBs, yB)], tur=p.tur)
    sonuc["federe"] = makro_f1(gm, Xtes, yte)

    print("\n=== SONUÇ (G3 Makro-F1) ===")
    for k in ("merkezi", "federe", "yerel-A", "yerel-B"):
        print(f"  {k:8s}: {sonuc[k]:.3f}")
    fark = sonuc["federe"] - sonuc["merkezi"]          # + = federe daha iyi
    print(f"\nFedere, merkezîye göre {fark:+.3f} fark; ham veri HİÇ paylaşılmadı.")
    grafik(sonuc, p.grafik)
    import json
    j = Path("docs/model/sonuclar/federe") / f"tohum_{p.tohum}.json"
    j.parent.mkdir(parents=True, exist_ok=True)
    j.write_text(json.dumps({"tohum": p.tohum, **sonuc}, indent=1))


if __name__ == "__main__":
    main()
