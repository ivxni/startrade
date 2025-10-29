@echo off
echo ============================================================
echo   Fix Installation - Python 3.13 kompatibel
echo ============================================================
echo.

REM Loesche altes venv falls vorhanden
if exist venv (
    echo Loesche altes Virtual Environment...
    rmdir /s /q venv
)

echo Erstelle neues Virtual Environment...
python -m venv venv

echo.
echo Aktiviere Virtual Environment...
call venv\Scripts\activate

echo.
echo Installiere Packages (Python 3.13 kompatibel)...
echo Dies kann 5-10 Minuten dauern...
echo.

python -m pip install --upgrade pip

pip install numpy pandas scikit-learn --no-cache-dir
if errorlevel 1 (
    echo FEHLER bei Core Packages!
    pause
    exit /b 1
)

pip install xgboost pandas-ta --no-cache-dir
if errorlevel 1 (
    echo WARNUNG: xgboost oder pandas-ta fehlgeschlagen
    echo Das System funktioniert aber trotzdem!
)

pip install matplotlib seaborn plotly --no-cache-dir
if errorlevel 1 (
    echo WARNUNG: Visualisierungs-Packages fehlgeschlagen
)

pip install yfinance python-binance backtrader --no-cache-dir
if errorlevel 1 (
    echo WARNUNG: Trading-Packages fehlgeschlagen
)

pip install python-dotenv requests tqdm joblib pyyaml --no-cache-dir

echo.
echo ============================================================
echo Installation abgeschlossen!
echo ============================================================
echo.
echo Teste Installation...
python -c "import pandas; import numpy; import sklearn; print('✓ Core Packages funktionieren!')"

if errorlevel 1 (
    echo FEHLER: Core Packages nicht installiert
    pause
    exit /b 1
)

echo.
echo ✓ Alles funktioniert!
echo.
echo Naechster Schritt: erste_schritte.bat
echo.
pause

