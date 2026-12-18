#!/usr/bin/env bash
# veri_uret.sh — sanal hatta 3 gece (G1,G2 eğitim · G3 test) etiketli veri üretir.
#
# Genişletilmiş katalog: 3 katman / 14 saldırı ailesi. Her gece tüm aileleri içerir
# (sızıntısız bölme için sınıflar hem eğitim hem testte temsil edilsin). Gerçek
# bileşenleri (master, slave_sim, dinle, kablolu) kullanır; yalnız saldırı zamanlaması
# sıkıştırılmıştır. Gerçek donanım geceleri aynı şemayı üretir -> model aynen çalışır.
#
# Kullanım:  bash model/veri_uret.sh
set -u
cd "$(dirname "$0")/.."
PY=".venv/bin/python"
HAT="/tmp/hat"
HEDEFLI=" S2 S4 S5 S6 S7 X1 "     # bu türler --hedef alır

temizle() { pkill -f "testbed.sanal_hat" 2>/dev/null
            pkill -f "testbed.slave_sim" 2>/dev/null
            pkill -f "testbed.master"    2>/dev/null
            pkill -f "gateway.dinle"     2>/dev/null
            pkill -f "saldiri.kablolu"   2>/dev/null; sleep 0.5; }

trap temizle EXIT

# saldir TUR SURE [HEDEF]
saldir() {
  local tur=$1 sure=$2 hedef=${3:-1} extra=""
  [[ "$HEDEFLI" == *" $tur "* ]] && extra="--hedef $hedef"
  $PY -m saldiri.kablolu --port "$HAT/saldirgan" --kayit "$KAYIT" --tohum $TOHUM \
      tek "$tur" --sure "$sure" $extra >/dev/null 2>&1
}

# Tüm 14 aileyi kapsayan bir tur. Fiziksel türlerde hedef döndürülür.
tur_hepsi() {
  local h1=$1 h2=$2    # bu gecede fizik saldırılarının hedef cihazları
  saldir N0 20;      sleep 3    # saldırgan cihaz MASUM okuma (etiket normal)
  saldir C1 10;      sleep 4
  saldir C5 10;      sleep 4    # keşif
  saldir C2 12;      sleep 4
  saldir C6 10;      sleep 4    # biçimsiz
  saldir S4 26 "$h1"; sleep 4   # spike
  saldir C3 14;      sleep 4    # replay (geçmiş zenginken)
  saldir C7 10;      sleep 4    # yayın
  saldir N0 20;      sleep 3
  saldir S6 26 "$h2"; sleep 4   # bias
  saldir C4 10;      sleep 4
  saldir S5 26 "$h1"; sleep 4   # freeze
  saldir X2 14;      sleep 4    # koordineli
  saldir N0 20;      sleep 3
  saldir S7 26 "$h2"; sleep 4   # salınım
  saldir S2 30 "$h1"; sleep 4   # drift
  saldir X1 40 "$h2"; sleep 6   # low-and-slow (seyrek)
  saldir N0 20;      sleep 3
}

# uret_gece AD SENARYO TOHUM HEDEF1 HEDEF2
uret_gece() {
  local ad=$1 senaryo=$2
  TOHUM=$3
  local h1=$4 h2=$5
  KAYIT="data/raw/$ad"
  echo "=== $ad ($senaryo, tohum $TOHUM, hedef $h1/$h2) ==="
  temizle
  rm -rf "$KAYIT"; mkdir -p "$KAYIT"

  $PY -m testbed.sanal_hat >/dev/null 2>&1 &
  sleep 2
  [ -e "$HAT/slave" ] || { echo "HATA: sanal hat kurulamadi"; return 1; }
  $PY -m testbed.slave_sim --port "$HAT/slave" >/dev/null 2>&1 &
  $PY -m gateway.dinle --port "$HAT/dinleyici" --kayit "$KAYIT" >/dev/null 2>&1 &
  $PY -m testbed.master --port "$HAT/master" --senaryo "$senaryo" --kayit "$KAYIT" >/dev/null 2>&1 &
  sleep 8                       # açılış: normal trafik referansı

  tur_hepsi "$h1" "$h2"

  temizle
  $PY -m saldiri.etiketle --gece "$KAYIT" --cikti data/labeled
}

uret_gece G1 yogun    11 1 3
uret_gece G2 sakin    23 2 1
uret_gece G3 mudahale 37 3 2    # test gecesi: farklı senaryo + tohum + hedefler

echo "=== bitti ==="
wc -l data/labeled/G1.csv data/labeled/G2.csv data/labeled/G3.csv
