# Savunma Konuşma Metni

Abdulkadir Elaldı · YZM401 Bitirme Projesi II · Danışman: Doç. Dr. Muammer Türkoğlu

Sayılar sunum ve raporla birebir aynıdır; hepsi GERÇEK veriden (G3 gecesi), sentetik olanlar ayrıca
belirtilmiştir. Rahat bir tempoda (~130 kelime/dk) oku. Köşeli parantez = slayt numarası.

- **~10 dakikalık sürüm**: asıl sunum. Oturumda kişi başı ~24 dk var (sunum + soru).
- **~5 dakikalık sürüm**: oturum gecikirse yedek.

Prova: 10 dakikalık sürümü bir kez kronometreyle oku.

---

## ~10 DAKİKALIK SÜRÜM

**[1 · Kapak]**
İyi günler sayın jüri. Ben Abdulkadir Elaldı. Bitirme projem, Modbus RTU kullanan SCADA ve IIoT ağları
için, hatta hiç yazmadan çalışan, derin öğrenme tabanlı bir saldırı tespit ağ geçidi. Bu proje 23 Aralık
sergisinde üçüncülük ödülü aldı. Bugün kurduğum düzeneği, kendi ürettiğim veri setini ve gerçek
sonuçları anlatacağım.

**[2 · Problem]**
Modbus RTU fabrikalarda, su arıtmada, enerjide hâlâ çok yaygın. Ama protokolde kimlik doğrulama,
şifreleme ya da imza yok: RS-485 hattına erişen her cihaz sahte komut gönderebilir, örneğin pompayı
durdurabilir. Çalışan bir tesiste eski cihazları değiştirmek pahalı. Bu yüzden çözümü, hattı dinleyerek
saldırıyı yakalamakta aradım. Üç araştırma sorum var: Pasif bağlı küçük bir cihaz saldırıları düşük
yanlış alarmla yakalayabilir mi? Hangi kanıt ne katıyor? Ve model saldırıyı mı, yoksa saldırganın
cihazını mı öğreniyor?

**[3 · Katkılar]**
Dört katkım var. Bir: gerçek bir RS-485 düzeneği kurdum; üç STM32 slave'in yazılımını C ile kendim
yazdım. İki: veri setini kendim ürettim — üç gece, yaklaşık doksan dört bin çerçeve, on dört saldırı
ailesi, otomatik etiketli. Üç: on sekiz bin parametrelik hafif bir model geliştirdim ve gerçek veride üç
kanıt türünü tek tek çıkarıp katkısını ölçtüm. Dört: model Raspberry Pi 4 üzerinde bir milisaniyenin
altında çalışıyor ve tesis verisi dışarı çıkmıyor.

**[4 · İlgili çalışmalar]**
Literatürde Morris ve Gao'nun Modbus veri setleri bu alanın klasiği; saldırı sınıflarım bu çizgiyi
izliyor. Conti ve arkadaşlarının derlemesi, test düzeneklerinin çoğunun Ethernet tabanlı olduğunu
söylüyor. Ochiai ve arkadaşları RS-485 sinyalinden makine öğrenmesiyle tespit yapmış; yani RS-485
tespiti yeni değil. Danışmanımın grubu da SCADA'da LSTM ve GRU ile DDoS tespiti çalışmış. Ben "ilk"
demiyorum. Farkım: gerçek düzenek ve gerçek veri, donanım olarak yazamayan uç cihaz, hiç görülmemiş
gecede test ve kanıtların ayrı ayrı sınanması.

**[5 · Mimari]**
Düzenek tek bir RS-485 hattı: SCADA master dizüstü bilgisayar, üç STM32 slave — sıcaklık, pompa, tank
—, ayrı bir saldırgan Raspberry Pi ve bekçi Raspberry Pi. Kritik nokta: bekçinin MAX485 çipinde gönderme
uçları toprağa bağlı. Yani bekçi hatta fiziksel olarak yazamaz; yazılımı ele geçirilse bile. İki ESP32,
pompa akışını ve tank seviyesini Wi-Fi ve MQTT ile ayrı bir kanaldan bildiriyor; bu kanal modele girmiyor,
ayrı bir kural katmanı.

**[6 · Donanım]**
Bunlar düzenekteki gerçek kartlar. Plana göre iki değişiklik oldu: S1 için planlanan G071 kartının USB
girişi arızalandı, yerine ikinci bir F401RE koydum; Pi 5 açılmadı, bekçi Pi 4 üzerinde çalışıyor. Hat
testinde üç slave'de de iki yüzde iki yüz doğru cevap aldım.

**[7 · Düzenek çalışırken]** (~20 sn) Bu da kurduğum düzeneğin çalışırken çekilmiş videosu. Normal trafikte bekçinin ışığı yeşil; saldırı aracı hatta saldırı gönderdiğinde ışık kırmızıya dönüyor.

