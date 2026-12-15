# Nasıl çalıştırılır

Faz 1 yazılımı dört parça: **sanal hat** (donanımsız test), **slave_sim** (sahte kartlar),
**master** (SCADA merkezi), **gateway/dinle** (pasif bekçi), **saldiri/kablolu** (saldırgan),
**saldiri/etiketle** (sabah etiketleme). Hepsi `ortak/cozucu.py` ve `ortak/modbus_rtu.py`
çerçeve kurallarını paylaşır.

## 1. Donanımsız deneme (bugün, tek bilgisayarda — Mac/Linux)

Beş terminal aç (hepsinde önce `cd <proje>` ve `source .venv/bin/activate`):

```bash
# 1) sanal hat: bir ucun yazdığını herkes duyar
python -m testbed.sanal_hat

# 2) üç sahte slave
python -m testbed.slave_sim --port /tmp/hat/slave

# 3) bekçi: her çerçeveyi kaydeder, hiçbir şey yazmaz
python -m gateway.dinle --port /tmp/hat/dinleyici --kayit data/raw/deneme --goster

# 4) SCADA master
python -m testbed.master --port /tmp/hat/master --senaryo sakin

# 5) saldırgan (tek saldırı ya da gece planı)
python -m saldiri.kablolu --port /tmp/hat/saldirgan --kayit data/raw/deneme --tohum 7 tek C2 --sure 20
```

Sonra etiketle ve say:

```bash
python -m saldiri.etiketle --gece data/raw/deneme --cikti data/labeled
```

## 2. Gerçek donanımda (16 Aralık'tan sonra)

- **HP laptop (Windows), master:** `python -m testbed.master --port COM5 --kayit data\raw\G1`
  (port adını Aygıt Yöneticisi → Bağlantı Noktaları'ndan al)
- **Pi 5, bekçi:** `python -m gateway.dinle --port /dev/ttyAMA0 --kayit data/raw/G1`
  (önce `raspi-config` → Serial: login shell HAYIR, UART EVET)
- **Pi 4, saldırgan:** `python -m saldiri.kablolu --port /dev/ttyUSB0 --kayit data/raw/G1 gece --saat 9 --tohum 17`
- Eksik STM32 varsa `slave_sim --adres` ile tamamla (ör. yalnız S1 kartı yoksa `--adres 1`).

Kurulum: `pip install -r requirements-duzenek.txt` (model eğitimi için Mac'te `requirements.txt`).

## 3. Panel (canlı demo ekranı + trafik ışığı)

Bekçinin kararını web ekranında ve trafik ışığında gösterir.

```bash
# Donanımsız demo (G3 kaydını oynatır, sergide de kullanılabilir):
PYTHONPATH=. python -m gateway.panel --kaynak tekrar --dosya data/labeled/G3.csv --fps 25

# Pi 5, gerçek hat (pasif okur, hiçbir şey yazmaz):
PYTHONPATH=. python -m gateway.panel --kaynak seri --port /dev/ttyAMA0
```

Ekran: `http://<pi-ip>:8000` (sergide dizüstünün tarayıcısından açılır). Trafik
ışığı: yeşil=normal, sarı=şüphe, kırmızı=saldırı (GPIO 22/27/17; Pi dışında sahte
mod, sadece ekranda). Bekçi bağımlılıkları: `pip install -r requirements-beckci.txt`.
Model dosyaları (`models/model.onnx`, `olcek.npz`) hazır olmalı (`model/disa_aktar.py`).

## Saldırılar (21 Aralık kapsamı)

C1 sel · C2 sahte komut · C3 replay · C4 sahte cevap · S2 yavaş değer kayması.
S1/S3/C5 ve kablosuz (B grubu) Faz 2'ye. Her çerçeve ve her olay `saldiri_log.jsonl`'a yazılır;
etiketleme bunu dinleyici kaydıyla eşleştirir.

> Tüm saldırılar yalnızca kendi kurduğumuz izole test hattında, kendi cihazlarımıza uygulanır.
