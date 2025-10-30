@echo off
echo ================================================================================
echo   INSTALLING NEW FEATURES
echo ================================================================================
echo.
echo This will install additional Python packages for:
echo   - Economic Calendar (BeautifulSoup4)
echo   - Social Sentiment (praw for Reddit)
echo   - Web Scraping (lxml)
echo.
echo Estimated time: 2-3 minutes
echo.
pause

call venv\Scripts\activate.bat

echo.
echo Installing beautifulsoup4...
pip install beautifulsoup4>=4.12.0

echo.
echo Installing praw (Reddit API)...
pip install praw>=7.7.1

echo.
echo Installing lxml...
pip install lxml>=4.9.0

echo.
echo ================================================================================
echo   INSTALLATION COMPLETE!
echo ================================================================================
echo.
echo New features installed:
echo   [X] Economic Calendar Filter
echo   [X] COT Data (Commitment of Traders)
echo   [X] Intermarket Correlations  
echo   [X] Central Bank Rate Differential
echo   [X] Social Sentiment Analysis
echo.
echo Next step: Train new models with all features:
echo   train_v2_models.bat
echo.
pause

