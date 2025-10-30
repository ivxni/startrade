@echo off
echo ================================================
echo   COLLECTING 2 YEARS OF DATA (MAXIMUM FOR 1H)
echo   This will take 5-10 minutes...
echo ================================================
echo.
echo Downloading data for all symbols:
echo   - EURUSD, GBPUSD, USDJPY, USDCHF
echo   - AUDUSD, USDCAD, NZDUSD
echo   - GOLD (GC=F)
echo.
echo Period: 730 days (2 years - Yahoo Finance maximum for 1h data!)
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

REM Collect data
echo.
echo Starting data collection...
echo.
python main.py --mode collect --period 730d

echo.
echo ================================================
echo   DATA COLLECTION COMPLETE!
echo ================================================
echo.
echo You now have 3 years of data for all symbols.
echo This will MASSIVELY improve model accuracy!
echo.
echo Next step: Train the model with:
echo   train_with_all_features.bat
echo.
pause

