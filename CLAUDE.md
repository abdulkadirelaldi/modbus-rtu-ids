# Modbus RTU IDS — bitirme projesi (Claude için proje hafızası)

Samsun Üniversitesi Yazılım Mühendisliği bitirme projesi. Öğrenci: Abdulkadir Elaldı.
Danışman: Doç. Dr. Muammer Türkoğlu. Geliştirme 19 Aralık 2026'da Mac'ten Windows laptopa taşındı;
Mac'teki sohbet ve hafıza buraya gelmez, gereken her şey bu dosyada ve depoda.

## Nasıl çalışılır
- Türkçe, sade dil. Kullanıcı sistemi **nedenleriyle** öğrenmek istiyor: önce neden, sonra nasıl;
  alternatifi ve neden seçilmediğini de söyle.
- Donanımda **tek adım ver, sonucu bekle**, sonra sıradakine geç. Çıktıyı/fotoğrafı iste; görmeden
  "çalışıyor" deme. Enerji vermeden önce kabloları birlikte kontrol et.
- Her doğrulanmış değişiklikte commit + push (depo private, dal `master`).
- Sayı ve kaynak uydurma. Sentetik ve gerçek sonuçları her zaman ayrı ver.
- Saldırılar yalnız kendi izole test hattımızda çalıştırılır.
- Bir aşama bitince aşağıdaki "Durum" bölümünü güncelle.

## Sistem
RS-485 hattı, Modbus RTU, 19200 8E1. Bekçi hattı **yalnız dinler**, saldırı görünce kırmızı ışık yakar.

| Düğüm | Donanım | Görev |
|---|---|---|
| Master | Windows laptop + Waveshare USB-RS485 | `testbed.master` |
| S1 sıcaklık, adres 1 | NUCLEO-G071RB + MAX485 | `build/s1/s1.bin` |
| S2 pompa, adres 2 | NUCLEO-F401RE + MAX485 | `build/s2/s2.bin` |
| S3 tank, adres 3 | NUCLEO-L152RE + MAX485 | `build/s3/s3.bin` |
| Bekçi (`bekci.local`) | Pi 5 + MAX485 (DE=RE=GND), `/dev/ttyAMA0`, trafik ışığı GPIO22/27/17 | `gateway.dinle`, `gateway.panel` |
| Saldırgan (`saldirgan.local`) | Pi 4 + Waveshare, `/dev/ttyUSB0` | `saldiri.kablolu` |
| Elektriksel göz (Faz 2) | STM32F407 Discovery | `firmware/stm32/goz/` (CubeIDE ister) |
| Kablosuz (Faz 2) | 2× ESP32, MQTT | `firmware/esp32/` |

İki Raspberry kararı kesin (tek Pi önerilmedi): saldırgan ile bekçi ayrı cihaz olmalı.

## Nereye bakılır
- **`kurulum/ENVANTER.md`: eldeki parçalar, fotoğraflar, RO/pull-up ve bias kararı. MONTAJ.md ile çelişirse bu geçerli.**
- `kurulum/ONCE_BUNU_OKU.md`: kurulum sırası · `docs/MONTAJ.md`: kablolama · `CALISTIR.md`: komutlar
- `kurulum/VERI_OTURUMU.md`: G1–G3 gerçek kayıt · `docs/model/ABLASYON_OZET.md`: güncel sonuçlar
- Kod: `ortak/` çerçeve+CRC · `testbed/` master, sahte slave, `hat_testi` · `gateway/` bekçi+panel ·
  `saldiri/` 14 aile + N0 masum trafik, etiketleme, kalite · `model/` · `experiments/` · `docs/rapor/`
- **`kurulum/HOCA_ISTEKLERI_GOREVLER.md`: teslime kadar yapılacaklar (P0/P1/P2), hocanın isteklerine göre. Önce bunu oku.**
- `docs/teslim/bolum/`: bölümün resmi rapor şablonu, poster kılavuzu, değerlendirme formları.
- `docs/hoca/ilerleme.html` ve `ozet.html` ESKİ iddialar içerir (federe > merkezî gibi), kaynak alma.

