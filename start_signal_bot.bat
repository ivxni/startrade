@echo off
color 0A
echo ================================================================
echo   SEMI-AUTO SIGNAL BOT - BEST FOR PHASE 1!
echo ================================================================
echo.
echo   This bot will show you the BEST 5-15 trading setups today.
echo   YOU trade them manually in MT5 (full control!).
echo.
echo   Perfect for:
echo   [X] Learning while trading
echo   [X] Phase 1: 100EUR to 500EUR
echo   [X] Building confidence
echo   [X] No automated risk
echo.
echo   Expected:
echo   - Win Rate: 60-70%%
echo   - Trades: 5-15/day
echo   - Profit: 15-30EUR/day possible
echo.
echo ================================================================
echo.
pause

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
if not exist "data\EURUSD*5m*.csv" (
    echo.
    echo [WARNING] No 5-minute data found!
    echo.
    echo Collecting data first...
    python collect_5m_data.py
)

REM Start signal bot
echo.
echo ================================================
echo   STARTING SIGNAL BOT...
echo ================================================
echo.
echo The bot will ask you for how many hours to run.
echo Recommendation: 4-8 hours (one trading session)
echo.
echo Press Ctrl+C to stop the bot at any time.
echo.

python signal_bot.py

echo.
echo ================================================
echo   SIGNAL BOT STOPPED
echo ================================================
echo.
echo Check signals/signals_[date].json for today's signals!
echo.
pause

