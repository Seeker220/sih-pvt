@echo off
REM QuMail Electron Launcher Script for Windows

echo ========================================
echo   QuMail - Quantum Secure Email Client
echo   Electron Version
echo ========================================
echo.

REM Check if Node.js is installed
where node >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo Error: Node.js is not installed.
    echo Please install Node.js from https://nodejs.org/
    pause
    exit /b 1
)

REM Install npm dependencies if needed
if not exist "electron-app\frontend\node_modules" (
    echo Installing npm dependencies...
    cd electron-app\frontend
    call npm install
    cd ..\..
)

REM Start Key Manager in background
echo Starting Key Manager...
start /B python key_manager\key_manager.py

REM Wait for services to start
timeout /t 2 /nobreak >nul

REM Start Electron app
echo Starting QuMail Electron App...
cd electron-app\frontend
npm start

REM Cleanup
taskkill /F /IM python.exe /FI "WINDOWTITLE eq Key Manager*" >nul 2>nul
