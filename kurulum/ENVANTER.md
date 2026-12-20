# Elimdeki donanım (HP'deki Claude için)

20 Aralık 2026. Kaynak: kullanıcının 11–15 Aralık'ta gönderdiği fotoğraflar ve mesajlar.
Fotoğraflar `kurulum/envanter/` klasöründe. **"Teyit et"** yazanları kullanıcıya sor.

## 1. Sorduğun iki şey

**Çip:** `MAXIM / MAX485 / CPA 926`, DIP-8, 5 V, 4 adet (`envanter/max485_cipler.jpg`).
Birinde yazı net okunuyor, ikisinde kısmen; dördüncünün baskısı farklı görünüyor ve okunmuyor.
Önce yazısı net olanla başla. Çentik solda, yazı düz okunurken sol alt bacak 1 numaradır (RO).

```
 8 VCC   7 B    6 A    5 GND
 [çentik]   MAX485
 1 RO    2 RE   3 DE   4 DI
```

**Breadboard'un şu anki kablolu fotoğrafı bende YOK.** Elimdeki yalnız boş hali
(`envanter/breadboard_bos.jpg`, 400 noktalık). Güncel fotoğrafı kullanıcı çekmeli.

**Dirençler:**

| Değer | Adet | Renkler | Durum |
|---|---|---|---|
| 270 Ω | 4 | kırmızı-mor-kahve-altın | Kesin (`envanter/direncler_270_680.jpg`) |
| 680 Ω | 4 | mavi-gri-kahve-altın | Kesin; 3'ü Pi 5 bölücüsüne ayrıldı, 1 yedek |
| 10 kΩ | en az 2–4 | kahve-siyah-turuncu-altın | "Çok var" dedi ama yanına kaç tane aldığı belli değil: **teyit et** |
| 15 kΩ | en az 2–4 | kahve-yeşil-turuncu-altın | **Teyit et** |
| 33 k, 100 k, 330 k | çok | | Yanında olmayabilir: **teyit et** |

120 Ω, 560 Ω, 1 kΩ ve 100 nF kondansatör **yok**.

## 2. RO → STM32 meselesi: haklısın, ama değeri rastgele seçme

Üç kartta da PA10 bacağı **FT, yani 5 V toleranslı**. Rehber RO'yu bu yüzden doğrudan bağlıyordu.
Ama ST'nin şartı var: VDD + 0,3 V üstünde gerilim varken **dahili pull-up kapalı olmalı**.
`main_kart.c` ise dahili pull-up'ı açıyor. Asıl hata bu.

Dahili pull-up değerleri (ST veri sayfaları):

| Kart | PA10 pull-up, en az / tipik / en çok |
|---|---|
| S1 G071RB | 25 / 40 / 55 kΩ |
| **S2 F401RE** | **7 / 10 / 14 kΩ** (PA10 özel, diğer bacaklar 30–50) |
| S3 L152RE | 25 / 45 / 65 kΩ |

**Mevcut `.bin` ile yapma** (lojik 0 sınırı yaklaşık 0,99 V):
- **Araya seri 10 kΩ:** S2'de "0" seviyesi 1,65 V'ta kalır, kart okuyamaz. S1'de de sınırda.
- **10k/15k bölücü:** S2'de "0" yaklaşık 1,24 V olur, yine okuyamaz. Ayrıca kart gönderirken RO boşta
  kalır ve bölücü hattı aşağı çeker.

**Önerilen çözüm:** dahili pull-up'ı kapalı sürüm + dışarıda bir direnç.
```
MAX485 RO (1) ──┬── PA10 (D2)
                └──[10 kΩ]── aynı MAX485'in VCC'si (5 V)
```
Direnç 10–33 kΩ arası olabilir; kart başına bir tane. Görevi, kart gönderirken RO boşta kaldığında
hattı "1"de tutmak.

| Kart | Yüklenecek dosya (`firmware/stm32/derle/build/` altında) |
|---|---|
| S1 | `s1_harici/s1_harici.bin` |
| S2 | `s2_harici/s2_harici.bin` |
| S3 | `s3_harici/s3_harici.bin` |

