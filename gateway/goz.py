"""Elektriksel göz — Pi tarafı alıcı + paket ayrıştırıcı.

F407 (elektriksel göz), RS-485 A/B tellerini çift eşzamanlı ADC ile örnekler ve
USB CDC (sanal COM) üzerinden paketler gönderir. Bu modül o paketleri çözer,
zaman damgasıyla ham diske yazar ve çerçevelerle eşleştirilebilir kayıt üretir.

Paket biçimi (küçük-endian):
    [0xA5 0x5A]  sihir (2B)
    [seq]        u16   artan paket sayacı
    [t_us]       u32   MCU zaman damgası (µs)
    [n]          u16   örnek sayısı (A ve B her biri n adet)
    [durum]      u8    0=boş hat anlık, 1=iletim (aktif)
    [rezerv]     u8
    [A...]       u16×n PA1 (tel A) 12-bit ADC 0..4095
    [B...]       u16×n PA2 (tel B)
    [crc16]      u16   başlık+veri Modbus CRC
Başlık 12 bayt; gövde 2·n·2 bayt; sonda 2 bayt CRC.

    Pi 5:  python -m gateway.goz --port /dev/ttyACM0 --kayit data/raw/G1
"""
from __future__ import annotations

import struct
from dataclasses import dataclass

import numpy as np

from ortak.modbus_rtu import crc16

SIHIR = b"\xA5\x5A"
BASLIK = struct.Struct("<2sHIHBB")   # sihir, seq, t_us, n, durum, rezerv
BASLIK_BOY = BASLIK.size             # 12


@dataclass
class GozPaketi:
    seq: int
    t_us: int
    durum: int
    A: np.ndarray        # (n,) uint16
    B: np.ndarray        # (n,) uint16
    t_ns: int = 0        # Pi duvar saati (alındığı an), eşleştirme için


def paket_olustur(seq: int, t_us: int, durum: int,
                  A: np.ndarray, B: np.ndarray) -> bytes:
    """Test/simülasyon için: geçerli (CRC'li) bir paket üretir."""
    n = len(A)
    gov = BASLIK.pack(SIHIR, seq, t_us, n, durum, 0)
    gov += np.asarray(A, dtype="<u2").tobytes()
    gov += np.asarray(B, dtype="<u2").tobytes()
    c = crc16(gov)
    return gov + bytes([c & 0xFF, c >> 8])


class Ayristirici:
    """Akan baytları biriktirip tam paketleri çıkarır (sihre göre hizalanır)."""

    def __init__(self, azami_n: int = 8192):
        self._tampon = bytearray()
        self.azami_n = azami_n
        self.bozuk = 0

    def besle(self, veri: bytes, t_ns: int = 0) -> list[GozPaketi]:
        self._tampon += veri
        cikan: list[GozPaketi] = []
        while True:
            i = self._tampon.find(SIHIR)
            if i < 0:
                # sihir yok: son baytı sakla (sihir sınıra bölünmüş olabilir)
                if len(self._tampon) > 1:
                    del self._tampon[:-1]
                break
            if i > 0:
                del self._tampon[:i]          # sihirden önceki çöpü at
            if len(self._tampon) < BASLIK_BOY:
                break
            _, seq, t_us, n, durum, _ = BASLIK.unpack_from(self._tampon)
            if n == 0 or n > self.azami_n:     # bozuk başlık: 1 bayt kaydır
                self.bozuk += 1
                del self._tampon[:2]
                continue
            toplam = BASLIK_BOY + 4 * n + 2
            if len(self._tampon) < toplam:
                break                          # paket henüz tamamlanmadı
            govde = bytes(self._tampon[:toplam - 2])
            gelen = self._tampon[toplam - 2] | (self._tampon[toplam - 1] << 8)
            if crc16(govde) != gelen:
                self.bozuk += 1
                del self._tampon[:2]           # CRC tutmadı: kaydır, yeniden dene
                continue
            o = BASLIK_BOY
            A = np.frombuffer(self._tampon, "<u2", n, o).copy()
            B = np.frombuffer(self._tampon, "<u2", n, o + 2 * n).copy()
            cikan.append(GozPaketi(seq, t_us, durum, A, B, t_ns))
            del self._tampon[:toplam]
        return cikan


def dosyadan_oku(yol: str) -> list[GozPaketi]:
    """Ham .bin kaydını okuyup paketlere çevirir."""
    with open(yol, "rb") as f:
        return Ayristirici().besle(f.read())


def main() -> None:
    import argparse
    import time
    from pathlib import Path
    import serial
    from ortak import harita as H

    a = argparse.ArgumentParser()
    a.add_argument("--port", required=True, help="ör. /dev/ttyACM0")
    a.add_argument("--kayit", type=Path, required=True)
    a.add_argument("--sure", type=float, default=0)
    p = a.parse_args()
    p.kayit.mkdir(parents=True, exist_ok=True)

    ayr = Ayristirici()
    n_paket = aktif = 0
    basla = son = time.monotonic()
    ham = open(p.kayit / "goz.bin", "ab")       # her şeyi ham sakla (kayıpsız)
    with serial.Serial(p.port, baudrate=2_000_000, timeout=0.01) as s:
        s.reset_input_buffer()
        while not p.sure or time.monotonic() - basla < p.sure:
            veri = s.read(4096)
            if not veri:
                continue
            ham.write(veri)
            for pk in ayr.besle(veri, time.time_ns()):
                n_paket += 1
                aktif += pk.durum
            if time.monotonic() - son > 1:
                son = time.monotonic()
                ham.flush()
                print(f"goz: {n_paket} paket ({aktif} aktif), bozuk {ayr.bozuk}", flush=True)
    ham.close()
    print(f"goz bitti: {n_paket} paket -> {p.kayit/'goz.bin'}")


if __name__ == "__main__":
    main()
