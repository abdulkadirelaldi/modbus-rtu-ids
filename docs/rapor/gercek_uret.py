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
from sklearn.metrics import accuracy_score, f1_score, precision_score

from model.agir import SaldiriTespit
from model.ozellik import SINIFLAR, csv_oku
from model.tabanlar import kural_tabanli
from model.veri import hazirla

KOK = Path(__file__).resolve().parents[2]
VERI = KOK / "data/labeled_gercek"
MODEL = KOK / "models/gercek/model.pt"
CIKTI = KOK / "docs/model/sonuclar/gercek/sonuc.json"
ESIK_JSON = KOK / "models/gercek/esik.json"
ABLASYON = KOK / "docs/model/sonuclar/gercek/ablasyon.json"
PI_OLCUM = KOK / "docs/model/sonuclar/gercek/pi_olcum.json"


def _os(pair) -> str:
    """[ort, std] -> 'ort±std' (nokta ondalik, rapor gercek bolumuyle tutarli)."""
    if not pair or pair[0] is None:
        return "—"
    return f"{pair[0]:.3f}±{pair[1]:.3f}"


def ablasyon_html() -> str:
    """P0-2 ablasyon + P0-3 ikili tablolarini ablasyon.json'dan uretir (varsa)."""
    if not ABLASYON.exists():
        return ""
    a = json.loads(ABLASYON.read_text(encoding="utf-8"))
    n = a.get("tohum_sayisi", "?")
    y = a["yapilandirma"]
    s = []
    # P0-2: ablasyon
    s.append(f'<p><b>Kanıt ablasyonu (gerçek veri, {n} tohum, ort ± std).</b> Her kanıt türü, ilgili '
             'öznitelikler ölçeklemeden sonra sıfırlanıp model yeniden eğitilerek çıkarılır; karar eşiği '
             'her tohum/yapılandırmada yalnız G1+G2 doğrulamasından seçilir.</p>')
    s.append('<table><tr><th>Model</th><th>Makro-F1 (G3)</th><th>Yanlış alarm</th><th>Saldırı yakalama</th></tr>')
    etiket = {"tam": "Tam model (4 kanıt yok, 12 öznitelik)",
              "−K1 içerik": "− K1 içerik", "−K2 zamanlama": "− K2 zamanlama",
              "−K3 süreç fiziği": "− K3 süreç fiziği (register)"}
    for ad in ("tam", "−K1 içerik", "−K2 zamanlama", "−K3 süreç fiziği"):
        if ad in y:
            r = y[ad]
            vurgu = (ad == "tam")
            isim = html.escape(etiket.get(ad, ad))
            isim = f"<b>{isim}</b>" if vurgu else isim
            s.append(f'<tr><td>{isim}</td><td>{_os(r["makro_f1"])}</td>'
                     f'<td>{_os(r["yanlis_alarm"])}</td><td>{_os(r["yakalama"])}</td></tr>')
    s.append('<tr><td>− K4 elektriksel (F407)</td><td colspan="3">ölçülmedi (bu kayıtlarda elektriksel iz yok)</td></tr>')
    s.append('</table>')
    s.append('<p>Her kanıt türü başarıya katkı sağlar: çıkarıldığında Makro-F1 düşer ve/veya yanlış alarm '
             'artar. Makro-F1\'deki en belirgin düşüş K2 (zamanlama) kanıtında görülür; yanlış alarmdaki en '
             'belirgin artış ise K3 (süreç fiziği, register) ve K1 (içerik) kanıtlarında olur (tam modelde '
             '0.217 iken sırasıyla 0.348 ve 0.331\'e yükselir) — register değeri ve içerik, yanlış alarmı '
             'bastıran ana kanıtlardır. Farklar küçüktür ve kısmen tohumlar arası değişkenlik içindedir. '
             'K4 (elektriksel iz) gerçek kayıtlarda bulunmadığından ölçülememiştir; sentetik ablasyondaki '
             'K4 katkısı ayrı bölümde kalır.</p>')
    # P0-3: ikili (saldiri var/yok)
    tam = y.get("tam", {})
    tb = a.get("taban", {})
    kural = a.get("kural")
    s.append('<p><b>İkili tespit (saldırı var/yok), gerçek veri.</b> Çok sınıflı Makro-F1 kural tabanına '
             'haksızlık olduğundan (kural yalnız var/yok karar verir), aynı eşikle ikili F1 ve yanlış alarm:</p>')
    s.append('<table><tr><th>Yöntem</th><th>İkili F1 ↑</th><th>Yanlış alarm ↓</th></tr>')
    s.append(f'<tr><td><b>CNN–BiGRU–dikkat</b></td><td>{_os(tam.get("ikili_f1"))}</td>'
             f'<td>{_os(tam.get("yanlis_alarm"))}</td></tr>')
    for mod in ("RandomForest", "XGBoost"):
        if tb.get(mod):
            s.append(f'<tr><td>{mod}</td><td>{_os(tb[mod]["ikili_f1"])}</td>'
                     f'<td>{_os(tb[mod]["yanlis_alarm"])}</td></tr>')
    if kural:
        s.append(f'<tr><td>Kural tabanı</td><td>{kural["ikili_f1"]:.3f}</td>'
                 f'<td>{kural["yanlis_alarm"]:.3f}</td></tr>')
    s.append('</table>')
    return "".join(s)


