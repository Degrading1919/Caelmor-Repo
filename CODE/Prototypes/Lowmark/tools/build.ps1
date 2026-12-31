# Build the shared world description and the host. Usage: tools/build.ps1 [-Out .work/bin]
param([string]$Out = '.work/bin')
$ErrorActionPreference = 'Stop'
Set-Location (Split-Path -Parent $PSScriptRoot)
# A stock .NET 8 SDK on PATH wins; the Unity-bundled SDK is only a fallback
# on this machine (no Unity code is compiled or loaded).
$stock = Get-Command dotnet -ErrorAction SilentlyContinue
$sdk = if ($stock -and (& $stock.Source --list-sdks 2>$null | Select-String '^8\.')) { Split-Path $stock.Source } else { 'C:/Program Files/Unity/Hub/Editor/6000.5.5f1/Editor/Data/DotNetSdk' }
$dotnet = Join-Path $sdk 'dotnet.exe'
if (!(Test-Path -LiteralPath $dotnet)) { throw 'Install a .NET 8 SDK or supply the existing Unity-bundled .NET 8 SDK.' }
New-Item -Path .work,.work/sys -ItemType Directory -Force | Out-Null
$env:DOTNET_ROOT = $sdk; $env:PATH = "$sdk;$env:PATH"; $env:DOTNET_CLI_HOME = (Resolve-Path .work).Path
py tools/validate.py
if ($LASTEXITCODE) { throw 'quest content failed its schema' }
py layout/build.py
if ($LASTEXITCODE) { throw 'layout failed' }
# Host.csproj links this shared implementation through a Unity-free build input.
$nodeSource = (Resolve-Path -LiteralPath '../../../DESIGNS/Networking & Persistence/ResourceNodeRuntimeSystem.cs').Path
$source = [IO.File]::ReadAllText($nodeSource)
$unityImport = 'using UnityEngine;'
if ([regex]::Matches($source, [regex]::Escape($unityImport)).Count -ne 1) { throw 'Check the resource-node compatibility import before building Lowmark.' }
$standalone = $source.Replace($unityImport, 'using Vector3 = System.Numerics.Vector3;')
$generated = Join-Path $env:DOTNET_CLI_HOME 'ResourceNodeRuntimeSystem.cs'
if (!(Test-Path -LiteralPath $generated) -or [IO.File]::ReadAllText($generated) -cne $standalone) {
    [IO.File]::WriteAllText($generated, $standalone)
}
& $dotnet build Host/Host.csproj -c Release -o $Out --nologo -v q
if ($LASTEXITCODE) { throw "Host build failed with exit code $LASTEXITCODE." }
