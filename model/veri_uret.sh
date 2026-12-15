#!/usr/bin/env bash
# veri_uret.sh — sanal hatta 3 gece (G1,G2 eğitim · G3 test) etiketli veri üretir.
#
# Gerçek bileşenleri (master, slave_sim, dinle, kablolu) kullanır; yalnız saldırı
# zamanlaması sıkıştırılmıştır (gece_plani'nin dakikalık aralıkları yerine saniye).
# Gerçek donanım geceleri (16 Aralık sonrası) aynı şemayı üretir -> model aynen çalışır.
#
# Kullanım:  bash model/veri_uret.sh
set -u
cd "$(dirname "$0")/.."
PY=".venv/bin/python"
HAT="/tmp/hat"

temizle() { pkill -f "testbed.sanal_hat" 2>/dev/null
            pkill -f "testbed.slave_sim" 2>/dev/null
            pkill -f "testbed.master"    2>/dev/null
            pkill -f "gateway.dinle"     2>/dev/null
            pkill -f "saldiri.kablolu"   2>/dev/null; sleep 0.5; }

trap temizle EXIT

# saldir TUR SURE [HEDEF]
saldir() {
  local tur=$1 sure=$2 hedef=${3:-1} extra=""
  [ "$tur" = "S2" ] && extra="--hedef $hedef"
  $PY -m saldiri.kablolu --port "$HAT/saldirgan" --kayit "$KAYIT" --tohum $TOHUM \
      tek "$tur" --sure "$sure" $extra >/dev/null 2>&1
}

# uret_gece AD SENARYO TOHUM
uret_gece() {
  local ad=$1 senaryo=$2
  TOHUM=$3
  KAYIT="data/raw/$ad"
  echo "=== $ad ($senaryo, tohum $TOHUM) ==="
  temizle
  rm -rf "$KAYIT"; mkdir -p "$KAYIT"

  $PY -m testbed.sanal_hat >/dev/null 2>&1 &
  sleep 2
  [ -e "$HAT/slave" ] || { echo "HATA: sanal hat kurulamadi"; return 1; }
  $PY -m testbed.slave_sim --port "$HAT/slave" >/dev/null 2>&1 &
  $PY -m gateway.dinle --port "$HAT/dinleyici" --kayit "$KAYIT" >/dev/null 2>&1 &
  $PY -m testbed.master --port "$HAT/master" --senaryo "$senaryo" --kayit "$KAYIT" >/dev/null 2>&1 &
  sleep 8                       # açılış: normal trafik referansı

  # sıkıştırılmış gece: saldırı -> normal -> saldırı ...
  saldir C1 12;      sleep 6
  saldir C2 15;      sleep 6
  saldir S2 38 3;    sleep 6
  saldir C3 25;      sleep 6    # replay: geçmiş zenginken, uzun
  saldir C4 12;      sleep 8    # kapanışta normal

  temizle
  $PY -m saldiri.etiketle --gece "$KAYIT" --cikti data/labeled
}

uret_gece G1 yogun   11
uret_gece G2 sakin   23
uret_gece G3 mudahale 37       # test gecesi: farklı senaryo + tohum

echo "=== bitti ==="
wc -l data/labeled/G1.csv data/labeled/G2.csv data/labeled/G3.csv
