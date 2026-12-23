# Brook Road: Whisperflow Landing connected to Brookhollow

Experimental connected-world trial. It continues Astra's partial lab (preserved as found in commit `a0c18ed`) and answers whether the Whisperflow method repeats at a second inhabited location joined through real Lowmark terrain. It is not a production client and does not authorise an engine migration. See [the trial report](../../../00_ADMIN/Reference/Caelmor_Brookhollow_Connected_World.md).

## What runs

- **Client.** The unchanged Whisperflow renderer and LandingLive client, specialised by `prepare.py` bindings. Each binding must match exactly once, so baseline drift fails loudly. The Whisperflow panel keeps its own terrain, art and random sequence.
- **Host.** The authoritative LandingLive .NET 8 host with Caelmor `GameplaySession`, `WorldSimulationCore`, `ZoneSpatialIndex` and checkpoints. It runs at 10 Hz on port 4206 (4207 for test).
- **Layout.** `district.py` writes the shared layout, `.work/plan.js` for the client and `.work/plan.tsv` for the host, plus `vale.bin`, a smoothed window of the regional composite height grid. The layout covers:
  - the mapped `brookhollow_to_landing` route;
  - Maelin's ferry lane;
  - the river connector;
  - Brookhollow's parcels, residents, collision blocks and Flood Kitchen markers.

| File | Role |
|---|---|
| `vale.js` | Ground, road ribbon, puddles, river and flood water, the ferry, 41 m terrain tiles with two LODs, and three-tier residency. Residency tiers are resident, parked (GPU buffers freed, CPU kept) and cold. It also does time-sliced generator jobs, shader pre-compilation, buffer pre-upload and gradual reveal. |
| `verge.js` | Per-tile hedgerows along the road, field trees and copses, riverside willows and reeds, fences, grass and flowers. |
| `town.js` | Brookhollow: setts, flood sheet, revetment and stairs, houses from Astra's `buildings.js` kit, Astra's `quay.js` waterfront, flood props, smoke and residents. |
| `Nav.cs`, `Plan.cs` | Host navigation. Lazy 12.8 m collision tiles stream around every connected player. The road corridor is 4.2 m wide, and Brookhollow blocks come from the plan. The ferry lane is gated by `quest_done` (The True Line). |

## Run

```powershell
./Play.ps1
```

Open http://127.0.0.1:4206/. A new character starts at Whisperflow Landing. The ferry stays shut until The True Line is complete, and the Explore menu lists the road and Brookhollow places.

## Verify (test host on 4207)

Set `$env:TRIAL_RUN='test'` and run `dotnet bin/Release/net8.0/BrookRoad.dll` with the bundled SDK, as `Play.ps1` does. Then use these commands:

- `BrookRoad.dll proof`: headless The True Line, then the ferry, then The Flood Kitchen to completion, then save and restore.
- `BrookRoad.dll seed <32-hex id> [brook]`: plays The True Line headlessly for a test identity and, with `brook`, leaves it at the shelter. It is used for test walkers and bots (`...a001`, `...b001`, `...c100`–`c127`).
- `BrookRoad.dll spread <n>`: host load with residents split between the Landing, the road and Brookhollow, all wandering with real move intents.
- `node journey.mjs <out> --shots`: gameplay-camera walk using real move intents only.
- `node look.mjs <out>`: fixed review plates.
- `node bench.mjs <out>`: GPU benchmark at uncapped frame pace. It verifies the renderer string and covers traversal plus populated Brookhollow with WebSocket bots.
- `node film.mjs journey|kitchen`, then `py film.py`: real tab recordings encoded to `Evidence/*.mp4`.

`prepare.py` must run before building. It regenerates `.work` sources from the LandingLive and Whisperflow baselines.
