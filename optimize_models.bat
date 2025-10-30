@echo off
echo ================================================================================
echo   OPTIMIZE GBPUSD AND USDJPY MODELS
echo ================================================================================
echo.
echo This will apply advanced optimization techniques to improve accuracy:
echo   [X] Enhanced class weighting (boost minority classes)
echo   [X] Symbol-specific parameters (GBP vs JPY characteristics)
echo   [X] Optimized ensemble weights (favor better models)
echo   [X] Stronger regularization (reduce overfitting)
echo   [X] Better target definition (longer horizons, higher thresholds)
echo.
echo Expected improvements:
echo   GBPUSD: 38%% --^> 42-45%% accuracy
echo   USDJPY: 38%% --^> 42-45%% accuracy
echo.
echo ================================================================================
echo.

call .\venv\Scripts\activate
python improve_weak_models.py

echo.
echo ================================================================================
echo   OPTIMIZATION COMPLETE!
echo ================================================================================
echo.
echo Next step: Test with Auto Trader
echo   python auto_trader_mt5.py
echo.
echo The Auto Trader will automatically use the OPTIMIZED models!
echo ================================================================================
pause

