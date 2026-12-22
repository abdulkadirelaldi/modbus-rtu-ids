#!/bin/bash
# Bekci Pi'de broker + panel'i systemd servisi yapar -> acilista otomatik kalkar,
# cokerse kendiliginden yeniden baslar (22 Aralik'taki 2 reboot'a karsi dayaniklilik).
#
# Pi'de (repo ~/modbus-rtu-ids'e scp'lenmis olmali) bir kez calistir:
#     bash kurulum/pi_servis_kur.sh
#
# Kaldirmak icin:  bash kurulum/pi_servis_kur.sh --kaldir
set -e
KOK="$(cd "$(dirname "$0")/.."; pwd)"
BIRIM=/etc/systemd/system

if [ "$1" = "--kaldir" ]; then
  sudo systemctl disable --now tesis-panel.service tesis-broker.service 2>/dev/null || true
  sudo rm -f "$BIRIM/tesis-panel.service" "$BIRIM/tesis-broker.service"
  sudo systemctl daemon-reload
  echo "servisler kaldirildi."
  exit 0
fi

# Elle baslatilmis broker/panel'i durdur (systemd servisi ayni portu alsin, cakisma olmasin;
# ayrica panel yeni canli.py + esik.json ile yeniden kalkar).
pkill -f 'gateway.panel' 2>/dev/null || true
pkill -f 'amqtt -c' 2>/dev/null || true
sleep 1

# Unit dosyalarindaki yol/kullaniciyi bu Pi'ye uyarla (varsayilan: abdulkadir, ~/modbus-rtu-ids)
KULLANICI="$(whoami)"
for s in tesis-broker tesis-panel; do
  sudo sed -e "s#/home/abdulkadir/modbus-rtu-ids#$KOK#g" \
           -e "s#^User=abdulkadir#User=$KULLANICI#g" \
           "$KOK/kurulum/systemd/$s.service" | sudo tee "$BIRIM/$s.service" >/dev/null
done

sudo systemctl daemon-reload
sudo systemctl enable --now tesis-broker.service
sleep 2
sudo systemctl enable --now tesis-panel.service
sleep 6

echo "=== broker ==="; systemctl --no-pager -l status tesis-broker.service | head -6
echo "=== panel  ==="; systemctl --no-pager -l status tesis-panel.service | head -6
echo "=== 1884 dinleniyor mu ==="; ss -tlnp 2>/dev/null | grep ':1884' || echo "  HAYIR"
echo "=== panel http ==="; curl -s -o /dev/null -w '%{http_code}\n' http://localhost:8000 || true
echo "panel: http://$(hostname -I | awk '{print $1}'):8000"
