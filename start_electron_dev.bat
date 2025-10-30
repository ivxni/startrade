@echo off
REM Start Electron App in Development Mode

echo ================================================================================
echo.
echo   STARTING ELECTRON APP (DEV MODE)
echo.
echo ================================================================================
echo.

REM Check if API server is running
echo [INFO] Make sure API server is running on http://localhost:8000
echo [INFO] If not, run start_api_server.bat in another window
echo.
pause

cd electron-app

echo [INFO] Starting React + Electron...
echo.
echo This will:
echo 1. Start React Dev Server (localhost:3000)
echo 2. Wait for React to be ready
echo 3. Launch Electron window
echo.
echo Press Ctrl+C to stop
echo.

call npm run electron-dev

cd ..

pause

