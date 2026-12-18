"""Dört kanıt: hangi öznitelik hangi kanıttan gelir + elektriksel/kablosuz kanıt sütunları.

Füzyon modeli her çerçeve için 16 öznitelik görür:
    0-11 : model/ozellik.py (hattan çözülen Modbus çerçevesi)
    12-13: elektriksel göz (F407, verici cihazın analog izi)
    14-15: kablosuz çapraz kontrol (ESP32/MQTT ile ölçülen aynı fiziksel büyüklük)

KANITLAR sözlüğü ablasyonun temelidir: bir kanıtı "çıkarmak" = o sütunları sıfırlamak
(ölçeklemeden sonra; yani bilgi taşımayan sabit) ve modeli YENİDEN eğitmek.

------------------------------------------------------------------------------
SENTETİK KANIT — VARSAYIMLAR (rapora aynen geçer; gerçek ölçümle değiştirilecek)
------------------------------------------------------------------------------
Sanal hatta analog sinyal ve ESP32 yok. Bu iki kanıt, etiketli kayıttaki "verici"
(çerçeveyi fiziksel olarak kim gönderdi) ve gerçek slave cevaplarından aşağıdaki
açık varsayımlarla üretilir. Sonuçlar "sentetik" diye ayrı raporlanır.

Elektriksel göz (diferansiyel genlik V, kenar yükselme süresi ns):
  * Master ve saldırgan aynı model USB-RS485 (Waveshare FT232RNL) kullanır ->
    izleri BİRBİRİNE ÇOK YAKIN (fark ≈ 1,5 σ). Göz sahte KOMUTU zor ayırır.
  * Slave'ler 5 V MAX485 sürer -> genlik yüksek, kenar hızlı. Saldırgan bir slave
    taklidi yaptığında (sahte cevap) göz bunu kolay görür.
  * Çerçeve başına gürültü + gece boyu yavaş sıcaklık kayması; çakışan (CRC bozuk)
    çerçevede ölçüm bozulur.
  * saldirgan="rastgele": eğitimde her 30 s'lik dilimde saldırgan izi geniş bir
    aralıktan yeniden çekilir (domain randomization) -> model tek cihaza bağlanamaz.
  * "yeni_cihaz": eğitimde hiç görülmemiş, MAX485'li bir saldırgan (slave'lere
    benzeyen iz). Cihaz-bağımsızlık testinde kullanılır: model cihazı ezberlediyse
    burada çöker.
Göz kipi (goz_kip):
  * "ham": öznitelik = ölçülen izin kendisi. Danışman uyarısının sınaması: model
    saldırgan CİHAZI ezberleyebilir (görülmemiş cihazda çöker).
  * "tutarlilik" (varsayılan): öznitelik = ölçülen iz ile çerçevenin İDDİA ETTİĞİ
    göndericinin kayıtlı izi arasındaki uzaklık (istek -> master, adres N'den cevap ->
    slave N). Meşru cihazların izi kurulum günü bir kez ölçülür (kayıt). Model hiçbir
    saldırgan cihazı tanımaz; yalnız "iz, iddiaya uymuyor" bilgisini görür.
Kablosuz (ESP32 -> MQTT, 1 Hz):
  * Yalnız S2 (pompa akımı) ve S3 (tank seviyesi) için kablosuz sensör var;
    S1 sıcaklık kablosuz ölçülmez (gerçek düzenekteki gibi).
  * Kablosuz değer = o adresin en son GERÇEK slave cevabı (1 s örnekleme, sıfır
    dereceden tutma) + sensör gürültüsü. Fark = |Modbus değeri − kablosuz değer|.
"""
from __future__ import annotations

import math

import numpy as np

from model.ozellik import OZELLIK_SAYISI

KANIT_EK = 4                                  # 12-15
TOPLAM_OZELLIK = OZELLIK_SAYISI + KANIT_EK    # 16

KANITLAR: dict[str, list[int]] = {
    "K1 içerik":      [0, 1, 2, 3, 4, 5, 7, 8],   # yön, CRC, adres, FC, uzunluk, yük
    "K2 zamanlama":   [6, 11],                    # hat sessizliği, ritim değişimi
    "K3 süreç fiziği": [9, 10, 14, 15],           # değer, değer kayması, kablosuz tutarlılık
    "K4 elektriksel": [12, 13],                   # verici cihazın analog izi
}

# (ortalama genlik V, ortalama kenar ns)
CIHAZ_IZI = {
    "master":     (1.95, 48.0),   # Waveshare #1
    "pi4":        (1.88, 50.0),   # Waveshare #2 (aynı model -> yakın iz)
    "slave1":     (2.42, 30.0),   # MAX485 @5 V, farklı kablo boyları
    "slave2":     (2.36, 31.0),
    "slave3":     (2.48, 29.0),
    "yeni_cihaz": (2.40, 31.0),   # görülmemiş saldırgan: MAX485 modüllü
}
GENLIK_SIGMA, KENAR_SIGMA = 0.05, 3.0
KABLOSUZ = {2: (50.0, 3.0), 3: (100.0, 8.0)}   # adres -> (ölçek, gürültü σ) — ×100 A, ×10 %


