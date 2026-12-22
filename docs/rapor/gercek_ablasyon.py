"""P0-2: Gerçek veride (G1+G2 eğitim, G3 test) ablasyon tablosu, 5 tohum ort ± std.

    python -m docs.rapor.gercek_ablasyon            # 5 tohum, 40 devir
    python -m docs.rapor.gercek_ablasyon --tohumlar 1 --devir 5   # hızlı duman testi

Yapılandırmalar: tam, −K1 (içerik), −K2 (zamanlama), −K3 (süreç fiziği: gerçekte yalnız
register bileşeni). K4 (elektriksel, F407) gerçek kayıtlarda YOK -> "ölçülmedi" olarak yazılır.
Bir kanıtı çıkarmak = ilgili öznitelik sütunlarını ölçeklemeden SONRA sıfırlamak ve modeli
YENİDEN eğitmek (sentetik ablasyonun aynı tanımı). Karar eşiği her tohum/yapılandırmada yalnız
o çalışmanın G1+G2 doğrulamasından seçilir; G3 bir kez ölçülür.

Çıktı: docs/model/sonuclar/gercek/ablasyon.json  (ham sayılar + rapor için html)
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import f1_score

from model.agir import SaldiriTespit
from model.egit import _toplu, degerlendir
from model.ozellik import SINIFLAR, csv_oku
from model.tabanlar import kural_tabanli
from model.veri import hazirla
from docs.rapor.gercek_uret import _logitler, _tahmin, esik_sec

KOK = Path(__file__).resolve().parents[2]
VERI = KOK / "data/labeled_gercek"
CIKTI = KOK / "docs/model/sonuclar/gercek/ablasyon.json"

# Gerçek veride (12 öznitelik) kanıt -> sıfırlanacak sütunlar.
KANIT = {
    "tam": [],
    "−K1 içerik": [0, 1, 2, 3, 4, 5, 7, 8],
    "−K2 zamanlama": [6, 11],
    "−K3 süreç fiziği": [9, 10],   # gerçekte yalnız register değeri (kablosuz 14,15 yok)
}


def _maskeli(d, cols):
    """d'nin X dizilerinin kopyasında verilen sütunları sıfırlar."""
    out = {}
    for ad in ("Xtr", "Xval", "Xte"):
        X = d[ad].copy()
        if cols:
            X[:, :, cols] = 0.0
        out[ad] = X
    return out


def egit_bir(d, cols, aygit, devir, boy, lr, tohum):
    """Maskeli veriyle modeli eğitir, en iyi doğrulama makro-F1 kontrol noktasını döndürür."""
    torch.manual_seed(tohum)
    np.random.seed(tohum)
    m = _maskeli(d, cols)
    Xtr, Xval = m["Xtr"], m["Xval"]
    ytr, yval = d["ytr"], d["yval"]

    model = SaldiriTespit().to(aygit)
    opt = torch.optim.Adam(model.parameters(), lr=lr, weight_decay=1e-4)
    kayip_f = nn.CrossEntropyLoss(weight=torch.tensor(d["agirlik"], device=aygit))

    en_iyi_f1, en_iyi = -1.0, None
    for _ in range(devir):
        model.train()
        for xb, yb in _toplu(Xtr, ytr, boy, True, aygit):
            opt.zero_grad()
            kayip_f(model(xb), yb).backward()
            opt.step()
        vt = degerlendir(model, Xval, yval, aygit)
        vf1 = f1_score(yval, vt, average="macro", zero_division=0)
        if vf1 > en_iyi_f1:
            en_iyi_f1 = vf1
            en_iyi = {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}
    model.load_state_dict(en_iyi)
    return model, m


def _metrik(yte, pred):
    nrm = yte == 0
    sal = yte != 0
    return {
        "makro_f1": float(f1_score(yte, pred, average="macro", zero_division=0)),
        "ikili_f1": float(f1_score(yte != 0, pred != 0, zero_division=0)),
        "yanlis_alarm": float((pred[nrm] != 0).mean()) if nrm.any() else 0.0,
        "yakalama": float((pred[sal] != 0).mean()) if sal.any() else 0.0,
    }


def _taban_olc(yte, pred):
    nrm = yte == 0
    return {
        "makro_f1": float(f1_score(yte, pred, average="macro", zero_division=0)),
        "ikili_f1": float(f1_score(yte != 0, pred != 0, zero_division=0)),
        "yanlis_alarm": float((pred[nrm] != 0).mean()) if nrm.any() else 0.0,
    }


def taban_degerlendir(d, m):
    """RF + XGBoost bu tohumun eğitim/test bölünmesinde (tam öznitelik, düzleştirme)."""
    Xtr = m["Xtr"].reshape(len(m["Xtr"]), -1)
    Xte = m["Xte"].reshape(len(m["Xte"]), -1)
    ytr, yte = d["ytr"], d["yte"]
    out = {}
    rf = RandomForestClassifier(n_estimators=200, class_weight="balanced",
                                random_state=0, n_jobs=-1).fit(Xtr, ytr)
    out["RandomForest"] = _taban_olc(yte, rf.predict(Xte))
    try:
        from xgboost import XGBClassifier
        xgb = XGBClassifier(n_estimators=300, max_depth=5, learning_rate=0.1, subsample=0.8,
                            eval_metric="mlogloss", num_class=len(SINIFLAR),
                            random_state=0, n_jobs=-1).fit(Xtr, ytr)
        out["XGBoost"] = _taban_olc(yte, xgb.predict(Xte))
    except Exception:
        out["XGBoost"] = None
    return out


