# Run the host. Usage: tools/host.ps1 [-Run local|test|bench] [proof|coop N|churn N|spread N|graph]
param([string]$Run = 'local', [Parameter(ValueFromRemainingArguments)][string[]]$Rest)
Set-Location (Split-Path -Parent $PSScriptRoot)
$stock = Get-Command dotnet -ErrorAction SilentlyContinue
$runtime = if ($stock) { & $stock.Source --list-runtimes 2>$null }
$sdk = if (($runtime -match '^Microsoft\.NETCore\.App 8\.') -and ($runtime -match '^Microsoft\.AspNetCore\.App 8\.')) {
    Split-Path $stock.Source
} else { 'C:/Program Files/Unity/Hub/Editor/6000.5.5f1/Editor/Data/DotNetSdk' }
$dotnet = Join-Path $sdk 'dotnet.exe'
if (!(Test-Path -LiteralPath $dotnet)) { throw 'A .NET 8 runtime with ASP.NET Core 8 is required.' }
$env:DOTNET_ROOT = $sdk; $env:PATH = "$sdk;$env:PATH"; $env:TRIAL_RUN = $Run
$bin = if ($env:LOWMARK_BIN) { $env:LOWMARK_BIN } else { '.work/bin' }
& $dotnet "$bin/LowmarkHost.dll" @Rest
exit $LASTEXITCODE
