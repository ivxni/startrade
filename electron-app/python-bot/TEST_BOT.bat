@echo off
echo ================================================
echo StarTrade AI - Bot Test Script
echo ================================================
echo.
echo This will test the bot with DEMO credentials.
echo Make sure you have MT5 installed and a demo account.
echo.

REM Check if venv exists
if not exist "venv\" (
    echo [ERROR] Virtual environment not found!
    echo Please run SETUP.bat first.
    pause
    exit /b 1
)

echo [CONFIGURATION]
echo.
set /p MT5_ACCOUNT="Enter MT5 Account Number: "
set /p MT5_PASSWORD="Enter MT5 Password: "
set /p MT5_SERVER="Enter MT5 Server (e.g., MetaQuotes-Demo): "
echo.

echo [STARTING BOT]
echo Symbols: EURUSD, GBPUSD
echo Max Risk: 0.5%%
echo Max Daily Loss: 5%%
echo Max Positions: 2
echo Min Confidence: 55%%
echo.
echo Press CTRL+C to stop the bot
echo.

venv\Scripts\python.exe bot_main.py ^
    --symbols EURUSD,GBPUSD ^
    --account %MT5_ACCOUNT% ^
    --password %MT5_PASSWORD% ^
    --server %MT5_SERVER% ^
    --max-risk 0.5 ^
    --max-daily-loss 5.0 ^
    --max-positions 2 ^
    --min-confidence 55.0

echo.
echo Bot stopped.
pause

