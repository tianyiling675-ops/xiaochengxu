$ErrorActionPreference = "Stop"

$repoRoot = Resolve-Path (Join-Path $PSScriptRoot "..")
$apiDir = Join-Path $repoRoot "services\chart-api"
$pidFile = Join-Path $apiDir "uvicorn.pid"
$healthUrl = "http://127.0.0.1:8000/api/v1/health"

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

$processIds = @()

if (Test-Path $pidFile) {
    $pidValue = (Get-Content -LiteralPath $pidFile -Raw).Trim()
    if ($pidValue) {
        $processIds += [int]$pidValue
    } else {
        Write-Host "uvicorn.pid is empty."
    }
} else {
    Write-Host "No uvicorn.pid file found."
}

$portOwnerPid = Get-PortOwnerPid
if ((Test-ChartApi) -and $portOwnerPid) {
    $processIds += $portOwnerPid
}

$stoppedAny = $false
foreach ($processId in ($processIds | Select-Object -Unique)) {
    $process = Get-Process -Id $processId -ErrorAction SilentlyContinue
    if ($process) {
        try {
            Stop-Process -Id $process.Id -ErrorAction Stop
            Write-Host "Stopped Chart API PID $($process.Id)."
            $stoppedAny = $true
        } catch {
            Write-Host "Chart API PID $($process.Id) already stopped."
        }
    } else {
        Write-Host "Chart API PID $processId is not running."
    }
}

if (-not $stoppedAny) {
    Write-Host "No running Chart API process found."
}

if (Test-Path $pidFile) {
    Remove-Item -LiteralPath $pidFile -Force
}
