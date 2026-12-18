#!/bin/bash
# Mac'te, bir kayıt oturumu bittikten sonra: Pi 5 (bekçi) ve Pi 4 (saldırgan) kayıtlarını
# toplar, saat farkını ölçer, etiketler ve kalite raporu verir. Gerçek veri AYRI klasöre gider.
#   bash kurulum/topla.sh G1            (varsayılan: <kullanici>@bekci.local, saldirgan.local)
#   KULLANICI=kadir bash kurulum/topla.sh G2
set -e
cd "$(dirname "$0")/.."
GECE=${1:?gece adı ver: G1 / G2 / G3}
K=${KULLANICI:-$USER}
BEKCI=${BEKCI:-bekci.local}
SALDIRGAN=${SALDIRGAN:-saldirgan.local}
HEDEF=data/raw_gercek/$GECE
mkdir -p "$HEDEF" data/labeled_gercek

echo "== saat farkı (etiketleme ±60 ms tolerans ister)"
for h in $BEKCI $SALDIRGAN; do
  t0=$(python3 -c 'import time;print(time.time_ns())')
  tr=$(ssh "$K@$h" 'python3 -c "import time;print(time.time_ns())"')
  t1=$(python3 -c 'import time;print(time.time_ns())')
  python3 -c "print(f'  $h: {($tr-($t0+$t1)//2)/1e6:+.1f} ms (ssh gidiş-dönüş {($t1-$t0)/1e6:.0f} ms)')"
done
echo "  (±20 ms'den büyükse: her iki Pi'de 'sudo timedatectl set-ntp true' ve internet)"

echo "== dosyalar"
scp -q "$K@$BEKCI:~/modbus-rtu-ids/data/raw/$GECE/rs485.csv" "$HEDEF/"
scp -q "$K@$SALDIRGAN:~/modbus-rtu-ids/data/raw/$GECE/saldiri_log.jsonl" "$HEDEF/"
ls -la "$HEDEF"

echo "== etiketleme"
.venv/bin/python -m saldiri.etiketle --gece "$HEDEF" --cikti data/labeled_gercek | head -3
echo "== kalite"
PYTHONPATH=. .venv/bin/python -m saldiri.kalite --gece "$HEDEF" --etiketli "data/labeled_gercek/$GECE.csv"