## Danışman geri bildirimi (18 Aralık) ve kararlar
- Gece bazlı ayrım korunur: G1+G2 eğitim, G3 test.
- Pi 4 normal trafik de gönderir (N0); yoksa model saldırıyı değil cihazı öğrenir.
- Katkı, dört kanıtı (K1 içerik, K2 zamanlama, K3 süreç fiziği, K4 elektriksel iz) birlikte sınamak ve
  her birini çıkarıp düşüşü ölçmek. RS-485 sinyal tespiti ve CNN-GRU+federe literatürde var: "ilk" deme.
- Yerel çıkarım = gizlilik. LLM eklenirse yerel (Ollama).
- Hocaya kısa bir mesaj taslağı hazırlandı; yeni belge göndermek gerekmiyor.

## Güncel sonuçlar (SENTETİK, 5 tohum)
- Ana/panel modeli = 12 hat özniteliği (K1+K2+register değeri): ikili F1 0,990, yanlış alarm 0,035,
  Makro-F1 (15 sınıf) 0,557. Saldırı var/yok iyi, tür ayırma zayıf.
- En belirleyici kanıt K1. Simüle K3 ek kazanç vermedi. K4 modele girince cihazı ezberletiyor
  (görülmemiş cihazda 0,539 → 0,288) → modele girmez, ayrı beyaz liste kontrolü olarak önerilir.
- Federe 0,551 ≈ merkezî 0,542 (denk); zayıf tesis +0,086.
- Eski sayılar (0,841; 0,650; "K3 yanlış alarmı 4,5 kat azaltır") GEÇERSİZ. Ders: N0 master
  sorgularının kopyası olmamalı, yoksa tekrar oynatmadan ayırt edilemez.

## Windows notları
- Python: `.venv\Scripts\python`. Belgelerdeki `.venv/bin/python` Mac/Pi içindir. Komutları depo
  kökünden `-m` ile çalıştır; `PYTHONPATH=.` gerekmez.
- `PYTHONUTF8=1` şart (`hp_kur.bat` kalıcı ayarlar; sonra terminali/editörü yeniden aç).
- `testbed.sanal_hat` Windows'ta çalışmaz (pty); gerekirse WSL. Gerçek hat için gerekmez.
- `model/veri_uret.sh` bu yüzden Windows'ta çalışmaz; sentetik etiketli G1–G3 depoda hazır.
- STM32'ye `.bin` dosyasını `NODE_...` diskine sürükle. Yeniden derleme `make` + arm-none-eabi-gcc ister.
- Waveshare gecikmesi: Aygıt Yöneticisi → COM portu → Bağlantı Noktası Ayarları → Gelişmiş → Latency Timer 1 ms.
- Pi'ye kod gönderme (rsync yerine):
  ```
  git archive -o kod.tar HEAD ortak gateway saldiri testbed models kurulum requirements-beckci.txt requirements-duzenek.txt
  scp kod.tar KULLANICI@bekci.local:
  ssh KULLANICI@bekci.local "mkdir -p modbus-rtu-ids && tar xf kod.tar -C modbus-rtu-ids"
  ```
  Pi 5'te sonra `bash kurulum/pi5_bekci_kur.sh`. Pi 4 için aynı adımlar `saldirgan.local` ile, sonra
  `python3 -m venv .venv && .venv/bin/pip install -r requirements-duzenek.txt`.

