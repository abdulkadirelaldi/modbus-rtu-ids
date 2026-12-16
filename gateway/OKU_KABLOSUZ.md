# Kablosuz (IIoT / MQTT) katmanı

İkinci, bağımsız bir ölçüm yolu: iki ESP32 (akış + seviye sensörü) değerleri MQTT ile
yayınlar; ağ geçidi bunları Modbus hattından çözdüğü tesis durumuyla **çaprazlar**.
Saldırgan Modbus değerlerini taklit etse bile kablosuz ölçüm fiziğe aykırı düşer.

## Dosyalar
| Dosya | Görev |
|---|---|
| `ortak/mqtt_ortak.py` | konular + JSON biçimi (tek yerde) |
| `gateway/kablosuz.py` | `KablosuzKontrol` (fizik çapraz kontrol) + `KablosuzDinleyici` (abonelik) |
| `testbed/esp_sim.py` | sahte ESP32 yayıncısı (kart gelene kadar) |
| `saldiri/kablosuz.py` | MQTT saldırısı (sahte sensör değeri yayını) |
| `gateway/kablosuz_demo.py` | **mosquitto/ESP32'siz** uçtan uca demo (in-process broker) |
| `firmware/esp32/esp_sensor.ino` | gerçek ESP32 firmware'i (kart gelince yüklenir) |

## Konular ve mesaj biçimi
```
tesis/akis    {"sensor":"akis","deger":12.34,"ts_ns":...}    akış, L/dak
tesis/seviye  {"sensor":"seviye","deger":55.0,"ts_ns":...}   tank seviyesi, %
tesis/durum   {"pompa":false,"seviye":50.0,"ts_ns":...}      DEMO: gerçekte Modbus'tan gelir
```

## Çapraz kontrol kuralları (gateway/kablosuz.py)
1. **Akış–pompa:** pompa kapalıyken akış ~0 olmalı. Kapalı görünürken akış > eşik → saldırı.
2. **Seviye uyumu:** kablolu (Modbus S3) ve kablosuz seviye yakın olmalı. Büyük fark → saldırı.

## Donanımsız demo (hiçbir kurulum gerekmez)
```bash
PYTHONPATH=. .venv/bin/python -m gateway.kablosuz_demo
```
Beklenen: normal → 🟢; sahte akış → 🔴 "pompa kapalı ama akış…"; sahte seviye → 🔴 "seviye tutarsız…".

## Gerçek broker ile (Pi 5 veya Mac)
```bash
# Broker (bir kez kurulur):
#   Pi:  sudo apt install mosquitto mosquitto-clients && sudo systemctl enable --now mosquitto
#   Mac: brew install mosquitto && brew services start mosquitto
PYTHONPATH=. .venv/bin/python -m testbed.esp_sim --hz 2          # sahte sensör (honest)
PYTHONPATH=. .venv/bin/python -m saldiri.kablosuz --tur akis_sabit --sure 15   # saldırı
```
ESP32 kartları gelince: `firmware/esp32/esp_sensor.ino` içindeki `SENSOR_TIPI`, WiFi ve
`BROKER` (Pi 5 IP) sabitlerini düzenleyip her karta yükle; `esp_sim.py` artık gerekmez.

## Bağımlılıklar
- Çalışma: `paho-mqtt>=2.0` (+ broker: mosquitto).
- Test/demo: `amqtt` (in-process broker; yalnız donanımsız gösterim için).
