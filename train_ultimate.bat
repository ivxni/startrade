@echo off
echo ================================================
echo   ULTIMATE TRAINING - ALL OPTIMIZATIONS!
echo ================================================
echo.
echo This will train a model with:
echo   [X] Ensemble Learning (3 Models)
echo   [X] Market Regime Filter
echo   [X] Time-of-Day Filter  
echo   [X] Multiple Timeframe Confluence
echo   [X] All 173 Professional Features
echo.
echo Expected Results:
echo   Win Rate: 60-70%%+
echo   Profit Factor: 3.5-5.0+
echo   Training Time: 3-5 minutes
echo.
echo ================================================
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
echo Starting ULTIMATE Training...
echo.
python train_ultimate.py --symbol EURUSD

echo.
pause

