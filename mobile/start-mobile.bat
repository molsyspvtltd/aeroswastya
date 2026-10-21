@echo off
echo ==========================================
echo  AeroHealth Sentinel - Mobile App
echo ==========================================
echo.

cd /d "%~dp0"

echo Starting Metro bundler...
echo.
echo Options:
echo   [1] Start Metro + Android
echo   [2] Start Metro only
echo   [3] Android only (Metro must be running)
echo   [4] Reset cache + Start
echo.

set /p choice="Enter choice [1-4]: "

if "%choice%"=="1" (
    echo.
    echo Starting Metro and Android...
    start "Metro Bundler" cmd /k "npm start"
    timeout /t 5 /nobreak >nul
    npm run android
) else if "%choice%"=="2" (
    echo.
    echo Starting Metro bundler only...
    npm start
) else if "%choice%"=="3" (
    echo.
    echo Launching Android app...
    npm run android
) else if "%choice%"=="4" (
    echo.
    echo Resetting cache and starting...
    npm start -- --reset-cache
) else (
    echo Invalid choice!
    pause
    exit /b 1
)

pause
