$ErrorActionPreference = "Stop"
Set-Location "$PSScriptRoot\.."

$python = "$PWD\.venv-gemini\Scripts\python.exe"

if (!(Get-NetTCPConnection -LocalPort 9100 -State Listen -ErrorAction SilentlyContinue)) {
    Start-Process -FilePath $python -ArgumentList "-m uvicorn sdk.example:app --host 0.0.0.0 --port 9100"
}

if (!(Get-NetTCPConnection -LocalPort 9101 -State Listen -ErrorAction SilentlyContinue)) {
    Start-Process -FilePath $python -ArgumentList "-m uvicorn sdk.gemini_agent:app --host 0.0.0.0 --port 9101"
}

docker compose up -d --wait

if ($LASTEXITCODE -ne 0) {
    throw "Docker startup failed."
}

Start-Process "http://127.0.0.1:8000/"

Write-Host "AgentProof started. Check both agent server windows." -ForegroundColor Green
Write-Host "Dashboard: http://127.0.0.1:8000/"
Write-Host "Demo Shop: http://127.0.0.1:8000/shop/"
