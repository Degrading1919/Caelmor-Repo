param([Parameter(Mandatory)][string]$HostDll,[Parameter(Mandatory)][string]$WorldRoot,[Parameter(Mandatory)][string]$Content,[string]$Grid)
$ErrorActionPreference = 'Stop'
# Load existing host types only. Never call Main, start a listener, or instantiate a resident.
$env:LOWMARK_ROOT = (Resolve-Path -LiteralPath $WorldRoot).Path
$env:LOWMARK_CONTENT = (Resolve-Path -LiteralPath $Content).Path
$assembly = [Reflection.Assembly]::LoadFrom((Resolve-Path -LiteralPath $HostDll).Path)
$publicStatic = [Reflection.BindingFlags]'Public, Static'
$world = $assembly.GetType('World', $true)
$contentType = $assembly.GetType('Content', $true)
$data = $contentType.GetField('Data', $publicStatic).GetValue($null)
$locations = $world.GetField('Locations', $publicStatic).GetValue($null)
$ownerById = $contentType.GetField('Owner', $publicStatic).GetValue($null)
$bankPoint = $assembly.GetType('Resident', $true).GetMethod('BankPoint', $publicStatic)
$pack = Get-Content -LiteralPath $env:LOWMARK_CONTENT -Raw | ConvertFrom-Json
$rawTargets = @{}
foreach ($record in $pack.targets) { $rawTargets[$record.id] = $record }
$enemyTargets = @{}
foreach ($enemy in $pack.enemies) { if ($enemy.target) { $enemyTargets[$enemy.target] = $enemy.id } }
$questTargets=@{}
foreach ($action in $pack.actions) {
  if ($action.target -and $action.quest) { $questTargets[$action.target] = $action.quest }
}
$bankRules = @{}
foreach ($bank in $pack.banks) { $bankRules[$bank.id] = $bank }
$snapshotPath = Join-Path $env:LOWMARK_ROOT '.work/world.json'
$snapshot = Get-Content -LiteralPath $snapshotPath -Raw | ConvertFrom-Json -AsHashtable
$records = @(
  foreach ($target in $data.targets) {
    if (!$ownerById.ContainsKey($target.id)) { continue }
    $location = $ownerById[$target.id]
    $built = $location.Points[$target.id]
    $raw = $rawTargets[$target.id]
    $conditions = @($raw.all | Where-Object { $_ }) + @($raw.none | Where-Object { $_ })
    $kind = if ($raw.kind -eq 'npc') {'spawn-anchor'} elseif ($enemyTargets.ContainsKey($target.id)) {'enemy-spawn-anchor'} elseif ($raw.nodeInstanceId -gt 0) {'resource-anchor'} elseif ($questTargets.ContainsKey($target.id)) {'quest-anchor'} elseif ($conditions.Count) {'conditional-target'} else {'interaction-anchor'}
    [ordered]@{
      id = 'point:' + $location.Id + ':' + $target.id; target = $target.id; location = $location.Id
      kind = $kind; catalogue = 'lowmark:targets:' + $target.id; contentXZ = @($raw.x,$raw.z); generatedXZ = @($built.Item1,$built.Item2)
      hostXZ = @($target.x,$target.z); all = @($raw.all | Where-Object { $_ }); none = @($raw.none | Where-Object { $_ })
    }
  }
  foreach ($bank in $data.banks) {
    $p = $bankPoint.Invoke($null,@($bank))
    if ([Math]::Abs($p.Item1) -gt 3000 -or [Math]::Abs($p.Item2) -gt 3000) { continue }
    [ordered]@{id = 'bank:' + $bank.location + ':' + $bank.id; target = $bank.id; location = $bank.location; kind = 'bank-anchor'; catalogue = 'lowmark:banks:' + $bank.id; availability = $bankRules[$bank.id].availability; hostXZ = @($p.Item1,$p.Item2)}
  }
)
if ($Grid) {
  $box = $Grid | ConvertFrom-Json
  if ($box.cols -lt 2 -or $box.rows -lt 2 -or $box.cols -gt 81 -or $box.rows -gt 81) { throw 'Grid exceeds local inspection bounds.' }
  $navType = $assembly.GetType('Nav', $true)
  $legal = $navType.GetMethod('Legal', $publicStatic).CreateDelegate([Func[single,single,bool]])
  $bits = [Text.StringBuilder]::new()
  for ($j=0; $j -lt $box.rows; $j++) {
    for ($i=0; $i -lt $box.cols; $i++) {
      $x=[single]($box.x+$i*0.4); $z=[single]($box.z+$j*0.4)
      [void]$bits.Append($(if ($legal.Invoke($x,$z)) {'1'} else {'0'}))
    }
  }
  [ordered]@{bits=$bits.ToString(); records=$records; routes=@($snapshot.routes | ForEach-Object { @{id=$_.id;line=$_.line;half=$_.half} }); module=$assembly.ManifestModule.ModuleVersionId.ToString()} | ConvertTo-Json -Depth 9 -Compress
  return
}
$result = [ordered]@{
  version=1
  frame='lowmark-runtime-xz-metres'
  hostModule= $assembly.ManifestModule.ModuleVersionId.ToString()
  contentHash=(Get-FileHash -LiteralPath $env:LOWMARK_CONTENT).Hash.ToLowerInvariant()
  worldHash=(Get-FileHash -LiteralPath $snapshotPath).Hash.ToLowerInvariant()
  records=$records
  navigation=@(foreach ($location in $snapshot.locations) {
    [ordered]@{id=$location.id;frame=$location.frame;area=$location.area;nav=$location.nav}
  })
}
$result | ConvertTo-Json -Depth 22 -Compress
