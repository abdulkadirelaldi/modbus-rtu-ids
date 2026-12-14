"""SCADA master'ı: üç slave'i sorgular, seviyeye göre pompayı yönetir. HP laptopta çalışır.

    Windows:  python -m testbed.master --port COM5
    Mac:      python -m testbed.master --port /tmp/hat/master
"""
from __future__ import annotations

import argparse
import csv
import random
import time
from pathlib import Path

from pymodbus.client import ModbusSerialClient
from pymodbus.exceptions import ModbusException

from ortak import harita as H

SENARYO_PERIYOT = {"sakin": 0.5, "yogun": 0.2, "mudahale": 0.5}


class Master:
    def __init__(self, port: str, kayit: Path | None):
        self.c = ModbusSerialClient(port, baudrate=H.BAUD, parity=H.PARITE, stopbits=1,
                                    timeout=0.15, retries=0)
        if not self.c.connect():
            raise SystemExit(f"Port açılamadı: {port}")
        self.hata = self.toplam = 0
        self.pompa: bool | None = None
        self.f = None
        if kayit:
            kayit.mkdir(parents=True, exist_ok=True)
            self.f = open(kayit / "master.csv", "a", newline="")
            self.w = csv.writer(self.f)
            if self.f.tell() == 0:
                self.w.writerow(["t_ns", "olay", "deger"])

    def yaz_log(self, olay: str, deger) -> None:
        if self.f:
            self.w.writerow([time.time_ns(), olay, deger])
            self.f.flush()

    def _dene(self, olay: str, islev, *a, **k):
        self.toplam += 1
        try:
            # Geç gelen ya da sahte bir cevabın artığı sonraki işlemi bozmasın
            if self.c.socket:
                self.c.socket.reset_input_buffer()
            c = islev(*a, **k)
            if not c.isError():
                return c
            self.yaz_log(olay, "ISTISNA")
        except ModbusException:
            self.yaz_log(olay, "HATA")
            self.c.connect()
        self.hata += 1
        return None

    def oku(self, slave: int, reg: int, adet: int, olay: str) -> list[int] | None:
        c = self._dene(olay, self.c.read_input_registers, reg, count=adet, device_id=slave)
        if c is None or len(c.registers) < adet:
            return None
        self.yaz_log(olay, " ".join(map(str, c.registers)))
        return c.registers

    def pompa_yaz(self, acik: bool) -> None:
        if self._dene("pompa_yaz", self.c.write_coil, H.S2_COIL_POMPA, acik, device_id=2):
            self.pompa = acik
            self.yaz_log("pompa_yaz", int(acik))

    def hiz_yaz(self, hiz: int) -> None:
        if self._dene("hiz_yaz", self.c.write_register, H.S2_HR_HIZ, hiz, device_id=2):
            self.yaz_log("hiz_yaz", hiz)


def main() -> None:
    a = argparse.ArgumentParser()
    a.add_argument("--port", required=True)
    a.add_argument("--senaryo", choices=[*SENARYO_PERIYOT, "gece"], default="sakin",
                   help="gece: iki saatte bir sakin/yoğun/müdahale arasında geçer")
    a.add_argument("--periyot", type=float, help="saniye; senaryonun periyodunu ezer")
    a.add_argument("--sure", type=float, default=0, help="saniye; 0 = Ctrl+C'ye kadar")
    a.add_argument("--kayit", type=Path, help="klasör, örn. data/raw/G1")
    a.add_argument("--tohum", type=int)
    p = a.parse_args()
    m, r = Master(p.port, p.kayit), random.Random(p.tohum)
    basla = sonraki = time.monotonic()
    son_ekran = 0.0
    sic = akim = sev = None
    try:
        while not p.sure or time.monotonic() - basla < p.sure:
            gecen = time.monotonic() - basla
            sen = ["sakin", "yogun", "mudahale"][int(gecen // 7200) % 3] if p.senaryo == "gece" else p.senaryo
            sic = m.oku(1, 0, 2, "sicaklik") or sic
            akim = m.oku(2, 0, 1, "akim") or akim
            sev = m.oku(3, 0, 1, "seviye") or sev
            if sev:                                   # kontrol döngüsü: 35..70 arası
                if sev[0] < 350 and m.pompa is not True:
                    m.pompa_yaz(True)
                elif sev[0] > 700 and m.pompa is not False:
                    m.pompa_yaz(False)
                elif akim and m.pompa is not None and (akim[0] > 20) != m.pompa:
                    m.pompa = None                    # pompa bizim bıraktığımız gibi değil
            if sen == "mudahale" and r.random() < 0.01:
                m.hiz_yaz(r.randrange(60, 101, 5))
            if time.monotonic() - son_ekran > 1 and sic and akim and sev:
                son_ekran = time.monotonic()
                print(f"\rsicaklik {sic[0]/10:5.1f} C | pompa {'ACIK  ' if akim[0] > 20 else 'KAPALI'}"
                      f" {akim[0]/100:4.2f} A | seviye {sev[0]/10:5.1f} % | hata {m.hata}/{m.toplam}   ",
                      end="", flush=True)
            sonraki += p.periyot or SENARYO_PERIYOT[sen]
            kalan = sonraki - time.monotonic()
            if kalan > 0:
                time.sleep(kalan)
            else:
                sonraki = time.monotonic()
    except KeyboardInterrupt:
        pass
    print(f"\nbitti: {m.toplam} islem, {m.hata} hata (%{100*m.hata/max(1, m.toplam):.2f})")


if __name__ == "__main__":
    main()
