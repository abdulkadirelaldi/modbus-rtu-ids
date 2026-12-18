"""model/kanit.py: kanıt grupları ve sentetik kanıt sütunlarının beklenen davranışı."""
import numpy as np

from model.kanit import KANITLAR, TOPLAM_OZELLIK, sentetik_kanit
from ortak.modbus_rtu import cerceve_olustur


def _cevap(adres, deger):
    return cerceve_olustur(adres, 4, b"\x02" + deger.to_bytes(2, "big")).hex()


def _satir(t, yon, adres, ham, verici, crc="1"):
    return {"t_ns": str(int(t * 1e9)), "yon": yon, "adres": str(adres), "fc": "4",
            "ham": ham, "crc_ok": crc, "verici": verici}


def test_gruplar_ayrik_ve_tam():
    hepsi = sorted(i for g in KANITLAR.values() for i in g)
    assert hepsi == list(range(TOPLAM_OZELLIK))          # her sütun tam bir kanıtta


def test_kablosuz_yalniz_s2_s3_ve_sahte_cevapta_buyur():
    s = []
    for k in range(20):                                   # gerçek slave3 cevapları ~%50
        s.append(_satir(k * 0.5, "cevap", 3, _cevap(3, 500), "slave"))
    s.append(_satir(10.2, "cevap", 3, _cevap(3, 900), "saldirgan_cihaz"))   # sahte %90
    s.append(_satir(10.4, "cevap", 1, _cevap(1, 240), "slave"))             # S1: kablosuz yok
    K = sentetik_kanit(s, tohum=0)
    assert K[-1, 3] == 0 and K[-1, 2] == 0               # S1 kapsanmıyor
    assert K[-2, 3] == 1 and K[-2, 2] > 0.9              # sahte cevap -> büyük fark
    assert np.all(K[5:20, 2] < 0.5)                      # gerçek cevaplar tutarlı


def test_goz_saldirgan_mastera_yakin_slavelere_uzak():
    s = ([_satir(i, "istek", 1, "00", "master") for i in range(200)]
         + [_satir(200 + i, "istek", 1, "00", "saldirgan_cihaz") for i in range(200)]
         + [_satir(400 + i, "cevap", 1, "00", "slave") for i in range(200)])
    K = sentetik_kanit(s, tohum=1, goz_kip="ham")
    m, a, sl = K[:200, 0].mean(), K[200:400, 0].mean(), K[400:, 0].mean()
    assert abs(m - a) < abs(sl - a) / 3                  # sahte komut zor, sahte cevap kolay


def test_goz_tutarlilik_sahte_cevapta_buyuk_gercekte_kucuk():
    gercek = [_satir(i, "cevap", 2, _cevap(2, 50), "slave") for i in range(100)]
    sahte = [_satir(100 + i, "cevap", 2, _cevap(2, 50), "saldirgan_cihaz") for i in range(100)]
    K = sentetik_kanit(gercek + sahte, tohum=2)          # varsayılan: tutarlılık
    assert K[:100, 0].mean() < 0.5 < K[100:, 0].mean()
    # görülmemiş MAX485'li saldırgan slave'e benzer: tutarlılık onu zor yakalar (dürüst sınır)
    K2 = sentetik_kanit(gercek + sahte, tohum=2, saldirgan="yeni_cihaz")
    assert K2[100:, 0].mean() < K[100:, 0].mean()
