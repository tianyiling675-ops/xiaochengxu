$ErrorActionPreference = "Stop"

$repoRoot = Resolve-Path (Join-Path $PSScriptRoot "..")
$apiConfig = Join-Path $repoRoot "apps\wechat-miniapp\config\api.ts"

if (-not (Test-Path $apiConfig)) {
    throw "Missing miniapp API config: $apiConfig"
}

$content = Get-Content -Raw -Encoding UTF8 $apiConfig

if ($content -match 'ACTIVE_API_ENV:\s*ApiEnvironment\s*=\s*"(devtools|device)"') {
    throw "Miniapp ACTIVE_API_ENV is still '$($Matches[1])'. Set it to 'production' before upload/release."
}

if ($content -match 'ACTIVE_API_TRANSPORT:\s*ApiTransport\s*=\s*"cloud-container"') {
    if ($content -notmatch 'CLOUD_ENV_ID\s*=\s*"cloud1-d1gy4lawxfafffe9a"') {
        throw "Cloud container mode is enabled, but CLOUD_ENV_ID is not cloud1-d1gy4lawxfafffe9a."
    }
    if ($content -notmatch 'CLOUD_CONTAINER_SERVICE\s*=\s*"vedic-chart-api"') {
        throw "Cloud container mode is enabled, but CLOUD_CONTAINER_SERVICE is not vedic-chart-api."
    }
    Write-Host "release readiness check passed (cloud-container)"
    exit 0
}

if ($content -match 'https://api\.example\.com') {
    throw "Production API URL still uses api.example.com. Replace it with your real HTTPS API domain."
}

if ($content -notmatch 'https://') {
    throw "Production API URL must use HTTPS for WeChat release."
}

Write-Host "release readiness check passed"
