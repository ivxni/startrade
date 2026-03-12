@echo off
echo ============================================================
echo STARTRADE AI - IMPROVED MODEL TRAINING v2.0
echo ============================================================
echo.
echo This will train better ML models with:
echo   - 100,000 bars of historical data per symbol
echo   - Multi-timeframe features (5M, 15M, 1H, 4H)
echo   - Improved labeling (only strong signals)
echo   - Hyperparameter optimization (Optuna)
echo.
echo REQUIREMENTS:
echo   1. MetaTrader 5 must be RUNNING and LOGGED IN
echo   2. Python venv must be activated
echo.
echo Estimated time: 30-60 minutes
echo ============================================================
echo.

cd /d "%~dp0"

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Install optuna if not installed
echo Installing/updating required packages...
pip install optuna --quiet

echo.
echo Starting training...
echo.

python TRAIN_IMPROVED_MODELS.py

echo.
echo ============================================================
echo Training complete! Check models/production_v2 for results.
echo ============================================================
pause

