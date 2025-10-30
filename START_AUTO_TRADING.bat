@echo off
echo ================================================================================
echo   FULLY AUTOMATED TRADING BOT
echo ================================================================================
echo.
echo [!!!] AUTO-EXECUTE MODE AKTIV [!!!]
echo.
echo Der Bot wird AUTOMATISCH traden OHNE zu fragen!
echo.
echo Aktive Sicherungen:
echo   [X] Max 2%% Risk pro Trade
echo   [X] Max 10%% Daily Loss Limit
echo   [X] Max 3 gleichzeitige Positionen
echo   [X] Nur Signals mit 55%%+ Confidence
echo   [X] Stop Loss automatisch gesetzt
echo   [X] Take Profit automatisch gesetzt
echo.
echo Maerkte: EURUSD (41%%), GBPUSD (40%%), USDJPY (39%%)
echo Expected: 7-13 Trades/Tag, 40%% Win Rate
echo.
echo ================================================================================
echo.
echo MT5 muss LAUFEN sein!
echo.
pause

echo.
echo [OK] Starte Fully Automated Bot...
echo.

call .\venv\Scripts\activate
python auto_trader_mt5.py

pause

