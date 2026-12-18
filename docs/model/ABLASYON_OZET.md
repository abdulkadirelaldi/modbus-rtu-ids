# Danışman geri bildirimi (18 Aralık): kontroller ve sonuçlar

> **Bu belgedeki tüm sayılar SENTETİK veriden gelir.** Veri, sanal RS-485 hattında gerçek
> yazılım bileşenleriyle üretilen üç geceden oluşur. Gece bazlı ayrım korunur: G1+G2 eğitim,
> G3 test (eğitimde görülmeyen gece). Gerçek donanım kayıtlarının sonuçları ayrı tabloda
> verilecektir.

## 1. Önerilere karşılık yapılanlar

| Danışman önerisi | Yapılan |
|---|---|
| Saldırılar tek Pi 4'ten gelirse model cihazı öğrenebilir | Saldırgan cihaz artık **masum trafik de gönderiyor** (N0: meşru okumalar, etiketi "normal"; her gecede 63–71 çerçeve). Etiketli veriye, her çerçeveyi fiziksel olarak kimin gönderdiğini gösteren bir "verici" sütunu eklendi. Ayrıca **eğitimde görülmemiş saldırgan cihaz testi** (Test B) eklendi. |
| Her kanıtı tek tek çıkarıp düşüşü göster | Dört kanıt tek bir modelde birleştirildi (çerçeve başına 16 öznitelik). Her kanıt ayrı ayrı çıkarılıp model sıfırdan eğitildi (ablasyon). Her yapı 5 seed ile tekrarlandı. |
| Federe sonucu farklı seed'lerle tekrarla | 5 seed ile tekrarlandı (Bölüm 5). |
| Üretilmiş veriyi gerçek kayıtlardan ayrı ver | Bu belgedeki her tablo "sentetik" olarak işaretli. Gerçek tablolar donanım gecelerinden sonra eklenecek. |

**Kanıtlar:**
- **K1 içerik:** yön, CRC, adres, fonksiyon kodu, uzunluk, yük.
- **K2 zamanlama:** hat sessizliği, ritim değişimi.
- **K3 süreç fiziği:** register değeri, değerdeki kayma, kablolu ve kablosuz (ESP32/MQTT) ölçümün tutarlılığı.
- **K4 elektriksel iz:** F407 ile ölçülen verici izi.

Sanal hatta analog sinyal ve ESP32 bulunmadığı için K4 ve K3'ün kablosuz kısmı simüle
edildi. Varsayımlar `model/kanit.py` dosyasının başında açıkça yazılıdır. Örneğin master
ile saldırgan aynı model USB-RS485 adaptörü kullandığı için izleri birbirine yakındır;
slave'ler ise 5 V MAX485 kullanır. Kod: `model/kanit.py`, `experiments/fuzyon_ablasyon.py`.

## 2. Ablasyon (5 seed, ortalama ± std)

| Yapı | İkili F1 | Makro-F1 (15 sınıf) | Yanlış alarm | Önerilen modele göre fark |
|---|---|---|---|---|
| **Önerilen: K1+K2+K3** | **0,978 ± 0,004** | **0,650 ± 0,047** | **0,086 ± 0,009** | — |
| − K1 içerik (K2+K3) | 0,954 ± 0,012 | 0,516 ± 0,019 | 0,195 ± 0,098 | Makro-F1 −0,134; yanlış alarm 2,3 kat |
| − K2 zamanlama (K1+K3) | 0,981 ± 0,005 | 0,594 ± 0,035 | 0,084 ± 0,010 | Makro-F1 −0,056 |
| − K3 süreç fiziği (K1+K2) | 0,943 ± 0,013 | 0,639 ± 0,042 | 0,392 ± 0,161 | yanlış alarm **4,5 kat** |
| + K4 elektriksel (dördü birden) | 0,958 ± 0,012 | 0,497 ± 0,017 | 0,134 ± 0,065 | Makro-F1 −0,153 |

- İkili F1 bir pencerenin "saldırı var / yok" olarak doğru sınıflanmasını ölçer.
- Makro-F1 saldırı türünün de (14 saldırı + normal) doğru bulunmasını ölçer.
- Yanlış alarm, normal pencerelerin saldırı sanılma oranıdır.

Tam tablolar ve grafikler: `docs/model/ablasyon/<kip>/ablasyon.md|png`.

## 3. Cihaz ezberi: danışmanın uyarısı doğrulandı

Bu tablo, dört kanıtlı tam füzyonun Makro-F1 değerini gösterir.

| Elektriksel kanıtın kullanılış biçimi | Test A: aynı saldırgan cihaz | Test B: görülmemiş saldırgan cihaz |
|---|---|---|
| Ham iz, tek saldırgan cihaz (3 seed) | 0,649 ± 0,048 | **0,475 ± 0,058** |
| İzin iddia edilen göndericiyle tutarlılığı, tek saldırgan cihaz | 0,612 ± 0,037 | **0,332 ± 0,030** |
| Tutarlılık + eğitimde her oturumda rastgele saldırgan izi | 0,497 ± 0,017 | 0,507 ± 0,030 |
| Karşılaştırma: elektriksel kanıt olmadan (K1+K2+K3) | 0,650 ± 0,047 | 0,650 ± 0,047 |

