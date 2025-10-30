@echo off
REM Quick Start für 24/7 Trading
REM Created: 2025-10-30

echo.
echo ================================================================================
echo 🌍 24/7 TRADING BOT - QUICK START
echo ================================================================================
echo.
echo Symbole: EURUSD, GBPUSD, USDJPY, XAUUSD (Gold), AUDUSD
echo Coverage: 24 Stunden / 5 Tage die Woche
echo.
echo ================================================================================
echo.

cd /d %~dp0

REM Check if models exist
echo [CHECK] Prüfe ob Models existieren...
echo.

set MODELS_OK=1

if not exist "models\EURUSD_ultimate_v3_*.pkl" (
    echo ❌ EURUSD Model fehlt!
    set MODELS_OK=0
)

if not exist "models\GBPUSD_ultimate_v3_*.pkl" (
    echo ❌ GBPUSD Model fehlt!
    set MODELS_OK=0
)

if not exist "models\USDJPY_ultimate_v3_*.pkl" (
    echo ❌ USDJPY Model fehlt!
    set MODELS_OK=0
)

if not exist "models\XAUUSD_ultimate_v3_*.pkl" (
    echo ⚠️  XAUUSD (Gold) Model fehlt!
    echo.
    echo Willst du es jetzt trainieren? (dauert ~15 Minuten)
    choice /C YN /M "Gold Model trainieren"
    if errorlevel 2 goto :skip_gold
    echo.
    echo [TRAINING] XAUUSD Model...
    call venv\Scripts\activate.bat
    python train_v3_ultimate.py XAUUSD
    if errorlevel 1 (
        echo [ERROR] Gold training failed!
        pause
        exit /b 1
    )
    :skip_gold
)

if not exist "models\AUDUSD_ultimate_v3_*.pkl" (
    echo ⚠️  AUDUSD Model fehlt!
    echo.
    echo Willst du es jetzt trainieren? (dauert ~15 Minuten)
    choice /C YN /M "AUDUSD Model trainieren"
    if errorlevel 2 goto :skip_audusd
    echo.
    echo [TRAINING] AUDUSD Model...
    call venv\Scripts\activate.bat
    python train_v3_ultimate.py AUDUSD
    if errorlevel 1 (
        echo [ERROR] AUDUSD training failed!
        pause
        exit /b 1
    )
    :skip_audusd
)

echo.
echo ================================================================================
echo ✅ Alle Models bereit!
echo ================================================================================
echo.

REM Important checks
echo [!!!] WICHTIG [!!!]
echo - MT5 Terminal muss LAUFEN sein!
echo - Du musst EINGELOGGT sein in MT5!
echo - TESTE ZUERST MIT DEMO ACCOUNT!
echo.
echo Hast du config/mt5_config.yaml konfiguriert?
echo Lies MT5_SETUP_GUIDE.md für Hilfe!
echo.
echo ================================================================================
echo.

set /p CONFIRM="MT5 läuft und config ist fertig? (yes/no): "
if /i not "%CONFIRM%"=="yes" (
    echo.
    echo OK, starte Bot NICHT. Bitte zuerst MT5 konfigurieren!
    echo.
    pause
    exit /b 0
)

echo.
set /p HOURS="Wie viele Stunden soll der Bot laufen? Enter hours (default 24): " 
if "%HOURS%"=="" set HOURS=24

echo.
echo [OK] Bot wird für %HOURS% Stunden laufen (24/7 Mode!)
echo.
echo Starting in 3 seconds...
timeout /t 3 /nobreak >nul

REM Activate venv and run
call venv\Scripts\activate.bat
python auto_trader_mt5.py --hours %HOURS%

pause

