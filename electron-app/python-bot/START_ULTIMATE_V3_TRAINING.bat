@echo off
echo ============================================================
echo     STARTRADE AI - ULTIMATE MODEL TRAINING V3
echo ============================================================
echo.
echo This will train the BEST models combining:
echo.
echo   [x] 100,000 bars of MT5 data per symbol
echo   [x] Multi-timeframe features (5M, 15M, 1H, 4H, Daily)
echo   [x] 300+ production features
echo   [x] Improved labeling (R/R ratio ^> 1.5)
echo   [x] Optuna hyperparameter optimization
echo   [x] XGBoost, LightGBM, Random Forest, Gradient Boosting
echo   [x] LSTM Deep Learning (if PyTorch installed)
echo   [x] Stacking Ensemble
echo.
echo Target Accuracy: 65-75%%
echo Estimated Duration: 45-90 minutes (Ryzen AI 9)
echo.
echo REQUIREMENTS:
echo   1. MetaTrader 5 must be RUNNING and LOGGED IN
echo   2. Python venv activated
echo.
echo ============================================================
echo.

cd /d "%~dp0"

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Install required packages
echo Installing/updating required packages...
pip install optuna lightgbm catboost --quiet 2>nul
pip install torch --quiet 2>nul

echo.
echo ============================================================
echo Starting ULTIMATE V3 Training...
echo ============================================================
echo.

python TRAIN_ULTIMATE_V3.py

echo.
echo ============================================================
echo Training complete!
echo.
echo Models saved to: models/production_v3
echo.
echo To activate the new models, run:
echo    ACTIVATE_V3_MODELS.bat
echo ============================================================
pause

