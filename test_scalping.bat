@echo off
echo ================================================
echo   TEST SCALPING STRATEGY (BACKTEST)
echo ================================================
echo.
echo This will test the scalping strategy on
echo historical 1-minute data to show expected
echo performance BEFORE going live.
echo.
echo Required: 1m data (run collect_1m_data.bat first)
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

REM Check if data exists
if not exist "data\EURUSD*1m*.csv" (
    echo.
    echo ERROR: No 1-minute data found!
    echo Please run 'collect_1m_data.bat' first!
    echo.
    pause
    exit /b 1
)

echo.
echo Starting backtest...
echo This may take 30-60 seconds...
echo.

REM Run backtest
python test_scalping_strategy.py

echo.
echo ================================================
echo   BACKTEST COMPLETE!
echo ================================================
echo.
echo Check the results above to see:
echo   - Win Rate
echo   - Profit Factor
echo   - Estimated Daily Profit
echo   - Trades per Day
echo.
echo If results look good:
echo   [X] Win Rate ^> 50%%
echo   [X] Profit Factor ^> 1.5
echo   [X] Positive daily return
echo.
echo Then you can start the live bot:
echo   start_scalping_bot.bat
echo.
pause

