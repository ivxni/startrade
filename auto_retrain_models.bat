@echo off
REM Automatic Model Retraining Script
REM Run this weekly to retrain models with latest data

echo ================================================================================
echo.
echo   AUTOMATIC MODEL RETRAINING
echo.
echo ================================================================================
echo.
echo   This will:
echo   - Collect latest data from MT5
echo   - Update adaptive parameters
echo   - Retrain all models (EURUSD, GBPUSD, USDJPY)
echo.
echo   Duration: ~10-20 minutes
echo.
echo ================================================================================
echo.

pause

echo.
echo [OK] Starting automatic retraining...
echo.

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Run retraining
python auto_retrain_models.py

echo.
echo ================================================================================
echo   RETRAINING COMPLETE!
echo ================================================================================
echo.

pause

