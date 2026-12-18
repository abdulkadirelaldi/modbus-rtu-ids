# Danışman geri bildirimi: kontroller ve sonuçlar (düzeltilmiş, 18 Aralık)

> **Bu belgedeki tüm sayılar SENTETİK veriden gelir.** Veri, sanal RS-485 hattında gerçek
> yazılım bileşenleriyle üretilen üç geceden oluşur. Gece bazlı ayrım korunur: G1+G2 eğitim,
> G3 test (eğitimde görülmeyen gece). Gerçek donanım kayıtlarının sonuçları ayrı tabloda
> verilecektir.

## 1. Önerilere karşılık yapılanlar

| Danışman önerisi | Yapılan |
|---|---|
| Saldırılar tek Pi 4'ten gelirse model cihazı öğrenebilir | Saldırgan cihaz artık **masum trafik de gönderiyor** (N0: meşru okumalar, etiketi "normal"; ayar okumaları FC03/FC01; master'ın süreç sorgularından farklı). Etiketli veriye, her çerçeveyi fiziksel olarak kimin gönderdiğini gösteren bir "verici" sütunu eklendi. Ayrıca **eğitimde görülmemiş saldırgan cihaz testi** (Test B) eklendi. |
| Her kanıtı tek tek çıkarıp düşüşü göster | Dört kanıt tek bir modelde birleştirildi (çerçeve başına 16 öznitelik). Her kanıt ayrı ayrı çıkarılıp model sıfırdan eğitildi (ablasyon). Her yapı 5 seed ile tekrarlandı. |
| Federe sonucu farklı seed'lerle tekrarla | 5 seed ile tekrarlandı (Bölüm 4). |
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

## 2. Ablasyon: tam modelden her kanıtı tek tek çıkarma (5 seed, ortalama ± std)

Elektriksel kanıt "iddia–tutarlılık" biçiminde, eğitimde rastgele saldırgan iziyle kullanıldı
(cihaz ezberini en az yapan sürüm). Test A: eğitimdeki saldırgan cihaz. Test B: görülmemiş cihaz.

| Yapı | İkili F1 | Makro-F1 (15 sınıf) | Yanlış alarm | Makro-F1, Test B |
|---|---|---|---|---|
| Tam füzyon (K1+K2+K3+K4) | 0,955 ± 0,010 | 0,481 ± 0,022 | 0,284 ± 0,095 | 0,510 |
| − K1 içerik | 0,938 ± 0,021 | **0,407 ± 0,034** | 0,289 ± 0,179 | 0,397 |
| − K2 zamanlama | 0,968 ± 0,011 | 0,484 ± 0,032 | 0,076 ± 0,045 | 0,496 |
| − K3 süreç fiziği | 0,950 ± 0,014 | 0,505 ± 0,021 | 0,268 ± 0,141 | 0,512 |
| − K4 elektriksel | 0,984 ± 0,011 | 0,529 ± 0,012 | 0,096 ± 0,062 | 0,529 |
| Yalnız protokol (K1+K2) | 0,989 ± 0,003 | 0,543 ± 0,018 | 0,043 ± 0,023 | 0,543 |
| **Hat öznitelikleri (K1+K2+değer) — panel modeli** | **0,990 ± 0,003** | **0,557 ± 0,010** | **0,035 ± 0,015** | 0,557 |

**Okuma:**
- **K1 (içerik) belirleyici kanıttır:** çıkarılınca Makro-F1 en çok düşer.
- **K2 (zamanlama)** küçük katkı verir.
- **K3 (simüle süreç fiziği)** sentetik veride ölçülebilir kazanç vermedi. Sahte cevap
  saldırılarında gerçek slave de cevap verdiği için çift cevap zaten protokol düzeyinde
  görünüyor. K3'ün değeri gerçek kablosuz ölçümle sınanacak.
- **K4 (elektriksel iz)** öğrenilmiş modele eklenince yanlış alarmı artırıyor. Bu yüzden
  ana model hat öznitelikleriyle çalışıyor; elektriksel iz ayrı bir beyaz liste kanalı
  olarak öneriliyor.
- Fiziksel alt türleri (kayma, sıçrama, donma, sapma, salınım) ayırmak tüm yapılarda zor
  kalıyor; Makro-F1'in 0,5 civarında olmasının ana nedeni bu.

## 3. Model saldırıyı mı, cihazı mı öğreniyor? (tam füzyon, Makro-F1)

| Elektriksel kanıtın kullanımı | Test A | Test B (görülmemiş cihaz) |
|---|---|---|
| Ham iz, tek saldırgan cihazla eğitim | 0,528 | **0,376** |
| İddia–tutarlılık, tek saldırgan cihazla eğitim | 0,539 | **0,288** |
| İddia–tutarlılık, eğitimde rastgele saldırgan izi | 0,481 | 0,510 |
| Karşılaştırma: elektriksel kanıt yok | 0,529 | 0,529 |

Uyarınız doğrulandı: tek cihazla eğitilen model, eğitimde görmediği cihazda belirgin biçimde
düşüyor. Eğitimde izi rastgeleleştirmek bunu gideriyor, ama elektriksel kanıt yine de
katkı vermiyor. Elektriksel kanıtı kullanmayan model iki testte de aynı sonucu veriyor.

## 4. Federe öğrenme, 5 seed (Makro-F1)

| Senaryo | Seed 0–4 | Ortalama ± std |
|---|---|---|
| Merkezî | 0,519 · 0,552 · 0,547 · 0,550 · 0,541 | 0,542 ± 0,012 |
| Federe (FedAvg) | 0,525 · 0,550 · 0,557 · 0,553 · 0,569 | 0,551 ± 0,014 |
| Yalnız Tesis A | 0,470 · 0,471 · 0,502 · 0,481 · 0,399 | 0,465 ± 0,035 |
| Yalnız Tesis B | 0,522 · 0,578 · 0,567 · 0,535 · 0,502 | 0,541 ± 0,028 |

Federe ile merkezî arasındaki fark (0,009) seed'ler arası oynamadan küçük: ikisi denk.
Önceki tek seed'li koşudaki "federe daha iyi" izlenimi tekrarlanmadı. Federasyonun asıl
faydası zayıf tesiste: Tesis A ham verisini paylaşmadan ortalama 0,086 kazanıyor.

## 5. Yöntemsel düzeltme: etiket belirsizliği

İlk ablasyon koşusunda saldırgan cihazın masum trafiği, master'ın süreç sorgularının bayt
bayt aynısıydı. Böyle bir çerçeve içerik olarak tekrar oynatma saldırısından ayırt edilemez,
yalnız etiketi farklıdır. Bu durum yanlış alarmı yapay olarak yükseltti ve "K3 yanlış alarmı
azaltıyor" gibi yanlış bir sonuç doğurdu. Masum trafik gerçekçi ayar okumalarına çevrildi ve
tüm deneyler yeniden koşuldu; yukarıdaki sayılar düzeltilmiş veridendir.

## 6. Sıradaki adım

Donanım kuruluyor; ardından gerçek hatta üç gece kaydı alınacak (`kurulum/VERI_OTURUMU.md`). Aynı
deneyler gerçek veride tekrarlanıp sentetik sonuçlardan ayrı tabloda verilecek.
