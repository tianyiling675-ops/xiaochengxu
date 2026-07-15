param(
    [switch]$Detached,
    [switch]$Lan
)

$ErrorActionPreference = "Stop"

$repoRoot = Resolve-Path (Join-Path $PSScriptRoot "..")
$apiDir = Join-Path $repoRoot "services\chart-api"
$bundledPython = Join-Path $repoRoot "vendor\vedic-calculator\venv\Scripts\python.exe"
$pidFile = Join-Path $apiDir "uvicorn.pid"
$hostAddress = if ($Lan) { "0.0.0.0" } else { "127.0.0.1" }
$healthUrl = "http://127.0.0.1:8000/api/v1/health"

if (Test-Path $bundledPython) {
    $python = $bundledPython
} else {
    $python = "python"
}

function Test-ChartApi {
    try {
        $response = Invoke-RestMethod -Uri $healthUrl -TimeoutSec 3
        return $response.ok -eq $true
    } catch {
        return $false
    }
}

function Get-PortOwnerPid {
    $line = netstat -ano | Select-String -Pattern '^\s*TCP\s+\S+:8000\s+\S+\s+LISTENING\s+(\d+)\s*$' | Select-Object -First 1
    if ($line -and $line.Line -match 'LISTENING\s+(\d+)\s*$') {
        return [int]$Matches[1]
    }
    return $null
}

if (Test-ChartApi) {
    Write-Host "Chart API is already running at http://127.0.0.1:8000"
    if ($Lan) {
        Write-Host "If phone debug still cannot connect, stop the current local-only API and restart with -Lan."
    }
    exit 0
}

Set-Location $apiDir

if ($Detached) {
    $psi = [System.Diagnostics.ProcessStartInfo]::new()
    $psi.FileName = $python
    $psi.Arguments = "-m uvicorn app.main:app --host $hostAddress --port 8000"
    $psi.WorkingDirectory = $apiDir
    $psi.UseShellExecute = $false
    $psi.CreateNoWindow = $true
    $process = [System.Diagnostics.Process]::Start($psi)
    Set-Content -LiteralPath $pidFile -Value $process.Id -Encoding ASCII
    Start-Sleep -Seconds 5
    if (-not (Test-ChartApi)) {
        throw "Chart API did not become healthy after starting PID $($process.Id)."
    }
    $ownerPid = Get-PortOwnerPid
    if ($ownerPid) {
        Set-Content -LiteralPath $pidFile -Value $ownerPid -Encoding ASCII
    }
    $displayPid = if ($ownerPid) { $ownerPid } else { $process.Id }
    Write-Host "Chart API started at http://${hostAddress}:8000 (PID $displayPid)"
    exit 0
}

& $python -m uvicorn app.main:app --host $hostAddress --port 8000
