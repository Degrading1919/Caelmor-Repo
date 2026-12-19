# Caelmor · Engine feasibility and autonomous production

**Decision brief for the Creative Director · 19 December 2026 · Experimental evidence only**

[Run the lab](../../CODE/Prototypes/LandingStudy/README.md) · [Visual comparisons](#what-the-agent-could-actually-author) · [Portability](#what-actually-ports) · [Performance](#measurements) · [Costs](#operating-cost) · [Decision gates](#production-decision) · [Case study](Caelmor_Engine_Case_Study.md)

## Recommendation

**Keep Unity for the current game. Trial Three.js alongside Blender for one class of work, the editable placement and inspection of small built assemblies. Keep authoritative C# testable outside either renderer.** The immediate production problem is deciding whether the player sees, reaches and uses a believable place. Both the browser and Blender allowed me to edit a roof while preserving the frame. Both let me build it backwards. An independent view and a route through the doorway made the difference.

**If starting today**, I would prototype with **Three.js and standalone .NET (C)**, keep Blender for hero geometry and baked surfaces, and reserve the client decision until the first representative, inhabited location. This combination gave a short code-to-image loop, a real two-client test, a small server process and no Editor entitlement on the critical path. For a desktop-only release with mature physical navigation, animation and scene tooling ahead of browser reach, I would trial **Godot .NET (D)** first against that same gate. The best reason to choose C is reliable scripted inspection and distribution when browser delivery matters. There is no measured advantage in accepted artwork per hour. The best reason to stay on Unity today is the working gameplay that would have to be proven again.

**Decision requested.** Approve or decline a bounded workshop pilot, with the existing pipeline as its control. Do not commit to a client port, a second permanent editor, a new production format or a Godot server yet. The lab is isolated in the existing `CODE/Prototypes` manifest destination. The [source revision](https://github.com/Degrading1919/Caelmor-Repo/tree/b58283bd019cbeba8ef6f29f4ac4aca00814e628) still owns the game.

| Candidate | What ran | Leading advantage | Cost or disqualifier today | Disposition |
|---|---|---|---|---|
| A · Unity + Blender | Existing Windows player completed its Lowmark smoke, actual Blender control, prior settlement measurements. Fresh batch Editor failed | Only candidate here with demonstrated quest, combat, checkpoint, NavMesh and HUD integration across the existing project | License-dependent fresh builds, disconnected authoring and import, host tied to scene physics | Keep as shipping control. Repair unattended verification first |
| B · Three + Godot | Two Edge clients, C# core, Godot 4.8 headless, AStarGrid2D and ordinary WebSockets | Fast native routing, low managed allocation, path to engine physics | More resident memory, engine lifecycle and second scene interpretation. The grid did not exercise a 3D physics server | Defer until engine queries earn their cost |
| C · Three + .NET | Same two clients, shared tick and spatial code, managed A*, no game engine on server | Cleanest browser-first division of labor and most portable automated checks | Client UI, animation, lighting, camera obstruction, world streaming and robust physics still need owners | Greenfield first experiment. Retain standalone test seam now |
| D · Godot .NET | Programmatic native client, native GLB import, headless server, same route and clerk. GPU-instancing fallback required | Open editor and native navigation with C# in one ecosystem | Scene and gameplay adapters must be rebuilt. Browser C# export unavailable in Godot 4 | Desktop alternative if Unity friction persists |
| E · Three workshop + Unity | Editable source to GLB, validator, Blender round trip, Godot and browser consumption. Unity contract reviewed | Isolates much of the AI benefit while retaining gameplay | No valid dedicated Unity prefab handoff yet. Second authoring authority would cancel the savings | Pilot a subordinate workshop only |

I prioritized (1) correct independent edits and artistic acceptance, (2) a complete playable route with preserved authority, (3) solo ownership cost, (4) performance and delivery. The revised brief supplied priorities without numerical weights. These are ordinal judgments. A missing release gate cannot be offset by a high aggregate score.

## Authority, prior evidence and contradictions

[Core Vision](../../01_PRE-PRODUCTION/1.1%20Core%20Vision/Caelmor_Phase1_1_Core_Vision.md), [Pillars](../../01_PRE-PRODUCTION/1.2%20Pillars%20%26%20Tenets/Caelmor_Phase1_2_Pillars_and_Tenets.md), [scope](../../01_PRE-PRODUCTION/1.3%20Feature%20Set%20%26%20Scope/Caelmor_Phase1_3_FeatureSet_and_Scope_Boundaries.md) and [Technical Foundation](../../01_PRE-PRODUCTION/1.4%20Technical%20Foundation/Caelmor_Phase1_4_Technical_Foundation.md) require a grounded, deliberately authored world, readable timing and spacing, player camera control and host authority. Unity is expressly selected. Changing that is a Director decision. Offline generated candidates are useful. The lab's runtime construction and fixed-seed grass are experiment conveniences.

* [Protocol `5.6](Caelmor_Master_Assistant_Protocol.md), [manifest](Caelmor_File_Manifest.txt), [roadmap](../Roadmaps/Caelmor_Roadmap.md) and [runtime map](Runtime_System_Map.md) remain in force. The roadmap re-entry directive concerns equipment, economy and gathering. Stage 28 and Unity integration have unchecked entries despite runnable implementations. Passing tests do not authorize closing milestones.
* Phase 1 discusses ScriptableObjects and a full host architecture. [LowmarkGame](../../UNITY/Assets/_Project/Core/LowmarkGame.cs) loads a JSON text asset through JsonUtility, and [the fixture](../../CODE/Validation/GameplayIntegrationFixture.cs) loads the [same pack source](../../04_CONTENT_PRODUCTION/Quests/LowmarkGameplay.json) with System.Text.Json and calls domain validation. Keep [approved schema](../../DESIGNS/Templates%20%26%20Schemas/GameplayContent.schema.json), identifiers and save meaning stable. Verify projection parity on actual content changes. The in-process transport proof cannot establish internet service readiness.
* Scope preserves manual camera control. [PlayableBootstrap](../../UNITY/Assets/_Project/Bootstrap/PlayableBootstrap.cs) also shortens the orbit with a sphere cast. Treat obstruction response separately from forced reframing. The browser allows orbit but has no pull-in. A close reverse view clips through the building.
* [The prior audit](Caelmor_Asset_Production_Pipeline_Audit.md), [case](Caelmor_Asset_Audit_Case_Study.md), [form](Caelmor_Asset_Audit_Form.jpg), [bay](Caelmor_Asset_Audit_Collision.jpg), [bake](Caelmor_Asset_Audit_Brookoak.jpg), [layout](Caelmor_Asset_Audit_Landing.png) and [player data](Caelmor_Asset_Audit_Unity.csv) set the controls. The open-bay failure, repetitive silhouettes, 25-material joined shed and failed graph-to-art equivalence predate the renderer test. The experiment deliberately changes the door and checks occupancy again. It does not fix the two previously tested production buildings.
* [Lessons at e4f4044](https://github.com/Degrading1919/lessons-learned/tree/e4f4044d3071924c1c0f38db9ae4e536d71af8f6) informed construction before texture polish and testing a semantic edit through multiple representations. Model claims cannot supply measured productivity. Specific entries are linked in the case study.

## What the agent could actually author

![Edit and gameplay camera checks](Caelmor_Engine_Iteration.jpg)

**Brief and controls.** I used the proposed B tollpost as a smaller open work shelter with a raised dry deck, sheltered weighing stock, clear approach, repaired timber and plaster. I used the Director's actual joined shed and Carter's Rest as references and placed them in the browser. I did not reproduce them as finished new buildings. The controlled pair was a six-post frame with two plates, three ties and two roof slopes. Both implementations used metre dimensions, post X −3/0/3, front and rear at ±2, 7 m cover, 2 m rise and 2.72 m run. I compared renderable results in the same browser rather than comparing different beauty renderers.

**The edit test.** In [Blender](../../CODE/Prototypes/LandingStudy/blender.py) I edited two meshes in place, subdividing each and applying a 190 mm sag between supports. The support digest stayed `4fd6f5a485d79db3…`. In [Three](../../CODE/Prototypes/LandingStudy/workshop.js) the cover buffers kept the original coordinates. A roof-only call displaced them and inserted two fringe groups, preserving serialized post, plate and tie positions, rotations and vertices. The test does not certify constraints, joints, materials or repeated fringe reflow. A second change of sag would need to refresh an already-created skirt. The deployment batch loses part identity. Corrections belong upstream.

| Trial | Attempts and correction | Observed evidence | Verdict |
|---|---|---|---|
| Shared bare frame and sag | Two authored passes per tool, one common pitch correction. One initial roof form and one revised form per pass | First oblique render showed inverted slopes and protruding rafters. Signs depend on the basis. Corrected ridge and both protected-frame checks passed | Both tools support targeted editing. Blender's indiscriminate subdivision grows 156 to 3,588 triangles. Three starts at 924 with directional subdivisions |
| Front infill and ramp | One requested move, one repair, later repeated automatically | Visual group moved but stale world matrices exported an obstruction at X −1.4…1.4. Updating the whole parent before computing bounds moved it to +0.1…+2.9. Old and new portal plus center-post assertions now run during generation | Local grid pass. Footing, capsule, camera and slope validation still needed |
| Shared surfaces and stock | One batch pass, one visibility/export correction for hidden vegetation | Two copies of the same pallet source. Packed scene five primitives. The first foliage GLB was only 136 bytes because a comparison hid its parent | Retain instancing and export checks. Rebuild only affected groups in the next trial |
| Godot interpretation | Two energy settings. One failed direct instancing import, one working fallback. First clerk stop overlapped bodies, second moved alongside | Matching numeric light intensity clipped the roof. Reduced light retained the fibers. Fallback instantiated 2,800 blades. Both peers agreed on the revised stop | A transferable GLB needs engine-specific checks |

The equal work ends at the roof experiment. Only Three received the fringe, assembly, atmosphere, game and batching passes. No comparison of developer speed can be inferred from that extra effort. The second Blender run recorded 28.3 ms for frame construction and save, 37.4 ms for edit and save, excluding application startup and manual-file preparation. One browser revision including fittings, cargo and batching took 19.6 ms, excluding draw and GLB export. These scopes differ. There was no owner modeling intervention or art approval. No reliable measurements of token use, human review minutes or time per accepted asset exist.

![Art and placement checks](Caelmor_Engine_Art.jpg)

**Art assessment · revise.** The lowered edge and open left bay read at 12 m. At 7.5 m the roof crops and the slatted approach and negative space do more work than fibers. At 3 m the view can enter the shell. The ridge and bundles are too regular, the lime field lacks damp staining and patch logic, the bags look turned rather than filled and the repeated ground frequency exposes the grid. At 12 m the large real shed even fills the camera. At 25 m its load stacks, corners and braces describe covered labor better than the generated bay. Carter's Rest has a more specific framed opening but the local model is an unfinished shell. Keep the Director's scale, handling logic and irregular framing as references. The small bay and large warehouse have different jobs. Neither test supports a claim that AI replaced the artist.

**Material decision.** The generator draws deterministic 256² color maps and projects box UVs in approximate world scale. Planks and posts change grain direction, the lathed bag uses profile UVs, metal differs from timber in scalar roughness and metalness. These are provisional surfaces. No calibrated normal, AO or roughness bake, wear masks, texel-density distribution or lightmap UV2 proof. Five uncompressed RGBA8 color maps cost 1.25 MiB before mipmaps, about 1.67 MiB with a full chain. Preserve the existing Blender high-to-low geometry and registered material workflow for broken laps and end grain. Use a shared finish ID and physical repeat instead of serializing a separate canvas per piece. Keep Painter for intentional repairs and Material Maker for repeatable field material. The [Brookoak comparison](Caelmor_Asset_Audit_Brookoak.jpg) explains why finer noise cannot repair a false physical section.

### Exchange and repeatability

[Mesh ledger](Caelmor_Engine_Meshes.csv) · [Inspector](../../CODE/Prototypes/LandingStudy/inspect.mjs) · [Independent Blender import](../../CODE/Prototypes/LandingStudy/roundtrip.py)

| GLB | Vertices | Triangles | Materials / primitives | Bytes |
|---|---:|---:|---:|---:|
| Generated shelter | 4,664 | 2,808 | 4 / 4 | 716,612 |
| Sack and pallet unit | 681 | 660 | 3 / 3 | 437,804 |
| Weathered pier | 1,588 | 864 | 3 / 3 | 429,760 |
| Packed shelter and two pallets | 6,026 | 4,128 | 5 / 5 | 905,140 |
| Re-export of packed bay via Blender | 6,080 | 4,128 | 5 / 5 | 905,780 |
| Local Carter export | 653 | 350 | 2 / 22 | 1,158,208 |
| Local joined shed export | 15,603 | 12,192 | 25 / 26 | 8,662,212 |
| F01/G01 terrain | 4,753 | 9,216 | 1 / 1 | 333,908 |

The browser generated the same site SHA-256 `51903c67bc5f51a1…` across repeat runs. The packed payload has roughly 213 KiB of position, normal, UV and 16-bit index data before object overhead. A separate Blender import of shelter, pallet, pier, site, terrain and expanded grass found zero tiny triangles, absent UV triangles or collapsed UV triangles at 1e−9 thresholds. This misses overlaps, tangent discontinuities, intersections, closedness and density. Vertex count changed across a round trip. Preserve semantic IDs in source and compare bounds, occupancy and surface intent after export.

The local Blender copies resized source images to 256² where possible. The resulting shed packed 59 image entries and the hut six. Their 26 and 21 validator warnings include generated tangent-space concerns. Blender also warned about multiple samplers. Image count and bytes should not be compared directly with the original 77 MB GLB as a matched compression test. The generated site passed Khronos validation, yet [ArchitectureImport.cs](../../UNITY/Assets/_Project/Tools/Editor/ArchitectureImport.cs) requires a format-1 sidecar, source validation, separate collision GLB and further hierarchy and material checks. This study does not forge those assertions. E remains unproven at Unity prefab import.

Three's [exporter](https://threejs.org/docs/pages/GLTFExporter.html) produced a 239,592-byte instanced grass GLB. The validator recorded an unsupported extension informational message despite zero errors. Blender expanded it to 2,800 objects and 22,400 triangles. Godot 4.8 GltfDocument rejected required `EXT_mesh_gpu_instancing` in this build. One 126,636-byte base GLB and 179,200 bytes of ordered float32 transforms worked in MultiMesh. This 305,836-byte fallback is larger and preserves instance control. Use native instance groups per visibility cell. Never assume extension support from the file suffix.


## The playable route

![Three and Godot comparison](Caelmor_Engine_Clients.jpg)

[Client](../../CODE/Prototypes/LandingStudy/scene.js) · [Browser driver](../../CODE/Prototypes/LandingStudy/run.mjs) · [Shared host experiment](../../CODE/Prototypes/LandingStudy/host/Simulation.cs) · [Godot](../../CODE/Prototypes/LandingStudy/native/Main.cs) · [Selected transcripts](Caelmor_Engine_Trials.txt)

The authoritative terrain reference is the [tracked composite regional height field](../../MEDIA/Maps/Lowmark_Terrain/Local_Refinement/composite_regional_height.npy). [Preparation](../../CODE/Prototypes/LandingStudy/prepare.py) takes the inclusive 97 × 49 samples at 8 m for F01 and G01, east 1920–2688 and north 0–384. The prior 9 × 8 sector result stands, 384 m sectors, four 192 m quadrants each, 10.616832 km². The lab uses X east minus 2306, Y height minus 61, Z 317 minus north. Every sample is preserved at float32 precision, and the local origin is the proposed tollpost. Camera and actor interpolation use bilinear heights. The rendered triangular surface can differ between samples.

| Place | What the prototype proves | What remains |
|---|---|---|
| A road head (2226,305) | Default-distance fog removes distant cues. Diagnostic approach captured | Queue, smoke, pale post and downstream skiff are not all built. No valid four-cue acceptance. Previous distances of 112–116 m exceed fog end 65 m |
| B tollpost (2306,317) | New working bay, deck, ramp, wall, sacks, reused pallet, clerk, test avatars, path and interaction cross the sector neighborhood | Authoritative Y, collision volumes, occlusion, movement animation, notice, slate, combat and quest semantics |
| C cart stand and nearby shed | Hand-built hut near the stand as a comparison. Joined shed around estimated (2313.31,276.92), with approximate embed depth | These are reversible study placements. The Director's edited local Blender terrain and the global grid do not share a proven exact registration |
| H drowned pier (2315,231) | Broken boards and posts at the downstream study point, viewed from both sides | Simplified water plane at 59.63 m, abrupt bank and poor landward support. No skiff, depth, swimming, crossing or route proof |

The browser loads real geometry, approximate water and track ribbons, seeded grass with taller clumps near low banks, colored sunlight, shadows and linear fog. There is no dedicated reed mesh or hero prop finish. The in-memory store test used road head → tollpost neighborhood → road head → return. Parent attachment changed false, true, false, true at a 43 m radius. The second visit reused the parsed object. This is a scripted visibility and first-fetch test. The interactive player cannot walk the full sector, there is no GPU eviction, background streaming scheduler or bandwidth-shaped WAN trial.

The browser raycasts the terrain. The native trial projects to a plane. Both send an X/Z destination. The host rounds to a half-metre cell on a 45 × 45 grid, inflates obstacle rectangles by 0.34 m and accepts only adjacent cardinal steps, one per tick. The deck has side guards, the front panel and posts are real exported bounds, cargo footprints are manually specified. The height on deck and ramp is client presentation. This is a small navigation demonstration with 5 m/s nominal movement. It does not establish continuous capsule clearance, permissible climb, height authority, click precision through roofs or a production movement rule. Actor bodies can still overlap and initial spawn is shared. Moving the interaction stop fixed the tested composition only.

**Executed.** Each two-client trial used two real Edge browser contexts. A physical click changed one participant from (−1.5,8) to (−1,9). Subsequent direct commands tested (1.5,2) blocked, (−1.5,0) reached and (2.5,4) beside the clerk. Both clients reported identical player lists at the checked stops and only the sender saw the inspection response. Godot's separate native trial used one client, the same host and an automated command route. The native frame at tick-message 20 showed the interior stop, message 50 the clerk and message 60 the response. The clerk text is invented test feedback. No canonical quest state changes.

| Timed local run | Host ticks | Peak peers | Attempted outbound JSON bytes | Maximum finish lag | Finishes over one tick late |
|---|---:|---:|---:|---:|---:|
| Browser + standalone .NET 8 | 220 | 2 | 14,222 | 58.92 ms | 0 |
| Browser + Godot .NET 10 | 220 | 2 | 14,001 | 40.65 ms | 0 |
| Godot native + Godot | 190 | 1 | 3,813 | 35.81 ms | 0 |

Lag measures completion relative to the intended tick start, including work and scheduling. The clocks ran before connects and after disconnects. Byte totals count attempted messages, excluding framing, TLS and upstream, and cannot be divided by the entire host lifetime to size production egress. One example browser session exchanged approximately 90–100 active ticks. The round-trip tests were on loopback. No packet loss, regional WAN, real concurrency beyond two, hot restart, credential or production replication test.

## What actually ports

**High confidence for the compilation boundary, medium for migration effort.** The [existing project](../../CODE/Caelmor.Runtime.csproj) references UnityEngine.CoreModule. Its source groups contain 88 system files and 21 [networking and persistence files](../../DESIGNS/Networking%20%26%20Persistence). The direct import found was `ResourceNodeRuntimeSystem.cs`, storing a Vector3 in placement/state. The study [core build](../../CODE/Prototypes/LandingStudy/core/Core.csproj) retains netstandard2.1 and C# 9, links 108 unchanged files and replaces one using directive in a generated copy with an alias to System.Numerics.Vector3. No Unity assembly or dummy engine shim. This changes the type identity. Check coordinate sign, field casing, serialization, equality and all external callers before any production use. A public save or wire contract must not be silently changed.

The .NET 8 [verification project](../../CODE/Prototypes/LandingStudy/verify/Caelmor.Validation.csproj) links the three original validation sources, preserving InternalsVisibleTo. **105 passes, zero failures**, including 72 scenarios in 13 suites, 12 injected economy cases, threaded transport proof, real content, gameplay mutations, disk restore and corrupt-save rejection. A full core build emitted 146 nullable warnings. They need triage before release. I also ran Python jsonschema validation of LowmarkGameplay against GameplayContent.schema.json successfully. No full catalog or schema migration was attempted.

| Subsystem and source within [Systems](../../CODE/Systems) unless noted | Portability and actual evidence | Relative effort and remaining boundary |
|---|---|---|
| TickSystemCore, WorldSimulationCore, deterministic indices, phase hooks | Direct. Existing validation plus real `ExecuteSingleTick` in both hosts | Low for core. Choose one clock owner. Guard order, clamps and thread lifecycle |
| RuntimeHost/RuntimeCompositionRoot, RuntimeServerLoop, queues, health | Direct compilation and threaded in-process proof | Medium. Connect a real front door, diagnostics, shutdown and persistence supervision. Lab invokes phase hooks separately |
| Identity, save binding, sessions, lifecycle, onboarding, residency, restore | Direct. Suite coverage includes lifecycle, restore and authority checks | Medium. Real client ownership, reconnect, disconnect cleanup and shard handoff require integration |
| Combat intent, state, resolution, outcomes, replication, gameplay adapters | Direct rules and validation. Existing Unity smoke includes combat | Medium to high. Sight, terrain, hit presentation, animation and timed input must match host rules |
| Inventory, equipment, skills, resource grants, gathering and crafting | Core and economy scenarios execute. Placement requires the vector adapter | Low to medium for established paths. No evidence that every planned skill or equipment feature exists. Rebuild UI and world target selection |
| QuestRuntimeSystem, NpcRuntimeSystem, GameplaySession, GameplayOpportunities | Direct. Scenario tests and Lowmark branch fixtures. Actual game pack loaded | Medium. Preserve state transitions and target IDs. World sensing, patrol surfaces and presentation remain adapters |
| Handshake, inbound freeze and consume, outbound pump, snapshots, counters, spatial interest | Engine-independent source. ZoneSpatialIndex executed in tests here | High for internet deployment. Browser trial sends separate JSON to all peers. No production command pipeline, authentication, reconciliation or area-filtered send in that trial |
| Save adapters, persistence queues, worker, restore, AtomicTextCheckpoint | Direct. In-memory fixtures and real disk checks | Medium to high. Local filesystem binding, database durability, concurrent writers, backup and recovery procedures |
| GameplayContent, schema, [LowmarkGame](../../UNITY/Assets/_Project/Core/LowmarkGame.cs) | DTO and domain validation portable. Unity loader, input and visibility use engine APIs | Medium. Match both serializers and reject missing/unknown fields consistently |
| [PlayableHost](../../UNITY/Assets/_Project/Core/PlayableHost.cs), [TerrainNavigation](../../UNITY/Assets/_Project/World/TerrainNavigation.cs), [bootstrap](../../UNITY/Assets/_Project/Bootstrap) | Heavy coupling to Unity Vector types, capsule casts, NavMesh, raycasts, input and camera | High. Replace boundary adapters. Host rejects remote heights beyond .08 m from the snapshot and coordinates beyond ±1000. Raw global tollpost coordinates cannot be passed through unchanged |
| [UI](../../UNITY/Assets/_Project/UI), [editor tools](../../UNITY/Assets/_Project/Tools/Editor), [world](../../UNITY/Assets/_Project/World) | Engine objects, shaders, prefab identity, floor visibility, binding, scene creation, controls and harnesses | High. Rebuild presentation and engine tests if migrating. Reuse semantics, authored content and visual controls |

The biggest misleading metric would be “108/109 files ported.” That denominator excludes the Unity project, production content conversion and real network operations. The experiment ran the real simulation clock step and zone queries, while the route, connection lifecycle, actors, interaction, artificial workloads and compact protocol were study implementations. The 105 production checks ran separately.

## Measurements

Windows 10.0.26300 as reported by .NET, Ryzen 9 270 workstation per the earlier hardware record. Edge 159.0.4402.72, Node 24.19, Three 0.187.0, Playwright Core 1.66.1, Python 3.13, NumPy 2.5.4, Blender 5.3. Godot 4.8 stable .NET build 6b1d9928d. SDKs 8.0.318 and 10.0.405. The browser used **Radeon 780M** through ANGLE D3D11. Godot used **RTX 5070 Laptop** OpenGL compatibility. The historical Unity test used RTX D3D11. The GPU, workload and pacing differences rule out an engine speed ranking.

### Browser and Unity control

[Browser measurements](Caelmor_Engine_Browser.csv) use 960 × 540 headless WebGL, antialiasing, shadow map 2048, 58° vertical field, focus 1.25 m, pitch 32°, zoom 7.5 m, small repeatable yaw motion. Each row includes 15 warm-up frames then 90 requestAnimationFrame intervals. Median and P95 are sorted indices 45 and 85. CPU seconds are browser-wide CDP process time differences over the full call including setup and warm-up. Draw and submitted triangle counters include shadows. The browser benchmark used the editable version unless marked packed.

| Grass / actors | Calls | Submitted triangles | Median / P95 ms | Worst ms | CPU s |
|---|---:|---:|---:|---:|---:|
| None / 2 | 448 | 19,488 | 6.0 / 6.9 | 7.1 | .93 |
| 2,800 instances / 2 | 449 | 41,888 | 6.1 / 6.6 | 9.6 | .79 |
| 2,800 individual / 2 | 1,438 | 27,408 | 6.1 / 7.7 | 8.5 | 1.27 |
| 28,000 instances / 2 | 449 | 243,488 | 6.0 / 6.7 | 7.2 | .81 |
| 2,800 instances / 32 | 718 | 58,414 | 6.1 / 7.1 | 7.3 | .94 |
| 2,800 / 2 packed | 59 | 41,888 | 6.1 / 6.2 | 6.3 | .27 |
| 2,800 / 2 editable repeat | 449 | 41,888 | 6.0 / 6.7 | 7.1 | .64 |

Individual blades cull independently, hence fewer submitted triangles. Changing the shelter and stock from separate draws to shared surfaces changed only 14 of 518,400 pixels at a fixed view, maximum channel delta 19/255. A large drop in call count and measured CPU time did not improve the paced median. This is evidence for headroom and a lightweight review client. The benchmark reuses a process, accumulates some geometry caches and samples JS heap around 12–44 MB. It cannot establish browser RSS, GPU residency, sustained GC or mobile suitability. The actor load represents simple static shapes. No per-frame skeletal animation, skinned crowd, water shader, full UI or whole-town inference.

In one generation pass the first pre-stream view returned at 606 ms from page time origin. The 8.66 MB shed took about 150 ms for local fetch and parse, the 1.16 MB hut 40 ms. Post-stream draw submission was at 758 ms. No GPU completion fence or cold CDN measurement. No browser GC trace or GPU utilization counters. The original native diagnostic rendered just the five packed meshes at 960 × 540 with VSync off. After light correction it reported 20 draws, .84 ms median, 2.88 ms P95, 287 MB process working set. It lacks the browser ground and sky treatment. **Do not compare these timings as client alternatives.**

The [prior Unity CSV](Caelmor_Asset_Audit_Unity.csv) contains 2,304 samples across 24 cases, including 1080p settlement medians of 26.09 ms full, 13.30 merged and 26.81 distant LOD. These point to the same submission question, with a different actual outcome. This run launched the existing `UNITY/Builds/Windows/Caelmor.exe` using `-batchmode -nographics --caelmor-smoke`. Exit 0, Lowmark and smoke markers, 11 live ticks in 1.151 s. Build revision unknown. A fresh isolated Unity 6000.5.5f1 batch project using project packages/settings exited 198 during licensing. No fresh Unity GLB, Web build, graphical comparison or current-source player verification is claimed.

### Server and persistence

[All 24 paired records](Caelmor_Engine_Server.csv) use .NET 10 on both sides, standalone Release (d) and optimized Godot tools Debug (g). Three fresh process pairs in d then g order. Within each process, 10 → 100 → 500 → 1,000 synthetic entities, each 20 warm-up and 120 synchronous measured ticks. Every entity updates and queries the actual spatial index. One in 20 requests a short path per tick, staggered. A separate repeated 28-step route precedes the sweep. Median of the three per-process medians and P95s below. Working set is sampled at the end of each row in decimal MB.

| Entities | .NET median / P95 ms | Godot median / P95 ms | .NET / Godot RSS MB | .NET / Godot managed allocation MB per 120 |
|---:|---:|---:|---:|---:|
| 10 | .075 / .169 | .030 / .041 | 44 / 151 | 1.49 / .11 |
| 100 | .724 / 1.015 | .332 / .555 | 44 / 153 | 14.52 / .85 |
| 500 | 1.365 / 5.213 | 1.018 / 3.006 | 46 / 160 | 72.28 / 2.74 |
| 1,000 | 2.019 / 2.498 | 1.635 / 3.153 | 48 / 165 | 144.40 / 5.42 |

Zero measured ticks exceeded 100 ms. Worst single values across rows were 7.20 ms standalone and 13.66 ms Godot. At 1,000 the median total CPU time was about 281 ms per 120 ticks on each, with median 17 versus one generation-zero collections. Godot native allocations are outside the managed counter. The isolated route median/P95 was 85.1/112.4 µs managed versus 5.7/9.1 µs native over 1,000 requests after 100 warm-ups. Godot wins this path query. The simple managed search allocates fresh dictionaries and a priority queue per request. This is evidence about these implementations. Pool or substitute the standalone search before buying an engine for that difference.

The 500 row sometimes had higher P95 than 1,000. Fixed order, tiered compilation, caches and short sampling allow that inversion. No causal explanation was isolated. The bots converge, sometimes route to their current destination, can overlap, never open sockets and omit combat, saves and packet serialization. The experiment is **not a 1,000-player capacity test**.

The real AtomicTextCheckpoint wrote a 65,536-byte constant with synchronous disk flush, replacement and a previous copy. After five warm-ups, 100 write/read pairs measured 7.47/9.38 ms median/P95 write and .29/.48 ms validated read. The check compared the text directly. It omits JSON encoding, multi-user storage and crash injection. Use the existing persistence worker or a safe boundary. Keep blocking IO off the tick. The original fixture separately verifies actual content and restore behavior.


## Operating cost

**Local testing cost incurred by this assignment was zero in paid infrastructure.** Prices checked 19 December 2026. This is a planning model in USD before taxes, staffing, vendor changes, account-specific discounts, authentication service, extra monitoring, backups, replicas, failover networking or distribution platform fees. Concurrency here is sustained simultaneous players, not registered accounts, peak marketing targets or monthly active users.

The same server allocation is used for each architecture at equal gameplay workload. No credible capacity conversion exists from these synthetic timings to a cloud shared CPU. A or E can initially use the approved local host for solo play. A cloud host is necessary only for sessions that actually need one. The lab demonstrates C and B as local dedicated processes and D as the latter with a native client. Client technology alone does not set server spend.

* [DigitalOcean basic Droplets](https://www.digitalocean.com/pricing/droplets) show $6 for 1 GiB, $12 for 2 GiB and $24 for 4 GiB / two shared vCPUs, with 1,000, 2,000 and 4,000 GiB transfer respectively. [Additional outbound traffic](https://docs.digitalocean.com/products/droplets/details/pricing/) is $0.01/GiB. Allow **100 sustained players per $24 process box as an assumption**, plus one spare from 500. Small-room costs use one $12 box. This is a budget unit pending a real soak.
* [Managed PostgreSQL](https://www.digitalocean.com/pricing/managed-databases) Standard base tiers used below are 1/2/4/8 GiB at $15.15/$30.45/$60.90/$122.10. These are hypothetical operational tiers. No production persistence rewrite is implied. Placing backups and logs on the same disk is inadequate.
* [Cloudflare R2 Standard](https://developers.cloudflare.com/r2/pricing/) has 10 GB-month, 1M writes and 10M reads in the monthly free allowance and no egress charge. Assume 20 GB versioned distribution, fewer than 1M writes, 100 origin reads per session and no further edge-cache reduction. Excess reads $0.36 per started million. Current storage $0.015 per extra GB-month. The posted change to $0.0185 from January 2027 for new subscriptions and March 15 for existing subscriptions raises this storage component by $0.035. Free allowances assumed unused elsewhere.
* Each player receives an assumed 8 KiB/s on average over 720 hours/month, including game traffic overhead. Egress = 19.7754 GiB × concurrent players. Client installations use separate object storage. A two-hour mean session implies 360 starts per sustained slot. Assume 10% fetch a 200 MB client and the rest 10 MB deltas. That is 29 MB/start or 10.44 decimal GB/slot-month. These are scenarios, not measured Caelmor packages or assumed unique users.

| Sustained players | Game boxes | Database | Game egress GiB | Client transfer GB | Distribution | Monthly subtotal |
|---|---:|---:|---:|---:|---:|---:|
| Local development | $0 | $0 | 0 public | 0 public | $0 | **$0** |
| Private remote trial, small assets within free tier | $6 | Local test files | Within allowance | Variable | $0 | **$6** |
| 10 | $12 | $15.15 | 198 | 104 | $0.15 | **$27.30** |
| 100 | $24 | $30.45 | 1,978 | 1,044 | $0.15 | **$54.60** |
| 500 | $144 | $60.90 | 9,888 | 5,220 | $3.03 | **$207.93** |
| 1,000 | $264 | $122.10 | 19,775 | 10,440 | $9.51 | **$395.61** |

All base rows fit the respective transfer allowances. At 1,000, if only 50 players fit per box, 21 boxes raise the subtotal to $635.61. At 32 KiB/s with the original 11 boxes, about 79,102 GiB outbound exceeds 44,000 GiB by about 35,102 GiB, adding about $351. Charging for downloads per GB elsewhere would change the comparison. A desktop patcher can also fetch small hashed bundles. A browser is not guaranteed a smaller client. The largest unknown is peak fan-out of genuine simulation snapshots and the number of occupied rooms, followed by content churn and database reliability targets.

### Deployment decisions

**Browser.** Publish immutable hashed GLBs, maps and JS bundles behind a short-lived version manifest, retain a rollback set, cache at the CDN, deliver an initial playable cell and load beyond sightlines. Set explicit budgets for eviction, decoder stalls and invalidated patches. The lab serves local modules directly. It includes neither public deployment nor a release bundler. Native clients can use the same content strategy but need platform packaging, signed updates and launcher support.

**Transport.** A versioned application protocol over standard secure WebSockets can serve either runtime. [Godot WebSockets](https://docs.godotengine.org/en/stable/tutorials/networking/websocket.html) support native and web clients. The lab uses a .NET listener in both hosts and a native WebSocketPeer or browser WebSocket. Do not expose the test service. It has a loopback origin check, simple text, a lifetime connection cap and no real identity. In production, authenticate at admission, bind identity on the host, validate sequence, ownership, visibility and command rate, bound packets and queues, and instrument rejection, age and disconnection. Route into existing handshake, command freeze, execution and interest-filtered replication. Treat slow-client backpressure and stale reliable delivery as load tests. Protect cookie-based flows against cross-site requests, renew and revoke sessions and avoid sensitive logs. See [OWASP WebSocket guidance](https://cheatsheetseries.owasp.org/cheatsheets/WebSocket_Security_Cheat_Sheet.html).

Keep database access private and version migrations reversible. Monitor per-room tick latency and queue age, allocation, outbound bytes per recipient, persistence failures, recovery lag and user-visible stalls. Scale separate cooperative rooms first. Drain at a safe checkpoint and reconnect with a validated state. Region or cross-host handoff adds authority and recovery complexity. [Provider DDoS protection](https://docs.digitalocean.com/platform/ddos-protection/) needs application-level admission controls and cost alarms. No public test or production security assessment occurred.

**Distribution and support.** [Godot dedicated server documentation](https://docs.godotengine.org/en/stable/tutorials/export/exporting_for_dedicated_servers.html) covers headless launch and stripping client resources. Here the full tools binary ran headless. A stripped export may change RSS. [Godot web export](https://docs.godotengine.org/en/stable/tutorials/export/exporting_for_web.html) currently excludes Godot 4 C# projects. [Unity Web restrictions](https://docs.unity3d.com/6000.0/Documentation/Manual/webgl-technical-overview.html) and [networking guidance](https://docs.unity3d.com/6000.0/Documentation/Manual/webgl-networking.html) make a Unity Web client with separate authority another credible control. Managed threading and direct sockets constrain moving the host itself into a browser. No Unity Web build ran. Neither browser path obviates shader, memory and input testing.

[Unity Personal](https://unity.com/products/unity-personal) eligibility concerns revenue and funding in the preceding twelve months. A licensing failure does not prove ineligibility. Check entitlement automation before projecting seat savings. [Godot](https://docs.godotengine.org/en/stable/about/complying_with_licenses.html) and Three.js use MIT terms with notices. Preserve dependencies' respective notices and separately clear asset rights. Prefer a supported, patched [.NET LTS](https://dotnet.microsoft.com/en-us/platform/support/policy/dotnet-core) for any independent future service. The bundled SDK 8 control was local only.

## Production decision

### What to keep and what to change

1. **Director owns the authored place.** Choose silhouette, work sequence, landmarks, sightlines and final weathering. Keep the hut, shed, cultural variations and exceptional repairs editable in Blender. A catalog cannot decide whether the player can infer what happened on this bank.
2. **One owner per component.** A Blender source owns hand geometry, a recipe owns repeatable bays, dressing and variant transforms, existing tools own terrain and registered materials. Retain asset IDs, pivots, units, local basis, generator revision, seed, dependencies, rights, authored overrides and ownership in the appropriate existing project records. Camera files and test results can be disposable. A flattened render batch must never be the only editable source.
3. **AI proposes, tests and narrows changes.** Begin from a real asset and a camera path. Query object names and bounds. Render clay and lit views at 3, 7.5 and 12 m from both banks or approaches. Change just the owned node. Compare protected transforms, door sweep, collision negatives and a saved camera image. Keep physical material relief in baked sources. Programmatic Blender can do this too. Use the browser when a human or agent benefits from live interaction, fast playback or a portable inspector. Avoid a parallel world editor and a permanent production browser dependency until measured.
4. **Compile for the consumer.** Build validated visual and collision outputs from the same semantic openings. Keep local exceptions outside regenerated groups. Batch compatible static pieces within visibility and floor ownership. Keep doors, interaction anchors and state swaps addressable. Place with explicit terrain datum and test the actual ramp. Keep Unity scene and prefab identity stable on reimport. If the existing architecture contract is unsuitable for props, request a bounded adapter decision before changing it.
5. **Verify where the player stands.** Stable camera captures, unlabelled Director review, CPU and memory checks, a host-approved round trip and a return after save. The agent may reject a broken asset. Only the Director can confer artistic acceptance or approve a new foundation.

### Labor and payback

These are sensitivity calculations in person-days, **not measurements or a delivery schedule**. One day represents six focused hours. Scope is parity with the current playable slice plus a repeatable build and proof. It excludes the remaining world, broader online hardening and later feature expansion. Re-estimate after a second independent asset task. Work common to every option, including production networking, should cancel out when comparing options.

| Option | Estimated initial effort | Dominant tasks and downside |
|---|---:|---|
| A · improve current loop | 4–12 days | Entitlement and repeatable batch scene, door tests, reusable prefab control. Low risk if licensing is recoverable |
| E · add narrow workshop | 8–24 incremental days | 2–5 semantic controls, 3–10 export binding, 3–9 parity and review. Risk of duplicate authority |
| C · browser client and standalone host | 70–160 incremental days | 10–25 transport integration, 15–35 spatial and camera parity, 25–60 visuals, controls, HUD and content, 20–40 build, recovery and regression |
| B · browser plus Godot | 80–185 incremental days | C range plus 10–25 for engine process, bridge, scene query parity and deployment, before any demonstrated offset from reusable navigation |
| D · native Godot C# | 55–135 incremental days | 15–35 world and import, 15–40 UI and presentation, 10–25 movement and adapters, 15–35 QA and packaging. Browser port excluded |

Break-even sites = initial hours ÷ (hours saved per **accepted** site minus maintenance and rework per site). If the denominator is zero or negative there is no payback. Using example investments of E 16, C 115, B 132 and D 95 days, rounded up to whole sites below. A “site” is a usable approach and return, not a sector. The number of sites left is unknown.

| Gross hours saved / recurring overhead | Net per site | E | C | B | D |
|---|---:|---:|---:|---:|---:|
| 2 / 1 | 1 h | 96 | 690 | 792 | 570 |
| 6 / 2 | 4 h | 24 | 173 | 198 | 143 |
| 16 / 4 | 12 h | 8 | 58 | 66 | 48 |

At two accepted sites per month the middle row implies roughly 12 months of subsequent production for E and 86.5 for C. Add implementation time. If C and E give exactly the same authoring savings, **C cannot repay its additional cost from authoring**. With 60 sites remaining as an example, C must save another 9.9 hours per site over E just to cover (115−16) × 6 hours. Browser reach could justify a separate product decision. No such requirement was assumed.

### Sequence and stop conditions

| Order | Action and dependency | Acceptance evidence | Stop or escalate |
|---|---|---|---|
| 1 | Restore sanctioned Unity batch capability and rerun the existing control | Fresh build, stable import identity and traversable opening with positive and negative controls | Unavailable entitlement remains a real operational blocker. No license workaround |
| 2 | Compare Blender-only with a Three-assisted handoff on B and one held-out pier or storage asset | Same brief, equal timebox, reversed order, protected edit hashes, original and revised camera set, clean regeneration from Git and approved sources. Record failed trials, operator minutes, agent wall time and review cycles | Drop the extra workshop if it adds a second correction surface without net savings |
| 3 | Prove an inhabited approach in the actual client | A four-cue sightline resolution, terrain and ramp contact, state swap, collision and line of sight on both clients, restore, representative camera path and target-device profile | Hold site acceptance until viewer and technical checks agree |
| 4 | Only if browser delivery or recurrent automation failure changes the decision, test C and D against a single real Lowmark branch | Existing host admission and snapshots, one quest, combat, checkpoint restart, asset update, a remote two-player session and a moving-camera stress run on matched hardware | Request Director approval before changing engine, schema, save or network authority |

**Independent challenge.** The strongest argument against E is that Blender already made the protected edit and Unity already executed the highest-value gameplay checks. A small camera harness and import fix may capture most of the win without Three. The strongest argument against C is that the prototype exercised a local graph and short grid, while shipping Caelmor needs long traversals, stateful animation, UI and physical queries. The strongest argument for B or D is the measured native navigation result and functioning second client. A stripped Godot server and a pooled C# pathfinder could change the comparison in either direction. Neither was tested. A hard browser requirement would change D's viability. A recovered Unity runner would improve A and E immediately.

**Decision for this milestone · retain Unity, test the authoring loop, withhold migration.** The next evidence worth buying is an accepted, traversable location and the labor spent producing it twice under controlled conditions.
