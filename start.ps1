# NIDS Project Startup Script
# This script launches the Backend API, the Traffic Simulator, and the Frontend Dashboard in separate windows.

Write-Host "Starting NIDS Sentinel..." -ForegroundColor Cyan

# Start FastAPI Backend
Write-Host "Starting API Server..." -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit", "-Command", "& { cd '$PSScriptRoot'; .\venv\Scripts\python.exe -m uvicorn api.main:app --reload }"

# Start Simulator (Wait 3 seconds for API to be ready)
Write-Host "Starting Traffic Simulator..." -ForegroundColor Yellow
Start-Sleep -Seconds 3
Start-Process powershell -ArgumentList "-NoExit", "-Command", "& { cd '$PSScriptRoot'; .\venv\Scripts\python.exe sniffer\simulate.py }"

# Start Frontend Dashboard
Write-Host "Starting Frontend Dashboard..." -ForegroundColor Magenta
Start-Process powershell -ArgumentList "-NoExit", "-Command", "& { cd '$PSScriptRoot\dashboard'; npm.cmd run dev }"

Write-Host "All services started! The dashboard should open in your browser shortly." -ForegroundColor Green