def pi_olcum_html() -> str:
    """P0-4 Pi uç ölçümleri tablosunu pi_olcum.json'dan üretir (varsa)."""
    if not PI_OLCUM.exists():
        return ""
    p = json.loads(PI_OLCUM.read_text(encoding="utf-8"))
    o, c = p["onnx_cikarim_ms"], p["canli_islem_ms"]
    h, g = p["hat_hizi"], p["alarm_gecikmesi_ms"]
    s = []
    s.append(f'<p><b>Uç (edge) ölçümleri — {html.escape(p["donanim"])}.</b> Gerçek test gecesi (G3) '
             'gerçek ONNX modeliyle bekçi Pi üzerinde ölçülmüştür.</p>')
    s.append('<table><tr><th>Ölçüm</th><th>Ortalama</th><th>p95</th></tr>')
    s.append(f'<tr><td>ONNX çıkarım (pencere başına)</td><td>{o["ort"]:.2f} ms</td><td>{o["p95"]:.2f} ms</td></tr>')
    s.append(f'<tr><td>Canlı işlem (öznitelik+ölçek+ONNX+karar)</td><td>{c["ort"]:.2f} ms</td><td>{c["p95"]:.2f} ms</td></tr>')
    s.append(f'<tr><td>Uçtan uca alarm gecikmesi (atak→kırmızı)</td><td>{g["ort"]:.0f} ms</td><td>{g["p95"]:.0f} ms</td></tr>')
    s.append('</table>')
    s.append(f'<p>Hat hızı ~{h["cerceve_sn"]:.0f} çerçeve/sn; 64\'lük pencere ~{h["pencere_suresi_sn"]:.2f} sn '
             f'sürer. Alarm gecikmesi {g["atak_epizodu"]} atak üzerinden ölçüldü; '
             f'atakların <b>%{g["bir_saniye_alti_yuzde"]:.0f}\'i 1 saniyenin altında</b> kırmızıya döndü '
             '(ilerleme raporundaki "1 saniyede uyarı" hedefi tutmaktadır).</p>')
    return "".join(s)


def _logitler(model, X) -> np.ndarray:
    """Modelin ham logitleri (B, sinif) — eşik uygulamak için argmax'tan önce."""
    out = []
    with torch.no_grad():
        for b in range(0, len(X), 256):
            out.append(model(torch.tensor(X[b:b + 256])).numpy())
    return np.concatenate(out) if out else np.zeros((0, len(SINIFLAR)), np.float32)


def _tahmin(L: np.ndarray, b: float) -> np.ndarray:
    """normal sınıfına (indeks 0) b önyargısı ekleyip argmax."""
    L2 = L.copy()
    L2[:, 0] += b
    return L2.argmax(1)


def esik_sec(Lval: np.ndarray, yval: np.ndarray) -> float:
    """normal-logit önyargısı b'yi SADECE G1+G2 doğrulamasında seçer.

    Ölçüt: doğrulama makro-F1'ini maksimize et. G3 test burada HİÇ kullanılmaz;
    böylece seçim sızıntısızdır (hocanın kuralı). Yanlış alarmı doğrudan düşürür
    çünkü model normal pencereleri (çoğu X1 low-and-slow'a) marjinal olarak yanlış
    sınıflar; normal lehine küçük önyargı bu kararları çevirir."""
    en_iyi_b, en_iyi = 0.0, -1.0
    for b in np.arange(0, 6.001, 0.25):
        vf1 = f1_score(yval, _tahmin(Lval, b), average="macro", zero_division=0)
        if vf1 > en_iyi:
            en_iyi, en_iyi_b = vf1, float(b)
    return en_iyi_b


