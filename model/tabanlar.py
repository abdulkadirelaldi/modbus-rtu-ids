"""Taban (baseline) modeller: CNN-BiGRU'yu kıyaslamak için.

    python -m model.tabanlar

- Kural tabanlı: CRC hatası / bilinmeyen adres / sel (çok kısa boşluk) -> saldırı
  (ikili tespit; klasik IDS'in yaptığı).
- RandomForest ve XGBoost: pencereyi düzleştirip (64x12) çok sınıflı öğrenir.

Amaç: derin modelin ek değeri var mı? Özellikle sinsi S2 (yavaş kayma) ve
replay gibi kuralların kaçırdığı saldırılarda fark beklenir.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import f1_score

from model.ozellik import OZELLIK_SAYISI, SINIFLAR, csv_oku, pencereler
from model.veri import hazirla


def kural_tabanli(satirlar: list[dict], pencere=64, adim=32) -> tuple[np.ndarray, np.ndarray]:
    """Ham satırlardan ikili (normal/saldırı) kural kararı + gerçek ikili etiket."""
    tahmin, gercek = [], []
    from model.ozellik import _pencere_etiketi
    etk = [s.get("etiket", "normal") for s in satirlar]
    for b in range(0, len(satirlar) - pencere + 1, adim):
        pen = satirlar[b:b + pencere]
        bosluklar = [float(s["bosluk_us"]) for s in pen if s["yon"] == "istek"]
        sel = sum(1 for g in bosluklar if 0 < g < 3000) >= 8        # çok sık istek
        crc = any(int(s["crc_ok"]) == 0 for s in pen)
        adres = any(int(s["adres"]) not in (1, 2, 3) for s in pen)
        tahmin.append(1 if (sel or crc or adres) else 0)
        gercek.append(0 if _pencere_etiketi(etk[b:b + pencere]) == 0 else 1)
    return np.array(tahmin), np.array(gercek)


def main():
    import argparse
    a = argparse.ArgumentParser()
    a.add_argument("--veri", type=Path, default=Path("data/labeled"),
                   help="etiketli gece klasörü (gerçek veri: data/labeled_gercek)")
    a.add_argument("--json", type=Path, default=Path("docs/model/sonuclar/tabanlar.json"))
    args = a.parse_args()
    kok = args.veri
    sonuc = {}

    def olc(ad, gercek, tahmin, makro=True):
        r = {"ikili_f1": float(f1_score(gercek != 0, tahmin != 0, zero_division=0)),
             "yanlis_alarm": float((tahmin[gercek == 0] != 0).mean()) if (gercek == 0).any() else 0.0}
        if makro:
            r["makro_f1"] = float(f1_score(gercek, tahmin, average="macro", zero_division=0))
        sonuc[ad] = r
    d = hazirla([kok / "G1.csv", kok / "G2.csv"], [kok / "G3.csv"])
    Xtr = d["Xtr"].reshape(len(d["Xtr"]), -1)
    Xte = d["Xte"].reshape(len(d["Xte"]), -1)
    ytr, yte = d["ytr"], d["yte"]

    print("=== Çok sınıflı Macro-F1 (G3 test) ===")

    rf = RandomForestClassifier(n_estimators=200, class_weight="balanced",
                                random_state=0, n_jobs=-1)
    rf.fit(Xtr, ytr)
    t_rf = rf.predict(Xte)
    f_rf = f1_score(yte, t_rf, average="macro", zero_division=0)
    olc("RandomForest", yte, t_rf)
    print(f"RandomForest : {f_rf:.3f}")

    try:
        from xgboost import XGBClassifier
        xgb = XGBClassifier(n_estimators=300, max_depth=5, learning_rate=0.1,
                            subsample=0.8, eval_metric="mlogloss",
                            num_class=len(SINIFLAR), random_state=0, n_jobs=-1)
        xgb.fit(Xtr, ytr)
        t_xgb = xgb.predict(Xte)
        f_xgb = f1_score(yte, t_xgb, average="macro", zero_division=0)
        olc("XGBoost", yte, t_xgb)
        print(f"XGBoost      : {f_xgb:.3f}")
    except Exception as e:
        print(f"XGBoost atlandi: {e}")

    # Kural tabanlı: ikili tespit (G3 ham satırları üzerinde)
    kt, kg = kural_tabanli(csv_oku(kok / "G3.csv"))
    if len(kt):
        f_kural = f1_score(kg, kt, average="macro", zero_division=0)
        yakala = (kt[kg == 1] == 1).mean() if (kg == 1).any() else 0.0
        print(f"\n=== Kural tabanlı (ikili: normal/saldırı) ===")
        print(f"Macro-F1: {f_kural:.3f} | saldırı yakalama: {yakala:.3f}")
        olc("Kural tabanlı", kg, kt, makro=False)

    import json
    args.json.parent.mkdir(parents=True, exist_ok=True)
    args.json.write_text(json.dumps(sonuc, indent=1, ensure_ascii=False))
    print("->", args.json)


if __name__ == "__main__":
    main()
