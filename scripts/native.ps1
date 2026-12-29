$ErrorActionPreference = 'Stop'
& "$PSScriptRoot\setup.ps1"
Set-Location "$PSScriptRoot\.."
function Check-Exit {
    if ($LASTEXITCODE -ne 0) { throw "Command failed with exit code $LASTEXITCODE" }
}
node --version
Check-Exit
npm.cmd --version
Check-Exit
docker compose up -d --wait db
Check-Exit
Get-Content .env | ForEach-Object {
    if ($_ -match '^([A-Z_]+)=(.+)$') { Set-Item "Env:$($Matches[1])" $Matches[2] }
}
$env:DATABASE_URL = "postgresql+psycopg://agentproof:$($env:DB_PASSWORD)@127.0.0.1:55432/agentproof"
if (!(Test-Path .venv)) { py -3.11 -m venv .venv; Check-Exit }
$python = ".\.venv\Scripts\python.exe"
& $python -m pip install -r requirements.txt
Check-Exit
& $python -m playwright install chromium --only-shell
Check-Exit
& $python -m alembic upgrade head
Check-Exit
& $python -m backend.seed
Check-Exit
Push-Location frontend
try {
    npm.cmd ci
    Check-Exit
    npm.cmd run build
    Check-Exit
} finally { Pop-Location }
$env:TOKEN | Set-Clipboard
Write-Host 'Open http://127.0.0.1:8000 and paste the copied token.'
& $python -m uvicorn backend.main:app --port 8000