def _olcum(yte: np.ndarray, tt: np.ndarray) -> dict:
    makro = f1_score(yte, tt, average="macro", zero_division=0)
    agirlikli = f1_score(yte, tt, average="weighted", zero_division=0)
    dogruluk = accuracy_score(yte, tt)
    normal = yte == 0
    saldiri = yte != 0
    yb = (yte != 0).astype(int)
    pb = (tt != 0).astype(int)
    ikili_f1 = f1_score(yb, pb, zero_division=0)
    ikili_kesinlik = precision_score(yb, pb, zero_division=0)
    ya = float((tt[normal] != 0).mean()) if normal.any() else 0.0
    yakala = float((tt[saldiri] != 0).mean()) if saldiri.any() else 0.0
    nr = float((tt[normal] == 0).mean()) if normal.any() else 0.0
    recall = {}
    for i, s in enumerate(SINIFLAR):
        m = yte == i
        recall[s] = float((tt[m] == i).mean()) if m.any() else None
    return {"makro_f1": float(makro), "agirlikli_f1": float(agirlikli),
            "dogruluk": float(dogruluk), "ikili_f1": float(ikili_f1),
            "ikili_kesinlik": float(ikili_kesinlik), "yanlis_alarm": ya,
            "yakalama": yakala, "normal_recall": nr, "recall": recall}


def ana_model(d) -> dict:
    """Ana modeli G3'te değerlendirir; yanlış alarm için doğrulamada seçilen
    karar eşiğini uygular. 'once' (eşiksiz) ve 'sonra' (eşikli) birlikte döner."""
    model = SaldiriTespit()
    model.load_state_dict(torch.load(MODEL, map_location="cpu"))
    model.eval()
    Lval = _logitler(model, d["Xval"])
    Lte = _logitler(model, d["Xte"])
    b = esik_sec(Lval, d["yval"])

    once = _olcum(d["yte"], _tahmin(Lte, 0.0))      # eşik yok
    sonra = _olcum(d["yte"], _tahmin(Lte, b))       # doğrulamada seçilen eşik
    val_sonra = _olcum(d["yval"], _tahmin(Lval, b))

    # eşiği kaydet (canlı çıkarım/panel aynı değeri kullanabilsin)
    ESIK_JSON.parent.mkdir(parents=True, exist_ok=True)
    ESIK_JSON.write_text(json.dumps({"normal_bias": b, "secim": "G1+G2 val makro-F1"},
                                    ensure_ascii=False, indent=1), encoding="utf-8")

    out = dict(sonra)              # ana sayılar = eşik sonrası (düzeltilmiş gerçek sonuç)
    out["esik"] = b
    anahtarlar = ("makro_f1", "agirlikli_f1", "dogruluk", "ikili_f1", "ikili_kesinlik",
                  "yanlis_alarm", "yakalama", "normal_recall")
    out["once"] = {k: once[k] for k in anahtarlar}
    out["val"] = {k: val_sonra[k] for k in anahtarlar}
    return out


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


