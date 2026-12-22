# Hocanın istekleri → kalan işler (Mac'teki Claude'dan, 22 Aralık 2026)

Bu dosya, HP'deki ajanın teslime kadar yapacağı işlerin listesidir. Dayanağı üç belgedir: hocanın 18 Aralık
e-postası, hocaya giden `docs/hoca/Bitirme_Ilerleme_Raporu.pdf` (16 Aralık) ve bölümün resmi belgeleri
(`docs/teslim/bolum/`). Sıra önemlidir: önce P0, sonra P1, P2 yalnızca zaman kalırsa.

**Takvim:** Sunum **25 Aralık Cuma 13:30–15:30**, Jüri Heyeti-1, 4. Oturum. Süre 5–7 dk, slayt ya da poster,
**yazılım çalışır durumda olmalı**. Final rapor Classroom'a **25 Aralık 17:00**'ye kadar yüklenir; sunum günü
ciltli basılı bir kopya da götürülür (bölüme bir kopya zorunlu). Poster hocanın e-posta onayından sonra basılır.

## Değişmez kurallar
- Sayı ve kaynak uydurma. Sentetik ve gerçek sonuçlar her yerde ayrı verilir.
- **G3 test gecesine bakarak hiçbir şey ayarlanmaz** (eşik, hiperparametre, öznitelik). Ayar G1+G2'den
  ayrılan doğrulama kısmında yapılır; G3'te yalnız son ölçüm alınır.
- Her doğrulanmış adımda commit + push. CLAUDE.md "Durum" bölümünü güncelle.
- Bir sonuç kötü çıkarsa öyle yazılır. Kötü bir sonucu dürüstçe açıklamak, iyi görünen ama sorgulanınca çöken
  bir sayıdan daha değerlidir.
- **Poster (`docs/poster/`):** Mac'teki Claude düzeltti (commit'e bak). Metnini değiştirmeden önce kullanıcıya
  sor. Gerçek veri sayıları artık `docs/model/sonuclar/gercek/sonuc.json` içindeki `ham.ana` ve `ham.taban`
  alanlarından okunuyor: sonuçlar değişince yalnız `.venv\Scripts\python docs\poster\olustur.py`
  çalıştır. JSON yapısını değiştirirsen `olustur.py`'yi de
  uyarla. Betik, PDF tek sayfa değilse hata verir (kılavuz tek sayfa ister); hatayı susturma, metni kısalt.

## Ne değişti, ne eksik (özet analiz)

| Konu | İlerleme raporunda (hocaya gitti) | Şimdi | Not |
|---|---|---|---|
| S1 | G071, "üç işlemci ailesi" | F401RE (G071 arızalı) → iki aile | Raporda açıklandı ✅ |
| Bekçi | Pi 5, "Pi 5'te gecikme ölçümü" | Pi 4 (Pi 5 açılmadı) | Gecikme ölçümü yapılmadı → **P0-4** |
| ESP32 | Fiziksel akış/seviye sensörü | Slave'in simüle sinyali ikinci kanaldan + MQTT, iki kanal da çalışıyor | Bağımsız sensör değil; modele girmiyor |
| F407 göz | Raporda **"Bitti"** yazıyordu | Gelecek çalışma | Raporda dürüstçe yazılmalı; hoca sorabilir |
| Sentetik | Makro-F1 0,83; federe 0,88 > merkezî 0,80 | 0,557; federe 0,551 ≈ 0,542 (5 tohum) | Neden değişti, raporda açıklanmalı (N0 sızıntısı) |
| Gerçek | Planlıydı | G3 Makro-F1 0,756 (RF 0,667, XGB 0,612, kural 0,592) | **Yanlış alarm 0,365** → **P0-1** |
| 6G | Ayrı bölüm (hocanın 3. isteği) | Raporda "6G" hiç geçmiyor | **P1-2** |
| Panel | "1 saniyede uyarı" hedefi | Demo çalışıyor, süre ölçülmedi | **P0-4** |
| Sahte MQTT saldırısı | Raporda söz verildi | Gerçekte denenmedi | **P2-1** |

