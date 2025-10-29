@echo off
echo ============================================================
echo   StarTrade - AI Trading Bot Setup
echo ============================================================
echo.

echo [1/4] Creating virtual environment...
python -m venv venv
if errorlevel 1 (
    echo ERROR: Failed to create virtual environment
    echo Make sure Python is installed and in PATH
    pause
    exit /b 1
)
echo ✓ Virtual environment created
echo.

echo [2/4] Activating virtual environment...
call venv\Scripts\activate
if errorlevel 1 (
    echo ERROR: Failed to activate virtual environment
    pause
    exit /b 1
)
echo ✓ Virtual environment activated
echo.

echo [3/4] Installing dependencies...
echo This may take a few minutes...
pip install -r requirements.txt
if errorlevel 1 (
    echo WARNING: Some packages may have failed to install
    echo You can continue, but some features might not work
    echo.
)
echo ✓ Dependencies installed
echo.

echo [4/4] Verifying installation...
python -c "import pandas; import numpy; import sklearn; print('Core packages OK')"
if errorlevel 1 (
    echo ERROR: Core packages not installed correctly
    pause
    exit /b 1
)
echo ✓ Installation verified
echo.

echo ============================================================
echo   Setup Complete!
echo ============================================================
echo.
echo Next steps:
echo 1. Review config/config.yaml and adjust settings
echo 2. See QUICKSTART.md for usage examples
echo 3. Start with: python main.py --mode collect --symbol EURUSD --period 6m
echo.
echo To activate the environment later, run:
echo   venv\Scripts\activate
echo.
pause

