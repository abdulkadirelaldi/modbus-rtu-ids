"""Kablosuz (IIoT) saldırı denetimi: MQTT sensör verisi ile tesisin fiziğini çaprazlar.

Projenin ayırt edici fikri burada somutlaşır: saldırgan Modbus hattındaki değerleri
taklit etse bile, ikinci bir bağımsız ölçüm (kablosuz ESP32 sensörleri) fiziğe aykırı
düşer. Ağ geçidi iki kaynağı karşılaştırır:

  * Akış kuralı: pompa KAPALIYKEN akış ~0 olmalı. Pompa kapalı görünürken akış
    sensörü "su akıyor" diyorsa, biri yalan söylüyor -> saldırı kanıtı.
  * Seviye kuralı: tank seviyesinin kablolu (Modbus S3) ve kablosuz (ESP32) ölçümü
    birbirine yakın olmalı. Büyük fark -> ölçümlerden biri sahte.

`KablosuzKontrol` taşımadan (MQTT'den) bağımsızdır: değerleri setter'larla alır,
`denetle()` saf bir karar döndürür. Böylece birim testi broker gerektirmez.
Canlı çalışma için `KablosuzDinleyici` paho-mqtt ile konulara abone olur.
"""
from __future__ import annotations

import time
from dataclasses import dataclass


@dataclass
class Karar:
    tutarli: bool          # True = fizik tutarlı (normal)
    neden: str             # açıklama (alarm metni / "normal")
    kaynak: str = "kablosuz"


class KablosuzKontrol:
    """Modbus tarafından çözülen tesis durumu ile MQTT sensörlerini çaprazlar.

    akis_esik:   pompa kapalıyken izin verilen en çok akış (L/dak).
    seviye_tol:  kablolu/kablosuz seviye farkı için üst sınır (yüzde puan).
    bayat_s:     bir MQTT ölçümü bu kadar saniyeden eski ise "bayat" sayılır.
    """

    def __init__(self, akis_esik: float = 5.0, seviye_tol: float = 8.0,
                 bayat_s: float = 6.0):
        self.akis_esik = akis_esik
        self.seviye_tol = seviye_tol
        self.bayat_s = bayat_s
        # Modbus hattından çözülen gerçek(?) durum
        self.pompa: bool | None = None
        self.rtu_seviye: float | None = None
        # MQTT sensör ölçümleri: (deger, monotonik zaman)
        self.akis: tuple[float, float] | None = None
        self.mqtt_seviye: tuple[float, float] | None = None

    # ---- girdiler ----
    def rtu_guncelle(self, pompa: bool | None = None,
                     seviye: float | None = None) -> None:
        """Modbus tarafının çözdüğü tesis durumunu günceller (gateway/canli.py besler)."""
        if pompa is not None:
            self.pompa = pompa
        if seviye is not None:
            self.rtu_seviye = seviye

    def mqtt_guncelle(self, sensor: str, deger: float,
                      simdi: float | None = None) -> None:
        """Bir ESP32 sensör ölçümünü işler."""
        t = simdi if simdi is not None else time.monotonic()
        if sensor == "akis":
            self.akis = (deger, t)
        elif sensor == "seviye":
            self.mqtt_seviye = (deger, t)

    # ---- karar ----
    def denetle(self, simdi: float | None = None) -> Karar:
        t = simdi if simdi is not None else time.monotonic()

        # 1) Akış kuralı: pompa kapalıyken akış olmamalı.
        if self.pompa is not None and self.akis is not None:
            akis_deger, akis_t = self.akis
            if t - akis_t <= self.bayat_s:
                if self.pompa is False and akis_deger > self.akis_esik:
                    return Karar(False,
                                 f"pompa kapalı ama akış {akis_deger:.1f} L/dak "
                                 f"(eşik {self.akis_esik:.0f})")
                if self.pompa is True and akis_deger <= 0.1:
                    return Karar(False, "pompa açık ama akış sensörü sıfır")

        # 2) Seviye kuralı: kablolu ve kablosuz ölçüm yakın olmalı.
        if self.rtu_seviye is not None and self.mqtt_seviye is not None:
            sev_deger, sev_t = self.mqtt_seviye
            if t - sev_t <= self.bayat_s:
                fark = abs(sev_deger - self.rtu_seviye)
                if fark > self.seviye_tol:
                    return Karar(False,
                                 f"seviye tutarsız: Modbus %{self.rtu_seviye:.0f} / "
                                 f"kablosuz %{sev_deger:.0f} (fark {fark:.0f})")

        return Karar(True, "normal")


class KablosuzDinleyici:
    """Canlı çalışma: MQTT konularına abone olur, her ölçümde KablosuzKontrol'ü
    besler ve geri çağırımla (geri_cagri) kararı bildirir. paho-mqtt gerektirir."""

    def __init__(self, kontrol: KablosuzKontrol, geri_cagri=None,
                 broker: str | None = None, port: int | None = None):
        from ortak import mqtt_ortak as M   # paho sadece canlı yolda gerekli
        self.M = M
        self.kontrol = kontrol
        self.geri_cagri = geri_cagri or (lambda k: None)
        self.broker = broker or M.BROKER
        self.port = port or M.PORT
        self._istemci = None

    def _mesaj(self, istemci, kullanici, mesaj) -> None:
        try:
            if mesaj.topic == self.M.T_DURUM:          # DEMO: gerçekte Modbus'tan gelir
                pompa, seviye = self.M.coz_durum(mesaj.payload)
                self.kontrol.rtu_guncelle(pompa=pompa, seviye=seviye)
            else:
                sensor, deger, _ = self.M.coz(mesaj.payload)
                self.kontrol.mqtt_guncelle(sensor, deger)
        except (ValueError, KeyError):
            return
        self.geri_cagri(self.kontrol.denetle())

    def basla(self) -> None:
        import paho.mqtt.client as mqtt
        self._istemci = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
        self._istemci.on_message = self._mesaj
        self._istemci.connect(self.broker, self.port)
        for konu in self.M.TOPIKLER:
            self._istemci.subscribe(konu)
        self._istemci.loop_start()

    def dur(self) -> None:
        if self._istemci is not None:
            self._istemci.loop_stop()
            self._istemci.disconnect()
