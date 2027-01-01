# Build the experimental native reader with the installed Rust and VS tools.
$ErrorActionPreference = 'Stop'
$lowmark = (Resolve-Path (Join-Path $PSScriptRoot '../../..')).Path
$cargo = Get-Command cargo -ErrorAction Stop
if (!(Get-Command link.exe -ErrorAction SilentlyContinue)) {
    $locator = Join-Path ${env:ProgramFiles(x86)} 'Microsoft Visual Studio/Installer/vswhere.exe'
    $visualStudio = & $locator -latest -products '*' -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath
    if (!$visualStudio) { throw 'Install the x64 Visual Studio C++ Build Tools for the MSVC Rust target.' }
    Import-Module (Join-Path $visualStudio 'Common7/Tools/Microsoft.VisualStudio.DevShell.dll')
    Enter-VsDevShell -VsInstallPath $visualStudio -SkipAutomaticLocation -DevCmdArguments '-arch=x64 -host_arch=x64'
}
$env:CARGO_HOME = Join-Path $lowmark '.work/native-cargo'
$env:CARGO_TARGET_DIR = Join-Path $lowmark '.work/native-target'
& $cargo.Source build --locked --manifest-path (Join-Path $PSScriptRoot 'Cargo.toml') --release
exit $LASTEXITCODE