def _deger16(ham: str) -> int | None:
    b = bytes.fromhex(ham)
    if len(b) >= 7 and b[1] == 4 and b[2] >= 2:
        return int.from_bytes(b[3:5], "big")
    return None


RASTGELE_ARALIK = ((1.60, 2.60), (25.0, 60.0))   # eğitimde saldırgan izi önseli (V, ns)
RASTGELE_OTURUM_S = 30.0                          # her 30 s'lik dilimde yeni bir "saldırgan cihaz"


def iddia_edilen(yon: str, adres: int) -> str:
    """Çerçevenin kendi içeriğine göre göndereni KİM olmalı?"""
    if yon == "cevap" and f"slave{adres}" in CIHAZ_IZI:
        return f"slave{adres}"
    return "master"


def sentetik_kanit(satirlar: list[dict], tohum: int = 0,
                   saldirgan: str = "pi4", goz_kip: str = "tutarlilik") -> np.ndarray:
    """(N, 4) kanıt sütunları: [göz genlik, göz kenar, kablosuz fark, kablosuz var]."""
    r = np.random.RandomState(tohum)
    N = len(satirlar)
    K = np.zeros((N, KANIT_EK), dtype=np.float32)

    # gece boyu yavaş kayma (sıcaklık): her cihaz için rastgele yürüyüş, ~dakikalık
    kayma: dict[str, float] = {k: r.normal(0, 0.02) for k in CIHAZ_IZI}
    gercek_son: dict[int, int] = {}            # adres -> son gerçek slave değeri
    rastgele_iz: dict[int, tuple[float, float]] = {}
    CIHAZ_IZI_YEREL = dict(CIHAZ_IZI)
    kayma["_rastgele"] = 0.0
    kablosuz_son: dict[int, tuple[int, float]] = {}   # adres -> (örnek zamanı s, değer)

    for i, s in enumerate(satirlar):
        t = int(s["t_ns"]) / 1e9
        v = s.get("verici", "")
        adres = int(s["adres"])
        if v == "saldirgan_cihaz" and saldirgan == "rastgele":
            # Eğitimde çok sayıda farklı saldırgan cihaz: model tek bir cihaza bağlanamaz.
            dilim = int(t // RASTGELE_OTURUM_S)
            if dilim not in rastgele_iz:
                rastgele_iz[dilim] = (r.uniform(*RASTGELE_ARALIK[0]), r.uniform(*RASTGELE_ARALIK[1]))
            cihaz = "_rastgele"
            CIHAZ_IZI_YEREL["_rastgele"] = rastgele_iz[dilim]
        elif v == "saldirgan_cihaz":
            cihaz = saldirgan
        elif v == "slave":
            cihaz = f"slave{adres}" if f"slave{adres}" in CIHAZ_IZI else "slave1"
        else:
            cihaz = "master"

        # --- elektriksel göz ---
        for k in kayma:
            kayma[k] += r.normal(0, 0.0005)
        g0, e0 = CIHAZ_IZI_YEREL[cihaz]
        genlik = g0 + kayma[cihaz] + r.normal(0, GENLIK_SIGMA)
        kenar = e0 + r.normal(0, KENAR_SIGMA)
        if s["crc_ok"] in ("0", 0):            # çakışma: iki sürücü üst üste
            genlik += r.normal(0, 0.3)
            kenar += r.normal(0, 10)
        if goz_kip == "ham":
            K[i, 0] = (genlik - 2.2) / 0.5
            K[i, 1] = (kenar - 40.0) / 20.0
        else:
            g_k, e_k = CIHAZ_IZI[iddia_edilen(s["yon"], adres)]   # kurulum günü kaydı
            K[i, 0] = math.tanh(abs(genlik - g_k) / (4 * GENLIK_SIGMA))
            K[i, 1] = math.tanh(abs(kenar - e_k) / (4 * KENAR_SIGMA))

        # --- kablosuz çapraz kontrol ---
        deger = _deger16(s["ham"]) if s["yon"] == "cevap" else None
        if deger is not None and v == "slave" and s["crc_ok"] in ("1", 1):
            gercek_son[adres] = deger
        if adres in KABLOSUZ and adres in gercek_son:
            saniye = int(t)
            if adres not in kablosuz_son or kablosuz_son[adres][0] != saniye:
                olcek, sig = KABLOSUZ[adres]
                kablosuz_son[adres] = (saniye, gercek_son[adres] + r.normal(0, sig))
        if deger is not None and adres in KABLOSUZ and adres in kablosuz_son:
            olcek, _ = KABLOSUZ[adres]
            fark = abs(deger - kablosuz_son[adres][1]) / olcek
            K[i, 2] = math.tanh(fark)
            K[i, 3] = 1.0
    return K
