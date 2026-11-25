from ortak.modbus_rtu import cerceve_olustur, crc_gecerli_mi, sessizlik_esikleri


def test_bilinen_istek():
    # Slave 2, FC03, register 0'dan 1 adet oku -> 02 03 00 00 00 01 84 39
    assert cerceve_olustur(2, 0x03, bytes.fromhex("00000001")) == bytes.fromhex("020300000001 8439")


def test_cevap_ve_dogrulama():
    cevap = cerceve_olustur(2, 0x03, bytes.fromhex("02004B"))   # 1 register = 75
    assert cevap.hex() == "020302004bbc73"
    assert crc_gecerli_mi(cevap)


def test_tek_bit_bozulma_yakalanir():
    cerceve = bytearray(cerceve_olustur(2, 0x05, bytes.fromhex("0000FF00")))
    cerceve[3] ^= 0x01
    assert not crc_gecerli_mi(bytes(cerceve))


def test_crc_sahteciligi_engellemez():
    # Dersin ana fikri: saldırgan veriyi değiştirip CRC'yi yeniden hesaplarsa
    # çerçeve "geçerli" görünür. CRC güvenlik sağlamaz.
    sahte = cerceve_olustur(2, 0x05, bytes.fromhex("00000000"))  # pompayı kapat
    assert crc_gecerli_mi(sahte)


def test_pymodbus_ile_ayni():
    # pymodbus CRC'yi hatta gidecek sırayla (önce düşük bayt) paketlenmiş döndürür.
    from pymodbus.framer.rtu import FramerRTU
    veri = bytes.fromhex("010400000002")
    assert FramerRTU.compute_CRC(veri).to_bytes(2, "big") == cerceve_olustur(1, 0x04, veri[2:])[-2:]


def test_sessizlik_19200():
    t15, t35 = sessizlik_esikleri(19200)
    assert abs(t35 - 2.005e-3) < 1e-5 and abs(t15 - 0.859e-3) < 1e-5
