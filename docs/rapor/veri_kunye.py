"""Veri kümesi künyesi: kökeni (nasıl üretildi) + istatistikleri rapor bölümüne döker.

    python -m docs.rapor.veri_kunye

Jürinin "veri setini sen mi oluşturdun, nasıl?" sorusuna somut cevap: üretim hattı
(testbed → saldırı aracı → kayıt → etiketleme → kalite denetimi) ve gerçek sayılar.
Sadece okur/sayar; hiçbir şey eğitmez. Çıktı:
    docs/model/sonuclar/gercek/veri_kunye.json   -> {"html": "...", ... ham sayılar}
"""
from __future__ import annotations

import csv
import html
import json
from collections import Counter
from pathlib import Path

from model.ozellik import SINIFLAR
from model.veri import hazirla

KOK = Path(__file__).resolve().parents[2]
VERI = KOK / "data/labeled_gercek"
CIKTI = KOK / "docs/model/sonuclar/gercek/veri_kunye.json"
AILELER = [s for s in SINIFLAR if s != "normal"]
KATMAN = {"Ağ / protokol": ["C1", "C2", "C3", "C4", "C5", "C6", "C7"],
          "Fiziksel / sensör": ["S2", "S4", "S5", "S6", "S7"],
          "Gizli / birleşik": ["X1", "X2"]}
ACIKLAMA = {"C1": "sel (flood)", "C2": "sahte komut", "C3": "replay", "C4": "sahte cevap",
            "C5": "keşif/tarama", "C6": "biçimsiz çerçeve", "C7": "yayın istismarı",
            "S2": "yavaş kayma (drift)", "S4": "ani sıçrama (spike)", "S5": "donuk/takılı",
            "S6": "sabit sapma (bias)", "S7": "salınım", "X1": "düşük-hızlı gizli (low-and-slow)",
            "X2": "eşzamanlı koordineli"}


def _taban(e: str) -> str:
    return e[:-len("_etkilenmis")] if e.endswith("_etkilenmis") else e


def gece_stat(g: str) -> dict:
    rows = list(csv.DictReader(open(VERI / f"{g}.csv", newline="")))
    tns = [int(r["t_ns"]) for r in rows if r["t_ns"].isdigit()]
    etk = Counter(_taban(r["etiket"]) for r in rows)
    n = len(rows)
    return {
        "cerceve": n,
        "sure_dk": (max(tns) - min(tns)) / 1e9 / 60 if len(tns) > 1 else 0.0,
        "istek": sum(1 for r in rows if r["yon"] == "istek"),
        "cevap": sum(1 for r in rows if r["yon"] == "cevap"),
        "crc_yuzde": 100 * sum(1 for r in rows if r.get("crc_ok") == "1") / n if n else 0.0,
        "etkilenmis": sum(1 for r in rows if r["etiket"].endswith("_etkilenmis")),
        "normal": etk.get("normal", 0),
        "aile": {a: etk.get(a, 0) for a in AILELER},
    }


