@echo off
echo ============================================================
echo   SCHNELL FIX - Installation
echo ============================================================
echo.

echo Schritt 1: Checke ob Virtual Environment existiert...
if not exist venv (
    echo Virtual Environment nicht gefunden. Erstelle es...
    python -m venv venv
    echo ✓ Virtual Environment erstellt
) else (
    echo ✓ Virtual Environment existiert bereits
)

echo.
echo Schritt 2: Aktiviere Virtual Environment...
call venv\Scripts\activate

echo.
echo Schritt 3: Upgrade pip...
python -m pip install --upgrade pip

echo.
echo Schritt 4: Installiere CORE Packages (MUSS funktionieren)...
echo (Dies kann 5 Minuten dauern)
echo.

pip install numpy pandas scikit-learn

if errorlevel 1 (
    echo.
    echo ❌ FEHLER bei Core Packages!
    echo.
    echo Versuche Alternative Installation...
    pip install --no-cache-dir numpy pandas scikit-learn
)

echo.
echo Schritt 5: Installiere Trading Packages...
pip install yfinance matplotlib pyyaml joblib requests

echo.
echo Schritt 6: Teste Installation...
echo.

python -c "import pandas; import numpy; import sklearn; print('✓ Core Packages OK')"

if errorlevel 1 (
    echo.
    echo ❌ Test fehlgeschlagen!
    echo Bitte lies INSTALLATION_HILFE.md
    pause
    exit /b 1
)

python -c "import yfinance; print('✓ YFinance OK')"

echo.
echo ============================================================
echo ✓ Installation erfolgreich!
echo ============================================================
echo.
echo Teste jetzt das System:
echo   python main.py --mode collect --symbol EURUSD --period 7d
echo.
pause

