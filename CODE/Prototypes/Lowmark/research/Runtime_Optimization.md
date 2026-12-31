# Lowmark runtime optimization

## Scope and control

The build under test came from [`e5e68f95`](https://github.com/Degrading1919/Caelmor-Repo/commit/e5e68f95a6e4dfe63ace14e40f17de8ca4ec0a76), the synchronized `main` at the start of the investigation. The designated checkout had 31 tracked working-copy modifications, including the main client loop, host sources and quest content, alongside untracked art and design work. Build and deployment inputs were exported from the commit into disposable Lowmark staging. The client used the lockfile versions already installed locally. The host reused its existing generated compatibility input for the resource-node implementation, derived from the tracked source by replacing its Unity vector import with the .NET vector alias. All player saves used for measurements belonged to the staged test host. The earlier harness and residency changes were cross-checked against the [architecture and trial record](https://github.com/Degrading1919/Caelmor-Repo/commit/836a47690bf186ebeb9824008072d57aa197444d) and the [staged residency change](https://github.com/Degrading1919/Caelmor-Repo/commit/f41989ee45454306f7a5ad441383add2b91b27d1).

The [Director decision](../../../../00_ADMIN/Reference/Caelmor_Architecture_Decision.md) records Three.js and standalone .NET as the preferred production candidate and gates formal Unity retirement on Director approval. The current Lowmark implementation runs Three.js r187 with WebGL 2 and a .NET 8 ASP.NET Core host. The host owns navigation, gameplay state, progression, saves, and 10 Hz simulation. The client and host read the same layout output. Location generators assemble visual scenes. The client batches repeated geometry, uses a fixed light pool, and builds, compiles, stages, parks and releases resources over multiple frames. Presentation, world cutaways, interaction picking and lighting use the same live client.

## Measurement method

- Windows laptop with a Ryzen 9 270, 8 physical cores and 16 threads, 31.3 GiB RAM, Radeon 780M and RTX 5070 Laptop GPU. The machine was on AC with the Silent power plan. Edge launched headless through Playwright 1.66.1 and ANGLE D3D11. Each result records the renderer string to establish the adapter used. Browser DPR is 1 and the stock benchmark disables VSync and the frame-rate limiter. Frame intervals come from the browser callback clock.
- Test identities originated from the host seed command. The stationary views use Opus's fixed plates. The comparison sweeps use the historical waypoint order for matched evidence. The layout stores the Landing road from the ferry to Brookhollow. The historical harness reversed it and caused backtracking. The tools now orient routes from the entry point and provide `--legacy-route` to reproduce the comparisons. The 32 m/s and 50 m/s ghost runs stress residency and are faster than gameplay. A fresh browser context starts each paired run. The return leg reuses its session and can rebuild dropped locations. Experimental sweeps disable the Chromium shader disk cache and retain the driver and OS file caches. Background applications stayed open, and thermals were spot-checked, so small differences within run-to-run variance are inconclusive.
- A client CPU frame sample sums the recorded synchronous stream, build, stage, update and render-submission phases. It excludes browser scheduling and other callbacks. Coarse residency timestamps cover elapsed build, compile and stage events. Per-call submit timings include any synchronous driver work. WebGL timer queries, when supported, sample GPU work asynchronously and discard disjoint measurements. These diagnostic runs are separate from the primary frame-pacing comparison. [WebGL timer-query specification](https://registry.khronos.org/webgl/extensions/EXT_disjoint_timer_query_webgl2/)
- Renderer counts describe live geometries, textures, shader programs and the recorded rendering counters. JavaScript heap is a browser estimate. Windows process working set and private committed bytes are separate. WDDM counters, where available, report browser-process allocations by adapter, including resources outside Caelmor's scene. The harness counts Three.js render submissions. A submission can contain more than one physical GPU pass.
- Host tick samples measure execution on the simulation thread. Real sockets also record delayed acknowledgements, payload throughput, joins and persistence. The synthetic spread tests advance 300 measured ticks continuously, with socket transmission outside the measured workload. The host logs tick, path, save and runtime health independently of the renderer.

## Reproduce from Lowmark

```powershell
npm ci
./tools/build.ps1
./tools/host.ps1 -Run bench seed 0000000000000000000000000000b003
./tools/host.ps1 -Run bench seed 0000000000000000000000000000b019
./tools/host.ps1 -Run bench seedmany 30
./tools/host.ps1 -Run bench
```

Run benchmarks in a second terminal against a dedicated disposable benchmark host. Use the same `LOWMARK_PORT` on the host and the client when overriding the default.

```powershell
$env:TRIAL_RUN = 'bench'
$env:ID = '0000000000000000000000000000b003'
node tools/bench.mjs .work/runtime-views views --gpus low-power,high-performance --sizes 1920x1080,2560x1440
node tools/hitch.mjs .work/runtime-control --gpu low-power --size 1920x1080 --speed 50 --legacy-route --no-shader-disk-cache --screenshots
node tools/hitch.mjs .work/runtime-shared --gpu low-power --size 1920x1080 --speed 50 --legacy-route --no-shader-disk-cache --policy shared
node tools/hitch.mjs .work/runtime-small --gpu low-power --size 1920x1080 --speed 50 --legacy-route --no-shader-disk-cache --policy small
node tools/hitch.mjs .work/runtime-combined --gpu low-power --size 1920x1080 --speed 50 --legacy-route --no-shader-disk-cache --policy combined
node tools/hitch.mjs .work/runtime-shore-slices --gpu low-power --size 1920x1080 --speed 50 --legacy-route --no-shader-disk-cache --shore-slices
node tools/hitch.mjs .work/runtime-combined-shore --gpu low-power --size 1920x1080 --speed 50 --legacy-route --no-shader-disk-cache --policy combined --shore-slices
node tools/hitch.mjs .work/runtime-profile --gpu high-performance --size 2560x1440 --speed 50 --legacy-route --no-shader-disk-cache --gpu-timing --process-memory --cpu-profile --gc-trace
node tools/runtime-shore.mjs .work/runtime-shore-binary low-power
node tools/runtime-shore.mjs .work/runtime-square low-power --square-slices
node tools/hitch.mjs .work/runtime-packed --gpu low-power --size 1920x1080 --speed 50 --legacy-route --no-shader-disk-cache --packed-line
node tools/hitch.mjs .work/runtime-square-packed --gpu low-power --size 1920x1080 --speed 50 --legacy-route --no-shader-disk-cache --square-slices --packed-line
node tools/runtime-line.mjs .work/runtime-line.json
node tools/runtime-minimap.mjs .work/runtime-minimap .work/legacy-minimap.js core/ui/minimap.js low-power
node tools/smoke.mjs .work/runtime-smoke.png --size 1920x1080 --towns
node tools/char/lab/lab_suite.mjs cost --bodies ref5k --wear steel --kinds bare,pieces,merged --counts 25,50,100 --rounds 2 --gpu low-power --out runtime
node tools/bench.mjs .work/runtime-soak soak --gpus low-power --sizes 1920x1080 --minutes 12 --bots 30 --legacy-route
$env:ID = '0000000000000000000000000000b019'
node tools/bench.mjs .work/runtime-journey journey --gpus low-power --sizes 1920x1080 --bots 30 --process-memory --minimap-probe
```

For server scaling, run `./tools/host.ps1 -Run bench spread 30` and repeat at 60, 120 and 150 simulated players. For real sockets, seed 150 players with `./tools/host.ps1 -Run bench seedmany 150`, set `SEEDED=1` and an `OUT` path, and run `node tools/netbots.mjs 150 120 60 25 25`. For clean independent comparisons, use fresh staged run directories and serial measurements.

For the stable-membership control, seed the separate host before it starts. Set `CHURN=0` and run `node tools/netbots.mjs 150 120 0 0 0`. In separate terminals, attach `dotnet-counters collect --process-id <hostPid> --format csv --output .work/runtime-host.csv --refresh-interval 1 --counters System.Runtime` and `dotnet-trace collect --process-id <hostPid> --profile cpu-sampling --duration 00:00:30 --output .work/runtime-host.nettrace`. The diagnostic tools used for the recorded run were both version `8.0.547301`.

The square transform targets the pre-change source in the pinned control. Reproduce it by staging that revision's client and host with this revision's benchmark tools. For the current integrated client, run `node tools/runtime-shore.mjs .work/square-parity low-power --verify-square Evidence/runtime_optimization.json` to compare the shore, square and roster hashes against the recorded procedural reference.

For the minimap comparison, save `CODE/Prototypes/Lowmark/core/ui/minimap.js` from the pinned control as `.work/legacy-minimap.js` and use the current file for the asynchronous side. The bench host can write metrics to the path selected by `BENCH_HOST_LOG` for separately launched scenarios.

## Hypothesis register

| Hypothesis | Control and isolated alternative | Decision evidence |
| --- | --- | --- |
| Build, compile, upload and disposal can overlap in the same frame | Stock residency ordering versus a 4 ms cooperative budget with round-robin priority and a minimum of one residency operation | Compare p99, p99.9, severe gaps, peak queue and reveal positions. The budget can overrun on a single indivisible operation. |
| First uploads monopolize frames | Stock adaptive staging versus capping the batch at four meshes with the existing byte and texture limits | Compare stage-submit tails, end queue and arrival state. |
| Shore generation has overlong generator steps | Same vertices and assembly order with more frequent generator yields | Compare build step and frame tail changes, with reveal timing and endpoint captures. |
| One Tower Square generator step accounts for most of the cold arrival gap | Original location, sliced paint and geometry, then sliced geometry with original paint | Compare frame tails and exact shore and square buffers and roster PNG. |
| A precompiled static payload can eliminate repeated shore geometry computation | Cold Greyharrow synthetic camera jump versus identical binary vertex and index buffers decoded into the same Three.js meshes | Compare byte-for-byte round trips, peak pump time, frame tails, load-to-resident, transfer size and endpoint captures. |
| Representation and upload pacing interact | Scheduling plus smaller batches, and scheduling plus smaller batches and shore slices | Compare all combinations with the isolated runs using the same route. |
| Spatial query arithmetic is worth precomputing | Existing line query versus packed segment scalars in JavaScript | Compare exact query results, isolated compute time and browser traversal tails with and without square slices. |
| A long Brookhollow generator step remains after the Square fix | Original household generation versus shorter geometry construction and recoloring slices | Compare exact household buffers and cold arrival, then test the legacy route with square slices integrated. |
| The real-client minimap can block on its GPU readback | Synchronous versus asynchronous readback over four fresh contexts in alternating order | Compare raw pixel equality, elapsed time until tile availability, synchronous call time and the long update count. |
| Draw submissions limit dense imported crowds | Real imported rigs plus steel equipment, comparing separate visible pieces with the lab's merged representation | Compare same-asset sides only. Bare bodies provide a workload reference. |
| Server load follows area density and movement planning | Existing deterministic spread at increasing player counts, real socket workload, and host phase counters | Check 100 ms deadlines, p99, path cost, serialization/fanout phase, save failures and memory trend before selecting a host change. |

## Initial baseline on committed Lowmark

| GPU and viewport | Landing FPS / p95 ms | Brookhollow FPS / p95 ms | Greyharrow FPS / p95 ms |
| --- | ---: | ---: | ---: |
| 780M at 1920×1080 | 70.0 / 27.5 | 96.3 / 11.8 | 115.9 / 11.3 |
| RTX 5070 at 2560×1440 | 136.2 / 10.1 | 182.0 / 6.6 | 164.6 / 8.0 |

| 32 m/s journey | Direction | p99 ms | Worst ms | Frames >100 ms |
| --- | --- | ---: | ---: | ---: |
| 780M at 1920×1080 | Out | 24.0 | 517.8 | 7 |
| 780M at 1920×1080 | Back | 19.1 | 367.1 | 2 |
| RTX 5070 at 2560×1440 | Out | 18.3 | 448.0 | 5 |
| RTX 5070 at 2560×1440 | Back | 16.0 | 187.9 | 1 |

The Landing stationary plate submitted roughly 530–540 calls and 1.85–1.87 million triangles. Both GPUs suffered large traversal gaps, with the longest outbound frame on each GPU dominated by the build pump. Greyharrow took 512.2 ms in one generator step on the 780M and 441.7 ms on the RTX. Brookhollow had roughly 180–204 ms synchronous build gaps. The 780M return leg also had a 352.8 ms staging-phase interval within a 367.1 ms frame. Opus's original smoke rendered all three towns with zero collected errors.

The updated harness repeated the stationary matrix. The six-second samples have limited p99.9 resolution. At under 1,000 frames the p99.9 estimate is effectively the worst frame in the sample.

| GPU and viewport | Landing FPS / p99 / p99.9 ms | Brookhollow FPS / p99 / p99.9 ms | Greyharrow FPS / p99 / p99.9 ms |
| --- | ---: | ---: | ---: |
| 780M at 1920×1080 | 76.0 / 31.4 / 224.6 | 110.2 / 14.6 / 370.5 | 119.6 / 12.6 / 14.3 |
| 780M at 2560×1440 | 53.9 / 37.8 / 292.6 | 77.3 / 29.7 / 561.2 | 95.9 / 31.9 / 58.0 |
| RTX 5070 at 1920×1080 | 131.1 / 13.9 / 74.6 | 203.9 / 7.3 / 12.7 | 183.4 / 9.5 / 12.5 |
| RTX 5070 at 2560×1440 | 136.9 / 11.7 / 74.7 | 195.4 / 7.9 / 11.7 | 183.9 / 8.4 / 12.8 |

Several long stationary gaps had only 6–13 ms of synchronous app work in the preceding trace frame. Browser scheduling, garbage collection, background load and driver stalls remain candidate causes. Isolate them with direct browser tracing before attributing the entire gap to the renderer.

The generated world JSON and height buffer were 158,362 and 80,352 bytes. The two shipped standard GLB bodies were about 1.10 and 1.11 MB on disk. The staged authored client trees included about 0.51 MB of core source, 0.36 MB of location source and 3.81 MB of kit sources and assets. These inventory sizes exclude Three.js and describe files staged for distribution. Actual browser transfer depends on which assets are requested, caching and encoding.

## Scheduling and upload experiments

Fresh Edge profile per row, Radeon 780M at 1080p, 50 m/s, one out-and-back pair, Chromium shader disk cache disabled. The faster stress route has less prefetch time than the 32 m/s reproduction. Percentiles are per leg.

| Policy | Out p99 / p99.9 / max ms | Back p99 / p99.9 / max ms | Frames >100 ms, out / back | Peak residency queue, out / back |
| --- | ---: | ---: | ---: | ---: |
| Control | 41.7 / 116.7 / 498.6 | 27.8 / 76.2 / 213.4 | 5 / 1 | 24 / 17 |
| Shared budget | 39.5 / 125.7 / 524.7 | 25.7 / 67.0 / 224.3 | 6 / 2 | 42 / 44 |
| Smaller uploads | 44.2 / 115.6 / 483.6 | 26.3 / 78.1 / 205.1 | 5 / 2 | 28 / 27 |
| Finer shore slices | 40.7 / 114.7 / 510.5 | 23.2 / 68.4 / 201.7 | 6 / 3 | 24 / 18 |
| Shared budget and smaller uploads | 39.4 / 117.7 / 500.0 | 23.4 / 63.1 / 198.6 | 5 / 1 | 46 / 48 |
| Shared budget, smaller uploads and finer shore slices | 38.7 / 115.4 / 514.1 | 25.3 / 75.7 / 220.6 | 5 / 3 | 54 / 49 |

Individual synchronous generator or driver calls exceeded the 4 ms cooperative budget. Combining budget and upload caps reduced the return p99.9 by 13.1 ms in this pair and nearly tripled the return residency queue. Smaller uploads delayed the first Greyharrow reveal by about 44 m along the camera path during the 50 m/s test. Finer shore slices alone left the worst outbound build slice above 500 ms. Adding them to the other two alternatives eliminated most of their return-leg benefit, increased the outbound queue again, and still produced a half-second gap. Keep these settings in the benchmark harness pending evidence of both stable frame pacing and timely residency.

A two-lap control repeated the same direction in one browser. The first and second outbound p99 fell from 39.6 to 19.2 ms, and frames above 100 ms fell from five to one. Their worst frames remained 509.0 and 469.7 ms. The two return legs ended with 519 live geometry objects, 56 textures and 69 programs. Browser private commit was 2.47 and 2.54 GiB at those returns. JavaScript heap and WDDM usage fluctuated within the short repeat. Warm state helped common frames enough to change the result against the 20 ms p99 objective, while the severe recurring build hitch survived.

## Compiled shore and CPU profile

The binary trial used a direct camera jump into a cold Greyharrow on the 780M. Only the static shore ground and water vertex and index buffers were compiled. The loader constructed the same Three.js meshes and attachment points and reused the runtime materials. Two fresh procedural and two fresh compiled presentations produced the same SHA-256 over the geometry buffers and layout. The uncompressed artifact was 6,908,104 bytes and gzip reduced it to 3,450,688 bytes. Loopback fetch took 106.5 and 112.0 ms before the measured scene switch. A production prefetch would have to pay those bytes on its own delivery path.

| Load | Time to resident ms | Total Greyharrow build CPU ms | Worst frame ms |
| --- | ---: | ---: | ---: |
| Procedural 1 | 4,358.4 | 1,883.7 | 481.6 |
| Compiled 1 | 2,871.6 | 983.1 | 468.0 |
| Compiled 2 | 3,129.8 | 991.7 | 451.4 |
| Procedural 2 | 4,172.9 | 1,829.6 | 468.3 |

The compared screenshots had 99.37% of RGB channels within four levels and a mean absolute difference of 0.264 on an 8-bit scale. The stills include time-varying effects. The binary equality check supplies stronger evidence of geometry equivalence than the image difference.

In the RTX traversal diagnostic, the worst outbound frame was 467.4 ms. The named generator probe assigned 460.0 ms to the first Tower Square step, and 78.0 ms and 72.8 ms to individual shore and street-overlay steps. The longest Brookhollow step took about 202 ms. The square finding explains why improvements to shore construction alone left the largest frame gap. Whole-run CPU samples also concentrated in Three.js matrix updates and the world's `Line.near` query, with about 10.0 and 6.6 seconds of sampled self time respectively. Those are wall-time sampling estimates across all measured frames.

| RTX 1440p diagnostic | Frame interval p99 ms | GPU-work median / p99 / max ms | Browser private memory at end |
| --- | ---: | ---: | ---: |
| Outbound | 30.1 | 1.72 / 4.91 / 88.90 | 2.44 GiB |
| Return | 18.9 | 1.78 / 5.02 / 24.38 | 2.63 GiB |

In this profiled run, the larger adapter allocation reported for Edge's GPU process was 755 MiB dedicated and 225 MiB shared outbound, and 692 MiB dedicated and 162 MiB shared on return. The secondary adapter reported about 36 MiB dedicated and 32 MiB shared both ways. Browser tracing was enabled for these measurements. Across both legs V8 reported 1,093 minor GC events totaling 760 ms and seven major events totaling 77 ms. The largest complete major event recorded was 18.71 ms.

Outbound CPU instrumentation measured a 4.4 ms median app frame and 27.9 ms p99. The frame had a median of 133 draws and 828,000 triangles, with 568 draws at p99. The session recorded 78 completed resource requests, 3.99 MB transferred and 25.9 ms p95 request time on loopback. Outbound stage submissions reached 28.7 ms, shader compile submissions 3.0 ms and disposal batches 1.9 ms. These are synchronous call intervals. The evidence stores separate GPU timer results and the residency event history, so an asynchronous compile or upload can affect later frames without appearing as a long call.

The first Tower Square prototype split character construction, mesh assembly and the procedural roster paint across yields. Its 50 m/s outbound maximum dropped from 498.6 ms to 204.9 ms, with the largest build slice shifting to Brookhollow. The direct jump also dropped from 496.4 to 131.2 ms and matched the square geometry hash. The roster PNG hash differed. This version fails the exact texture gate and remains outside runtime.

The follow-up preserved the original roster paint and yielded between prop groups, figures and per-material crowd assembly. Both repetitions matched the exact square geometry and roster PNG. Pairing these geometry slices with the compiled shore also passed the shore, square and roster equality checks.

| Direct Greyharrow jump | Time to resident ms | Worst frame ms | Worst build-pump interval ms |
| --- | ---: | ---: | ---: |
| Procedural 1 | 4,281.2 | 427.3 | 422.3 |
| Square geometry slices 1 | 4,462.3 | 135.2 | 84.9 |
| Square slices plus compiled shore | 3,023.4 | 151.5 | 84.1 |
| Square geometry slices 2 | 4,519.5 | 140.4 | 78.4 |
| Procedural 2 | 4,249.1 | 448.4 | 443.2 |

Slicing addressed the largest single interruption with a 181–270 ms increase in scene readiness. Compiling the shore recovered that time in the paired experiment. The compiled path needs a bandwidth and prefetch design before deployment. The transferable result is to split the measured large generators first and compile the expensive static representations when their load-time trade-off is favorable.

The packed JavaScript spatial-query experiment replaced repeated per-candidate point unpacking and delta construction with a 50,200-byte array of segment scalars. It retained the existing spatial hash, search order, tie rules and floating-point distance calculation. All 37,255 queries on six real Lowmark lines matched exactly, including the line segment index, distance, side and station. Over eight alternating Node trials, median time fell from 51.85 to 29.66 ms per workload. The repeat measured 51.38 to 28.91 ms. The standalone result isolates the numerical workload. The same representation can be switched on in the browser harness using `--packed-line`.

| 780M at 1080p and 50 m/s | Out p99 / p99.9 / max ms | Back p99 / p99.9 / max ms | Frames >100 ms, out / back |
| --- | ---: | ---: | ---: |
| Original control | 41.7 / 116.7 / 498.6 | 27.8 / 76.2 / 213.4 | 5 / 1 |
| Packed world queries | 37.4 / 117.1 / 494.1 | 23.2 / 64.7 / 202.3 | 5 / 2 |
| Square geometry slices and packed queries | 41.0 / 106.3 / 200.7 | 22.6 / 85.8 / 221.8 | 4 / 2 |
| Integrated square geometry slices | 41.3 / 111.4 / 199.3 | 23.7 / 74.6 / 206.7 | 4 / 2 |

The integrated client matched the original shore geometry, square geometry and roster PNG hashes. The matched endpoint captures had 99.60% of RGB channels within four levels on an 8-bit scale. Its cold arrival took 4.57 seconds, with a 152.6 ms maximum frame. Its outbound Greyharrow reveal on the stress route was about 14 m farther along the route than the control. The total counts of severe gaps improved modestly while the worst outbound delay dropped 60%. The packed query does not justify promoting extra runtime data from this traversal result. Its isolated arithmetic gain is enough to revisit if further profiling shows those queries dominate a remaining scope.

The Brookhollow follow-up subdivided static household recoloring, zoning and several prop-building sections. Two direct jumps matched the exact household geometry and reduced the worst build-pump interval from 180–186 ms to 70–71 ms. Worst frame dropped from 187–196 ms to 114–118 ms. With Greyharrow slices integrated, it improved the historical stress route's outbound maximum from 199.3 to 136.7 ms and its outbound p99.9 from 111.4 to 86.1 ms. The return maximum reached 264 ms with a 67.3 ms worst build slice. Retain it as a benchmark variant while isolating return-leg staging and validating the whole location.

## Authoritative traversal and minimap

The legacy 30-bot soak completed its 628.7-second outbound journey. The return test reached the ferry and timed out at the next slip waypoint, after 749.2 seconds total on that return attempt. The legacy ferry wait treated a 12 m position change as arrival, which could happen during the walk to board. The harness now waits for the host position to settle at the opposite authored endpoint. A separate live browser test walked away from the far slip, then crossed to Landing and back. The host confirmed stationary arrivals at `(4, 6)` and `(4, 24.6)` with zero browser errors.

The completed outbound journey rendered 82,905 frames. Minimum per-leg average was 88.6 FPS, the worst leg p99 was 49.9 ms, and 20 intervals exceeded 100 ms. The worst interval was 447.5 ms. The corresponding app trace recorded 444.8 ms in the update phase. Ghost runs suppress minimap tile generation, while authoritative walking requests fresh tiles and performs GPU readback in this phase. Peak sampled JavaScript heap was 679 MiB outbound and 685 MiB on the return attempt. Both legs peaked at 56 live textures, with 1,433 and 1,425 live geometries respectively. The mixed workload recorded 63 additional host deadline misses from the pre-soak sample through the return attempt. Sampled host working set ranged from 302 to 336 MiB. These observations are specific to the shared-machine client and host workload.

Four fresh 780M contexts each refreshed 20 live minimap tiles in a fixed, resident scene. The harness compared both WebGL readback methods on the same retained target after each run. All 65,536 RGBA bytes matched in every comparison.

| Minimap readback | Call median / max ms | Tile available median / max ms | Frame p99 ms | Minimap updates over 50 ms |
| --- | ---: | ---: | ---: | ---: |
| Synchronous 1 | 83.9 / 128.9 | 83.9 / 128.9 | 108.2 | 19 |
| Asynchronous 1 | 0.0 / 0.2 | 28.4 / 161.5 | 48.8 | 0 |
| Asynchronous 2 | 0.1 / 0.3 | 17.5 / 136.8 | 23.9 | 0 |
| Synchronous 2 | 3.6 / 83.6 | 3.6 / 83.6 | 16.5 | 1 |

The synchronous controls show considerable browser and GPU variance. The asynchronous method consistently reduced synchronous read-call time. A tile can still arrive after a GPU delay, so gameplay retains its cached tile while one replacement is in flight. The runtime keeps the loading-screen prime synchronous and preserves tile rendering, grading and click coordinates. With the change integrated, all three towns rendered resident on the RTX smoke and collected zero browser errors. [Three.js readback API](https://threejs.org/docs/pages/WebGLRenderer.html) · [WebGL readback guidance](https://developer.mozilla.org/en-US/docs/Web/API/WebGL_API/WebGL_best_practices#use_non-blocking_async_data_readback)

The corrected outbound 780M journey ran 451.5 seconds with both runtime changes and 30 socket bots. It completed all waypoints with zero browser errors, captured 62,987 frames, and recorded a worst leg p99 of 47.0 ms, a 373.9 ms maximum and 19 intervals above 100 ms. All 225 sampled play-time minimap reads were asynchronous. The longest read call took 0.2 ms to submit, and the longest replacement availability took 793.5 ms. The largest named build slice was 181.1 ms at Brookhollow. Several of the worst frame gaps followed less than 10 ms of recorded synchronous app work. The changed route, browser state and concurrent host workload make this run a functional and diagnostic check. The fixed-scene readback experiment isolates the minimap effect.

The corrected return ran 434.0 seconds from the saved Greyharrow position in a fresh browser. All waypoints passed with zero browser errors. It measured 59,976 frames, a worst leg p99 of 40.1 ms, a 431.5 ms maximum and 24 intervals above 100 ms. There were 217 asynchronous reads with a 0.3 ms maximum call. The probe separately captured 16 synchronous loading-prime reads with a 2.8 ms maximum. The largest return gap followed 4.7 ms of synchronous app work. The 31-client host windows recorded 20 additional missed deadlines outbound and 17 on return while sharing the machine with Edge.

Outbound browser private commit was 1.65 GiB at Landing and 2.23 GiB at Greyharrow. Corresponding working-set snapshots were 1.89 and 2.42 GiB. Return browser private commit was 1.62 and 2.09 GiB. The two endpoints have different resident content. A same-position repeat within one long session is needed to assess retained allocation growth after repeated trips.

The deployment packager now includes the nested client modules and scans them for Three.js addon dependencies. The isolated 103-file bundle served the expected minimap module with HTTP 200 and matching bytes. The bundled client rendered all three resident towns on the RTX and collected zero browser errors.

## Imported crowd

The existing character lab ran two shuffled trials per density on the 780M using the imported, rigged `ref5k` body and five committed steel pieces plus the iron weapon. The local lab fixture lives at `.work/char/lab2/ref5k.glb`, with SHA-256 `d47f938d89138dd2b38a08e5900bf878693e9c5103fb7e4ccc6dd5704f29b65d`. Keep that exact fixture to reproduce these results. The shipped `male` rig lacks the lab-specific grip metadata used by this scenario. A separate seeded smoke verified that the playable client rendered the shipped female GLB with two visible skinned meshes.

| Characters | Separate / merged draws | Separate / merged median frame ms | Separate / merged GPU ms | Matched triangles |
| --- | ---: | ---: | ---: | ---: |
| 25 | 351 / 151 | 6.5 / 4.8 | 1.96 / 1.74 | 455,102 |
| 50 | 701 / 301 | 11.4 / 8.3 | 3.25 / 2.65 | 910,202 |
| 100 | 1,401 / 601 | 22.7 / 16.9 | 9.97 / 4.95 | 1,820,402 |

At 100 rigs, render submission dropped from 16.3 to 9.3 ms. Both dressed cases used the lab's concealed-body mask and shared geometry. This isolates equipment merging and cannot assign a separate speedup to the mask. The matched case used the same triangle counts and equipment. The lab uses synchronized readback and its own camera and lighting, so it does not yield playable Lowmark crowd FPS. Material fidelity and motion at equipment seams need validation before shipping merged assets or masks.

## Host scaling

| Simulated players | Tick p50 / p95 / p99 ms | Maximum tick ms | Missed 100 ms deadlines | Worst path ms | Deferred plan attempts |
| --- | ---: | ---: | ---: | ---: | ---: |
| 30 | 7.7 / 28.5 / 32.8 | 35.8 | 0 | 17.6 | 2,851 |
| 60 | 21.7 / 35.9 / 50.0 | 54.9 | 0 | 18.0 | 8,993 |
| 120 | 27.8 / 36.1 / 38.5 | 44.9 | 0 | 18.5 | 27,628 |
| 150 | 29.5 / 36.7 / 40.6 | 42.8 | 0 | 21.8 | 32,935 |

Spread trials use the authored NPC population and synthetic player movement, with a 300-tick measurement after warm-up. The deadline figure covers the measured ticks. Internal path and deferral counters include warm-up. The 60-player tail nearly exhausted the proposed 50 ms p99 margin in this trial. Increasing population drove up planning deferrals even when measured p99 fell. The deferrals count retries and do not reveal how long any individual player waited. Preserve the existing 10 Hz authority and measure request-to-path latency and fairness before considering a planning-policy change. The 120-player reconnect churn proof recorded 240 joins, 240 saves, zero save failures, zero missed ticks and a 30.81 ms p99.

The 150-socket two-minute stress attempt used 60 ms configured round-trip delay, 25 ms jitter and link stalls every 25 seconds. The 5-second host samples included 150 connected clients and showed zero additional missed deadlines or save failures in the full-load window. The host already had two recorded missed deadlines before this cohort connected. Browserless bots reported 148 successful first connections and 149 ready at the end. They observed 70 reconnects, 70 unclassified socket errors and 68 reconnect positions within two metres of the last observed position. This run does not establish a clean connectivity pass. Windowed payload averaged 17.5 KiB/s per connected bot, varying from 24.4 to 10.6 KiB/s between minutes, with p99 acknowledgements of 253 and 374 ms. Host working set ranged between roughly 329 and 492 MiB during this short window. Tick percentiles in the live host log are cumulative, so the spread table is the scoped execution-time comparison.

A separate two-minute localhost control kept all 150 sockets ready at both minute boundaries and recorded zero socket errors or rejoins. It averaged 17.9 KiB/s of application payload per connected player, with p99 acknowledgements of 127.9 and 134.0 ms. The cumulative host p99 reached 45.1 ms by tick 1,250. A 124.0 ms deadline miss occurred before the first 150-client sample and there were no additional misses or save failures in the sampled full-load interval. Working set was 301–328 MiB across that interval. There were 3,130 path calls totaling 2.23 seconds, with a 5.85 ms largest path measurement to that point. This is a short local capacity result with the current authored NPC population.

The middle 111 one-second .NET runtime samples for that control had a 3.22% median process CPU reading, a 129 MB median managed heap and a 261 MB/s median allocation rate. They recorded 184 gen-0, two gen-1 and one gen-2 collections, and 291 ms in GC pauses. The maximum pause counter was 8.52 ms in one one-second sample. In the 30-second sampled capture, the world owner's `Host.Frame` accounted for about 11.0 seconds of sampled wall time. Per-link frame construction accounted for 8.27 seconds within that, including 3.44 seconds inside a JSON serialization entry point. Navigation path calls accounted for 0.33 seconds on the owner thread. Sampling includes waits and gives approximate stack residency. The host's 46.2 ms maximum frame-assembly phase covers interest selection, frame construction and serialization together. These measurements favor isolating per-link frame allocation and serialization first under stable membership.

The rebuilt host completed and restored The True Line, The Flood Kitchen and The Bank Walk. Combat and movement checks passed 24/24, roaming passed 7/7, foundation checks passed 74/74, and the separate onboarding/crossing check passed 86/86. Three-town smoke rendered each resident location and collected zero browser errors. These were validations on the committed gameplay and on staged test saves.

## External research and implications

- Preserve the current WebGL path for the matched scene. The client uses `ShaderMaterial`, `onBeforeCompile`, custom depth and cutaway behavior, shadow staging and several render targets. The Edge capability probe created a WebGPU device on the NVIDIA adapter for both requested power preferences in that session. This establishes device creation on the RTX. A renderer comparison requires porting one representative custom-material slice and verifying the same art, visibility and effects. [Three.js WebGPURenderer](https://threejs.org/manual/pages/webgpurenderer) · [Three.js WebGLRenderer](https://threejs.org/docs/pages/WebGLRenderer.html)
- Keep compiler inputs stable and outputs deterministic. Indexed mesh cache optimization and compression can be evaluated separately from quantization. The imported character loader already has Meshopt decoding. KTX2 can preserve GPU-native texture compression when supported. Evaluate texture bytes, transcode/upload latency and visual error independently for color, normal and packed material maps. [meshoptimizer](https://github.com/zeux/meshoptimizer) · [Khronos KTX](https://www.khronos.org/ktx/) · [glTF Transform](https://gltf-transform.dev/cli)
- Partition visible static data by authored blocks and use the same spatial unit for build, prefetch and release. Independently size request and decode/upload budgets. Test open ground and town sight lines separately before paying for occlusion or hierarchical LOD. [Insomniac streaming presentation](https://media.gdcvault.com/gdc2015/presentations/Ruskin_Elan_SunsetOverdriveStreaming.pdf) · [REDengine 3 visibility and streaming](https://gdcvault.com/play/1020231/Solving-Visibility-and-Streaming-in) · [Activision rendering architecture](https://enginearchitecture.realtimerendering.com/downloads/reac2021_rendering_engine_architecture_at_activision.pdf)
- Test shared skin/gear geometry before introducing an animation renderer. For distance-based animation, track foreground characters and transitions, and measure whether the visually acceptable cadence reduces time enough to justify the scheduling. Bake hidden-body masks per body and outfit with motion sweeps. Include capes, gloves, clothing swaps, combat poses and exposed silhouettes. [GPU Gems animated crowd rendering](https://developer.nvidia.com/gpugems/gpugems3/part-i-geometry/chapter-2-animated-crowd-rendering) · [Unreal Engine Animation Budget Allocator](https://dev.epicgames.com/documentation/en-us/unreal-engine/animation-budget-allocator-in-unreal-engine)
- Measure the host serialization cost, allocation rate and plan queue before changing wire behavior. Test source generation on the same encoded frames and cross-check payloads. Keep the authoritative 10 Hz tick and approved contracts while investigating allocation and spatial queries. [Microsoft .NET counters](https://learn.microsoft.com/en-us/dotnet/core/diagnostics/dotnet-counters) · [System.Text.Json source generation](https://learn.microsoft.com/en-us/dotnet/standard/serialization/system-text-json/reflection-vs-source-generation)

## Recommended runtime and asset-production standards

Keep one authoring and runtime contract. Location folders remain the editable source of geometry recipes, materials, placements and behavior. A repeatable build can emit disposable, content-addressed static presentation chunks for the same Three.js scene. Keep the procedural path available for authoring and for matched evidence until the compiler's coverage, invalidation and recoverability are verified. Runtime locators should bind the original interaction IDs, quest-state variants, collider/floor references, dynamic doors, actors and lights to the existing client and host contracts. Content changes should never require hand-editing both the procedural and compiled scene.

1. Require each candidate artifact to identify its dependencies, compiler revision, unit convention, cell bounds and stable semantic anchors. Report raw, encoded and served bytes with measured decode, preparation, GPU upload and reveal time. Include enough metadata to reproduce an artifact from the source revision. Derived buffers may be regenerated.
2. Start from exact indexed geometry. Profile locality by spatial cell and material. Instance repeated objects where the number of draws and bounds support it. Preserve UV seams, normal/tangent discontinuities, material slots, draw order, alpha mode, edge connectivity, vegetation movement and shadow receivers. Introduce quantization or simplification in separately reviewed comparisons at gameplay distances and along traversal seams.
3. Track geometry buffers and textures by actual bytes where available. Record texture role, color space, dimensions, mip count, transfer size, transcode/upload time and selected GPU format. Compare atlas and KTX2 proposals against the same texture inputs and art direction. Keep large transient decode copies visible in process-memory measurements.
4. Give presentation streaming and simulation separate budgets. For streaming, track requests, build/decode, shader readiness, uploads, visibility and disposal from a single timeline. Keep demand-driven work interruptible or move the measured pure workload off the main thread. Retain a route reveal guard so a faster frame statistic cannot hide visibly late locations or missing floors.
5. Treat authored camera plates, quest-state captures, collision/interaction proofs and saved checkpoints as acceptance evidence for changing runtime representations. Test imported equipment across poses and body variants before masking concealed triangles. Maintain real socket and multi-lap soak evidence together with short repeatable comparisons.

Retain WebGL and the authoritative .NET host. Use scoped, yieldable generation for the measured settlement hot spots. Treat byte-exact offline static chunks as the next architecture candidate, with per-cell prefetch and integration checks for dynamic data. The mesh-merging crowd result merits a visible animation and material-equivalence gate before expanding it beyond the lab. Prioritize host planning latency and payload accounting before choosing native acceleration or a serialization migration.

Average stationary performance can meet the experimental FPS objectives at this scene density. Traversal percentiles, severe gaps and the Landing's stationary tail prevent an overall pass. Dense final-game environments, shader warm-up after driver changes, varied device power and a representative host NPC population still need their own evidence. Rust, C++, WebAssembly, WebGPU, occlusion and adaptive resolution remain unevaluated in equivalent Lowmark scenes. The JavaScript microbenchmark supports further in-browser isolation before taking on a second implementation language.

[Recorded measurements](../Evidence/runtime_optimization.json) · [Matched captures](../Evidence/runtime_optimization_stills.jpg) · [Chrome CPU capture](../Evidence/runtime_optimization_profile.cpuprofile.gz) · [.NET host Speedscope capture](../Evidence/runtime_optimization_host.speedscope.json.gz)
