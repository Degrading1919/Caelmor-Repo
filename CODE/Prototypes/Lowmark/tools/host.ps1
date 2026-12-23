# Run the host. Usage: tools/host.ps1 [-Run local|test|bench] [proof|coop N|churn N|spread N|graph]
param([string]$Run = 'local', [Parameter(ValueFromRemainingArguments)][string[]]$Rest)
Set-Location (Split-Path -Parent $PSScriptRoot)
$sdk = 'C:/Program Files/Unity/Hub/Editor/6000.5.5f1/Editor/Data/DotNetSdk'
$env:DOTNET_ROOT = $sdk; $env:PATH = "$sdk;$env:PATH"; $env:TRIAL_RUN = $Run
$bin = if ($env:LOWMARK_BIN) { $env:LOWMARK_BIN } else { '.work/bin' }
& "$sdk/dotnet.exe" "$bin/LowmarkHost.dll" @Rest
exit $LASTEXITCODE
