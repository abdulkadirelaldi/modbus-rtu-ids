/*
 * esp_sensor.ino — Kablosuz (IIoT) ölçüm düğümü: ESP32 + WiFi + MQTT.
 *
 * İki ESP32 kartı bu firmware ile çalışır; her biri tek değer yayınlar. Fiziksel
 * sensör YOKTUR: değer, STM32 slave'inin simüle ettiği süreçten İKİNCİ BİR FİZİKSEL
 * KANALDAN okunur (slave Modbus'tan bağımsız olarak bu kanalı da sürer):
 *   - akış  : pompa slave'i (F401) pompa açıkken bir GPIO'yu HIGH yapar; ESP32 bunu
 *             DİJİTAL okur. Açık -> akış>0, kapalı -> akış 0.
 *   - seviye: tank slave'i (L152) seviyeyi DAC ile analog voltaja çevirir; ESP32 bunu
 *             ADC ile (analogRead) okur ve %'ye çevirir.
 * Rolü aşağıdaki SENSOR_TIPI seçer. Mesaj biçimi Python tarafıyla birebir aynı
 * (ortak/mqtt_ortak.py):  {"sensor":"akis","deger":12.34,"ts_ns":...}
 *
 * Gereken kütüphaneler (Arduino IDE / arduino-cli):
 *   - PubSubClient (Nick O'Leary)
 *   - WiFi (ESP32 çekirdeğiyle gelir)
 */
#include <WiFi.h>
#include <PubSubClient.h>

// ----- yapılandırma -----
#define SENSOR_AKIS    0
#define SENSOR_SEVIYE  1
#define SENSOR_TIPI    SENSOR_AKIS      // bu kartın rolü: SENSOR_AKIS veya SENSOR_SEVIYE

// WiFi: aşağıdaki iki satırı KENDİ ağının bilgileriyle doldur (ESP32 ile broker aynı ağda olmalı).
const char* WIFI_SSID   = "WIFI_ADI_BURAYA";
const char* WIFI_PAROLA = "WIFI_SIFRESI_BURAYA";
const char* BROKER      = "192.168.1.10";   // bekçi Pi (MQTT broker)
const int   BROKER_PORT = 1884;             // amqtt (1883'te mosquitto localhost; biz 1884 kullanıyoruz)

// Girişler (STM32 slave'in ikinci kanalı buraya bağlanır; ortak GND şart):
const int   AKIS_PIN   = 27;            // dijital giriş: pompa slave PA6 -> bu pin
const int   SEVIYE_PIN = 34;            // analog giriş (ADC1_CH6): tank slave PA4(DAC) -> bu pin
const unsigned long YAYIN_MS = 500;     // 2 Hz

const float AKIS_ACIK_LDAK = 15.0f;     // pompa açıkken yayınlanan nominal akış (L/dak)

// ----- durum -----
WiFiClient wifiIstemci;
PubSubClient mqtt(wifiIstemci);
const char* konu;
const char* sensorAdi;
unsigned long sonYayin = 0;

void wifiBaglan() {
  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_PAROLA);
  Serial.print("WiFi baglaniyor");
  while (WiFi.status() != WL_CONNECTED) { delay(300); Serial.print("."); }
  Serial.print(" baglandi, IP: "); Serial.println(WiFi.localIP());
}

void mqttBaglan() {
  while (!mqtt.connected()) {
    String kimlik = "esp-" + String(sensorAdi) + "-" + String((uint32_t)ESP.getEfuseMac(), HEX);
    Serial.print("MQTT baglaniyor "); Serial.print(BROKER); Serial.print(":"); Serial.print(BROKER_PORT);
    if (mqtt.connect(kimlik.c_str())) { Serial.println(" -> OK"); break; }
    Serial.print(" -> HATA rc="); Serial.println(mqtt.state());
    delay(500);
  }
}

// Bu kartın ölçtüğü değeri fiziksel birime çevirir.
float olcumuOku() {
#if SENSOR_TIPI == SENSOR_AKIS
  // Pompa açıksa (pin HIGH) nominal akış, kapalıysa 0.
  return (digitalRead(AKIS_PIN) == HIGH) ? AKIS_ACIK_LDAK : 0.0f;
#else
  // DAC voltajı 0..~3.3V = seviye 0..100%. 8 örnek ortalaması (gürültü azaltma).
  long toplam = 0;
  for (int i = 0; i < 8; i++) { toplam += analogRead(SEVIYE_PIN); delay(1); }
  float ham = toplam / 8.0f;              // 0..4095
  float yuzde = ham * (100.0f / 4095.0f);
  if (yuzde < 0) yuzde = 0; if (yuzde > 100) yuzde = 100;
  return yuzde;
#endif
}

void setup() {
  Serial.begin(115200);
  delay(300);
#if SENSOR_TIPI == SENSOR_AKIS
  konu = "tesis/akis";  sensorAdi = "akis";
  pinMode(AKIS_PIN, INPUT_PULLDOWN);   // kablo yoksa/koparsa LOW=pompa kapalı okunur
  Serial.println("\n== ESP32 AKIS dugumu (pompa dijital) ==");
#else
  konu = "tesis/seviye"; sensorAdi = "seviye";
  analogReadResolution(12);
  analogSetPinAttenuation(SEVIYE_PIN, ADC_11db);   // ~0..3.3V aralığı
  Serial.println("\n== ESP32 SEVIYE dugumu (tank analog/DAC) ==");
#endif
  wifiBaglan();
  mqtt.setServer(BROKER, BROKER_PORT);
}

void loop() {
  if (!mqtt.connected()) mqttBaglan();
  mqtt.loop();

  unsigned long simdi = millis();
  if (simdi - sonYayin >= YAYIN_MS) {
    sonYayin = simdi;
    float deger = olcumuOku();
    // ts_ns yerine kartta ms kullanıyoruz; ağ geçidi kendi saatini esas alır.
    char yuk[96];
    snprintf(yuk, sizeof(yuk),
             "{\"sensor\":\"%s\",\"deger\":%.2f,\"ts_ns\":%llu}",
             sensorAdi, deger, (unsigned long long)simdi * 1000000ULL);
    bool ok = mqtt.publish(konu, yuk);
    Serial.print(konu); Serial.print(" = "); Serial.print(deger);
    Serial.println(ok ? "  (yayinlandi)" : "  (YAYIN HATASI)");
  }
}
