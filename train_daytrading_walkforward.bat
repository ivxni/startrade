@echo off
echo ================================================
echo   DAY TRADING - WALK-FORWARD TRAINING
echo ================================================
echo.
echo Symbol: EURUSD
echo Timeframe: 15 minutes
echo Model: XGBoost (optimized)
echo.
echo Walk-Forward Settings:
echo   - Training Period: 30 days
echo   - Test Period: 7 days
echo   - Retrain: Every 7 days
echo.
echo Features:
echo   [X] 173 Professional Features
echo   [X] Multi-Asset Correlations
echo   [X] Macroeconomic Data (FRED)
echo   [X] News Sentiment (NewsAPI)
echo   [X] Time-based Features
echo   [X] Market Regime Detection
echo.
echo Optimizations:
echo   [X] 45%% Confidence Filter
echo   [X] Dynamic ATR Stops (15-45 pips)
echo   [X] Trailing Stops
echo   [X] 1:3 Risk/Reward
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
echo Starting Walk-Forward Training...
echo This will take 2-5 minutes (mehr Daten = länger!)
echo.
python main.py --mode train --symbol EURUSD --model-type xgboost

echo.
echo ================================================
echo   WALK-FORWARD TRAINING COMPLETE!
echo ================================================
echo.
echo Next step: Run Day Trading Backtest
echo.
pause

