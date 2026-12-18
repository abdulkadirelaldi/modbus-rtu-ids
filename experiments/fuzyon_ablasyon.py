"""Dört-kanıt füzyonu + ablasyon: her kanıt çıkarılınca başarı ne kadar düşüyor?

Füzyon (erken füzyon): her çerçeve 16 öznitelik taşır (model/kanit.py KANITLAR),
aynı CNN-BiGRU-dikkat modeli hepsini birlikte görür. Ablasyon: bir kanıtın
sütunları sıfırlanır (ölçek sonrası -> bilgi yok) ve model SIFIRDAN eğitilir.

Gece bazlı ayrım korunur: G1+G2 eğitim, G3 test (görülmemiş gece).
İki test:
    aynı cihaz : G3, saldırgan eğitimdekiyle aynı cihaz (Pi 4)
    yeni cihaz : G3, saldırgan eğitimde HİÇ görülmemiş bir cihaz (cihaz-bağımsızlık)
Her yapı birkaç seed ile tekrarlanır; tablo ortalama ± std verir.

    # yapıları paralel koştur (her biri kendi json'unu yazar):
    python -m experiments.fuzyon_ablasyon --yapi tam --tohum 0 1 2
    # hepsi bitince tablo + grafik:
    python -m experiments.fuzyon_ablasyon --rapor
"""
from __future__ import annotations

import os
os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
os.environ.setdefault("OMP_NUM_THREADS", "1")

import argparse  # noqa: E402
import json  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import torch  # noqa: E402
import torch.nn as nn  # noqa: E402
from sklearn.metrics import f1_score  # noqa: E402

from model.agir import SaldiriTespit  # noqa: E402
from model.kanit import KANITLAR, TOPLAM_OZELLIK, sentetik_kanit  # noqa: E402
from model.ozellik import (PENCERE, SINIF_INDEKS, SINIFLAR, _pencere_etiketi,  # noqa: E402
                           csv_oku, satir_ozellikleri)

K1, K2, K3, K4 = (KANITLAR[k] for k in KANITLAR)
YAPILAR: dict[str, tuple[str, list[int]]] = {
    # anahtar: (tablodaki ad, sıfırlanan sütunlar)
    "tam":       ("Tam füzyon (K1+K2+K3+K4)", []),
    "eksi_k1":   ("− K1 içerik", K1),
    "eksi_k2":   ("− K2 zamanlama", K2),
    "eksi_k3":   ("− K3 süreç fiziği", K3),
    "eksi_k4":   ("− K4 elektriksel", K4),
    "protokol":  ("Yalnız protokol (K1+K2)", K3 + K4),
    # önerilen model (K1+K2+K3) üzerinden ablasyon:
    "k2_k3":     ("K2+K3 (öneriden − K1)", K1 + K4),
    "k1_k3":     ("K1+K3 (öneriden − K2)", K2 + K4),
    # panelde çalışan model: yalnız hattan çözülen 12 öznitelik (kablosuz ve göz yok)
    "hat12":     ("CNN–BiGRU, hat öznitelikleri (12)", K4 + [14, 15]),
}
SAHTE_CEVAP = [SINIF_INDEKS[s] for s in ("C4", "S2", "S4", "S5", "S6", "S7")]
CIKTI = Path("docs/model/ablasyon")      # main() göz kipine göre alt klasör seçer
GOZ_KIP = "tutarlilik"
EGITIM_CIHAZ = "pi4"     # "rastgele": eğitimde saldırgan izi her oturumda farklı


def _pencereler(satirlar, X, adim):
    et = [s.get("etiket", "normal") for s in satirlar]
    pX, py = [], []
    for b in range(0, len(satirlar) - PENCERE + 1, adim):
        pX.append(X[b:b + PENCERE])
        py.append(_pencere_etiketi(et[b:b + PENCERE]))
    return np.stack(pX).astype(np.float32), np.array(py, dtype=np.int64)


def gece(yol: Path, adim: int, tohum: int, saldirgan: str = "pi4"):
    s = csv_oku(yol)
    if "verici" not in s[0]:
        raise SystemExit(f"{yol}: 'verici' sütunu yok -> veriyi yeniden üret/etiketle")
    X = np.concatenate([satir_ozellikleri(s), sentetik_kanit(s, tohum, saldirgan, GOZ_KIP)],
                       axis=1)
    return _pencereler(s, X, adim)


