param(
    [switch]$Install
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$Runtime = Join-Path $Root "runtime"
New-Item -ItemType Directory -Force -Path $Runtime | Out-Null

if (-not (Test-Path (Join-Path $Root ".env"))) {
    Copy-Item (Join-Path $Root ".env.example") (Join-Path $Root ".env")
    Write-Host "Created .env from .env.example. TraceRAG starts in zero-key local mode."
}

if ($Install) {
    python -m pip install -r (Join-Path $Root "backend\requirements.txt")
    Push-Location (Join-Path $Root "frontend")
    cmd.exe /c npm ci
    Pop-Location
}

$Frontend = Join-Path $Root "frontend"
$RequiredFrontendFiles = @(
    "node_modules\react-scripts\scripts\start.js",
    "node_modules\webpack\lib\worker\WorkerFarm.js",
    "node_modules\babel-loader\lib\index.js",
    "node_modules\webpack-dev-server\client\index.js",
    "node_modules\html-webpack-plugin\lib\loader.js"
)
$MissingFrontendFiles = $RequiredFrontendFiles | Where-Object {
    -not (Test-Path (Join-Path $Frontend $_))
}
if ($MissingFrontendFiles) {
    Write-Host "Frontend dependencies are incomplete. Repairing frontend/node_modules with npm ci ..."
    Push-Location $Frontend
    cmd.exe /c npm ci
    Pop-Location
}

function Assert-PortFree([int]$Port, [string]$Name) {
    $Existing = Get-NetTCPConnection -State Listen -LocalPort $Port -ErrorAction SilentlyContinue
    if ($Existing) {
        $Owners = ($Existing | Select-Object -ExpandProperty OwningProcess -Unique) -join ", "
        throw "$Name port $Port is already in use by process ID $Owners. Stop that process or free port $Port before starting TraceRAG."
    }
}

Assert-PortFree 8000 "Backend"
Assert-PortFree 3000 "Frontend"

$Docker = Get-Command docker -ErrorAction SilentlyContinue
if ($Docker) {
    Write-Host "Starting MongoDB container ..."
    docker compose up -d mongodb
} else {
    Write-Host "Docker was not found. Continuing with the built-in local knowledge base."
}

Write-Host "Starting TraceRAG backend at http://localhost:8000 ..."
$BackendProcess = Start-Process -FilePath "python.exe" -WorkingDirectory (Join-Path $Root "backend") -ArgumentList @(
    "-m", "uvicorn", "app.main:app", "--reload", "--host", "0.0.0.0", "--port", "8000"
) -WindowStyle Normal -PassThru -RedirectStandardOutput (Join-Path $Runtime "backend.log") -RedirectStandardError (Join-Path $Runtime "backend-error.log")
Write-Host "Backend process started (PID $($BackendProcess.Id))."

Write-Host "Starting TraceRAG frontend at http://localhost:3000 ..."
$FrontendProcess = Start-Process -FilePath "cmd.exe" -WorkingDirectory (Join-Path $Root "frontend") -ArgumentList @(
    "/c", "npm start"
) -WindowStyle Normal -PassThru -RedirectStandardOutput (Join-Path $Runtime "frontend.log") -RedirectStandardError (Join-Path $Runtime "frontend-error.log")
Write-Host "Frontend process started (PID $($FrontendProcess.Id))."

function Wait-ForPort([int]$Port, [string]$Name) {
    for ($Attempt = 1; $Attempt -le 30; $Attempt++) {
        try {
            if (Test-NetConnection -ComputerName "127.0.0.1" -Port $Port -InformationLevel Quiet) {
                Write-Host "$Name is ready on http://localhost:$Port"
                return $true
            }
        } catch {
        }
        Start-Sleep -Seconds 1
    }
    Write-Warning "$Name did not open port $Port. Check the new terminal for the startup error."
    return $false
}

function Show-StartupLogs {
    Write-Host "`nRecent startup output:"
    foreach ($Log in @("backend.log", "backend-error.log", "frontend.log", "frontend-error.log")) {
        $Path = Join-Path $Runtime $Log
        if (Test-Path $Path) {
            Write-Host "--- $Log ---"
            Get-Content $Path -Tail 12 -ErrorAction SilentlyContinue
        }
    }
}

$BackendReady = Wait-ForPort 8000 "Backend"
$FrontendReady = Wait-ForPort 3000 "Frontend"
if ($FrontendReady) {
    Write-Host "Open http://localhost:3000 in your browser. No OpenAI key is required."
} elseif (-not $BackendReady) {
    Write-Warning "Neither service is reachable. Run the script from a normal PowerShell window and keep the two terminals open."
    Show-StartupLogs
}
