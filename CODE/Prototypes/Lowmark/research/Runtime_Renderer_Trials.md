# Lowmark · rendering and authority experiments, 1 January 2027

Control revision `5f743ce215361a6c9ad8c252e999800a1bc1c54a`. All test packages use its installed shoreline, production environments, material sources, post effects, imported player body and 10 Hz gameplay. Experiments live under tools/playable. The installer changes modules only while building disposable packs. The alternate authority is a separate instrumented binary assembled from the staged release build. Production source, deployments and saves are outside the experiment.

## Architecture assessment

The strongest measured direction is to retain the authoring environment and package assets locally, then specialize runtime data by ownership. Store one palette for each distinct bone binding inside an actor. Keep material generation and custom shaders in one place. Use conservative coarse visibility before issuing draw commands. Preserve a single GPU device through post processing. An exact, independently implemented subset of draws did too little for crowded frame tails to justify maintaining a parallel renderer today. An independent world pipeline on WebGPU or native graphics remains an open comparison. Its acceptance test must include skinned characters, alpha, lighting, water, cutaways, shadow refresh, equipment and the same traversal.

For the host, put replication state on the connection and generate changes at the source. The direct carrier demonstrates useful bandwidth savings. Further CPU savings require avoiding the construction of unchanged state before serialization. A per-system revision approach would have to include proximity, timed actions, party state, quest changes and one-shot events, with the full-view oracle retained for verification.

[Measurements and paired blocks](../Evidence/runtime_renderer.json) · [WebGPU finish capture](../Evidence/runtime_renderer_gpu.jpg) · [Crowded square](../Evidence/runtime_renderer_market.jpg)

The evidence file keeps the first two solo tests, initial market survey, RTX series, paired command and character series, integrated host walk and density test in separate groups. The geometry hash summarizes the structural proof in trial.mjs. In each paired array the disabled and enabled rows contain frame median, frame p99, submission median and submission p99, aggregated across blocks. Direct network runs have no relay counters. Graphics screenshots are live moments. Same-pose numerical comparisons use unsaved raw buffers.

## What ran

Every timed walk starts a fresh saved character at Tamsin, sends the real Bank Walk action, waits for the flag and walks to the square. Trial checks include character loading, socket peers, authority asset requests, page errors and a structural comparison of captured geometry, material names and flags within each series. The dense market has 48 additional moving WebSocket clients. They share a seeded appearance. This stresses skinning and the live view while understating final equipment variety.

In every experimental presentation check the page immediately redraws the same scene and pose with the alternate path disabled and enabled. Both draws force a fresh shadow map. Readback and image comparison happen outside timed intervals. These are RGBA channel counts at the drawing buffer, before DOM overlays. A paired series also rotates the camera to three more angles and alternates eight warm 120-frame blocks at the last angle with 16 settling frames each. The disabled path still has the installer hooks. Fresh-page stock walks are a separate control. Submission measures wall time inside renderer.render including driver waits. Browser RAF measures callback spacing, without a display presentation guarantee.

Edge on Windows, D3D11 ANGLE, DPR 1, frame limit and GPU vsync disabled. Each walk uses a new browser process and the same installed files. OS file and driver shader caches may be warm. Thermal and background conditions were uncontrolled. Early market screening overlapped part of a separate co-op proof, so use the later within-page blocks for decisions. One laptop, short paths, no extrapolation to other adapters or large finished-game regions. Percentiles are nearest-rank milliseconds for walks. Counts of pass activity start at boot. Graphics memory samples where available are browser process counters.

## Rendering implementations

- **range** compiles immutable runs of 256 source triangles to local boxes on first use. It tests the six planes of the current camera or light in object space, keeps a 2 cm local margin, merges adjacent survivors and submits an ordered multi-draw over existing vertex and index buffers. It skips unknown vertex deformation, instances, skinning, partial draws and unsupported drivers. The cache follows geometry lifetime and attribute versions. This requires dirty attributes to advertise changes. **range-fine** uses 64 triangles.
- **depth** sorts opaque work within group and explicit order by projected depth. The test intentionally exposes equal-depth order sensitivity.
- **direct** takes over eligible PCF caster draws with a minimal WebGL2 position program and issues raw indexed or array draws. Repeated eligible lit materials bind the full Three shader once per compatible run, then update transforms and draw directly. The path retains the Three scene, original material compiler, VAO ownership, culling and fallback for complex draws. Its shadow color output is unused by the PCF depth sampler. Binding internals and the allowed material set are version-specific. Recheck variants before extending coverage. **direct-range** reserves large draws for the range pass.
- **gpu** presents the game through an independent full-screen WGSL triangle. It reproduces the nine contact pairs, six halo taps, grading, vignette and sRGB transfer. Two WebGL transfer draws expose linear color and packed RGB24 depth through the canvas. WebGPU copies both textures and presents the result. Dialogue overlays use the original path. The GL timer cannot measure the whole WebGPU queue. Screen readback uses a padded GPU copy for parity. This isolates the combined effect of crossing APIs and replacing the finish pass. A single-device WebGPU world renderer has a different cost model.
- **rig** finds identical bone references and inverse bind matrices inside one imported character and assigns a shared skin palette. Mesh bind transforms, animations and equipment remain individual. **rig-bounds** also tests a 4 m sphere around each imported root in the perspective color pass. Shadow visibility stays independent. The radius is a test assumption for these bodies and would require per-asset animation envelopes before adoption.

