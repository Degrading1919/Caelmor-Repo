# Lowmark playable runtime comparison

## Result

The new launcher experiment runs the playable Lowmark client from loose host files or from a locally installed indexed archive. The archive can contain procedural authored modules or compiled Greyharrow geometry. A standalone Rust reader can serve the same archive. Every variant used the stock authoritative host and the same gameplay, rendering materials, lighting, effects, camera and world layout. The tested build was exported from [`7011a2f6`](https://github.com/Degrading1919/Caelmor-Repo/commit/7011a2f6a4c321f47f9e7fc0fd1efaa1197d4f8f) in the designated checkout. Existing in-progress work stayed outside the control.

Compiled shore geometry was the best first use of the installer in these tests. It reached Greyharrow residency about 1.2 seconds earlier than installed procedural generation in the initial pair. Compiling the town as well increased prefetched geometry from 6.9 to 52.7 MB and recovered little additional time. The larger authoring-to-runtime split is now playable and verifiable, with enough evidence to reject loading the entire compiled town as the default unit. The strongest network result combined a view delta, an installed catalogue and ordinary compression over live sockets.

## Playable slice and parity

The fixture starts beside Tamsin from a fresh test identity cloned from an authority-seeded, completed True Line checkpoint. The recorded fixture changes the starting coordinates and owner only. The existing checkpoint loader validates legal ground and state. The browser starts The Bank Walk through the normal authoritative input and then walks to the square. It verifies the resulting quest flag and the final authoritative position. Each run uses a fresh browser context. The host, world and quest logic are the same across all modes.

The compiler captures two shore meshes and 11 static Greyharrow groups from the real authored scene, alongside 28 cutaway building boxes and three authored lamp descriptions. The compiled path recreates the meshes using the existing ground, water, contact shade, lighting and shared kit materials. Quest objects, residents, floor rules, cutaways, player movement and camera remain live. The scene rebuild uses one generator slice at a time. Prefetch begins on approach, serves the data by package entries, caps the cold-start wait at three seconds, and has the procedural recovery path when data is unavailable. Successful installed trials recorded zero compiled misses.

All quiet playable alternatives passed the Bank Walk and walk checks with zero collected browser errors. The raw compiled variants matched the control's sampled geometry attributes, render flags, materials and transforms exactly. The indexed variant compared the expanded triangle-corner data against the unindexed render path and matched the original attribute bits and order. The browser screenshots include independently advancing water, lights and actors. The buffer comparison tests geometry equivalence separately from those time-varying effects.

## Installer and local storage

An installation index maps authored URLs to byte ranges in immutable local blobs. Each entry has its own identity or gzip representation. The browser runs the regular module graph and asset loading over a loopback reader. Existing installed bytes stay mounted when a new index refers to the same content. The installer rehearsal changes one source file, writes a new blob, and publishes a new index while the old files remain readable. It leaves 106 of 107 entries at exactly the same offsets and identities.

| Installation | Entries | Uncompressed MB | Installed MB |
| --- | ---: | ---: | ---: |
| Procedural | 92 | 7.36 | 2.55 |
| Compiled shore | 96 | 14.28 | 6.00 |
| Compiled shore and town | 107 | 60.07 | 13.80 |
| Compiled shore and town, raw | 107 | 60.07 | 60.07 |
| Compiled shore and indexed town | 107 | 57.04 | 15.53 |

The patch rehearsal needed **12,666 bytes of new pack data** and a **27,076-byte index** for a change to one compressed module. It verified that both old and new package indices could still resolve all unchanged entries. This measures the prototype's append-only rule with one edit. It leaves long-term reclamation, distributed updates, signatures and install rollback outside the experiment.

The installed modes fetched **zero HTTP asset bytes from the authority** on the seeded route. The stock mode fetched 3.97 MB. A new unseeded browser receives its session cookie from the authority before serving the local page. World modules, geometry and catalogue data use the installed reader. The experimental socket forwards input and authoritative messages to the existing host, using its normal session authentication. A separate launch-command smoke on the RTX rendered all three towns with zero browser errors. It served 86 local asset requests and reused the installed catalogue.

The Rust and Node readers returned the same SHA-256 for 96 deterministic random 64 KiB ranges in four-request batches from the same raw pack. Batch p95 was **16.16–17.07 ms** for Rust and **16.22–16.56 ms** for Node in this warm-cache loopback comparison. Median varied substantially by run order. The Rust executable also served two full playthroughs behind the same local frontend gateway. Its first browser test undercounted chunked HTTP transfers through a content-length assumption. Counting actual body bytes on the repeat measured **12,512,750 installed bytes**, matching Node. Its performance overlapped Node at playable frame and residency scales. This gives little reason to require a native launcher process for performance at the current package size.

The package and reader experiment used the same principles underlying independent update chunks and indexed archive ranges. The application should choose storage granularity for patching and package loading independently from GPU draw or residency granularity. [SteamPipe pack guidance](https://partner.steamgames.com/doc/sdk/uploading?language=english) · [Unreal Zen Loader](https://dev.epicgames.com/documentation/unreal-engine/zen-loader-in-unreal-engine) · [Microsoft DirectStorage](https://github.com/microsoft/DirectStorage)

## Rendering and traversal

Headless Edge used the physical Radeon 780M at 1920×1080. Residency duration starts from the browser page probe. Frame statistics include browser scheduling and use its callback clock. Launches use fresh browser contexts and warm host, driver and OS caches. The primary runs are a short comparison of alternatives, with selected follow-up repetitions and GPU timestamps. Stock uses the original JSON socket while installed clients use the experimental delta carrier. Storage attribution follows the measured asset paths. The cold-start timing comparison also includes that transport difference.

| Mode | Greyharrow resident, seconds | Maximum measured generator slice, ms | Playable walk p99, ms |
| --- | ---: | ---: | ---: |
| Stock loose from host | 9.49 | 75.6 | 14.0 |
| Installed procedural | 9.52 | 71.1 | 13.9 |
| Installed compiled shore | 8.31 | 73.6 | 13.8 |
| Installed compiled shore and town | 9.01 | 64.4 | 13.4 |
| Installed compiled shore and town, raw | 8.33 | 73.4 | 13.5 |

The first full gzip build prefetched 52.7 MB of expanded buffers and took 691 ms to fetch and decode them in the browser. Raw took 601 ms and sent far more bytes over local HTTP. Browser private commit at the first ready sample was about 2.06–2.14 GiB across these tests. The evidence records process snapshots and driver-reported GPU allocations as distinct measurements. Cold-start frame maxima were 1.59–1.82 seconds across the matrix, far above the measured generator slice maxima. The cause of the long startup interruption remains unresolved.

In the GPU-timed follow-up, the indexed compiled variant reduced geometry vertices across 61 meshes from 1,039,401 to 915,226. Its walk measured 6.04 ms median and 8.90 ms p99 GPU work, versus 6.15 and 9.65 ms for the ordinary compiled buffer path. The same revision reduced uncompressed bytes but **increased** installed gzip bytes by 1.72 MB because of the new index streams. Rust and Node remained approximately 8.8–8.9 seconds to residency for the unchanged compiled archive. The observed benefit of vertex welding is too small to justify that particular package encoding as a default. A content compiler can choose the encoded representation per asset while keeping exact drawing order and scene semantics.

A follow-up put 48 real remote player sessions into the square. The local player rendered the shipped female GLB, interacted with Tamsin and walked into range of all 48 peers. The installed procedural and compiled-indexed modes completed the same route. Their walk frame p99 was **31.5 and 31.0 ms**, with GPU p99 of **12.89 and 12.11 ms**. Greyharrow reached residency in 9.45 and 9.53 seconds. This is a substantially denser cluster of live actors than the authored settlement normally contains. Both steady-state performance and cold readiness remained similar under this workload.

The stock frame also ran through a WebGPURenderer compatibility probe on the RTX. Both its native WebGPU and WebGL fallback backends failed first in the residency code's renderer-specific `info.programs` diagnostic. Supplying a diagnostic-only adapter advanced both to the ready signal and exposed `ShaderMaterial` incompatibility warnings. Those frames fail the production visual gate. The next backend comparison needs a real material and effects port. The standalone WebGPU renderer from the earlier lab remains a separate candidate. [Three.js renderer migration guide](https://threejs.org/manual/pages/webgpurenderer)

## Live replication

The original host already restricts peers to a 24 m radius, sends position changes, and refreshes stale clients. The experimental relay accepts only local test sessions and operates after this authority decision. A client can reconstruct an omitted catalogue from its installed package if the authority catalogue matches exactly. The relay can represent a changed view against the last view delivered on that ordered socket, including keyed membership changes. It rebuilds exactly the original semantic fields, including presence, private state, one-shot events and membership. Reconnect creates new history and full frames arrive periodically. For each forwarded authority message the test compares the reconstructed view and frame fields with the original.

Transport measurements use real WebSockets through a bidirectional TCP pacer. The pacer shapes the bytes after WebSocket framing and compression. Each browserless player sent movement inputs around the live Landing, and a selected cohort disconnected and reconnected through the same authority. The host's original JSON serialization remains in the experiment. Bandwidth reductions below refer to the client leg, and they cannot be credited as reduced host CPU or host-to-relay traffic.

| Live carrier at 72 clients, 120 ms RTT, 45 KB/s downlink | Measured TCP down bytes per client-second | Input ack p50 / p99 ms | Rejoin p95 ms |
| --- | ---: | ---: | ---: |
| Plain JSON | 42,757 | 10,044 / 17,007 | 1,244 |
| Known catalogue and view delta | 14,505 | 244 / 468 | 828 |
| Deflate alone, fresh context per message | 13,466 | 236 / 355 | 555 |
| Known catalogue, view delta and deflate | 5,647 | 225 / 301 | 432 |

All 72 clients were ready at the end of every test. All 12 planned reconnects per trial succeeded, with zero unexpected closes or frame verification failures. The plain sender offered about 60.9 KB/s per client to a 45 KB/s link. The excess accumulated in send queues, and the measured downstream rate reflects the paced delivery. The combined mode verified 23,974 frames and sent 5,545 changed views as deltas. It replaced the catalogue on 84 joins and rejoins with references to installed data. Offered original bytes differed somewhat across the live runs as the bots' actions and relative positions changed. The relay records offered, encoded and paced TCP bytes separately.

Each socket retains one writer buffer until the WebSocket library acknowledges send completion. Pending source strings count towards a finite per-socket queue. The fault run imposed a 4 KiB queue cap and a 35 B/s send rate, observed close code **1013** on the oversized authoritative update, and reconnected the same test player through a fresh socket. The client recovered through normal full state and a new catalogue reference. This run exercised the queue's admission limit. The saturated plain 72-client run separately showed how long delays accumulate on a bounded TCP bridge even while sessions stay connected. [Previous offline shared-buffer experiment](Runtime_Architecture_Frontier.md)

### Tighter link

At 96 clients on a 22 KB/s downlink with 160 ms RTT, all three carriers completed 16 planned reconnects and finished with 96 ready sessions. The persistent-context compressor retains a separate compression history for each socket. Its success confirms that the application delta and compressor act on much of the same redundancy.

| Carrier | TCP down bytes per connected client-second | Ack p50 / p99 ms |
| --- | ---: | ---: |
| Deflate with a fresh context per message | 16,864 | 716 / 3,978 |
| Deflate with a persistent per-socket context | 6,447 | 290 / 401 |
| Installed catalogue and view delta, fresh-context deflate | 7,098 | 296 / 374 |

Two additional 90-second runs used separate replay processes and 72 clients under the tighter link. Both finished with 72 ready clients and 36 successful reconnects across three waves. Persistent deflate delivered 4,998 bytes per client-second at 375 ms acknowledgement p99. Delta plus fresh-context deflate delivered 5,982 bytes per client-second at 365 ms p99. Combined relay, proxy and bot process CPU was 34.88 and 28.72 seconds respectively, with 299 and 272 MB final working sets. These measurements cover the whole replay process. They cannot isolate compression state memory from the simulated clients or the TCP proxy. The installed-catalogue variant reused its packaged catalogue 108 times. Both runs recovered from the deliberate queue fault.

The final tight-link pair combined view deltas and persistent compression. Both modes finished with all 96 clients ready after 16 planned reconnects. Adding the installed catalogue and view delta reduced delivered bandwidth from **6,398 to 5,014 bytes per client-second**. Ack p99 ran at **414 and 375 ms**, and rejoin p95 at **942 and 684 ms**. Aggregate startup downstream bytes were 943 KB and 393 KB. The combined mode verified 28,780 frames and reused the catalogue 112 times. The original host offered approximately 58 and 83 KB/s per client during these two live trials, reflecting different view-update cadence. The comparison measures the two running systems under the same bot activity and link constraints. It cannot isolate each codec's compression ratio on an identical underlying byte trace.

A client advertising a deliberately stale catalogue identifier received the original catalogue and reached authoritative play. That check covers catalogue invalidation on a new session. It leaves world-version negotiation and rollback for the production integration.

## Decisions and remaining gates

Keep the locally installed package path and select the geometry compilation boundary per measured scene. Shore-only preparation performed best relative to its bytes in this slice. Full town compilation can be useful if the chunks are smaller and residency loads on demand. A port of one complete material family can be judged against this playable scene. Long cold-start gaps, storage with a cold OS cache, broader hardware, unique streaming regions, and compatibility between installed world versions remain open.

Keep persistent compression as a strong low-complexity control. Adding the installed catalogue and per-view deltas showed further savings in the final 96-client pair. A production integration needs an authority-side implementation or placement decision, a negotiated package release ID, and a longer soak with stale packages and representative gameplay load. Measure the costs of producing the original view and the new view delta together before choosing where the encoder belongs.

## Run the playable comparison

From the repository root in the designated checkout, create a disposable export of the committed inputs. This keeps current art and gameplay edits out of the comparison. Use a fresh directory name for another install.

```powershell
$fixture = Join-Path (Get-Location) 'CODE/Prototypes/Lowmark/.work/installed-runtime-lab'
if (Test-Path -LiteralPath $fixture) { throw 'Choose a fresh experiment staging directory.' }
New-Item -ItemType Directory -Path $fixture | Out-Null
$inputs = @(
    'CODE/Prototypes/Lowmark/Host', 'CODE/Prototypes/Lowmark/core',
    'CODE/Prototypes/Lowmark/kit', 'CODE/Prototypes/Lowmark/layout',
    'CODE/Prototypes/Lowmark/locations', 'CODE/Prototypes/Lowmark/tools',
    'CODE/Prototypes/Lowmark/deploy', 'CODE/Prototypes/Lowmark/index.html',
    'CODE/Prototypes/Lowmark/package.json', 'CODE/Prototypes/Lowmark/package-lock.json',
    'CODE/Prototypes/Whisperflow', 'CODE/Prototypes/LandingLive/walkable.bin',
    'CODE/Systems', 'DESIGNS/Networking & Persistence',
    'DESIGNS/Templates & Schemas/GameplayContent.schema.json',
    '04_CONTENT_PRODUCTION/Quests/LowmarkGameplay.json',
    'CODE/Scripts/terrain_generation/lowmark_controls.json',
    'MEDIA/Maps/Lowmark_Terrain/Local_Refinement/composite_regional_height.npy'
)
$export = Join-Path $fixture 'inputs.tar'
git archive -o $export HEAD @inputs
if ($LASTEXITCODE) { throw 'Could not export the committed inputs.' }
tar -xf $export -C $fixture
if ($LASTEXITCODE) { throw 'Could not extract the committed inputs.' }
Set-Location (Join-Path $fixture 'CODE/Prototypes/Lowmark')
```

Keep build artifacts and test saves within the export. `tools/stage.py` supplies the installed browser assets. The experiment uses Node 24, Edge, and the existing Playwright package. The native reader uses the Rust MSVC target and Windows Build Tools in these measurements. Tool dependencies are pinned in the npm and Cargo lockfiles.

```powershell
npm ci
npm ci --prefix tools/playable
./tools/build.ps1
py tools/stage.py .work/bin
./tools/host.ps1 -Run bench seed 0000000000000000000000000000b047
./tools/host.ps1 -Run bench
```

Use a second terminal against the same isolated authority.

```powershell
$env:TRIAL_RUN = 'bench'
$env:ID = '0000000000000000000000000000b047'
node tools/playable/install.mjs capture
node tools/playable/install.mjs install --variant procedural
node tools/playable/install.mjs install --variant shore
node tools/playable/install.mjs install --variant compiled
node tools/playable/install.mjs install --variant compiled-indexed
node tools/playable/install.mjs install --variant compiled --raw --index .work/installed/compiled-raw.json
node tools/playable/install.mjs install --variant compiled --index .work/installed/compiled-patch.json --previous .work/installed/compiled.json --patch-rehearsal
node tools/playable/launch.mjs --port 47502 --index .work/installed/shore.json --wire delta-deflate
```

Open the printed localhost address to play. A second `launch.mjs` on a different port with no `--index` gives the loose-file control against the same authority. The automated trial creates new disposable identities so its starting geometry, authored positions and quest state are repeatable. Socket trials should run separately from graphics profiling.

```powershell
node tools/playable/trial.mjs --memory --variants stock,procedural,shore,compiled,compiled-raw --out .work/playable-final
./tools/playable/native/build.ps1
node tools/playable/native-trial.mjs .work/native-target/release/caelmor-installed-reader.exe .work/native-playable
node tools/playable/render-probe.mjs .work/playable-renderer-gate.json
node tools/playable/trial.mjs --gpu-timing --memory --crowd 48 --glb --variants procedural,compiled-indexed --out .work/playable-market
node tools/playable/net-trial.mjs --players 72 --seconds 32 --modes plain,delta,deflate,delta-deflate
node tools/playable/net-trial.mjs --players 96 --seconds 28 --down 22000 --up 9000 --rtt 160 --jitter 35 --modes deflate,deflate-context,delta-deflate --out .work/playable-net-tight
node tools/playable/net-trial.mjs --players 72 --seconds 90 --waves 3 --down 22000 --up 9000 --rtt 160 --jitter 35 --modes deflate-context --out .work/playable-soak-context
node tools/playable/net-trial.mjs --players 72 --seconds 90 --waves 3 --down 22000 --up 9000 --rtt 160 --jitter 35 --modes delta-deflate --out .work/playable-soak-delta
node tools/playable/net-trial.mjs --players 96 --seconds 28 --down 22000 --up 9000 --rtt 160 --jitter 35 --modes deflate-context,delta-deflate-context --out .work/playable-net-combined
```

[Recorded playable, storage and network measurements](../Evidence/runtime_playable_comparison.json) · [Matched captures](../Evidence/runtime_playable_comparison.jpg)
