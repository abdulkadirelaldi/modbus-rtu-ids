"""Modbus RTU çerçeve araçları (Ders 1).

Projenin "protokol adaptörü" katmanının en alt parçası. Ağ geçidi, saldırı aracı
ve etiketleme betiği bu modülü ortak kullanır; böylece CRC ve çerçeve kuralı tek
yerde tanımlı olur.

Çerçeve:  [adres 1B][fonksiyon 1B][veri 0..252B][CRC 2B, önce DÜŞÜK bayt]
"""

from __future__ import annotations

# CRC-16/MODBUS sabitleri.
# 0xA001, standart polinom 0x8005'in bit sırası ters çevrilmiş halidir.
# Modbus baytları seri hatta en düşük bit önce gönderdiği için CRC de
# "sağa kayan" (yansıtılmış) biçimde hesaplanır.
CRC_BASLANGIC = 0xFFFF
CRC_POLINOM = 0xA001


def crc16(veri: bytes) -> int:
    """Verilen baytların Modbus CRC-16 değerini döndürür (0..0xFFFF)."""
    crc = CRC_BASLANGIC
    for bayt in veri:
        crc ^= bayt                      # baytı CRC'nin alt 8 bitine kat
        for _ in range(8):               # her bit için bir adım
            if crc & 1:                  # dışarı düşecek bit 1 ise
                crc = (crc >> 1) ^ CRC_POLINOM
            else:
                crc >>= 1
    return crc


def cerceve_olustur(adres: int, fonksiyon: int, veri: bytes = b"") -> bytes:
    """Adres + fonksiyon + veri'ye CRC ekleyip gönderilmeye hazır çerçeve üretir."""
    govde = bytes([adres, fonksiyon]) + veri
    crc = crc16(govde)
    return govde + bytes([crc & 0xFF, crc >> 8])   # Modbus: önce düşük bayt


def crc_gecerli_mi(cerceve: bytes) -> bool:
    """CRC dahil bütün çerçevenin CRC'si 0 ise çerçeve sağlamdır."""
    return len(cerceve) >= 4 and crc16(cerceve) == 0


def karakter_suresi(baud: int, bit_sayisi: int = 11) -> float:
    """Bir karakterin hatta kalma süresi (saniye).

    8E1 = 1 başlangıç + 8 veri + 1 parite + 1 durma = 11 bit.
    """
    return bit_sayisi / baud


def sessizlik_esikleri(baud: int) -> tuple[float, float]:
    """(t1.5, t3.5) süreleri, saniye.

    Spesifikasyon (Modbus over Serial Line V1.02, 2.5.1.1): 19200 baud'un
    ÜSTÜNDE sabit 750 µs ve 1.75 ms kullanılır; altında karakter süresinden
    hesaplanır.
    """
    if baud > 19200:
        return 750e-6, 1750e-6
    t = karakter_suresi(baud)
    return 1.5 * t, 3.5 * t
