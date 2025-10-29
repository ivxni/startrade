@echo off
echo ============================================================
echo   StarTrade - Quick Example Run
echo ============================================================
echo.
echo This script will:
echo 1. Download 6 months of EURUSD data
echo 2. Train a Random Forest model
echo 3. Run a backtest
echo.
echo This will take approximately 10-15 minutes.
echo.
pause

call venv\Scripts\activate

echo.
echo [Step 1/3] Downloading market data...
python main.py --mode collect --symbol EURUSD --period 6m --interval 1h
if errorlevel 1 (
    echo ERROR: Data collection failed
    pause
    exit /b 1
)
echo ✓ Data downloaded
echo.

echo [Step 2/3] Training ML model...
python main.py --mode train --symbol EURUSD --model-type random_forest
if errorlevel 1 (
    echo ERROR: Model training failed
    pause
    exit /b 1
)
echo ✓ Model trained
echo.

echo [Step 3/3] Running backtest...
echo Note: You may need to manually specify the model path
echo Check the models\ folder for the generated model file
echo.
dir /b models\EURUSD*.pkl
echo.
echo Copy the filename above and run:
echo python main.py --mode backtest --symbol EURUSD --model-path models\[FILENAME]
echo.
pause

