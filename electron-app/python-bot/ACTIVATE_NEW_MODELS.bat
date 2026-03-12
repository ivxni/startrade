@echo off
echo ============================================================
echo ACTIVATE NEW IMPROVED MODELS
echo ============================================================
echo.
echo This will:
echo   1. Backup current models to models/production_backup
echo   2. Copy new models from models/production_v2 to models/production
echo.
echo Press Ctrl+C to cancel, or...
pause

cd /d "%~dp0"

REM Create backup
echo.
echo Creating backup of current models...
if exist "models\production" (
    if exist "models\production_backup" rmdir /s /q "models\production_backup"
    xcopy "models\production" "models\production_backup\" /E /I /Q
    echo [OK] Backup created: models/production_backup
) else (
    echo [INFO] No existing models to backup
)

REM Copy new models
echo.
echo Copying new models...
if exist "models\production_v2" (
    xcopy "models\production_v2" "models\production\" /E /I /Y /Q
    echo [OK] New models activated!
) else (
    echo [ERROR] No new models found in models/production_v2
    echo Run START_IMPROVED_TRAINING.bat first!
    pause
    exit /b 1
)

echo.
echo ============================================================
echo SUCCESS! New models are now active.
echo Restart the bot to use the improved models.
echo ============================================================
pause

