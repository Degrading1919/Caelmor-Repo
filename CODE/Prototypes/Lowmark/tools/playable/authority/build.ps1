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
if ($env:LAB_PROJECTION -eq '1') {
    $extra=$module.GetType('Resident').Methods | Where-Object Name -eq Extra
    $il=$extra.Body.GetILProcessor()
    $code=$extra.Body.Instructions
    $label=$code | Where-Object { $_.OpCode.Name -eq 'ldstr' -and $_.Operand -eq 'skills' }
    $after=($code | Where-Object { $_.OpCode.Name -eq 'ldstr' -and $_.Operand -eq 'bag' }).Previous
    $game=$module.GetType('Resident').Fields | Where-Object Name -eq Game
    if ($label.Previous.OpCode.Name -ne 'ldarg.1' -or $label.Next.Next.Operand.Name -ne 'skills' -or
        $after.Previous.Operand.Name -ne 'set_Item') {throw 'Recheck skill projection boundaries'}
    $ops=[Mono.Cecil.Cil.OpCodes]
    $before=$label.Previous
    foreach ($name in 'Skip','Remember') {
        $target=if($name -eq 'Skip'){$before}else{$after}
        $il.InsertBefore($target,$il.Create($ops::Ldarg_0))
        $il.InsertBefore($target,$il.Create($ops::Ldfld,$game))
        $il.InsertBefore($target,$il.Create($ops::Ldarg_1))
        if($name -eq 'Skip') {
            $il.InsertBefore($target,$il.Create($ops::Call,$label.Next.Operand))
            $il.InsertBefore($target,$il.Create($ops::Ldfld,$label.Next.Next.Operand))
            $il.InsertBefore($target,$il.Create($ops::Ldlen))
            $il.InsertBefore($target,$il.Create($ops::Conv_I4))
        }
        $method=$codec.MainModule.GetType('LowmarkExperiment.Codec').Methods | Where-Object Name -eq $name
        $il.InsertBefore($target,$il.Create($ops::Call,$module.ImportReference($method)))
        if($name -eq 'Skip') {$il.InsertBefore($target,$il.Create($ops::Brtrue,$after))}
    }
}
if ($env:LAB_NATIVE -eq '1') {
    $hostType=$module.GetType('Host')
    $socket=$hostType.NestedTypes | Where-Object Name -like '<Socket>*'
    $body=($socket.Methods | Where-Object Name -eq MoveNext).Body
    $il=$body.GetILProcessor()
    $ops=[Mono.Cecil.Cil.OpCodes]
    $codecType=$codec.MainModule.GetType('LowmarkExperiment.Codec')
    $accept=$body.Instructions | Where-Object { $_.Operand.Name -eq 'AcceptWebSocketAsync' }
    $accept.OpCode=$ops::Call
    $accept.Operand=$module.ImportReference(($codecType.Methods | Where-Object Name -eq Accept))
    $ctor=$body.Instructions | Where-Object { $_.OpCode.Name -eq 'newobj' -and $_.Operand.DeclaringType.Name -eq 'Link' }
    $target=$ctor.Next
    $il.InsertBefore($target,$il.Create($ops::Dup))
    $il.InsertBefore($target,$il.Create($ops::Ldarg_0))
    $il.InsertBefore($target,$il.Create($ops::Ldfld,($socket.Fields | Where-Object Name -eq ctx)))
    $il.InsertBefore($target,$il.Create($ops::Call,$module.ImportReference(($codecType.Methods | Where-Object Name -eq Register))))
    $body=($hostType.Methods | Where-Object Name -eq Frame).Body
    $il=$body.GetILProcessor()
    $load=$body.Instructions | Where-Object { $_.Operand.Name -eq 'Catalogue' -and $_.Next.Operand.Name -eq 'TryWrite' }
    $local=$load.Previous.Previous.Previous.Operand
    if ($local.VariableType.Name -ne 'Link') {throw 'Inspect session local'}
    $target=$load.Next
    $il.InsertBefore($target,$il.Create($ops::Ldloc,$local))
    $il.InsertBefore($target,$il.Create($ops::Call,$module.ImportReference(($codecType.Methods | Where-Object Name -eq Catalogue))))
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