def os(vals):
    a = np.array([v for v in vals if v is not None], float)
    return (float(a.mean()), float(a.std())) if len(a) else (None, None)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tohumlar", type=int, default=5)
    ap.add_argument("--devir", type=int, default=40)
    ap.add_argument("--boy", type=int, default=64)
    ap.add_argument("--lr", type=float, default=2e-3)
    p = ap.parse_args()
    aygit = "cuda" if torch.cuda.is_available() else "cpu"

    # kural tabanı tohumdan bağımsız (G3 CSV üstünde ikili karar)
    kt, kg = kural_tabanli(csv_oku(VERI / "G3.csv"))
    if len(kt):
        kural = {"makro_f1": float(f1_score(kg, kt, average="macro", zero_division=0)),
                 "ikili_f1": float(f1_score(kg != 0, kt != 0, zero_division=0)),
                 "yanlis_alarm": float((kt[kg == 0] != 0).mean()) if (kg == 0).any() else 0.0}
    else:
        kural = None

    # her yapılandırma/taban için tohum-başına listeler
    METR = ("makro_f1", "ikili_f1", "yanlis_alarm", "yakalama")
    abl = {ad: {k: [] for k in METR} for ad in KANIT}
    tab = {"RandomForest": {k: [] for k in ("makro_f1", "ikili_f1", "yanlis_alarm")},
           "XGBoost": {k: [] for k in ("makro_f1", "ikili_f1", "yanlis_alarm")}}

    for tohum in range(p.tohumlar):
        d = hazirla([VERI / "G1.csv", VERI / "G2.csv"], [VERI / "G3.csv"], tohum=tohum)
        for ad, cols in KANIT.items():
            model, m = egit_bir(d, cols, aygit, p.devir, p.boy, p.lr, tohum)
            Lval = _logitler(model, m["Xval"])
            Lte = _logitler(model, m["Xte"])
            b = esik_sec(Lval, d["yval"])
            mt = _metrik(d["yte"], _tahmin(Lte, b))
            for k in METR:
                abl[ad][k].append(mt[k])
            print(f"tohum {tohum} | {ad:16s} | makroF1 {mt['makro_f1']:.3f} "
                  f"ikiliF1 {mt['ikili_f1']:.3f} YA {mt['yanlis_alarm']:.3f} (b={b:.2f})")
            if ad == "tam":
                tb = taban_degerlendir(d, m)
                for mod in ("RandomForest", "XGBoost"):
                    if tb.get(mod):
                        for k in tab[mod]:
                            tab[mod][k].append(tb[mod][k])

    # özet ort ± std
    ozet = {"tohum_sayisi": p.tohumlar, "yapilandirma": {}, "taban": {}, "kural": kural}
    for ad in KANIT:
        ozet["yapilandirma"][ad] = {k: os(abl[ad][k]) for k in METR}
    for mod in ("RandomForest", "XGBoost"):
        ozet["taban"][mod] = {k: os(tab[mod][k]) for k in ("makro_f1", "ikili_f1", "yanlis_alarm")}
    ozet["ham"] = {"abl": abl, "tab": tab}

    CIKTI.parent.mkdir(parents=True, exist_ok=True)
    CIKTI.write_text(json.dumps(ozet, ensure_ascii=False, indent=1), encoding="utf-8")
    print("\n=== P0-2 ABLASYON (ort ± std,", p.tohumlar, "tohum) ===")
    for ad in KANIT:
        mf = ozet["yapilandirma"][ad]["makro_f1"]
        ya = ozet["yapilandirma"][ad]["yanlis_alarm"]
        print(f"  {ad:16s} makroF1 {mf[0]:.3f}±{mf[1]:.3f} | YA {ya[0]:.3f}±{ya[1]:.3f}")
    print("  −K4 elektriksel  : ölçülmedi (F407 yok)")
    print("\n=== P0-3 İKİLİ (saldırı var/yok F1 + yanlış alarm) ===")
    tam = ozet["yapilandirma"]["tam"]
    print(f"  {'CNN-BiGRU':14s} ikiliF1 {tam['ikili_f1'][0]:.3f}±{tam['ikili_f1'][1]:.3f} | "
          f"YA {tam['yanlis_alarm'][0]:.3f}±{tam['yanlis_alarm'][1]:.3f}")
    for mod in ("RandomForest", "XGBoost"):
        t = ozet["taban"][mod]
        if t["ikili_f1"][0] is not None:
            print(f"  {mod:14s} ikiliF1 {t['ikili_f1'][0]:.3f}±{t['ikili_f1'][1]:.3f} | "
                  f"YA {t['yanlis_alarm'][0]:.3f}±{t['yanlis_alarm'][1]:.3f}")
    if kural:
        print(f"  {'Kural':14s} ikiliF1 {kural['ikili_f1']:.3f} | YA {kural['yanlis_alarm']:.3f}")
    print("->", CIKTI)


if __name__ == "__main__":
    main()
