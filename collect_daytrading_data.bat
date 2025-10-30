@echo off
echo ================================================
echo   COLLECTING 15-MINUTE DAY TRADING DATA
echo ================================================
echo.
echo Timeframe: 15 minutes (für Day Trading!)
echo Period: 30 days (Optimal für 15m bei Yahoo Finance)
echo.
echo Symbols:
echo   - EURUSD, GBPUSD, USDJPY, USDCHF
echo   - AUDUSD, USDCAD, NZDUSD
echo   - GOLD (GC=F)
echo.
echo Das gibt dir ca. 2,880 Bars pro Pair!
echo (96 Bars/Tag * 30 Tage)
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

REM Delete old 1h data
echo Deleting old 1h data...
del /Q data\*_1h.csv 2>nul

REM Collect 15m data
echo.
echo Starting data collection for 15m timeframe...
echo.
python main.py --mode collect --period 30d

echo.
echo ================================================
echo   DAY TRADING DATA COLLECTION COMPLETE!
echo ================================================
echo.
echo You now have 15-minute data for all symbols.
echo Perfect for Day Trading!
echo.
echo Next step: Train with Walk-Forward Optimization
echo.
pause

