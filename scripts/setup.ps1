$ErrorActionPreference = 'Stop'
Set-Location "$PSScriptRoot\.."
if (!(Test-Path .env)) {
    function New-LocalSecret {
        $bytes = New-Object byte[] 32
        $rng = [Security.Cryptography.RandomNumberGenerator]::Create()
        $rng.GetBytes($bytes)
        $rng.Dispose()
        return [BitConverter]::ToString($bytes).Replace('-', '')
    }
    @("DB_PASSWORD=$(New-LocalSecret)", "TOKEN=$(New-LocalSecret)") | Set-Content .env -Encoding ASCII
}
New-Item -ItemType Directory -Force storage | Out-Null
docker compose config --quiet
if ($LASTEXITCODE) { throw 'Check Docker Compose and .env' }
