@echo off
REM Start FastAPI Backend Server

echo ================================================================================
echo.
echo   STARTRADE API SERVER
echo.
echo ================================================================================
echo.
echo   Starting FastAPI backend on http://localhost:8000
echo   API Docs: http://localhost:8000/docs
echo.
echo ================================================================================
echo.

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Install FastAPI if not installed
pip install fastapi uvicorn pydantic --quiet

REM Start server
python api_server.py

pause