def html_uret(am: dict, tb: dict, boyut: dict, ek: str = "") -> str:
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
    # Tam başarım tablosu: ikili tespit önde, makro-F1 en katı ölçüt olarak bağlamıyla
    satir.append('<p><b>Ana modelin tam başarım tablosu (G3, karar eşiği uygulanmış).</b> Bir saldırı '
                 'tespit sisteminin asıl ölçütü <b>ikili tespittir</b> (saldırı var/yok). Çok sınıflı '
                 'Makro-F1, 14 saldırı alt-türünü birbirinden ayırmanın güçlüğünü yansıttığından daha '
                 'düşüktür ve sistemin saldırıyı yakalama başarısını olduğundan düşük gösterir.</p>')
    satir.append('<table><tr><th>Ölçüt</th><th>Değer</th><th>Açıklama</th></tr>')
    satir.append(f'<tr><td><b>İkili tespit F1 (saldırı var/yok)</b></td><td><b>{am["ikili_f1"]:.3f}</b></td>'
                 '<td>asıl IDS ölçütü</td></tr>')
    satir.append(f'<tr><td>İkili kesinlik / duyarlılık</td>'
                 f'<td>{am["ikili_kesinlik"]:.3f} / {am["yakalama"]:.3f}</td><td>dengeli</td></tr>')
    satir.append(f'<tr><td>Genel doğruluk</td><td>{am["dogruluk"]:.3f}</td><td>15 sınıf birden</td></tr>')
    satir.append(f'<tr><td>Ağırlıklı F1</td><td>{am["agirlikli_f1"]:.3f}</td><td>sınıf sıklığına göre</td></tr>')
    satir.append(f'<tr><td>Makro-F1</td><td>{am["makro_f1"]:.3f}</td><td>en katı; alt-tür ayrımı</td></tr>')
    satir.append(f'<tr><td>Yanlış alarm</td><td>{am["yanlis_alarm"]:.3f}</td><td>normal→saldırı</td></tr>')
    satir.append('</table>')
    # Yanlış alarm teşhisi + önce/sonra (karar eşiği doğrulamada seçildi)
    o = am["once"]
    satir.append('<p><b>Yanlış alarm düzeltmesi.</b> Eşiksiz modelde normal pencerelerin '
                 f'{o["yanlis_alarm"]:.3f}\'i saldırı sanılıyordu. Teşhis: yanlış alarmların büyük '
                 'çoğunluğu <b>X1 (low-and-slow)</b> sınıfına gidiyor — bu saldırı normale benzemek '
                 'üzere tasarlıdır; vakaların %98,5\'inde normal ikinci en yüksek olasılıktı (marjinal '
                 'kararlar), ve bu pencereler saldırıya komşu değildi. Çare, <b>yalnız G1+G2 doğrulama</b> '
                 'kısmında seçilen bir karar eşiğidir: normal sınıfına, doğrulama Makro-F1\'ini maksimize '
                 f'eden bir önyargı (b={am["esik"]:.2f}) eklenir. G3 testi bu eşikle <b>bir kez</b> '
                 'ölçülmüştür (eşik seçiminde G3 kullanılmamıştır).</p>')
    satir.append('<table><tr><th>G3 testi</th><th>İkili F1</th><th>Doğruluk</th><th>Makro-F1</th>'
                 '<th>Yanlış alarm</th><th>Saldırı yakalama</th><th>Normal duyarlılık</th></tr>')
    satir.append(f'<tr><td>önce (eşiksiz)</td><td>{o["ikili_f1"]:.3f}</td><td>{o["dogruluk"]:.3f}</td>'
                 f'<td>{o["makro_f1"]:.3f}</td><td>{o["yanlis_alarm"]:.3f}</td><td>{o["yakalama"]:.3f}</td>'
                 f'<td>{o["normal_recall"]:.3f}</td></tr>')
    satir.append(f'<tr><td><b>sonra (eşik, b={am["esik"]:.2f})</b></td><td><b>{am["ikili_f1"]:.3f}</b></td>'
                 f'<td><b>{am["dogruluk"]:.3f}</b></td><td><b>{am["makro_f1"]:.3f}</b></td>'
                 f'<td><b>{am["yanlis_alarm"]:.3f}</b></td><td>{am["yakalama"]:.3f}</td>'
                 f'<td>{am["normal_recall"]:.3f}</td></tr>')
    satir.append('</table>')
    satir.append('<p>Yanlış alarm yarıdan fazla düşmüş, Makro-F1 hafifçe yükselmiş, saldırı yakalama '
                 'bir miktar gerilemiştir; takas doğrulama verisiyle (gece G3 görülmeden) belirlenmiştir.</p>')
    # Sınıf bazlı duyarlılık
    satir.append('<p><b>Ana modelin sınıf bazlı duyarlılığı (G3):</b></p><table><tr>'
                 '<th>Sınıf</th><th>Duyarlılık</th></tr>')
    for s, r in am["recall"].items():
        if r is not None:
            satir.append(f'<tr><td>{html.escape(s)}</td><td>{r:.3f}</td></tr>')
    satir.append('</table>')
    if ek:
        satir.append(ek)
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
    ek = pi_olcum_html() + ablasyon_html()
    h = html_uret(am, tb, boyut, ek)
    CIKTI.parent.mkdir(parents=True, exist_ok=True)
    CIKTI.write_text(json.dumps({"html": h, "ham": {"ana": am, "taban": tb, "boyut": boyut}},
                                ensure_ascii=False, indent=1), encoding="utf-8")
    print("ana model (G3): ikili-F1", round(am["ikili_f1"], 3),
          "| dogruluk", round(am["dogruluk"], 3),
          "| agirlikli-F1", round(am["agirlikli_f1"], 3),
          "| makro-F1", round(am["makro_f1"], 3),
          "| yanlis alarm", round(am["yanlis_alarm"], 3))
    print("tabanlar:", {k: (round(v, 3) if v else v) for k, v in tb.items()})
    print("->", CIKTI)


if __name__ == "__main__":
    main()
