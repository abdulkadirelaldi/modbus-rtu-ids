"""Canva şablonuna konacak gerçek-veri görselleri: Tablo 1 (eşik öncesi/sonrası) ve model karşılaştırma grafiği.

Sayılar docs/model/sonuclar/gercek/sonuc.json'dan okunur (elle sayı yazılmaz).
Çıktı: docs/poster/canva/tablo1.png, model_karsilastirma.png, ablasyon_canva.png (2x çözünürlük).
Ölçüler 70x100 cm posterin (2646x3780 Canva birimi) sütunlarına göredir; görsel içi yazılar
kılavuzdaki 18 pt alt sınırının üstünde kalır (1 birim = 0,75 pt).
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
    """HTML'i 2x ölçekle PNG'ye basar; alttaki boş beyazı kırpar."""
    from PIL import Image, ImageChops
    f = P / "canva" / f"_{ad}.html"
    f.write_text(html, encoding="utf-8")
    cikti = P / "canva" / (ad + ".png")
    subprocess.run([CHROME, "--headless", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=2",
                    f"--window-size={w},{h}", f"--screenshot={cikti}", f.as_uri()],
                   check=True, capture_output=True)
    f.unlink()
    im = Image.open(cikti).convert("RGB")
    kutu = ImageChops.difference(im, Image.new("RGB", im.size, "white")).getbbox()
    if kutu and kutu[3] < im.height - 4:
        im.crop((0, 0, im.width, kutu[3] + 4)).save(cikti)


STIL = """<style>*{margin:0;box-sizing:border-box}body{font-family:Arial,Helvetica,sans-serif;background:#fff;color:#1d1d1f}</style>"""

# Ölçüler (Canva birimi = CSS px). Sol sütun 910, sağ sütun 1476 genişliğinde.
TABLO_W = 910
MODEL_W, MODEL_H = 1476, 486
ABL_W, ABL_H = 1100, 419

# Tablo 1
satirlar = [("Makro-F1 (15 sınıf) ↑", o["makro_f1"], a["makro_f1"]),
            ("Yanlış alarm ↓", o["yanlis_alarm"], a["yanlis_alarm"]),
            ("Saldırı yakalama ↑", o["yakalama"], a["yakalama"]),
            ("Normal trafiği doğru tanıma ↑", o["normal_recall"], a["normal_recall"])]
esik = f"{a['esik']:.2f}".replace(".", ",")
tablo = STIL + f"""<style>table{{width:{TABLO_W}px;border-collapse:collapse;font-size:30px}}
th{{background:{MAVI};color:#fff;padding:9px 14px;text-align:right}}th:first-child{{text-align:left}}
td{{padding:7px 14px;text-align:right;border-bottom:2px solid #d9e3ee}}td:first-child{{text-align:left}}
tr:nth-child(odd) td{{background:#f3f7fb}} td.b{{font-weight:700;color:{MAVI}}}</style>
<table><tr><th>G3 testi (görülmemiş gece)</th><th>Eşiksiz</th><th>Eşikli (b = {esik})</th></tr>"""
for ad, x, y in satirlar:
    tablo += f"<tr><td>{ad}</td><td>{v(x)}</td><td class=b>{v(y)}</td></tr>"
tablo += "</table>"
bas(tablo, "tablo1", TABLO_W, 400)

# Model karşılaştırması: tek seri, doğrudan değer etiketi
modeller = [("CNN–BiGRU (bizim)", a["makro_f1"], True), ("Random Forest", t["RandomForest"], False),
            ("XGBoost", t["XGBoost"], False), ("Kural tabanlı*", t["Kural tabanlı (ikili)"], False)]
sol, sag, ust = 330, MODEL_W - 120, 62
sy = (MODEL_H - ust - 44) / 4
olcek = (sag - sol) / 0.8
svg = f'<svg width="{MODEL_W}" height="{MODEL_H}" font-family="Arial">'
svg += f'<text x="0" y="34" font-size="32" font-weight="700" fill="{MAVI}">Model karşılaştırması · G3 Makro-F1</text>'
for k in [0, 0.2, 0.4, 0.6, 0.8]:
    x = sol + k * olcek
    svg += f'<line x1="{x}" y1="{ust}" x2="{x}" y2="{ust + 4 * sy}" stroke="#e3e8ee" stroke-width="2"/>'
    svg += f'<text x="{x}" y="{ust + 4 * sy + 32}" font-size="26" fill="#5b6572" text-anchor="middle">{str(k).replace(".", ",")}</text>'
for i, (ad, d, biz) in enumerate(modeller):
    y = ust + i * sy + (sy - 50) / 2
    w = d * olcek
    renk = MAVI if biz else "#a9b6c4"
    svg += f'<text x="{sol - 16}" y="{y + 36}" font-size="30" text-anchor="end" fill="#1d1d1f" font-weight="{700 if biz else 400}">{ad}</text>'
    svg += f'<path d="M{sol},{y} h{w - 6} a6,6 0 0 1 6,6 v38 a6,6 0 0 1 -6,6 h-{w - 6} z" fill="{renk}"/>'
    svg += f'<text x="{sol + w + 12}" y="{y + 36}" font-size="30" font-weight="{700 if biz else 400}" fill="#1d1d1f">{v(d)}</text>'
svg += "</svg>"
bas(STIL + svg, "model_karsilastirma", MODEL_W, MODEL_H)

# Ablasyon: SENTETİK veri, 5 tekrar ortalaması (olustur.deger ile aynı kaynak)
import sys
sys.path.insert(0, str(P))
from olustur import deger  # noqa: E402

abl = [("Dört kanıt (tam)", deger("tam", "makro_f1"), False), ("− K1 içerik", deger("eksi_k1", "makro_f1"), True),
       ("− K2 zamanlama", deger("eksi_k2", "makro_f1"), False), ("− K3 süreç fiziği", deger("eksi_k3", "makro_f1"), False),
       ("− K4 elektriksel iz", deger("eksi_k4", "makro_f1"), False), ("Hat öznitelikleri", deger("hat12", "makro_f1"), True)]
sol, sag, ust = 290, ABL_W - 100, 58
sy = (ABL_H - ust - 6) / 6
olcek = (sag - sol) / 0.6
svg = f'<svg width="{ABL_W}" height="{ABL_H}" font-family="Arial">'
svg += f'<text x="0" y="32" font-size="30" font-weight="700" fill="{MAVI}">Hangi kanıt ne katıyor? · Makro-F1</text>'
svg += f'<text x="{ABL_W - 6}" y="32" font-size="26" font-weight="700" fill="#93370D" text-anchor="end">SENTETİK VERİ</text>'
for k in [0, 0.2, 0.4, 0.6]:
    x = sol + k * olcek
    svg += f'<line x1="{x}" y1="{ust}" x2="{x}" y2="{ust + 6 * sy}" stroke="#e3e8ee" stroke-width="2"/>'
for i, (ad, d, vur) in enumerate(abl):
    y = ust + i * sy + (sy - 36) / 2
    w = d * olcek
    svg += f'<text x="{sol - 14}" y="{y + 28}" font-size="28" text-anchor="end" fill="#1d1d1f" font-weight="{700 if vur else 400}">{ad}</text>'
    svg += f'<rect x="{sol}" y="{y}" width="{w}" height="36" rx="5" fill="{MAVI if vur else "#a9b6c4"}"/>'
    svg += f'<text x="{sol + w + 10}" y="{y + 28}" font-size="28" font-weight="{700 if vur else 400}" fill="#1d1d1f">{v(d)}</text>'
svg += "</svg>"
bas(STIL + svg, "ablasyon_canva", ABL_W, ABL_H)
print("tamam")
