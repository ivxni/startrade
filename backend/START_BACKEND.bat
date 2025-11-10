@echo off
echo ========================================
echo   StarTrade Backend API
echo ========================================
cd /d C:\Users\angel\Desktop\startrade\backend
call ..\venv\Scripts\activate.bat
echo.
echo Starting backend (no auto-reload for stability)...
echo.
..\venv\Scripts\python.exe -m uvicorn main:app --host 0.0.0.0 --port 8000 --no-reload --log-level info
pause

