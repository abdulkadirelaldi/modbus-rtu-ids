#!/bin/bash
# Pi 5 bekçi kurulumu — repo kökünde bir kez çalıştır:
#   cd ~/modbus-rtu-ids && bash kurulum/pi5_bekci_kur.sh
# Yaptıkları: UART0'ı (GPIO14/15, pin 8/10) aç + seri konsolu kapat, dialout/gpio
# grupları, apt paketleri, Python venv + bekçi bağımlılıkları, son kontrol.
set -e
cd "$(dirname "$0")/.."
echo "== 1/5 apt paketleri"
sudo apt-get update -qq
sudo apt-get install -y -qq git python3-venv python3-rpi-lgpio mosquitto mosquitto-clients

echo "== 2/5 UART: donanım AÇIK, seri konsol KAPALI"
sudo raspi-config nonint do_serial_hw 0 || true
sudo raspi-config nonint do_serial_cons 1 || true
CFG=/boot/firmware/config.txt
grep -q '^dtparam=uart0=on' $CFG || echo 'dtparam=uart0=on' | sudo tee -a $CFG >/dev/null
grep -q '^enable_uart=1' $CFG || echo 'enable_uart=1' | sudo tee -a $CFG >/dev/null

echo "== 3/5 kullanıcı grupları (seri port + GPIO)"
sudo usermod -aG dialout,gpio "$USER"

echo "== 4/5 Python ortamı"
# --system-site-packages: apt'nin kurduğu rpi-lgpio (RPi.GPIO yerine) venv'de görünsün
[ -d .venv ] || python3 -m venv --system-site-packages .venv
.venv/bin/pip install -q --upgrade pip
.venv/bin/pip install -q -r requirements-beckci.txt

echo "== 5/5 kontrol"
.venv/bin/python - <<'PY'
import importlib, pathlib
for m in ["serial", "numpy", "onnxruntime", "fastapi", "uvicorn", "paho.mqtt.client", "RPi.GPIO"]:
    try: importlib.import_module(m); print(f"  ✅ {m}")
    except Exception as e: print(f"  ❌ {m}: {e}")
for f in ["models/model.onnx", "models/olcek.npz"]:
    print(("  ✅ " if pathlib.Path(f).exists() else "  ❌ eksik: ") + f)
PY
ls -l /dev/ttyAMA0 2>/dev/null && echo "  ✅ /dev/ttyAMA0 var" || echo "  ⏳ /dev/ttyAMA0 yeniden başlatmadan sonra gelecek"
echo
echo "BİTTİ. Şimdi:  sudo reboot"
echo "Açılınca ışık testi:  .venv/bin/python -m kurulum.isik_testi"
