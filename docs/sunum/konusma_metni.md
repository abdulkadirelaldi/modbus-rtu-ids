# Savunma Konuşma Metni

Hibrit SCADA/IIoT Ağları için Uçta Çalışan, Derin Öğrenme Tabanlı Modbus RTU Saldırı Tespit Ağ Geçidi
Abdulkadir Elaldı · Danışman: Doç. Dr. Muammer Türkoğlu · 25 Aralık 2026

İki versiyon var: **7 dakikalık kısa** ve **12 dakikalık tam**. Köşeli parantezler slayt geçişini gösterir.
Sayılar sunum ve raporla birebir aynıdır. Rahat, doğal bir tempoda (~130 kelime/dk) oku; sayıları
söylerken bir an dur.

---

## 7 DAKİKALIK VERSİYON (kısa)

Kullanılacak slaytlar: 1, 2, 4, 6, 7→8, 10, 12, 15. Diğerlerini yedek tut.

**[S1 · Kapak]**
İyi günler sayın jüri. Ben Abdulkadir Elaldı. Bitirme projem, Modbus RTU tabanlı SCADA ve IIoT ağları
için, hatta hiç yazmadan çalışan, derin öğrenme tabanlı bir saldırı tespit ağ geçidi. Danışmanım
Doç. Dr. Muammer Türkoğlu. Bu proje 23 Aralık sergisinde üçüncülük ödülü aldı; bugün gerçek
donanımdaki sonuçları ve sergide aldığım geri bildirimlere verdiğim yanıtları sunacağım.

**[S2 · Problem]**
Önce problemi özetleyeyim. Modbus RTU'da kimlik doğrulama ve şifreleme yoktur; RS-485 hattına erişen
herkes sahte komut gönderebilir ve protokol bunu gerçek komuttan ayıramaz. Çalışan bir tesiste
protokolü değiştirmek pratik olmadığından, çözümü saldırıyı sisteme dokunmadan, hattı dinleyerek
yakalamakta aradım. Temel sorum şuydu: hatta pasif bağlı, düşük maliyetli küçük bir cihaz,
saldırıları düşük yanlış alarmla yakalayabilir mi?

**[S4 · Sistem mimarisi]**
İşte kurduğum gerçek düzenek. Tek bir RS-485 hattı var; üzerinde SCADA bilgisayarı, üç STM32 slave,
bir saldırgan Raspberry Pi ve bir bekçi Raspberry Pi bulunuyor. Kritik nokta şu: bekçinin gönderme
ucu donanımsal olarak kapalı — yani hatta fiziksel olarak hiç yazamaz, tamamen güvenli bir dinleyici.
Bunlar simülasyon değil; Raspberry Pi, NUCLEO kartları, MAX485 sürücüler ve alarm için kullandığım
fiziksel trafik ışığı, hepsi kurduğum gerçek bileşenler.

**[S6 · Veri seti]**
Veri setini kendim ürettim. Saldırgan Pi, çalışan hatta 14 saldırı ailesini gerçek zamanlı gönderiyor;
her çerçeve, saldırganın kendi kaydıyla eşleşip otomatik etiketleniyor — elle değil. Önemli bir tasarım
kararı şu: saldırgan zararsız trafik de gönderiyor, böylece model "bu cihaz konuşuyorsa saldırıdır"
gibi bir kestirme öğrenemiyor. Üç oturum var: G1 ve G2 eğitim için, G3 ise bir test gecesi ve modele
hiç gösterilmedi. Kalite denetimi yaptım; bozuk çerçeve oranı yüzde birin altında kaldı.

