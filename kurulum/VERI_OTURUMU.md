# Gerçek donanımda veri oturumu (G1, G2, G3)

Tam gece kaydı için vakit yok. Bunun yerine sanal hattakiyle aynı **sıkıştırılmış program**
gerçek hatta koşulur: her tur 14 saldırı ailesinin hepsini ve 4 masum (N0) bloğu içerir,
yaklaşık 6 dakika sürer. 3 turluk bir oturum, açılış ve kapanışla birlikte yaklaşık
**21 dakikadır**.

Önce hat testinin geçmiş olması gerekir (`ONCE_BUNU_OKU.md` C adımı, her slave için ✅).

## Üç oturumun planı (sanal hattakiyle aynı)

| Oturum | Kullanım | Master senaryosu | Tohum | Hedefler (h1/h2) |
|---|---|---|---|---|
| G1 | eğitim | `yogun` | 11 | 1 / 3 |
| G2 | eğitim | `sakin` | 23 | 2 / 1 |
| G3 | **test** (eğitimde görülmez) | `mudahale` | 37 | 3 / 2 |

## Bir oturum: sırayla üç makine

**0. Saatler** — her iki Pi'de bir kez:
```bash
timedatectl            # "System clock synchronized: yes" olmalı
sudo timedatectl set-ntp true     # değilse
```
Etiketleme, saldırganın gönderim anıyla bekçinin kayıt anını ±60 ms içinde eşleştirir;
saatler kayarsa saldırılar "normal" etiketlenir.

**1. Pi 5 (bekçi) — önce bu başlar:**
```bash
cd ~/modbus-rtu-ids
.venv/bin/python -m gateway.dinle --port /dev/ttyAMA0 --kayit data/raw/G1
```

**2. HP (master):**
```
.venv\Scripts\python -m testbed.master --port COM5 --senaryo yogun --kayit data\raw\G1
```
30 saniye bekle: bekçi ekranında çerçeveler akmalı.

**3. Pi 4 (saldırgan) — oturum:**
```bash
cd ~/modbus-rtu-ids
.venv/bin/python -m saldiri.kablolu --port /dev/ttyUSB0 --kayit data/raw/G1 --tohum 11 oturum --tur 3 --h1 1 --h2 3
```
Ekranda o anki saldırı yazar (`tur 2/3  S6  26 s {'hedef': 1}`). Bittiğinde
"kapanış referansı" yazar ve kendisi çıkar. **Sonra** HP'de ve Pi 5'te Ctrl+C.

**4. Windows laptop — topla, etiketle, kontrol et:**
```
.venv\Scripts\python -m kurulum.topla G1 --kullanici <pi-kullanıcı-adı>
```
Saat farkını ölçer, iki dosyayı çeker, `data/labeled_gercek/G1.csv` dosyasını üretir ve
kalite raporu verir. **"kullanılabilir ✅"** görmeden sonraki oturuma geçme. ❌ varsa
rapor nedenini yazar (ör. bir aile hatta görünmüyor → saldırganın kablosu / saat farkı).

G2 ve G3 için aynı adımları tablodaki senaryo, tohum ve hedeflerle tekrarla
(`--kayit data/raw/G2`, `kurulum.topla G2` …).

## Sonra (Windows laptop)

```bash
# ana model, gerçek veriyle (gece bazlı: G1+G2 eğitim, G3 test)
.venv\Scripts\python -m model.egit --veri data/labeled_gercek --cikti models/gercek
.venv\Scripts\python -m model.tabanlar --veri data/labeled_gercek
```
Gerçek sonuçlar raporda **sentetik tablolardan ayrı** verilir. Kablosuz (ESP32) ve
elektriksel göz gerçek ölçümü bu oturumlarda yoksa K3 yalnız değer özniteliklerinden
(9–10) oluşur. Bu durum raporda açıkça belirtilir.

## Bir şey ters giderse

| Belirti | Olası neden |
|---|---|
| Kalite: bir aile ❌ (gönderildi, eşleşmedi) | Saat farkı > 60 ms; ya da Pi 4'ün Waveshare'i hatta yazamıyor (A/B, GND) |
| Bozuk çerçeve oranı > %5 | Termination/bias eksik, GND ortak değil |
| "en uzun sessizlik" > 5 s | Master durdu ya da bekçi kaydı kesildi |
| Sahte cevap saldırıları (C4, S*) hiç eşleşmiyor | Pi 4'te FTDI gecikmesi 16 ms: `echo 1 \| sudo tee /sys/bus/usb-serial/devices/ttyUSB0/latency_timer` |
