# Bench-only IL instrumentation. Both input assemblies remain intact.
param([string]$Sdk='C:/Program Files/Unity/Hub/Editor/6000.5.5f1/Editor/Data/DotNetSdk',
      [string]$Cecil='C:/Program Files/Unity/Hub/Editor/6000.5.5f1/Editor/Data/Tools/BuildPipeline/Compilation/ApiUpdater/Mono.Cecil.dll')
$ErrorActionPreference='Stop'
Set-Location (Join-Path $PSScriptRoot '../../..')
$env:DOTNET_CLI_HOME=(Resolve-Path .work).Path
$dest=Join-Path $env:DOTNET_CLI_HOME 'field-host'
& "$Sdk/dotnet.exe" build "$PSScriptRoot/Views.fsproj" -c Release -o $dest --nologo
if ($LASTEXITCODE) {throw 'Codec build failed'}
Add-Type -Path $Cecil
$assembly=[Mono.Cecil.AssemblyDefinition]::ReadAssembly((Resolve-Path .work/bin/LowmarkHost.dll).Path)
$codec=[Mono.Cecil.AssemblyDefinition]::ReadAssembly("$dest/Views.dll")
$module=$assembly.MainModule
$frame=$module.GetType('Link').Methods | Where-Object Name -eq 'Frame'
$processor=$frame.Body.GetILProcessor()
foreach ($pair in @(@('Serialize','Prepare'),@('SerializeToUtf8Bytes','Emit'))) {
    $calls=@($frame.Body.Instructions | Where-Object {
        $_.OpCode.Name -eq 'call' -and $_.Operand.Name -eq $pair[0] -and $_.Operand.DeclaringType.FullName -eq 'System.Text.Json.JsonSerializer'
    })
    if ($calls.Count -ne 1) {throw "Unexpected call count for $($pair[0])"}
    $method=$codec.MainModule.GetType('LowmarkExperiment.Codec').Methods | Where-Object Name -eq $pair[1]
    $processor.InsertBefore($calls[0],$processor.Create([Mono.Cecil.Cil.OpCodes]::Ldarg_0))
    $calls[0].Operand=$module.ImportReference($method)
}
$assembly.Write("$dest/LowmarkHost.dll")
$assembly.Dispose()
$codec.Dispose()
Copy-Item .work/bin/LowmarkHost.runtimeconfig.json $dest
$deps=Get-Content .work/bin/LowmarkHost.deps.json -Raw | ConvertFrom-Json -AsHashtable
$files=$deps.targets[$deps.runtimeTarget.name]['LowmarkHost/1.0.0'].runtime
$files['Views.dll']=@{}
$files['FSharp.Core.dll']=@{}
$deps | ConvertTo-Json -Depth 15 | Set-Content "$dest/LowmarkHost.deps.json" -Encoding utf8
