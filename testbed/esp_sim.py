"""Sahte ESP32 sensör yayıncısı (donanımsız IIoT katmanı).

Gerçek düzenekte iki ESP32 kartı akış ve seviye sensörü olarak MQTT'ye yayın yapar.
Bu betik, kart gelene kadar aynı işi yazılımla yapar: basit ama tutarlı bir tesis
fiziği çalıştırır (pompa tankı doldurur, tank sızar) ve değerleri yayınlar:

    tesis/akis    akış (L/dak)      -> pompa açıkken > 0, kapalıyken ~0
    tesis/seviye  tank seviyesi (%) -> ESP32'nin bağımsız ölçümü
    tesis/durum   DEMO: pompa+seviye "gerçeği" (gerçekte Modbus'tan çözülür)

ESP32 firmware'i (firmware/esp32/esp_sensor.ino) tam olarak bu konulara ve biçime
yayın yapacak şekilde yazıldı; kart gelince betik yerine firmware kullanılır.

    python -m testbed.esp_sim --sure 30 --hz 2
"""
from __future__ import annotations

import argparse
import random
import time

import paho.mqtt.client as mqtt

from ortak import mqtt_ortak as M


def main() -> None:
    a = argparse.ArgumentParser()
    a.add_argument("--broker", default=M.BROKER)
    a.add_argument("--port", type=int, default=M.PORT)
    a.add_argument("--hz", type=float, default=2.0, help="saniyedeki yayın sayısı")
    a.add_argument("--sure", type=float, default=0, help="0 = süresiz")
    a.add_argument("--tohum", type=int)
    p = a.parse_args()

    r = random.Random(p.tohum)
    istemci = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    istemci.connect(p.broker, p.port)
    istemci.loop_start()

    seviye, pompa = 55.0, False
    son = time.monotonic() + p.sure if p.sure > 0 else float("inf")
    print(f"esp_sim yayinda: {p.broker}:{p.port} ({p.hz} Hz)", flush=True)
    try:
        while time.monotonic() < son:
            # Basit kontrol: seviyeyi 40–80 bandında tut.
            if seviye < 40:
                pompa = True
            elif seviye > 80:
                pompa = False
            # Fizik: pompa açıkken dolar + akış var; kapalıyken yavaş sızar.
            if pompa:
                seviye += 0.6
                akis = 18 + r.uniform(-1.5, 1.5)
            else:
                seviye -= 0.3
                akis = r.uniform(0, 0.4)           # kapalıyken küçük gürültü
            seviye = max(0.0, min(100.0, seviye))

            istemci.publish(M.T_AKIS, M.olustur("akis", akis))
            istemci.publish(M.T_SEVIYE, M.olustur("seviye", seviye + r.uniform(-0.6, 0.6)))
            istemci.publish(M.T_DURUM, M.olustur_durum(pompa, seviye))  # DEMO durum
            time.sleep(1.0 / p.hz)
    except KeyboardInterrupt:
        pass
    finally:
        istemci.loop_stop()
        istemci.disconnect()


if __name__ == "__main__":
    main()
