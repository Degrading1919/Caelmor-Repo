# Brookhollow connected to Whisperflow Landing: connected-world trial

Base revision `a0c18ed`. That commit preserves Astra's partial Brookhollow road lab exactly as found. Source and evidence are in [CODE/Prototypes/BrookRoad](../../CODE/Prototypes/BrookRoad/README.md). This is an experiment. It does not authorise an engine migration and it changes no canonical geography.

## Decision for the Director

**Recommendation: keep the Unity baseline as the record of production. Advance Three.js with the standalone .NET host to a bounded production-candidate gate. Do not migrate yet.**

The second location did not break the method.
- **Brookhollow.** A distinct, inhabited and flooded Brookhollow was authored entirely in code on Astra's building and quay kits.
- **The connection.** It joins Whisperflow Landing through the regional height grid, the mapped road and Maelin's ferry.
- **The servers.** It runs on the same authoritative C# gameplay host.
- **The quests.** The True Line and The Flood Kitchen both complete across the two places.
- **The Landing.** The Landing renders as before.
- **Performance.** Performance has headroom on both target GPUs.

What this trial still lacks:
- It is still a spliced lab: bindings over the LandingLive and Whisperflow sources, not a modular client.
- Some art debt remains, listed under "Art state" below.
- Hosted multi-region streaming, shared encounters and a soak test remain unproven.

Next gate: a third location built through the same `district → vale/verge/town` pattern without new splicing. That gate should run against a licensed Unity control so time and cost can be compared.

## Did Astra start this?

Yes. Astra left a partial, uncommitted `BrookRoad` lab:
- the building kit (`buildings.js`) and waterfront (`quay.js`);
- the town plan, navigation and bindings;
- no road or terrain client (`vale.js` and `verge.js` were missing).

Astra's headless proof completed The True Line, then failed at The Flood Kitchen's `FK_resolve`. The cause was the host reporting every movement as "rushing", which always alerted the flock.

The lab was committed unchanged (`a0c18ed`) and built on:
- **Kept:** the parcels, Flood Kitchen targets, house kit, quay, nav tiles and binding approach.
- **Fixed:** the flock failure. The host now walks rather than sprints into a flock approach, matching Unity `PlayableHost` (walk 3 m/s, sprint 5.5 m/s).

## Geography (no canon moved)

| Element | Source and treatment |
|---|---|
| Brookhollow position | `lowmark_controls.json` (2680, 203). The town's centre and orientation follow Astra's plan. |
| Road | Mapped `brookhollow_to_landing` route points, smoothed. No point was moved except dropping one non-canon gate approach control that caused a kink. |
| Crossing | The mapped route crosses the river at the Landing. Canon R1 has Maelin's crossing, gated by The True Line ("I'll take you across" at `quest_finish`). The host enforces it: the ferry lane is shut without `quest_done`. |
| River | Whisperflow's art river is a compact restaging. A visual connector channel carries it downstream past Brookhollow's quay to the mapped lower reach. This is a trial presentation choice, not hydrology. TC‑13 and TC‑18 in the Terrain Narrative Conflict Register remain open. |
| Terrain | A Gaussian-smoothed window of `composite_regional_height.npy` (8 m, bicubic). It is graded only inside the town envelope: high street, low lanes, slip and reed margin. |

## What ran

- **Proof.** [Proof run](../../CODE/Prototypes/BrookRoad/Evidence/proof.txt): one unpaced headless run on the real host plays The True Line at the Landing (tick 1877). It then takes the ferry and walks the road (tick 2683 at the shelter). It plays The Flood Kitchen through both flock approaches, cooking and feeding to completion (tick 3458). Checkpoint restore then reports both quests Completed.
- **Walk.** [Gameplay walk](../../CODE/Prototypes/BrookRoad/Evidence/journey.json): a browser walk using real move intents went Landing → ferry → 290 m road → gate → street → shelter → quay with no failed leg and no client errors.
- **Recordings.** Both are real tab recordings with no generated frames:
  - [Landing_to_Brookhollow.mp4](../../CODE/Prototypes/BrookRoad/Evidence/Landing_to_Brookhollow.mp4) is the continuous walk (87 s).
  - [Flood_Kitchen_opening.mp4](../../CODE/Prototypes/BrookRoad/Evidence/Flood_Kitchen_opening.mp4) shows the quest start with 24 other connected players in the street: crates, the lit hearth and the reed cover (45 s).
