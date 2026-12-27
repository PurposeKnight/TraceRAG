param(
    [switch]$Install
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path

if (-not (Test-Path (Join-Path $Root ".env"))) {
    Copy-Item (Join-Path $Root ".env.example") (Join-Path $Root ".env")
    Write-Host "Created .env from .env.example. Add OPENAI_API_KEY before using chat."
}

if ($Install) {
    python -m pip install -r (Join-Path $Root "backend\requirements.txt")
    Push-Location (Join-Path $Root "frontend")
    cmd.exe /c npm ci
    Pop-Location
}

$Docker = Get-Command docker -ErrorAction SilentlyContinue
if ($Docker) {
    Write-Host "Starting MongoDB container ..."
    docker compose up -d mongodb
} else {
    Write-Warning "Docker was not found. The API will start, but chat retrieval needs MongoDB."
}

Write-Host "Starting TraceRAG backend at http://localhost:8000 ..."
Start-Process powershell -ArgumentList @(
    "-NoExit", "-Command",
    "Set-Location '$Root\backend'; python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"
)

Write-Host "Starting TraceRAG frontend at http://localhost:3000 ..."
Start-Process powershell -ArgumentList @(
    "-NoExit", "-Command",
    "Set-Location '$Root\frontend'; npm start"
)

Write-Host "Open http://localhost:3000"
