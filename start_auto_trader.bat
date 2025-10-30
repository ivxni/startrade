@echo off
color 0C
echo ================================================================
echo   AUTO TRADER MT5 - BLACKBULL MARKETS
echo ================================================================
echo.
echo   ⚠️⚠️⚠️ WICHTIG ⚠️⚠️⚠️
echo.
echo   1. MT5 Terminal muss LAUFEN sein!
echo   2. Du musst EINGELOGGT sein!
echo   3. config/mt5_config.yaml muss konfiguriert sein!
echo   4. TESTE ZUERST MIT DEMO ACCOUNT!
echo.
echo   See MT5_SETUP_GUIDE.md for setup instructions.
echo.
echo ================================================================
echo.
echo   Trading Modes:
echo   - Signal Mode: Bot zeigt Signals, DU tradest
echo   - Semi-Auto: Bot fragt vor jedem Trade
echo   - Full Auto: Bot macht alles automatisch
echo.
echo   Check config/mt5_config.yaml for your mode!
echo.
echo ================================================================
echo.
pause

REM Activate virtual environment
if exist "venv\Scripts\activate.bat" (
    echo Activating virtual environment...
    call venv\Scripts\activate.bat
) else (
    echo ERROR: Virtual environment not found!
    pause
    exit /b 1
)

REM Check if config exists
if not exist "config\mt5_config.yaml" (
    echo.
    echo [ERROR] config/mt5_config.yaml not found!
    echo Please create it first. See MT5_SETUP_GUIDE.md
    echo.
    pause
    exit /b 1
)

REM Check if data exists
if not exist "data\EURUSD*5m*.csv" (
    echo.
    echo [WARNING] No 5-minute data found!
    echo.
    echo Collecting data first...
    python collect_5m_data.py
)

REM Start auto trader
echo.
echo ================================================
echo   STARTING AUTO TRADER...
echo ================================================
echo.
echo Make sure MT5 is running and you are logged in!
echo.
echo Press Ctrl+C to stop the bot at any time.
echo.

python auto_trader_mt5.py

echo.
echo ================================================
echo   AUTO TRADER STOPPED
echo ================================================
echo.
pause

