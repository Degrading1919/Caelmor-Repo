# Character pipeline: import the bodies into kit/chars/ and the held items into kit/items/.
#   tools/char/build.ps1            the Tripo bodies in .work/char/src (caelmor_body_male.glb, caelmor_body_female.glb)
#   tools/char/build.ps1 -Standins  the original Blender stand-ins instead (tools/char/standin.py)
# Any other rigged body: blender -b --factory-startup -P tools/char/import_body.py -- <file.glb> --name <name> --sex m|f
param([switch]$Standins, [string]$Src = '.work/char/src')
$ErrorActionPreference = 'Stop'
Set-Location (Split-Path -Parent (Split-Path -Parent $PSScriptRoot))
$blender = 'C:/Program Files/Blender Foundation/Blender 5.3/blender.exe'
# Tripo clips: a seamless idle loop, one walk and one run cycle, the woodcutting
# chop (source frames 24-120, the blow at 52), the body hit and the death fall.
$takes = 'idle=idle:loop,walk=walk,run=run,chop=chop:24-120:impact=52,hit=hit_to_body_01,fall=fall:root'
foreach ($b in @(@{name = 'male'; sex = 'm'}, @{name = 'female'; sex = 'f'})) {
  if ($Standins) {
    $s = ".work/char/src/standin_$($b.name).glb"
    & $blender -b --factory-startup -P tools/char/standin.py -- --sex $b.sex --out $s | Select-String 'exported|weighted|Error'
    & $blender -b --factory-startup -P tools/char/import_body.py -- $s --name $b.name --sex $b.sex --mask vertex | Select-String '\[import_body\] (normalised|wrote)|Error|Traceback'
  } else {
    $s = "$Src/caelmor_body_$($b.name).glb"
    & $blender -b --factory-startup -P tools/char/import_body.py -- $s --name $b.name --sex $b.sex --take $takes --tex 512 | Select-String '\[import_body\] (normalised|loop|wrote|auto mask)|Error|Traceback'
    $clip = "$Src/caelmor_anim_swing_1h_$($b.name).glb"
    if (Test-Path $clip) { New-Item -ItemType Directory -Force kit/chars/clips | Out-Null; Copy-Item $clip "kit/chars/clips/$($b.name)_swing_1h.glb" }
  }
}
if (Test-Path "$Src/caelmor_crew_hatchet.glb") {
  & $blender -b --factory-startup -P tools/char/import_item.py -- "$Src/caelmor_crew_hatchet.glb" --id crew_hatchet | Select-String 'import_item'
}
