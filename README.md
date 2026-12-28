# Modbus RTU Saldırı Tespit Ağ Geçidi

**Hibrit SCADA/IIoT Ağları için Uçta Çalışan, Derin Öğrenme Tabanlı Modbus RTU Saldırı Tespit Ağ Geçidi**

Samsun Üniversitesi, Bilgisayar ve Bilişim Bilimleri Fakültesi, Yazılım Mühendisliği Bölümü
YZM401 Bitirme Projesi II (2026–2027 Güz)
Öğrenci: Abdulkadir Elaldı · Danışman: Doç. Dr. Muammer Türkoğlu

## Proje kısaca

RS-485 Modbus RTU hattını **yalnız dinleyen**, Raspberry Pi 4 üzerinde çalışan bir saldırı tespit ağ geçidi.
Saldırı görüldüğünde web paneli ve fiziksel trafik ışığı alarm verir.

Gerçek test düzeneği:
- Windows master (USB-RS485)
- İki STM32 ailesinden üç slave: S1 sıcaklık, S2 pompa, S3 tank
- Ayrı bir Pi 4 saldırgan
- ESP32 + MQTT ile kablosuz ikinci ölçüm yolu

Üç oturumda 14 saldırı ailesini ve saldırgan cihazdan gelen masum trafiği içeren 93.602 çerçeve kaydedildi ve otomatik olarak etiketlendi.
Model 18.128 parametreli bir **CNN–BiGRU–dikkat** ağıdır.

## Sonuçlar (gerçek düzenek verisi)

G1 ve G2 oturumlarıyla eğitildi, eğitimde görülmemiş G3 oturumunda test edildi.

| Ölçüt | Değer |
|---|---|
| Saldırı yakalama oranı | %95,5 |
| İkili F1 | 0,952 |
| 15 sınıflı Makro-F1 | 0,761 (RF 0,667 · XGBoost 0,612) |
| Yanlış alarm oranı | 0,156 (karar eşiği olmadan 0,365) |
| Pi 4'te çıkarım süresi | Pencere başına 0,74 ms |

Sentetik veri deneylerinin sonuçları raporda ayrı verilmiştir.

## Belgeler

| | |
|---|---|
| Rapor | [`docs/rapor/`](docs/rapor/) |
| Sunum | [`docs/sunum/`](docs/sunum/) |
| Poster | [`docs/poster/`](docs/poster/) |
| Veri seti (Excel, G1–G3) | [`docs/veri/Veri_Kumesi_G1_G3.xlsx`](docs/veri/Veri_Kumesi_G1_G3.xlsx) |
| Ham ve etiketli CSV | [`data/raw_gercek/`](data/raw_gercek/), [`data/labeled_gercek/`](data/labeled_gercek/) |
| Kurulum ve kablolama | [`kurulum/`](kurulum/), [`docs/MONTAJ.md`](docs/MONTAJ.md) |
| Çalıştırma komutları | [`CALISTIR.md`](CALISTIR.md) |

## Kod yapısı

| Klasör | İçerik |
|---|---|
| `ortak/` | Modbus RTU çerçeve ve CRC |
| `testbed/` | Master, hat testi, sahte slave |
| `gateway/` | Dinleyici (bekçi), web paneli, trafik ışığı |
| `saldiri/` | 14 saldırı ailesi + masum trafik, etiketleme, kalite kontrol |
| `model/` | Öznitelikler, CNN–BiGRU–dikkat, taban modeller, ablasyon |
| `firmware/` | STM32 slave'leri ve ESP32 kablosuz düğümleri |
| `experiments/`, `tests/` | Deneyler ve birim testleri |

> Saldırılar yalnız projenin kendi izole test hattında üretilmiştir.

## Yapay zekâ kullanımı

Kod yazımı ve belge hazırlamada yapay zekâ asistanı (Claude) kullanılmıştır. Düzeneğin kurulumu, donanım testleri, veri kayıtları, deneylerin yürütülmesi ve sonuçların değerlendirilmesi öğrenci tarafından yapılmıştır.
