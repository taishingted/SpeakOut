@echo off
cd /d "%~dp0"
if not exist venv (
    echo venv not found, please run setup.bat first.
    pause
    exit /b 1
)
venv\Scripts\python.exe main.py
echo.
echo App exited. Press any key to close this window.
pause
