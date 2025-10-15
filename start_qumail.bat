@echo off
REM QuMail Quick Start Script for Windows

echo ==========================================
echo QuMail - Quantum Secure Email Client
echo Quick Start Script
echo ==========================================
echo.

REM Check if virtual environment exists
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Check if dependencies are installed
python -c "import PyQt6" 2>nul
if errorlevel 1 (
    echo Installing dependencies...
    pip install -r requirements.txt
)

echo.
echo ==========================================
echo Starting Key Manager on port 8001...
echo ==========================================
echo.

REM Start Key Manager in background
start /B python key_manager\key_manager.py

REM Wait for Key Manager to start
timeout /t 3 /nobreak >nul

echo.
echo ==========================================
echo Key Manager is running
echo API Docs: http://localhost:8001/docs
echo ==========================================
echo.
echo Starting QuMail Desktop Application...
echo.

REM Start QuMail
python qumail\qumail_app.py

echo.
echo QuMail closed. Key Manager may still be running.
echo Check Task Manager to stop it if needed.
echo Done!
pause
