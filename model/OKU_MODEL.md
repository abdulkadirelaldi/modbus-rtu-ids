# Model — CNN-BiGRU-dikkat saldırı tespiti

Bekçinin beyni: 64 çerçevelik Modbus trafiği penceresine bakıp
`{normal, C1, C2, C3, C4, S2}` arasında karar verir.

## Dosyalar
| Dosya | Görevi |
|-------|--------|
| `ozellik.py` | Çerçeve → 12 öznitelik, 64'lük kayan pencere, pencere etiketi |
| `veri.py` | Gece CSV'lerini yükler; G1+G2 eğitim / G3 test (sızıntısız); ölçekleyici |
| `agir.py` | CNN-BiGRU-dikkat modeli (~17k parametre) |
| `egit.py` | Eğitim + değerlendirme (Macro-F1, karışıklık, yanlış alarm) |
| `tabanlar.py` | Kıyas: kural tabanlı, RandomForest, XGBoost |
| `disa_aktar.py` | ONNX'e çevirme (Pi 5 için) + doğrulama |
| `veri_uret.sh` | Sanal hatta 3 gece etiketli veri üretir |

## Çalıştırma sırası
```bash
# 1) Veri üret (donanımsız; gerçek gecelerde bu adım atlanır, CSV'ler hazır gelir)
bash model/veri_uret.sh

# 2) Eğit + değerlendir
PYTHONPATH=. python -m model.egit --devir 40

# 3) Tabanlarla kıyasla
PYTHONPATH=. python -m model.tabanlar

# 4) ONNX'e çevir (Pi 5 dağıtımı için)
PYTHONPATH=. python -m model.disa_aktar
```

## Neden bu mimari
- **CNN**: yerel örüntü (sel patlaması, ani boşluk daralması).
- **BiGRU**: ileri+geri bağlam — replay ve yavaş kayma gibi uzun ilişkiler.
- **Dikkat**: hangi çerçevenin alarmı tetiklediğini gösterir → panelde gerekçe.
- **<100k parametre**: Pi 5'te gerçek zamanlı, INT8 ONNX'e uygun.

## Girdi–çıktı sözleşmesi (Pi tarafı)
1. Dinleyici son 64 çerçeveyi `ozellik.satir_ozellikleri` ile 12 özniteliğe çevirir.
2. `olcek.npz`'deki ortalama/std ile normalize eder: `(X - ort) / std`.
3. ONNX modeline `(1, 64, 12)` verir → 6 sınıf puanı → en yüksek = karar.

## Faz 2 (makale)
Otokodlayıcı (görülmemiş saldırı), C5/S1/S3 sınıfları, elektriksel iz dalı,
MQTT dalı, federe öğrenme. Mimari aynı kalır; sınıf listesi ve dallar eklenir.

## Not: sentetik üretim vs gerçek gece
`veri_uret.sh` gerçek yazılım bileşenlerini (master, slave_sim, dinle, kablolu)
sanal hatta, saldırı zamanlaması sıkıştırılmış biçimde koşturur. 16 Aralık sonrası
gerçek donanım geceleri **aynı CSV şemasını** üretir; model/kod değişmeden çalışır.
İlk sonuçlar bu üretilen veriyle doğrulanır; rapordaki sayılar gerçek gecelerden gelir.
