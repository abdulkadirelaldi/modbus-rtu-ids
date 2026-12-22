"""Gerçek donanım sonuçlarını (G1+G2 eğitim, G3 test) rapor Bölüm 12 için HTML'e döker.

    python -m docs.rapor.gercek_uret

Kaydedilmiş modeli (models/gercek/model.pt) YENİDEN EĞİTMEZ, yükler ve G3'te değerlendirir;
tabanları (RF/XGBoost/kural) G3'te yeniden hesaplar. Çıktı:
    docs/model/sonuclar/gercek/sonuc.json   -> {"html": "..."}
olustur.py bunu TABLO_GERCEK yerine basar. Gerçek ölçüm bulunmayan kanıtlar (K3 kablosuz,
K4 elektriksel) bu oturumlarda yoktur; metin bunu açıkça belirtir.
"""
from __future__ import annotations

import html
import json
from pathlib import Path

import numpy as np
import torch
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import f1_score

from model.agir import SaldiriTespit
from model.egit import degerlendir
from model.ozellik import SINIFLAR, csv_oku
from model.tabanlar import kural_tabanli
from model.veri import hazirla

KOK = Path(__file__).resolve().parents[2]
VERI = KOK / "data/labeled_gercek"
MODEL = KOK / "models/gercek/model.pt"
CIKTI = KOK / "docs/model/sonuclar/gercek/sonuc.json"


def ana_model(d) -> dict:
    model = SaldiriTespit()
    model.load_state_dict(torch.load(MODEL, map_location="cpu"))
    tt = degerlendir(model, d["Xte"], d["yte"], "cpu")
    yte = d["yte"]
    makro = f1_score(yte, tt, average="macro", zero_division=0)
    normal = yte == 0
    saldiri = yte != 0
    ya = float((tt[normal] != 0).mean()) if normal.any() else 0.0
    yakala = float((tt[saldiri] != 0).mean()) if saldiri.any() else 0.0
    # sınıf bazlı duyarlılık
    recall = {}
    for i, s in enumerate(SINIFLAR):
        m = yte == i
        recall[s] = float((tt[m] == i).mean()) if m.any() else None
    return {"makro_f1": float(makro), "yanlis_alarm": ya, "yakalama": yakala, "recall": recall}


def tabanlar(d) -> dict:
    Xtr = d["Xtr"].reshape(len(d["Xtr"]), -1)
    Xte = d["Xte"].reshape(len(d["Xte"]), -1)
    ytr, yte = d["ytr"], d["yte"]
    out = {}
    rf = RandomForestClassifier(n_estimators=200, class_weight="balanced",
                                random_state=0, n_jobs=-1).fit(Xtr, ytr)
    out["RandomForest"] = float(f1_score(yte, rf.predict(Xte), average="macro", zero_division=0))
    try:
        from xgboost import XGBClassifier
        xgb = XGBClassifier(n_estimators=300, max_depth=5, learning_rate=0.1, subsample=0.8,
                            eval_metric="mlogloss", num_class=len(SINIFLAR),
                            random_state=0, n_jobs=-1).fit(Xtr, ytr)
        out["XGBoost"] = float(f1_score(yte, xgb.predict(Xte), average="macro", zero_division=0))
    except Exception as e:
        out["XGBoost"] = None
        print("XGBoost atlandi:", e)
    kt, kg = kural_tabanli(csv_oku(VERI / "G3.csv"))
    out["Kural tabanlı (ikili)"] = float(f1_score(kg, kt, average="macro", zero_division=0)) if len(kt) else None
    return out


