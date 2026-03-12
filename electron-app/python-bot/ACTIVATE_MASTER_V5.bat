@echo off
cd /d "%~dp0"
echo ===================================================
echo      ACTIVATING MASTER V5 MODELS
echo ===================================================
echo.
echo Copying models from models/production_v5_SCALPING to models/production...
xcopy /E /I /Y "models\production_v5_SCALPING" "models\production"
echo.
echo [SUCCESS] Master V5 Models Activated!
echo Please restart the bot now.
pause
