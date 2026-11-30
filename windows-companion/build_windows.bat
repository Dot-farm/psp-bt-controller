@echo off
setlocal
cd /d "%~dp0"
title Build PSP BT Gamepad Windows Companion

echo Creating a local build environment...
if not exist ".build-venv\Scripts\python.exe" py -3.11 -m venv .build-venv
if errorlevel 1 goto :error

set VGAMEPAD_SKIP_VIGEMBUS_INSTALL=true
".build-venv\Scripts\python.exe" -m pip install --upgrade pip
if errorlevel 1 goto :error
".build-venv\Scripts\python.exe" -m pip install -r requirements.txt pyinstaller
if errorlevel 1 goto :error

".build-venv\Scripts\pyinstaller.exe" --noconfirm --clean --onefile --windowed --name PSP-BT-Gamepad --collect-all vgamepad --collect-all qrcode --collect-all PIL desktop_app.py
if errorlevel 1 goto :error

echo.
echo Build complete: dist\PSP-BT-Gamepad.exe
echo A compatible Windows virtual gamepad driver is still required.
pause
exit /b 0

:error
echo.
echo Build failed. Read the error above.
pause
exit /b 1
