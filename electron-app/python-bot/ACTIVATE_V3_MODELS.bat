@echo off
echo ============================================================
echo     ACTIVATE ULTIMATE V3 MODELS
echo ============================================================
echo.
echo This will:
echo   1. Backup current models to models/production_backup
echo   2. Copy V3 models from models/production_v3 to models/production
echo.
echo The bot will then use the new improved models!
echo.
echo Press Ctrl+C to cancel, or...
pause

cd /d "%~dp0"

REM Check if V3 models exist
if not exist "models\production_v3" (
    echo.
    echo [ERROR] V3 models not found!
    echo Run START_ULTIMATE_V3_TRAINING.bat first.
    echo.
    pause
    exit /b 1
)

REM Create backup of current models
echo.
echo [1/3] Creating backup of current models...
if exist "models\production" (
    if exist "models\production_backup" (
        rmdir /s /q "models\production_backup"
    )
    xcopy "models\production" "models\production_backup\" /E /I /Q
    echo    [OK] Backup created: models/production_backup
) else (
    echo    [INFO] No existing models to backup
)

REM Copy V3 models
echo.
echo [2/3] Copying V3 models...
if exist "models\production" (
    rmdir /s /q "models\production"
)
xcopy "models\production_v3" "models\production\" /E /I /Q
echo    [OK] V3 models copied to models/production

REM Show summary
echo.
echo [3/3] Verifying...
dir /b "models\production"

echo.
echo ============================================================
echo    SUCCESS! V3 MODELS ARE NOW ACTIVE
echo ============================================================
echo.
echo The bot will now use the improved models.
echo Restart the bot to apply changes.
echo.
echo To revert to old models:
echo    xcopy models\production_backup models\production /E /I /Y
echo.
echo ============================================================
pause

