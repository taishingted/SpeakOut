@echo off
cd /d "%~dp0"

echo Creating virtual environment...
python -m venv venv
if errorlevel 1 (
    echo.
    echo FAILED: could not create venv. Is Python installed and on PATH?
    pause
    exit /b 1
)

echo Installing dependencies, this can take a few minutes...
venv\Scripts\python.exe -m pip install --upgrade pip
venv\Scripts\pip.exe install -r requirements.txt
if errorlevel 1 (
    echo.
    echo FAILED: pip install failed, see errors above.
    pause
    exit /b 1
)

echo.
echo Setup complete. Run run.bat to start the app.
echo First launch downloads the speech model, needs internet.
pause
