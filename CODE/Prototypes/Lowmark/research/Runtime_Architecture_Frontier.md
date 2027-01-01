# Lowmark experimental runtime architectures

## Finding

Three.js can remain the authoring environment for this slice while a separate renderer consumes a compiled artifact. The experiment kept authored house geometry, surface maps, playable character rigs, animation clips, and equipment as source inputs. A separate WebGPU runtime read typed buffers and an image array. Its browser module graph consisted of the runtime, math and shader modules. Research code lives under `tools/frontier`. The playable client and authoritative host supplied the control.

The largest rendering gain came from making the GPU do less work. On the Radeon 780M at 1080p, the dense market case went from 7.41 ms median GPU time with raw buffers and CPU compaction to 5.96–6.03 ms with exact indexed welding, GPU culling, reused draw commands and a pose blended once per visible actor. Whole-district draw bundles increased median GPU time to 17.56–17.63 ms on the same raw scene. Removing CPU work by expanding each draw's spatial bounds had a larger cost than the CPU work saved.

## Control and workload

The pinned control is [`fdf0df24`](https://github.com/Degrading1919/Caelmor-Repo/commit/fdf0df245aae1a5b3fef5129c00d403cfc1dc479). The Windows laptop used the Ryzen 9 270, 32 GB RAM, Radeon 780M and RTX 5070 Laptop GPU on AC with the Silent power plan. Headless Edge `159.0.4402.78` used the adapter reported by WebGPU. The Edge launch applied the adapter-selection flag. The Windows WebGPU preference argument alone emitted an ignored-preference warning. Requests with ANGLE D3D12 and Vulkan produced no WebGPU adapter in this run.

| Workload | Districts | Authored building instances | Resident instances | Route |
| --- | ---: | ---: | ---: | --- |
| Small | 9 | 252 | 128 | Settlement and outskirts sweep |
| Medium | 25 | 700 | 512 | Sweep and market |
| Dense | 49 | 1,372 | 1,536 | Sweep and market |

Each district reuses 28 building records and the authored Greyharrow town construction pipeline. The lab uses a flat foundation and places resident instances along synthetic streets with a majority in the central district. Both published body GLBs play their own `idle`, `walk` and `chop` clips. Each body carries a committed weapon asset at its hand socket. Daylight, fog and a localized flickering light use the same shading for every mode. Repetition controls scene size and visibility pressure. Storage scales differently when each district has unique content.

The reference camera uses the live lens, near/far planes and normal zoom bounds. The wider route exercises most of the orbit pitch range. The market route focuses on the inhabited streets. Frame index determines the camera and animation sample in every alternative. This workload covers opaque and alpha-cutout surfaces, animation and GPU visibility. Full production materials, cascaded shadows, water, quest-state presentation, interactive movement and streaming remain outside the custom renderer slice. The screenshot documents the test fixture's quality and density. It cannot substitute for a matched production-art comparison.

The live build uses its original Three.js pipeline and a standalone .NET 8 host. The rebuilt control passed its content and layout validation and rendered every fixed plate with zero browser errors. At 1080p the 780M recorded 73.6 FPS at Landing, 107.3 at Brookhollow and 118.9 at Greyharrow, with p99 intervals of 30.7, 14.1 and 12.8 ms. The RTX at 1440p recorded 135.8, 195.3 and 177.0 FPS, with p99 intervals of 12.4, 8.0 and 9.6 ms. These remain a separate reference because they include production rendering work. [First-round measurements and production profiling](Runtime_Optimization.md)

## Compiler and parity

The compiler evaluates the authored geometry once, groups it by local position, compiles color and UVs, and copies eligible source maps into 128 px array layers. The scene renderer creates no Three.js objects. It keeps a table of geometry ranges and bounds, one buffer per attribute layout, an index buffer, texture layers, and a packed matrix palette. The recorded compiler runs took 1.22–1.37 seconds from authored inputs through buffer preparation, excluding artifact writes and gzip measurement. The experiment serves full uncompressed buffers on loopback. The gzip inventory is a distribution estimate measured on exactly those files.

| Artifact | Binary bytes | Sum of independently gzipped files |
| --- | ---: | ---: |
| Raw | 57,198,803 | 12,900,054 |
| Exact indexed weld | 47,071,618 | 12,070,891 |

Welding kept the original index order and compared all attribute words at every referenced vertex. The geometry saving was about 10.1 MB uncompressed and 0.83 MB after gzip. The two copied texture arrays were the same size and had slightly different bytes between independent compiler sessions. The two RTX market stills had a mean absolute RGB channel delta of 0.0000033 on an 8-bit scale. Record the source texture output separately when quantifying codec loss.

The pose table was 319,488 bytes for both rigs. It retains 53 and 51 transform slots after merging identical joint inputs and dropping weights that never contribute. Each source clip uses 16 samples. The compiler compared 3,072 projected vertices against the Three.js skinning implementation. Maximum error was 0.00000010 m at those samples. The reference GPU options interpolate matrices at render time. The new pose option blends the same neighbouring matrices in a compute pass, then reuses the result for each vertex. On the dense case it requires about 5.1 MB of writable matrix storage. Exact source samples and image parity measure representation correctness. Motion fidelity against continuously sampled production animation remains a separate gate.

The all-instance reference draws the complete fixture. Five market frames per adapter varied pose, orbit and focus. CPU and GPU compaction selected the same number of instances. Separate objects, CPU compaction, coarse districts, GPU indirect draws and indirect bundles differed by zero pixels above two 8-bit RGB levels in these market checks. The preblended pose implementation differed by at most three pixels per 720p frame on the 780M and one on the RTX. The checks use the same shaders and assets to distinguish visibility and animation changes from art differences between engines.

## Rendering architecture comparison

| Mode | Work retained on the CPU | Work retained on the GPU |
| --- | --- | --- |
| Objects | Test bounds and submit every visible instance | Vertex shader interpolates palette transforms |
| CPU compaction | Test bounds and copy visible instance records into one list per mesh | Instanced draws with vertex interpolation |
| District bundles | Test a wide district sphere and replay its resident draw list | Clip all geometry in each accepted district |
| GPU compaction | Submit the uniform and compute/render sequence | Test each instance, compact visible records, and issue indirect draws |
| GPU bundle | Replay one reusable indirect command list | GPU compaction and vertex interpolation |
| GPU pose | Replay the indirect command list | GPU compaction, preblend per visible actor, and skin the vertices using the resolved matrices |

Each market measurement uses two trials in forward and reverse mode order, 30 warm-up frames, and 240 measured frames. The harness allows six incomplete submissions. It skips frame callbacks while the queue is full and counts the resulting delivered frame intervals. GPU timestamps sample every fifth draw and cover compute and render passes. They exclude the browser's queue waits and present. The browser batches completion callbacks, so the absolute callback FPS and frame tails are properties of this harness as well as the scene. The separate sweep used a limit of two incomplete submissions and the earlier shader layout. Compare modes within each recorded set. The tools record CPU encode/submit, percentages and thresholds, draw commands, host-side upload bytes, and Windows memory snapshots separately from allocated buffer sizes.

### Market results

| Representation and mode | Radeon 780M at 1080p, 512 residents, median GPU ms | Radeon 780M at 1080p, 1,536 residents, median GPU ms | RTX 5070 at 1440p, 1,536 residents, median GPU ms |
| --- | ---: | ---: | ---: |
| Raw objects | 5.83–5.90 | 7.54 | 2.56–2.82 |
| Raw CPU compaction | 5.83–5.96 | 7.41 | 2.49–2.75 |
| Raw district bundles | 10.68 | 17.56–17.63 | 6.95–7.54 |
| Raw GPU compaction | 5.83–5.90 | 7.34–7.60 | 2.42–2.69 |
| Raw GPU bundle | 5.90–5.96 | 7.54–7.60 | 2.49–2.56 |
| Raw GPU pose | 5.57–5.70 | 6.88 | 2.49–2.62 |
| Welded CPU compaction | 5.05–5.11 | 6.55–6.62 |  |
| Welded GPU bundle | 5.11–5.18 | 6.55–6.82 |  |
| Welded GPU pose | 4.78 | 5.96–6.03 |  |

At high density, CPU compaction brought the median draw-command count from 398 to 14. GPU compaction kept 14 commands and reduced measured CPU-to-GPU writes from a median 12,912 to 176 bytes per frame. CPU encode/submit median on the 780M was 0.2 ms for objects and CPU compaction, and 0.1 ms for the GPU modes. The GPU compaction and bundle choices produced similar GPU times. Pre-recording the draw list alone produced no repeatable frame-time advantage in this experiment.

At five market proof positions the coarse bundles submitted 9.67–10.74 million triangles where finer selection submitted 3.91–4.89 million. Identical screenshots therefore hid a large difference in invisible work. The effect persisted at both measured densities and on both GPUs. Reject whole 152 m district spheres as a primary visibility unit. A district can still serve as a storage and prefetch unit while smaller bounds govern visibility.

On the 780M at dense market settings, the raw CPU variant recorded a 35.0–36.5 ms callback p99. Welding and GPU pose preparation reduced it to 18.8–19.0 ms in the two measured trials. The corresponding GPU timer p99 was 6.68 ms with the combined changes. These short fixture runs leave little evidence about rare traversal stalls. The dedicated GPU's raw dense mode callback p99 stayed roughly 18.3–18.9 ms across the fine-culling variants despite 2.4–2.8 ms median GPU work. Headed traces and longer sessions are needed before interpreting the 120 FPS target or promoting a backend.

## Replication architecture experiment

The independent replay measures the scope called out by the live host profile. A 10 Hz sequence moves synthetic players and NPCs across a market, a second density center and a sparse frontier. It preserves centred interest membership and quantized centimetre coordinates, hit points, equipment and heading. The separate per-recipient header contains its own state. The JSON control, per-recipient fixed binary variant and shared binary pages all deliver the same test fields. This workload is offline on one JavaScript thread. It models payload formation and contiguous copies, with gameplay simulation, socket backpressure, compression, client-side delta history and transport latency outside the timed scope.

The shared variant encodes a public cell once per tick and borrows its bytes only when the cell lies wholly inside the interest circle. Boundary cells still test individual records. Each recipient gets a separate contiguous final payload. Sharing therefore saves encoding work as subscriber overlap grows. It leaves the binary wire byte count at the per-recipient binary baseline.

### First encoding trials

| Players and NPCs | JSON p50 / p99 ms | Binary p50 / p99 ms | Shared binary p50 / p99 ms | JSON / binary KiB per player-second |
| --- | ---: | ---: | ---: | ---: |
| 150 plus 450 | 2.01–2.08 / 3.17–3.64 | 1.08–1.26 / 3.20–3.77 | 0.79–0.81 / 1.92–2.02 | 22.7 / 14.7 |
| 400 plus 1,200 | 13.04–13.44 / 17.50–19.77 | 6.76–7.33 / 12.46–12.82 | 4.04–4.30 / 19.90–23.37 | 60.1 / 37.9 |
| 800 plus 2,400 | 51.53–52.68 / 68.34–72.86 | 23.55–24.93 / 58.09–63.75 | 13.45–13.75 / 49.22–50.90 | 122.6 / 76.3 |

The replay checked 6,750 recipient views per alternative at held verification ticks. The first 800-player shared encoding wrote 19.21 million entity records across the measured ticks, down from 46.82 million, while delivering the same 46.82 million entity references. It improved the median sharply. At 400 players the initial shared mode worsened p99 even though it encoded fewer records. None of the measured encoding passes exceeded 100 ms. The replay left gameplay tick work outside that budget.

### Copy and lifetime follow-ups

The first follow-up allocated one contiguous output per recipient and wrote the boundary rows directly into it. For 800 players the direct per-recipient binary case reduced p99 from 54.37–57.92 ms to 28.28–29.30 ms, with sampled total GC pauses falling from 444–454 ms to 26–27 ms. Shared direct writes achieved a lower median of 12.18–13.36 ms, with p99 of 41.58–44.82 ms and sampled GC pauses of 222–247 ms. At 400 players the shared direct case beat the matched per-recipient direct mode at both median and p99. Faster complete-cell encoding alone was insufficient at the denser workload. The follow-up controls used the same buffer lengths and counting code across all four variants.

The next trial gave each recipient a reusable high-water packet buffer and retained the encoder's temporary arrays across views. The replay consumes each payload synchronously. A live socket needs an explicit buffer lease until send completion and a bounded policy when all leases are busy. The reusable paths retained 9,706,752 bytes of per-recipient packet capacity for 800 recipients. All alternatives passed exact content checks on 4,000 held views, and binary payload stayed at 78,145 bytes per player-second.

| 800 players plus 2,400 NPCs | p50 ms | p99 ms | Total sampled GC pause ms |
| --- | ---: | ---: | ---: |
| Direct per recipient | 22.01–22.83 | 30.24–33.13 | 25.66–36.80 |
| Reusable per recipient | 17.73–17.87 | 24.67–26.83 | 12.97–18.58 |
| Shared pages with direct output | 13.33–14.11 | 40.76–46.29 | 225.63–229.64 |
| Shared pages with reusable output | 10.90–11.22 | 16.65–20.44 | 12.05–15.13 |

The interaction reversed the tail ranking. Sharing without reusable output had the worst p99 in the final 800-player replay. Sharing with controlled buffer lifetime had the strongest median and p99. Both parts matter. The model should advance to a live pressure test with explicit lease ownership before making a server architecture recommendation.

## Decision and research gates

The evidence supports retaining an authoring renderer and compiling a separate runtime representation as a candidate. The strongest front-end result combines indexed assets, small visibility bounds and a once-per-visible-actor pose pass. Keep a simpler CPU path as a matched control. Select the pose pass conditionally after measurements on more hardware. On the RTX, its GPU benefit was small and varied across paired runs.

A production replacement review needs a second fixture with streamed unique chunks, real gameplay camera motion and a matched material, water, shadow and cutaway contract. Offline build outputs should carry dependency hashes and position bounds. Test the smallest lossless storage changes first, then stress KTX2 or compressed mesh formats, bounded fetch/decode/uploads, and occlusion with independent image validation. Measure cold startup over a controlled delivery link. A delivery format around 12 MB compressed for one district's reused data sets a high bar for compiling an entire region into a single download.

For the host, carry forward the combined encoding and buffer-lifetime model. Verify authoritative fields, quest eligibility, reconnect behaviour, and bounded buffer ownership under live socket pressure before proposing a change to the approved contracts. The next hardware comparison should apply equivalent workloads to a compact WebGL path and a standalone native client, with matching art and asset bytes.

## Reproduce

From Lowmark in the designated checkout, build a disposable benchmark host with `tools/build.ps1` and use the seeded setup in the first-round report. Run the experiment commands separately from the playable control and the replication replay.

```powershell
node tools/frontier/run.mjs compile .work/frontier --representation raw
node tools/frontier/run.mjs compile .work/frontier-weld --representation weld
node tools/frontier/run.mjs adapters .work/frontier
node tools/frontier/run.mjs proof .work/frontier --gpus low-power,high-performance --scenes 25x512 --size 1280x720 --route market --modes objects,cpu,cells,gpu,gpu-bundle,gpu-pose
node tools/frontier/run.mjs bench .work/frontier --gpus low-power --scenes 25x512,49x1536 --route market --frames 240 --repeats 2 --in-flight 6 --memory --modes objects,cpu,cells,gpu,gpu-bundle,gpu-pose
node tools/frontier/run.mjs bench .work/frontier --gpus high-performance --size 2560x1440 --scenes 25x512,49x1536 --route market --frames 240 --repeats 2 --in-flight 6 --memory --modes objects,cpu,cells,gpu,gpu-bundle,gpu-pose
node tools/frontier/run.mjs bench .work/frontier-weld --gpus low-power --scenes 25x512,49x1536 --route market --frames 240 --repeats 2 --in-flight 6 --memory --modes cpu,gpu-bundle,gpu-pose
node --expose-gc tools/frontier/replication.mjs .work/frontier/replication.json 2
node --expose-gc tools/frontier/replication.mjs .work/frontier/replication-copy.json 2 400,800 binary,binary-direct,shared,shared-direct
node --expose-gc tools/frontier/replication.mjs .work/frontier/replication-reuse.json 2 800 binary-direct,binary-reuse,shared-direct,shared-reuse
```

Source work for the experiments includes Ubisoft and RedLynx's GPU culling pipelines, NVIDIA's GPU animation palette, the WebGPU indirect command contract, and Unreal's spatial grouping of network actors. These informed the comparisons. All meshes, body rigs, animations and equipment in the fixture are existing Caelmor project assets. [GPU-driven rendering pipelines](https://advances.realtimerendering.com/s2015/aaltonenhaar_siggraph2015_combined_final_footer_220dpi.pdf) · [Animated crowd rendering](https://developer.nvidia.com/gpugems/gpugems3/part-i-geometry/chapter-2-animated-crowd-rendering) · [WebGPU indirect draws](https://www.w3.org/TR/webgpu/#dom-gpurendercommandsmixin-drawindexedindirect) · [Replication Graph](https://dev.epicgames.com/documentation/unreal-engine/replication-graph-in-unreal-engine)

[Recorded trials and parity results](../Evidence/runtime_architecture_frontier.json) · [Market fixture capture](../Evidence/runtime_architecture_frontier.jpg)
