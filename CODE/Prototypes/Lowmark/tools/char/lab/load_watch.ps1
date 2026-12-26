# About two JSON lines a second: how busy this PC is, split into the test browser (-Mark is on its command line) and everything else.
# GPU use comes from the raw "Running Time" counters (100 ns units), because Get-Counter takes seconds per reading here.
param([string]$Mark)
$ErrorActionPreference = 'SilentlyContinue'; $cores = [Environment]::ProcessorCount; $prev = @{}; $gprev = @{}; $last = [Diagnostics.Stopwatch]::StartNew(); $mine = @(); $n = 0
$cat = New-Object Diagnostics.PerformanceCounterCategory 'GPU Engine'; $null = $cat.ReadCategory(); $names = @{}
while ($true) {
  if ($n % 12 -eq 0) { $all = Get-CimInstance Win32_Process | Select-Object ProcessId, ParentProcessId, Name, CommandLine; foreach ($p in $all) { $names[[int]$p.ProcessId] = $p.Name }; $mine = @($all | Where-Object { $_.CommandLine -like "*$Mark*" -and $_.CommandLine -notlike '*load_watch*' } | ForEach-Object { [int]$_.ProcessId }); do { $c = $mine.Count; $mine = @($mine + @($all | Where-Object { $mine -contains [int]$_.ParentProcessId } | ForEach-Object { [int]$_.ProcessId }) | Sort-Object -Unique) } while ($mine.Count -gt $c) }
  $rt = $cat.ReadCategory()['Running Time']; $dt = $last.Elapsed.TotalSeconds; $last.Restart(); $g = @{}; $gm = @{}; $gt = @{}; $gcur = @{}
  foreach ($e in $rt.GetEnumerator()) { $k = [string]$e.Key; $v = $e.Value.RawValue; $gcur[$k] = $v; if ($gprev.ContainsKey($k) -and $v -gt $gprev[$k] -and $k -match 'pid_(\d+)_luid_0x\w+_0x(\w+?)_phys_\d+_eng_\d+_engtype_(3d|compute)') { $u = ($v - $gprev[$k]) / 1e5 / $dt; $id = [int]$Matches[1]; $a = $Matches[2]; if ($mine -contains $id) { $gm[$a] += $u } else { $g[$a] += $u; $gt["$a $($names[$id]) $id"] += $u } } }; $gprev = $gcur
  $cpuMine = 0; $o = @{}; $cur = @{}
  foreach ($p in [Diagnostics.Process]::GetProcesses()) { $t = $p.TotalProcessorTime.TotalSeconds; if ($null -eq $t) { continue }; $cur[$p.Id] = $t; if ($prev.ContainsKey($p.Id)) { $d = 100 * ($t - $prev[$p.Id]) / $dt / $cores; if ($mine -contains $p.Id) { $cpuMine += $d } elseif ($p.Id -ne $PID -and $p.Id -ne 0) { $o[$p.ProcessName] += $d } } }; $prev = $cur
  $nv = (nvidia-smi --query-gpu=clocks.gr,power.draw,temperature.gpu --format='csv,noheader,nounits') -split ', '
  if ($n -gt 0) { @{ t = [DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds(); dt = [math]::Round($dt, 2); mine = $mine.Count; cpuMine = [math]::Round($cpuMine, 1); cpuOther = [math]::Round(($o.Values | Measure-Object -Sum).Sum, 1); top = @($o.GetEnumerator() | Sort-Object Value -Descending | Select-Object -First 3 | ForEach-Object { "$($_.Key) $([math]::Round($_.Value,1))" }); gpuOther = $g; gpuMine = $gm; gpuTop = @($gt.GetEnumerator() | Sort-Object Value -Descending | Select-Object -First 3 | ForEach-Object { "$($_.Key) $([math]::Round($_.Value,1))" }); nvMHz = $nv[0]; nvW = $nv[1]; nvC = $nv[2] } | ConvertTo-Json -Compress }
  $n++; Start-Sleep -Milliseconds 200
}
