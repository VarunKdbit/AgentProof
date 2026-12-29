Set-Location "$PSScriptRoot\.."
docker compose exec -T app python scripts/check.py
if ($LASTEXITCODE) { throw 'Tests failed' }
