# 6G deneyleri

6G henüz ticari olarak yok; bu yüzden "6G kullandım" demiyoruz. Bunun yerine 6G'nin
omurgasını oluşturan iki fikri **çalışan deneyle** gösteriyoruz ve radyo kısmını
açıkça simülasyon/varsayım olarak işaretliyoruz.

## 1. Federated (dağıtık) öğrenme — `experiments/federated.py`
İki tesis, ham trafiğini paylaşmadan ortak model eğitir (FedAvg). Yalnız model
ağırlıkları ortalanır; ham veri cihazdan çıkmaz (gizlilik).
```bash
PYTHONPATH=. .venv/bin/python -m experiments.federated --tur 15
```
G3 (görülmemiş) üzerinde dört senaryo karşılaştırılır: merkezi / federe / yerel-A / yerel-B.
**İlk bulgu:** federe, merkezî seviyeye ulaşır; tek başına zayıf kalan tesis
(yerel-A) federasyonla belirgin yükselir → işbirliğinin değeri. Grafik: `docs/model/federated.png`.
> Küçük sentetik veri ve tek tohumla sonuçlar oynaktır; gerçek gece kayıtlarıyla kesinleşecek.

## 2. Uç (edge) çıkarım gecikmesi — `experiments/gecikme.py`
Model ONNX ile yerinde çalışır; karar için veriyi buluta göndermek gerekmez.
```bash
PYTHONPATH=. .venv/bin/python -m experiments.gecikme --n 500
```
Tek pencere çıkarımı (ortalama/p50/p95/p99) ölçülür ve "buluta gönder-dön" ile kıyaslanır.
**İlk bulgu:** uçta çıkarım bir milisaniyenin altında; buluta gidiş-dönüş onlarca ms
(ağ RTT **varsayımlı**, açıkça etiketli). 1 sn alarm hedefine büyük marj. Grafik: `docs/model/gecikme.png`.
> Ölçüm bu makinede yapıldı; Pi 5'te aynı betik gerçek uç sayısını verir (daha yavaş ama hâlâ hedefin çok altında).

## Ağ dilimi (opsiyonel, zaman kalırsa / Faz 2)
Alarmların yazılımsal bir 5G çekirdeğinden (Open5GS + UERANSIM) taşınma gecikmesi.
Ağır kurulum olduğundan bitirmede zorunlu değil; makalede ölçülecek.
