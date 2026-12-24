"""Final raporu sonuç dosyalarından üretir: tablolar elle kopyalanmaz, hep güncel kalır.

    .venv/bin/python docs/rapor/olustur.py          # rapor.html + Bitirme_Projesi_Raporu.pdf

Girdiler (hepsi depoda):
  docs/model/ablasyon/<kip>/<yapi>.json     füzyon ablasyonu (5 tohum)
  docs/model/sonuclar/tabanlar.json         RF / XGBoost / kural tabanı
  docs/model/sonuclar/federe/tohum_*.json   federe öğrenme
  docs/model/sonuclar/gercek/*.json         GERÇEK donanım sonuçları (varsa)
  docs/rapor/tartisma.html, sonuc.html      yorum metinleri ({anahtar} alanları doldurulur)
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

import numpy as np

KOK = Path(__file__).resolve().parents[2]
R = KOK / "docs/rapor"
M = KOK / "docs/model"
ABL = M / "ablasyon"
KIP_ANA = "tutarlilik_rastgele"
CHROME = next((y for y in (
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
) if Path(y).exists()), "chrome")


def sayi(x: float, b: int = 3) -> str:
    return f"{x:.{b}f}".replace(".", ",")


def ms(v) -> str:
    v = np.asarray(v, dtype=float)
    return f"{sayi(v.mean())} ± {sayi(v.std())}"


def yapi(kip: str, ad: str):
    p = ABL / kip / f"{ad}.json"
    return json.loads(p.read_text()) if p.exists() else None


def deger(kip, ad, test, met):
    d = yapi(kip, ad)
    return np.array([r[test][met] for r in d["sonuc"]]) if d else np.array([np.nan])


def tablo(basliklar, satirlar, genislik=None):
    g = list(genislik or []) + [None] * (len(basliklar) - len(genislik or []))
    th = "".join(f'<th{f" style=width:{w}" if w else ""}>{b}</th>' for b, w in zip(basliklar, g))
    tr = "".join("<tr>" + "".join(f"<td>{h}</td>" for h in s) + "</tr>" for s in satirlar)
    return f"<table><tr>{th}</tr>{tr}</table>"


def e1(v):
    t = json.loads((M / "sonuclar/tabanlar.json").read_text())
    satir = []
    c = {k: deger(KIP_ANA, "hat12", "ayni_cihaz", k) for k in ("ikili_f1", "makro_f1", "yanlis_alarm")}
    satir.append(["<b>CNN–BiGRU–dikkat</b> (12 hat özniteliği, 5 tohum)", f"<b>{ms(c['ikili_f1'])}</b>",
                  f"<b>{ms(c['makro_f1'])}</b>", f"<b>{ms(c['yanlis_alarm'])}</b>"])
    for ad in ("RandomForest", "XGBoost", "Kural tabanlı"):
        if ad in t:
            r = t[ad]
            satir.append([ad, sayi(r["ikili_f1"]), sayi(r["makro_f1"]) if "makro_f1" in r else "— (yalnız ikili)",
                          sayi(r["yanlis_alarm"])])
    v["e1_cnn_makro"] = sayi(c["makro_f1"].mean())
    v["e1_rf_makro"] = sayi(t["RandomForest"]["makro_f1"])
    v["e1_xgb_makro"] = sayi(t["XGBoost"]["makro_f1"])
    v["e1_kural_ikili"] = sayi(t["Kural tabanlı"]["ikili_f1"])
    v["e1_cnn_ikili"] = sayi(c["ikili_f1"].mean())
    return ("<p>Bu karşılaştırmada tüm modeller aynı 12 hat özniteliğini (kablosuz ve elektriksel kanıt "
            "olmadan) görür; panelde çalışan model budur. Klasik modeller pencereyi düzleştirilmiş "
            "vektör olarak alır; kural tabanı yalnız saldırı var/yok kararı verir.</p>"
            + tablo(["Model", "İkili F1", "Makro-F1 (15 sınıf)", "Yanlış alarm"], satir, ["44%"]))


ABL_SATIR = [("tam", "<b>Tam füzyon (K1+K2+K3+K4)</b>"), ("eksi_k1", "− K1 içerik"),
             ("eksi_k2", "− K2 zamanlama"), ("eksi_k3", "− K3 süreç fiziği"),
             ("eksi_k4", "− K4 elektriksel"), ("protokol", "Yalnız protokol (K1+K2)"),
             ("hat12", "Hat öznitelikleri (K1+K2+değer) — panel modeli")]
MET = ("ikili_f1", "makro_f1", "yanlis_alarm")


def e2(v):
    tam = {k: deger(KIP_ANA, "tam", "ayni_cihaz", k) for k in MET}
    satir = []
    for ad, et in ABL_SATIR:
        d = {k: deger(KIP_ANA, ad, "ayni_cihaz", k) for k in MET}
        b = deger(KIP_ANA, ad, "yeni_cihaz", "makro_f1")
        dm = "—" if ad == "tam" else sayi(d["makro_f1"].mean() - tam["makro_f1"].mean())
        satir.append([et, ms(d["ikili_f1"]), ms(d["makro_f1"]), ms(d["yanlis_alarm"]), dm, ms(b)])
        for k in MET:
            v[f"{ad}_{k}"] = sayi(d[k].mean())
        v[f"{ad}_b"] = sayi(b.mean())
    h = {k: deger(KIP_ANA, "hat12", "ayni_cihaz", k) for k in MET}
    v["IKILI"] = sayi(h["ikili_f1"].mean())
    v["FPR"] = sayi(h["yanlis_alarm"].mean())
    v["MAKRO"] = sayi(h["makro_f1"].mean())
    return ("<p>Her satırda tam füzyon modelinden bir kanıt çıkarılır ve model sıfırdan eğitilir. "
            "Elektriksel kanıt iddia-tutarlılığı biçiminde ve eğitimde rastgele saldırgan iziyle "
            "kullanılır (cihaz ezberini en aza indiren sürüm, Bölüm 11.3). Test: G3, 5 tohum. "
            "Son sütun, eğitimde görülmemiş saldırgan cihazla (Test B) Makro-F1'dir.</p>"
            + tablo(["Yapı", "İkili F1", "Makro-F1", "Yanlış alarm", "Δ Makro-F1", "Makro-F1, Test B"],
                    satir, ["29%"])
            + f'<figure><img src="../model/ablasyon/{KIP_ANA}/ablasyon.png" style="width:100%">'
              "<figcaption>Şekil 3 — Ablasyon: Makro-F1 ve yanlış alarm oranı, aynı ve görülmemiş "
              "saldırgan cihazda (ortalama ± std).</figcaption></figure>")


def e3(v):
    satir = []
    for kip, ad in (("ham", "Ham iz, tek saldırgan cihazla eğitim"),
                    ("tutarlilik", "İddia-tutarlılığı, tek saldırgan cihazla eğitim"),
                    ("tutarlilik_rastgele", "İddia-tutarlılığı, eğitimde rastgele saldırgan izi")):
        a = deger(kip, "tam", "ayni_cihaz", "makro_f1")
        b = deger(kip, "tam", "yeni_cihaz", "makro_f1")
        fa = deger(kip, "tam", "yeni_cihaz", "yanlis_alarm")
        satir.append([ad, ms(a), ms(b), sayi(b.mean() - a.mean()), ms(fa)])
        v[f"e3_{kip}_a"], v[f"e3_{kip}_b"] = sayi(a.mean()), sayi(b.mean())
    o = deger(KIP_ANA, "eksi_k4", "ayni_cihaz", "makro_f1")
    satir.append(["<i>Karşılaştırma: elektriksel kanıt yok (K1+K2+K3)</i>", ms(o), ms(o), sayi(0), "—"])
    return ("<p>Tam füzyon modeli (dört kanıt) iki testte ölçülür: Test A'da saldırgan eğitimdeki "
            "cihazdır (Pi 4), Test B'de eğitimde hiç görülmemiş, slave'lere benzer MAX485 sürücülü bir "
            "cihazdır. Saldırgan cihaz her iki durumda da masum trafik (N0) gönderir.</p>"
            + tablo(["Elektriksel kanıtın kullanımı", "Makro-F1, Test A", "Makro-F1, Test B", "B − A",
                     "Yanlış alarm, Test B"], satir, ["36%"]))


def e4(v):
    d = [json.loads(p.read_text()) for p in sorted((M / "sonuclar/federe").glob("tohum_*.json"))]
    satir = []
    for k, ad in (("merkezi", "Merkezî (iki tesisin verisi tek yerde)"), ("federe", "Federe (FedAvg, ham veri paylaşılmaz)"),
                  ("yerel-A", "Yalnız Tesis A"), ("yerel-B", "Yalnız Tesis B")):
        x = [r[k] for r in d]
        satir.append([ad, " · ".join(sayi(t) for t in x), f"<b>{ms(x)}</b>"])
        v[f"f_{k.replace('-', '_')}"] = sayi(np.mean(x))
    fark = [r["federe"] - r["merkezi"] for r in d]
    v["f_fark"] = sayi(np.mean(fark))
    v["f_kazanc_a"] = sayi(np.mean([r["federe"] - r["yerel-A"] for r in d]))
    v["f_n"] = str(len(d))
    return ("<p>Tesis A'nın verisi G1, Tesis B'ninki G2; test G3 (iki tesis de görmez). Ölçüt Makro-F1.</p>"
            + tablo(["Senaryo", f"Tohum 0–{len(d) - 1}", "Ortalama ± std"], satir, ["36%"]))


def gercek(v):
    g = sorted((M / "sonuclar/gercek").glob("*.json")) if (M / "sonuclar/gercek").exists() else []
    if not g:
        return ('<div class="uyari"><b>Bu bölüm gerçek donanım kayıtlarıyla doldurulacaktır.</b> '
                "Gerçek RS-485 hattında üç oturum (G1, G2 eğitim; G3 test) aynı sıkıştırılmış saldırı "
                "programıyla alınacak, aynı etiketleme ve kalite denetiminden geçecek ve sonuçlar bu "
                "bölümde sentetik tablolardan <b>ayrı</b> verilecektir: model karşılaştırması, kanıt "
                "ablasyonu (gerçek ölçümün bulunduğu kanıtlarla), Pi 4 üzerinde çıkarım süresi ve "
                "elektriksel gözün ilk ölçümleri.</div>")
    return "".join(json.loads(p.read_text(encoding="utf-8")).get("html", "") for p in g)


def _bolum(yol):
    """Bir üreteç JSON'unun 'html' alanını döndüren doldurucu (yoksa boş metin)."""
    def f(v):
        p = M / yol
        return json.loads(p.read_text(encoding="utf-8")).get("html", "") if p.exists() else ""
    return f