def veri(kok: Path):
    tr = [gece(kok / "G1.csv", 8, 101, EGITIM_CIHAZ), gece(kok / "G2.csv", 8, 202, EGITIM_CIHAZ)]
    Xtr = np.concatenate([a for a, _ in tr]); ytr = np.concatenate([b for _, b in tr])
    Xte, yte = gece(kok / "G3.csv", 16, 303, "pi4")
    Xyc, yyc = gece(kok / "G3.csv", 16, 303, "yeni_cihaz")
    duz = Xtr.reshape(-1, TOPLAM_OZELLIK)
    ort, std = duz.mean(0), duz.std(0) + 1e-6
    f = lambda A: ((A - ort) / std).astype(np.float32)
    return f(Xtr), ytr, f(Xte), yte, f(Xyc), yyc


def egit_degerlendir(d, maske: list[int], tohum: int, devir: int):
    torch.manual_seed(tohum); np.random.seed(tohum)
    Xtr, ytr, Xte, yte, Xyc, yyc = (a.copy() for a in d)
    for A in (Xtr, Xte, Xyc):
        A[:, :, maske] = 0.0

    r = np.random.RandomState(tohum)
    idx = r.permutation(len(Xtr)); kes = int(len(idx) * 0.8)
    Xv, yv = Xtr[idx[kes:]], ytr[idx[kes:]]
    Xt, yt = Xtr[idx[:kes]], ytr[idx[:kes]]
    say = np.bincount(yt, minlength=len(SINIFLAR)).astype(np.float64)
    agirlik = torch.tensor(say.sum() / (len(SINIFLAR) * np.maximum(say, 1)), dtype=torch.float32)

    m = SaldiriTespit(ozellik=TOPLAM_OZELLIK)
    opt = torch.optim.Adam(m.parameters(), lr=2e-3, weight_decay=1e-4)
    kf = nn.CrossEntropyLoss(weight=agirlik)

    def tahmin(X):
        m.eval(); out = []
        with torch.no_grad():
            for b in range(0, len(X), 512):
                out.append(m(torch.tensor(X[b:b + 512])).argmax(1).numpy())
        return np.concatenate(out)

    en_iyi, en_iyi_f1 = None, -1.0
    for _ in range(devir):
        m.train()
        p = np.random.permutation(len(Xt))
        for b in range(0, len(p), 64):
            j = p[b:b + 64]
            opt.zero_grad()
            kf(m(torch.tensor(Xt[j])), torch.tensor(yt[j])).backward()
            opt.step()
        vf = f1_score(yv, tahmin(Xv), average="macro", zero_division=0)
        if vf > en_iyi_f1:
            en_iyi_f1, en_iyi = vf, {k: v.clone() for k, v in m.state_dict().items()}
    m.load_state_dict(en_iyi)

    def olc(X, y):
        t = tahmin(X)
        return {
            "ikili_f1": float(f1_score(y != 0, t != 0, zero_division=0)),
            "makro_f1": float(f1_score(y, t, average="macro", zero_division=0)),
            "sahte_cevap_f1": float(f1_score(y, t, labels=SAHTE_CEVAP, average="macro",
                                             zero_division=0)),
            "yanlis_alarm": float((t[y == 0] != 0).mean()) if (y == 0).any() else 0.0,
        }
    return {"ayni_cihaz": olc(Xte, yte), "yeni_cihaz": olc(Xyc, yyc)}


def kos(yapi: str, tohumlar: list[int], devir: int, kok: Path):
    ad, maske = YAPILAR[yapi]
    d = veri(kok)
    print(f"[{yapi}] egitim {d[0].shape} test {d[2].shape}", flush=True)
    sonuc = []
    for t in tohumlar:
        t0 = time.time()
        r = egit_degerlendir(d, maske, t, devir)
        r["tohum"] = t
        sonuc.append(r)
        print(f"[{yapi}] tohum {t}: {json.dumps(r)}  ({time.time()-t0:.0f} s)", flush=True)
    CIKTI.mkdir(parents=True, exist_ok=True)
    (CIKTI / f"{yapi}.json").write_text(json.dumps({"yapi": yapi, "ad": ad, "maske": maske,
                                                    "sonuc": sonuc}, indent=1))


METRIK = [("ikili_f1", "İkili F1"), ("makro_f1", "Makro-F1 (15 sınıf)"),
          ("sahte_cevap_f1", "Sahte-cevap ailesi F1"), ("yanlis_alarm", "Yanlış alarm")]


