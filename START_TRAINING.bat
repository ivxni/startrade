@echo off
echo ================================================================================
echo BATCH TRAINING - Alle fehlenden Symbole trainieren
echo ================================================================================
echo.
echo Starte Training für: AUDUSD, USDCAD, NZDUSD, XAUUSD
echo Geschätzte Zeit: 80 Minuten
echo.
pause
python train_remaining_symbols.py
pause