| Hocanın 18 Aralık isteği | Durum |
|---|---|
| Gece bazlı eğitim/test ayrımı | ✅ |
| Sentetik ve gerçek ayrı | ✅ |
| Katkıyı net yaz, önceki çalışmaları an | ⚠️ Rapora kaynak eklendi; katkı paragrafı netleşmeli (**P1-2**) |
| Her kanıtı çıkarıp düşüşü gösteren tablo | ⚠️ Yalnız sentetikte, K3 ve K4 simüle → gerçek veride ablasyon **P0-2** |
| Pi 4'ten normal trafik | ✅ N0 (gerçekte tek saldırgan cihaz var; "cihaz mı" testi sentetik) |
| Yerel çalışma = gizlilik | ⚠️ Posterde düzeltildi, raporda ayrı başlık olmalı (**P1-2**) |
| Dil modeli yerel (Ollama) | ✅ Raporda gelecek çalışma |
| Federe sonucunu farklı tohumlarla tekrarla | ✅ 5 tohum, "denk" çıktı. Raporda "hocanın şüphesi doğrulandı" diye açıkça yaz |

## P0: sunumdan önce (24 Aralık akşamına kadar)

**P0-1. Gerçek hatta yanlış alarm (0,365) — en önemli iş.** Model saldırıların %99'unu yakalıyor ama normal
pencerelerin üçte birinde alarm veriyor. Posterdeki ilk araştırma sorusu tam olarak bu.
1. Teşhis: G3'te yanlış alarm veren normal pencereler hangi sınıfa gidiyor (karışıklık matrisi)? Bunlar
   saldırıya yakın ya da etkilenmiş pencereler mi, N0 çerçeveli pencereler mi, belli bir slave mi? Bulguyu
   yaz.
2. Çare, yalnız G1+G2 doğrulama kısmıyla seçilir: karar eşiği (normal olasılığına eşik ya da maliyet
   ağırlığı), sınıf ağırlığı, normal pencere oranı. Seçilen ayarla G3'ü **bir kez** ölç.
3. Raporda "önce/sonra" diye iki satır ver. Düzelmezse de olduğu gibi yaz ve nedenini tartış (sentetikten
   gerçeğe dağılım farkı, UART tamponu yüzünden cevap boşluğunun 0 olması vb.).

**P0-2. Gerçek veride ablasyon tablosu (hocanın asıl istediği).** G1+G2 → G3, **5 tohum, ortalama ± std**:
tam model, −K1, −K2, −K3. K4 sütununa "ölçülmedi (F407 yok)" yaz; sentetik K4 sonucu ayrı tabloda kalır.
Aynı 5 tohumu ana modele ve tabanlara da uygula; şimdiki 0,756 tek çalıştırma.

**P0-3. Adil kıyas.** Kural tabanı yalnız var/yok kararı veriyor; 15 sınıflı Makro-F1 ile kıyası yanıltıcı.
Gerçek veride tüm yöntemler için **ikili F1 + yanlış alarm** tablosu da üret (sentetikteki tablonun aynısı).

**P0-4. Pi 4'te uç ölçümleri (Pi 5 sözünün yerine).** Bekçide:
- ONNX çıkarım süresi, pencere başına ort. ve p95 ms (≥1000 pencere).
- Uçtan uca alarm gecikmesi: saldırı çerçevesinin bekçiye ulaşmasından kırmızı ışığa kadar (≥20 saldırı).
  "1 saniye" hedefi tutuyor mu, yaz.
- İstersen karşılaştırma için Pi'den internete ping RTT (yalnız örnek olarak etiketle).

**P0-5. Sergi demosu sağlam olsun.**
- Bekçi Pi 22 Aralık gecesi iki kez kendiliğinden yeniden başladı → broker (1884) ve paneli **systemd**
  servisi yap, açılışta kendiliğinden kalksın. Güç kablosunu sabitle.
