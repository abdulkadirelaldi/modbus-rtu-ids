"""Pasif dinleyici: hattaki her çerçeveyi zaman damgasıyla kaydeder. Hiçbir şey yazmaz.

    Pi 5:  python -m gateway.dinle --port /dev/ttyAMA0 --kayit data/raw/G1
    Mac:   python -m gateway.dinle --port /tmp/hat/dinleyici --kayit data/raw/deneme
"""
from __future__ import annotations

import argparse
import csv
import signal
import time
from pathlib import Path

import serial

from ortak import harita as H
from ortak.cozucu import Cozucu

SUTUNLAR = ["t_ns", "yon", "adres", "fc", "ham", "crc_ok", "bosluk_us"]


def main() -> None:
    a = argparse.ArgumentParser()
    a.add_argument("--port", required=True)
    a.add_argument("--kayit", type=Path, required=True)
    a.add_argument("--sure", type=float, default=0)
    a.add_argument("--goster", action="store_true", help="çerçeveleri ekrana da yaz")
    p = a.parse_args()
    p.kayit.mkdir(parents=True, exist_ok=True)
    dur = False

    def kapat(*_):
        nonlocal dur
        dur = True
    signal.signal(signal.SIGTERM, kapat)
    signal.signal(signal.SIGINT, kapat)

    coz, n, bozuk = Cozucu(), 0, 0
    basla = son = time.monotonic()
    with serial.Serial(p.port, H.BAUD, parity=H.PARITE, timeout=0.002) as s, \
            open(p.kayit / "rs485.csv", "a", newline="") as f:
        s.reset_input_buffer()
        w = csv.writer(f)
        if f.tell() == 0:
            w.writerow(SUTUNLAR)
        while not dur and (not p.sure or time.monotonic() - basla < p.sure):
            veri, t = s.read(256), time.time_ns()
            for c in (coz.besle(veri, t) if veri else coz.sessizlik(t)):
                w.writerow([c.t_ns, c.yon, c.adres, c.fc, c.ham.hex(), int(c.crc_ok), c.bosluk_us])
                n += 1
                bozuk += not c.crc_ok
                if p.goster:
                    print(f"{c.yon:6s} {c.ham.hex(' ')}", flush=True)
            if time.monotonic() - son > 1:
                son = time.monotonic()
                f.flush()
    print(f"dinleyici: {n} cerceve, {bozuk} bozuk -> {p.kayit/'rs485.csv'}")


if __name__ == "__main__":
    main()
