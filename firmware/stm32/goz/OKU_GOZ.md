# Elektriksel Göz — Kurulum (STM32F407G-DISC1, CubeIDE + HAL)

A/B tellerini çift eşzamanlı ADC ile örnekler, iletim anında yüksek hızlı pencere
yakalayıp USB CDC ile Pi'ye gönderir. **Faz 1'de "ilk ölçüm"** (gerçek merkez ile
saldırganın sinyali ayırt edilebiliyor mu); süre yetmezse Faz 2'ye kalabilir.

> Bu firmware donanımda doğrulanır (ADC/DMA/USB Mac'te koşturulamaz). Pi tarafı
> alıcı + paket ayrıştırıcı (`gateway/goz.py`) donanımsız test edildi: `tests/test_goz.py` 6/6.

## 1. Bağlantı (gerilim bölücü — ŞART)
RS-485 ±çıkışı ADC'nin 0–3.3V aralığına 10k/15k bölücüyle indirilir:
```
Tel A ──[10k]──┬── PA1 (ADC1_IN1)
               [15k]
                │
               GND
Tel B ──[10k]──┬── PA2 (ADC2_IN2)
               [15k]
                │
               GND
GND  ───────────── STM32 GND (hat ile ORTAK GND)
```
Micro-USB (CN5, USB OTG FS) → Pi 5 (sanal COM /dev/ttyACM0). Programlama ayrı
mini-USB (CN1, ST-LINK).

## 2. .ioc ayarları
**Saat (RCC):** HSE = Crystal/Ceramic Resonator (Discovery'de 8 MHz). Clock
Configuration → SYSCLK **144 MHz** (ADC saatinin düzgün bölünmesi için; 168 de olur).

**ADC1 (master):**
- IN1 = PA1 etkin. Resolution 12-bit. Scan/Continuous: kapalı (tetik dışarıdan).
- External Trigger Conversion Source = **Timer 2 Trigger Out (TRGO)**, Edge = Rising.
- Sampling Time = **3 cycles** (en hızlı; ~1.3 Msps hedefi için).
- DMA Continuous Requests = **Enabled**.

**ADC2 (slave):** IN2 = PA2 etkin, 12-bit, Sampling Time 3 cycles.

**ADC Common / Multi mode:** Mode = **Dual regular simultaneous only**.
- DMA Access Mode = **DMA mode 2** (iki sonucu 32-bit tek kelimede paketler:
  üst 16 bit ADC2, alt 16 bit ADC1).
- DMA: ADC → Memory, **Circular**, veri genişliği **Word (32-bit)**.

**TIM2 (örnekleme tetikleyici):**
- Clock Source = Internal. Prescaler + Period ile Fs ≈ 1.0–1.5 MHz/tel.
  Örn. APB1 timer saati 72 MHz ise Prescaler 0, Period 47 → 72M/48 = **1.5 MHz**.
- Trigger Event Selection (TRGO) = **Update Event**.

**USB:**
- Connectivity → USB_OTG_FS → Mode = **Device_Only**.
- Middleware → USB_DEVICE → Class = **Communication Device Class (CDC)**.

**NVIC:** DMA2 Stream (ADC) global interrupt = Enabled.

Kaydet → Generate Code.

## 3. Önemli: CDC tampon boyutu
Üretilen `usbd_cdc_if.c` içinde `APP_TX_DATA_SIZE` varsayılan 64'tür; paketimiz
~2 KB (BLOK=512). `usbd_cdc_if.h`'de:
```c
#define APP_TX_DATA_SIZE  4096
```
yap (yoksa paket kesilir).

## 4. main.c'ye köprü kodu
`goz_ornek.c`'deki parçaları ilgili **USER CODE** bölgelerine yapıştır. İş DMA
yarım/tam kesmelerinde yapılır: her yarım tampon dolunca diferansiyel taranır,
iletim varsa paket USB'den gönderilir (boş hat atlanır → bant genişliği korunur).

## 5. Pi tarafı
```bash
pip install -r requirements-beckci.txt
python -m gateway.goz --port /dev/ttyACM0 --kayit data/raw/G1
```
Ham akış `goz.bin`'e yazılır (kayıpsız). Çözümleme/eşleştirme: `model/goz_analiz.py`
(paketleri çerçevelerle zaman damgasından eşler, iletici başına ayrışmaya bakar).

## 6. Bant genişliği notu
USB FS pratikte ~1 MB/s taşır. Yalnız iletim blokları gönderildiği için ortalama
yük düşüktür; yoğun sel (C1) altında doyarsa `ESIK`'i yükselt ya da Fs/BLOK'u düşür.
"İlk ölçüm" için bu yeterli; sürekli tam hız akış Faz 2 işidir.
