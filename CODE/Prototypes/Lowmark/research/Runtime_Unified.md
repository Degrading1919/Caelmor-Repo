# Unified data experiments · 1 January 2027

Base 5837f0af7111d5c43e9dd11a64478a4ca45b0c14, committed Lowmark archive. All runs used disposable identities. [Measured data](../Evidence/runtime_unified.json) includes every live round, cumulative host samples, diagnostic frame distributions, the co-op proof and the placement matrix. No production runtime, schema, quest or art changes.

## Selective audit

| Area | Committed game | Earlier research only | This round |
|---|---|---|---|
| World | Layout build and height data, authored JS meshes, staged residency and shader preparation, Three WebGL, cached rigs | [First experiments](Runtime_Optimization.md) on scheduling, shore compilation, line queries, minimap readback, characters and host scaling. [Frontier](Runtime_Architecture_Frontier.md) on compiled rendering, standalone WebGPU and replication | Addressable placement cells, shared definitions, selection across cache eviction |
| Distribution | Host serves client files and catalogue | [Installed trial](Runtime_Playable_Comparison.md) with indexed launcher packs, incremental reuse, Rust reader, welding, delta relay and TCP pacing | Installed catalogue negotiation on direct sockets |
| Presentation | Imported animated bodies, separate component meshes, shadow refresh every third frame or when dirty | [Renderer trials](Runtime_Renderer_Trials.md) on material runs, triangle ranges, depth ordering, WebGPU finish, shared palettes and actor bounds | Instrumented crowded traversal, clip reuse census and driver probe |
| Authority | 10 Hz .NET, interest queries, changed peer/enemy/walker data, full view built each tick and compared as text | UTF-8 field encoder in a test assembly, structural deltas and persistent compression in a gateway | Combined carrier matrix, early skills projection, direct compression and keyed target references |

