"""Kablosuz (IIoT/MQTT) katmanı testleri.

İki kısım:
  1. KablosuzKontrol fizik çapraz kontrolü — saf, broker gerektirmez.
  2. Uçtan uca — in-process amqtt broker + paho ile yayın/abonelik (donanımsız).
"""
from __future__ import annotations

import asyncio
import logging
import threading
import time

import pytest

from gateway.kablosuz import KablosuzKontrol, KablosuzDinleyici


# ---------------- 1) Saf çapraz kontrol ----------------

def test_normal_tutarli():
    k = KablosuzKontrol()
    k.rtu_guncelle(pompa=False, seviye=50)
    k.mqtt_guncelle("akis", 0.2, simdi=100)
    k.mqtt_guncelle("seviye", 51, simdi=100)
    assert k.denetle(simdi=100).tutarli


def test_pompa_kapali_ama_akis_var():
    k = KablosuzKontrol()
    k.rtu_guncelle(pompa=False, seviye=50)
    k.mqtt_guncelle("akis", 25.0, simdi=100)        # sahte yüksek akış
    karar = k.denetle(simdi=100)
    assert not karar.tutarli
    assert "akış" in karar.neden


def test_pompa_acik_ama_akis_sifir():
    k = KablosuzKontrol()
    k.rtu_guncelle(pompa=True, seviye=50)
    k.mqtt_guncelle("akis", 0.0, simdi=100)
    assert not k.denetle(simdi=100).tutarli


def test_seviye_tutarsiz():
    k = KablosuzKontrol()
    k.rtu_guncelle(pompa=False, seviye=50)
    k.mqtt_guncelle("akis", 0.1, simdi=100)
    k.mqtt_guncelle("seviye", 10, simdi=100)        # kablolu 50 / kablosuz 10
    karar = k.denetle(simdi=100)
    assert not karar.tutarli
    assert "seviye" in karar.neden


def test_bayat_olcum_yoksayilir():
    k = KablosuzKontrol(bayat_s=5.0)
    k.rtu_guncelle(pompa=False, seviye=50)
    k.mqtt_guncelle("akis", 25.0, simdi=100)        # eski, bayat ölçüm
    assert k.denetle(simdi=120).tutarli             # 20 s sonra: yoksayılır


def test_eksik_veri_alarm_vermez():
    k = KablosuzKontrol()
    k.mqtt_guncelle("akis", 25.0, simdi=100)        # RTU durumu yok
    assert k.denetle(simdi=100).tutarli


# ---------------- 2) Uçtan uca (amqtt broker) ----------------

PORT = 18845


@pytest.fixture(scope="module")
def broker():
    amqtt = pytest.importorskip("amqtt.broker")
    logging.disable(logging.CRITICAL)
    cfg = {"listeners": {"default": {"type": "tcp", "bind": f"127.0.0.1:{PORT}"}},
           "sys_interval": 0, "auth": {"allow-anonymous": True}}
    loop = asyncio.new_event_loop()
    tutucu = {}

    def calis():
        asyncio.set_event_loop(loop)

        async def boot():
            b = amqtt.Broker(cfg)
            await b.start()
            tutucu["b"] = b
        loop.run_until_complete(boot())
        loop.run_forever()

    threading.Thread(target=calis, daemon=True).start()
    for _ in range(50):
        if "b" in tutucu:
            break
        time.sleep(0.1)
    assert "b" in tutucu, "amqtt broker başlamadı"
    time.sleep(0.3)
    yield


def _yayinci():
    import paho.mqtt.client as mqtt
    c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    c.connect("127.0.0.1", PORT)
    c.loop_start()
    time.sleep(0.2)
    return c


def _bekle(kararlar, en_fazla=2.0):
    son = time.monotonic() + en_fazla
    n = len(kararlar)
    while time.monotonic() < son and len(kararlar) == n:
        time.sleep(0.02)


def test_uctan_uca_mqtt_saldirisi(broker):
    from ortak import mqtt_ortak as M

    kontrol = KablosuzKontrol()
    kararlar = []
    dinleyici = KablosuzDinleyici(kontrol, geri_cagri=kararlar.append, port=PORT)
    dinleyici.basla()
    time.sleep(0.3)
    pub = _yayinci()
    try:
        # Normal: pompa kapalı, akış ~0
        pub.publish(M.T_DURUM, M.olustur_durum(False, 50))
        _bekle(kararlar)
        pub.publish(M.T_AKIS, M.olustur("akis", 0.2))
        _bekle(kararlar)
        assert kararlar[-1].tutarli, "normal durumda alarm vermemeli"

        # Saldırı: pompa kapalıyken sahte yüksek akış yayını
        pub.publish(M.T_AKIS, M.olustur("akis", 25.0))
        _bekle(kararlar)
        assert not kararlar[-1].tutarli, "sahte akış yakalanmalı"
        assert "akış" in kararlar[-1].neden
    finally:
        pub.loop_stop()
        pub.disconnect()
        dinleyici.dur()
