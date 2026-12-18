#!/bin/sh
# ST'nin resmi CMSIS + HAL depolarini indirir (yalniz bir kez, ~85 MB).
set -e
HEDEF="${PAKET:-$HOME/stm32-paketler}"
mkdir -p "$HEDEF" && cd "$HEDEF"
for r in cmsis_core cmsis_device_g0 cmsis_device_f4 cmsis_device_l1 \
         stm32g0xx_hal_driver stm32f4xx_hal_driver stm32l1xx_hal_driver; do
  [ -d "$r" ] || git clone -q --depth 1 "https://github.com/STMicroelectronics/$r.git"
done
echo "Paketler hazir: $HEDEF"
