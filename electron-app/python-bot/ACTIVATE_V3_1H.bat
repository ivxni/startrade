@echo off
echo ============================================================
echo     ACTIVATE V3 - 1H SWING MODELS
echo ============================================================
echo.
echo This will activate the 1H SWING models:
echo   - Reliable signals, 3 years of training data
echo   - Best for conservative traders
echo.
pause

cd /d "%~dp0"

if not exist "models\production_v3_1H" (
    echo [ERROR] 1H models not found!
    echo Run START_ULTIMATE_V3_TRAINING.bat first.
    pause
    exit /b 1
)

echo Creating backup...
if exist "models\production" (
    if exist "models\production_backup" rmdir /s /q "models\production_backup"
    xcopy "models\production" "models\production_backup\" /E /I /Q
)

echo Copying 1H models...
if exist "models\production" rmdir /s /q "models\production"
xcopy "models\production_v3_1H" "models\production\" /E /I /Q

echo.
echo ============================================================
echo    SUCCESS! 1H SWING MODELS ACTIVATED
echo ============================================================
echo Restart the bot to use the new models.
pause