**[8 · Veri seti]**
Hazır bir RS-485 saldırı veri seti olmadığı için veriyi kendim ürettim. Saldırgan Pi on dört saldırı
ailesini çalışan hatta gönderiyor ve gönderdiği her çerçeveyi kaydediyor. Bekçinin gördüğü çerçeve aynı
baytlarla ve en fazla altmış milisaniye farkla eşleşirse otomatik etiketleniyor; elle etiket yok.
Saldırgan arada masum trafik de gönderiyor, böylece model "bu cihaz konuşuyorsa saldırıdır" kestirmesini
öğrenemiyor. Üç gece kaydettim: G1 ve G2 eğitim, G3 test — model G3'ü hiç görmedi. Neden gece bazlı?
Pencereler örtüşüyor; rastgele bölseydim aynı anın komşu pencereleri hem eğitime hem teste düşer, sonuç
şişerdi.

**[9 · Tehdit modeli]**
Saldırgan panoya küçük bir cihaz takmış ve protokolü biliyor. On dört aile üç katmanda: ağ saldırıları —
sel, sahte komut, tekrar oynatma gibi —; fiziksel saldırılar — mesaj kusursuz ama değer yalan: yavaş
kayma, sıçrama, donma, sapma, salınım —; ve gizli saldırılar. En zorları fiziksel ve gizli olanlar.

**[10 · Model]**
Model son altmış dört çerçeveye, yani yaklaşık 1,6 saniyeye bakıyor; her çerçeveden on iki sayı. CNN
kısa desenleri yakalıyor: sel, ani boşluk. Çift yönlü GRU pencereyi baştan ve sondan okuyor: tekrar
oynatma, yavaş kayma. Dikkat katmanı hangi çerçevenin önemli olduğunu tartıyor; alarmın gerekçesi buradan
çıkarılabilir. Toplam 18.128 parametre. GRU'yu LSTM'e tercih ettim çünkü daha az parametreli; Transformer
bu veri ve bu cihaz için ağır. Gerçek modelde üç kanıt var: içerik, zamanlama ve register değeri.
Elektriksel iz tasarlandı ama ölçülmedi.

**[11 · Sonuçlar]**
Bütün sayılar modelin hiç görmediği G3 gecesinden. Saldırı pencerelerinin yüzde 95,5'i yakalanıyor.
On beş sınıfı birbirinden ayırma ölçütü Makro-F1 0,761. Yanlış alarm 0,156. Demo ölçümünde kırk iki
atağın hepsinde alarm verdi, yüzde doksan beşi bir saniyenin altında. Makro-F1'de RandomForest ve
XGBoost'u geçiyor. Dürüst olmak gerekirse ikili tespitte RandomForest ile başa başız ve XGBoost daha az
yanlış alarm veriyor; derin modelin farkı alt türleri ayırmada.

**[12 · Panel]**
Bu, G3 gecesinin kaydının Pi 4 üzerinde gerçek modelle, gerçek zaman damgalarıyla oynatılması. Saldırı
anında ışık kırmızı olur, fiziksel trafik ışığı da aynı anda yanar; operatör ekrana bakmasa bile görür.

**[13 · Tespit başarısı]**
Kaçırılan saldırı yalnızca yüzde 4,5. Hataların yüzde yetmiş dokuzu sadece alt tür karışması: model
"saldırı var" diyor ama türünü şaşırıyor. Eşiksiz modelde yanlış alarm yüzde 36,5'ti; yalnızca doğrulama
verisiyle seçtiğim bir karar eşiğiyle yüzde 15,6'ya indi. Bedeli, yakalamanın 0,991'den 0,955'e
düşmesi. Eşiği G3'e bakarak seçmedim; G3'ü yalnızca bir kez ölçtüm.

**[14 · Ablasyon]**
Her kanıtı çıkarıp modeli sıfırdan, üç tohumla yeniden eğittim. Makro-F1'de en büyük düşüş zamanlama
çıkarılınca oluyor. Yanlış alarmı en çok içerik ve register değeri bastırıyor; çıkarılınca 0,217'den
0,35'e doğru yükseliyor. Farklar küçük ve kısmen tohum gürültüsü içinde.

**[15 · Ek kanallar]**
Kablosuz kanalda 24 Aralık'ta gerçek donanımda sahte akış yayını denedim: on iki sahte yayının hepsi
yakalandı, yanlış alarm yok. Elektriksel iz için F407 yazılımı derlendi ama ölçüm yapılmadı; sentetik
veride ham iz verilince model saldırganın cihazını ezberledi, bu yüzden izi ayrı bir beyaz liste olarak
öneriyorum. 6G için "6G kullandım" demiyorum: uçta yapay zekâ gerçek ölçüm, federe öğrenme sentetik
veride, ağ dilimi yalnızca simülasyon.

