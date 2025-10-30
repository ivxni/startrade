@echo off
REM Test AI Learning System

echo ================================================================================
echo.
echo   TEST AI LEARNING SYSTEM
echo.
echo ================================================================================
echo.
echo   This will test all AI learning components:
echo   - Trade Database
echo   - Auto Data Collector
echo   - Adaptive Parameter Manager
echo   - Reinforcement Learning Agent
echo.
echo ================================================================================
echo.

pause

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Run tests
python test_ai_learning.py

echo.
pause

