# Whisperflow Landing experimental lab

This isolated study reads project sources. It generates disposable local files under `.work`. No project edits, account, external listener, paid infrastructure or engine migration required. See the [decision report](../../../00_ADMIN/Reference/Caelmor_Engine_Feasibility.md), [captures](../../../00_ADMIN/Reference/Caelmor_Engine_Clients.jpg) and [test transcript](../../../00_ADMIN/Reference/Caelmor_Engine_Trials.txt).

## Build the local fixture

Use PowerShell from `CODE/Prototypes/LandingStudy`. The tested host has Windows 11, Python 3.13 with NumPy, Node 24.19, Microsoft Edge 159, Blender 5.3 and the Unity 6000.5.5f1 bundled .NET 8 SDK. Use a .NET 8 SDK on PATH or the following local path. Leave these environment variables in this terminal only. The study does not require a Unity Editor license.

```powershell
py prepare.py
$env:DOTNET_ROOT = 'C:/Program Files/Unity/Hub/Editor/6000.5.5f1/Editor/Data/DotNetSdk'
$env:PATH = $env:DOTNET_ROOT + ';' + $env:PATH
$env:TEMP = (Resolve-Path .work).Path
$env:TMP = $env:TEMP
npm ci --ignore-scripts --no-audit --no-fund
& 'C:/Program Files/Blender Foundation/Blender 5.3/blender.exe' --background --factory-startup --disable-autoexec --python-exit-code 1 --python blender.py
node run.mjs generate
& 'C:/Program Files/Blender Foundation/Blender 5.3/blender.exe' --background --factory-startup --disable-autoexec --python-exit-code 1 --python roundtrip.py
node inspect.mjs
dotnet run --project verify -c Release
dotnet build host -c Release
dotnet host/bin/Release/net8.0/Host.dll bench
dotnet host/bin/Release/net8.0/Host.dll disk
```

The `prepare.py` copy substitutes one vector type for this build. Study sources link the rest directly. The optional Director inputs are `MEDIA/Maps/Lowmark_Blockout/carters_rest_hut.blend` and `covered_grain_holding_shed_joined.blend`. Missing local files omit those references from play. The capture driver skips isolated comparisons for missing local GLBs. The other assets use tracked terrain and generated geometry. No local art or painter source is packaged. Only run the Blender file in factory background mode. It resets the in-memory scene and resizes images in loaded copies.

## Walk the tollpost

Run `dotnet host/bin/Release/net8.0/Host.dll 36000` in the configured terminal. In another terminal in the study folder run `node run.mjs`. Open [the browser client](http://127.0.0.1:8950/) in Edge. Open a second tab to see another player. Left-click ground, orbit with right drag and zoom with the wheel. Walk up the left ramp, try the closed panel, then stand just left of the red clerk and press E. The trial grid covers only local X and Z −10 through 12 m around B. Distant camera studies are not playable destinations. Two configured tabs share one room. Close tabs and stop both terminals with Ctrl+C. The default host limit is one hour.

For automated tests stop the static server, keep the host running and use `node run.mjs net`. The driver starts its own static server on port 8950, opens two clients, exercises one physical pointer click plus direct route and inspect commands and checks both player lists. Use `node run.mjs bench` without a host. All automated modes need port 8950 free. Generated and benchmark modes both regenerate the trial wall file. Restart the host after edits. The local test uses plaintext WebSockets with no account system or external access. Do not expose it to the internet.

## Godot and the matched server trials

Use a separate terminal from the study folder. Place the official [Godot 4.8 .NET Windows x64 archive](https://github.com/godotengine/godot/releases/tag/4.8-stable) under `.work/godot.zip` and unpack it to `.work/godot`. SHA-256 `b541d52f0da14d4e568d1bea2a60f3d3d35fd3598d9ccf18c831ba5b276dadf6`. Use [SDK 10.0.405](https://dotnet.microsoft.com/en-us/download/dotnet/10.0) installed locally or extracted at `.work/sdk`. The native NuGet config points to the supplied offline packages. No template install needed.

```powershell
$env:DOTNET_ROOT = (Resolve-Path .work/sdk).Path
$env:PATH = $env:DOTNET_ROOT + ';' + $env:PATH
$godot = (Get-ChildItem .work/godot -Recurse -Filter '*console.exe' | Select-Object -First 1).FullName
dotnet build native -c Debug -p:Optimize=true
dotnet build host -c Release -p:Study10=true
dotnet host/bin/Release/net10.0/Host.dll bench
& $godot --headless --path native -- --bench
& $godot --path native
& $godot --headless --path native -- --serve 36000
```

The tools build loads the optimized Debug assembly. Run the two bench commands in that order three times in fresh processes to repeat the paired study. The first rendered invocation captures `.work/godot.png` and exits. The last line starts the headless Godot host. With that running, use `node run.mjs netG` for the automated browser trial, or `node run.mjs` and [the browser with the Godot host](http://127.0.0.1:8950/?godot). In a second Godot-configured terminal use `& $godot --path native -- --play` for a native client with fixed camera, plane-projected left click and E. Add `--trial` for the automatic route and screenshot. Add `--direct` only to reproduce the failing instanced GLB import. Normal native play loads one blade and the exported matrix array.

## Ownership and limitations

`workshop.js` owns editable semantic parts. `scene.js` owns placement, camera and batching. `run.mjs` writes study-only GLBs, screenshots, matrix data and local grid barriers. The script intentionally exercises generation in a browser. A shipping client should stream baked outputs. The five-mesh `site.glb` is a visual bay and two pallets. It excludes terrain, actors and the Director's models. It has no Caelmor architecture sidecar. Do not import it into the production catalog. Each generated result overwrites only its same-named study scratch output. Use a clean study fixture for comparisons.

`host/Simulation.cs` links the actual world tick and zone index with experimental movement, peer handling and a clerk stub. `native/Main.cs` supplies engine pathfinding and Godot rendering. `verify` runs the separate production validation harness. `inspect.mjs` reports validator results, mesh counts and SHA-256 prefixes. Counts for instanced GLB refer to the base mesh. `roundtrip.py` checks expanded import and writes a second GLB.

Original study code and diagnostic captures belong to this project. The dependency lock pins Three.js 0.187.0 (MIT), Playwright Core 1.66.1 and Khronos glTF Validator 2.0.0-dev.3.10 (Apache-2.0). Godot is MIT with third-party notices. Blender and Edge are external tools. The SDK, engines, packages and local artist assets are not redistributed. Retain applicable notices on any later distribution. No production rights review is implied.
