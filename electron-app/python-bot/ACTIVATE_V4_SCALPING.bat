@echo off
cd /d "%~dp0"
echo ========================================================
echo   ACTIVATING V4.5 EVOLUTION MODELS (SCALPING)
echo ========================================================
echo.
echo Copying models from models\production_v4_SCALPING to models\production...

xcopy /E /I /Y "models\production_v4_SCALPING" "models\production"

echo.
echo [DONE] V4.5 Models are now ACTIVE!
echo ========================================================
timeout /t 3

