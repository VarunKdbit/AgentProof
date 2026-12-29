$ErrorActionPreference = 'Stop'
& "$PSScriptRoot\setup.ps1"
Set-Location "$PSScriptRoot\.."
docker compose up --build -d --wait
if ($LASTEXITCODE) { throw 'Check docker compose logs app db' }
(Get-Content .env | Where-Object { $_ -like 'TOKEN=*' }).Substring(6) | Set-Clipboard
Write-Host 'Token copied. Paste into the login field. Clear clipboard after login.'
Start-Process 'http://127.0.0.1:8000/'
