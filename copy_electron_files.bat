@echo off
REM Copy Electron files to React app

echo ================================================================================
echo.
echo   COPYING ELECTRON FILES
echo.
echo ================================================================================
echo.

REM Check if electron-app exists
if not exist "electron-app" (
    echo [ERROR] electron-app directory not found!
    echo Please run setup_electron_app.bat first
    pause
    exit /b 1
)

echo [INFO] Copying files...
echo.

REM Copy electron.js to public
echo [1/5] Copying electron.js...
copy /Y "electron-files\electron.js" "electron-app\public\electron.js"

REM Copy package.json (merge with existing)
echo [2/5] Updating package.json...
REM Note: This will be done manually or with Node script

REM Copy src files
echo [3/5] Copying React components...
xcopy /Y /E "electron-files\src\*" "electron-app\src\"

REM Create index.html if needed
echo [4/5] Checking index.html...
if not exist "electron-app\public\index.html" (
    echo ^<!DOCTYPE html^> > "electron-app\public\index.html"
    echo ^<html lang="en"^> >> "electron-app\public\index.html"
    echo   ^<head^> >> "electron-app\public\index.html"
    echo     ^<meta charset="utf-8" /^> >> "electron-app\public\index.html"
    echo     ^<meta name="viewport" content="width=device-width, initial-scale=1" /^> >> "electron-app\public\index.html"
    echo     ^<title^>StarTrade Dashboard^</title^> >> "electron-app\public\index.html"
    echo   ^</head^> >> "electron-app\public\index.html"
    echo   ^<body^> >> "electron-app\public\index.html"
    echo     ^<div id="root"^>^</div^> >> "electron-app\public\index.html"
    echo   ^</body^> >> "electron-app\public\index.html"
    echo ^</html^> >> "electron-app\public\index.html"
)

REM Copy electron-is-dev install
echo [5/5] Installing electron-is-dev...
cd electron-app
call npm install electron-is-dev --save
cd ..

echo.
echo ================================================================================
echo   FILES COPIED SUCCESSFULLY!
echo ================================================================================
echo.
echo   IMPORTANT: You need to manually merge package.json scripts
echo.
echo   Open electron-app\package.json and add these scripts:
echo.
echo   "main": "public/electron.js",
echo   "homepage": "./",
echo   "scripts": {
echo     "electron-dev": "concurrently \"cross-env BROWSER=none npm start\" \"wait-on http://localhost:3000 && electron .\"",
echo     "electron-pack": "npm run build && electron-builder build --win"
echo   }
echo.
echo ================================================================================
echo.

pause

