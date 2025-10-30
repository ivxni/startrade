@echo off
REM Setup Electron + React App

echo ================================================================================
echo.
echo   ELECTRON APP SETUP
echo.
echo ================================================================================
echo.

REM Check if Node.js is installed
where node >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Node.js is not installed!
    echo.
    echo Please download and install Node.js from:
    echo https://nodejs.org/
    echo.
    pause
    exit /b 1
)

echo [OK] Node.js found: 
node --version
echo.

REM Check if npm is installed
where npm >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] npm is not installed!
    pause
    exit /b 1
)

echo [OK] npm found:
npm --version
echo.

echo ================================================================================
echo   STEP 1/4: Creating React App
echo ================================================================================
echo.

REM Check if electron-app already exists
if exist "electron-app" (
    echo [INFO] electron-app directory already exists
    echo [INFO] Skipping create-react-app
    goto install_deps
)

echo [INFO] Creating React app (this may take a few minutes)...
echo.

call npx create-react-app electron-app

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [ERROR] Failed to create React app
    pause
    exit /b 1
)

echo.
echo [OK] React app created!
echo.

:install_deps

cd electron-app

echo ================================================================================
echo   STEP 2/4: Installing Electron Dependencies
echo ================================================================================
echo.

call npm install electron electron-builder electron-is-dev --save-dev
call npm install concurrently wait-on cross-env --save-dev

echo.
echo [OK] Electron dependencies installed!
echo.

echo ================================================================================
echo   STEP 3/4: Installing Additional Dependencies
echo ================================================================================
echo.

REM Charts
call npm install lightweight-charts

REM API
call npm install axios

REM SCSS (already included in CRA)
call npm install sass

echo.
echo [OK] Additional dependencies installed!
echo.

cd ..

echo ================================================================================
echo   STEP 4/4: Creating Project Files
echo ================================================================================
echo.

REM Create necessary directories
if not exist "electron-app\public" mkdir electron-app\public
if not exist "electron-app\src\components" mkdir electron-app\src\components
if not exist "electron-app\src\styles" mkdir electron-app\src\styles

echo [OK] Directories created!
echo.

echo ================================================================================
echo   SETUP COMPLETE!
echo ================================================================================
echo.
echo   Next Steps:
echo   1. Run: copy_electron_files.bat
echo   2. Start API: start_api_server.bat
echo   3. Start App: start_electron_dev.bat
echo.
echo ================================================================================
echo.

pause

