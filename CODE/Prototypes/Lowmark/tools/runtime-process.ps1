# Snapshot only the browser processes named by its own DevTools instance.
param([Parameter(Mandatory = $true)][string]$BrowserIds)
$ids = @($BrowserIds.Split(',') | ForEach-Object { [int]$_ })
$processes = @(Get-Process -Id $ids -ErrorAction SilentlyContinue | Select-Object Id,WorkingSet64,PrivateMemorySize64)
$gpu = @()
$gpuAvailable = $false
try {
    $category = New-Object Diagnostics.PerformanceCounterCategory 'GPU Process Memory'
    $counters = $category.ReadCategory()
    foreach ($item in $counters['Dedicated Usage'].GetEnumerator()) {
        $instance = [string]$item.Key
        if ($instance -match '^pid_(\d+)_luid_(.+)_phys_\d+$' -and [int]$Matches[1] -in $ids) {
            $shared = $counters['Shared Usage'][$instance]
            $gpu += @{ id = [int]$Matches[1]; adapter = $Matches[2]; dedicatedBytes = $item.Value.RawValue; sharedBytes = $shared.RawValue }
        }
    }
    $gpuAvailable = $true
} catch {
    # Windows can omit the WDDM performance counter category.
}
@{processes = $processes; gpu = $gpu; gpuCountersAvailable = $gpuAvailable} | ConvertTo-Json -Depth 3 -Compress