def rapor():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    kayit = {k: json.loads((CIKTI / f"{k}.json").read_text())
             for k in YAPILAR if (CIKTI / f"{k}.json").exists()}
    if "tam" not in kayit:
        raise SystemExit("önce 'tam' yapısı koşmalı")

    def ozet(k, test, met):
        v = np.array([r[test][met] for r in kayit[k]["sonuc"]])
        return v.mean(), v.std()

    satir = [f"# Dört-kanıt ablasyonu — göz: {GOZ_KIP}, eğitim cihazı: {EGITIM_CIHAZ} — "
             "SENTETİK veri (sanal hat)", "",
             "Gece bazlı ayrım: G1+G2 eğitim, G3 test. Elektriksel (K4) ve kablosuz (K3'ün "
             "bir kısmı) kanıtlar model/kanit.py'deki açık varsayımlarla simüle edildi; "
             "gerçek donanım sonuçları ayrı tabloda verilecek.",
             f"Tekrar: {len(kayit['tam']['sonuc'])} seed, ortalama ± std. "
             "Δ = tam füzyona göre Makro-F1 farkı.", ""]
    for test, baslik in (("ayni_cihaz", "Test A — aynı saldırgan cihaz (G3)"),
                         ("yeni_cihaz", "Test B — eğitimde görülmemiş saldırgan cihaz (G3)")):
        satir += [f"## {baslik}", "",
                  "| Yapı | " + " | ".join(b for _, b in METRIK) + " | Δ Makro-F1 |",
                  "|---|" + "---|" * (len(METRIK) + 1)]
        tam_mf1 = ozet("tam", test, "makro_f1")[0]
        for k in kayit:
            hucre = [f"{m:.3f} ± {s:.3f}" for m, s in (ozet(k, test, met) for met, _ in METRIK)]
            dlt = ozet(k, test, "makro_f1")[0] - tam_mf1
            satir.append(f"| {kayit[k]['ad']} | " + " | ".join(hucre)
                         + f" | {'—' if k == 'tam' else f'{dlt:+.3f}'} |")
        satir.append("")
    (CIKTI / "ablasyon.md").write_text("\n".join(satir), encoding="utf-8")
    print("\n".join(satir))

    # grafik: Makro-F1 ve yanlış alarm, iki test yan yana
    fig, eks = plt.subplots(1, 2, figsize=(11, 4.2), sharey=True)
    adlar = [kayit[k]["ad"] for k in kayit]
    y = np.arange(len(adlar))
    for ax, (test, bas) in zip(eks, (("ayni_cihaz", "Aynı saldırgan cihaz"),
                                     ("yeni_cihaz", "Görülmemiş saldırgan cihaz"))):
        for j, (met, renk, et) in enumerate((("makro_f1", "#1f4e79", "Makro-F1 (15 sınıf)"),
                                            ("yanlis_alarm", "#c0392b", "Yanlış alarm oranı (düşük iyi)"))):
            m = [ozet(k, test, met) for k in kayit]
            ax.barh(y + (j - 0.5) * 0.38, [a for a, _ in m], 0.38, xerr=[b for _, b in m],
                    color=renk, label=et, capsize=2)
        ax.set_title(bas); ax.set_xlim(0, 1); ax.grid(axis="x", alpha=.3)
    eks[0].set_yticks(y); eks[0].set_yticklabels(adlar); eks[0].invert_yaxis()
    eks[1].legend(loc="lower right", fontsize=8)
    fig.suptitle(f"Dört-kanıt ablasyonu — göz: {GOZ_KIP}, eğitim cihazı: {EGITIM_CIHAZ} "
                 "(sentetik, G3 test, ort. ± std)", fontsize=10)
    fig.tight_layout()
    fig.savefig(CIKTI / "ablasyon.png", dpi=160)
    print("->", CIKTI / "ablasyon.png")


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--yapi", choices=list(YAPILAR))
    a.add_argument("--tohum", type=int, nargs="+", default=[0, 1, 2])
    a.add_argument("--devir", type=int, default=25)
    a.add_argument("--veri", type=Path, default=Path("data/labeled"))
    a.add_argument("--rapor", action="store_true")
    a.add_argument("--goz", choices=["tutarlilik", "ham"], default="tutarlilik",
                   help="elektriksel kanıt: iddia edilen göndericiyle tutarlılık ya da ham iz")
    a.add_argument("--egitim-cihaz", choices=["pi4", "rastgele"], default="pi4",
                   help="eğitimde saldırgan izi: tek cihaz (Pi 4) ya da her oturumda rastgele")
    p = a.parse_args()
    global CIKTI, GOZ_KIP, EGITIM_CIHAZ
    GOZ_KIP = p.goz
    EGITIM_CIHAZ = p.egitim_cihaz
    CIKTI = CIKTI / (p.goz + ("_rastgele" if p.egitim_cihaz == "rastgele" else ""))
    if p.rapor:
        rapor()
    elif p.yapi:
        kos(p.yapi, p.tohum, p.devir, p.veri)
    else:
        a.error("--yapi ya da --rapor")


if __name__ == "__main__":
    main()