Saldırgan cihaz masum trafik de gönderdiği hâlde, saldırılar tek cihazdan geldiğinde model
o cihazın izini ezberliyor ve görülmemiş bir cihazda başarı belirgin biçimde düşüyor.
Eğitimde saldırgan izini rastgeleleştirmek bu bağımlılığı gideriyor (Test A ≈ Test B).
Ancak elektriksel kanıt yine de öğrenilmiş modele katkı vermiyor.

## 4. Bulgular

1. **Protokolü en çok tamamlayan kanıt süreç fiziği (K3).** Yalnız protokolde yanlış alarm
   0,39; K3 eklenince 0,09. İkili F1 0,94'ten 0,98'e çıkıyor.
2. **İçerik (K1) vazgeçilmez.** Çıkarıldığında en büyük düşüş görülüyor.
3. **Zamanlama (K2) saldırı türünü ayırmaya yardım ediyor** (Makro-F1 +0,056) ama alarm
   oranını etkilemiyor.
4. **Elektriksel iz (K4) öğrenilmiş füzyona katkı vermedi**, tek saldırgan cihazla eğitimde
   de cihaz ezberine yol açtı. Öneri: K4 modele girmesin. Kurulumda kaydedilen meşru cihaz
   izleriyle karşılaştıran **ayrı bir kural kanalı** (beyaz liste) olarak çalışsın ve gerçek
   ölçümle ayrıca değerlendirilsin.
5. **Önerilen öğrenilmiş model K1+K2+K3.** Elektriksel kanıt içermediği için saldırgan
   cihazdan bağımsızdır.

**Sınırlar:**
- K3'ün kablosuz kısmı ve K4 simülasyondur; sonuçlar bu varsayımlara bağlıdır.
- Test kümesi küçüktür (G3'te yaklaşık 400 pencere), standart sapmalar bu yüzden ±0,04 civarındadır.
- 15 sınıflı Makro-F1'in düşük kalmasının ana nedeni, fiziksel saldırı alt türlerinin
  (S2, S4–S7) birbirinden ayrılmasının zor olmasıdır. Saldırı var/yok kararında başarı 0,98'dir.

## 5. Federe öğrenme: 5 seed (G3, Makro-F1)

| Senaryo | Seed 0–4 | Ortalama ± std |
|---|---|---|
| merkezî | 0,630 · 0,587 · 0,653 · 0,618 · 0,638 | **0,625 ± 0,022** |
| federe | 0,533 · 0,546 · 0,617 · 0,503 · 0,555 | **0,551 ± 0,037** |
| yerel-A | 0,515 · 0,458 · 0,418 · 0,434 · 0,420 | **0,449 ± 0,036** |
| yerel-B | 0,528 · 0,557 · 0,530 · 0,572 · 0,549 | **0,547 ± 0,017** |

- **Önceki rapordaki "federe merkezîyi geçiyor" sonucu tekrarlanmadı.** Tek seed'in
  oynaklığından kaynaklanıyordu. Beş seed'in hepsinde federe model merkezînin altında
  (ortalama −0,074).
- Federasyonun gerçek faydası zayıf tesiste görülüyor: Tesis A tek başına 0,449,
  federasyonla 0,551 (+0,10). Bunu ham veriyi paylaşmadan sağlıyor.
- Önceki rapordaki 0,80/0,88 değerleri eski 6 sınıflı veriye aitti. Aynı deney masum
  trafik eklenmeden önceki 15 sınıflı veride de 5 seed ile koşuldu: merkezî 0,530 ± 0,011,
  federe 0,525 ± 0,042.

## 6. Katkı (makale için önerilen ifade)

RS-485 sinyalinden saldırı tespiti ve CNN-GRU ile federe öğrenme literatürde ayrı ayrı
yapılmıştır. Bu çalışmanın farkları:

1. Protokol, zamanlama, süreç fiziği (kablolu–kablosuz çapraz tutarlılık) ve elektriksel
   izi **tek bir uç cihazda birleştiren** bir mimari.
2. Her kanıtın katkısının **ablasyonla ölçülmesi**.
3. Saldırgan cihaz değiştiğinde başarının korunup korunmadığını ölçen
   **cihaz-bağımsızlık testi**. Bu test, cihaz izinin modele doğrudan verilmesinin
   cihaz ezberine yol açtığını gösteriyor.
4. Çıkarımın tamamen yerelde (Pi 5) yapılması: SCADA verisi tesis dışına çıkmaz.
   Federe senaryoda yalnız model ağırlıkları paylaşılır.

İleride dil modeli eklenirse bulut yerine yerelde çalışan bir model (ör. Ollama)
kullanılacaktır.
