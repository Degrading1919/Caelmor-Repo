# Build the shared world description and the host. Usage: tools/build.ps1 [-Out .work/bin]
param([string]$Out = '.work/bin')
$ErrorActionPreference = 'Stop'
Set-Location (Split-Path -Parent $PSScriptRoot)
# A stock .NET 8 SDK on PATH wins; the Unity-bundled SDK is only a fallback
# on this machine (no Unity code is compiled or loaded).
$stock = Get-Command dotnet -ErrorAction SilentlyContinue
$sdk = if ($stock -and (& $stock.Source --list-sdks 2>$null | Select-String '^8\.')) { Split-Path $stock.Source } else { 'C:/Program Files/Unity/Hub/Editor/6000.5.5f1/Editor/Data/DotNetSdk' }
$env:DOTNET_ROOT = $sdk; $env:PATH = "$sdk;$env:PATH"; $env:DOTNET_CLI_HOME = (Resolve-Path .work).Path
py tools/validate.py
if ($LASTEXITCODE) { throw 'quest content failed its schema' }
py layout/build.py
if ($LASTEXITCODE) { throw 'layout failed' }
dotnet build Host/Host.csproj -c Release -o $Out --nologo -v q 2>&1 | Select-String -Pattern ' error |Build succeeded' | Select-Object -First 12
