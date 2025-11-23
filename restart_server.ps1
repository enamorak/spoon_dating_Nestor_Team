# Restart PriMatch API Server Script

Write-Host "================================================" -ForegroundColor Cyan
Write-Host "RESTART PRIATCH API SERVER" -ForegroundColor Cyan
Write-Host "================================================" -ForegroundColor Cyan

# Stop all Python processes
Write-Host "`n[1/4] Stopping server..." -ForegroundColor Yellow
$pythonProcesses = Get-Process python -ErrorAction SilentlyContinue
if ($pythonProcesses) {
    $pythonProcesses | Stop-Process -Force -ErrorAction SilentlyContinue
    Start-Sleep -Seconds 2
    Write-Host "[OK] Processes stopped" -ForegroundColor Green
} else {
    Write-Host "[OK] Server not running" -ForegroundColor Green
}

# Clear Python cache
Write-Host "[2/4] Clearing Python cache..." -ForegroundColor Yellow
$cacheDirs = Get-ChildItem -Path . -Filter "__pycache__" -Recurse -Directory -ErrorAction SilentlyContinue
if ($cacheDirs) {
    $cacheDirs | Remove-Item -Recurse -Force -ErrorAction SilentlyContinue
}
$pycFiles = Get-ChildItem -Path . -Filter "*.pyc" -Recurse -File -ErrorAction SilentlyContinue
if ($pycFiles) {
    $pycFiles | Remove-Item -Force -ErrorAction SilentlyContinue
}
Write-Host "[OK] Cache cleared" -ForegroundColor Green

# Check port 8000
Write-Host "[3/4] Checking port 8000..." -ForegroundColor Yellow
try {
    $port = Get-NetTCPConnection -LocalPort 8000 -ErrorAction SilentlyContinue
    if ($port) {
        Write-Host "[WARN] Port 8000 is busy, freeing..." -ForegroundColor Yellow
        $processId = $port.OwningProcess
        $process = Get-Process -Id $processId -ErrorAction SilentlyContinue
        if ($process) {
            Stop-Process -Id $processId -Force -ErrorAction SilentlyContinue
            Start-Sleep -Seconds 1
        }
    }
    Write-Host "[OK] Port is free" -ForegroundColor Green
} catch {
    Write-Host "[OK] Port is free" -ForegroundColor Green
}

# Start server
Write-Host "[4/4] Starting server..." -ForegroundColor Yellow
Write-Host ""
Write-Host "Server is starting..." -ForegroundColor Green
Write-Host "Press Ctrl+C to stop" -ForegroundColor Cyan
Write-Host ""

python main.py
