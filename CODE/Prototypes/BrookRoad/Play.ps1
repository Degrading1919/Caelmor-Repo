# Run from the existing checkout. All generated files stay inside BrookRoad/.work.
$ErrorActionPreference = 'Stop'
Push-Location $PSScriptRoot
try {
    New-Item -ItemType Directory -Path .work -Force | Out-Null
    $env:TEMP = (Resolve-Path .work).Path
    $env:TMP = $env:TEMP
    $env:DOTNET_CLI_HOME = $env:TEMP
    $env:DOTNET_CLI_TELEMETRY_OPTOUT = '1'
    $env:npm_config_cache = Join-Path $env:TEMP npm
    $env:TRIAL_RUN = 'local'
    $bundled = 'C:/Program Files/Unity/Hub/Editor/6000.5.5f1/Editor/Data/DotNetSdk'
    if (Test-Path "$bundled/sdk/8.0.318") {
        $env:DOTNET_ROOT = $bundled
        $env:PATH = "$bundled;$env:PATH"
    }
    if (-not (Test-Path node_modules/three/build/three.module.js)) {
        npm.cmd ci --ignore-scripts --no-audit --no-fund
        if ($LASTEXITCODE) { throw 'Dependency setup failed' }
    }
    py prepare.py
    if ($LASTEXITCODE) { throw 'Study bindings failed' }
    dotnet build -c Release
    if ($LASTEXITCODE) { throw 'Build failed' }
    Write-Host 'Open http://127.0.0.1:4206/ in a WebGL 2 browser. Ctrl+C stops the server.'
    dotnet bin/Release/net8.0/BrookRoad.dll
    if ($LASTEXITCODE) { throw 'Host stopped unexpectedly' }
} finally {
    Pop-Location
}
