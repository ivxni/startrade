@echo off
echo ================================================
echo StarTrade AI - Python Bot Setup
echo ================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not in PATH!
    echo Please install Python 3.11 or higher from python.org
    pause
    exit /b 1
)

echo [1/4] Python found: 
python --version
echo.

REM Check if venv exists
if exist "venv\" (
    echo [WARNING] Virtual environment already exists!
    echo Do you want to recreate it? (Y/N)
    set /p confirm=
    if /i "%confirm%"=="Y" (
        echo [1/4] Removing old venv...
        rmdir /s /q venv
    ) else (
        echo Skipping venv creation...
        goto install_deps
    )
)

echo [2/4] Creating virtual environment...
python -m venv venv
if %errorlevel% neq 0 (
    echo [ERROR] Failed to create virtual environment!
    pause
    exit /b 1
)
echo [OK] Virtual environment created!
echo.

:install_deps
echo [3/4] Activating virtual environment...
call venv\Scripts\activate.bat
if %errorlevel% neq 0 (
    echo [ERROR] Failed to activate virtual environment!
    pause
    exit /b 1
)

echo [4/4] Installing dependencies...
echo.
python -m pip install --upgrade pip
if %errorlevel% neq 0 (
    echo [ERROR] Failed to upgrade pip!
    pause
    exit /b 1
)

pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo [ERROR] Failed to install dependencies!
    pause
    exit /b 1
)

echo.
echo ================================================
echo Setup Complete!
echo ================================================
echo.
echo You can now run the bot:
echo   venv\Scripts\python.exe bot_main.py --help
echo.
echo Or start the Electron app (which will use this venv automatically)
echo.
pause

