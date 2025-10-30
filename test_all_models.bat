@echo off
echo ============================================================
echo   Model Comparison Test
echo ============================================================
echo.
echo Teste 3 verschiedene Modelle und vergleiche Ergebnisse:
echo   1. Random Forest
echo   2. Gradient Boosting  
echo   3. XGBoost (sollte am besten sein!)
echo.
echo Dies dauert ca. 5-10 Minuten insgesamt.
echo.
pause

call venv\Scripts\activate

echo.
echo ============================================================
echo Test 1/3: Random Forest
echo ============================================================
echo.
python main.py --mode train --symbol EURUSD --model-type random_forest
echo.
echo Random Forest abgeschlossen!
pause

echo.
echo ============================================================
echo Test 2/3: Gradient Boosting
echo ============================================================
echo.
python main.py --mode train --symbol EURUSD --model-type gradient_boosting
echo.
echo Gradient Boosting abgeschlossen!
pause

echo.
echo ============================================================
echo Test 3/3: XGBoost
echo ============================================================
echo.
python main.py --mode train --symbol EURUSD --model-type xgboost
echo.
echo XGBoost abgeschlossen!
pause

echo.
echo ============================================================
echo Alle Tests abgeschlossen!
echo ============================================================
echo.
echo Schaue dir die Logs an und vergleiche:
echo   - Test Accuracy
echo   - Cross-Validation Score
echo   - Confusion Matrix
echo.
echo Das beste Modell hat:
echo   - Hoechste Test Accuracy
echo   - Niedrigsten Gap Training/Test
echo   - Ausgeglichenste Confusion Matrix
echo.
pause

