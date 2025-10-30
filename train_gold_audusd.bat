@echo off
REM Train Gold (XAUUSD) and AUDUSD Models for 24/7 Trading
REM Created: 2025-10-30

echo ================================================================================
echo TRAINING GOLD + AUDUSD MODELS FOR 24/7 TRADING
echo ================================================================================
echo.

cd /d %~dp0

echo [STEP 1/2] Activating virtual environment...
call venv\Scripts\activate.bat

echo.
echo [STEP 2/2] Training models (this will take ~30-40 minutes)...
echo.

echo ================================================================================
echo [1/2] TRAINING XAUUSD (GOLD) MODEL
echo ================================================================================
python train_v3_ultimate.py XAUUSD
if errorlevel 1 (
    echo [ERROR] Gold training failed!
    pause
    exit /b 1
)

echo.
echo ================================================================================
echo [2/2] TRAINING AUDUSD MODEL
echo ================================================================================
python train_v3_ultimate.py AUDUSD
if errorlevel 1 (
    echo [ERROR] AUDUSD training failed!
    pause
    exit /b 1
)

echo.
echo ================================================================================
echo ✅ ALL MODELS TRAINED SUCCESSFULLY!
echo ================================================================================
echo.
echo Models created:
echo   - XAUUSD_ultimate_v3_*.pkl
echo   - AUDUSD_ultimate_v3_*.pkl
echo.
echo Next: Run auto_trader_mt5.py to start 24/7 trading!
echo ================================================================================

pause

