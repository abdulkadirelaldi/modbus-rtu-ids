"""Trafik ışığı: bekçinin kararını fiziksel LED'lerle gösterir.

Pi 5 pinleri (BCM):  yeşil=22 (normal) · sarı=27 (şüphe) · kırmızı=17 (saldırı)
Mac'te / Pi dışında RPi.GPIO yoksa sahte moda düşer (sadece ekrana yazar),
böylece panel her yerde çalışır.
"""
from __future__ import annotations

YESIL, SARI, KIRMIZI = 22, 27, 17
DURUM_PIN = {"normal": YESIL, "supheli": SARI, "saldiri": KIRMIZI}


class TrafikIsigi:
    def __init__(self):
        self.gercek = False
        self._durum = None
        try:
            import RPi.GPIO as GPIO
            self.GPIO = GPIO
            GPIO.setmode(GPIO.BCM)
            GPIO.setwarnings(False)
            for pin in (YESIL, SARI, KIRMIZI):
                GPIO.setup(pin, GPIO.OUT, initial=GPIO.LOW)
            self.gercek = True
        except Exception as e:
            self.GPIO = None     # Pi değil: sahte mod
            import platform
            if platform.machine() == "aarch64":
                # Pi'deyiz ama GPIO açılamadı: sessizce geçme, sebebini söyle.
                print(f"[trafik] UYARI: GPIO açılamadı ({e}); ışık SAHTE modda. "
                      "Pi 5'te 'sudo apt install python3-rpi-lgpio' gerekir.")

    def ayarla(self, durum: str) -> None:
        if durum == self._durum:
            return
        self._durum = durum
        if self.gercek:
            for d, pin in DURUM_PIN.items():
                self.GPIO.output(pin, self.GPIO.HIGH if d == durum else self.GPIO.LOW)
        else:
            print(f"[trafik] {durum.upper()}", flush=True)

    def kapat(self) -> None:
        if self.gercek:
            for pin in (YESIL, SARI, KIRMIZI):
                self.GPIO.output(pin, self.GPIO.LOW)
            self.GPIO.cleanup()
