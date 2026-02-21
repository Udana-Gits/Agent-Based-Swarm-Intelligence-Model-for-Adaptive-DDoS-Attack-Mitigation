@echo off
echo ========================================
echo    DDoS Defense Visualizer - Launcher
echo ========================================
echo.

REM Check if virtual environment exists
if not exist "venv\" (
    echo [ERROR] Virtual environment not found!
    echo Please run setup.ps1 first:
    echo     .\setup.ps1
    echo.
    pause
    exit /b 1
)

REM Check if frontend dependencies installed
if not exist "frontend\node_modules\" (
    echo [ERROR] Frontend dependencies not found!
    echo Please run setup-frontend.ps1 first:
    echo     .\setup-frontend.ps1
    echo.
    pause
    exit /b 1
)

echo [OK] All dependencies found
echo.
echo Starting services...
echo.

REM Start backend in new window
echo [1/2] Starting Backend Server (Python)...
start "DDoS Defense - Backend" cmd /k "call venv\Scripts\activate.bat && python main.py"

REM Wait a bit for backend to start
timeout /t 3 /nobreak >nul

REM Start frontend in new window
echo [2/2] Starting Frontend Server (React)...
start "DDoS Defense - Frontend" cmd /k "cd frontend && npm run dev"

echo.
echo ========================================
echo    Services Starting...
echo ========================================
echo.
echo Backend:  http://localhost:8000
echo Frontend: http://localhost:3000
echo.
echo Two new windows should open:
echo   1. Backend (Python/FastAPI)
echo   2. Frontend (React/Vite)
echo.
echo Wait 5-10 seconds, then open:
echo   http://localhost:3000
echo.
echo Press any key to open browser...
pause >nul

REM Open browser
start http://localhost:3000

echo.
echo ========================================
echo    Application Launched!
echo ========================================
echo.
echo To stop:
echo   1. Close both terminal windows
echo   2. Or press Ctrl+C in each window
echo.
pause

