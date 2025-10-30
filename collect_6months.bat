@echo off
echo ================================================================================
echo   COLLECTING 6 MONTHS OF HISTORICAL DATA
echo ================================================================================
echo.
echo   This will download 6 months of 5m data for:
echo   - EURUSD
echo   - GBPUSD
echo   - USDJPY
echo.
echo   Expected time: 2-5 minutes
echo.
echo ================================================================================
echo.

cd /d "%~dp0"
call venv\Scripts\activate.bat

python collect_6months_data.py

echo.
pause

