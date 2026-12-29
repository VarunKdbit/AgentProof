Set-Location "$PSScriptRoot\.."
docker compose exec -T app python -m backend.seed
