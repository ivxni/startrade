@echo off
cd /d "%~dp0"
echo ===================================================
echo      STARTING MASTER TRAINING V5 (OPERATION UNBREAKABLE)
echo ===================================================
echo.
echo This will retrain all models with:
echo  - Repainting Fix (Shifted MTF)
echo  - Stricter Targets (7.0 Pips)
echo  - Reduced Features (Top 50)
echo.
call venv\Scripts\activate
python TRAIN_MASTER_V5.py
echo.
echo Training Complete!
pause
