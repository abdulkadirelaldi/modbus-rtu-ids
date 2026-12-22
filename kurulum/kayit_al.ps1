param([string]$G, [string]$Senaryo, [int]$Tohum, [int]$H1, [int]$H2)
$ErrorActionPreference = 'Continue'
Set-Location 'C:\projeler\modbus-rtu-ids'
$env:PYTHONUTF8 = '1'
$BEKCI = '192.168.1.10'; $SALD = '192.168.1.11'
$log = "C:\Users\HP\AppData\Local\Temp\claude\s\783259434791\scratchpad\${G}_ilerleme.txt"
function Log($m) { "$((Get-Date).ToString('HH:mm:ss'))  $m" | Tee-Object -FilePath $log -Append }

Log "=== $G basliyor (senaryo=$Senaryo tohum=$Tohum h1=$H1 h2=$H2)"
ssh -o BatchMode=yes abdulkadir@$BEKCI "rm -rf modbus-rtu-ids/data/raw/$G"
ssh -o BatchMode=yes abdulkadir@$SALD  "rm -rf modbus-rtu-ids/data/raw/$G"

# 1) bekci dinleme (Start-Job) — RAM'e yazar (SD takilmasini onler). Bellek acik, reaper sorun degil.
ssh -o BatchMode=yes abdulkadir@$BEKCI "rm -rf /dev/shm/bekci_$G /dev/shm/bekci_$G.log"
$jb = Start-Job { param($ip,$g) ssh -o BatchMode=yes abdulkadir@$ip "cd modbus-rtu-ids && timeout 1500 .venv/bin/python -u -m gateway.dinle --port /dev/ttyAMA0 --kayit /dev/shm/bekci_$g 2>&1" } -ArgumentList $BEKCI,$G
Log "bekci basladi (job $($jb.Id)) -> /dev/shm (RAM)"
Start-Sleep 6

# 2) master (arka plan job)
$jm = Start-Job { param($g,$sen,$t) Set-Location 'C:\projeler\modbus-rtu-ids'; $env:PYTHONUTF8='1'
  .venv\Scripts\python -m testbed.master --port COM4 --senaryo $sen --kayit "data\raw\$g" --tohum $t --sure 1450 2>&1 } -ArgumentList $G,$Senaryo,$Tohum
Log "master basladi (job $($jm.Id)), 30 sn isinma"
Start-Sleep 30

# 3) saldirgan oturum (bloklar, ~23 dk)
Log "saldirgan oturum basliyor"
ssh -o BatchMode=yes abdulkadir@$SALD "cd modbus-rtu-ids && .venv/bin/python -u -m saldiri.kablolu --port /dev/ttyUSB0 --kayit data/raw/$G --tohum $Tohum oturum --tur 3 --h1 $H1 --h2 $H2 2>&1" 2>&1 | Tee-Object -FilePath $log -Append
Log "saldirgan bitti"

# 4) master ve bekciyi durdur
Stop-Job $jm -ErrorAction SilentlyContinue
ssh -o BatchMode=yes abdulkadir@$BEKCI "pkill -f gateway.dinle" 2>&1 | Out-Null
Start-Sleep 3
# RAM'deki kaydi SD'ye kopyala (topla data/raw/$G'den okur)
ssh -o BatchMode=yes abdulkadir@$BEKCI "mkdir -p modbus-rtu-ids/data/raw/$G && cp /dev/shm/bekci_$G/rs485.csv modbus-rtu-ids/data/raw/$G/rs485.csv && wc -l modbus-rtu-ids/data/raw/$G/rs485.csv" 2>&1 | Tee-Object -FilePath $log -Append
Log "--- master son satirlar:"
(Receive-Job $jm 2>&1 | Select-Object -Last 3) | Tee-Object -FilePath $log -Append
Log "--- bekci son satir:"
(Receive-Job $jb 2>&1 | Select-Object -Last 2) | Tee-Object -FilePath $log -Append
Remove-Job $jm,$jb -Force -ErrorAction SilentlyContinue
Log "=== $G kayit bitti, toplamaya hazir"