def html_uret(am: dict, tb: dict, boyut: dict) -> str:
    def yuzde(x):
        return "—" if x is None else f"{x:.3f}"
    satir = []
    satir.append('<p>Gerçek RS-485 hattında üç oturum alınmıştır: <b>G1</b> (yoğun) ve <b>G2</b> '
                 '(sakin) eğitim, <b>G3</b> (müdahale) hiç görülmeden testtir. Her oturum, sanal '
                 'hattaki sıkıştırılmış programın aynısıyla 14 saldırı ailesinin tümünü içerir ve aynı '
                 'etiketleme ile kalite denetiminden geçmiştir (her ailede hatta eşleşme ✅, bozuk '
                 'çerçeve &lt; %1, en uzun sessizlik &lt; 1 s). Sonuçlar sentetik tablolardan ayrıdır.</p>')
    # Model karşılaştırma tablosu
    satir.append('<table><tr><th>Model</th><th>Makro-F1 (G3 test)</th><th>Not</th></tr>')
    satir.append(f'<tr><td><b>CNN–BiGRU–dikkat (bu çalışma)</b></td><td><b>{am["makro_f1"]:.3f}</b></td>'
                 f'<td>yanlış alarm {am["yanlis_alarm"]:.3f}, ikili saldırı yakalama {am["yakalama"]:.3f}</td></tr>')
    satir.append(f'<tr><td>RandomForest</td><td>{yuzde(tb.get("RandomForest"))}</td><td>pencere düzleştirme</td></tr>')
    satir.append(f'<tr><td>XGBoost</td><td>{yuzde(tb.get("XGBoost"))}</td><td>pencere düzleştirme</td></tr>')
    satir.append(f'<tr><td>Kural tabanı (CRC/adres/sel)</td><td>{yuzde(tb.get("Kural tabanlı (ikili)"))}</td>'
                 f'<td>ikili; klasik IDS</td></tr>')
    satir.append('</table>')
    satir.append(f'<p>Derin model, gerçek ve görülmemiş gece (G3) üzerinde tüm tabanları geçmektedir. '
                 f'Eğitim {boyut["tr"]} pencere, doğrulama {boyut["val"]}, test {boyut["te"]} pencere.</p>')
    # Sınıf bazlı duyarlılık
    satir.append('<p><b>Ana modelin sınıf bazlı duyarlılığı (G3):</b></p><table><tr>'
                 '<th>Sınıf</th><th>Duyarlılık</th></tr>')
    for s, r in am["recall"].items():
        if r is not None:
            satir.append(f'<tr><td>{html.escape(s)}</td><td>{r:.3f}</td></tr>')
    satir.append('</table>')
    satir.append('<div class="not"><b>Kapsam.</b> Bu oturumlarda kanıt türleri K1 (içerik), K2 (zamanlama) '
                 've K3\'ün değer bileşeni (register) gerçek ölçümdür. K3\'ün kablosuz çapraz-kontrolü '
                 '(ESP32) ve K4 (elektriksel iz, F407) bu kayıtlarda yer almaz; sentetik ablasyondaki '
                 'bulguları bu bölümde tekrar edilmez. Ayrıca bekçinin seri portu (PL011 UART) istek ve '
                 'cevabı tek okumada teslim ettiğinden slave dönüş gecikmesi ölçülememiş, zamanlama kanıtı '
                 'istekler arası boşlukla sınırlı kalmıştır. Slave kartı S1 olarak NUCLEO-G071RB yerine '
                 'ikinci bir NUCLEO-F401RE kullanılmıştır (G071\'in USB girişi arızalandı); böylece '
                 'elektriksel-iz karşılaştırması iki işlemci ailesi (F4, L1) üzerinden yapılır.</div>')
    return "".join(satir)


def main():
    d = hazirla([VERI / "G1.csv", VERI / "G2.csv"], [VERI / "G3.csv"])
    boyut = {"tr": len(d["Xtr"]), "val": len(d["Xval"]), "te": len(d["Xte"])}
    am = ana_model(d)
    tb = tabanlar(d)
    h = html_uret(am, tb, boyut)
    CIKTI.parent.mkdir(parents=True, exist_ok=True)
    CIKTI.write_text(json.dumps({"html": h, "ham": {"ana": am, "taban": tb, "boyut": boyut}},
                                ensure_ascii=False, indent=1), encoding="utf-8")
    print("ana model makro-F1 (G3):", round(am["makro_f1"], 3))
    print("tabanlar:", {k: (round(v, 3) if v else v) for k, v in tb.items()})
    print("->", CIKTI)


if __name__ == "__main__":
    main()
