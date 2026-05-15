@echo off
title DND Text Adventure

echo.
echo ========================================
echo    DND Text Adventure Engine
echo ========================================
echo.

python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found. Please install Python 3.10+
    echo Download: https://www.python.org/downloads/
    echo.
    pause
    exit /b 1
)

echo [Checking] Dependencies...
python -c "import rich; import yaml; import prompt_toolkit" >nul 2>&1
if errorlevel 1 (
    echo [Installing] Please wait...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo [ERROR] Installation failed.
        pause
        exit /b 1
    )
    echo [Done] Dependencies installed.
) else (
    echo [Done] All dependencies ready.
)

echo.
echo ========================================
echo    Starting game...
echo ========================================
echo.

python main.py

echo.
pause
