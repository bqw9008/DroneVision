$ErrorActionPreference = "Stop"

$RepoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$PidFile = Join-Path $RepoRoot "system\runtime\system_processes.json"

function Stop-ServiceProcess {
    param(
        [string]$ServiceName,
        [pscustomobject]$ServiceInfo
    )

    $stopped = $false

    if ($null -ne $ServiceInfo -and $ServiceInfo.pid) {
        $process = Get-Process -Id $ServiceInfo.pid -ErrorAction SilentlyContinue
        if ($null -ne $process) {
            Stop-Process -Id $ServiceInfo.pid -Force
            Write-Host "Stopped $ServiceName by PID=$($ServiceInfo.pid)"
            $stopped = $true
        }
    }

    if (-not $stopped -and $null -ne $ServiceInfo -and $ServiceInfo.port) {
        $connection = Get-NetTCPConnection -LocalPort $ServiceInfo.port -State Listen -ErrorAction SilentlyContinue
        if ($null -ne $connection) {
            Stop-Process -Id $connection.OwningProcess -Force -ErrorAction SilentlyContinue
            Write-Host "Stopped $ServiceName by port=$($ServiceInfo.port)"
            $stopped = $true
        }
    }

    if (-not $stopped) {
        Write-Host "$ServiceName was not running."
    }
}

if (-not (Test-Path $PidFile)) {
    Write-Host "PID file not found. System may already be stopped."
    exit 0
}

$processInfo = Get-Content $PidFile -Raw | ConvertFrom-Json

Stop-ServiceProcess -ServiceName "frontend" -ServiceInfo $processInfo.frontend
Stop-ServiceProcess -ServiceName "backend" -ServiceInfo $processInfo.backend

Remove-Item $PidFile -Force
Write-Host "DroneVision system stopped."
