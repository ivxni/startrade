@echo off
echo ============================================================
echo   StarTrade - Deine ersten Schritte
echo ============================================================
echo.
echo Dieses Script fuehrt automatisch die ersten Schritte aus:
echo   1. Daten sammeln (EURUSD, 6 Monate)
echo   2. ML-Modell trainieren
echo   3. Backtest durchfuehren
echo.
echo Geschaetzte Dauer: 10-15 Minuten
echo.
pause

REM Aktiviere Virtual Environment
call venv\Scripts\activate

if errorlevel 1 (
    echo.
    echo ERROR: Virtual Environment nicht gefunden!
    echo Bitte fuehre zuerst setup.bat aus.
    echo.
    pause
    exit /b 1
)

echo.
echo ============================================================
echo Schritt 1/3: Daten sammeln
echo ============================================================
echo.
echo Lade EURUSD Daten der letzten 6 Monate herunter...
echo (Dies kann 2-3 Minuten dauern)
echo.

python main.py --mode collect --symbol EURUSD --period 6m --interval 1h

if errorlevel 1 (
    echo.
    echo FEHLER beim Daten-Download!
    echo Moegliche Gruende:
    echo   - Keine Internetverbindung
    echo   - Yahoo Finance temporaer nicht erreichbar
    echo.
    echo Versuche es in 2 Minuten nochmal.
    pause
    exit /b 1
)

echo.
echo ✓ Daten erfolgreich geladen!
echo.
pause

echo.
echo ============================================================
echo Schritt 2/3: ML-Modell trainieren
echo ============================================================
echo.
echo Trainiere Random Forest Modell...
echo (Dies kann 5-10 Minuten dauern)
echo.

python main.py --mode train --symbol EURUSD --model-type random_forest

if errorlevel 1 (
    echo.
    echo FEHLER beim Training!
    pause
    exit /b 1
)

echo.
echo ✓ Modell erfolgreich trainiert!
echo.
pause

echo.
echo ============================================================
echo Schritt 3/3: Backtest durchfuehren
echo ============================================================
echo.
echo Hinweis: Du musst jetzt den Modell-Pfad manuell eingeben.
echo.
echo Verfuegbare Modelle:
dir /b models\EURUSD*.pkl

echo.
echo Kopiere einen Dateinamen von oben und fuehre aus:
echo python main.py --mode backtest --symbol EURUSD --model-path models\[DATEINAME]
echo.
echo Beispiel:
echo python main.py --mode backtest --symbol EURUSD --model-path models\EURUSD_random_forest_20241030_120000.pkl --capital 10000
echo.
echo.
echo ============================================================
echo Naechste Schritte:
echo ============================================================
echo.
echo 1. Fuehre den Backtest-Befehl von oben aus
echo 2. Analysiere die Ergebnisse:
echo    - Win Rate sollte 50-65%% sein
echo    - Profit Factor sollte ^> 1.5 sein
echo    - Check results\ Ordner fuer Charts
echo.
echo 3. Wenn Backtest gut aussieht, starte Demo-Trading:
echo    python main.py --mode demo --symbol EURUSD --model-path models\[DATEINAME]
echo.
echo 4. Lies USER_GUIDE.md fuer Details
echo.
pause

