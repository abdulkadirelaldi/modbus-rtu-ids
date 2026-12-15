"""Veri hazırlama: gece CSV'lerini modele hazır tensörlere çevirir.

Gece bazlı ayrım (sızıntısız): G1+G2 eğitim, G3 test. Model test gecesini
EĞİTİMDE GÖRMEZ -> gerçekçi başarı. Ölçekleyici (ortalama/std) yalnız eğitimden
hesaplanır, hepsine uygulanır; Pi tarafında aynı değerler kullanılır.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np

from model.ozellik import OZELLIK_SAYISI, SINIFLAR, csv_oku, pencereler


def _geceler(yollar: list[Path], adim: int) -> tuple[np.ndarray, np.ndarray]:
    Xs, ys = [], []
    for y in yollar:
        X, et = pencereler(csv_oku(y), adim=adim)
        if len(X):
            Xs.append(X); ys.append(et)
    if not Xs:
        raise SystemExit(f"veri yok: {yollar}")
    return np.concatenate(Xs), np.concatenate(ys)


def hazirla(egitim: list[Path], test: list[Path],
            adim_egitim=8, adim_test=16, dogrulama_pay=0.2, tohum=0):
    """Eğitim/doğrulama/test dizilerini, ölçekleyiciyi ve sınıf ağırlığını döndürür."""
    Xtr, ytr = _geceler(egitim, adim_egitim)
    Xte, yte = _geceler(test, adim_test)

    # Ölçekleyici: eğitim çerçevelerinin ortalama/std'si (özellik başına).
    duz = Xtr.reshape(-1, OZELLIK_SAYISI)
    ort = duz.mean(0)
    std = duz.std(0) + 1e-6
    olcekle = lambda X: (X - ort) / std
    Xtr, Xte = olcekle(Xtr), olcekle(Xte)

    # Eğitimden doğrulama ayır (karıştırarak).
    r = np.random.RandomState(tohum)
    idx = r.permutation(len(Xtr))
    kes = int(len(idx) * (1 - dogrulama_pay))
    e, d = idx[:kes], idx[kes:]
    Xval, yval = Xtr[d], ytr[d]
    Xtr, ytr = Xtr[e], ytr[e]

    # Sınıf ağırlığı: normal baskın -> seyrek saldırıları daha çok ağırlıkla.
    say = np.bincount(ytr, minlength=len(SINIFLAR)).astype(np.float64)
    agirlik = (say.sum() / (len(SINIFLAR) * np.maximum(say, 1))).astype(np.float32)

    return {
        "Xtr": Xtr, "ytr": ytr, "Xval": Xval, "yval": yval,
        "Xte": Xte, "yte": yte,
        "ort": ort.astype(np.float32), "std": std.astype(np.float32),
        "agirlik": agirlik, "say_egitim": say,
    }


if __name__ == "__main__":
    kok = Path("data/labeled")
    d = hazirla([kok / "G1.csv", kok / "G2.csv"], [kok / "G3.csv"])
    print("egitim:", d["Xtr"].shape, "dogrulama:", d["Xval"].shape, "test:", d["Xte"].shape)
    for ad in ("ytr", "yval", "yte"):
        say = np.bincount(d[ad], minlength=len(SINIFLAR))
        print(ad, {SINIFLAR[i]: int(say[i]) for i in range(len(SINIFLAR))})
    print("sinif agirlik:", dict(zip(SINIFLAR, d["agirlik"].round(2))))
