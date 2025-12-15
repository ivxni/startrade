@echo off
title STARTING ULTIMATE AI TRAINING V4 (SMART EDITION)
color 0A

echo ========================================================
echo    ULTIMATE AI TRADING BOT - TRAINING V4
echo ========================================================
echo.
echo  Focus: QUALITY over QUANTITY
echo  1. Connecting to MT5...
echo  2. Generating 300+ Features...
echo  3. Selecting TOP Features (Noise Reduction)...
echo  4. Training Spread-Aware Models...
echo.
echo  This will take about 20-40 minutes on Ryzen AI 9
echo.
echo ========================================================

cd /d "%~dp0"
call venv\Scripts\activate

python TRAIN_ULTIMATE_V4.py

echo.
echo ========================================================
echo  TRAINING COMPLETE!
echo  Models saved in: models\production_v4_SCALPING
echo ========================================================
pause

