# derle_win.ps1 — Windows'ta make/bash olmadan STM32 derlemesi (Makefile ile aynı bayraklar).
#   powershell -File derle_win.ps1 -Kart s2 -Harici            -> build/s2_harici/s2_harici.bin
#   powershell -File derle_win.ps1 -Kart s1 -Mcu f401 -Harici  -> build/s1_f401_harici/s1_f401_harici.bin
# -Mcu: kodu hangi kart ailesine derleyeceğin (varsayılan: kartın kendi ailesi).
#   S1 sıcaklık kodunu G071RB yerine NUCLEO-F401RE'ye koymak için: -Kart s1 -Mcu f401
# Gerekenler: winget install Arm.GnuArmEmbeddedToolchain
#             ST paketleri: %USERPROFILE%\stm32-paketler (paketleri_indir.sh'daki depolar, git clone)
param(
    [Parameter(Mandatory)][ValidateSet('s1','s2','s3')][string]$Kart,
    [ValidateSet('g071','f401','l152')][string]$Mcu,
    [switch]$Harici,
    [string]$Ad,        # çıktı klasörü/dosya adı (verilmezse otomatik); test edilmiş .bin'i ezmemek için
    [string]$Paket = "$env:USERPROFILE\stm32-paketler"
)
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot

$uyg = @{ s1 = '../s1_sicaklik/uygulama_s1_sicaklik.c'; s2 = '../s2_pompa/uygulama_s2_pompa.c'; s3 = '../s3_tank/uygulama_s3_tank.c' }
$varsayilan = @{ s1 = 'g071'; s2 = 'f401'; s3 = 'l152' }
if (-not $Mcu) { $Mcu = $varsayilan[$Kart] }

$aile = @{
  g071 = @{ AILE='g0'; CPU=@('-mcpu=cortex-m0plus'); DEF='-DSTM32G071xx'; STARTUP='startup_stm32g071xx.s'; LD='bellek_s1_g071rb.ld'; HALX='uart_ex' }
  f401 = @{ AILE='f4'; CPU=@('-mcpu=cortex-m4','-mfpu=fpv4-sp-d16','-mfloat-abi=hard'); DEF='-DSTM32F401xE'; STARTUP='startup_stm32f401xe.s'; LD='bellek_s2_f401re.ld'; HALX='flash_ex' }
  l152 = @{ AILE='l1'; CPU=@('-mcpu=cortex-m3'); DEF='-DSTM32L152xE'; STARTUP='startup_stm32l152xe.s'; LD='bellek_s3_l152re.ld'; HALX='flash_ex' }
}[$Mcu]

# Not: PowerShell değişken adları büyük/küçük harf ayırmaz; $Ad parametresiyle çakışmasın diye $cikti.
$cikti = $Kart
if ($Mcu -ne $varsayilan[$Kart]) { $cikti += "_$Mcu" }
if ($Harici) { $cikti += '_harici' }
if ($Ad) { $cikti = $Ad }
$B = "build/$cikti"
New-Item -ItemType Directory -Force $B | Out-Null

$a = $aile.AILE
$HALD = "$Paket/stm32${a}xx_hal_driver"; $DEVD = "$Paket/cmsis_device_$a"
foreach ($d in $HALD, $DEVD, "$Paket/cmsis_core") { if (-not (Test-Path $d)) { throw "ST paketi yok: $d" } }
Copy-Item "$HALD/Inc/stm32${a}xx_hal_conf_template.h" "$B/stm32${a}xx_hal_conf.h" -Force

$mod = 'hal','hal_cortex','hal_rcc','hal_rcc_ex','hal_gpio','hal_uart','hal_dma','hal_pwr','hal_pwr_ex','hal_flash',"hal_$($aile.HALX)"
$src = @('main_kart.c','libc_yok.c','../ortak/modbus_slave.c',$uyg[$Kart],"$DEVD/Source/Templates/system_stm32${a}xx.c") +
       ($mod | ForEach-Object { "$HALD/Src/stm32${a}xx_$_.c" }) +
       @("$DEVD/Source/Templates/gcc/$($aile.STARTUP)")

$ek = @(); if ($Harici) { $ek += '-DRX_HARICI_PULLUP' }
$cflags = $aile.CPU + @('-mthumb', $aile.DEF, '-DUSE_HAL_DRIVER', '-Os', '-g', '-std=gnu11', '-ffreestanding') + $ek +
          @('-Wall','-ffunction-sections','-fdata-sections','-I.',"-I$B",'-I../ortak',"-I$HALD/Inc","-I$DEVD/Include","-I$Paket/cmsis_core/CMSIS/Core/Include")
$ldflags = $aile.CPU + @('-mthumb', "-T$($aile.LD)", '-Wl,--gc-sections', "-Wl,-Map=$B/$cikti.map", '-nostdlib', '-lgcc')

$gcc = Get-Command arm-none-eabi-gcc -ErrorAction SilentlyContinue
$bin = if ($gcc) { Split-Path $gcc.Source } else {
  Split-Path (Get-ChildItem 'C:\Program Files*\Arm GNU Toolchain*' -Recurse -Filter arm-none-eabi-gcc.exe | Select-Object -First 1).FullName }

& "$bin\arm-none-eabi-gcc.exe" @cflags @src @ldflags -o "$B/$cikti.elf"
if ($LASTEXITCODE -ne 0) { throw "derleme basarisiz" }
& "$bin\arm-none-eabi-size.exe" "$B/$cikti.elf"
& "$bin\arm-none-eabi-objcopy.exe" -O binary "$B/$cikti.elf" "$B/$cikti.bin"
Write-Host ">>> Hazir: $B/$cikti.bin ($((Get-Item "$B/$cikti.bin").Length) bayt)"
