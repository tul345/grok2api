@echo off
echo ========================================
echo FlareSolverr Installation Script
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed!
    echo Please install Python 3.8+ from https://www.python.org/
    pause
    exit /b 1
)

echo [1/5] Cloning FlareSolverr repository...
if exist FlareSolverr (
    echo FlareSolverr directory already exists, skipping clone...
) else (
    git clone https://github.com/FlareSolverr/FlareSolverr.git
    if errorlevel 1 (
        echo [ERROR] Failed to clone repository. Make sure git is installed.
        pause
        exit /b 1
    )
)

cd FlareSolverr

echo.
echo [2/5] Creating virtual environment...
python -m venv venv
if errorlevel 1 (
    echo [ERROR] Failed to create virtual environment
    pause
    exit /b 1
)

echo.
echo [3/5] Activating virtual environment...
call venv\Scripts\activate.bat

echo.
echo [4/5] Installing dependencies...
pip install -r requirements.txt
if errorlevel 1 (
    echo [ERROR] Failed to install dependencies
    pause
    exit /b 1
)

echo.
echo [5/5] Installation complete!
echo.
echo ========================================
echo To start FlareSolverr, run:
echo   cd FlareSolverr
echo   venv\Scripts\activate
echo   python src\flaresolverr.py
echo ========================================
echo.
pause
