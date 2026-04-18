$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$stateDir = Join-Path $projectRoot ".codex-local"
$pidFile = Join-Path $stateDir "nnudy-proxy.pid"
$portFile = Join-Path $stateDir "nnudy-proxy.port"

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
    Write-Host "No recorded NNUDY proxy process was found."
    exit 0
}

$rawPid = (Get-Content $pidFile -ErrorAction SilentlyContinue | Select-Object -First 1).Trim()

if (-not $rawPid) {
    Remove-StateFiles
    Write-Host "No recorded NNUDY proxy process was found."
    exit 0
}

try {
    $process = Get-Process -Id ([int]$rawPid) -ErrorAction Stop
    Stop-Process -Id $process.Id -Force -ErrorAction Stop
    Write-Host "NNUDY proxy stopped."
} catch {
    Write-Host "NNUDY proxy process was not running."
} finally {
    Remove-StateFiles
}
