@echo off
REM Complete setup for Gold and AUDUSD: Data Collection + Training
REM Created: 2025-10-30

echo ================================================================================
echo GOLD + AUDUSD: DATA COLLECTION + TRAINING
echo ================================================================================
echo.

cd /d %~dp0

echo [!!!] WICHTIG [!!!]
echo - MT5 Terminal muss LAUFEN sein!
echo - Du musst EINGELOGGT sein in MT5!
echo - Internetverbindung erforderlich!
echo.

set /p mt5_ready="MT5 läuft und du bist eingeloggt? (yes/no): "
if /i "%mt5_ready%" neq "yes" (
    echo Bitte starte MT5 und logge dich ein.
    pause
    exit /b 1
)

echo.
echo [STEP 1/3] Activating virtual environment...
call venv\Scripts\activate.bat

echo.
echo [STEP 2/3] Collecting historical data (~5-10 minutes)...
echo ================================================================================
python collect_gold_audusd_data.py
if errorlevel 1 (
    echo.
    echo [ERROR] Data collection failed!
    echo Check the error message above and try again.
    pause
    exit /b 1
)

echo.
echo [STEP 3/3] Training V3 Ultimate models (~60-80 minutes)...
echo ================================================================================

echo.
echo [1/2] Training XAUUSD (Gold) model...
echo ================================================================================
python train_v3_ultimate.py XAUUSD
if errorlevel 1 (
    echo [ERROR] XAUUSD training failed!
    pause
    exit /b 1
)

echo.
echo [2/2] Training AUDUSD model...
echo ================================================================================
python train_v3_ultimate.py AUDUSD
if errorlevel 1 (
    echo [ERROR] AUDUSD training failed!
    pause
    exit /b 1
)

echo.
echo ================================================================================
echo ✅ COMPLETE! GOLD + AUDUSD READY FOR 24/7 TRADING!
echo ================================================================================
echo.
echo Models created:
echo   - models\XAUUSD_ultimate_v3_*.pkl
echo   - models\AUDUSD_ultimate_v3_*.pkl
echo.
echo Next: Start the bot with all 5 symbols:
echo   python auto_trader_mt5.py
echo.
echo ================================================================================

call venv\Scripts\deactivate

pause

