@echo off
echo ================================================================================
echo   PHASE 1: AGGRESSIVE DEMO TESTING
echo ================================================================================
echo.
echo   AGGRESSIVE SETTINGS AKTIV:
echo   - 4%% Risk pro Trade (war 2%%)
echo   - 15%% Daily Loss Limit (war 10%%)
echo   - 5 Max Positionen (war 3)
echo   - 50%% Min Confidence (war 55%%)
echo.
echo   EXPECTED:
echo   - 10-20 Trades/Tag
echo   - Groessere Position Sizes
echo   - Hoehere Gewinne UND Verluste!
echo.
echo   ZIEL: +$100/Tag testen
echo   DAUER: 5-7 Tage
echo.
echo ================================================================================
echo.
echo   [DEMO ACCOUNT - Kein echtes Geld!]
echo.
echo   STOP-REGELN:
echo   - Balance unter $425? STOPP!
echo   - Ein Tag -$100+ Verlust? STOPP!
echo   - 3 Verlust-Tage in Folge? STOPP!
echo.
echo ================================================================================
echo.
pause

call venv\Scripts\activate.bat
python auto_trader_mt5.py

pause

