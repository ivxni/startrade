@echo off
echo ================================================================================
echo   TRAIN ULTIMATE MODELS V2
echo ================================================================================
echo.
echo This will train NEW models with ALL features:
echo.
echo   EXISTING FEATURES:
echo   - Technical Indicators (70+)
echo   - Multi-Asset Correlations
echo   - Macro Data (FRED)
echo   - News Sentiment
echo.
echo   NEW FEATURES:
echo   - Economic Calendar Filter
echo   - COT Data (Smart Money)
echo   - Intermarket Correlations (DXY, Gold, S&P, VIX)
echo   - Central Bank Rate Differential
echo   - Social Sentiment (Reddit/Twitter)
echo.
echo   EXPECTED IMPROVEMENT: +10-15%% Accuracy!
echo   Current: 40-41%% --^gt; Target: 50-55%%
echo.
echo   Training time: 5-10 minutes per symbol
echo.
pause

call venv\Scripts\activate.bat
python train_v2_ultimate.py

pause

