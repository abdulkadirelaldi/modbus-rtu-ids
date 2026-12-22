"""Bitirme sergisi posteri: 70 x 100 cm dikey (bölüm poster kılavuzu).
    .venv/bin/python docs/poster/olustur.py   ->  poster.html, Poster_Abdulkadir_Elaldi.pdf, .png
Sentetik sayılar docs/model/sonuclar/*, gerçek veri sayıları docs/model/sonuclar/gercek/sonuc.json'dan okunur;
Pi 4 ölçümleri sonuclar/gercek/pi_olcum.json'dan; hat testi sayıları (600/600, 13,3 ms) CLAUDE.md'deki ölçümlerdir. PDF tek sayfa değilse betik HATA verir.
"""
import json
import re
import subprocess
from pathlib import Path

import numpy as np

P = Path(__file__).resolve().parent
KOK = P.parents[1]
M = KOK / "docs/model"
CHROME = next((y for y in (
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
) if Path(y).exists()), "chrome")

MAVI, MAVI2, GRI, MUREKKEP, IKINCIL = "#235C8D", "#3385C0", "#B9C3CC", "#1F2328", "#5B6470"


def deger(yapi, olcut, test="ayni_cihaz", kip="tutarlilik_rastgele"):
    d = json.loads((M / f"ablasyon/{kip}/{yapi}.json").read_text())
    return float(np.mean([r[test][olcut] for r in d["sonuc"]]))


def v(x):
    return f"{x:.3f}".replace(".", ",")


def cubuk(satirlar, ust, vurgu, genislik=1000, satir_y=46, sol=330, birim=""):
    """Yatay çubuk grafik (SVG). satirlar: [(etiket, değer)], vurgu: vurgulanacak etiketler."""
    h = satir_y * len(satirlar) + 62
    alan = genislik - sol - 110
    s = [f'<svg viewBox="0 0 {genislik} {h}" width="100%">']
    for k in (0, 0.25, 0.5, 0.75, 1.0):
        if k > ust:
            break
        x = sol + alan * k / ust
        s.append(f'<line x1="{x:.0f}" y1="10" x2="{x:.0f}" y2="{h - 44}" stroke="#E3E7EB" stroke-width="2"/>')
        s.append(f'<text x="{x:.0f}" y="{h - 12}" font-size="21" fill="{IKINCIL}" text-anchor="middle">'
                 f'{str(k).replace(".", ",")}</text>')
    for i, (et, d) in enumerate(satirlar):
        y = 18 + i * satir_y
        w = max(alan * d / ust, 3)
        renk = MAVI if et in vurgu else GRI
        kal = "700" if et in vurgu else "400"
        s.append(f'<text x="{sol - 16}" y="{y + 29}" font-size="23" font-weight="{kal}" fill="{MUREKKEP}" '
                 f'text-anchor="end">{et}</text>')
        s.append(f'<rect x="{sol}" y="{y + 6}" width="{w:.1f}" height="32" rx="4" fill="{renk}"/>')
        s.append(f'<text x="{sol + w + 12:.1f}" y="{y + 30}" font-size="23" font-weight="{kal}" '
                 f'fill="{MUREKKEP}">{v(d)}{birim}</text>')
    s.append(f'<line x1="{sol}" y1="10" x2="{sol}" y2="{h - 48}" stroke="{IKINCIL}" stroke-width="2"/>')
    s.append("</svg>")
    return "".join(s)


