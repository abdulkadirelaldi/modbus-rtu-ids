# STM32 Slave Firmware — Kurulum (STM32CubeIDE + HAL)

Üç NUCLEO kartı birer Modbus RTU slave olur. **Protokol beyni üçünde aynı**
(`ortak/modbus_slave.c`); kartlar yalnızca register haritası + fizik dosyasında
ayrışır.

| Kart | Rol | Adres | Uygulama dosyası |
|------|-----|-------|------------------|
| NUCLEO-G071RB | S1 Sıcaklık/Nem | 1 | `s1_sicaklik/uygulama_s1_sicaklik.c` |
| NUCLEO-F401RE | S2 Pompa | 2 | `s2_pompa/uygulama_s2_pompa.c` |
| NUCLEO-L152RE | S3 Tank | 3 | `s3_tank/uygulama_s3_tank.c` |

## 0. KISA YOL — CubeIDE'siz (önerilen)
`derle/` klasörü üç kartı doğrudan `arm-none-eabi-gcc` + ST'nin resmî HAL'iyle
derler; CubeMX'in üreteceği kurulum (saat HSI 16 MHz, USART1 8E1, PA8 DE, PA5 LED)
`derle/main_kart.c` içinde elle yazılı.
```bash
cd firmware/stm32/derle
./paketleri_indir.sh          # bir kez: ST CMSIS + HAL (~85 MB, ~/stm32-paketler)
make hepsi                    # build/s1/s1.bin, s2/s2.bin, s3/s3.bin
make KART=s2 yukle            # st-flash ile karta yaz
```
Ya da `.bin`'i kart takılınca çıkan `NODE_xxx` USB diskine sürükle-bırak.
Aşağıdaki CubeIDE yolu yedek/öğrenme amaçlı.

## CubeIDE yolu
Her kart için ayrı CubeIDE projesi açılır; adımlar aynı, sadece uygulama dosyası
değişir.

## 1. Proje oluştur
- CubeIDE → **File > New > STM32 Project** → kartı seç (ör. NUCLEO-F401RE) →
  "Initialize all peripherals with default mode?" → **No** (sade başlayalım).

## 2. .ioc ayarları (CubeMX sekmesi)
**Saat:** Nucleo'da varsayılan (HSI) yeter; dokunmana gerek yok.

**USART1** (RS-485 hattı):
- Connectivity → **USART1** → Mode = **Asynchronous**.
- Pinler: **PA9 = USART1_TX**, **PA10 = USART1_RX** (çipte otomatik atanır;
  olmazsa pine tıklayıp elle seç). Arduino başlığında PA9=D8, PA10=D2.
- Parameter Settings:
  - Baud Rate = **19200**
  - Word Length = **9 Bits** ⚠️ (8 veri + 1 parite = 9 bit; klasik hata burası)
  - Parity = **Even**
  - Stop Bits = **1**
  - → yani **19200 8E1**.
- NVIC Settings → **USART1 global interrupt = Enabled** (IDLE kesmesi için şart).
- DMA kullanmıyoruz (kesme yeter).

**DE pini (MAX485 yön):**
- System Core → GPIO → **PA8** → **GPIO_Output**.
- PA8'e sağ tık → **Enter User Label** → `DE485` yaz. (Böylece kod
  `DE485_GPIO_Port` / `DE485_Pin` makrolarını bulur.)
- PA8 Arduino başlığında **D7**.

Kaydet (Ctrl+S) → "Generate Code? Yes". Kod üretilir.

## 3. Dosyaları projeye ekle
Projede:
- `Core/Inc/` içine kopyala: `modbus_slave.h`, `uygulama.h`, `rastgele.h`
- `Core/Src/` içine kopyala: `modbus_slave.c` **ve o kartın** uygulama dosyası
  (örn. S2 için `uygulama_s2_pompa.c`). **Sadece bir uygulama dosyası ekle!**

> İpucu: dosyaları Src/Inc klasörüne sürükle-bırak, "Copy files" de.

## 4. main.c'ye köprü kodu
`ortak/main_ornek.c` dosyasındaki 5 parçayı, main.c içindeki ilgili
**/* USER CODE BEGIN ... */** bölgelerine yapıştır (dosyada her parçanın nereye
gideceği yazıyor). USER CODE bölgelerine yazarsan kod yeniden üretilince silinmez.

## 5. Derle & yükle
- Çekiç simgesi (Build) → hata yoksa yeşil.
- Kartı **mini-USB** ile tak → Run (ST-LINK ile yüklenir).

## 6. Donanım bağlantısı (MAX485)
```
STM32            MAX485 (DIP-8)         RS-485 hattı
PA9  (TX)  ----> DI  (pin 4)
PA10 (RX)  <---- RO  (pin 1)
PA8  (DE)  ----> DE  (pin 3) + RE (pin 2)  [ikisi birbirine bağlı]
5V         ----> VCC (pin 8)
GND        ----> GND (pin 5)             [TÜM kartlar ortak GND!]
                 A   (pin 6) ----------> hat A
                 B   (pin 7) ----------> hat B
```
- Çip beslemesi **5V** (Nucleo 5V pininden). STM32 pinleri 5V'a dayanır (FT).
- **Ortak GND zorunlu:** tüm MAX485'ler, kartlar ve Waveshare adaptör aynı GND'de
  olmalı, yoksa hat çalışmaz.
- Hattın **iki ucuna 120Ω** (iki 270Ω paralel) termination.

## 7. Donanımsız doğrulama (şimdi yapıldı)
Protokol motoru Mac'te test edildi: `test/test_modbus_slave.c` → **19/19 geçti**,
CRC Python motoruyla birebir aynı. Yani kart yüklenince master'ın sorgularına
doğru cevap verecek.

```
cd firmware/stm32
cc -I ortak -o /tmp/t ortak/modbus_slave.c test/test_modbus_slave.c && /tmp/t
```
