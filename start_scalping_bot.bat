@echo off
color 0C
echo ================================================================
echo   ⚡⚡⚡ HIGH-FREQUENCY SCALPING BOT ⚡⚡⚡
echo ================================================================
echo.
echo   ⚠️⚠️⚠️  EXTREME RISK WARNING!  ⚠️⚠️⚠️
echo.
echo   This bot will:
echo   - Make 60-100+ trades per day automatically
echo   - Target 50-100%% daily return on capital
echo   - Use 1-minute candles for ultra-fast trading
echo   - Can LOSE ALL capital in minutes!
echo.
echo   ONLY use with:
echo   [X] DEMO account (REQUIRED for testing!)
echo   [X] Money you can afford to LOSE
echo   [X] Constant monitoring
echo.
echo   Costs:
echo   - High spread costs (~30-50 EUR/day)
echo   - Requires good broker (low spread!)
echo.
echo ================================================================
echo.
echo   Current Settings:
echo   - Symbols: EURUSD, GBPUSD, USDJPY
echo   - Timeframe: 1 minute
echo   - Strategy: EMA(5/13) + RSI(7) + BB Mean Reversion
echo   - Stop Loss: 5 pips
echo   - Take Profit: 15 pips (1:3 R/R)
echo   - Max Daily Loss: 20%%
echo   - Max Trades: 150/day
echo.
echo ================================================================
echo.
pause
echo.

REM Activate virtual environment
if exist "venv\Scripts\activate.bat" (
    echo Activating virtual environment...
    call venv\Scripts\activate.bat
) else (
    echo ERROR: Virtual environment not found!
    pause
    exit /b 1
)

REM Check if data exists
if not exist "data\EURUSD*.csv" (
    echo.
    echo ⚠️  NO DATA FOUND!
    echo.
    echo Please run 'collect_1m_data.bat' first to download 1-minute data!
    echo.
    pause
    exit /b 1
)

REM Start scalping bot
echo.
echo ================================================
echo   🚀 STARTING SCALPING BOT...
echo ================================================
echo.
echo Press Ctrl+C to stop the bot at any time.
echo.

python scalping_bot.py

echo.
echo ================================================
echo   BOT STOPPED
echo ================================================
echo.
pause