def duzenek_svg():
    """Şekil 1: gerçek düzenek. Kesikli = geliştirme sürüyor."""
    W, H = 1600, 400
    k = []

    def kutu(x, y, w, h, b1, b2, renk=MAVI, dolgu="#FFFFFF", kesik=False):
        cizgi = ' stroke-dasharray="14 10"' if kesik else ""
        k.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{dolgu}" stroke="{renk}" '
                 f'stroke-width="4"{cizgi}/>')
        k.append(f'<text x="{x + w / 2}" y="{y + h / 2 - 6}" font-size="30" font-weight="700" fill="{renk}" '
                 f'text-anchor="middle">{b1}</text>')
        k.append(f'<text x="{x + w / 2}" y="{y + h / 2 + 30}" font-size="23" fill="{MUREKKEP}" '
                 f'text-anchor="middle">{b2}</text>')

    hat_y = 205
    k.append(f'<line x1="40" y1="{hat_y}" x2="{W - 40}" y2="{hat_y}" stroke="{MUREKKEP}" stroke-width="10"/>')
    k.append(f'<text x="510" y="{hat_y - 14}" font-size="22" font-weight="700" fill="{MUREKKEP}" '
             f'text-anchor="middle">RS-485 hattı · Modbus RTU · 19200 8E1</text>')
    # üst sıra
    for x, b1, b2, renk in ((60, "SCADA master", "Laptop + USB-RS485", MAVI),
                            (560, "Saldırgan", "Raspberry Pi 4 + USB-RS485", "#B42318")):
        kutu(x, 58, 400, 110, b1, b2, renk)
        k.append(f'<line x1="{x + 200}" y1="168" x2="{x + 200}" y2="{hat_y}" stroke="{renk}" stroke-width="5"/>')
    kutu(1080, 58, 460, 110, "Bekçi (IDS)", "Raspberry Pi 4 · yalnız dinler", "#067647", "#ECFDF3")
    k.append(f'<line x1="1310" y1="{hat_y}" x2="1310" y2="172" stroke="#067647" stroke-width="5" '
             f'marker-end="url(#ok)"/>')
    k.append('<defs><marker id="ok" markerUnits="userSpaceOnUse" markerWidth="24" markerHeight="24" refX="12" refY="12" orient="auto">'
             '<path d="M0,0 L24,12 L0,24 z" fill="#067647"/></marker></defs>')
    k.append(f'<text x="1330" y="195" font-size="21" fill="#067647">DE = RE = GND</text>')
    # trafik ışığı
    for i, r in enumerate(("#D92D20", "#F79009", "#12B76A")):
        k.append(f'<circle cx="{1130 + i * 56}" cy="27" r="19" fill="{r}"/>')
    k.append(f'<text x="1316" y="35" font-size="22" fill="{MUREKKEP}">alarm + panel</text>')
    # alt sıra slave'ler
    for i, (b1, b2) in enumerate((("S1 · sıcaklık", "NUCLEO-F401RE"), ("S2 · pompa", "NUCLEO-F401RE"),
                                  ("S3 · tank", "NUCLEO-L152RE"))):
        x = 60 + i * 380
        kutu(x, 250, 340, 110, b1, b2 + " + MAX485")
        k.append(f'<line x1="{x + 170}" y1="{hat_y}" x2="{x + 170}" y2="250" stroke="{MAVI}" stroke-width="5"/>')
    kutu(1220, 250, 320, 110, "ESP32 · MQTT", "kablosuz 2. ölçüm yolu", "#067647", "#ECFDF3")
    k.append(f'<text x="1380" y="388" font-size="21" fill="#067647" text-anchor="middle">'
             f'çalışıyor · F407 gözü: gelecek</text>')
    return f'<svg viewBox="0 0 {W} {H}" width="100%">{"".join(k)}</svg>'


def akis_svg():
    """Şekil 2: tespit akışı."""
    adimlar = [("1 · Dinle", "pasif MAX485"), ("2 · Çöz", "çerçeve + CRC"),
               ("3 · Öznitelik", "12 × 64 pencere"), ("4 · Model", "CNN–BiGRU–dikkat"),
               ("5 · Karar", "ışık + panel")]
    W, w, ara = 1600, 280, 50
    s = [f'<svg viewBox="0 0 {W} 150" width="100%"><defs><marker id="o2" markerWidth="10" markerHeight="10" '
         f'refX="8" refY="5" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{MAVI}"/></marker></defs>']
    for i, (a, b) in enumerate(adimlar):
        x = 20 + i * (w + ara + 2)
        s.append(f'<rect x="{x}" y="8" width="{w}" height="134" rx="14" fill="{MAVI if i == 3 else "#EAF2F9"}"/>')
        renk = "#FFFFFF" if i == 3 else MAVI
        s.append(f'<text x="{x + w / 2}" y="66" font-size="30" font-weight="700" fill="{renk}" '
                 f'text-anchor="middle">{a}</text>')
        s.append(f'<text x="{x + w / 2}" y="108" font-size="24" fill="{"#FFFFFF" if i == 3 else MUREKKEP}" '
                 f'text-anchor="middle">{b}</text>')
        if i < len(adimlar) - 1:
            s.append(f'<line x1="{x + w + 6}" y1="75" x2="{x + w + ara - 6}" y2="75" stroke="{MAVI}" '
                     f'stroke-width="6" marker-end="url(#o2)"/>')
    s.append("</svg>")
    return "".join(s)


