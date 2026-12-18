# Kurulum günü — sırayla (donanımdan ÖNCE hazırlananlar dahil)

## A. Masaya oturmadan (kablo takmadan yapılır)

**1. Pi 5 SD kartı** — Mac'te *Raspberry Pi Imager*:

- Cihaz: Raspberry Pi 5 · OS: Raspberry Pi OS (64-bit) · kart: microSD
- ⚙️ Ayarlar: hostname **`bekci`**, kullanıcı/parola, Wi-Fi (evdeki/okul ağı),
  **SSH açık** (parola ile). Yaz, Pi'ye tak, güç ver, ~2 dk bekle.
- Mac'ten: `ssh <kullanici>@bekci.local`

**2. Kodu Pi'ye kopyala** (Mac'te, repo kökünde):
```bash
rsync -av --exclude .venv --exclude data --exclude '__pycache__' ./ <kullanici>@bekci.local:~/modbus-rtu-ids/
```
Pi'de: `cd ~/modbus-rtu-ids && bash kurulum/pi5_bekci_kur.sh && sudo reboot`
Açılınca: `.venv/bin/python -m kurulum.isik_testi` (trafik ışığı takılıysa).

**3. HP laptop (Windows)** — GitHub'dan *Code → Download ZIP* (ya da USB bellek),
klasöre aç, `kurulum\hp_kur.bat`'a çift tıkla. Python yoksa önce python.org
(kurarken **Add python.exe to PATH** işaretli).

**4. STM32 kodları** — CubeIDE GEREKMEZ, `.bin` dosyaları hazır:

| Kart | Dosya |
|------|-------|
| NUCLEO-G071RB (S1, adres 1) | `firmware/stm32/derle/build/s1/s1.bin` |
| NUCLEO-F401RE (S2, adres 2) | `firmware/stm32/derle/build/s2/s2.bin` |
| NUCLEO-L152RE (S3, adres 3) | `firmware/stm32/derle/build/s3/s3.bin` |

İki yol, hangisi kolaysa:

- **Sürükle-bırak:** kartı mini-USB ile tak → `NODE_G071RB` gibi bir USB disk
  görünür → doğru `.bin`'i içine sürükle. Kart kendini yeniden başlatır.
- **Terminal (Mac):** `cd firmware/stm32/derle && make KART=s2 yukle`
⚠️ Karta YANLIŞ dosya gitmesin: S1↔G071, S2↔F401, S3↔L152. Yanlış aile dosyası çalışmaz.

Yüklenince kartın yeşil LED'i (LD2/LD4) **sönük** durur; her Modbus çerçevesi
gelince kısa yanıp söner. Hızlı ve sürekli yanıp sönüyorsa kurulum hatası var.

## B. Kablolama → `docs/MONTAJ.pdf` (adım adım)

## C. İlk ses (MONTAJ 9. bölüm, 5. adımın aracı)
HP'de, master'dan önce:
```
.venv\Scripts\python -m testbed.hat_testi --port COM5
```
Her slave için `✅ 10/10` görmelisin. Sorun varsa araç teşhis ipucu yazar
(sessiz / CRC bozuk / yanlış adres …). Tek kartla başla: `--adres 1`.
Ham baytları görmek için `--ham`.

Aynı anda Pi'de bekçi çerçeveleri görüyor mu:
```
.venv/bin/python -m gateway.dinle --port /dev/ttyAMA0 --kayit data/raw/deneme --goster
```
Hepsi ✅ ise → `testbed.master`, sonra saldırgan, sonra panel (CALISTIR.md).