## Donanımda dikkat
- 5V'ler birleştirilmez, GND ortaktır. MAX485 RO → Pi 5 arasında gerilim bölücü şart, yoksa pin yanar.
- `docs/MONTAJ.md` bias direncini anlatmıyor; hat boştayken çöp bayt görülürse `kurulum/ENVANTER.md` bölüm 5.
- STM32 RX: `sX_harici.bin` + RO'dan 5 V'a 10 kΩ (`kurulum/ENVANTER.md` bölüm 2).
- `s2_harici.bin` F401RE'de GERÇEK hatta doğrulandı (21 Aralık). `s3_harici` L152RE'de doğrulandı (21 Aralık akşam).
- Jumper kabloları kopuk olabiliyor: sessiz kart görünce önce kabloyu OpenOCD ile ölç (Durum'a bak).
- Pasif USB çoklayıcı (VID_214B) aygıt takılınca tüm COM portlarını bir an düşürdü; kartları mümkünse
  doğrudan laptopa tak.
- Waveshare USB'si takılı değilken hat boşta yüzer: LD2 sürekli yanar (gürültü baytları). Master
  takılınca söndü; ayrı bias direnci şimdilik gerekmedi.

## Durum (21 Aralık 2026)
Bitti: tüm yazılım, sanal hatta testler, sentetik deneyler, 13 sayfalık rapor taslağı.
HP kurulumu: `.venv` + `requirements.txt`, pytest 31 geçti / 1 atlandı (amqtt yok, kapsam dışı).
**İlk gerçek hat:** HP + Waveshare (COM4) + F401RE (S2, `s2_harici.bin`) + MAX485 breadboard;
`hat_testi --port COM4 --adres 2`: 10/10 ve 200/200 doğru, ort. cevap 13,3 ms. Sonlandırma/bias yok.
Breadboard: çip 4–7. sütun, çentik solda; 5V→j4, GND rayı→j7, 10k c4–h4, D2→a4, D7→a6, b5–b6
köprü, D8→a7, Waveshare B-→g5, A+→g6, ⏚→GND rayı.
S1 (G071RB) arızalı: micro-USB girişi temassız, JP2/CN4 kapakları da denendi, olmadı. Yerine bir
F401RE daha gelecek. S1 kodu F401 için derlendi: `build/s1_f401_harici/s1_f401_harici.bin`
(`derle_win.ps1 -Kart s1 -Mcu f401 -Harici`; HP'de Arm GNU Toolchain 14.2 + `%USERPROFILE%\stm32-paketler`
içinde yalnız F4 paketleri). İçerik kontrol edildi (adres 1, sıcaklık/nem değişkenleri) ama KARTTA DENENMEDİ;
bu derleyiciyle üretilen hiçbir .bin henüz kartta doğrulanmadı.

**S3 (L152RE) ÇALIŞTI (21 Aralık akşam):** `s3_harici.bin`, çip 14–17. sütun (çentik 14), 5V→j14,
GND j17→ray, 10k c14–h14, D2→a14, b15–b16 köprü, D7→a16, D8→a17, hat h5→h15 (B), i6→i16 (A).
S2+S3 aynı hatta 200/200 + 200/200, ort. 13,3 ms; bias/sonlandırma yok. **Gün boyu süren arızanın nedeni
BOZUK JUMPER KABLOSUYDU** (D2 sarısı: kart pinine hiç ulaşmıyordu). Öğleden sonraki A/B, bias, çip
değişimi denemeleri bu yüzden sonuçsuzdu; o sıradaki "S2 bozuluyor" belirtisi ayrı (kablolar o zaman
farklı yerdeydi), bugünkü düzende tekrar etmedi.
**Teşhis yöntemi (işe yaradı):** OpenOCD (xPack 0.12, winget) ile kartın yazmaçlarını çalışırken OKU
(yazmadan): `adapter serial <seri>` + `target/stm32l1.cfg` ya da `stm32f4x.cfg`, `read_memory`.
GPIOA_IDR bit10 = D2. Kablo ucunu bilinen 5V (S2'nin g4'ü) ve GND'ye götürüp değişen biti bul.
Betikler: `kurulum/openocd/` (`pa10.tcl`, `portlar.tcl`, `oku_l1.tcl`). Kart seri sonları: eski F401 (S2)
…082126, yeni F401 (S1) …054117, L152 (S3) …104318.
Yükleme: sürükle-bırak, hedef enerjisizken takılırsa "no embedded flash" FAIL.TXT verip takılı kalıyor;
OpenOCD `program <bin> 0x08000000 verify reset exit` güvenilir.

**ÜÇ SLAVE'Lİ HAT ÇALIŞIYOR (21 Aralık gece):** S1 = yeni F401RE (`s1_f401_harici.bin`, BU LAPTOPTA
derlendi → Windows derleyici kartta doğrulandı), çip 24–27 (çentik 24), 5V→j24, GND j27→ray, 10k c24–h24,
D2→a24, b25–b26, D7→a26, D8→a27, hat i15→i25 (B), j16→j26 (A).
`hat_testi --adres 1 2 3 --tekrar 200`: 200/200 ×3, ort. 13,3 ms. Bias/sonlandırma yok.
S1 arızalarının nedeni de kablo/temas: yeni kartın JP6 atlaması oynamıştı (hedef 0 V), sonra bir kablo
değiştirilince düzeldi. `hat_testi` etiketi hâlâ "S1 (G071RB)" yazıyor; S1 şu an F401RE.

