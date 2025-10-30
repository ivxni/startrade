@echo off
echo ================================================
echo   DAY TRADING BACKTEST (15 Minutes)
echo ================================================
echo.
echo Model: EURUSD_xgboost_20251030_043800.pkl
echo Symbol: EURUSD
echo Timeframe: 15m
echo Period: 30 days (1,901 bars)
echo.
echo Settings:
echo   [X] 45%% Confidence Filter
echo   [X] Dynamic ATR Stops (15-45 pips)
echo   [X] Trailing Stops (activate at +20 pips)
echo   [X] 1:3 Risk/Reward Ratio
echo   [X] 10x Position Size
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

echo.
echo Starting Day Trading Backtest...
echo.
python main.py --mode backtest --symbol EURUSD --model-path models\EURUSD_xgboost_20251030_043800.pkl

echo.
echo ================================================
echo   BACKTEST COMPLETE!
echo ================================================
echo.
pause

