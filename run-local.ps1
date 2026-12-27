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

function Find-FreePort([int]$PreferredPort) {
    for ($Port = $PreferredPort; $Port -le ($PreferredPort + 20); $Port++) {
        $Existing = Get-NetTCPConnection -State Listen -LocalPort $Port -ErrorAction SilentlyContinue
        if (-not $Existing) {
            return $Port
        }
    }
    throw "No free port found between $PreferredPort and $($PreferredPort + 20)."
}

$BackendPort = Find-FreePort 8000
if ($BackendPort -ne 8000) {
    Write-Warning "Port 8000 is already in use. TraceRAG backend will use port $BackendPort instead."
}
$FrontendPort = Find-FreePort 3000
if ($FrontendPort -ne 3000) {
    Write-Warning "Port 3000 is already in use. TraceRAG frontend will use port $FrontendPort instead."
}

$FrontendEnv = Join-Path $Frontend ".env.local"
"REACT_APP_API_URL=http://localhost:$BackendPort" | Set-Content -Path $FrontendEnv -Encoding ASCII

Write-Host "Building the frontend ..."
Push-Location $Frontend
cmd.exe /c npm run build
if ($LASTEXITCODE -ne 0) {
    Pop-Location
    throw "Frontend build failed. See the npm output above."
}
Pop-Location

$Docker = Get-Command docker -ErrorAction SilentlyContinue
if ($Docker) {
    Write-Host "Starting MongoDB container ..."
    docker compose up -d mongodb
} else {
    Write-Host "Docker was not found. Continuing with the built-in local knowledge base."
}

Write-Host "Starting TraceRAG backend at http://localhost:$BackendPort ..."
$BackendProcess = Start-Process -FilePath "python.exe" -WorkingDirectory (Join-Path $Root "backend") -ArgumentList @(
    "-m", "uvicorn", "app.main:app", "--reload", "--host", "0.0.0.0", "--port", "$BackendPort"
) -WindowStyle Normal -PassThru -RedirectStandardOutput (Join-Path $Runtime "backend.log") -RedirectStandardError (Join-Path $Runtime "backend-error.log")
Write-Host "Backend process started (PID $($BackendProcess.Id))."

Write-Host "Starting TraceRAG frontend at http://localhost:$FrontendPort ..."
$FrontendProcess = Start-Process -FilePath "python.exe" -WorkingDirectory $Frontend -ArgumentList @(
    "-m", "http.server", "$FrontendPort", "--bind", "127.0.0.1", "--directory", "build"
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

$BackendReady = Wait-ForPort $BackendPort "Backend"
$FrontendReady = Wait-ForPort $FrontendPort "Frontend"
if ($FrontendReady) {
    Write-Host "Open http://localhost:$FrontendPort in your browser. No OpenAI key is required."
    Write-Host "API: http://localhost:$BackendPort/docs"
} elseif (-not $BackendReady) {
    Write-Warning "Neither service is reachable. Run the script from a normal PowerShell window and keep the two terminals open."
    Show-StartupLogs
}
