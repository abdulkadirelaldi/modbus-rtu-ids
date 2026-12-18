@echo off
REM HP laptop (Windows) master + kayitci kurulumu. Repo klasorunde CIFT TIKLA.
REM Gerekli: Python 3.11+ (python.org, kurarken "Add python.exe to PATH" isaretli).
chcp 65001 >nul
cd /d "%~dp0\.."
where python >nul 2>nul || (echo [X] Python yok: python.org'dan kur, "Add to PATH" isaretle & pause & exit /b 1)
python --version
if not exist .venv python -m venv .venv
.venv\Scripts\python -m pip install -q --upgrade pip
.venv\Scripts\python -m pip install -q -r requirements-duzenek.txt
echo.
echo === Bagli seri portlar (Waveshare = FT232R / USB Serial Port) ===
.venv\Scripts\python -m serial.tools.list_ports -v
echo.
echo Hat testi ornegi:  .venv\Scripts\python -m testbed.hat_testi --port COM5
echo (COM numarasini yukaridaki listeden al; Waveshare'i takip cikarinca kaybolan port odur)
pause
