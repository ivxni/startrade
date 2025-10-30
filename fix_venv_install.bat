@echo off
REM Fix venv and install all dependencies

echo ============================================
echo FIXING VENV AND INSTALLING DEPENDENCIES
echo ============================================

cd /d %~dp0

echo.
echo [1/3] Activating venv...
call venv\Scripts\activate.bat

echo.
echo [2/3] Upgrading pip...
python -m pip install --upgrade pip

echo.
echo [3/3] Installing all requirements...
pip install -r requirements.txt

echo.
echo [BONUS] Installing FastAPI specifically...
pip install fastapi uvicorn pydantic

echo.
echo ============================================
echo DONE! Now try: python api_server.py
echo ============================================

pause

