param(
    [string]$CondaEnv = "mmyolo_env",
    [int]$BackendPort = 8000,
    [int]$FrontendPort = 5173
)

$ErrorActionPreference = "Stop"

$RepoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$SystemRoot = Join-Path $RepoRoot "system"
$RuntimeRoot = Join-Path $SystemRoot "runtime"
$LogRoot = Join-Path $RuntimeRoot "logs"
$PidFile = Join-Path $RuntimeRoot "system_processes.json"

New-Item -ItemType Directory -Force -Path $RuntimeRoot | Out-Null
New-Item -ItemType Directory -Force -Path $LogRoot | Out-Null

function Get-CondaPythonPath {
    param([string]$EnvName)

    $null = Get-Command conda -ErrorAction Stop
    $envInfoRaw = & conda env list --json
    if ($LASTEXITCODE -ne 0) {
        throw "Failed to query Conda environments."
    }

    $envInfo = $envInfoRaw | ConvertFrom-Json
    $envPath = $envInfo.envs | Where-Object {
        (Split-Path $_ -Leaf) -eq $EnvName
    } | Select-Object -First 1

    if (-not $envPath) {
        throw "Conda env '$EnvName' was not found."
    }

    $pythonPath = Join-Path $envPath "python.exe"
    if (-not (Test-Path $pythonPath)) {
        throw "Python executable was not found for Conda env '$EnvName': $pythonPath"
    }

    return $pythonPath
}

function Test-PortListening {
    param([int]$Port)

    $connection = Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue
    return $null -ne $connection
}

function Wait-HttpReady {
    param(
        [string]$Url,
        [int]$TimeoutSeconds = 30
    )

    $deadline = (Get-Date).AddSeconds($TimeoutSeconds)
    while ((Get-Date) -lt $deadline) {
        try {
            $response = Invoke-WebRequest -Uri $Url -UseBasicParsing -TimeoutSec 3
            if ($response.StatusCode -ge 200 -and $response.StatusCode -lt 500) {
                return $true
            }
        } catch {
        }
        Start-Sleep -Seconds 1
    }

    return $false
}

function Stop-StartedProcess {
    param([System.Diagnostics.Process]$Process)

    if ($null -eq $Process) {
        return
    }

    try {
        if (-not $Process.HasExited) {
            Stop-Process -Id $Process.Id -Force -ErrorAction SilentlyContinue
        }
    } catch {
    }
}

if (Test-Path $PidFile) {
    $existing = Get-Content $PidFile -Raw | ConvertFrom-Json
    $runningPids = @()
    foreach ($serviceName in @("backend", "frontend")) {
        $service = $existing.$serviceName
        if ($null -ne $service -and $service.pid) {
            $process = Get-Process -Id $service.pid -ErrorAction SilentlyContinue
            if ($null -ne $process) {
                $runningPids += "$serviceName=$($service.pid)"
            }
        }
    }

    if ($runningPids.Count -gt 0) {
        throw "System may already be running: $($runningPids -join ', '). Run stop_system.bat first."
    }

    Remove-Item $PidFile -Force
}

if (Test-PortListening -Port $BackendPort) {
    throw "Port $BackendPort is already in use. Backend cannot start."
}

if (Test-PortListening -Port $FrontendPort) {
    throw "Port $FrontendPort is already in use. Frontend cannot start."
}

$backendRoot = Join-Path $SystemRoot "backend"
$frontendRoot = Join-Path $SystemRoot "frontend"
$viteEntry = Join-Path $frontendRoot "node_modules\vite\bin\vite.js"

if (-not (Test-Path $viteEntry)) {
    throw "Frontend dependencies were not found. Run npm install in system\frontend first."
}

$backendPython = Get-CondaPythonPath -EnvName $CondaEnv
$nodePath = (Get-Command node -ErrorAction Stop).Source
$timestamp = Get-Date -Format "yyyyMMdd_HHmmss"

$backendOutLog = Join-Path $LogRoot "backend_$timestamp.out.log"
$backendErrLog = Join-Path $LogRoot "backend_$timestamp.err.log"
$frontendOutLog = Join-Path $LogRoot "frontend_$timestamp.out.log"
$frontendErrLog = Join-Path $LogRoot "frontend_$timestamp.err.log"

$backendProcess = $null
$frontendProcess = $null

try {
    $backendArgs = @(
        "-m",
        "uvicorn",
        "app.main:app",
        "--app-dir",
        $backendRoot,
        "--host",
        "127.0.0.1",
        "--port",
        $BackendPort.ToString()
    )

    $backendProcess = Start-Process `
        -FilePath $backendPython `
        -ArgumentList $backendArgs `
        -WorkingDirectory $backendRoot `
        -RedirectStandardOutput $backendOutLog `
        -RedirectStandardError $backendErrLog `
        -PassThru `
        -WindowStyle Hidden

    $frontendArgs = @(
        $viteEntry,
        "--host",
        "127.0.0.1",
        "--port",
        $FrontendPort.ToString(),
        "--strictPort"
    )

    $frontendProcess = Start-Process `
        -FilePath $nodePath `
        -ArgumentList $frontendArgs `
        -WorkingDirectory $frontendRoot `
        -RedirectStandardOutput $frontendOutLog `
        -RedirectStandardError $frontendErrLog `
        -PassThru `
        -WindowStyle Hidden

    if (-not (Wait-HttpReady -Url "http://127.0.0.1:$BackendPort/api/health" -TimeoutSeconds 30)) {
        throw "Backend did not become ready in time. Check log: $backendErrLog"
    }

    if (-not (Wait-HttpReady -Url "http://127.0.0.1:$FrontendPort" -TimeoutSeconds 30)) {
        throw "Frontend did not become ready in time. Check log: $frontendErrLog"
    }

    $processInfo = @{
        started_at = (Get-Date).ToString("s")
        backend = @{
            pid = $backendProcess.Id
            port = $BackendPort
            url = "http://127.0.0.1:$BackendPort"
            stdout_log = $backendOutLog
            stderr_log = $backendErrLog
        }
        frontend = @{
            pid = $frontendProcess.Id
            port = $FrontendPort
            url = "http://127.0.0.1:$FrontendPort"
            stdout_log = $frontendOutLog
            stderr_log = $frontendErrLog
        }
    }

    $processInfo | ConvertTo-Json -Depth 4 | Set-Content -Path $PidFile -Encoding UTF8

    Write-Host "DroneVision system started."
    Write-Host "Frontend: http://127.0.0.1:$FrontendPort"
    Write-Host "Backend:  http://127.0.0.1:$BackendPort"
    Write-Host "PID file: $PidFile"
} catch {
    Stop-StartedProcess -Process $frontendProcess
    Stop-StartedProcess -Process $backendProcess
    throw
}
