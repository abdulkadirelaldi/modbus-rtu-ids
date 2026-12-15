"""Eğitim/test sonuçlarını görselleştirir (rapor için PNG üretir).

    python -m model.gorsel

Kayıtlı modeli (models/model.pt) G3 test gecesinde değerlendirir, tabanları
yeniden hesaplar, iki figür kaydeder:
    docs/model/karisiklik.png   — karışıklık matrisi (G3)
    docs/model/kiyas.png        — model Macro-F1 kıyası + sınıf bazlı duyarlılık
"""
from __future__ import annotations

import os
# torch + xgboost + matplotlib aynı süreçte birden çok OpenMP yükler -> segfault.
# Bu iki satır çakışmayı engeller (import'lardan ÖNCE olmalı).
os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
os.environ.setdefault("OMP_NUM_THREADS", "1")

from pathlib import Path

import torch
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import confusion_matrix, f1_score

from model.agir import SaldiriTespit
from model.ozellik import SINIFLAR, csv_oku
from model.tabanlar import kural_tabanli
from model.veri import hazirla

MAVI = "#2563eb"
GRI = "#94a3b8"


def main():
    kok = Path("data/labeled")
    d = hazirla([kok / "G1.csv", kok / "G2.csv"], [kok / "G3.csv"])
    Xte, yte = d["Xte"], d["yte"]

    # --- CNN-BiGRU tahmini ---
    model = SaldiriTespit()
    model.load_state_dict(torch.load("models/model.pt", map_location="cpu"))
    model.eval()
    with torch.no_grad():
        cnn = model(torch.tensor(Xte)).argmax(1).numpy()
    cnn_f1 = f1_score(yte, cnn, average="macro", zero_division=0)
    km = confusion_matrix(yte, cnn, labels=range(len(SINIFLAR)))

    # --- Tabanlar ---
    Xtr2 = d["Xtr"].reshape(len(d["Xtr"]), -1)
    Xte2 = Xte.reshape(len(Xte), -1)
    rf = RandomForestClassifier(n_estimators=200, class_weight="balanced",
                                random_state=0, n_jobs=-1).fit(Xtr2, d["ytr"])
    rf_f1 = f1_score(yte, rf.predict(Xte2), average="macro", zero_division=0)
    try:
        from xgboost import XGBClassifier
        xgb = XGBClassifier(n_estimators=300, max_depth=5, learning_rate=0.1,
                            subsample=0.8, eval_metric="mlogloss",
                            num_class=len(SINIFLAR), random_state=0,
                            n_jobs=-1).fit(Xtr2, d["ytr"])
        xgb_f1 = f1_score(yte, xgb.predict(Xte2), average="macro", zero_division=0)
    except Exception:
        xgb_f1 = 0.0
    kt, kg = kural_tabanli(csv_oku(kok / "G3.csv"))
    kural_f1 = f1_score(kg, kt, average="macro", zero_division=0) if len(kt) else 0.0

    cikti = Path("docs/model"); cikti.mkdir(parents=True, exist_ok=True)

    # === Figür 1: karışıklık matrisi ===
    fig, ax = plt.subplots(figsize=(5.2, 4.6))
    ax.imshow(km, cmap="Blues")
    ax.set_xticks(range(len(SINIFLAR))); ax.set_xticklabels(SINIFLAR)
    ax.set_yticks(range(len(SINIFLAR))); ax.set_yticklabels(SINIFLAR)
    ax.set_xlabel("Tahmin"); ax.set_ylabel("Gerçek")
    ax.set_title(f"Karışıklık matrisi — G3 test (Macro-F1 {cnn_f1:.3f})")
    esik = km.max() / 2
    for i in range(len(SINIFLAR)):
        for j in range(len(SINIFLAR)):
            ax.text(j, i, km[i, j], ha="center", va="center",
                    color="white" if km[i, j] > esik else "#1e293b", fontsize=10)
    fig.tight_layout(); fig.savefig(cikti / "karisiklik.png", dpi=150)

    # === Figür 2: model kıyası + sınıf duyarlılığı ===
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 4.2))

    isim = ["CNN-BiGRU", "XGBoost", "RandomForest", "Kural"]
    deger = [cnn_f1, xgb_f1, rf_f1, kural_f1]
    renk = [MAVI, GRI, GRI, GRI]
    a1.bar(isim, deger, color=renk)
    a1.set_ylim(0, 1); a1.set_ylabel("Macro-F1 (G3 test)")
    a1.set_title("Model kıyası")
    for i, v in enumerate(deger):
        a1.text(i, v + 0.02, f"{v:.3f}", ha="center", fontsize=9)

    recall = [km[i, i] / km[i].sum() if km[i].sum() else 0 for i in range(len(SINIFLAR))]
    a2.bar(SINIFLAR, recall, color=MAVI)
    a2.set_ylim(0, 1.05); a2.set_ylabel("Duyarlılık (recall)")
    a2.set_title("CNN-BiGRU sınıf bazlı yakalama")
    for i, v in enumerate(recall):
        a2.text(i, v + 0.02, f"{v:.2f}", ha="center", fontsize=9)

    fig.tight_layout(); fig.savefig(cikti / "kiyas.png", dpi=150)

    print(f"CNN-BiGRU {cnn_f1:.3f} | XGB {xgb_f1:.3f} | RF {rf_f1:.3f} | Kural {kural_f1:.3f}")
    print(f"kaydedildi -> {cikti/'karisiklik.png'} , {cikti/'kiyas.png'}")


if __name__ == "__main__":
    main()