- **Salonda ev Wi-Fi'ı (SUPERONLINE) olmayacak.** ESP32'ler ve panel ona bağlı. Laptop hotspot'u ya da Pi
  erişim noktası ile çevrimdışı çalışan bir düzen kur; ESP32 WiFi bilgisini ona göre flashla (şifre dosyası
  gitignore'da kalsın). Evde bu düzenle uçtan uca bir prova yap.
- `kurulum/SERGI_KONTROL.md` yaz: kurulum sırası, açılış komutları, yedek plan (canlı hat çalışmazsa
  `gateway.panel` tekrar modu + kayıtlı G3), sökme listesi.
- `hat_testi` etiketi hâlâ "S1 (G071RB)" diyor → "S1 (F401RE)".

## P1: final rapor (25 Aralık 17:00)

**P1-1. Resmi şablona geçiş — zorunlu.** `docs/teslim/bolum/Bitirme-Projesi-Yazim-Kilavuzu-ve-Sablonu1.docx`
okunsun; rapor Word (.docx) olarak bu düzene taşınsın, PDF'i de üretilsin. Kılavuzun özü:
- A4, kenar boşlukları sol 3 cm, diğerleri 2,5 cm; Times New Roman 12 pt, 1,5 satır, iki yana yaslı, ilk
  satır girintisi 1 cm, paragraf önce/sonra 6 nk; tablo ve şekil içi 2 pt küçük; anlatım 3. tekil şahıs,
  edilgen yapı.
- Sıra: dış kapak, iç kapak, onay sayfası, bildirim sayfası, önsöz, içindekiler, özet, **Abstract
  (İngilizce)**, tablolar/şekiller listesi, simge ve kısaltmalar, giriş, ana bölümler, sonuç ve öneriler,
  kaynakça (**APA**), ekler, özgeçmiş. Sayfa numarası: ön sayfalar Romen, girişten itibaren Arap.
- Örnek sayfalar kılavuzun EK-1 ile EK-13'ünde.

**P1-2. İçerik.** Puanlama `Ek-2-Final_Raporu_Degerlendirme_Tablosu`'ndadır: problem 10, yöntem 15,
gerçekleştirme 20+10, analiz 10, alternatifler/öneriler 5, özgünlük 10, yazım 20. Buna göre:
- **Katkı paragrafı:** RS-485 sinyalinden tespit (Ochiai ve ark., 2023), SCADA'da LSTM/GRU (Polat, Türkoğlu
  ve ark., 2022; Oyucu ve ark., 2024), federe IDS (Belenguer ve ark., 2022) daha önce yapıldı. Bu projenin
  farkı dört kanıtı birlikte sınamak ve ablasyonla katkılarını ölçmek. "İlk" deme.
  Ochiai künyesi doğrulandı: H. Ochiai, M. D. Hossain, P. Chirupphapa, Y. Kadobayashi, IEEE Communications
  Magazine, 2023, doi:10.1109/MCOM.002.2200553. Polat/Türkoğlu: Expert Systems with Applications 197,
  116748, 2022, doi:10.1016/j.eswa.2022.116748.
- **Gizlilik** başlığı: çıkarım yerel, SCADA verisi tesisten çıkmaz; federe öğrenmede ham veri paylaşılmaz;
  ileride dil modeli eklenirse yerel (Ollama).
- **6G** başlığı: ilerleme raporunda söz verildi. Yapılan: uçta YZ (P0-4 ölçümleri) ve federe öğrenme
  (sentetik, 5 tohum). Yapılmayan: Open5GS/UERANSIM ağ dilimi → gelecek çalışma. "6G kullandım" deme.
- **"Plan → gerçekleşen" tablosu:** ilerleme raporundaki her vaat, durumu ve nedeni (G071, Pi 5, F407,
  ESP32 sensörü, sahte MQTT saldırısı, 1 sn alarm). Hoca o raporu okudu; farkları raporun kendisi söylesin.
- **Eski sayılar neden değişti:** 0,83 ve 0,88/0,80 geçersiz; N0 master sorgularının kopyasıydı, model
  tekrar oynatmayla karıştırıyordu. Düzeltildi, 5 tohumla tekrarlandı.
- Gerçek sonuçlar bölümü: P0-1, P0-2, P0-3, P0-4 tabloları; sentetik sonuçlar ayrı bölümde.
- Sınırlılıklar: tek saldırgan cihaz, üç gece, UART tamponu (cevap süresi ölçülemiyor), K3/K4 simüle,
  ESP32 bağımsız sensör değil.

**P1-3.** `Ek-6-Hak_Devri_ve_Feragat_Beyani` kullanıcıya hatırlatılsın (danışmanla birlikte doldurulur).
Jüri formu (`Ek-3`): sunum 25, soru-cevap 15, çalışan sistem 10 puan → demo ve soru hazırlığı önemli.

## P2: zaman kalırsa
1. Kablosuz çapraz kontrolün gerçek denemesi: sahte MQTT yayını ve tank seviyesine sahte Modbus cevabı →
   kablolu/kablosuz uyuşmazlık alarmı. Kısa bir oturum, sayılarıyla "ilk gösterim" olarak yaz.
2. F407 elektriksel göz: başlama. Rapor ve posterde gelecek çalışma olarak kalsın.

## Bitince kullanıcıya rapor ver
Her P0 maddesi için: ne yapıldı, sayılar (ort ± std), commit numarası. Poster sayıları değiştiyse yeni
PDF'in tek sayfa olduğunu ve hangi sayıların değiştiğini söyle (poster hocaya onaya gidecek).
