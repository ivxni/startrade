@echo off
echo ============================================================
echo     ACTIVATE V3 - 5M SCALPING MODELS
echo ============================================================
echo.
echo This will activate the 5M SCALPING models:
echo   - Fast signals, more trades per day
echo   - Best for active traders
echo.
pause

cd /d "%~dp0"

if not exist "models\production_v3_5M" (
    echo [ERROR] 5M models not found!
    echo Run START_ULTIMATE_V3_TRAINING.bat first.
    pause
    exit /b 1
)

echo Creating backup...
if exist "models\production" (
    if exist "models\production_backup" rmdir /s /q "models\production_backup"
    xcopy "models\production" "models\production_backup\" /E /I /Q
)

echo Copying 5M models...
if exist "models\production" rmdir /s /q "models\production"
xcopy "models\production_v3_5M" "models\production\" /E /I /Q

echo.
echo ============================================================
echo    SUCCESS! 5M SCALPING MODELS ACTIVATED
echo ============================================================
echo Restart the bot to use the new models.
pause