Sırada:
1. ~~`hp_kur.bat` + testler~~ ✅
2. ~~S2~~ ✅ → ~~S3~~ ✅ → ~~S1 (F401RE)~~ ✅. **G071 KESİN ÇIKARILDI (kullanıcı kararı, 21 Aralık):**
   S1 = F401RE kalır. Hoca belgelerindeki "üç farklı işlemci ailesi (G071/F401/L152)" artık İKİ aile
   (F4 ×2, L1). Final raporda açıkça yazılacak: G071'in USB girişi arızalandı, yerine F401RE; elektriksel
   iz karşılaştırması iki aile + aynı modelden iki kart üzerinden yapılır.
3. Pi 5 bekçi dinlemesi, trafik ışığı, panel. **22 Aralık sabah durumu:** SD kart (Imager 2.1, Trixie 64-bit,
   hostname `bekci`, kullanıcı `abdulkadir`, Wi-Fi SUPERONLINE_Wi-Fi_54D6) yazıldı. **Pi 5 AÇILMIYOR:** yalnız
   kırmızı LED; Dramex 5V 3A ile yeşil bir kez yanıp sönüp kırmızıya dönüyor. Envanterde "Pi 5 + 27 W adaptör"
   yazıyor, resmi adaptör var mı sorulacak. Elde Pi 4 Model B ×3 (Rev 1.5, 8 GB), SD ×2. Aynı kart **Pi 4'te
   çalışıyor**: IP 192.168.1.10 (`bekci.local` laptoptan çözülmüyor, IP kullan), ilk açılış ~8 dk.
   Laptop SSH anahtarı (`~/.ssh/id_ed25519`) Pi'ye eklendi → Claude parolasız bağlanır; `sudo` PAROLA
   İSTER → sudo'lu komutları kullanıcı kendi PowerShell'inde `ssh -t ... "sudo ..."` ile çalıştırır.
   Uzun komutlar yapıştırınca satıra bölünüp bozuluyor: betiği scp ile gönder, tek kısa satırla çalıştır.
   PS 5.1 ssh argümanında iç çift tırnakları siler: uzak komutu tek tırnakla ver.
   Kod `~/modbus-rtu-ids`, `pi5_bekci_kur.sh` çalıştı (hepsi ✅). Pi 4 için `config.txt`'ye `[pi4]
   dtoverlay=disable-bt [all]` eklendi (mini UART parity desteklemez) → GPIO14/15 = TXD0/RXD0, ttyAMA0 ✓.
   SIRADAKİ: bekçi MAX485 (4. çip, "şüpheli" diye ayrılan; sorun kablodaydı) 34–37. sütun, çentik 34:
   köprü b35–b36, c36–c37, a37→GND rayı, j37→GND rayı, hat h25→h35 (B), g26→g36 (A), bölücü
   680 c34–c40, 680 d40–d43, 680 b43–b46, a46→GND rayı; Pi: 5V pin 2→j34, GND pin 6→ray, GPIO15 pin 10→a40.
   Rapor: bekçi Pi 4'te kalırsa "Pi 5 gecikme ölçümü" sözü düzeltilecek.
   **BEKÇİ HATTA, ÇALIŞIYOR (22 Aralık 14:34):** yukarıdaki bağlantı kuruldu (4. çip "MAX485CPA 0422" sağlam).
   Bekçi bağlıyken S1–S3 200/200. `gateway.dinle` 40 sn: 550 çerçeve, 1 bozuk (başlangıçta yarım çerçeve);
   istek 274, cevap 275, hepsi CRC ok. Python başlangıcı Pi 4'te ~10 sn: kayıttan önce dinleyiciyi erken başlat.
   **ZAMANLAMA SINIRI (önemli, raporda yazılacak):** PL011 UART baytları FIFO'da tutup ~1,7 ms sessizlikten
   sonra (ya da FIFO yarı dolunca) teslim ediyor. Bir istek (8 B) + cevap (7 B) = 15 bayt TEK okumada geliyor
   (20/20 ölçüm) → cevabın `t_ns`'i isteğinkiyle aynı, cevap `bosluk_us` = 0 (268/275). İstekler arası boşluk
   (~62 ms) ölçülebiliyor; slave dönüş süresi ÖLÇÜLEMİYOR. Gerçek veriyle eğitim kendi içinde tutarlı olur ama
   sentetik veriyle (cevap boşluğu > 0) dağılım farkı var. Hassas zamanlama F407 gözüyle (ADC) gelir.
4. ~~Pi 4 saldırgan, tek saldırı denemesi~~ ✅ (22 Aralık). Saldırgan = 2. Pi 4 (192.168.1.11, `saldirgan`,
   kod+venv `requirements-duzenek.txt` kurulu), 2. Waveshare (FTDI) `/dev/ttyUSB0`, B-→j35, A+→j36, GND→ray
   (bekçinin B/A sütunlarına tap). Saldırgan boşta: S1–S3 200/200. **Uçtan uca denendi:** bekçi kaydederken
   saldırgan `tek C2` (pompaya sahte FC05/FC06 yazma), master normal trafik. Bekçi 696 çerçeve: 338 FC04
   okuma + 3 FC05 saldırı + 18 bozuk (saldırgan/master çakışması). Saldırgan log 22 olay, her çerçeve
   `{tur:C2, ham}` etiketli. Master saldırı anında 109–119/120 (beklenen; saldırı hatta görünüyor).
   **DİKKAT G1–G3 öncesi:** etiketleme (`saldiri.etiketle`) bekçi (.10) ve saldırgan (.11) zaman
   damgalarını birleştirir → iki Pi'nin SAATİ senkron olmalı (kalite eşiği 60 ms). NTP'yi doğrula.
5. G1, G2, G3 kayıtları. **Teslim = sunum + CANLI DEMO (kullanıcı 22 Ara teyit etti)** → trafik ışığı + panel
   KAPSAM İÇİ. Kayıt orkestrasyonu: `scratchpad/kayit_al.ps1 -G G1 -Senaryo yogun -Tohum 11 -H1 1 -H2 3`
   (bekçi RAM'e `/dev/shm` yazar → SD takılması yok; master Start-Job COM4; saldırgan bloklar ~23 dk).
   Toplama: `kurulum.topla G1 --kullanici abdulkadir --bekci 192.168.1.10 --saldirgan 192.168.1.11`.
   **Öğrenilenler:** (a) bekçi SD'ye yazarsa 5–13 s takılır → RAM şart. (b) laptop RAM dolunca Claude bg-shell
   reaper kaydı öldürür → Spotify/WhatsApp/tarayıcı kapat (>3 GB boş). (c) packagekit maskelendi (iki Pi).
   **G1 ✅ (22 Ara 17:20):** yogun, 47281 çerçeve, 14 aile eşleşti, bozuk %0,5, en uzun sessizlik 0,2 s.
   **CANLI DEMO ÇALIŞIYOR ✅ (22 Ara):** bekçide `gateway.panel` (tekrar modu, G3'ü gerçek modelle
   oynatır) → web paneli `http://192.168.1.10:8000` + fiziksel trafik ışığı MODÜLÜ (dahili dirençli,
   4 pin GND/R/Y/G → bekçi fiziksel pin 9/11/13/15 = GPIO -/17/27/22). Ekran+LED senkron: saldırı kırmızı,
   normal yeşil, kararsız sarı. Başlatma: `bash kurulum/demo_baslat.sh` (Pi'de). Pi'nin venv'i
   --system-site-packages ve onnxruntime/fastapi/uvicorn/RPi.GPIO/lgpio HEPSİ kurulu. Pi deposu git
   DEĞİL (scp kopyası); güncel dosyalar tek tar ile scp'lendi. trafik.py GPIO gerçek modda açıldı.
7. **ESP32 KABLOSUZ (akış) GERÇEK DONANIMDA ✅ (22 Ara gece):** ESP32 akış düğümü WiFi+MQTT ile
   çalışıyor. Zincir: Modbus FC05 pompa ON (`testbed/pompa.py COM4 on`) → S2 firmware PA6=HIGH →
   ESP32 GPIO27 dijital okur → `tesis/akis=15` MQTT'ye; OFF → akış 0. Broker = **amqtt** bekçide
   **0.0.0.0:1884** (mosquitto 1883'te localhost kaldığından 1884). ESP IP 192.168.1.12. Flash: Arduino
   IDE'nin gömülü arduino-cli'si (`...Arduino IDE/.../arduino-cli.exe`), **esp32:esp32@2.0.17** (3.x çip
   libleri çok büyük/yavaş indi → 2.0.17). ESP otomatik indirme moduna geçmez → elle BOOT tut+EN+bırak.
   **esp_sensor.ino WiFi ŞİFRESİ: IDE dosyayı `firmware/esp32/esp_sensor/`'a taşıdı, orada şifre VAR,
   .gitignore'da, ASLA commit etme.** Repo'daki `firmware/esp32/esp_sensor.ino` placeholder.
   STM32 ikinci kanal: F401 dijital PA6 (pompa), L152 DAC PA4 (tank, register ile). S2 `s2_kanal.bin`,
   S3 `s3_kanal.bin` flashlı. **SEVİYE KANALI DA GERÇEK ✅ (22 Ara gece):** L1 paketi indirildi,
   S3 DAC ile derlendi+flashlandı (OpenOCD `target/stm32l1.cfg`, Cortex-M3), 2. ESP32 `SENSOR_SEVIYE`
   olarak COM8'e flashlandı (IP .13), tank PA4(A2)→ESP32 GPIO34+GND bağlandı. `tesis/seviye` tankın
   DAC gerilimini yansıtıp değişiyor (34→16, boşalma). Akış ESP IP .12 COM7, seviye ESP .13 COM8.
   ESP sensör tipi: `#define SENSOR_TIPI` satır 24 (flashtan önce SEVIYE yap, sonra AKIS'a geri al;
   dosya gitignore'da, şifre var, grep/sed ile değiştir echo etmeden).
   **DİKKAT: bekçi Pi 22 Ara gece İKİ KEZ kendiliğinden REBOOT oldu** (~22:03 ve ~23:1x, ikisi de kart
   takıp çıkarırken) → her seferinde broker+panel+/tmp gitti. `vcgencmd get_throttled`=0x0 (kronik
   undervoltage YOK) → muhtemelen güç kablosu teması oynuyor; SERGİDE GÜÇ KABLOSUNU SABİTLE. Reboot
   sonrası elle yeniden başlat (broker: scratchpad/broker1884.sh scp+bash; panel: demo_baslat.sh scp+bash
   — Pi deposu git DEĞİL). İleride: broker+panel'i @reboot/systemd ile otomatik başlatmak reboot'u
   kendiliğinden toparlar (yapılmadı).

6. ~~Gerçek veriyle eğitim/tabanlar~~ ✅ (22 Ara). **Üç gece de ✅:** G1 yogun 47281, G2 sakin 23265,
   G3 mudahale 23056 çerçeve; 14 aile eşleşti. Eğitim G1+G2, test G3. **CNN-BiGRU G3 Makro-F1 0.756**
   (doğrulama 0.833); tabanlar RF 0.667, XGB 0.612, kural 0.592/yakalama 0.478. Reproducible üretici
   `docs/rapor/gercek_uret.py` → `docs/model/sonuclar/gercek/sonuc.json` (Bölüm 12 html). `model.tabanlar`
   VARSAYILAN `--json` sentetik dosyanın üstüne yazıyor: gerçek için ASLA varsayılanla çalıştırma (geri
   yüklendi). Gerçek veri repoda: `data/labeled_gercek`, `data/raw_gercek`, `models/gercek/model.pt`.
   **RAPOR DÜRÜSTLÜK AÇIKLARI — ÇÖZÜLDÜ ✅ (22 Ara gece):** özet/mimari/sonuc + mimari.svg.html hepsi
   düzeltildi: Pi 5→Pi 4 (Pi 5 açılmadığı için bekçi Pi 4'te kaldı), "üç aile"→iki aile (F4×2+L1,
   G071 arızası açıklandı), ESP32 akış "gerçek donanımda çalışıyor"/seviye+F407 "gelecek çalışma".
   Bölüm 12 gerçek sonuç (0,756). Rapor yeniden üretildi, 0 doldurulmamış yer tutucu.
7. **Raporda 6 kaynak — DOLDURULDU ✅ (gerçek referanslar):** Ochiai RS-485 (IEEE Comm Mag 2023,
   doi 10.1109/MCOM.002.2200553 — yazar aggregator'dan, kullanıcı son kontrol etsin), Polat/Türkoğlu
   ESWA 2022 (GRU/LSTM SDN-SCADA), Belenguer federe IDS (arXiv:2204.12443), Türkoğlu grubu Sensors 2024.

## TESLİM: Çarşamba 23 Aralık 2026, en geç Cuma 25 Aralık (kullanıcı 21 Aralık'ta değiştirdi)
Eski hedef 22 Aralık'tı. **Kapsam (kullanıcı kararı, 21 Aralık):**
- Referans: hocanın gördüğü `docs/hoca/Hoca_Onay_Bitirme_Projesi_Ozeti.pdf` + `Bitirme_Ilerleme_Raporu.pdf`
  (16 Aralık; geri bildirim ilerleme raporuna geldi) ve 18 Aralık kısa e-posta. `docs/rapor/` final taslağı
  HOCAYA GİTMEDİ; 23 Aralık Classroom'a yüklenecek, düzeneğe göre düzenlenebilir.
- Hoca belgeleri vaat ediyor: S1 G071 + S2 F401 + S3 L152 ("üç farklı işlemci ailesi, elektriksel izleri
  karşılaştırmayı sağlar"), F407 göz, 2 ESP32 (akış, seviye) MQTT, Pi 4 saldırgan, Pi 5 bekçi.
- Test B: ikinci saldırgan cihaz GEREKMEZ (sentetikte `model/kanit.py` yeni_cihaz ile simüle); gerçekte tek Pi 4.
- ESP32: fiziksel sensör yok. Slave'in simüle ettiği süreç ikinci kablolu kanaldan okunup MQTT'ye verilir:
  akış = pompa slave'i (F401) pompa açıkken bir GPIO'yu 1 yapar, ESP32 dijital okur; seviye = tank slave'i
  seviyeyi PWM görev oranı verir, ESP32 pulseIn ile ölçer. 3,3 V doğrudan, GND ortak, kondansatör yok.
  Kodda YOK: `esp_sensor.ino` GPIO34 analog okuyor, STM32 tarafı bir şey çıkarmıyor. Boş pinler pin
  dizilişinden seçilecek. Raporda "sensör yerine slave'in simüle ettiği süreç ikinci fiziksel kanaldan" yazılır.
- ÖNCELİK: (1) üç slave'li hat + Pi 5 bekçi + Pi 4 saldırgan + G1–G3 kayıtları, (2) ESP32, (3) F407 (kodu
  CubeIDE ister, hiç derlenmedi). Yetişmeyen "gelecek çalışma"; yarım düzenekten sonuç yazılmaz.
Saat ve teslim biçimi (PDF/sunum/demo) bilinmiyor, sor.
Karar noktası: 20 Aralık akşamı üç kayıt tamam değilse eksik kayıtla sonuç uydurma; sentetik sonuçlar +
eldeki gerçek hat testi dürüstçe, ayrı verilir. Tek gerçek oturum varsa yalnız test olarak kullanılır
(sentetikle eğitilmiş model) ve böyle yazılır.

## P0 ilerleme (HP ajani, 23 Aralik)
- **P0-1 YANLIS ALARM — BITTI.** Teshis: G3'te 131/359 normal pencere yanlis alarm; 116'si X1
  (low-and-slow) sinifina (normale benzer tasarim), %98.5'inde normal 2. en yuksek, saldiriya komsu
  DEGIL -> marjinal yanlis siniflama. Dogrulamada (G1+G2) yanlis alarm 0.514 (G3'ten yuksek) -> dagilim
  kaymasi degil, dogrulamada cozulebilir. Care: normal-logit karar onyargisi b, SADECE G1+G2 dogrulama
  makro-F1'ini maksimize ederek secildi (b=0.75), G3 bir kez olculdu. SONUC (G3): yanlis alarm
  0.365->0.156, makro-F1 0.756->0.761, yakalama 0.991->0.955, normal recall 0.635->0.844. Kod:
  docs/rapor/gercek_uret.py (esik_sec + _tahmin), esik models/gercek/esik.json'a yazildi, rapor yeniden
  uretildi. **POSTER sayilari (ham.ana) degisti (0.756->0.761, YA 0.365->0.156): poster hocaya onaya
  gidecegi icin kullaniciya SORULDU, henuz regenerate EDILMEDI.**