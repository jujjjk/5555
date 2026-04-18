param()

$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$stateDir = Join-Path $projectRoot ".codex-local"
$pidFile = Join-Path $stateDir "tieba-proxy.pid"
$portFile = Join-Path $stateDir "tieba-proxy.port"

if (-not (Test-Path $stateDir)) {
    New-Item -ItemType Directory -Path $stateDir | Out-Null
}

function Remove-StateFiles {
    if (Test-Path $pidFile) {
        Remove-Item $pidFile -Force -ErrorAction SilentlyContinue
    }
    if (Test-Path $portFile) {
        Remove-Item $portFile -Force -ErrorAction SilentlyContinue
    }
}

function Get-RecordedProcess {
    if (-not (Test-Path $pidFile)) {
        return $null
    }

    $rawPidLine = Get-Content $pidFile -ErrorAction SilentlyContinue | Select-Object -First 1
    if (-not $rawPidLine) {
        return $null
    }

    $rawPid = $rawPidLine.Trim()
    if (-not $rawPid) {
        return $null
    }

    try {
        return Get-Process -Id ([int]$rawPid) -ErrorAction Stop
    } catch {
        return $null
    }
}

function Test-PortAvailable {
    param([int]$Port)

    $listener = $null
    try {
        $listener = [System.Net.Sockets.TcpListener]::new([System.Net.IPAddress]::Loopback, $Port)
        $listener.Start()
        return $true
    } catch {
        return $false
    } finally {
        if ($listener) {
            $listener.Stop()
        }
    }
}

function Get-PythonCommand {
    if (Get-Command py -ErrorAction SilentlyContinue) {
        return @{
            FilePath = "py"
            ArgumentList = @("-3")
        }
    }

    if (Get-Command python -ErrorAction SilentlyContinue) {
        return @{
            FilePath = "python"
            ArgumentList = @()
        }
    }

    throw "Python 3 was not found. Install Python 3 and try again."
}

$existingProcess = Get-RecordedProcess
if ($existingProcess) {
    $runningPort = [int](Get-Content $portFile | Select-Object -First 1)
    $runningUrl = "http://127.0.0.1:$runningPort/"
    Start-Process $runningUrl | Out-Null
    Write-Host "Proxy already running: $runningUrl"
    exit 0
}

Remove-StateFiles

$port = $null
foreach ($candidatePort in 5521..5530) {
    if (Test-PortAvailable -Port $candidatePort) {
        $port = $candidatePort
        break
    }
}

if (-not $port) {
    throw "No free port found between 5521 and 5530."
}

$python = Get-PythonCommand
$arguments = @()
$arguments += $python.ArgumentList
$arguments += @("tieba_proxy.py", "--port", $port)

$serverProcess = Start-Process `
    -FilePath $python.FilePath `
    -ArgumentList $arguments `
    -WorkingDirectory $projectRoot `
    -WindowStyle Minimized `
    -PassThru

Set-Content -Path $pidFile -Value $serverProcess.Id -Encoding ASCII
Set-Content -Path $portFile -Value $port -Encoding ASCII

$url = "http://127.0.0.1:$port/"
$started = $false

for ($i = 0; $i -lt 30; $i++) {
    Start-Sleep -Milliseconds 300

    if ($serverProcess.HasExited) {
        break
    }

    try {
        $response = Invoke-WebRequest -UseBasicParsing -Uri $url -TimeoutSec 3
        if ($response.StatusCode -eq 200) {
            $started = $true
            break
        }
    } catch {
    }
}

if (-not $started) {
    if ($serverProcess -and -not $serverProcess.HasExited) {
        Stop-Process -Id $serverProcess.Id -Force -ErrorAction SilentlyContinue
    }
    Remove-StateFiles
    throw "Tieba proxy failed to start."
}

Start-Process $url | Out-Null
Write-Host "Proxy started: $url"
Write-Host "Use stop-tieba-tool.bat to stop it."
