# Run only on the disposable lab baselines. This overwrites all four experimental sources.
param([switch]$Rebuild,[string]$Editor='C:/Program Files/Blender Foundation/Blender 5.3/blender.exe')
if (!$Rebuild -or (Get-Location).Path -ne $PSScriptRoot) {throw 'Run from LandingArt with -Rebuild for a destructive replay of these experimental assets.'}
$ErrorActionPreference='Stop'
New-Item -Path .work -ItemType Directory -Force | Out-Null
function Invoke-StudyBlender([string]$scriptName,[string[]]$arguments){
 & $Editor --factory-startup -b --python-exit-code 1 -P $scriptName -- @arguments
 if ($LASTEXITCODE -ne 0){throw "Blender $scriptName failed"}
}
function Invoke-StudyNode([string]$scriptName,[string]$flag){
 if($flag){node $scriptName $flag}else{node $scriptName}
 if ($LASTEXITCODE -ne 0){throw "Node $scriptName failed"}
}
$times=@()
foreach($round in 1,2,3){
 foreach($task in 'Crew','Kettle','Revision'){
    $order=if(($round -eq 2) -xor ($task -ne 'Crew')){'BA'}else{'AB'}
    foreach($key in $order.ToCharArray()){
      $clock=[Diagnostics.Stopwatch]::StartNew()
      switch("$task$key"){
        'CrewA' {Invoke-StudyBlender A/make.py}
        'CrewB' {Invoke-StudyNode B/make.mjs; Invoke-StudyBlender B/finish.py}
        'KettleA' {Invoke-StudyBlender A/make.py '--pot'}
        'KettleB' {Invoke-StudyNode B/kettle.mjs; Invoke-StudyBlender B/finish.py '--pot'}
        'RevisionA' {Invoke-StudyBlender revise.py @('--entry','A')}
        'RevisionB' {Invoke-StudyNode B/make.mjs '--entry'; Invoke-StudyBlender revise.py @('--entry','B')}
      }
      $clock.Stop()
      $times+=[pscustomobject]@{run=$round;stage=$task;method="$key";elapsed_ms=$clock.ElapsedMilliseconds}
    }
    if($round -eq 3 -and $task -eq 'Kettle'){
      Invoke-StudyBlender package.py @('A','B')
      Invoke-StudyBlender walk.py
      foreach($version in 'A','B'){
        Invoke-StudyBlender render.py @($version,'export','door')
        Copy-Item ".work/${version}_export_door.png" ".work/old${version}_door.png" -Force
      }
    }
 }
}
$times | Export-Csv Times.csv -NoTypeInformation
Invoke-StudyBlender package.py @('A','B')
Invoke-StudyBlender walk.py
Invoke-StudyNode audit.mjs
