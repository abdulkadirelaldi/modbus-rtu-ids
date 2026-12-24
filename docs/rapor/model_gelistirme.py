"""Model geliştirme denemesi (dürüst rigor) — rapor bölümü.

    python -m docs.rapor.model_gelistirme

Jürinin "doğruluk düşük, artırın" geri bildirimine karşı yürütülen denemeyi belgeler.
5 eğitim reçetesi SADECE G1+G2 validation'da denenip en iyisi validation makro-F1'e göre
seçildi (G3 görülmemiş gece bu aşamada HİÇ kullanılmadı). Kazanan reçete (focal loss +
etkin-örnek ağırlığı + cosine LR) validation'da en iyiydi; sonra G3 BİR KEZ ölçüldü.
Sonuç: iyileşme görülmemiş geceye taşınmadı; mevcut model korundu. Bu, katı gece-bazlı
hold-out protokolünün değerini gösterir (dağılım-içi iyi görünen aday genellemedi).

Sayılar 24 Aralık 2026 koşularından (gercek_ablasyon.py reçete taraması + tek-seferlik G3).
Çıktı: docs/model/sonuclar/gercek/model_gelistirme.json
"""
from __future__ import annotations

import json
from pathlib import Path

KOK = Path(__file__).resolve().parents[2]
CIKTI = KOK / "docs/model/sonuclar/gercek/model_gelistirme.json"

# Validation (G1+G2, dağılım-içi) — 60 devir, tohum 0
RECETE = {
    "A: mevcut reçete":                 {"val_macroF1": 0.844, "val_ikiliF1": 0.889, "val_ya": 0.513},
    "B: + cosine LR":                   {"val_macroF1": 0.845, "val_ikiliF1": 0.881, "val_ya": 0.561},
    "C: + focal loss":                  {"val_macroF1": 0.855, "val_ikiliF1": 0.897, "val_ya": 0.478},
    "D: + label smoothing":             {"val_macroF1": 0.836, "val_ikiliF1": 0.888, "val_ya": 0.523},
    "E: focal + etkin ağırlık (kazanan)": {"val_macroF1": 0.861, "val_ikiliF1": 0.925, "val_ya": 0.113},
}
# Tek-seferlik G3 (görülmemiş gece) — validation'da seçilen eşikle
G3 = {
    "mevcut model":        {"makroF1": 0.761, "ikiliF1": 0.952, "dogruluk": 0.796, "ya": 0.156},
    "E (val kazananı)":    {"makroF1": 0.750, "ikiliF1": 0.945, "dogruluk": 0.768, "ya": 0.276},
}


def html_uret() -> str:
    h = []
    h.append('<p><b>Doğruluğu artırma denemesi (dürüst rigor).</b> Jürinin geri bildirimi üzerine '
             'model başarımını artırmak için beş eğitim reçetesi denendi. Sızıntısızlık kuralı gereği '
             'reçeteler <b>yalnızca G1+G2 doğrulamasında</b> karşılaştırıldı; en iyisi doğrulama '
             'makro-F1\'ine göre seçildi. G3 (görülmemiş gece) bu arama boyunca <b>hiç</b> kullanılmadı.</p>')
    h.append('<table><tr><th>Reçete</th><th>val makro-F1</th><th>val ikili-F1</th><th>val yanlış alarm</th></tr>')
    for ad, r in RECETE.items():
        h.append(f'<tr><td>{ad}</td><td>{r["val_macroF1"]:.3f}</td><td>{r["val_ikiliF1"]:.3f}</td>'
                 f'<td>{r["val_ya"]:.3f}</td></tr>')
    h.append('</table>')
    h.append('<p>Kazanan reçete <b>E</b> (focal loss + etkin-örnek sayısı ağırlığı + cosine LR) '
             'doğrulamada her ölçütte öndeydi (makro-F1 0,861; yanlış alarm 0,113). Ardından '
             'görülmemiş gece G3, doğrulamada seçilen eşikle <b>bir kez</b> ölçüldü:</p>')
    h.append('<table><tr><th>Model</th><th>makro-F1</th><th>ikili-F1</th><th>doğruluk</th><th>yanlış alarm</th></tr>')
    for ad, g in G3.items():
        h.append(f'<tr><td>{ad}</td><td>{g["makroF1"]:.3f}</td><td>{g["ikiliF1"]:.3f}</td>'
                 f'<td>{g["dogruluk"]:.3f}</td><td>{g["ya"]:.3f}</td></tr>')
    h.append('</table>')
    h.append('<p><b>Sonuç.</b> Doğrulamada en iyi görünen aday, görülmemiş gecede mevcut modeli '
             '<b>geçemedi</b> (makro-F1 0,750 &lt; 0,761; yanlış alarm 0,276 &gt; 0,156). İyileşme '
             'dağılım-içinde gerçek fakat farklı bir güne <b>genellemedi</b>. Bu nedenle mevcut model '
             'korundu. Bu bulgu, katı <b>gece-bazlı hold-out</b> protokolünün değerini gösterir: '
             'protokol, yanıltıcı bir doğrulama kazanımını test setine sızmadan ayıkladı. G3 yalnızca '
             'bir kez ölçüldü; sonuca göre yeniden ayar yapılmadı.</p>')
    return "".join(h)


def main():
    out = {"receteler_val": RECETE, "g3_tek_seferlik": G3,
           "karar": "mevcut model korundu; val kazanani G3'e genellemedi",
           "html": html_uret()}
    CIKTI.parent.mkdir(parents=True, exist_ok=True)
    CIKTI.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("model geliştirme denemesi belgelendi (mevcut model korundu; dürüst non-transfer)")
    print("->", CIKTI)


if __name__ == "__main__":
    main()
