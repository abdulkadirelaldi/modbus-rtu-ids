"""Trafik ışığı testi (Pi 5): yeşil -> sarı -> kırmızı sırayla 1'er sn yanar, 3 tur.

    .venv/bin/python -m kurulum.isik_testi
Lamba yanmıyorsa: modül GND'si pin 9'da mı, G=GPIO22 (pin 15), Y=GPIO27 (pin 13),
R=GPIO17 (pin 11) doğru mu? 'SAHTE mod' yazıyorsa GPIO kütüphanesi yüklenemedi.
"""
import time

from gateway.trafik import TrafikIsigi

t = TrafikIsigi()
print("GPIO:", "GERÇEK" if t.gercek else "SAHTE mod (Pi değil ya da kütüphane yok)")
for _ in range(3):
    for d in ("normal", "supheli", "saldiri"):
        print(" ", d)
        t.ayarla(d)
        time.sleep(1)
t.kapat()
