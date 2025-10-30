@echo off
echo ================================================================================
echo   TESTING LIVE DATA FIX
echo ================================================================================
echo.
echo This will test if the bot can now fetch LIVE data from MT5
echo and process it without dropping all rows.
echo.
echo MAKE SURE:
echo   - MT5 is RUNNING
echo   - You are LOGGED IN to MT5
echo.
pause

call venv\Scripts\activate.bat
python test_live_data.py

pause

