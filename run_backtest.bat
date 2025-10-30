@echo off
echo ================================================
echo   BACKTESTING WITH PROFESSIONAL MODEL
echo ================================================
echo.
echo Testing model: EURUSD_xgboost_20251030_022001.pkl
echo Symbol: EURUSD
echo.
echo This will show you:
echo   - Win Rate
echo   - Profit Factor
echo   - Total Return
echo   - Sharpe Ratio
echo   - Maximum Drawdown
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

REM Run backtest
echo.
echo Starting backtest...
echo.
python main.py --mode backtest --symbol EURUSD --model-path models\EURUSD_xgboost_20251030_022001.pkl

echo.
echo ================================================
echo   BACKTEST COMPLETE!
echo ================================================
echo.
echo Check the results above to see your profit potential!
echo.
pause

