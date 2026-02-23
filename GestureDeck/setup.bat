@echo off
echo ==============================================
echo   GestureDeck v1.0 -- Environment Setup
echo ==============================================

python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python not found. Install Python 3.10+ from python.org
    pause
    exit /b 1
)

if not exist venv (
    echo Creating virtual environment...
    python -m venv venv
)

call venv\Scripts\activate.bat

echo Installing dependencies...
pip install --upgrade pip -q
pip install -r requirements.txt -q

echo.
echo ==============================================
echo   Setup Complete!
echo.
echo   To run GestureDeck:
echo     venv\Scripts\activate
echo     python main.py
echo     python launch_gui.py   (with config panel)
echo.
echo   To run tests:
echo     python -m pytest tests\ -v
echo ==============================================
pause