def main():
    t = json.loads((M / "sonuclar/tabanlar.json").read_text())
    cnn_ikili, cnn_fpr = deger("hat12", "ikili_f1"), deger("hat12", "yanlis_alarm")
    modeller_ikili = [("CNN–BiGRU (bizim)", cnn_ikili), ("XGBoost", t["XGBoost"]["ikili_f1"]),
                      ("Random Forest", t["RandomForest"]["ikili_f1"]),
                      ("Kural tabanlı", t["Kural tabanlı"]["ikili_f1"])]
    modeller_fpr = [("CNN–BiGRU (bizim)", cnn_fpr), ("XGBoost", t["XGBoost"]["yanlis_alarm"]),
                    ("Kural tabanlı", t["Kural tabanlı"]["yanlis_alarm"]),
                    ("Random Forest", t["RandomForest"]["yanlis_alarm"])]
    ablasyon = [("Dört kanıt (tam)", deger("tam", "makro_f1")),
                ("− K1 içerik", deger("eksi_k1", "makro_f1")),
                ("− K2 zamanlama", deger("eksi_k2", "makro_f1")),
                ("− K3 süreç fiziği", deger("eksi_k3", "makro_f1")),
                ("− K4 elektriksel iz", deger("eksi_k4", "makro_f1")),
                ("Hat öznitelikleri", deger("hat12", "makro_f1"))]
    cihaz = [("Ham iz, tek cihazla eğitim", "ham"), ("İddia tutarlılığı, tek cihaz", "tutarlilik"),
             ("İddia tutarlılığı, rastgele iz", "tutarlilik_rastgele")]
    cihaz_satir = "".join(
        f"<tr><td>{a}</td><td>{v(deger('tam', 'makro_f1', 'ayni_cihaz', k))}</td>"
        f"<td><b>{v(deger('tam', 'makro_f1', 'yeni_cihaz', k))}</b></td></tr>" for a, k in cihaz)
    fed = [json.loads(p.read_text()) for p in sorted((M / "sonuclar/federe").glob("*.json"))]
    f_mer = np.mean([d["merkezi"] for d in fed])
    f_fed = np.mean([d["federe"] for d in fed])

    fpr = dict(modeller_fpr)
    model_satir = ""
    for i, (ad, ikili) in enumerate(modeller_ikili):
        h = [ad, v(ikili), v(fpr[ad])]
        if i == 0:
            h = [f"<b>{x}</b>" for x in h]
        model_satir += "<tr>" + "".join(f"<td>{x}</td>" for x in h) + "</tr>"

    g = json.loads((M / "sonuclar/gercek/sonuc.json").read_text(encoding="utf-8"))["ham"]
    gt = g["taban"]
    pi = json.loads((M / "sonuclar/gercek/pi_olcum.json").read_text(encoding="utf-8"))

    def yuzde(x):
        return f"{100 * x:.1f}".replace(".", ",")

    sablon = (P / "poster_sablon.html").read_text(encoding="utf-8")
    alanlar = {
        "DUZENEK": duzenek_svg(), "AKIS": akis_svg(),
        "MODEL_SATIR": model_satir,
        "GRAF_ABL": cubuk(ablasyon, 0.6, {"− K1 içerik", "Hat öznitelikleri"}, sol=360, satir_y=41),
        "CIHAZ_SATIR": cihaz_satir, "IKILI": v(cnn_ikili), "FPR": v(cnn_fpr),
        "F_MER": v(f_mer), "F_FED": v(f_fed), "N_FED": str(len(fed)),
        "G_MAKRO": v(g["ana"]["makro_f1"]), "G_YAK": v(g["ana"]["yakalama"]),
        "G_FPR": v(g["ana"]["yanlis_alarm"]), "G_FPR_YUZDE": f'{100 * g["ana"]["yanlis_alarm"]:.1f}'.replace(".", ","),
        "G_RF": v(gt["RandomForest"]), "G_XGB": v(gt["XGBoost"]), "G_KURAL": v(gt["Kural tabanlı (ikili)"]),
        "FPR_YUZDE": f"{100 * cnn_fpr:.1f}".replace(".", ","),
        "G_YAK_YUZDE": yuzde(g["ana"]["yakalama"]), "G_ONCE_FPR_YUZDE": yuzde(g["ana"]["once"]["yanlis_alarm"]),
        "G_ONCE_YAK_YUZDE": yuzde(g["ana"]["once"]["yakalama"]),
        "PI_ONNX": f'{pi["onnx_cikarim_ms"]["ort"]:.2f}'.replace(".", ","),
        "PI_ALARM_ORT": f'{pi["alarm_gecikmesi_ms"]["ort"]:.0f}',
        "PI_1SN": str(pi["alarm_gecikmesi_ms"]["bir_saniye_alti_yuzde"]),
        "PI_EPIZOT": str(pi["alarm_gecikmesi_ms"]["atak_epizodu"]),
    }
    for a, b in alanlar.items():
        sablon = sablon.replace("{{" + a + "}}", b)
    assert "{{" not in sablon, sablon[sablon.index("{{"):sablon.index("{{") + 40]
    html = P / "poster.html"
    html.write_text(sablon, encoding="utf-8")
    pdf = P / "Poster_Abdulkadir_Elaldi.pdf"
    subprocess.run([CHROME, "--headless", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={pdf}", html.as_uri()], check=True, capture_output=True)
    sayfa = len(re.findall(rb"/Type\s*/Page[^s]", pdf.read_bytes()))
    assert sayfa == 1, f"Poster {sayfa} sayfa oldu: kılavuz TEK sayfa ister, metni kısalt"
    png = P / "Poster_Abdulkadir_Elaldi.png"
    # 700 x 1000 mm = 2646 x 3780 CSS px; 2x ölçekle ~190 dpi
    subprocess.run([CHROME, "--headless", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=2",
                    "--window-size=2646,3780", f"--screenshot={png}", html.as_uri()],
                   check=True, capture_output=True)
    print(pdf, png, sep="\n")


if __name__ == "__main__":
    main()
