"""Model eğitimi + değerlendirme.

    python -m model.egit --devir 40

Çıktı: models/model.pt (ağırlıklar), models/olcek.npz (ortalama/std/sınıflar).
Metni: Macro-F1, sınıf bazlı duyarlılık, karışıklık matrisi, yanlış alarm oranı.
G3 (test) eğitimde görülmez.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
from sklearn.metrics import confusion_matrix, f1_score

from model.agir import SaldiriTespit, parametre_say
from model.ozellik import SINIFLAR
from model.veri import hazirla


def _toplu(X, y, boy, karistir, aygit):
    idx = np.arange(len(X))
    if karistir:
        np.random.shuffle(idx)
    for b in range(0, len(idx), boy):
        j = idx[b:b + boy]
        yield (torch.tensor(X[j], device=aygit),
               torch.tensor(y[j], device=aygit))


def degerlendir(model, X, y, aygit):
    model.eval()
    tahmin = []
    with torch.no_grad():
        for xb, _ in _toplu(X, y, 256, False, aygit):
            tahmin.append(model(xb).argmax(1).cpu().numpy())
    return np.concatenate(tahmin) if tahmin else np.zeros(0, int)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--veri", type=Path, default=Path("data/labeled"))
    a.add_argument("--devir", type=int, default=40)
    a.add_argument("--boy", type=int, default=64)
    a.add_argument("--lr", type=float, default=2e-3)
    a.add_argument("--cikti", type=Path, default=Path("models"))
    a.add_argument("--tohum", type=int, default=0)
    p = a.parse_args()

    torch.manual_seed(p.tohum)
    np.random.seed(p.tohum)
    aygit = "cuda" if torch.cuda.is_available() else "cpu"

    d = hazirla([p.veri / "G1.csv", p.veri / "G2.csv"], [p.veri / "G3.csv"],
                tohum=p.tohum)
    print(f"egitim {d['Xtr'].shape} | dogrulama {d['Xval'].shape} | test {d['Xte'].shape}")

    model = SaldiriTespit().to(aygit)
    print("parametre:", parametre_say(model))
    opt = torch.optim.Adam(model.parameters(), lr=p.lr, weight_decay=1e-4)
    agirlik = torch.tensor(d["agirlik"], device=aygit)
    kayip_f = nn.CrossEntropyLoss(weight=agirlik)

    en_iyi_f1, en_iyi = -1.0, None
    for devir in range(1, p.devir + 1):
        model.train()
        toplam = 0.0
        for xb, yb in _toplu(d["Xtr"], d["ytr"], p.boy, True, aygit):
            opt.zero_grad()
            kayip = kayip_f(model(xb), yb)
            kayip.backward()
            opt.step()
            toplam += float(kayip.detach()) * len(xb)
        vt = degerlendir(model, d["Xval"], d["yval"], aygit)
        vf1 = f1_score(d["yval"], vt, average="macro", zero_division=0)
        if devir % 5 == 0 or devir == 1:
            print(f"devir {devir:3d} | kayip {toplam/len(d['Xtr']):.4f} | dogrulama macroF1 {vf1:.3f}")
        if vf1 > en_iyi_f1:
            en_iyi_f1 = vf1
            en_iyi = {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}

    model.load_state_dict(en_iyi)
    print(f"\nen iyi dogrulama macroF1: {en_iyi_f1:.3f}")

    # ---- Test (G3, görülmemiş gece) ----
    tt = degerlendir(model, d["Xte"], d["yte"], aygit)
    yte = d["yte"]
    mf1 = f1_score(yte, tt, average="macro", zero_division=0)
    print(f"\n=== TEST (G3) === Macro-F1: {mf1:.3f}")

    km = confusion_matrix(yte, tt, labels=range(len(SINIFLAR)))
    print("\nKarisiklik matrisi (satir=gercek, sutun=tahmin):")
    print("        " + " ".join(f"{s:>6}" for s in SINIFLAR))
    for i, s in enumerate(SINIFLAR):
        print(f"{s:>7} " + " ".join(f"{km[i, j]:6d}" for j in range(len(SINIFLAR))))

    print("\nSinif bazli duyarlilik (recall):")
    for i, s in enumerate(SINIFLAR):
        tp = km[i, i]; top = km[i].sum()
        if top:
            print(f"  {s:>7}: {tp/top:.3f}  ({tp}/{top})")

    # Yanlış alarm: normal pencereyi saldırı sanma oranı
    normal = yte == 0
    if normal.sum():
        ya = (tt[normal] != 0).mean()
        print(f"\nYanlis alarm orani (normal->saldiri): {ya:.3f}")
    # Tespit: saldırı penceresini yakalama (saldırı olarak işaretleme)
    saldiri = yte != 0
    if saldiri.sum():
        yakala = (tt[saldiri] != 0).mean()
        print(f"Saldiri yakalama orani (ikili): {yakala:.3f}")

    p.cikti.mkdir(parents=True, exist_ok=True)
    torch.save(model.state_dict(), p.cikti / "model.pt")
    np.savez(p.cikti / "olcek.npz", ort=d["ort"], std=d["std"],
             siniflar=np.array(SINIFLAR))
    print(f"\nkaydedildi -> {p.cikti/'model.pt'} , {p.cikti/'olcek.npz'}")


if __name__ == "__main__":
    main()
