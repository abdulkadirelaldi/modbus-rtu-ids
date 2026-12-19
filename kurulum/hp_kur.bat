@echo off
REM Windows laptop kurulumu (master + gelistirme + model egitimi). CIFT TIKLA.
REM Gerekli: Python 3.12  ->  winget install Python.Python.3.12
chcp 65001 >nul
cd /d "%~dp0\.."
py -3.12 --version || (echo [X] Python 3.12 yok: winget install Python.Python.3.12 & pause & exit /b 1)
REM Turkce dosyalar UTF-8; bu ayar olmadan Windows cp1254 ile okuyup hata verir.
setx PYTHONUTF8 1 >nul
set PYTHONUTF8=1
if not exist .venv py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -q --upgrade pip
echo Paketler kuruluyor (torch buyuk, birkac dakika surebilir)...
.venv\Scripts\python -m pip install -q -r requirements.txt || (echo [X] Paket kurulumu basarisiz & pause & exit /b 1)
echo.
echo === Testler ===
.venv\Scripts\python -m pytest -q
echo.
echo === Bagli seri portlar (Waveshare = FT232R / USB Serial Port) ===
.venv\Scripts\python -m serial.tools.list_ports -v
echo.
echo Hat testi ornegi:  .venv\Scripts\python -m testbed.hat_testi --port COM5 --adres 1
pause
