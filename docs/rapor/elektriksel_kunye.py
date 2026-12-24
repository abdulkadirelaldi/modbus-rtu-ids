"""Elektriksel iz (K4, STM32F407) rapor bölümü — yöntem + dürüst durum + gelecek iş.

    python -m docs.rapor.elektriksel_kunye

Bu kanıt katmanı için GERÇEK ÖLÇÜM YOKTUR (firmware derlendi ama donanıma yüklenmedi).
Bu dosya ölçüm uydurmaz; yalnızca yöntemi, doğrulanmış durumu ve gelecek işi belgeler.
Doğrulanan gerçekler: firmware arm-gcc ile derlendi; Pi alıcısı donanımsız 6/6 test geçer
(tests/test_goz.py); kablolama (gerilim bölücü) kılavuzu depoda (firmware/stm32/goz/OKU_GOZ.md).
Çıktı: docs/model/sonuclar/elektriksel_kunye.json -> {"html": "..."}
"""
from __future__ import annotations

import json
from pathlib import Path

KOK = Path(__file__).resolve().parents[2]
CIKTI = KOK / "docs/model/sonuclar/elektriksel_kunye.json"


def html_uret() -> str:
    h = []
    h.append('<p><b>K4 — elektriksel iz (cihaz parmak izi).</b> Dört kanıt katmanının dördüncüsü, '
             'çerçeveyi gönderen cihazın <b>fiziksel/analog imzasıdır</b>. Bir saldırgan protokolü '
             'kusursuz taklit etse bile (doğru CRC, adres, fonksiyon kodu, zamanlama), vericisinin '
             'yükselme/düşme süreleri, gerilim seviyeleri ve A/B diferansiyel dalga biçimi meşru '
             'cihazınkinden farklıdır. Bu, protokolün üstünde <b>cihaz düzeyinde köken doğrulaması</b> '
             'sağlar: "bu çerçeveyi fiziksel olarak kim gönderdi?"</p>')
    h.append('<p><b>Yöntem.</b> Bir STM32F407 Discovery, RS-485 A ve B hatlarını bir gerilim bölücüyle '
             '(10k/15k → 0–3,3 V) örnekler. <b>Çift eşzamanlı ADC</b> (ADC1_IN1 + ADC2_IN2), bir zamanlayıcı '
             '(TIM2 TRGO) ile tel başına ≈1,5 MHz\'de tetiklenir; DMA dairesel kipte iki örneği tek 32-bit '
             'kelimede paketler. İletim anında yüksek hızlı pencere yakalanır (boş hat atlanır → bant '
             'genişliği korunur) ve USB CDC ile bekçi Pi\'ye akıtılır. Pi tarafı (<code>gateway/goz.py</code>) '
             'kayıpsız akışı ayrıştırır; <code>model/goz_analiz.py</code> yakalamaları zaman damgasından '
             'çerçevelerle eşler ve verici başına ayrışmaya bakar.</p>')
    h.append('<p><b>Çıkarılacak parmak-izi öznitelikleri:</b> yükselme/düşme süresi, aşım (overshoot) ve '
             'çınlama, bit-süresi sapması, A/B diferansiyel dengesizliği ve boştan-sürüşe geçiş kenarının '
             'şekli. Bu analog ayrıntılar verici sürücü/transceiver\'ına özgüdür ve protokol katmanında '
             '(CRC/adres/zamanlama) görünmez; böylece protokolü kusursuz taklit eden bir cihaz bile '
             'fiziksel imzasıyla ayırt edilebilir.</p>')
    h.append('<p><b>Tasarım notu — gerilim bölücü (deneysel bulgu).</b> Dokunuş hattı yüklememek için '
             '<b>yüksek empedanslı (kΩ)</b> olmalıdır: RS-485 sonlandırması 120 Ω, bias dirençleri ~kΩ '
             'düzeyindedir, bu yüzden düşük değerli (yüzlerce Ω) bir bölücü hattı aşırı yükleyip <b>canlı '
             'Modbus haberleşmesini bozabilir</b>. 24 Aralık denemesinde elde yalnız 270/680 Ω bulunduğundan '
             '(hem aşırı yük hem yetersiz 0,72 bölme oranı) canlı bench riske atılmamış, ölçüm uygun kΩ '
             'çiftine (ör. 10k/15k, 5 V hattı için ~0,6 oran) ertelenmiştir.</p>')
    h.append('<p><b>Durum (dürüst).</b></p>')
    h.append('<table><tr><th>Bileşen</th><th>Durum</th></tr>'
             '<tr><td>F407 firmware (ADC/DMA/USB köprü kodu)</td><td>Tasarlandı ve <b>derlendi</b> '
             '(arm-gcc); henüz donanıma <b>yüklenmedi</b></td></tr>'
             '<tr><td>Pi alıcısı + ayrıştırıcı (<code>gateway/goz.py</code>)</td>'
             '<td>Gerçeklendi; donanımsız <b>6/6 test geçiyor</b> (<code>tests/test_goz.py</code>)</td></tr>'
             '<tr><td>Kablolama (gerilim bölücü)</td><td>Belgelendi (<code>firmware/stm32/goz/OKU_GOZ.md</code>)</td></tr>'
             '<tr><td>Gerçek elektriksel ölçüm</td><td><b>Yok</b> — ilk ölçüm oturumu gelecek çalışma</td></tr>'
             '</table>')
    h.append('<p><b>Dört-kanıt çerçevesindeki yeri.</b> K4, gerçek gece kayıtlarında bulunmadığından '
             'gerçek veri ablasyonunda "ölçülmedi" olarak işaretlenir; katkısı yalnız sentetik ablasyonda '
             '(K4 simüle) ayrı raporlanır. Diğer üç kanıt (K1 içerik, K2 zamanlama, K3 süreç fiziği) '
             'gerçek veride ölçülmüştür.</p>')
    h.append('<div class="not"><b>Gelecek çalışma.</b> F407\'nin ST-LINK ile programlanması, gerilim '
             'bölücünün hatta ortak toprakla bağlanması ve bir ilk ölçüm oturumu: "meşru ana birimin '
             'sinyali ile saldırgan cihazın sinyali ayırt edilebiliyor mu?" sorusunun gerçek veriyle '
             'yanıtlanması. Firmware ve alıcı hazır olduğundan bu, doğrudan sıradaki adımdır.</div>')
    return "".join(h)


def main():
    out = {
        "durum": {
            "firmware_derlendi": True,
            "firmware_yuklendi": False,
            "alici_test": "6/6 (tests/test_goz.py)",
            "gercek_olcum": False,
        },
        "html": html_uret(),
    }
    CIKTI.parent.mkdir(parents=True, exist_ok=True)
    CIKTI.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("elektriksel iz bolumu yazildi (yontem + durum + gelecek is; olcum yok)")
    print("->", CIKTI)


if __name__ == "__main__":
    main()
