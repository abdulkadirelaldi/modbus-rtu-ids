"""Üç slave'i tek portta taklit eder: 1 sıcaklık, 2 pompa, 3 tank.

    python -m testbed.slave_sim --port /tmp/hat/slave
Gerçek kartlarla karışık test: yalnız eksik olanları çalıştır (--adres 2 3).
"""
from __future__ import annotations

import argparse
import random
import time

import serial

from ortak import harita as H
from ortak.cozucu import Cozucu
from ortak.modbus_rtu import cerceve_olustur
from testbed.fizik import Tesis


def istisna(adres: int, fc: int, kod: int) -> bytes:
    return cerceve_olustur(adres, fc | 0x80, bytes([kod]))


def cevapla(ham: bytes, t: Tesis) -> bytes | None:
    """8 baytlık sağlam isteğe slave'in cevabı. Yayına (adres 0) cevap verilmez."""
    adres, fc = ham[0], ham[1]
    reg, deger = int.from_bytes(ham[2:4], "big"), int.from_bytes(ham[4:6], "big")
    ir = {1: [t.sicaklik_reg, t.nem_reg], 2: [t.akim_reg], 3: [t.seviye_reg]}[adres]
    hr = {1: ("alarm", 10), 2: ("hiz", 1), 3: ("esik", 10)}[adres]
    if fc == 4:
        if deger < 1 or reg + deger > len(ir):
            return istisna(adres, fc, 2)
        veri = b"".join(f().to_bytes(2, "big") for f in ir[reg:reg + deger])
        return cerceve_olustur(adres, 4, bytes([len(veri)]) + veri)
    if fc == 3:
        if (reg, deger) != (0, 1):
            return istisna(adres, fc, 2)
        return cerceve_olustur(adres, 3, b"\x02" + round(getattr(t, hr[0]) * hr[1]).to_bytes(2, "big"))
    if fc == 6:
        if reg != 0:
            return istisna(adres, fc, 2)
        if deger > (100 if adres == 2 else 1000):
            return istisna(adres, fc, 3)
        setattr(t, hr[0], deger / hr[1])
        return ham
    if fc in (1, 5) and adres == 2:
        if reg != 0 or (fc == 1 and deger != 1):
            return istisna(adres, fc, 2)
        if fc == 1:
            return cerceve_olustur(2, 1, bytes([1, int(t.pompa)]))
        if deger not in (H.ACIK, H.KAPALI):
            return istisna(adres, fc, 3)
        t.pompa = deger == H.ACIK
        return ham
    return istisna(adres, fc, 1)


def main() -> None:
    a = argparse.ArgumentParser()
    a.add_argument("--port", required=True)
    a.add_argument("--adres", type=int, nargs="+", default=[1, 2, 3])
    a.add_argument("--gecikme-ms", type=float, default=20, help="isteğin sonundan cevaba kadar")
    a.add_argument("--tohum", type=int)
    p = a.parse_args()
    tesis, cozucu = Tesis(p.tohum), Cozucu()
    rast = random.Random(p.tohum)
    son = time.monotonic()
    with serial.Serial(p.port, H.BAUD, parity=H.PARITE, timeout=0.002) as s:
        print(f"slave {p.adres} hazır: {p.port}", flush=True)
        while True:
            veri = s.read(256)
            simdi = time.monotonic()
            if simdi - son >= 0.1:
                tesis.ilerle(simdi - son)
                son = simdi
            for c in cozucu.besle(veri, time.time_ns()):
                if c.crc_ok and c.adres in p.adres and len(c.ham) == 8:
                    cevap = cevapla(c.ham, tesis)
                    if cevap:
                        time.sleep((p.gecikme_ms + rast.uniform(-2, 2)) / 1000)
                        s.write(cevap)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
