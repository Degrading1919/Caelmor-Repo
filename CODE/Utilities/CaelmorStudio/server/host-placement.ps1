param([Parameter(Mandatory)][string]$HostDll,[Parameter(Mandatory)][string]$WorldRoot,[Parameter(Mandatory)][string]$Content)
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
    $kind = if ($raw.kind -eq 'npc') {'spawn-anchor'} elseif ($enemyTargets.ContainsKey($target.id)) {'enemy-spawn-anchor'} elseif ($conditions.Count) {'conditional-target'} else {'interaction-anchor'}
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
