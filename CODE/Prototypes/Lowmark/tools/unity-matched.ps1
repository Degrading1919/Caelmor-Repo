# Matched Unity comparison. Copies unity/*.cs and the exported GLBs into a
# disposable Assets/__ThreeMatched folder, builds a Windows player in batch
# mode, removes the folder, then runs the player at 720p, 1080p and 1440p.
# Usage: tools/unity-matched.ps1 [-Build] [-Device 0] [-Tag rtx]
param([switch]$Build, [int]$Device = -1, [string]$Tag = 'default', [int]$Seconds = 8)
$ErrorActionPreference = 'Stop'
Set-Location (Split-Path -Parent $PSScriptRoot)
$unity = 'C:/Program Files/Unity/Hub/Editor/6000.5.5f1/Editor/Unity.exe'
$project = (Resolve-Path ../../../UNITY).Path
$matched = (Resolve-Path .work/matched).Path
$player = Join-Path $matched 'player'
if ($Build) {
    $dir = Join-Path $project 'Assets/__ThreeMatched'
    if (Test-Path $dir) { throw "$dir exists; remove it first" }
    New-Item -ItemType Directory -Force "$dir/Editor" | Out-Null
    try {
        Copy-Item unity/ThreeMatched.cs $dir; Copy-Item unity/Editor/ThreeMatchedBuild.cs "$dir/Editor"
        Copy-Item "$matched/views.json" $dir
        Get-ChildItem $matched -Filter *.glb | Copy-Item -Destination $dir
        $env:MATCHED_OUT = $player
        $log = Join-Path $matched 'build.log'
        $p = Start-Process $unity -ArgumentList @('-batchmode','-quit','-projectPath',"`"$project`"",'-executeMethod','ThreeMatchedBuild.Build','-logFile',"`"$log`"") -Wait -PassThru -WindowStyle Hidden
        Select-String -LiteralPath $log -Pattern 'CAELMOR_MATCHED|error CS|Exception' | Select-Object -First 20 | ForEach-Object { $_.Line }
        if ($p.ExitCode -ne 0) { throw "Unity build failed ($($p.ExitCode)); see $log" }
    } finally {
        Remove-Item -Recurse -Force $dir, "$dir.meta" -ErrorAction SilentlyContinue
    }
}
$out = Join-Path $matched "unity-$Tag.csv"
foreach ($r in @(@(1280,720), @(1920,1080), @(2560,1440))) {
    $a = @('-screen-fullscreen','0','-popupwindow','-screen-width',$r[0],'-screen-height',$r[1],'-matched-out',"`"$out`"",'-matched-seconds',$Seconds,'-logFile',"`"$matched/player-$Tag.log`"")
    if ($Device -ge 0) { $a += @('-force-device-index', $Device) }
    Start-Process "$player/ThreeMatched.exe" -ArgumentList $a -Wait | Out-Null
}
Get-Content $out
