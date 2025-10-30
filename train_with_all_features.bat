@echo off
echo ================================================
echo   TRAINING WITH ALL PROFESSIONAL FEATURES
echo ================================================
echo.
echo Features aktiviert:
echo   [X] Multi-Asset Correlations
echo   [X] Macroeconomic Data (FRED API)
echo   [X] News Sentiment (NewsAPI)
echo   [X] Time-based Features
echo   [X] Market Regime Detection
echo   [X] Advanced Indicators (ADX, Patterns)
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

REM Run training
echo.
echo Starting training with XGBoost...
echo This may take 30-60 seconds (much longer than before = GOOD!)
echo.
python main.py --mode train --symbol EURUSD --model-type xgboost

echo.
echo ================================================
echo   TRAINING COMPLETE!
echo ================================================
echo.
pause

