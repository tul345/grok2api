@echo off
echo ========================================
echo Starting Grok2API with FlareSolverr
echo ========================================
echo.

REM Check if FlareSolverr is already running
curl -s http://localhost:8191 >nul 2>&1
if %errorlevel% equ 0 (
    echo [OK] FlareSolverr is already running
) else (
    echo [1/2] Starting FlareSolverr...
    start "FlareSolverr" cmd /k "cd FlareSolverr && venv\Scripts\activate && python src\flaresolverr.py"
    
    echo Waiting for FlareSolverr to start...
    timeout /t 5 /nobreak >nul
    
    REM Wait for FlareSolverr to be ready
    :wait_flaresolverr
    curl -s http://localhost:8191 >nul 2>&1
    if %errorlevel% neq 0 (
        timeout /t 2 /nobreak >nul
        goto wait_flaresolverr
    )
    echo [OK] FlareSolverr is ready!
)

echo.
echo [2/2] Starting Grok2API...
echo.

REM Start Grok2API using uv
cd /d D:\grok2api

REM Ensure dependencies are installed
echo Installing/checking dependencies...
D:\Python\Scripts\uv.exe sync

echo.
echo Starting server...
D:\Python\Scripts\uv.exe run granian --interface asgi --host 0.0.0.0 --port 9000 --workers 1 app.main:app

pause
