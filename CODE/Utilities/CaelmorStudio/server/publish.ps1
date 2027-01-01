# File.Move uses a no-overwrite destination. Keep the external predecessor if
# another writer takes the name while it is vacated.
param(
    [Parameter(Mandatory=$true)][string]$Source,
    [Parameter(Mandatory=$true)][string]$Staged,
    [Parameter(Mandatory=$true)][string]$Displaced,
    [Parameter(Mandatory=$true)][string]$Before
)
$ErrorActionPreference = 'Stop'
$owned = $false
$opened = $null
$digest = [Security.Cryptography.SHA256]::Create()
try {
    $probe = [IO.File]::Open($Source, 'Open', 'Read', 'Read,Delete')
    try {
        $actual = [BitConverter]::ToString($digest.ComputeHash($probe)).Replace('-', '').ToLowerInvariant()
        if ($actual -ne $Before) { throw 'Source changed before publication. Review a fresh diff.' }
        [IO.File]::Move($Source, $Displaced)
        $owned = $true
    } finally { $probe.Dispose() }

    # Reopen without delete or write sharing to pin the actual displaced file.
    $opened = [IO.File]::Open($Displaced, 'Open', 'Read', 'Read')
    $actual = [BitConverter]::ToString($digest.ComputeHash($opened)).Replace('-', '').ToLowerInvariant()
    if ($actual -ne $Before) { throw 'Another writer replaced the source. Its file was preserved.' }
    [IO.File]::Move($Staged, $Source)
    $owned = $false
} catch {
    if ($null -ne $opened) { $opened.Dispose(); $opened = $null }
    if ($owned) {
        try { [IO.File]::Move($Displaced, $Source) }
        catch { throw ('The source name is occupied. The displaced file is preserved at ' + $Displaced) }
    }
    throw
} finally {
    if ($null -ne $opened) { $opened.Dispose() }
    $digest.Dispose()
}