**[S7 → S8 · Model ve sonuçlar]**
Model, CNN-BiGRU-dikkat; yalnızca 17 bin parametre, bu yüzden Raspberry Pi üzerinde rahatça
çalışabiliyor. Dört farklı kanıtı birlikte değerlendiriyor: içerik, zamanlama, süreç fiziği ve
elektriksel iz. *(S8'e geç.)* Sonuçların hepsi, modelin hiç görmediği G3 gecesinden: ikili tespit
F1'i sıfır virgül dokuz yüz elli iki — bir saldırı tespit sisteminin asıl ölçütü budur. Makro-F1 sıfır
virgül yedi yüz altmış bir ile Random Forest, XGBoost ve kural tabanı dahil tüm klasik yöntemleri
geçiyor. Alarmların yüzde doksan beşi bir saniyenin altında, üç cihazda ölçüldü; ve tesis verisi hiçbir
zaman dışarı çıkmıyor.

**[S10 · Doğruluğun savunması]**
Sergide "doğruluk düşük" geri bildirimini aldım; buna net bir cevabım var. Bir IDS'in asıl ölçütü ikili
tespittir — saldırı var mı, yok mu — ve orada başarı sıfır virgül dokuz yüz elli iki. Makro-F1'in daha
düşük görünmesi, 14 saldırı alt türünü birbirinden ayırmanın zorluğundandır ve tespit başarısını
olduğundan düşük gösterir. Ayrıca yanlış alarmı belirgin biçimde düşürdüm: eşiksiz modelde yüzde otuz
altı iken, yalnızca doğrulama verisiyle seçtiğim bir karar eşiğiyle yüzde on altıya indi. Eşiği G3 ile
seçmedim; G3'ü yalnızca bir kez ölçtüm.

**[S12 · Jüri geri bildirimleri]**
Diğer geri bildirimleri de tek tek karşıladım. Kablosuz atak: ESP32'ler ölçümü MQTT ile ikinci bir
kanaldan yayıyor, bu register değerinin çapraz kontrolü. 6G: 6G'nin iki temel fikrini — uçta yapay zekâ
ve ham veri paylaşmadan federe öğrenme — çalışan deneylerle gösterdim; radyo katmanının kapsam dışı
olduğunu da açıkça söylüyorum. Elektriksel iz: tasarladım, ancak gerçek kayıtlarda ölçemedim; bunu
dürüstçe gelecek iş olarak bırakıyorum. Paneli de sadeleştirip modernleştirdim.

**[S15 · Kapanış]**
Özetle: hatta yazmayan, düşük maliyetli bir uç cihaz, gerçek hatta saldırıları yüksek başarı ve düşük
gecikmeyle yakalıyor. Teşekkür ederim; sorularınızı almaktan memnuniyet duyarım.

---

## 12 DAKİKALIK VERSİYON (tam)

Tüm ana slaytlar (1–15). Ek slaytlar (16–18) yalnız soru gelirse.

**[S1 · Kapak]**
İyi günler sayın jüri. Ben Abdulkadir Elaldı. Sunacağım bitirme projesi, Modbus RTU tabanlı SCADA ve
IIoT ağları için, hatta hiç yazmadan çalışan, derin öğrenme tabanlı bir saldırı tespit ağ geçidi.
Danışmanım Doç. Dr. Muammer Türkoğlu. Bu proje, geçtiğimiz hafta 23 Aralık'taki bitirme sergisinde
üçüncülük derecesi ve ödül aldı. Bugün size hem gerçek donanımda elde ettiğim sonuçları, hem de
sergide aldığım geri bildirimlere verdiğim yanıtları anlatacağım.

**[S2 · Problem]**
Önce neden bu problemi seçtiğimi anlatayım. Modbus RTU, endüstriyel sahada çok yaygın bir protokol,
ama kimlik doğrulama ve şifreleme içermez. Yani RS-485 hattına erişen herkes sahte komut gönderebilir
ve protokolün kendisi bunu gerçek bir komuttan ayıramaz. Çalışan bir tesiste protokolü değiştirmek
pratik olmadığından, saldırıyı sisteme dokunmadan, yalnızca hattı dinleyerek yakalamak gerekiyor.
Üç araştırma sorusuyla yola çıktım: Hatta pasif bağlı küçük bir cihaz, saldırıları düşük yanlış
alarmla yakalayabilir mi? İçerik, zamanlama, süreç fiziği ve elektriksel iz, tespite ne kadar katkı
veriyor? Ve model gerçekten saldırıyı mı, yoksa saldırganın cihazını mı öğreniyor?

**[S3 · Amaç ve katkılar]**
Projenin dört temel katkısı var. Birincisi, gerçek bir RS-485 test düzeneği kurdum — simülasyon değil,
çalışan donanım. İkincisi, etiketli veri setini kendim ürettim; 14 saldırı ailesi, otomatik etiketleme
ve kalite denetimiyle. Üçüncüsü, dört farklı kanıtı birleştiren hafif bir model geliştirdim; yalnızca
17 bin parametre. Dördüncüsü, bu modeli uçta, Raspberry Pi üzerinde gerçek zamanlı çalıştırdım ve tesis
verisinin dışarı çıkmamasını sağladım. Bu dört madde, aynı zamanda jüri geri bildirimlerinin de
çerçevesini oluşturuyor.

**[S4 · Sistem mimarisi]**
Şimdi kurduğum düzeneğe bakalım. Tek bir RS-485 hattı var, Modbus RTU ile 19200 baud hızında. Hattın
üzerinde SCADA bilgisayarı, üç STM32 slave — sıcaklık, pompa ve tank süreçlerini canlandıran —, bir
saldırgan Raspberry Pi ve bir de bekçi, yani tespit cihazı olan Raspberry Pi var. En kritik nokta şu:
bekçinin gönderme ucunu donanımsal olarak kapattım; DE ve RE uçlarını toprağa bağladım. Böylece bekçi,
yazılımda bir hata olsa bile hatta fiziksel olarak hiçbir zaman yazamaz — tamamen güvenli bir dinleyici.
ESP32'ler, pompa ve tank sinyalini kablosuz, MQTT ile ikinci bir kanaldan okuyor. Bir not: G071 kartı ve
Pi 5 arızalandığı için yerlerine ikinci bir F401RE ve Pi 4 kullandım; bu da elektriksel-iz
karşılaştırmasını iki farklı işlemci ailesi üzerinden yapmamı sağladı.

**[S5 · Gerçek donanım]**
Bu slayttaki fotoğraflar, az önce bahsettiğim bileşenlerin gerçek görüntüleri. Raspberry Pi 4 hem bekçi
hem saldırgan rolünde; üç NUCLEO kartı slave süreçlerini çalıştırıyor; ESP32 kablosuz ikinci ölçüm
yolu; MAX485 hat sürücüsü; ve sağ altta, alarm anında kırmızı yanan fiziksel trafik ışığı. Yani
paylaştığım sonuçlar bir benzetimden değil, çalışan donanımdan geliyor.

**[S6 · Veri seti]**
Jüri için en önemli noktalardan biri buydu: veriyi kendim ürettim. Saldırgan Pi, çalışan RS-485 hattına
14 saldırı ailesini gerçek zamanlı enjekte ediyor. Her çerçeve, saldırganın kendi kaydıyla eşleştirilip
otomatik etiketleniyor — elle etiketleme yok, yer gerçeği saldırganın log'u. Önemli bir tasarım kararı
şu: saldırgan zararsız trafik de gönderiyor, böylece model "bu cihaz konuşuyorsa saldırıdır" gibi bir
kestirme öğrenemiyor; gerçekten saldırının kendisini öğrenmek zorunda kalıyor. Üç oturum aldım: G1 yoğun
ve G2 sakin oturumlar eğitim için; G3 ise ayrı bir müdahale gecesi ve modele hiç gösterilmedi, yalnızca
testte kullanıldı. Kalite denetimi yaptım: bozuk çerçeve oranı yüzde birin altında, hat eşleşmesi tam.
Toplamda yaklaşık on bin pencere; eğitim, doğrulama ve test olarak ayrıldı.

**[S7 · Model]**
Tespit akışı beş adımlı: dinle, çöz, öznitelik çıkar, modele ver, karar. Model CNN-BiGRU-dikkat
mimarisinde ve yalnızca 17 bin parametre — hedefim yüz binin altındaydı, çünkü uçta çalışması gerekiyor.
15 sınıf var: 14 saldırı türü ve normal. En önemli yeni yan, sağda gördüğünüz dört kanıt türünü birlikte
değerlendirmesi: K1 içerik — adres, fonksiyon kodu, CRC; K2 zamanlama — hat sessizliği ve ritim; K3
süreç fiziği — register değerleri ve ESP32 çapraz kontrolü; K4 elektriksel iz — vericinin sinyal biçimi.

**[S8 · Sonuçlar]**
Şimdi sonuçlar — ve hepsi modelin hiç görmediği G3 gecesinden. Dört anahtar sayı: İkili tespit F1'i
sıfır virgül dokuz yüz elli iki; bir saldırı tespit sisteminin asıl ölçütü budur. Makro-F1 sıfır virgül
yedi yüz altmış bir; bu en katı ölçüt, 15 sınıfı birbirinden ayırma. Yanlış alarm sıfır virgül yüz elli
altı. Ve alarmların yüzde doksan beşi bir saniyenin altında, uç cihazda ölçüldü. Alttaki grafik klasik
yöntemlerle karşılaştırma: Makro-F1'de derin model, Random Forest, XGBoost ve kural tabanının hepsini
geçiyor. Dürüst olmak gerekirse: ikili tespitte Random Forest ile başa başız; ama çok sınıflı alt-tür
ayrımında açık ara öndeyiz.

**[S9 · Canlı tespit]**
Sergide aldığım bir geri bildirim de panelin fazla "yapay zekâ ürünü" görünmesiydi. Paneli
sadeleştirip modernleştirdim: koyu tema, kart düzeni, net tipografi. Soldaki ekranda saldırı anında
kırmızı ışık yanıyor; canlı tesis durumu, model olasılıkları ve son kararlar listeleniyor. Aynı anda
fiziksel trafik ışığı da kırmızıya dönüyor, yani operatör ekrana bakmasa bile uyarıyı görüyor. Uçtan
uca alarm gecikmesi ortalama iki yüz kırk iki milisaniye.

**[S10 · Doğruluğun savunması]**
"Doğruluk düşük" geri bildirimine net cevabım bu slayt. Bir IDS'in asıl ölçütü ikili tespittir —
saldırı var mı, yok mu — ve orada F1 sıfır virgül dokuz yüz elli iki. Makro-F1'in daha düşük olması,
14 alt türü birbirinden ayırmanın zorluğundandır ve tespit başarısını olduğundan düşük gösterir. Bir de
yanlış alarmı düşürdüm: tabloda görüldüğü gibi, eşiksiz modelde normal pencerelerin yüzde otuz altısı
yanlışlıkla saldırı sanılıyordu; yalnızca doğrulama verisiyle seçtiğim bir karar eşiğiyle bu, yüzde on
altıya indi — yakalamadan çok az ödün vererek. Çok önemli bir nokta: eşiği G3 test gecesiyle seçmedim;
G3'ü yalnızca bir kez, son ölçümde kullandım.

**[S11 · Kanıt ablasyonu]**
Hangi kanıtın ne kadar önemli olduğunu görmek için her kanıtı tek tek çıkarıp modeli üç farklı tohumla
yeniden eğittim. Dürüst tablo şöyle: Makro-F1'de en belirgin düşüş zamanlama, yani K2 kanıtında görülüyor.
Yanlış alarmı ise en çok register değeri K3 ve içerik K1 bastırıyor; bu kanıtlar çıkarıldığında yanlış
alarm sıfır virgül yirmi ikiden sıfır virgül otuz beşe doğru yükseliyor. Yani her kanıt işe yarıyor;
farklar küçük ve kısmen tohumlar arası değişkenlik içinde. K4 elektriksel iz, bu gerçek kayıtlarda
bulunmadığı için ölçülemedi; onu sentetik veride ayrı inceledim.

**[S12 · Jüri geri bildirimleri]**
Bu tabloda, jürinin yedi geri bildirimini ve her birine ne yaptığımı bir arada topladım: doğruluk, veri
üretimi, kablosuz atak, 6G, elektriksel iz, panel ve rapor tutarlılığı. Çoğunu ayrı slaytlarda gösterdim.
Altını özellikle çizmek istediğim bir şey var: bugün sunduğum her şey, size teslim ettiğim raporla aynı;
hatta raporda veriyle tam örtüşmeyen bir ifadeyi de gerçek sonuçlarla tutarlı hâle getirdim.

**[S13 · Teknik derinlik]**
Üç teknik maddeyi biraz açayım. Kablosuz: ESP32'ler pompa ve tank sinyalini MQTT ile ikinci bir kanaldan
yayıyor; bu, hattaki register değerinin çapraz kontrolü, ve kablosuz yolun kendisi de bir tehdit yüzeyi.
Elektriksel iz: K4 kanıtını STM32F407 ile tasarladım, ama gerçek kayıtlarda ölçemedim; bunu dürüstçe
gelecek iş olarak bırakıyorum. Sentetik veride ilginç bir şey gördüm: ham iz verildiğinde model
saldırganın cihazını ezberliyor, bu yüzden onu ayrı bir beyaz liste olarak öneriyorum. 6G: 6G'nin iki
temel fikrini — uçta yapay zekâ ve ham veri paylaşmadan federe öğrenme — çalışan deneylerle gösterdim;
radyo katmanı ve ağ dilimi ise kapsam dışı, bunu açıkça belirtiyorum.

**[S14 · Sonuç ve gelecek]**
Toparlarsam: hatta yazmayan, düşük maliyetli bir uç cihaz, gerçek hatta saldırıları yüksek ikili
başarıyla ve bir saniyenin altında gecikmeyle yakalıyor; en belirleyici kanıtlar içerik ve register
değeri. Gelecekte gerçek elektriksel izi eşlenik donanımda ölçmek, gerçek hatta yanlış alarmı daha da
düşürmek, kablosuz kanalı modele tam entegre etmek ve 6G gecikme bütçesiyle uçtan uca değerlendirme
yapmak istiyorum.

**[S15 · Kapanış]**
Beni dinlediğiniz için teşekkür ederim. Sorularınızı almaktan memnuniyet duyarım.
