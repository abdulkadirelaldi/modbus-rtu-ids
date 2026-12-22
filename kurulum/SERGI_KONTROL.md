# Sergi / savunma kontrol listesi

Sergi: 23 Aralık sabahı. Savunma: 25 Aralık Cuma 13:30–15:30. Bu liste salonda hızlı kurulum,
açılış, yedek plan ve sökme içindir. **En önemli ilke:** ana demo (panel + trafik ışığı) Pi
üzerinde **tek başına, ağsız** çalışır — G3 gecesi gerçek modelle `tekrar` modunda oynatılır.
Kablosuz (ESP32) ve canlı hat **eklentidir**; biri çalışmazsa ana demo etkilenmez.

## 0. Salona götürülecekler
- [ ] Bekçi Pi 4 (`bekci`, 192.168.1.10) + **sağlam/sabit** USB-C güç adaptörü (22 Ara iki reboot → güç teması)
- [ ] Trafik ışığı modülü + jumperlar (GND→pin9, Kırmızı→pin11, Sarı→pin13, Yeşil→pin15)
- [ ] Dizüstü (panel tarayıcıdan açılır) + şarj
- [ ] Telefon ya da dizüstü (çevrimdışı hotspot için) — salonda ev Wi-Fi'ı (SUPERONLINE) YOK
- [ ] (Eklenti) Saldırgan Pi 4 (192.168.1.11), RS-485 hattı + 3 slave + USB-RS485, 2 ESP32
- [ ] Poster (hoca e-posta onayından sonra basılı), basılı rapor (cilt), yedek HDMI/mini-HDMI kablo

## 1. Çevrimdışı ağ (ev Wi-Fi'sı olmadan)
Hepsi **aynı hotspot**a bağlanır. SSID/şifre sabit olmalı ki ESP32 ve Pi önceden ayarlansın.
1. Telefon/dizüstü hotspot'unu aç: SSID ve şifreyi **evde belirle**, değiştirme.
2. ESP32'leri bu hotspot bilgisiyle **evde** yeniden flashla (`firmware/esp32/esp_sensor/esp_sensor.ino`
   içindeki WiFi SSID/şifre; **şifre dosyası .gitignore'da kalır, commit edilmez**). İki kart: akış (IP .12),
   seviye (IP .13).
3. Pi'yi aynı hotspot'a bağla (`nmcli` ya da `wpa_supplicant`). Pi IP'si değişebilir →
   dizüstüden `ping bekci.local` ya da hotspot istemci listesinden bul.
4. Panel: dizüstü tarayıcıda `http://<pi-ip>:8000`.
> Not: Ana demo için ağ GEREKMEZ. Ağ yalnız (a) paneli dizüstüden görmek, (b) ESP32 kablosuz
> kanallarını göstermek için. Panel Pi'ye bağlı bir monitörde kiosk olarak da açılabilir.

## 2. Fiziksel kurulum sırası
1. [ ] Trafik ışığını Pi GPIO'suna tak (pinler yukarıda). **Güç kapalıyken.**
2. [ ] Pi güç kablosunu tak — **konnektörü banta/kelepçeye sabitle** (oynarsa reboot olur).
3. [ ] (Eklenti) RS-485 hattı: 3 slave + master USB-RS485; `python -m testbed.hat_testi --port COMx`
   ile hattı doğrula (3/3 slave ✓ beklenir).
4. [ ] (Eklenti) 2 ESP32'yi güce tak; hotspot'a bağlandıklarını LED/seri'den doğrula.

## 3. Açılış (systemd ile otomatik)
Pi'de **bir kez** kurulduysa (`bash kurulum/pi_servis_kur.sh`), broker + panel **açılışta
kendiliğinden** kalkar ve çökerse yeniden başlar. Kurulduğunu doğrula:
```
systemctl status tesis-broker tesis-panel     # ikisi de active (running)
ss -tlnp | grep ':1884'                        # broker dinliyor
curl -s -o /dev/null -w '%{http_code}\n' http://localhost:8000   # 200
```
**Henüz systemd kurulmadıysa** (elle açılış — yedek):
```
cd ~/modbus-rtu-ids
bash kurulum/demo_baslat.sh                     # panel (G3 tekrar) başlatır
# broker (ESP32 kablosuz için): kurulum/amqtt.yaml ile
nohup .venv/bin/amqtt -c kurulum/amqtt.yaml > /tmp/broker.log 2>&1 &
```

## 4. Açılışta kontrol (gösterimden önce)
- [ ] Panel açılıyor: `http://<pi-ip>:8000` — ekran geliyor.
- [ ] Trafik ışığı: normal akışta **yeşil**, saldırı anlarında **kırmızı** (P0-1 karar eşiği sayesinde
      normal trafikte kırmızı yanıp sönmez; `models/gercek/esik.json` yüklü olmalı).
- [ ] (Eklenti) Kablosuz: `mosquitto_sub` ya da panelde `tesis/akis`+`tesis/seviye` geliyor.
- [ ] Panel sağlıklı en az 2 dk tek başına dönsün (reboot/çökme olmasın).

## 5. Yedek plan (bir şey çalışmazsa)
- **Canlı hat çalışmazsa** → zaten varsayılan `tekrar` modu (G3 gerçek gecesini gerçek modelle oynatır).
  Donanım hattı GEREKMEZ. Hoca "bu kayıt mı canlı mı" sorarsa: "kayıtlı gerçek test gecesi (G3),
  modelin hiç görmediği gece" diye açıkla.
- **Kablosuz (ESP32) çalışmazsa** → ana demo (panel + ışık) etkilenmez; kablosuzu "eklenti, çevrimiçi
  gösterilemedi" diye geç; donanımsız kanıtı `gateway/kablosuz_demo.py` ile anlat.
- **Pi reboot olursa** → systemd kuruluysa kendi kalkar (~15 sn). Değilse Bölüm 3'teki elle komutlar.
- **Panel açılmazsa** → `tail -40 /tmp/panel.log` ya da `journalctl -u tesis-panel -n 40`.

## 6. Sökme listesi
- [ ] Servisleri durdur (gerekiyorsa): `sudo systemctl stop tesis-panel tesis-broker`
- [ ] Güç kapat, trafik ışığı jumperlarını çıkar, kabloları topla.
- [ ] Slave kartları + ESP32 + USB-RS485 + hotspot cihazını topla.
- [ ] Poster + basılı raporu al.

## 7. Evde prova (sergiden ÖNCE — zorunlu)
- [ ] Ev Wi-Fi'sını KAPAT; yalnız hotspot açık.
- [ ] ESP32'ler hotspot bilgisiyle flashlı; Pi hotspot'a bağlı.
- [ ] `pi_servis_kur.sh` çalıştırılmış; Pi'yi fişten çekip tak → broker+panel kendiliğinden kalkıyor mu?
- [ ] Dizüstüden panel açılıyor; ışık normalde yeşil, saldırıda kırmızı.
- [ ] (Eklenti) iki kablosuz kanal panelde/broker'da görünüyor.
- [ ] En az 10 dk kesintisiz dönsün.
