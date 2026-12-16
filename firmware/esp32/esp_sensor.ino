/*
 * esp_sensor.ino — Kablosuz (IIoT) sensör düğümü: ESP32 + WiFi + MQTT.
 *
 * İki ESP32 kartı bu firmware ile çalışır; her biri tek sensör yayınlar:
 *   - akış sensörü  -> tesis/akis    (L/dak)
 *   - seviye sensörü -> tesis/seviye (%)
 * Hangi rol olduğunu aşağıdaki SENSOR_TIPI seçer. Mesaj biçimi Python tarafıyla
 * birebir aynıdır (ortak/mqtt_ortak.py):  {"sensor":"akis","deger":12.34,"ts_ns":...}
 *
 * Gereken kütüphaneler (Arduino IDE / arduino-cli):
 *   - PubSubClient (Nick O'Leary)
 *   - WiFi (ESP32 çekirdeğiyle gelir)
 *
 * Donanımsız test aşamasında testbed/esp_sim.py aynı işi yapar; kart gelince bu
 * firmware yüklenir ve broker adresi WIFI/BROKER sabitlerine yazılır.
 */
#include <WiFi.h>
#include <PubSubClient.h>

// ----- yapılandırma -----
#define SENSOR_AKIS    0
#define SENSOR_SEVIYE  1
#define SENSOR_TIPI    SENSOR_AKIS      // bu kartın rolü: SENSOR_AKIS veya SENSOR_SEVIYE

const char* WIFI_SSID = "tesis-agi";
const char* WIFI_PAROLA = "degistir";
const char* BROKER = "192.168.1.50";    // Raspberry Pi 5'in IP'si (mosquitto broker)
const int   BROKER_PORT = 1883;

const int   SENSOR_PIN = 34;            // analog giriş (ADC1_CH6)
const unsigned long YAYIN_MS = 500;     // 2 Hz

// ----- durum -----
WiFiClient wifiIstemci;
PubSubClient mqtt(wifiIstemci);
const char* konu;
const char* sensorAdi;
unsigned long sonYayin = 0;

void wifiBaglan() {
  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_PAROLA);
  while (WiFi.status() != WL_CONNECTED) { delay(300); }
}

void mqttBaglan() {
  while (!mqtt.connected()) {
    String kimlik = "esp-" + String(sensorAdi) + "-" + String((uint32_t)ESP.getEfuseMac(), HEX);
    if (mqtt.connect(kimlik.c_str())) break;
    delay(500);
  }
}

// Ham ADC değerini (0..4095) fiziksel birime çevir. Gerçek sensöre göre ayarlanır.
float olcumuCevir(int ham) {
#if SENSOR_TIPI == SENSOR_AKIS
  return ham * (30.0f / 4095.0f);       // 0..30 L/dak varsayımı
#else
  return ham * (100.0f / 4095.0f);      // 0..100 %
#endif
}

void setup() {
#if SENSOR_TIPI == SENSOR_AKIS
  konu = "tesis/akis";  sensorAdi = "akis";
#else
  konu = "tesis/seviye"; sensorAdi = "seviye";
#endif
  analogReadResolution(12);
  wifiBaglan();
  mqtt.setServer(BROKER, BROKER_PORT);
}

void loop() {
  if (!mqtt.connected()) mqttBaglan();
  mqtt.loop();

  unsigned long simdi = millis();
  if (simdi - sonYayin >= YAYIN_MS) {
    sonYayin = simdi;
    float deger = olcumuCevir(analogRead(SENSOR_PIN));
    // ts_ns yerine kartta ms kullanıyoruz; ağ geçidi kendi saatini esas alır.
    char yuk[96];
    snprintf(yuk, sizeof(yuk),
             "{\"sensor\":\"%s\",\"deger\":%.2f,\"ts_ns\":%llu}",
             sensorAdi, deger, (unsigned long long)simdi * 1000000ULL);
    mqtt.publish(konu, yuk);
  }
}
