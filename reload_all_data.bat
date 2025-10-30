@echo off
echo ================================================
echo   RELOADING ALL DATA (with timezone fix)
echo ================================================
echo.
echo Deleting old data files...
del /Q data\*.csv 2>nul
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

REM Collect fresh data with timezone fix
echo.
echo Downloading fresh data (1 year, timezone-naive)...
echo.
python main.py --mode collect --period 365d

echo.
echo ================================================
echo   DATA RELOAD COMPLETE!
echo ================================================
echo.
pause