def html_uret(k: dict) -> str:
    g = k["geceler"]
    s = []
    s.append('<p><b>Veri kümesinin oluşturulması (özgün veri).</b> Bu kapsamda, üç kanıt katmanını '
             '(ağ, fizik, gizli) birlikte barındıran gerçek bir RS-485 / Modbus RTU saldırı kümesi hazır '
             'olarak bulunmadığından, veri kümesi tümüyle kurduğumuz gerçek donanım düzeneğinde üretilmiştir. '
             'Üretim hattının her adımı depoda yürütülebilir kod olarak mevcuttur ve tekrar üretilebilir '
             '(sabit tohum):</p>')
    s.append('<ol>'
             '<li><b>Normal trafik:</b> bir ana birim (master) RS-485 hattındaki üç STM32 köleyi '
             '(S1 sıcaklık, S2 pompa, S3 tank) sürekli sorgular (<code>testbed/master.py</code> + slave '
             'firmware).</li>'
             '<li><b>Saldırı üretimi:</b> ikinci bir cihaz 14 saldırı ailesini hatta enjekte eder ve '
             'gönderdiği her çerçeveyi, her olayın başlangıç/bitişini zaman damgasıyla loglar '
             '(<code>saldiri/kablolu.py</code>; ayrıca kablosuz MQTT katmanı için '
             '<code>saldiri/kablosuz.py</code>). Saldırgan cihaz, modelin cihazı ezberlememesi için masum '
             '(N0) okumalar da yapar.</li>'
             '<li><b>Kayıt:</b> pasif bir dinleyici hattaki tüm çerçeveleri zaman damgasıyla kaydeder, '
             'hiçbir şey yazmaz (<code>gateway/dinle.py</code>).</li>'
             '<li><b>Etiketleme:</b> kayıt ile saldırı logu zaman damgasından eşleştirilerek her çerçeveye '
             'etiket atanır; saldırı penceresindeki meşru çerçeveler <i>_etkilenmiş</i> olarak işaretlenir '
             '(<code>saldiri/etiketle.py</code>).</li>'
             '<li><b>Kalite denetimi:</b> her ailenin hatta eşleştiği, bozuk çerçeve &lt; %1 ve en uzun '
             'sessizlik &lt; 1 s koşulları doğrulanır (<code>saldiri/kalite.py</code>).</li>'
             '<li><b>Öznitelik + pencere:</b> her çerçeveden 12 öznitelik çıkarılır, 64 çerçevelik kayan '
             'pencereler oluşturulur (<code>model/ozellik.py</code>).</li>'
             '</ol>')
    # Gece tablosu
    s.append(f'<p>Gerçek hatta <b>üç ayrı oturum</b> kaydedilmiştir (toplam <b>{k["toplam_cerceve"]:,} '
             'çerçeve</b>); her oturumda 14 ailenin tümü bulunur. G1+G2 eğitim, G3 hiç görülmeden testtir.</p>'
             .replace(",", "."))
    s.append('<table><tr><th>Oturum</th><th>Çerçeve</th><th>Süre</th><th>İstek/Cevap</th>'
             '<th>CRC geçerli</th><th>Normal</th><th>Rol</th></tr>')
    rol = {"G1": "eğitim (yoğun)", "G2": "eğitim (sakin)", "G3": "test (müdahale)"}
    for ad in ("G1", "G2", "G3"):
        if ad in g:
            r = g[ad]
            s.append(f'<tr><td><b>{ad}</b></td><td>{r["cerceve"]:,}</td><td>~{r["sure_dk"]:.0f} dk</td>'
                     f'<td>{r["istek"]:,}/{r["cevap"]:,}</td><td>%{r["crc_yuzde"]:.1f}</td>'
                     f'<td>{r["normal"]:,}</td><td>{rol[ad]}</td></tr>'.replace(",", "."))
    s.append('</table>')
    # Aile tablosu (katmanlı)
    s.append('<p><b>Saldırı kataloğu: 3 katman, 14 aile</b> (üç gece toplamı, çerçeve sayısı). '
             'Fiziksel saldırıların hedefi (S1/S2/S3) turdan tura döndürülerek her slave hem eğitimde hem '
             'testte görülür.</p>')
    s.append('<table><tr><th>Katman</th><th>Aile</th><th>Tür</th><th>Çerçeve (3 gece)</th></tr>')
    for katman, aileler in KATMAN.items():
        for i, a in enumerate(aileler):
            kat = f'<td rowspan="{len(aileler)}">{html.escape(katman)}</td>' if i == 0 else ""
            s.append(f'<tr>{kat}<td><b>{a}</b></td><td>{html.escape(ACIKLAMA[a])}</td>'
                     f'<td>{k["toplam_aile"][a]:,}</td></tr>'.replace(",", "."))
    s.append('</table>')
    b = k["pencere_bolme"]
    s.append(f'<p>Modelleme için 64 çerçevelik pencereler: <b>{b["egitim"]:,}</b> eğitim, '
             f'<b>{b["dogrulama"]:,}</b> doğrulama (G1+G2\'den ayrılan), <b>{b["test_G3"]:,}</b> test '
             '(G3, görülmemiş). Tüm bölme ve karıştırma sabit tohumla tekrar üretilebilir.</p>'
             .replace(",", "."))
    return "".join(s)


def main():
    geceler = {g: gece_stat(g) for g in ("G1", "G2", "G3") if (VERI / f"{g}.csv").exists()}
    toplam_aile = {a: sum(geceler[g]["aile"][a] for g in geceler) for a in AILELER}
    d = hazirla([VERI / "G1.csv", VERI / "G2.csv"], [VERI / "G3.csv"])
    kunye = {
        "geceler": geceler,
        "toplam_aile": toplam_aile,
        "toplam_cerceve": sum(geceler[g]["cerceve"] for g in geceler),
        "aile_sayisi": len([a for a in AILELER if toplam_aile[a]]),
        "pencere_bolme": {"egitim": len(d["Xtr"]), "dogrulama": len(d["Xval"]),
                          "test_G3": len(d["Xte"])},
    }
    kunye["html"] = html_uret(kunye)
    CIKTI.parent.mkdir(parents=True, exist_ok=True)
    CIKTI.write_text(json.dumps(kunye, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"toplam {kunye['toplam_cerceve']} cerceve, {kunye['aile_sayisi']}/14 aile")
    print("pencere:", kunye["pencere_bolme"])
    print("->", CIKTI)


if __name__ == "__main__":
    main()