## RTX 5070 Laptop, 2560 × 1440, solo

| Path | Walk median | p95 | p99 | p99.9 | Max | Resident seconds |
|---|---:|---:|---:|---:|---:|---:|
| Stock | 4.9 | 6.9 | 12.3 | 54.3 | 333.5 | 8.45 |
| Range | 5.4 | 7.9 | 12.9 | 54.9 | 399.9 | 8.58 |
| WebGPU finish | 6.0 | 9.0 | 15.1 | 89.9 | 406.1 | 11.18 |

The WebGPU path presented 4,378 frames up to the walk endpoint. At the square 45,035 of 14,745,600 channels differed, mean absolute error 0.00316 and maximum 7 on an 8-bit scale. Range matched exactly. The hybrid adds two full-size surfaces and transfers per frame, 29.5 MB of logical image payload at 1440p. Physical bus traffic was unmeasured. Reject this boundary for shipping. The result leaves a unified WebGPU renderer open. All three missed the experimental 12 ms p99 and 20 ms p99.9 thresholds. The long isolated stalls deserve a separate trace.

## Radeon 780M, 1920 × 1080, 48 peers

Initial walk p99 was 31.3 ms stock, 32.7 range, 33.0 depth, 31.7 range plus depth and 32.9 fine. Range skipped 71.1% of eligible triangles, with 242,304 bytes of box and command arrays built in 68.2 ms cumulatively. Fine skipped 73.4% with 956,928 bytes and about 500k submitted ranges versus 294k. Both matched the square exactly. Depth changed 828 channels with a peak difference of 55 and depth plus range changed 825. Reject reordering. Finer chunks add work for little extra rejection. Early solo Radeon runs with a narrower eligible material set gave 15.2 ms p99 stock and 14.3 ms range. Their maxima were 366 and 417 ms. A triangle counter alone would have overstated the win.

### Paired warm market results

Each pair shows disabled → enabled, using the median of four block percentiles per setting. Walk columns are separate trials with the feature enabled. All paired comparisons include the same animation and shadow cadence. Walk timings include entering the dense crowd from outside the square. Warm blocks look directly into the square.

| Path | Walk p50 / p99 | GL p99 | Warm frame p50 | Warm frame p99 | Warm submission p50 |
|---|---:|---:|---:|---:|---:|
| Direct | 8.6 / 31.2 | 13.55 | 17.25 → 16.80 | 33.35 → 33.40 | 10.35 → 10.25 |
| Direct + range | 8.0 / 30.9 | 12.48 | 16.00 → 16.40 | 33.35 → 33.30 | 10.35 → 10.75 |
| Range | 7.7 / 31.3 | 14.42 | 16.95 → 16.25 | 33.40 → 33.65 | 10.70 → 10.75 |
| Rig | 8.7 / 30.4 | 12.24 | 16.40 → 15.20 | 33.45 → 32.80 | 10.45 → 9.70 |
| Rig + bounds | 8.9 / 32.4 | 13.97 | 18.30 → 15.85 | 33.45 → 33.00 | 11.55 → 9.80 |
| Direct + range + rig + bounds | 8.2 / 30.1 | 12.62 | 16.20 → 15.45 | 33.20 → 33.05 | 10.35 → 10.25 |

All 24 paired same-pose comparisons matched every channel with zero reported GL errors. The combination improved the walk median relative to direct alone. It could not sustain the proposed 20 ms p99 target. The rig-only warm submission result also shows how adding more optimizations can cost part of an existing gain.

The direct implementation issued 277,604 depth and 445,128 lit draws through the walk endpoint. Its warm submission reduction was only 0.10 ms. Switching to a parallel set of driver internals for this result would impose a large maintenance burden for a solo developer. Range is more attractive for preserving work as content grows, but camera culling still tests each block and uploads full meshes. A compiled spatial hierarchy should cluster triangles only where it can preserve material order, then allow independent local reads and selective residency.

