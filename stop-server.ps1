$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$stateDir = Join-Path $projectRoot ".codex-local"
$pidFile = Join-Path $stateDir "http-server.pid"
$portFile = Join-Path $stateDir "http-server.port"

function Remove-StateFiles {
    if (Test-Path $pidFile) {
        Remove-Item $pidFile -Force -ErrorAction SilentlyContinue
    }
    if (Test-Path $portFile) {
        Remove-Item $portFile -Force -ErrorAction SilentlyContinue
    }
}

if (-not (Test-Path $pidFile)) {
    Remove-StateFiles
    Write-Host "No recorded server process was found."
    exit 0
}

$rawPid = (Get-Content $pidFile -ErrorAction SilentlyContinue | Select-Object -First 1).Trim()

if (-not $rawPid) {
    Remove-StateFiles
    Write-Host "No recorded server process was found."
    exit 0
}

try {
    $process = Get-Process -Id ([int]$rawPid) -ErrorAction Stop
    Stop-Process -Id $process.Id -Force -ErrorAction Stop
    Write-Host "Server stopped."
} catch {
    Write-Host "Server process was not running."
} finally {
    Remove-StateFiles
}
