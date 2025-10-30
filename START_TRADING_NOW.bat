@echo off
echo ================================================================================
echo   AI TRADING BOT - START
echo ================================================================================
echo.
echo Aktive Maerkte: EURUSD (41%%), GBPUSD (40%%), USDJPY (39%%)
echo Portfolio: 40%% Durchschnitt
echo Signals: 7-13/Tag expected
echo.
echo [!!!] WICHTIG BEVOR DU STARTEST:
echo   1. MT5 Terminal muss GEOEFFNET sein!
echo   2. Du musst EINGELOGGT sein (Demo Account 702816)
echo   3. Du siehst EURUSD/GBPUSD/USDJPY Charts
echo.
echo ================================================================================
echo.

pause

echo.
echo [OK] Starte Bot...
echo.

call .\venv\Scripts\activate
python auto_trader_mt5.py

pause