def main():
    v: dict[str, str] = {}
    html = (R / "rapor_sablon.html").read_text(encoding="utf-8")
    svg = (R / "mimari.svg.html").read_text(encoding="utf-8")
    html = html.replace("MIMARI_SVG", svg)
    for anahtar, f in (("TABLO_E1", e1), ("TABLO_E2", e2), ("TABLO_E3", e3), ("TABLO_E4", e4),
                       ("TABLO_GERCEK", gercek),
                       ("TABLO_6G", _bolum("sonuclar/ag_dilimi.json")),
                       ("TABLO_ELEKTRIKSEL", _bolum("sonuclar/elektriksel_kunye.json")),
                       ("TABLO_PLAN", _bolum("sonuclar/plan_feedback.json"))):
        html = html.replace(anahtar, f(v))
    say = {}
    for g in ("G1", "G2", "G3"):
        p = KOK / "data/labeled" / f"{g}.csv"
        if p.exists():
            say[g] = f"{sum(1 for _ in open(p)) - 1:,}".replace(",", ".")
            html = html.replace(f'<span class="ph">⟨{g}⟩</span>', say[g])
    for ad in ("tartisma", "sonuc"):
        metin = (R / f"{ad}.html").read_text(encoding="utf-8").format(**v)
        html = html.replace(ad.upper() if ad != "tartisma" else "TARTISMA", metin)
    for k in ("IKILI", "FPR", "MAKRO"):
        html = html.replace(f'<span class="ph">⟨{k}⟩</span>', v[k])
    (R / "rapor.html").write_text(html, encoding="utf-8")
    pdf = KOK / "docs/rapor/Bitirme_Projesi_Raporu.pdf"
    subprocess.run([CHROME, "--headless", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={pdf}", (R / "rapor.html").as_uri()],
                   check=True, capture_output=True)
    kalan = html.count('class="ph"')
    print(f"-> {pdf}  (doldurulmamış yer tutucu: {kalan})")
    print(json.dumps(v, ensure_ascii=False, indent=0))


if __name__ == "__main__":
    main()
