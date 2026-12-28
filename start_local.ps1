# PowerShell script to launch all local backend microservices on Windows (.venv)
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$Python = Join-Path $Root ".venv\Scripts\python.exe"

if (-not (Test-Path $Python)) {
    Write-Host "Virtual environment .venv not found. Create it first with: python -m venv .venv" -ForegroundColor Red
    exit 1
}

Start-Process -NoNewWindow -FilePath $Python -ArgumentList "-m uvicorn main:app --host 127.0.0.1 --port 8001" -WorkingDirectory (Join-Path $Root "services\auth_service")
Start-Process -NoNewWindow -FilePath $Python -ArgumentList "-m uvicorn main:app --host 127.0.0.1 --port 8002" -WorkingDirectory (Join-Path $Root "services\module1_multimodal")
Start-Process -NoNewWindow -FilePath $Python -ArgumentList "-m uvicorn main:app --host 127.0.0.1 --port 8003" -WorkingDirectory (Join-Path $Root "services\module2_transformers")
Start-Process -NoNewWindow -FilePath $Python -ArgumentList "-m uvicorn main:app --host 127.0.0.1 --port 8004" -WorkingDirectory (Join-Path $Root "services\module3_rag")
Start-Process -NoNewWindow -FilePath $Python -ArgumentList "-m uvicorn main:app --host 127.0.0.1 --port 8005" -WorkingDirectory (Join-Path $Root "services\module4_offline")
Start-Process -NoNewWindow -FilePath $Python -ArgumentList "-m uvicorn main:app --host 127.0.0.1 --port 8000" -WorkingDirectory (Join-Path $Root "gateway")

Write-Host "Started Auth (8001), Module 1 (8002), Module 2 (8003), Module 3 (8004), Module 4 (8005), and Gateway (8000)." -ForegroundColor Green
