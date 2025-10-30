@echo off
echo ================================================
echo   COLLECTING 1-MINUTE DATA FOR SCALPING
echo ================================================
echo.
echo This will download 1-minute candle data for:
echo   - EURUSD (Last 7 days, ~10,080 bars)
echo   - GBPUSD (Last 7 days)
echo   - USDJPY (Last 7 days)
echo.
echo Note: Yahoo Finance limits 1m data to ~7 days
echo       This is normal for 1-minute timeframe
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

REM Collect EURUSD data
echo.
echo [1/3] Collecting EURUSD 1m data...
python -c "import sys; sys.path.append('src'); from data_collector import DataCollector; import yaml; config = yaml.safe_load(open('config/scalping_config.yaml')); dc = DataCollector(config); dc.download_forex_data('EURUSD', '1m', 7)"

echo.
echo [2/3] Collecting GBPUSD 1m data...
python -c "import sys; sys.path.append('src'); from data_collector import DataCollector; import yaml; config = yaml.safe_load(open('config/scalping_config.yaml')); dc = DataCollector(config); dc.download_forex_data('GBPUSD', '1m', 7)"

echo.
echo [3/3] Collecting USDJPY 1m data...
python -c "import sys; sys.path.append('src'); from data_collector import DataCollector; import yaml; config = yaml.safe_load(open('config/scalping_config.yaml')); dc = DataCollector(config); dc.download_forex_data('USDJPY', '1m', 7)"

echo.
echo ================================================
echo   DATA COLLECTION COMPLETE!
echo ================================================
echo.
echo You now have 1-minute data for scalping.
echo Each symbol should have ~10,000 bars (7 days).
echo.
echo NEXT STEP: Run 'start_scalping_bot.bat'
echo.
pause

