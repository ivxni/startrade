@echo off
echo ================================================
echo   INSTALLING ADVANCED FEATURES
echo   Multi-Asset + Macro + Sentiment
echo ================================================
echo.

REM Activate virtual environment
if exist "venv\Scripts\activate.bat" (
    echo Activating virtual environment...
    call venv\Scripts\activate.bat
) else (
    echo ERROR: Virtual environment not found!
    echo Please run setup.bat first.
    pause
    exit /b 1
)

REM Install new dependencies
echo.
echo Installing vaderSentiment for news analysis...
pip install vaderSentiment>=3.3.2

echo.
echo ================================================
echo   INSTALLATION COMPLETE!
echo ================================================
echo.
echo NEW FEATURES INSTALLED:
echo   [X] Multi-Asset Correlations (Cross-pair analysis)
echo   [X] Time-based Features (Trading sessions, day/hour)
echo   [X] Advanced Indicators (ADX, Candlestick patterns)
echo   [X] Market Regime Detection (Trend/Range/Volatility)
echo   [X] Macroeconomic Data Support (FRED API - optional)
echo   [X] News Sentiment Analysis (NewsAPI - optional)
echo.
echo OPTIONAL: Get FREE API Keys to unlock even more:
echo   1. FRED API (Macro data): https://fred.stlouisfed.org/docs/api/api_key.html
echo   2. NewsAPI (Sentiment): https://newsapi.org/register
echo.
echo Add them to config\config.yaml under the 'data' section:
echo   data:
echo     fred_api_key: YOUR_KEY_HERE
echo     newsapi_key: YOUR_KEY_HERE
echo.
echo Even WITHOUT API keys, the system uses dummy data for testing!
echo.
pause