Across 49 imported characters, 343 component bindings could reuse another skeleton on the same character. This count includes hidden clothing. The paired control restores individual palettes for the same pose. Shared palettes preserve a separate mixer, grip, equipment, and motion per person. Bounds rejected 2,783 of 29,498 tested roots in the rig plus bounds walk. Four camera angles exercise a limited set of poses. Retain the palette equivalence test as the prerequisite for sharing, and prefer bounds computed from authored clips and attachments over a fixed radius.

The palette series also logs frame counts exceeding 16.67, 33.33 and 100 ms in that order. Its CPU slices follow the existing application trace in order of stream, residency pump, place step, scene preparation, render including dialogue, and draw count. These omit earlier simulation and animation work. For the rig walk alone 116 of 2,307 frame intervals exceeded 16.67 ms and three exceeded 100 ms. Render time reached 398 ms while the GL timer p99 was 12.24 ms. These measurements cannot attribute the worst frame to a specific shader, upload or collection.

### Doubling the market population

Both 1080p walks received 96 remote players. The stock walk averaged 92.1 FPS with 31.9 ms p99 and the rig plus bounds walk averaged 91.4 FPS with 33.0 ms p99. The latter reused 679 component bindings across 97 characters. The square matched exactly at 4,722,835 submitted triangles and 948 draws including the forced shadow pass. GL p99 moved from 19.14 to 18.02 ms. Frames above 33.33 ms rose from 10 to 13. End-of-run summed browser working sets were 2.45 and 2.54 GB, including shared pages potentially counted multiple times. The experiment retains the original palettes for A/B switching. Treat this as a test-process observation. Two short runs establish no memory advantage.

The 48-peer stationary benefit failed to predict a 96-peer traversal win. Keep palette sharing as a narrowly scoped candidate. Require multiple density and movement trials before adopting it. Prioritize reducing the number of independent character submissions and measuring animation and driver stalls separately. Reusing buffers and reducing triangle work alone did not solve the observed tails.

## Replication inside Link.Frame

The existing authority creates the journal, nearby state and extra view, serializes the whole dictionary to a string to compare it to the last view, and then escapes the string in another serialization. The experiment replaces those two serializer calls in a separate build. A per-session F# encoder writes individual top-level fields into reusable UTF-8 scratch storage, retains changed bytes, and uses alternating equality tokens for the original refresh branch. A new key set forces a new baseline. The final writer emits ordinary events and raw JSON members under `vi` (full) or `vd` (replacement fields). At most 49 partial messages precede a new baseline. A new Link starts fresh. The simulation thread owns the scratch space and the five-entry outbox gets detached byte arrays. The installed client clones the reconstructed view before passing it to gameplay so later UI writes cannot alter the baseline.

This is an experimental wire variant confined to test/bench. It still constructs and serializes all candidate field values, including nested arrays. It eliminates the UTF-16 view and repeated escaping. It carries the ordinary catalogue. The versioned catalogue and finer keyed deltas of the previous study remain independent comparisons. The F# assembly uses a weak session key. Peak field cache and scratch capacity follow the largest view until collection. No host-side lease pool was introduced.

The test runs through the existing TCP shaper, directly to the .NET WebSocket. Each case uses a new process. No application encoder or compression runs between the test clients and the authority. 72 moving connections, 22 measured seconds, 120 ms configured RTT with jitter, 85,000 B/s downstream and 12,000 B/s upstream per player. Twelve planned reconnects per run. Throughput is delivered TCP payload including WebSocket framing per connected player-second. Queueing and disconnects bias the delivered rate downward. Acknowledgements cover received replies. Live host metrics are cumulative five-second samples including initialization, reported at the last sample.

| Run | Down KB/s | Ack p99 ms | Rejoin p95 ms | Ready at end | Host p99 ms | Deadlines |
|---|---:|---:|---:|---:|---:|---:|
| Stock 1 | 58.90 | 3,900 | 877 | 72 | 60.46 | 1 |
| Fields 1 | 22.08 | 325 | 714 | 72 | 70.60 | 1 |
| Fields 2 | 21.56 | 323 | 706 | 72 | 63.20 | 1 |
| Stock 2 | 56.29 | 5,313 | 789 | 67 | unavailable | unavailable |

All planned rejoins succeeded. Five additional sockets closed unexpectedly in the last stock run. Its readiness assertion stopped the runner after it saved the client results. The updated runner records pressure failures. The first stock and both field runs completed a separate 96-resident, seeded 300-tick spread test. Outgoing bytes fell from 6,076,303 to 2,760,515 and 2,767,267. Tick p99 was 45.41, 36.68 and 42.42 ms respectively with zero misses. Process CPU seconds were 11.55, 11.47 and 11.19, and gen 0 collections 32, 30 and 31. Different live paths limit inference. The strong benefit is traffic and response under load. CPU savings remain uncertain and every live case with retained host samples exceeded the deadline objective.