- **Landing unchanged.** [Baseline vs connected](../../CODE/Prototypes/BrookRoad/Evidence/landing_baseline_vs_connected.jpg): Whisperflow's own overview plate matches its LandingLive capture. The only change is that far-bank plants on the new road or slip are sunk. The random sequence is untouched, so every other plant keeps its place.
- **Brookhollow content.** Brookhollow covers its P01 requirements:
  - jettied lime-render high street, glass shop, Flow-Mender, the Drowned Lamb;
  - the flood shelter in the old grain warehouse, with the field kitchen under its loading door and families queuing;
  - chalk flood lines, NO RIVERGLASS FOR CELLARS and NO HIDES AFTER DARK notices;
  - low lanes under silty floodwater, with tide marks on walls and a chair floating upright;
  - quay with hoist, lighter, punt and Nan's step;
  - rag-staked nesting margin and strip fields. Hedgerows and willows line the road.
  - Stills are in [Evidence](../../CODE/Prototypes/BrookRoad/Evidence/).

## Streaming and residency

The method is reusable. Brookhollow and the Landing are both "locations" in the same residency system, with three tiers:
- **Resident:** drawn.
- **Parked:** hidden, with vertex buffers released and CPU geometry and textures kept. The Landing parks 68 MB of geometry.
- **Cold:** discarded and rebuilt from source.

All building work is generator jobs, time-sliced at 5 ms per frame:
- Terrain is 41 m tiles in two LODs within 300 m.
- Vegetation is per tile within 150 m.
- Brookhollow is built at 330 m, shown at 245 m, parked beyond 290 m and dropped beyond 400 m.
- Shaders compile asynchronously while a location is parked, and meshes reveal 16 per frame.

The host streams 12.8 m collision tiles around every player. In the 300-resident run, loads and drops stayed bounded (~120 resident tiles).

Two independent review findings drove fixes:
- **Terrain creases.** Bilinear 8 m creases lit as diagonal bands. Fixed with bicubic sampling and normals that ignore the tile skirts.
- **Return hitch.** A 0.65 s hitch on returning to the Landing was traced by CPU profile to shader relinking. Hiding a group changed the scene's light count. Lights now stay at scene level, and the hitch is gone.

A tested pre-upload pass gave no benefit and was removed.

## Performance (actual hardware, verified renderer strings)

Setup:
- Edge with ANGLE D3D11, vsync and the frame cap disabled.
- Renderer strings read back as `NVIDIA GeForce RTX 5070 Laptop GPU` and `AMD Radeon 780M Graphics`.
- Traversal: a full gameplay-camera walk, Brookhollow → road → ferry → Landing, about 76 s.
- Populated: the client stands in the Brookhollow square for 20 s while 40 connected WebSocket players wander the street (35–39 in view).

Raw results: [bench.json](../../CODE/Prototypes/BrookRoad/Evidence/bench.json).

| GPU | Resolution | Traversal FPS | Frame ms p50 / p95 / p99 | Frames >50 / >100 ms | Draw calls median / max | Populated FPS | Populated p50 / p95 ms |
|---|---|---|---|---|---|---|---|
| RTX 5070 Laptop | 1280×720 | 294 | 3.0 / 6.2 / 8.3 | 3 / 0 | 281 / 1233 | 155 | 6.0 / 9.4 |
| RTX 5070 Laptop | 1920×1080 | 283 | 3.2 / 6.4 / 8.4 | 3 / 1 | 282 / 1230 | 152 | 6.1 / 9.6 |
| RTX 5070 Laptop | 2560×1440 | 250 | 3.4 / 7.5 / 10.2 | 3 / 1 | 281 / 1233 | 108 | 8.6 / 14.3 |
| Radeon 780M | 1280×720 | 180 | 5.1 / 9.7 / 11.7 | 2 / 1 | 281 / 1234 | 123 | 7.6 / 11.6 |
| Radeon 780M | 1920×1080 | 136 | 6.6 / 13.1 / 17.1 | 4 / 1 | 281 / 1232 | 104 | 9.0 / 13.2 |
| Radeon 780M | 2560×1440 | 103 | 7.9 / 25.9 / 32.3 | 13 / 2 | 282 / 1233 | 87 | 11.0 / 15.7 |

