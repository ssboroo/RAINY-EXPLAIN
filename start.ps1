param([switch]$AI, [switch]$Dub, [switch]$Lite)
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
if (-not (Test-Path -LiteralPath .env)) {
    $bytes = New-Object byte[] 32
    $rng = [System.Security.Cryptography.RandomNumberGenerator]::Create()
    try { $rng.GetBytes($bytes) } finally { $rng.Dispose() }
    $token = [Convert]::ToBase64String($bytes)
    Set-Content -LiteralPath .env -Encoding ASCII -Value "TEACHER_KEY=$token"
}
$composeFiles = @('-f', 'compose.yaml')
if ($AI) { $composeFiles += @('-f', 'compose.ai.yaml') }
if ($Dub -and $Lite) { throw "Choose Dub or Lite." }
if (-not $Lite) { $composeFiles += @('-f', 'compose.dub.yaml') }
docker compose @composeFiles up --build --wait -d classroom
if ($LASTEXITCODE -ne 0) { throw 'Check Docker Desktop and docker compose logs.' }
Write-Host 'Your private administrator key is in .env (TEACHER_KEY).'
Start-Process 'http://127.0.0.1:8000/'
