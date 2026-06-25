@echo off
python --version >nul 2>&1 || (
    echo Python not found. Install from python.org
    pause
    exit /b 1
)
python -m pip install -r requirements.txt
echo Done. Run run.bat to start.
pause
