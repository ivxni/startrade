@echo off
echo ================================================================================
echo   SETUP MULTI-SYMBOL AUTO TRADER
echo ================================================================================
echo.
echo This will:
echo   1. Collect 5m data for EURUSD, GBPUSD, USDJPY, XAUUSD
echo   2. Train optimized models for each symbol
echo   3. Prepare Auto Trader for multi-symbol trading
echo.
echo ================================================================================
echo.

echo [STEP 1/2] Collecting 5-minute data for all symbols...
echo.
call .\venv\Scripts\activate
python collect_all_symbols_5m.py

echo.
echo ================================================================================
echo.
echo [STEP 2/2] Training models for all symbols...
echo.
python train_all_symbols.py

echo.
echo ================================================================================
echo   SETUP COMPLETE!
echo ================================================================================
echo.
echo Your Auto Trader is now ready to trade:
echo   - EURUSD
echo   - GBPUSD
echo   - USDJPY
echo   - XAUUSD (Gold)
echo.
echo Start trading with:
echo   python auto_trader_mt5.py
echo.
echo ================================================================================
pause

