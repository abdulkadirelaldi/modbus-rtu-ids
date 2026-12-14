"""Çözücü (çerçeve bölme) ve slave cevabı testleri."""
from ortak.cozucu import Cozucu, aday_uzunluklar
from ortak.modbus_rtu import cerceve_olustur
from testbed.fizik import Tesis
from testbed.slave_sim import cevapla


def besle_hepsi(coz, cerceveler, bosluk_ns=30_000_000):
    """Çerçeveleri aralarında t3.5'ten büyük boşlukla besler, çıkanları toplar."""
    cikan, t = [], 1_000_000_000
    for c in cerceveler:
        cikan += coz.besle(c, t)
        t += bosluk_ns
        cikan += coz.sessizlik(t)                    # aradaki sessizlik kalıntıyı kapatır
        t += bosluk_ns
    return cikan


def test_istek_cevap_yon():
    coz = Cozucu()
    istek = cerceve_olustur(2, 4, bytes.fromhex("00000001"))
    cevap = cerceve_olustur(2, 4, bytes.fromhex("02012c"))
    c = besle_hepsi(coz, [istek, cevap])
    assert len(c) == 2
    assert c[0].yon == "istek" and c[0].crc_ok and c[0].adres == 2 and c[0].fc == 4
    assert c[1].yon == "cevap" and c[1].crc_ok


def test_yazma_istek_ve_echo_cevap():
    # FC06: istek ve cevap aynı baytlar; yön sıraya göre ayrılır.
    coz = Cozucu()
    cmd = cerceve_olustur(2, 6, bytes.fromhex("00000050"))
    c = besle_hepsi(coz, [cmd, cmd])
    assert [x.yon for x in c] == ["istek", "cevap"]


def test_parcali_teslim_tek_cerceve():
    # Bayt bayt gelse bile tek çerçeve çıkar, ikiye bölünmez.
    coz = Cozucu()
    istek = cerceve_olustur(1, 4, bytes.fromhex("00000002"))
    cikan, t = [], 1_000_000_000
    for b in istek:
        cikan += coz.besle(bytes([b]), t)
        t += 100_000                                 # 0,1 ms: t3.5'ten küçük
    cikan += coz.sessizlik(t + 5_000_000)
    assert len(cikan) == 1 and cikan[0].crc_ok and cikan[0].ham == istek


def test_bozuk_cerceve_crc():
    coz = Cozucu()
    bozuk = bytearray(cerceve_olustur(1, 4, bytes.fromhex("00000001")))
    bozuk[3] ^= 0x20
    c = besle_hepsi(coz, [bytes(bozuk)])
    assert len(c) == 1 and not c[0].crc_ok and c[0].yon == "bozuk"


def test_cop_baytindan_sonra_saglam_cerceve():
    # Bias'sız hattın çöpü + sağlam çerçeve: sağlam olan yine yakalanmalı.
    coz = Cozucu()
    istek = cerceve_olustur(3, 4, bytes.fromhex("00000001"))
    c = besle_hepsi(coz, [b"\x00\xff\xf8" + istek])
    assert any(x.crc_ok and x.ham == istek for x in c)


def test_istisna_cerceve():
    assert aday_uzunluklar(bytes([2, 0x84])) == [5]


def test_slave_okuma_cevabi():
    t = Tesis(tohum=1)
    istek = cerceve_olustur(3, 4, bytes.fromhex("00000001"))
    cevap = cevapla(istek, t)
    assert cevap[0] == 3 and cevap[1] == 4 and cevap[2] == 2


def test_slave_pompa_yazma():
    t = Tesis(tohum=1)
    t.pompa = True
    kapat = cerceve_olustur(2, 5, bytes.fromhex("00000000"))
    cevap = cevapla(kapat, t)
    assert cevap == kapat and t.pompa is False


def test_slave_bilinmeyen_adres_cevapsiz_degil():
    # Adres 9 bizim slave değil; sim yalnız --adres listesindekilere bakar,
    # ama cevapla() çağrılırsa istisna döner (gerçekte çağrılmaz).
    t = Tesis(tohum=1)
    istek = cerceve_olustur(1, 99, b"")
    cevap = cevapla(istek, t)
    assert cevap[1] == 99 | 0x80 and cevap[2] == 1      # 1 = ILLEGAL FUNCTION
