"""Katmanlı değerlendirme: modelin üç farklı çözünürlükteki başarısını raporlar.

Projenin çok-kanıt mimarisini sayıya döker:
  1) İkili        : saldırı var/yok — ağ geçidinin alarm kararı.
  2) Vektör (10)  : saldırı hatta NASIL geliyor — protokol düzeyinde ayrılabilen tür.
  3) İnce (15)    : tam katalog — fizik alt-türleri burada C4 ile karışır; bu alt-tür
                    ayrımı fizik-kanıt katmanının (MQTT çapraz-kontrol + elektriksel göz) işidir.

    python -m model.katman_rapor

torch + matplotlib OpenMP çakışmasına karşı importlardan önce guard konur.
"""
from __future__ import annotations

import os
os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
os.environ.setdefault("OMP_NUM_THREADS", "1")

import argparse  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import torch  # noqa: E402
from sklearn.metrics import confusion_matrix, f1_score  # noqa: E402

from model.agir import SaldiriTespit  # noqa: E402
from model.ozellik import SINIFLAR, VEKTOR, SINIF_VEKTOR_IDX  # noqa: E402
from model.veri import hazirla  # noqa: E402


def _vektor(idx: np.ndarray) -> np.ndarray:
    return np.array([SINIF_VEKTOR_IDX[int(i)] for i in idx])


def grafik_vektor(yv, pv, yol: Path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    km = confusion_matrix(yv, pv, labels=range(len(VEKTOR)))
    fig, ax = plt.subplots(figsize=(6.4, 5.4))
    ax.imshow(km, cmap="Blues")
    ax.set_xticks(range(len(VEKTOR))); ax.set_xticklabels(VEKTOR, rotation=45, ha="right", fontsize=8)
    ax.set_yticks(range(len(VEKTOR))); ax.set_yticklabels(VEKTOR, fontsize=8)
    ax.set_xlabel("tahmin"); ax.set_ylabel("gerçek")
    ax.set_title("Saldırı vektörü (10 sınıf) — karışıklık matrisi")
    for i in range(len(VEKTOR)):
        for j in range(len(VEKTOR)):
            if km[i, j]:
                ax.text(j, i, km[i, j], ha="center", va="center",
                        color="white" if km[i, j] > km.max() * 0.5 else "black", fontsize=8)
    fig.tight_layout()
    yol.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(yol, dpi=140)
    print(f"grafik -> {yol}")


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--veri", type=Path, default=Path("data/labeled"))
    a.add_argument("--model", type=Path, default=Path("models/model.pt"))
    a.add_argument("--grafik", type=Path, default=Path("docs/model/vektor.png"))
    p = a.parse_args()

    d = hazirla([p.veri / "G1.csv", p.veri / "G2.csv"], [p.veri / "G3.csv"])
    model = SaldiriTespit()
    model.load_state_dict(torch.load(p.model))
    model.eval()
    with torch.no_grad():
        pred = model(torch.tensor(d["Xte"])).argmax(1).numpy()
    yte = d["yte"]

    ikili_f1 = f1_score((yte != 0), (pred != 0), zero_division=0)
    yakala = (pred[yte != 0] != 0).mean() if (yte != 0).any() else 0.0
    yv, pv = _vektor(yte), _vektor(pred)
    vektor_f1 = f1_score(yv, pv, average="macro", zero_division=0)
    ince_f1 = f1_score(yte, pred, average="macro", zero_division=0)

    print("=== KATMANLI DEĞERLENDİRME (G3, görülmemiş gece) ===\n")
    print(f"1) İkili (saldırı var/yok)  F1: {ikili_f1:.3f}   | yakalama: {yakala:.3f}")
    print(f"2) Vektör (10 sınıf)  Makro-F1: {vektor_f1:.3f}")
    print(f"3) İnce (15 sınıf)    Makro-F1: {ince_f1:.3f}")

    km = confusion_matrix(yv, pv, labels=range(len(VEKTOR)))
    print("\nVektör bazlı duyarlılık (recall):")
    for i, ad in enumerate(VEKTOR):
        top = km[i].sum()
        if top:
            print(f"  {ad:12s}: {km[i, i] / top:.3f}  ({km[i, i]}/{top})")

    print("\nYorum: fizik alt-türleri (drift/spike/freeze/bias/salınım) 'sahte_cevap'")
    print("vektöründe toplanır; alt-tür ayrımı fizik-kanıt katmanının işidir.")
    grafik_vektor(yv, pv, p.grafik)


if __name__ == "__main__":
    main()