**[16 · Sınırlılıklar]**
Sınırları da söyleyeyim: laboratuvar ölçeğinde tek hat ve üç gece; yanlış alarm hâlâ yüksek; sahte
cevap alt türleri zor; Pi'nin seri portu yüzünden slave dönüş süresini ölçemedim; elektriksel iz
ölçülmedi.

**[17 · Sonuç]**
Özetle: hatta yazamayan, düşük maliyetli bir uç cihaz, gerçek hatta ve hiç görmediği bir gecede
saldırıların yüzde 95,5'ini yakaladı; alarmların yüzde doksan beşi bir saniyenin altında ve veri
tesisten çıkmıyor. Sırada F407 ile elektriksel iz ölçümü, yanlış alarmı ardışık pencere oylamasıyla
düşürmek ve kablosuz kanalı modele katmak var.

**[19 · Teşekkür]**
Teşekkür ederim, sorularınızı alabilirim.

---

## ~5 DAKİKALIK SÜRÜM (yedek)

**[1]** İyi günler sayın jüri. Ben Abdulkadir Elaldı. Projem, Modbus RTU hattını hiç yazmadan dinleyen,
derin öğrenme tabanlı bir saldırı tespit ağ geçidi.

**[2]** Modbus RTU'da kimlik doğrulama yok; hatta erişen her cihaz sahte komut gönderebilir. Protokolü
değiştiremediğimiz için hattı dinleyerek saldırıyı yakalamayı hedefledim.

**[3–4]** Gerçek bir RS-485 düzeneği kurdum, slave yazılımını C ile yazdım, veri setini kendim ürettim
ve modeli Raspberry Pi 4'te çalıştırdım. RS-485 tespiti ve GRU modelleri literatürde var; "ilk"
demiyorum. Farkım gerçek veri, yazamayan uç cihaz ve hiç görülmemiş gecede test.

**[5–8]** Bekçinin gönderme uçları toprağa bağlı; hatta fiziksel olarak yazamaz. Ayrı bir saldırgan Pi
on dört saldırı ailesini gönderip kaydediyor; kayıtlar eşleştirilerek otomatik etiketleniyor. Üç gece,
yaklaşık doksan dört bin çerçeve: iki gece eğitim, üçüncü gece hiç görülmeden test.

**[10]** Model CNN, çift yönlü GRU ve dikkat katmanından oluşuyor; 18.128 parametre, Pi'de pencere başına
0,74 milisaniye.

**[11–13]** Hiç görülmemiş gecede saldırıların yüzde 95,5'i yakalandı; Makro-F1 0,761 ile klasik
yöntemleri geçiyor. Yanlış alarm, doğrulamada seçilen bir eşikle yüzde 36,5'ten 15,6'ya indi. Kırk iki
atağın hepsinde alarm verdi, yüzde doksan beşi bir saniyenin altında.

**[16–17]** Sınır: yanlış alarm hâlâ yüksek ve bazı sahte cevap türleri zor; elektriksel iz ölçülmedi.
Sırada elektriksel iz ölçümü ve yanlış alarmı düşürmek var. Teşekkür ederim.

---

## Sık sorulacaklar (kısa cevaplar)

- **0,952 mi 0,944 mü?** 0,952 ana model, G3'te tek ölçüm. 0,944 üç tohum ortalaması (ablasyon ve
  taban kıyası için). Yanlış alarm için ihtiyatlı değer 0,217 ± 0,117.
- **Test setinin çoğu saldırı, ikili F1 şişkin değil mi?** Evet, 1.079 saldırı + 359 normal pencere.
  Hepsine "saldırı" diyen model ikili F1'de ~0,86 alırdı. Bu yüzden yanlış alarm ve Makro-F1'i ayrıca
  veriyorum.
- **Eşiği teste bakarak mı seçtin?** Hayır, yalnız G1+G2 doğrulamasında. Doğrulamada en iyi çıkan
  başka bir reçete G3'te mevcut modeli geçemedi; yine de G3'e göre ayar yapmadım.
- **Pencere 1,65 sn ise alarm nasıl 242 ms?** Karar her yeni çerçevede kayan pencereyle veriliyor;
  birkaç saldırı çerçevesi pencereye girince karar değişiyor.
- **Bekçi gerçekten yazamaz mı?** MAX485'te DE ve RE toprağa bağlı: sürücü kalıcı kapalı.
- **Transformer denedin mi?** (Denemediysen böyle söyle, "denedim" deme.) Hayır; 64 adımlık kısa pencere ve uç cihaz kısıtı nedeniyle gerek görmedim.
- **6G kullandın mı?** Hayır. Uçta YZ gerçek ölçüm; federe öğrenme sentetik veride; ağ dilimi simülasyon.
- **Demo canlı mı?** Kayıtlı G3 gecesi Pi'de gerçek zaman damgalarıyla oynatılıyor; kod yolu canlıyla aynı.
