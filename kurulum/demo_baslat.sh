#!/bin/bash
# Canlı demo: bekçi (Pi) üzerinde panel + trafik ışığı.
# Gerçek test gecesini (G3) gerçek modelle oynatır; donanım hattı gerekmez.
#   bash kurulum/demo_baslat.sh            # tekrar (G3 döngüde) — sergi/savunma için önerilen
#   KAYNAK=seri PORT=/dev/ttyAMA0 bash kurulum/demo_baslat.sh   # canlı hat (düzenek açıkken)
# Panel: http://<bekci-ip>:8000 ; trafik ışığı GND->pin9 R->pin11 Y->pin13 G->pin15
set -e
cd "$(dirname "$0")/.."
PY=.venv/bin/python
KAYNAK=${KAYNAK:-tekrar}
DOSYA=${DOSYA:-data/labeled_gercek/G3.csv}
FPS=${FPS:-30}
pkill -f 'gateway.panel' 2>/dev/null || true
sleep 1
if [ "$KAYNAK" = "seri" ]; then
  nohup $PY -m gateway.panel --kaynak seri --port "${PORT:-/dev/ttyAMA0}" \
      > /tmp/panel.log 2>&1 < /dev/null &
else
  nohup $PY -m gateway.panel --kaynak tekrar --dosya "$DOSYA" --fps "$FPS" \
      > /tmp/panel.log 2>&1 < /dev/null &
fi
echo "panel baslatildi pid $! (kaynak=$KAYNAK)"
sleep 6
echo "http kodu: $(curl -s -o /dev/null -w '%{http_code}' http://localhost:8000)"
echo "panel: http://$(hostname -I | awk '{print $1}'):8000"