An independent verification run reconstructed each frame inside the authority, comparing the view against full serialization and events against the source frame. It passed the 12-resident spread and 12-client live exercise with two reconnects. Clients decoded 22 full and 630 partial views. An earlier eight-player co-op exercise ran 63,940 ticks, killed five shared enemies for 40 credits and verified persisted progression after reconnect. The game trial and direct replication tests use isolated saves.

A separate integrated browser test paired direct draws and ranges with the verified field authority. It completed Bank Walk initiation and the walk with 14 reconstructed views through the walk endpoint, 313 verified carrier messages by teardown and zero HTTP asset requests to the host. A local launcher forwarded unchanged frames in plain mode. Square readback matched exactly. This tests the normal gameplay entry point as well as the direct bot transport.

## Reproduction

Use the staged archive recipe in [the installed runtime report](Runtime_Playable_Comparison.md), starting with this research commit for tools and the control revision for gameplay inputs. Keep the default bench host and complete capture and shoreline installation there. Use PowerShell 7 with Node 24, Edge, Three 0.187.0 and Playwright Core 1.66.1. Run profiling suites sequentially. The following commands start in the exported Lowmark folder with the same environment variables as the earlier report.

```powershell
foreach ($engine in 'range','range-fine','depth','range-depth','direct','direct-range','gpu','rig','rig-bounds','direct-range-rig-bounds') {
    node tools/playable/install.mjs install --variant shore --engine $engine --index ".work/installed/$engine.json"
}
node tools/playable/trial.mjs --glb --gpu-timing --memory --crowd 48 --variants shore,range,depth,range-depth,range-fine --out .work/market
node tools/playable/trial.mjs --glb --gpu-timing --gpu high-performance --size 2560x1440 --variants gpu,shore,range --out .work/rtx
node tools/playable/trial.mjs --glb --gpu-timing --memory --paired --crowd 48 --variants direct,direct-range,range --out .work/paired
node tools/playable/trial.mjs --glb --gpu-timing --paired --crowd 48 --variants rig,rig-bounds,direct-range-rig-bounds --out .work/palettes
node tools/playable/trial.mjs --glb --gpu-timing --memory --crowd 96 --variants shore,rig-bounds --out .work/dense
node tools/playable/launch.mjs --index .work/installed/direct-range.json --wire delta --port 47502
```

Open the printed address with `/?body=glb` for manual play. Substitute any installed index. Stop the launcher before reusing the port. The WebGPU experiment requires a working adapter. To build and profile the test authority, use a disposable test save directory in the same export. The runner uses port 47503 and a random seed identity.

```powershell
./tools/playable/authority/build.ps1
node tools/playable/authority/run.mjs
node tools/playable/authority/run.mjs --verify
```

The test build uses the available .NET SDK 8.0.318 and locally installed Mono.Cecil (SHA-256 B1CE8D9672DD3B442869BE79FEBDE207A2A05BEE403D2F741EB4B046CA639285). The build script accepts SDK and Cecil paths. LAB_DOTNET selects the executable for the runner. The binary rewrite is disposable research instrumentation. Production integration would use typed calls at the two host sites and explicit client version negotiation.

For the integrated browser case, create the matching pack and launch a field host in the first terminal. Start from the same disposable fixture prepared above.

```powershell
node tools/playable/install.mjs install --variant shore --engine direct-range --fields --index .work/installed/bridge.json
$env:LOWMARK_PORT='47503'
$env:LOWMARK_BIN='.work/field-host'
$env:VERIFY_FIELDS='1'
./tools/host.ps1 -Run test seed 0000000000000000000000000000b048
./tools/host.ps1 -Run test
```

Use another terminal for the client.

```powershell
$env:LOWMARK_PORT='47503'
$env:TRIAL_RUN='test'
$env:ID='0000000000000000000000000000b048'
node tools/playable/trial.mjs --variants bridge --fields --glb --gpu-timing --out .work/bridge
node tools/playable/launch.mjs --index .work/installed/bridge.json --wire plain --port 47502
```

Technical references consulted for API behavior on 1 January 2027 include [MDN multi-draw](https://developer.mozilla.org/en-US/docs/Web/API/WEBGL_multi_draw), [MDN external image copy](https://developer.mozilla.org/en-US/docs/Web/API/GPUQueue/copyExternalImageToTexture) and [Microsoft Utf8JsonWriter](https://learn.microsoft.com/en-us/dotnet/api/system.text.json.utf8jsonwriter.writerawvalue?view=net-8.0). These are reference links only. SDK, Cecil and third-party libraries stay local. All measurements are from the staged experiments.
