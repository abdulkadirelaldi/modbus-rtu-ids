"""Canva şablonuna konacak gerçek-veri görselleri: Tablo 1 (eşik öncesi/sonrası) ve model karşılaştırma grafiği.

Sayılar docs/model/sonuclar/gercek/sonuc.json'dan okunur (elle sayı yazılmaz).
Çıktı: docs/poster/canva/tablo1.png, model_karsilastirma.png (2x çözünürlük).
"""
import json
import subprocess
from pathlib import Path

P = Path(__file__).resolve().parent
M = P.parent / "model"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
MAVI = "#235c8d"

g = json.loads((M / "sonuclar/gercek/sonuc.json").read_text(encoding="utf-8"))["ham"]
a, o, t = g["ana"], g["ana"]["once"], g["taban"]


def v(x):
    return f"{x:.3f}".replace(".", ",")


def bas(html, ad, w, h):
    f = P / "canva" / f"_{ad}.html"
    f.write_text(html, encoding="utf-8")
    subprocess.run([CHROME, "--headless", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=2",
                    f"--window-size={w},{h}", f"--screenshot={P / 'canva' / (ad + '.png')}", f.as_uri()],
                   check=True, capture_output=True)
    f.unlink()


STIL = """<style>*{margin:0;box-sizing:border-box}body{font-family:Arial,Helvetica,sans-serif;background:#fff;color:#1d1d1f}</style>"""

# Tablo 1 — 1060 x 214 (Canva birimi)
satirlar = [("Makro-F1 (15 sınıf) ↑", o["makro_f1"], a["makro_f1"]),
            ("Yanlış alarm ↓", o["yanlis_alarm"], a["yanlis_alarm"]),
            ("Saldırı yakalama ↑", o["yakalama"], a["yakalama"]),
            ("Normal trafiği doğru tanıma ↑", o["normal_recall"], a["normal_recall"])]
tablo = STIL + f"""<style>table{{width:1060px;border-collapse:collapse;font-size:27px}}
th{{background:{MAVI};color:#fff;padding:6px 16px;text-align:right}}th:first-child{{text-align:left}}
td{{padding:4px 16px;text-align:right;border-bottom:2px solid #d9e3ee}}td:first-child{{text-align:left}}
tr:nth-child(odd) td{{background:#f3f7fb}} td.b{{font-weight:700;color:{MAVI}}}</style>
<table><tr><th>G3 testi (görülmemiş gece)</th><th>Eşiksiz</th><th>Eşikli (b = {a['esik']:.2f})</th></tr>""".replace(
    "(b = 0.75)", "(b = 0,75)")
for ad, x, y in satirlar:
    tablo += f"<tr><td>{ad}</td><td>{v(x)}</td><td class=b>{v(y)}</td></tr>"
tablo += "</table>"
bas(tablo, "tablo1", 1060, 214)

# Model karşılaştırması — 930 x 420 (Canva birimi), tek seri, doğrudan değer etiketi
modeller = [("CNN–BiGRU (bizim)", a["makro_f1"], True), ("Random Forest", t["RandomForest"], False),
            ("XGBoost", t["XGBoost"], False), ("Kural tabanlı*", t["Kural tabanlı (ikili)"], False)]
sol, sag, ust, sy = 290, 830, 56, 80
olcek = (sag - sol) / 0.8
svg = f'<svg width="930" height="420" font-family="Arial">'
svg += f'<text x="0" y="30" font-size="30" font-weight="700" fill="{MAVI}">Model karşılaştırması · G3 Makro-F1</text>'
for i, k in enumerate([0, 0.2, 0.4, 0.6, 0.8]):
    x = sol + k * olcek
    svg += f'<line x1="{x}" y1="{ust}" x2="{x}" y2="{ust + 4 * sy}" stroke="#e3e8ee" stroke-width="2"/>'
    svg += f'<text x="{x}" y="{ust + 4 * sy + 30}" font-size="24" fill="#6b7785" text-anchor="middle">{str(k).replace(".", ",")}</text>'
for i, (ad, d, biz) in enumerate(modeller):
    y = ust + i * sy + 14
    w = d * olcek
    renk = MAVI if biz else "#a9b6c4"
    svg += f'<text x="{sol - 14}" y="{y + 36}" font-size="27" text-anchor="end" fill="#1d1d1f" font-weight="{700 if biz else 400}">{ad}</text>'
    svg += f'<path d="M{sol},{y} h{w - 6} a6,6 0 0 1 6,6 v40 a6,6 0 0 1 -6,6 h-{w - 6} z" fill="{renk}"/>'
    svg += f'<text x="{sol + w + 10}" y="{y + 36}" font-size="28" font-weight="{700 if biz else 400}" fill="#1d1d1f">{v(d)}</text>'
svg += "</svg>"
bas(STIL + svg, "model_karsilastirma", 930, 420)
# Ablasyon — SENTETİK veri, 5 tekrar ortalaması (olustur.deger ile aynı kaynak), 1000 x 300
import sys
sys.path.insert(0, str(P))
from olustur import deger  # noqa: E402

abl = [("Dört kanıt (tam)", deger("tam", "makro_f1"), False), ("− K1 içerik", deger("eksi_k1", "makro_f1"), True),
       ("− K2 zamanlama", deger("eksi_k2", "makro_f1"), False), ("− K3 süreç fiziği", deger("eksi_k3", "makro_f1"), False),
       ("− K4 elektriksel iz", deger("eksi_k4", "makro_f1"), False), ("Hat öznitelikleri", deger("hat12", "makro_f1"), True)]
sol, sag, ust, sy = 270, 900, 44, 40
olcek = (sag - sol) / 0.6
svg = '<svg width="1000" height="300" font-family="Arial">'
svg += f'<text x="0" y="28" font-size="28" font-weight="700" fill="{MAVI}">Hangi kanıt ne katıyor? · Makro-F1</text>'
svg += '<text x="992" y="28" font-size="22" font-weight="700" fill="#93370D" text-anchor="end">SENTETİK VERİ</text>'
for k in [0, 0.2, 0.4, 0.6]:
    x = sol + k * olcek
    svg += f'<line x1="{x}" y1="{ust}" x2="{x}" y2="{ust + 6 * sy}" stroke="#e3e8ee" stroke-width="2"/>'
for i, (ad, d, vur) in enumerate(abl):
    y = ust + i * sy + 6
    w = d * olcek
    svg += f'<text x="{sol - 12}" y="{y + 22}" font-size="24" text-anchor="end" fill="#1d1d1f" font-weight="{700 if vur else 400}">{ad}</text>'
    svg += f'<rect x="{sol}" y="{y}" width="{w}" height="28" rx="4" fill="{MAVI if vur else "#a9b6c4"}"/>'
    svg += f'<text x="{sol + w + 8}" y="{y + 22}" font-size="24" font-weight="{700 if vur else 400}" fill="#1d1d1f">{v(d)}</text>'
svg += "</svg>"
bas(STIL + svg, "ablasyon_canva", 1000, 300)
print("tamam")
