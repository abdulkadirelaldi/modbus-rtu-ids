"""Kablosuz (IIoT) saldırı tespitinin donanımsız demosu.

Mosquitto veya ESP32 GEREKMEZ: in-process bir MQTT broker (amqtt) başlatır, sahte
ESP32 sensörünü (honest) ve ağ geçidi dinleyicisini çalıştırır, sonra MQTT saldırısı
yapar ve ağ geçidinin fizik çapraz kontrolüyle saldırıyı yakalamasını gösterir.

    python -m gateway.kablosuz_demo
"""
from __future__ import annotations

import asyncio
import logging
import threading
import time

import paho.mqtt.client as mqtt

from gateway.kablosuz import KablosuzDinleyici, KablosuzKontrol
from ortak import mqtt_ortak as M

PORT = 18890


def _broker_baslat() -> None:
    from amqtt.broker import Broker
    logging.disable(logging.CRITICAL)
    cfg = {"listeners": {"default": {"type": "tcp", "bind": f"127.0.0.1:{PORT}"}},
           "sys_interval": 0, "auth": {"allow-anonymous": True}}
    loop = asyncio.new_event_loop()
    hazir = {}

    def calis():
        asyncio.set_event_loop(loop)

        async def boot():
            b = Broker(cfg)
            await b.start()
            hazir["b"] = b
        loop.run_until_complete(boot())
        loop.run_forever()

    threading.Thread(target=calis, daemon=True).start()
    for _ in range(50):
        if "b" in hazir:
            return
        time.sleep(0.1)
    raise RuntimeError("broker başlamadı")


def main() -> None:
    _broker_baslat()

    kontrol = KablosuzKontrol()

    def bildir(karar):
        im = "🟢" if karar.tutarli else "🔴"
        print(f"  {im} {karar.neden}")

    dinleyici = KablosuzDinleyici(kontrol, geri_cagri=bildir, port=PORT)
    dinleyici.basla()

    yayinci = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    yayinci.connect("127.0.0.1", PORT)
    yayinci.loop_start()
    time.sleep(0.4)

    print("1) NORMAL: pompa kapalı, akış ~0, seviyeler uyumlu")
    for _ in range(4):
        yayinci.publish(M.T_DURUM, M.olustur_durum(False, 50))
        yayinci.publish(M.T_AKIS, M.olustur("akis", 0.2))
        yayinci.publish(M.T_SEVIYE, M.olustur("seviye", 50.5))
        time.sleep(0.5)

    print("\n2) SALDIRI (akis_sabit): pompa kapalıyken sahte yüksek akış yayını")
    for _ in range(4):
        yayinci.publish(M.T_DURUM, M.olustur_durum(False, 50))
        yayinci.publish(M.T_AKIS, M.olustur("akis", 25.0))   # saldırgan
        time.sleep(0.5)

    print("\n3) SALDIRI (seviye_kaydir): kablosuz seviye kablolu ölçümden uzak")
    for _ in range(4):
        yayinci.publish(M.T_DURUM, M.olustur_durum(False, 50))
        yayinci.publish(M.T_AKIS, M.olustur("akis", 0.2))       # akış normale döndü
        yayinci.publish(M.T_SEVIYE, M.olustur("seviye", 10.0))  # saldırgan: seviye sahte
        time.sleep(0.5)

    time.sleep(0.5)
    yayinci.loop_stop()
    yayinci.disconnect()
    dinleyici.dur()
    print("\nDemo bitti.")
    import os
    import sys
    sys.stdout.flush()          # os._exit tamponu boşaltmaz
    os._exit(0)                 # daemon olmayan broker/paho iş parçacıklarını beklemeden çık


if __name__ == "__main__":
    main()