Bu dosyalar derlendi, **kartta denenmedi**. Harici direnç takılmadan kullanma: RX boşta kalır.
Direnç yoksa eski `s1.bin` + doğrudan bağlantı büyük olasılıkla çalışır (pull-up üzerinden S2'de
yaklaşık 0,2 mA akar), ama ST'nin şartına uymaz; kalıcı çözüm sayma.

**Pi 5 farklı:** GPIO15 5 V toleranslı DEĞİL. Orada 680 Ω + (680 + 680) Ω bölücü şart, atlama.

## 3. Kartlar ve modüller

| Parça | Adet | Görev | Not |
|---|---|---|---|
| NUCLEO-G071RB | 1 | S1, adres 1 | **Micro-USB** |
| NUCLEO-F401RE | 1 | S2, adres 2 | Mini-USB |
| NUCLEO-L152RE | 1 | S3, adres 3 | Mini-USB |
| STM32F407G-DISC1 (MB997E) | 1 | Elektriksel göz | Teslime kadar kapsam dışı |
| Waveshare USB/RS232/RS485/TTL | en az 3 | Master, saldırgan, kayıtçı | USB-B; aşağıya bak |
| Raspberry Pi 5 + 27 W adaptör | 1 | Bekçi | Üstünde küçük soğutucu var |
| Raspberry Pi 4, 4 GB | 1 | Saldırgan | Hocadan; elinde mi, adaptörü var mı: **teyit et** |
| ESP-32S | 2 | Kablosuz | Teslime kadar kapsam dışı |
| Trafik ışığı modülü | 1 | Alarm | Bacaklar GND, R, Y, G |
| Breadboard | en az 1 | Hat | 15 Aralık'ta bir tane daha alındı: sayıyı **teyit et** |
| Jumper kablo | var | | Türleri ve adetleri **teyit et** |
| USB hub | 1 | HP | 3 port, USB-A |
| HP laptop | 1 | Master | Windows |

**Teyit et:**
- **microSD:** iki Pi için iki kart gerekir. Kesin bildiğim bir tane (16 veya 32 GB).
- **Mini-USB kablo:** bir tane alındı, devamı alınacaktı. S2 ve S3 için iki tane gerekir.
- **Micro-USB veri kablosu:** S1 için şart.
- **Multimetre:** var mı, bilinmiyor. Yoksa kabloları fotoğraftan tek tek kontrol et.

**Yedek veya takıma dönecek:** STM32F411E-DISCO, NUCLEO-F413ZH, yeşil STM32F4X-DISCOVERY klonu,
takımın iki Pi 4'ü. F411 ile F407 Discovery birbirine benzer: F407'de MB997, F411'de MB1115 yazar.

## 4. Waveshare hakkında
- RS485 klemensi: **B-, A+, GND**. Çıkışı USB'den **yalıtılmış**, o yüzden klemensteki GND'yi ortak
  GND'ye bağlamak şart.
- 3V3/5V anahtarı yalnız TTL tarafı içindir, RS485'i etkilemez.
- Üretici kılavuzuna göre 120 Ω direnç yeri **boş lehim pedi**: açılacak bir jumper yok. MONTAJ.md'deki
  "Waveshare jumper'ı" seçeneğini yok say.

## 5. Hat sonu ve boşta durumu (MONTAJ.md'de eksik)
Boşta A−B farkı 0,2 V'un üstünde kalmalı, yoksa MAX485 çöp bayt üretebilir. 270 Ω'larla iki uç
sonlandırılırsa (toplam yaklaşık 67 Ω) bunu sağlamak için 560 Ω civarı bias gerekir; o direnç yok.

Masadaki kısa kablo (1–2 m) ve 19200 baud için önerim:
1. İlk testte **sonlandırma takma**.
2. Çöp bayt görülürse bias ekle: **A → 10 kΩ → 5 V** ve **B → 10 kΩ → GND** (hatta tek yerde).
3. Multimetre varsa hat boştayken A−B'yi ölç; 0,2 V'tan büyük olmalı.

## 6. İlk test sırası
1. S1'e yazılımı MAX485'e bağlamadan önce yükle.
2. Yalnız S1 + bir MAX485 + bir Waveshare bağla. GND ortak, 5 V yalnız S1'den.
3. `.venv\Scripts\python -m testbed.hat_testi --port COMx --adres 1`
4. 10/10 olunca S2'yi, sonra S3'ü ekle.
