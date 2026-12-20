# Whisperflow Landing · Live trial

[Decision and measurements](../../../00_ADMIN/Reference/Caelmor_Landing_Integration.md) · [Two simultaneous views](Evidence/Travellers.mp4) · [The True Line, 3×](Evidence/TrueLine.mp4) · [Event log](Evidence/journey.json)

![Two travellers at the counter](Evidence/dialogue.jpg)

### Play on Windows

From the designated checkout run the following in a new PowerShell process.

```powershell
cd CODE/Prototypes/LandingLive
pwsh -File ./Play.ps1
```

Open **http://127.0.0.1:4196/** in a desktop WebGL 2 browser. Use a second browser profile or a private window for a different player. Two tabs with the same identity cannot play concurrently. Keep the first tab open when testing a second identity. This is strictly a local experiment. Do not expose it through a proxy or port forwarding.

The script uses Python 3 via py, Node with npm, and .NET 8 SDK. It prefers the installed 8.0.318 SDK bundled with Unity 6000.5.5f1 on the Director's machine. No Editor, Editor license, npm lifecycle scripts, database or Blender session is required. First launch needs npm packages unless cached. The server reads the existing checkout at runtime. Do not copy this folder on its own.

* Click open ground, or use WASD for short destinations. The server routes and moves at up to 5.5 m/s. Drag to orbit, use Q/R, wheel, E to inspect, O for overview and H to hide the interface. Explore now requests a walk. A blocked endpoint requires a nearer click.
* **Journal** expands the available choices, including distant actions. Select a line to approach and attempt it. The compact view shows up to three nearby choices. Names focus the menu. Enemy names request an attack. The ring indicates the closest threat in reach. Stop cancels combat, channel or carried load. Pack shows items, including the borrowed hatchet. Possession supplies the required tool.
* **Save** records the committed state. Confirm the saved tick in the status strip. Close the tab, wait a second, then reopen in the same profile. Ctrl+C stops the server. Run the script again to resume. Keep the browser cookie and ignored `.work/local` together. Clearing either can lose access. Private profiles discard cookies when closed. Reconnect clears interrupted activities and loads. Quest and combat state are private even when players can see one another.

<details><summary>Verified route with spoilers</summary>

Hear Hollis and Maelin, settle the dispute and inspect the notch, earth and drag marks. Recover the old post, approach the footing and attack all three swimmers and the leech. Clear silt. Borrow the hatchet, cut the ribboned stem, cut the notch and seat the post. Stay through the discovery. Speak with Maelin and present the notch and walk evidence to Hollis. Close the crossing. Deliver three sacks and Nan's trunk. Defeat the boar, finish the evacuation and choose who keeps the evidence and the stone. Speak with Maelin for payment. The recorded route keeps the evidence with the player and the stone quiet. These are play choices.

</details>

### Reproduce the measurements

Use the lab as the current directory. The CLI below assumes a .NET 8 SDK is first on PATH. If using the Editor's copy, set DOTNET_ROOT to the DotNetSdk folder in Play.ps1 and prepend that folder to PATH. Use Node 24, local Edge and Python 3.13. Optional streaming needs NumPy. Film encoding needs imageio-ffmpeg 0.8.2. Keep generated output under .work. Stop the test server before running journey.mjs. Re-recording films explicitly writes the two named MP4 files under Evidence.

```powershell
py prepare.py
npm.cmd ci --ignore-scripts --no-audit --no-fund
dotnet build -c Release
$env:TRIAL_RUN='test'
dotnet bin/Release/net8.0/LandingLive.dll proof
foreach ($n in 1,10,50,100,250,500) { dotnet bin/Release/net8.0/LandingLive.dll bench $n }
node journey.mjs
py stream.py
node stream.mjs
# Optional. Rebuilds the tracked collision mask from the art study.
node bake-nav.mjs
# Optional recording encode from .work/journey.json and its capture directory
py -m pip install --no-cache-dir --target .work/py imageio-ffmpeg==0.8.2
py films.py duo
py films.py
# Leave this running for profile.mjs and gates.mjs
dotnet bin/Release/net8.0/LandingLive.dll
```

Run `node profile.mjs` then `node gates.mjs` in a second shell in this directory against test port 4197. The latter intentionally corrupts only its own newly minted disposable test checkpoint. Expect a refused join and a server diagnostic. The interactive profile on 4196 remains separate. Browser automation never writes a gameplay state to pass a test. The synthetic load executable runs actual player sessions and serialization on an unpaced tick loop without sockets or disk. Never use its elapsed time as connected-player capacity.

### Edit

* [prepare.py](prepare.py) splices the server input and animation bridge into a disposable copy of [world.js](../Whisperflow/world.js). The art modules stay in their original directory. Regenerate and restart after source changes. Do not rebuild while clients are joining.
* [Resident.cs](Resident.cs) contains the provisional spatial overlay, interaction approach, gameplay projection and checkpoint. [Authority.cs](Authority.cs) owns participation and the world clock. [Trial.cs](Trial.cs) binds browser connections, the interest grid and publication.
* [client.js](client.js) owns the HUD and Three characters. Add `?cells` to exercise [cells.js](cells.js). This partitions vegetation geometry in memory. It does not stream the settlement. [stream.mjs](stream.mjs) separately tests real regional height tiles.
* Keep the save envelope, messages, trial placement, runtime scope and tests here. None is an approved replacement for production contracts.
