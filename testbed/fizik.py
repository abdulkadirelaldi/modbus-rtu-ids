"""Küçük tesisin fiziği. STM32 firmware'i (firmware/stm32/tesis.c) aynı denklemleri kullanır."""
from __future__ import annotations

import random


class Tesis:
    def __init__(self, tohum: int | None = None):
        self.r = random.Random(tohum)
        self.pompa = True
        self.hiz = 80            # %
        self.seviye = 50.0       # %
        self.sicaklik = 24.0     # C
        self.alarm = 60.0
        self.esik = 85.0

    def ilerle(self, dt: float) -> None:
        giren = 1.0 * self.hiz / 100 if self.pompa else 0.0         # %/s
        cikan = 0.35 * (max(self.seviye, 0) / 50) ** 0.5
        self.seviye = min(100.0, max(0.0, self.seviye + dt * (giren - cikan)))
        isinma = 0.30 * self.hiz / 100 if self.pompa else 0.0       # C/s
        self.sicaklik += dt * (isinma - 0.015 * (self.sicaklik - 22.0))

    def sicaklik_reg(self) -> int:
        return round((self.sicaklik + self.r.gauss(0, 0.05)) * 10)

    def nem_reg(self) -> int:
        return round((48 - 0.4 * (self.sicaklik - 22) + self.r.gauss(0, 0.1)) * 10)

    def akim_reg(self) -> int:
        a = 0.6 + 2.4 * self.hiz / 100 if self.pompa else 0.0
        return max(0, round((a + self.r.gauss(0, 0.01)) * 100))

    def seviye_reg(self) -> int:
        return min(1000, max(0, round((self.seviye + self.r.gauss(0, 0.05)) * 10)))
