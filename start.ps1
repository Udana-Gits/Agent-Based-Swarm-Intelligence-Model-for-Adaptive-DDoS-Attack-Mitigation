# DDoS Defense Visualizer - PowerShell Launcher
# Starts both backend and frontend services

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "   DDoS Defense Visualizer - Launcher" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if virtual environment exists
if (-not (Test-Path "venv")) {
    Write-Host "[ERROR] Virtual environment not found!" -ForegroundColor Red
    Write-Host "Please run setup.ps1 first:" -ForegroundColor Yellow
    Write-Host "    .\setup.ps1" -ForegroundColor White
    Write-Host ""
    Read-Host "Press Enter to exit"
    exit 1
}

# Check if frontend dependencies installed
if (-not (Test-Path "frontend\node_modules")) {
    Write-Host "[ERROR] Frontend dependencies not found!" -ForegroundColor Red
    Write-Host "Please run setup-frontend.ps1 first:" -ForegroundColor Yellow
    Write-Host "    .\setup-frontend.ps1" -ForegroundColor White
    Write-Host ""
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host "[OK] All dependencies found" -ForegroundColor Green
Write-Host ""
Write-Host "Starting services..." -ForegroundColor Yellow
Write-Host ""

# Start backend in new PowerShell window
Write-Host "[1/2] Starting Backend Server (Python)..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList "-NoExit", "-Command", "& {
    Set-Location '$PWD'
    Write-Host '========================================' -ForegroundColor Cyan
    Write-Host '   DDoS Defense - Backend Server' -ForegroundColor Cyan
    Write-Host '========================================' -ForegroundColor Cyan
    Write-Host ''
    .\venv\Scripts\Activate.ps1
    python main.py
}"

# Wait for backend to start
Start-Sleep -Seconds 3

# Start frontend in new PowerShell window
Write-Host "[2/2] Starting Frontend Server (React)..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList "-NoExit", "-Command", "& {
    Set-Location '$PWD\frontend'
    Write-Host '========================================' -ForegroundColor Cyan
    Write-Host '   DDoS Defense - Frontend Server' -ForegroundColor Cyan
    Write-Host '========================================' -ForegroundColor Cyan
    Write-Host ''
    npm run dev
}"

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "   Services Starting..." -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "Backend:  " -NoNewline
Write-Host "http://localhost:8000" -ForegroundColor Yellow
Write-Host "Frontend: " -NoNewline
Write-Host "http://localhost:3000" -ForegroundColor Yellow
Write-Host ""
Write-Host "Two new windows should open:" -ForegroundColor White
Write-Host "  1. Backend (Python/FastAPI)" -ForegroundColor Gray
Write-Host "  2. Frontend (React/Vite)" -ForegroundColor Gray
Write-Host ""
Write-Host "Wait 5-10 seconds for services to start..." -ForegroundColor Yellow
Write-Host ""

# Wait a bit more
Start-Sleep -Seconds 5

# Open browser
Write-Host "Opening browser..." -ForegroundColor Cyan
Start-Process "http://localhost:3000"

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "   Application Launched!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "To stop the application:" -ForegroundColor Yellow
Write-Host "  1. Close both PowerShell windows" -ForegroundColor Gray
Write-Host "  2. Or press Ctrl+C in each window" -ForegroundColor Gray
Write-Host ""
Write-Host "Press any key to close this launcher..." -ForegroundColor White
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")

