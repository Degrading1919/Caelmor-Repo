# Invoke from the study folder. Only the disposable Unity project receives prefab writes.
param([string]$Editor='C:/Program Files/Unity/Hub/Editor/6000.5.5f1/Editor/Unity.exe')
$ErrorActionPreference='Stop'
$here=(Resolve-Path -LiteralPath $PSScriptRoot).Path
$source=(Resolve-Path -LiteralPath "$here/../../../UNITY").Path
$work=Join-Path $here ('.work/Import-'+[guid]::NewGuid().ToString('N'))
$project=Join-Path $work 'Unity'
New-Item -ItemType Directory -Path "$project/Assets" | Out-Null
Copy-Item -LiteralPath "$source/ProjectSettings","$source/Packages" -Destination $project -Recurse
Copy-Item -LiteralPath "$source/Assets/_Project" -Destination "$project/Assets" -Recurse
$original=@{}
foreach($name in 'CAELMOR_ARCHITECTURE_SOURCE','CAELMOR_ARCHITECTURE_KEY','CAELMOR_ARCHITECTURE_BINDINGS'){
    $original[$name]=[Environment]::GetEnvironmentVariable($name,'Process')
}
try{
    $env:CAELMOR_ARCHITECTURE_BINDINGS=''
    foreach($id in 'A','B'){
        foreach($item in 'Crew','Kettle'){
            $name=$item+'_'+$id
            foreach($ext in '.glb','.collision.glb','.caelmor.json'){
                Copy-Item -LiteralPath "$here/$id/$name$ext" -Destination $work
            }
            $env:CAELMOR_ARCHITECTURE_SOURCE=Join-Path $work "$name.glb"
            $env:CAELMOR_ARCHITECTURE_KEY='Study_'+$name
            $log=Join-Path $work "$name.log"
            $cmd="-batchmode -quit -projectPath `"$project`" -executeMethod Caelmor.Unity.Editor.ArchitectureImport.ImportFromEnvironment -logFile `"$log`""
            $proc=Start-Process -WindowStyle Hidden -FilePath $Editor -ArgumentList $cmd -PassThru -Wait
            Write-Output "$name exit $($proc.ExitCode) log $log"
            if($proc.ExitCode -ne 0 -or !(Select-String -LiteralPath $log -SimpleMatch 'CAELMOR_ARCHITECTURE_IMPORTED' -Quiet)){
                Get-Content -LiteralPath $log -Tail 6
                throw "No verified import for $name"
            }
        }
    }
}finally{
    foreach($name in $original.Keys){[Environment]::SetEnvironmentVariable($name,$original[$name],'Process')}
}
