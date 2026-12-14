"""Donanımsız RS-485 hattı: bir ucun yazdığını diğer bütün uçlar duyar (Mac/Linux).

socat yalnız iki ucu bağlar; bizde master, slave'ler, dinleyici ve saldırgan aynı
hatta. Bayt süresi ve çakışma da taklit edilir: iki uç aynı anda yazarsa baytlar bozulur.

    python -m testbed.sanal_hat            ->  /tmp/hat/master, slave, dinleyici, saldirgan
"""
from __future__ import annotations

import argparse
import heapq
import os
import pty
import random
import select
import time
import tty

from ortak.harita import BAUD
from ortak.modbus_rtu import karakter_suresi


def calistir(adlar: list[str], klasor: str, baud: int) -> None:
    os.makedirs(klasor, exist_ok=True)
    ct = karakter_suresi(baud)
    uclar: dict[int, str] = {}
    for ad in adlar:
        ana, uc = pty.openpty()
        tty.setraw(uc)                            # uc açık kalır: port kapanınca hat düşmesin
        yol = os.path.join(klasor, ad)
        if os.path.lexists(yol):
            os.unlink(yol)
        os.symlink(os.ttyname(uc), yol)
        os.set_blocking(ana, False)
        uclar[ana] = ad
        print(f"{ad:10s} {yol}", flush=True)

    bos_an = dict.fromkeys(uclar, 0.0)            # her ucun bir sonraki yazabileceği an
    kuyruk: list[list] = []                       # [bitis, sira, kaynak_fd, bayt, bozuk]
    sira = 0
    while True:
        simdi = time.monotonic()
        bekle = min(0.5, max(0.0, kuyruk[0][0] - simdi)) if kuyruk else 0.5
        for fd in select.select(list(uclar), [], [], bekle)[0]:
            try:
                veri = os.read(fd, 1024)
            except OSError:
                continue
            t = max(time.monotonic(), bos_an[fd])
            for bayt in veri:
                olay = [t + ct, sira, fd, bayt, False]
                for diger in kuyruk:              # çakışma: iki kaynağın bayt aralığı örtüşüyor
                    if diger[2] != fd and abs(diger[0] - olay[0]) < ct:
                        diger[4] = olay[4] = True
                heapq.heappush(kuyruk, olay)
                sira += 1
                t += ct
            bos_an[fd] = t
        simdi = time.monotonic()
        while kuyruk and kuyruk[0][0] <= simdi:
            _, _, kaynak, bayt, bozuk = heapq.heappop(kuyruk)
            if bozuk:
                bayt ^= random.randint(1, 255)
            for fd in uclar:
                if fd != kaynak:
                    try:
                        os.write(fd, bytes([bayt]))
                    except BlockingIOError:       # o ucu kimse okumuyor, tampon dolu
                        pass


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--uclar", nargs="+", default=["master", "slave", "dinleyici", "saldirgan"])
    a.add_argument("--klasor", default="/tmp/hat")
    a.add_argument("--baud", type=int, default=BAUD)
    p = a.parse_args()
    try:
        calistir(p.uclar, p.klasor, p.baud)
    except KeyboardInterrupt:
        pass
