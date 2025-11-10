@echo off
REM ========================================
REM STARTRADE - PRODUCTION MODEL TRAINING
REM ========================================

echo.
echo ========================================
echo   STARTRADE PRODUCTION TRAINING
echo ========================================
echo.
echo This will train production-grade models for all 7 symbols:
echo   - EURUSD
echo   - GBPUSD
echo   - USDJPY
echo   - AUDUSD
echo   - USDCAD
echo   - NZDUSD
echo   - USDCHF
echo.
echo Estimated duration: 2-4 hours
echo.
echo Press Ctrl+C to cancel...
echo ========================================
echo.

timeout /t 5

REM Check if venv exists
if not exist "venv\" (
    echo [ERROR] Virtual environment not found!
    echo Please run setup.bat first
    pause
    exit /b 1
)

REM Activate venv
call venv\Scripts\activate.bat

REM Check Python
python --version
if errorlevel 1 (
    echo [ERROR] Python not found!
    pause
    exit /b 1
)

REM Check dependencies
echo.
echo [1/3] Checking dependencies...
python -c "import torch; import xgboost; import optuna; import pandas; import sklearn; print('[OK] All dependencies installed')"
if errorlevel 1 (
    echo [ERROR] Missing dependencies!
    echo Installing...
    pip install torch xgboost optuna pandas scikit-learn scipy ta
)

echo.
echo [2/3] Creating directories...
if not exist "models\production\" mkdir models\production
if not exist "data\production\" mkdir data\production
if not exist "logs\" mkdir logs

echo.
echo [3/3] Starting training...
echo ========================================
echo.

REM Run training
python TRAIN_PRODUCTION_MODELS.py

if errorlevel 1 (
    echo.
    echo ========================================
    echo [ERROR] Training failed!
    echo Check logs\ for details
    echo ========================================
    pause
    exit /b 1
)

echo.
echo ========================================
echo   TRAINING COMPLETE!
echo ========================================
echo.
echo Models saved to: models\production\
echo Logs saved to: logs\
echo.
echo Next steps:
echo   1. Review training_summary.json
echo   2. Run backtesting
echo   3. Test on demo account
echo.
echo ========================================

pause
