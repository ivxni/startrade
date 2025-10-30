@echo off
echo ================================================
echo   ULTIMATE BACKTEST - ENSEMBLE MODEL
echo ================================================
echo.
echo Model: EURUSD_ensemble_ultimate_20251030_044935.pkl
echo Filters Applied:
echo   [X] Market Regime (ADX-based)
echo   [X] Time-of-Day (London + NY only)
echo   [X] Volatility Filter
echo   [X] Ensemble Voting (3 models)
echo.
echo Expected:
echo   Win Rate: 55-65%%+
echo   Profit Factor: 3.5-5.0+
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
echo Starting Ultimate Backtest...
echo.
python backtest_ultimate.py --symbol EURUSD --model models\EURUSD_ensemble_ultimate_20251030_044935.pkl

echo.
pause

