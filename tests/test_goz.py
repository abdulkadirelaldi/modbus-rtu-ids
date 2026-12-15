"""Elektriksel göz paket ayrıştırıcısı testleri (donanımsız)."""
import numpy as np

from gateway.goz import Ayristirici, GozPaketi, paket_olustur


def _ornek(n=64, taban=2000, genlik=200, tohum=0):
    r = np.random.RandomState(tohum)
    A = (taban + genlik * np.sin(np.linspace(0, 6, n)) + r.randint(-5, 5, n)).astype("u2")
    B = (4095 - A).astype("u2")      # diferansiyel: B ≈ ters A
    return A, B


def test_round_trip():
    A, B = _ornek()
    p = paket_olustur(1, 12345, 1, A, B)
    cikan = Ayristirici().besle(p)
    assert len(cikan) == 1
    assert cikan[0].seq == 1 and cikan[0].t_us == 12345 and cikan[0].durum == 1
    assert np.array_equal(cikan[0].A, A)
    assert np.array_equal(cikan[0].B, B)


def test_coklu_paket():
    A, B = _ornek()
    akis = b"".join(paket_olustur(i, i * 10, i % 2, A, B) for i in range(5))
    cikan = Ayristirici().besle(akis)
    assert [p.seq for p in cikan] == [0, 1, 2, 3, 4]


def test_parcali_akis():
    """Paket bayt bayt gelse de toplanıp çözülmeli."""
    A, B = _ornek(n=32)
    p = paket_olustur(7, 99, 1, A, B)
    ayr = Ayristirici()
    cikan = []
    for b in range(0, len(p), 5):           # 5'er bayt besle
        cikan += ayr.besle(p[b:b + 5])
    assert len(cikan) == 1 and cikan[0].seq == 7
    assert np.array_equal(cikan[0].A, A)


def test_onundeki_cop_atilir():
    A, B = _ornek()
    p = paket_olustur(3, 1, 0, A, B)
    cikan = Ayristirici().besle(b"\x00\x11\x22rastgele" + p)
    assert len(cikan) == 1 and cikan[0].seq == 3


def test_bozuk_crc_atlanir_ve_toparlar():
    A, B = _ornek()
    kotu = bytearray(paket_olustur(1, 1, 1, A, B))
    kotu[-1] ^= 0xFF                        # CRC'yi boz
    iyi = paket_olustur(2, 2, 1, A, B)
    ayr = Ayristirici()
    cikan = ayr.besle(bytes(kotu) + iyi)
    assert [p.seq for p in cikan] == [2]    # bozuk atıldı, iyi yakalandı
    assert ayr.bozuk >= 1


def test_diferansiyel_cozulebilir():
    """Göz verisi: A-B farkı iletim sinyalini taşır (ilk ölçüm temeli)."""
    A, B = _ornek(genlik=300)
    p = Ayristirici().besle(paket_olustur(1, 0, 1, A, B))[0]
    fark = p.A.astype(int) - p.B.astype(int)
    assert fark.max() - fark.min() > 500    # belirgin diferansiyel salınım
