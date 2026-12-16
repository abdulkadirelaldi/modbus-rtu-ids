"""Kablosuz (IIoT) katmanının ortak tanımları: MQTT konuları ve JSON biçimi.

ESP32 sensör yayıncısı (testbed/esp_sim.py), MQTT saldırısı (saldiri/kablosuz.py)
ve ağ geçidi dinleyicisi (gateway/kablosuz.py) bu modülü ortak kullanır; böylece
konu adı ve mesaj biçimi tek yerde tanımlı olur.

Gerçek düzenekte iki ESP32 bu konulara yayın yapar:
    tesis/akis    -> pompa hattındaki akış sensörü (L/dak)
    tesis/seviye  -> tank seviye sensörü (%), S3'ün ikinci bağımsız ölçümü
Ağ geçidi bu değerleri Modbus hattından çözdüğü tesis durumuyla karşılaştırır.
"""
from __future__ import annotations

import json
import time

BROKER = "127.0.0.1"
PORT = 1883

T_AKIS = "tesis/akis"
T_SEVIYE = "tesis/seviye"
# DEMO konusu: donanımsız gösterimde tesisin "gerçek" durumunu (pompa, seviye)
# taşır. Gerçek düzenekte bu bilgi MQTT'den DEĞİL, ağ geçidinin Modbus hattını
# çözmesinden gelir (gateway/canli.py). Saldırı denetimi bu durumla sensörü çaprazlar.
T_DURUM = "tesis/durum"
TOPIKLER = [T_AKIS, T_SEVIYE, T_DURUM]

# sensör adı -> yayınlandığı konu
KONU = {"akis": T_AKIS, "seviye": T_SEVIYE}


def olustur(sensor: str, deger: float, ts_ns: int | None = None) -> str:
    """Sensör ölçümünü yayınlanacak JSON mesajına çevirir."""
    return json.dumps({"sensor": sensor,
                       "deger": round(float(deger), 2),
                       "ts_ns": ts_ns if ts_ns is not None else time.time_ns()})


def coz(ham: str | bytes) -> tuple[str, float, int]:
    """Yayınlanmış JSON mesajı (sensor, deger, ts_ns) üçlüsüne çözer."""
    d = json.loads(ham)
    return str(d["sensor"]), float(d["deger"]), int(d.get("ts_ns", 0))


def olustur_durum(pompa: bool, seviye: float, ts_ns: int | None = None) -> str:
    """DEMO: tesisin Modbus'tan çözülecek durumunu JSON'a çevirir."""
    return json.dumps({"pompa": bool(pompa),
                       "seviye": round(float(seviye), 1),
                       "ts_ns": ts_ns if ts_ns is not None else time.time_ns()})


def coz_durum(ham: str | bytes) -> tuple[bool, float]:
    """DEMO durum mesajını (pompa, seviye) ikilisine çözer."""
    d = json.loads(ham)
    return bool(d["pompa"]), float(d["seviye"])
