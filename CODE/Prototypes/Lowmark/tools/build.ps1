# Build the shared world description and the host. Usage: tools/build.ps1 [-Out .work/bin]
param([string]$Out = '.work/bin')
$ErrorActionPreference = 'Stop'
Set-Location (Split-Path -Parent $PSScriptRoot)
$sdk = 'C:/Program Files/Unity/Hub/Editor/6000.5.5f1/Editor/Data/DotNetSdk'
$env:DOTNET_ROOT = $sdk; $env:PATH = "$sdk;$env:PATH"; $env:DOTNET_CLI_HOME = (Resolve-Path .work).Path
py layout/build.py
if ($LASTEXITCODE) { throw 'layout failed' }
dotnet build Host/Host.csproj -c Release -o $Out --nologo -v q 2>&1 | Select-String -Pattern ' error |Build succeeded' | Select-Object -First 12