The external reference was [RSMV a92b892](https://github.com/skillbert/rsmv/tree/a92b8920b9b9842adde78822646ecad1a6f4fc15). Relevant concepts were [index lookup](https://github.com/skillbert/rsmv/blob/a92b8920b9b9842adde78822646ecad1a6f4fc15/src/cache/index.ts), [chunk construction](https://github.com/skillbert/rsmv/blob/a92b8920b9b9842adde78822646ecad1a6f4fc15/src/3d/scene/mapchunk.ts) and [merged locations with subobject metadata](https://github.com/skillbert/rsmv/blob/a92b8920b9b9842adde78822646ecad1a6f4fc15/src/3d/mapsquare.ts). These are viewer implementation references. Caelmor's generator, data layout and tests were independently written. No third-party cache, art, script or source was imported. The RuneScript discussion motivated the template experiment. This audit makes no claim about Jagex's internal toolchain.

## Replication

The relay matrix uses the previous TCP pacer and per-socket deflate context. Stock sends its normal frames into the previous structural encoder. Fields sends native UTF-8 field changes with a full catalogue. Keyed adds installed catalogue references and recursively patches changed fields, including keyed arrays, at the gateway. Early adds a preconstruction XP check. The separate direct matrix moves compression and catalogue matching into the test host. Direct keyed transmits each unchanged nearby row as its ID, preserving authoritative order and replacing changed rows in full. The ordinary full field resets the reference base. The catalogue is referenced only when the supplied digest matches. No application relay participates in direct tests.

Each row uses 48 clients moving near the Landing, 16 measured seconds after joining, eight reconnects, 120 ms configured RTT, 25 ms jitter setting and 22,000/12,000 B/s down/up per client. Same target schedule, fresh host processes, varying live paths. Decimal KB/s includes WebSocket framing. The last periodic sample is cumulative at tick 150. CPU is process seconds through that tick including startup. Allocation is cumulative managed MB through projection call 8,000, a separate observation point. Stock has no projection hook. Each performance row recorded six gen 0 collections and one deadline miss. All cohorts finished full with every planned rejoin and zero reported decoding errors or unexpected closes.

| Transport | Down KB/s | Ack p99 ms | Rejoin p95 ms | Host CPU s | Allocated MB | Tick p99 ms |
|---|---:|---:|---:|---:|---:|---:|
| Relay stock + structural | 2.620 | 305 | 462 | 5.59 | — | 53.2 |
| Relay fields | 2.934 | 281 | 739 | 5.33 | 1,570 | 40.0 |
| Relay keyed 1 | 2.586 | 278 | 467 | 5.06 | 1,581 | 40.7 |
| Relay early 1 | 2.543 | 284 | 444 | 6.06 | 1,554 | 38.3 |
| Relay early 2 | 2.552 | 278 | 447 | 5.30 | 1,559 | 37.4 |
| Relay keyed 2 | 2.545 | 294 | 448 | 5.31 | 1,587 | 43.9 |
| Direct early 1 | 3.211 | 290 | 542 | 6.11 | 1,570 | 38.0 |
| Direct keyed 1 | 2.813 | 282 | 450 | 6.58 | 1,591 | 39.5 |
| Direct keyed 2 | 2.812 | 293 | 449 | 6.58 | 1,596 | 43.9 |
| Direct early 2 | 3.213 | 294 | 463 | 6.17 | 1,582 | 37.9 |

Direct keyed saved about 12.4% against direct early. It used 44,429 and 44,214 row references but parsed changed arrays and materialized row strings. That added about 0.44 host CPU seconds and 17 MB allocated on average. Retain identity and order semantics. Prefer tracking target revisions at mutation sites before adopting this encoder. Relay CPU excludes the gateway. The companion Node process used 3.25–3.94 CPU seconds with relay versus 1.31–1.72 direct during the measured interval, including bots and pacing. These windows differ from host samples. Compression implementations and patch granularity differ too. No end-to-end CPU winner is established.

All direct performance runs referenced the installed catalogue 56 times. Early skipped 7,943 of the first 8,000 skills builds, comparing exact XP inputs against fixed content thresholds. The cached projection also avoids serializing the array again. Allocation dropped only around 1.7% in the relay pair and CPU results varied. Speech, slot synchronization, proximity, journal and time-sensitive effects still execute. A global dirty bit would miss those dependencies. The experimental binary hooks depend on this revision's IL. Production integration would require ordinary typed calls, negotiated versions and explicit lifecycle ownership. Persistent compression is confined to disposable loopback workloads.

The smaller verification rows use 12 players and two reconnects. Verification recomputes skills even on predicted hits, checks the cached projection, reconstructs each view against full JSON and compares all event fields. The relay also mirrors each encoded message. The direct verification consumed 10,329 target references. The verified two-player co-op run completed 15,901 ticks, five shared kills and persistence after reconnect. Deterministic checks cover replacement, reordering, re-entry and invalid bases. These short tests leave long-session memory and broader quest-dependent change tracking open.

## 96-player traversal

Radeon 780M, 1080p, DPR 1, Edge ANGLE, installed shore, imported player and 96 socket peers. Both walks started Bank Walk and arrived at the square. The palette variant matched the forced-shadow square readback. The instrumentation wraps small functions and enables browser tracing. Use these diagnostic runs for attribution. They are distinct from uninstrumented baseline runs.

| Median ms in frames with at least 80 mixer updates | Stock | Shared palette |
|---|---:|---:|
| Mixer updates | 2.6 | 2.5 |
| Skeleton updates | 2.5 | 1.8 |
| Renderer calls including driver waits | 14.1 | 11.6 |
| Shadow work on refresh frames | 5.2 | 4.1 |
| Skinned color submission | 2.0 | 1.6 |
| RAF interval | 21.4 | 18.4 |

Nested times overlap. Median palette updates fell from 194 to 97 while median skinned color draws stayed at 194. The two runs sampled 282 and 331 crowded frames respectively. The whole walks reached 34.6 and 33.3 ms p99. The largest gaps occurred with at most one mixer active. Shadow calls of 237 and 315 ms appeared in the slow intervals. RAF timestamps can charge blocking work to the following interval. Trace events included 98 and 103 minor collections with maxima 1.99 and 1.80 ms and no observed major collections. A third run timing selected WebGL entry points had a 72.7 ms maximum gap and no instrumented call above 4 ms. The severe stall failed to reproduce there. The evidence cannot distinguish shader preparation from deferred driver work or scheduling.

The sampled active actions gave 1,862 and 2,156 distinct clip/time pairs out of the same numbers of actions across 19 and 22 sampled frames. Nearest 30 Hz sampling would reduce these to 1,448 and 1,610 before blend differences. These are projected reuse counts. No animation was slowed. Exact whole-pose batching has little opportunity in this motion workload. Compile appearance bindings by matching bones and inverse bind matrices. Independent per-instance palettes in a batched skin shader remain untested. Retain full animation for visible actors until a measured quality comparison supports another policy.

## Compiled harvest field

An experimental ore field uses three colored rock definitions and an orthographic camera. The template generates a stable identity from the grid coordinate, a separate definition ID, position and rotation. Each 12-byte little-endian record holds a uint32 identity, three uint16 values for definition and world X/Z, a yaw byte and padding. A cell has 16 × 16 slots. The index stores offset, length and definition dependencies. Only render definitions and the index enter the browser. Node owns test drops, cooldowns and sparse harvest state. Events test duplicate harvest, premature return, actual return and selection after eviction. Cooldown advancement is deterministic. No rewards enter a game save.

Each case visits 15 camera stops and checks 15 full RGBA hashes against global instancing. All 135 alternative comparisons matched. Merged geometry resolves face ranges to stable IDs. Instanced meshes resolve instance slots. Depletion moves the local geometry out of view and picking range, so depleted geometry still consumes vertex work. The 12-cell LRU releases draw resources on eviction. Shared models are retained. Batched reads combine missing range requests in one browser bridge call. Four draws per stop include blocking pixel readback. Travel includes loading, browser IPC, base64 decoding, construction and the first draw. OS caches may be warm. These are relative field measurements on the 780M.

| Placements | Global | Cells | Batched cells | Merged cells |
|---|---:|---:|---:|---:|
| 1,000 | 0.8 / 1.0 | 0.8 / 1.2 | 0.9 / 1.2 | 0.9 / 1.1 |
| 10,000 | 1.1 / 1.4 | 0.9 / 6.7 | 0.9 / 4.3 | 0.9 / 10.1 |
| 100,000 | 3.4 / 3.6 | 1.0 / 10.4 | 0.9 / 5.1 | 1.0 / 20.0 |

Cells show median draw / median subsequent travel ms. At 100k, batched cells read 328,884 of 1,200,000 bytes with 96 evictions and 0.1 ms median picking versus 7.3 ms global. Peak resident matrix arrays were 196,608 bytes versus 6.4 MB global. Merged vertex arrays reached 6.64 MB. These are payload sizes excluding lookup objects, temporary buffers, base meshes, driver allocations and copies. Global instancing wins on simplicity and jumps at smaller scales. For large fields use batched local reads with bounded spatial instancing. Merging suits irregular static surfaces where stable face spans are useful. It duplicated too much geometry here.

## Authoring consequences

A 78-byte recipe for the regular 100k pattern expanded to 5,078,030 JSON bytes or 1,200,000 packed bytes plus a 24,312-byte manifest. Gzip produced 767,840 versus 657,730 payload bytes before the index. The small recipe excludes compiler and library code. It demonstrates repetition savings, without measuring AI token cost for hand-built towns. Reversing definition declarations left placement bytes identical. An override changed one record and an unknown definition failed compilation. Coordinate identity works for fixed grid slots. Movable authored entities need persistent authored IDs independent of position.

Keep a conventional generator and named templates. Emit separate gameplay and render catalogues from one source, with dependencies and typed selection metadata. Validate references, overrides and deterministic rebuilds before packaging. A general-purpose language would add parser, debugger, versioning and migration costs. This experiment found no workload needing that investment. A shared build pipeline is promising. Runtime representations should follow each consumer's access pattern. Engine selection remains open.

## Reproduce

Use the archive setup and installed shore capture from [the playable report](Runtime_Playable_Comparison.md) with this commit's tools. Run in the exported Lowmark directory. Use the earlier [renderer report](Runtime_Renderer_Trials.md) for SDK and Cecil source and version details. The suite uses fresh test hosts on 47503. The character tests require the separate bench host, matching port and seeded ID. Run sequentially.

```powershell
$env:LAB_PROJECTION='1'
$env:LAB_NATIVE='1'
./tools/playable/authority/build.ps1
node tools/playable/unified-check.mjs
node tools/playable/authority/run.mjs --matrix
node tools/playable/authority/run.mjs --native
node tools/playable/install.mjs install --variant shore --engine rig --index .work/installed/rig.json
node tools/playable/trial.mjs --variants shore,rig --glb --gpu-timing --crowd 96 --costs --out .work/profile
node tools/playable/trial.mjs --variants rig --glb --gpu-timing --crowd 96 --costs --driver --out .work/driver
node tools/playable/field.mjs
$env:EARLY_SKILLS='1'
$env:KEYED_NEAR='1'
$env:VERIFY_FIELDS='1'
$env:LOWMARK_BIN='.work/field-host'
./tools/host.ps1 -Run test coop 2
```

In the evidence, relay cases named keyed and early use structural deltas at the gateway. Direct cases named keyed include early skills and native nearby row reuse. Projection triples give call count, cumulative hits and process allocated bytes. The first matrix preceded the native socket hooks. The verification mode deliberately performs extra work. Reproduction requires disposable saves and must use the matching test binary.
