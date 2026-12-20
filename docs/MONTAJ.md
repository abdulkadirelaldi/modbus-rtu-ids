# Donanım Montaj Rehberi — RS-485 Hattı (16 Aralık kurulumu)

Bu rehber, masadaki tüm düğümleri tek bir RS-485 (Modbus RTU) hattına bağlamak
içindir. Sırayla git; her bölüm sonunda bir **kontrol** var. Acele etme — en sık
hata gevşek GND ve ters A/B'dir.

---

> **20 Aralık düzeltmesi:** RO → STM32 bağlantısı, sonlandırma ve USB kablo türleri için önce
> `kurulum/ENVANTER.md` dosyasına bak; çelişen yerde o geçerli.

## 0. Altın kurallar (önce bunları oku)

1. **ORTAK GND ŞART.** Tüm kartların (3 Nucleo, Pi 5, Pi 4, F407, tüm MAX485'ler,
   tüm Waveshare'ler) GND'si **tek ortak rayda** buluşmalı. RS-485 differential
   olsa bile ortak referans olmadan çalışmaz.
2. **5V'leri BİRLEŞTİRME.** Her kart kendi USB'sinden beslenir. Nucleo 5V'u, Pi 5V'u
   ve HP'nin 5V'unu **birbirine bağlama** — yanma riski. Sadece **GND ortak**, **A ve
   B ortak**. Her MAX485 çipi, bağlı olduğu kartın 5V'undan beslenir.
3. **A↔A, B↔B.** Tüm düğümlerin A'sı tek raya, B'si başka raya. Ters bağlarsan hat
   çalışmaz (yanmaz ama veri gelmez).
4. **Önce güçsüz kur, sonra enerji ver.** Tüm kablolamayı bitir, kontrol et, en son
   USB'leri tak.
5. **MAX485 bacak numarası** (DIP-8, çentik sola bakarken sol-üst = 1):
   ```
    RO 1 ┌─┐ 8 VCC(5V)
    RE 2 │ │ 7 B
    DE 3 │ │ 6 A
    DI 4 └─┘ 5 GND
   ```

---

## 1. Breadboard omurgası

Breadboard'un iki uzun güç rayını hat için kullan:
- **Üst ray = HAT A**
- **Alt ray = HAT B**
- Ayrı bir orta ray / jumper demeti = **ORTAK GND**

> 5V için tek ortak ray YOK (kural 2). 5V her karttan ayrı gelir.

**Kontrol:** Elinde üç "ortak çizgi" olmalı: A, B, GND.

---

## 2. STM32 slave'ler (3 kart — her birine bir MAX485)

Her Nucleo için **aynı** bağlantı (kart yazılımı adresi belirler):

| Nucleo pini | MAX485 | 
|---|---|
| PA9 (D8) TX | DI (4) |
| PA10 (D2) RX | RO (1) |
| PA8 (D7) | DE (3) **ve** RE (2) — ikisi köprülü |
| 5V | VCC (8) |
| GND | GND (5) → **ortak GND rayı** |
| — | A (6) → **HAT A** |
| — | B (7) → **HAT B** |

Üç kart: **G071RB = S1 (adres 1)**, **F401RE = S2 (adres 2)**, **L152RE = S3 (adres 3)**.
Her MAX485'in VCC'si **kendi Nucleo'sunun** 5V'undan.

> İstersen her MAX485'in VCC–GND arasına 100nF koy (gürültü bastırır). 19200'de
> şart değil; kondansatörün yoksa atla.

**Kontrol:** Üç Nucleo'nun DE pini (PA8) kendi MAX485'inin hem DE hem RE'sine gidiyor;
üçünün de A'sı tek rayda, B'si tek rayda, GND'ler ortak.

---

## 3. Pi 5 bekçi (MAX485 — YALNIZ DİNLER + gerilim bölücü)

Bekçi hatta **asla yazmaz**. Bunu donanımdan garantiliyoruz: DE+RE kalıcı GND.

| Bağlantı | Nasıl |
|---|---|
| MAX485 DE (3) + RE (2) | → **GND** (kalıcı: çip hiç yayın yapamaz = pasif garanti) |
| MAX485 DI (4) | → GND (kullanılmıyor) |
| MAX485 VCC (8) | → **Pi 5 5V** (pin 2 veya 4) |
| MAX485 GND (5) | → ortak GND (Pi GND pin 6) |
| MAX485 A (6) / B (7) | → HAT A / HAT B |
| MAX485 RO (1) | → **gerilim bölücü** → Pi GPIO15 |

**Gerilim bölücü (5V RO → 3.3V, Pi'yi korur):**
```
RO ──[680Ω]──┬── Pi GPIO15 (pin 10, RX)   → 3.33V
             │
          [680Ω]
             │   (iki 680Ω seri = 1360Ω)
          [680Ω]
             │
            GND
```
Hesap: 5×1360/(680+1360) = 3.33V, ~2.4mA. **3× 680Ω** kullanır.

**Pi 5 UART'ı aç:** `sudo raspi-config` → Interface → Serial →
"login shell over serial?" **HAYIR**, "serial hardware enabled?" **EVET** → yeniden başlat.
Port: `/dev/ttyAMA0`.

**Kontrol:** DE+RE+DI üçü de GND'de. RO doğrudan Pi'ye GİTMİYOR (arada bölücü var).
Çok önemli: 5V doğrudan GPIO'ya giderse Pi'nin pini yanar.

---

## 4. Trafik ışığı (Pi 5)

| LED | Pi pini | Anlamı |
|---|---|---|
| Yeşil | GPIO22 (pin 15) | normal |
| Sarı | GPIO27 (pin 13) | şüphe |
| Kırmızı | GPIO17 (pin 11) | saldırı |
| GND ortak | pin 9 | — |

- **Hazır modül (dirençli)** ise: R/Y/G ve GND'yi doğrudan bu pinlere.
- **Çıplak LED** ise: her LED'in uzun bacağı (+) GPIO'ya, kısa bacağı seri **direnç**
  (220–330Ω; 270Ω uygun) üzerinden GND'ye.

**Kontrol:** `gateway/trafik.py` pinleri bunlar; test için paneli çalıştırınca ışıklar yanar.

---

## 5. HP master + kayıtçı (2× Waveshare USB-RS485)

| Waveshare | Rol | Bağlantı |
|---|---|---|
| #1 | Master (SCADA) | A→HAT A, B→HAT B, GND→ortak; **hattın SOL ucu** |
| #3 | Kayıtçı (yalnız okur) | A→HAT A, B→HAT B, GND→ortak |

İkisi de HP'ye USB hub'dan. Windows'ta port adı: Aygıt Yöneticisi → Bağlantı
Noktaları (COMx). Master: `python -m testbed.master --port COM?`.

**Kontrol:** Waveshare GND'leri de ortak rayda (USB GND yeterli değil, hattın GND'si).

---

## 6. Pi 4 saldırgan (Waveshare #2)

A→HAT A, B→HAT B, GND→ortak. Pi 4 kendi adaptöründen beslenir, Wi-Fi'den SSH.
`python -m saldiri.kablolu --port /dev/ttyUSB0 ...`

---

## 7. Elektriksel göz (F407 — pasif, hatta dokunmaz)

Sadece **ölçer**, sürmez. A ve B'yi bölücüyle ADC'ye indirir:
```
HAT A ──[10k]──┬── PA1 (ADC1_IN1)
               [15k]
                └── GND
HAT B ──[10k]──┬── PA2 (ADC2_IN2)
               [15k]
                └── GND
F407 GND ───────── ortak GND
```
- Veri: **micro-USB (CN5, OTG)** → Pi 5 (`/dev/ttyACM0`).
- Programlama: **mini-USB (CN1, ST-LINK)**.

**Kontrol:** F407 GND ortak rayda; PA1/PA2'ye giden gerilim 3.3V'u aşmıyor (bölücü sağ).

---

## 8. Hat sonu (termination) — 120Ω

RS-485 hattının **iki fiziksel ucuna** A–B arası birer sonlandırma:
- Her uç: **2× 270Ω paralel = 135Ω** (A rayı ile B rayı arasına).
- Uçlar: en soldaki düğüm (ör. Waveshare #1) ve en sağdaki düğüm.
- **Alternatif:** Waveshare'de 120Ω jumper'ı varsa uçtaki ikisinde onu aç,
  ayrı direnç koyma (270Ω'ları yedeğe ayır).

**Kontrol (güç KAPALIYKEN):** Multimetre ile A–B arası direnç ≈ **60–70Ω** olmalı
(iki uçtaki 135Ω paralel). Çok yüksekse termination yok; çok düşükse kısa devre.

---

## 9. Enerji verme ve ilk test sırası

**Sırayla, her adımda dur ve kontrol et:**

1. **Güç öncesi göz kontrolü:** A↔A, B↔B ters mi? GND'ler ortak mı? 5V'ler ayrı mı?
2. Multimetre süreklilik: tüm GND'ler birbirine bağlı (beep). A ile B **birbirine
   bağlı DEĞİL** (beep yok).
3. Nucleo'ları tak (mini-USB), kodlarını yükle (`.bin` sürükle-bırak ya da `make KART=sX yukle`, bkz. `kurulum/ONCE_BUNU_OKU.md`). Yeşil LED her çerçevede kısa yanıp söner.
4. Pi 5'i aç, UART'ı etkinleştir.
5. **İlk yazılım testi — tek slave:** HP'de `python -m testbed.hat_testi --port COM5 --adres 1` (teşhisli),
   bekçide `python -m gateway.dinle --port /dev/ttyAMA0 --kayit data/raw/deneme --goster`.
   Çerçeveler akıyor mu? CRC geçerli mi (bozuk=0)?
6. Üç slave'i de ekle, master tam döngü. `master.py` hata vermemeli.
7. Pi 4 saldırganı ekle, `tek C2` dene → etiketleme çalışıyor mu.
8. Paneli aç (`gateway/panel.py --kaynak seri --port /dev/ttyAMA0`) → trafik ışığı tepki veriyor mu.
9. F407 gözü tak, `gateway/goz.py` ile paket geliyor mu.

---

## 10. Sorun giderme

| Belirti | Olası neden |
|---|---|
| Hiç çerçeve gelmiyor | A/B ters; GND ortak değil; master yanlış COM |
| Hep "bozuk CRC" | baud/parite yanlış (19200 8E1); termination yok; gürültü |
| Pi UART'tan veri yok | raspi-config serial login açık kalmış; GPIO15'e gelmiyor |
| Pi resetleniyor / ısınıyor | 5V doğrudan GPIO'ya gitmiş (bölücü eksik!) — hemen kes |
| Slave cevap vermiyor | DE/RE köprüsü yok; adres yanlış; VCC o Nucleo'dan değil |
| Göz paketi gelmiyor | micro-USB (OTG) değil mini takılı; APP_TX_DATA_SIZE küçük |

---

## Düğüm özeti (tek bakışta)

```
        HAT A ═══════════════════════════════════════════
        HAT B ═══════════════════════════════════════════
        GND   ═══════════════════════════════════════════
          │      │      │      │       │        │       │
       [135Ω]  S1     S2     S3     Pi5 bekçi  Pi4 sald [135Ω]
        (uç) (G071) (F401) (L152) (dinle+ışık)(Waveshare)(uç)
          │                          │
      Waveshare#1,#3              F407 göz (A/B bölücü, pasif)
      (HP master+kayıt)
```

> Tüm saldırılar yalnızca bu izole, dışarıya kapalı test hattında denenir.