**Stalls.**
- Every frame over 100 ms fell in the first two seconds after a cold join inside Brookhollow, while the town built and compiled (worst 433 ms on the 780M at 1440p).
- During travel, the worst frames were:
  - about 60–90 ms arriving at the Landing: the baseline client creating its actors;
  - 156 ms on the 780M at 1440p near the gate.
- The 1440p iGPU case is the only configuration with a p95 above 16.7 ms.

**Memory.**
- JS heap 24–67 MB.
- 561 geometries and 40 textures resident at the end of a walk.

**Network.**
- Traversal downlink is about 3.1 kB/s.
- In the populated street it rises to 16.5 kB/s for the measured client and about 19 kB/s per bot.

**Server.**
- With 41 clients: tick p50 0.3 ms, p95 3.6–4.4 ms, uplink 600–800 kB/s, working set about 300 MB.
- A one-off spike of about 0.5 s occurs when 40 saved characters join in the same tick. The checkpoint load is synchronous. Fix it before any real launch.

**Host-only spread load.** [spread.jsonl](../../CODE/Prototypes/BrookRoad/Evidence/spread.jsonl): residents are split evenly between the Landing, the road and Brookhollow, all wandering with real move intents.

| Residents | Tick p50 / p95 / p99 ms | Deadlines (≥100 ms) | Outbound MB/s |
|---|---|---|---|
| 25 | 2.5 / 6.1 / 15.8 | 0 | 0.15 |
| 100 | 6.0 / 23.9 / 38.5 | 0 | 1.1 |
| 200 | 12.7 / 19.9 / 65.7 | 0 | 3.8 |
| 300 | 18.8 / 26.9 / 98.3 | 1 | 8.0 |

Spreading players across connected places avoids the 500-person single-site pile-up failure recorded in the Landing trial. Per-player bandwidth (~27 kB/s at 300) is the next cost to design down: interest radius, delta packets.

## Art state (Gauntlet Loop)

Five capture rounds (review plates and gameplay-camera walks) and one independent critic pass were run. Fixed:
- terrain lighting creases;
- camera clipping into town walls;
- the road kink;
- puddles repeating like rail ties;
- a hard road-to-cobble edge;
- harsh setts;
- floodwater that read as a flat grey sheet (now silty, depth-faded, with tide marks);
- candy-red nesting stakes;
- the chair's readability.

Open, and visible in the stills:
- **Town layout.** The aerial view shows repeated house modules on a grid.
- **Street.** The high street is too empty and dry for a flood night. It needs salvaged furniture, carts and wet edges.
- **Time of day.** Daylight contradicts "tonight". A dusk lighting pass needs a decision.
- **Atmosphere.** Distance fog is cool and heavy at long range.
- **Quay.** Some quay duckboards end in water.
- **Shelter.** The shelter interior is unlit.
- **Fixed plates.** Some fixed plates can land inside foliage. The gameplay camera does not.

None of these are method limits. They are the same art debt Whisperflow carried at the same stage.

## Reusable integration method

1. **`district.py`.** One layout file for client and host: road, ferry, river, parcels, people, blocks and markers. It sits in Landing-local metres with a town frame.
2. **Ground function.** One continuous `ground()`:
   - inside an existing location panel, that panel's own heights;
   - outside, regional heights plus river carve plus the location's grading;
   - a 24 m blend between the two.
3. **Locations as residency units.** Each location is a generator-built group with tiers (build, show, park, drop) driven by distance. Shaders are compiled while parked, and lights never live inside a location group.
4. **Host as plan consumer.** The host reads the same plan: corridor navigation, location blocks and quest-gated lanes. Checks run headless (`proof`, `seed`, `spread`) before any browser test.

The splice-style bindings (`prepare.py`) are the main thing that must not scale. Moving the Landing into its own location module is the first refactor before a third site.

## Limits of this evidence

- These are local single-machine runs. There was no hosted deployment, no real network latency and no soak.
- Bots are WebSocket clients driving real intents, not human players.
- No human playtest was run, and no Unity control route was measured. Cost claims from the Landing trial stand unchanged.
- The Flood Kitchen's FK quest-state props were not visually verified for every stage.

Tools: Three.js 0.187.0 (MIT), Playwright Core 1.66.1 (Apache-2.0), local Edge, the .NET 8 SDK bundled with Unity, Python with NumPy, and imageio-ffmpeg 0.8.2 (installed in the ignored `.work` folder). No third-party assets, executables, cookies or player saves are distributed.
