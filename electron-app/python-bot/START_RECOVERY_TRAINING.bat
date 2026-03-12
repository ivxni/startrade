@echo off
title RECOVERY TRAINING V5 (EMERGENCY FIX)
color 0C

echo ========================================================
echo    RECOVERY TRAINING V5 - FIXING BAD MODELS
echo ========================================================
echo.
echo  1. Fixing USDJPY Model (Low Accuracy)
echo  2. Saving directly to Production (No Activation needed)
echo  3. Ensuring Data Quality (100k bars)
echo.
echo  PLEASE WAIT... THIS WILL TAKE 15-20 MINUTES.
echo.

cd /d "%~dp0"
call venv\Scripts\activate

python TRAIN_V5_RECOVERY.py

echo.
echo ========================================================
echo  RECOVERY COMPLETE!
echo  Please RESTART the bot now.
echo ========================================================
pause