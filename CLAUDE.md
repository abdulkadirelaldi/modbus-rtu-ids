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
- `s2_harici.bin` F401RE'de GERÇEK hatta doğrulandı (21 Aralık). `s3_harici` denendi, çalışmadı (Durum'a bak).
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

**S3 (L152RE) ÇALIŞMADI, bırakıldı (21 Aralık):** `s3_harici.bin` yüklendi. Hatta bağlanınca S3 0/200,
S2 158–189/200 (tek başına 200/200). S2'nin bozuk çerçeveleri = sağlam çerçeve + sonda tek çöp bayt.
S3 sorgularda LD2 yakıyor (LED her bayt grubunda yanar, geçerli çerçeve demek DEĞİL), cevabı sessiz ya
da 1–2 çöp bayt. Elenenler: kablolama sıfırdan kuruldu (çip 10–13. sütun), ikinci çip denendi, A/B ters
(sürekli 00 verdi, geri alındı), bias 10k/10k (A→5V, B→GND), L152 doğrudan laptop portunda (çoklayıcı
değil). Not: enerjisiz MAX485 hattı yükler, "S3 enerjisizken de S2 bozuk" testi çip arızası kanıtı DEĞİL.
Kalan başlıca şüpheli: L152 kodu (hiç denenmedi). Sonraki deneme: S3 kodunu F401'de koşturmak ya da
F401 kablolarını S3 çipine taşıyarak çip/kod ayrımı.

Sırada:
1. ~~`hp_kur.bat` + testler~~ ✅
2. ~~S2 tek kart~~ ✅ → ~~S3~~ ❌ (yukarıda) → akşam S1 yerine gelecek F401RE (`s1_f401_harici.bin`)
3. Pi 5 bekçi dinlemesi, trafik ışığı, panel
4. Pi 4 saldırgan, tek saldırı denemesi
5. G1, G2, G3 kayıtları → `python -m kurulum.topla G1 --kullanici ...`
6. Gerçek veriyle eğitim/tabanlar, Pi 5 gecikme ölçümü, rapor Bölüm 12
   (OTOMATİK DOLMAZ: `docs/rapor/olustur.py` → `gercek()` `docs/model/sonuclar/gercek/*.json` içinde
   `html` alanı bekler ama bunu üreten kod henüz yok; yazılacak)
7. Raporda 6 sarı kaynak alanı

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
