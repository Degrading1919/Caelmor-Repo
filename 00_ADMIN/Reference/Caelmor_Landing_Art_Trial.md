# Whisperflow Landing · Controlled building production trial

19 December 2026 · Creative Director review · Experimental assets only

**Use Blender as the primary editable source for buildings. Use Three.js for independent GLB inspection and selectively for shape or placement experiments.** I would take **A** into the next in-engine review, with B's inclined ramp and more gathered sail as references. Both read as the same river crew's shelter from play distance. B has the better close-up cloth and ramp, but the shelter costs 3,236 more triangles and its authored scene still needs a Blender finishing pass. The smaller prop reverses the geometry result. There is no demonstrated advantage in hours to accepted artwork for either workflow.

[Open the four assets and editable sources](../../CODE/Prototypes/LandingArt/README.md) · [A, full image](../../CODE/Prototypes/LandingArt/Views/Crew_A.jpg) · [B, full image](../../CODE/Prototypes/LandingArt/Views/Crew_B.jpg) · [Lessons learned](Caelmor_Landing_Art_Case_Study.md)

**Release status.** All four visual GLBs and four proxy GLBs passed format validation and reimport. Both assemblies ran in Edge. Both supported the sampled routes. Unity 6000.5.5f1 returned 198 before import because the Editor had no valid license. No prefab, shader, navigation, camera or gameplay pass in Unity. These are finished experimental assets awaiting integration and art acceptance. Nothing was added to the game.

![A and B, overview and the two player zoom settings](../../CODE/Prototypes/LandingArt/Views/Approach.jpg)

## The place and the control

I chose proposed **D, crew shelter and fire**, an outstanding working building with a reason for a dry entrance, a wide overhang and waterside repairs. The local planning sheet places a roughly 10 × 7 m roof near east 2315, north 342 in the northwest of G01. The [True Line brief, area D](../../04_CONTENT_PRODUCTION/Quests/Caelmor_Lowmark_Quest_The_True_Line.md) calls for a drying sounding line and a broken skiff oar. The counterweight, loose binding, cut shaft, blade leaning against the post, timber stack and net belong to that work. A patched dyed sail is my proposed recognition cue. Its color and use need Director approval. No new canon. The hearth is cold and reusable. Dace, his boots, smoke, firelight, interactions and respawn logic are outside these static assets.

I took two risks identified in the [production audit](Caelmor_Asset_Production_Pipeline_Audit.md) as test cases. An apparently open entrance could be solid, and a valid material package could still look physically wrong. The [engine study](Caelmor_Engine_Feasibility.md) left open whether a browser workshop made accepted assets cheaper. Each approach therefore had to deliver the same silhouette, functional uses, surfaces, background, navigation challenge and separately reusable hearth. The two solutions share the art direction and dimensions on purpose. One agent authored both, with A built first. This is a paired implementation trial with knowledge transfer, not a blind comparison between artists.

![Director's local shed and hut compared on the review patch](../../CODE/Prototypes/LandingArt/Views/Controls.jpg)

The Director's **grain shed** is strongest where its diagonal bracing surrounds negative space, and the straw, barrel and stored load identify its purpose at a glance. Its deck has a stronger worn traffic pattern. Our ramp and low roof give the approach a similarly clear direction. The small oar and line are much weaker gameplay signals than the grain. The **hut** source here is the 7 × 5 m wall shell also described in the earlier audit. Its calm plaster bays and narrow timber edges influenced the sheltered back. It supplies no finished roof comparison. I left the two benchmarks at source scale, recentered and seated in memory. At the same player offset the larger shed puts the camera inside its bay. Use the wide view for silhouette. This does not establish equal screen coverage or comparative art scores.

### What the images support

* **At 7.5 m**, the ramp, line coil, angled work bay, hearth and woad cloth carry the scene. The top of the gable leaves the frame. B's deep fold interrupts the straight stripe more naturally. A's quieter front boards give the opening a little more emphasis. The differences are small compared with the lighting change in the [browser control](../../CODE/Prototypes/LandingArt/Views/Browser.jpg).
* **At 12 m**, the pitched hall and low working wing still separate. The blue patch leads the eye across to the fire. The broken blade reads as a plank. If the quest needs instant recognition, move the blade and shaft into a single silhouette against the dark rail before increasing mesh density. Keep the passage clear. The oar currently rewards close inspection.
* **At the sides and rear**, the repairs and sagging net distinguish a working landing from a cottage. B's shake ends vary more. Both roofs show regular dark bands down the low pitch. Both rear walls are cleaner and more evenly divided than the work side. The visible pins, binds and patches help, but repeated cut ends, evenly spaced wedges, broadly uniform plaster and limited contact staining still look generated. I would approve neither as a weathering master. The rough grass and repetitive soil are staging aids.
* **At the hearth**, A reads as a heavily used pot with a distinct bail and squat stone ring. B gives much the same read for 238 fewer triangles and 1,991 fewer exported vertices. I would keep B as the prop candidate if retaining its finished Blender source. Fine chain, knotted line and net detail consume geometry for little screen area. Assess a simpler distant representation only after measuring the populated scene.

![Sounding weight, sail stitching and the separate hearth](../../CODE/Prototypes/LandingArt/Views/Work.jpg)

[Inspect roof courses, net, repaired side and rear together](../../CODE/Prototypes/LandingArt/Views/Fabric.jpg)

### Controls and limits

[render.py](../../CODE/Prototypes/LandingArt/render.py) imports the actual exports, seats them on the same patch sampled from the regional composite at 8 m spacing, locally grades the pad and seeds matching grass. It uses a 99 m patch, not the full live Landing or the Director's authored grade. Blender local X east, Y north, Z up. Player focus (−1.65, −5.6, 1.17) m, orbit 7.5 and 12 m, pitch 32°, yaw 0.28 radians, vertical FOV 58°. Overview 12.55 m at 24°. Close framing 2.7 to 4.8 m. Cycles, OptiX requested, 18 samples with denoising, 1440 × 810, AgX Medium High Contrast, same sun, sky and fill. No player, roof hiding, camera compression, river, crowd or distance fog. Review ground contact again when seating on the real bench. Overall visual widths including overhangs are 10.19 and 10.11 m. The proposed working footprint is approximate. Allow for the ramp and fire beyond it.

## What each workflow did

| Stage | A · Blender | B · Three.js assisted |
|---|---|---|
| Construction | [Python](../../CODE/Prototypes/LandingArt/A/make.py) defines oriented members, section rings, individual board profiles, roof courses, fittings and a draped mesh. Blender bmesh builds the editable objects. | [Node scene](../../CODE/Prototypes/LandingArt/B/make.mjs) with [Three groups, boxes, custom buffers and tubes](../../CODE/Prototypes/LandingArt/B/yard.mjs). Retains face loops and local grain axes alongside triangles. Applies transforms into a transient intermediate for [Blender](../../CODE/Prototypes/LandingArt/B/finish.py). |
| Character | King posts, loose edge lines, stepped transverse boards, relatively flat mended cover. [Weather pass](../../CODE/Prototypes/LandingArt/A/weather.py). | Different truss, staggered roof laps, inclined planks, deeper sail gathers, curved coil and torn repair mesh. [Weather pass](../../CODE/Prototypes/LandingArt/B/weather.mjs). |
| Smaller repeat | [Profile rings, bail, chain and fire ring](../../CODE/Prototypes/LandingArt/A/kettle.py). | [Separate Three build](../../CODE/Prototypes/LandingArt/B/kettle.mjs) with its own mesh layout. Same envelope and reuse constraint. |
| Editable result | 98 shelter objects in named collections. | 1,795 intermediate scene meshes reduced to 104 editable shelter objects. The scene transfer adds another interpretation of faces and coordinates. |
| Finish and export | Both use the same [metric UV, bevel and shader code](../../CODE/Prototypes/LandingArt/finish.py), driven by material and timber axis. | Both use [the same packager](../../CODE/Prototypes/LandingArt/package.py). No browser-only shader or runtime Three dependency in either deliverable. |

These methods test the benefit of adding Three during fabrication when Blender is already available. Neither measures a browser-only workshop with live human dragging. B pays for that intermediate transfer, while gaining a scene graph amenable to it. The inspection benefit applies equally to A.

### Corrections made before sign-off

1. Early front views left the dry bay empty and the building weakly seated. Added individual rubble curbs, canopy bearing members, a repaired windbreak, pins, a drying net, sounding weight, firewood and the sleeve of ochre cloth. Close inspection later showed poor attachment at the sail and net. Added pegs and tied both ends back to posts on each version. The final stills include the corrections.
2. Initial packages had tint loss and tiny substitute images in an image-preservation path. Re-exported embedded images, preserved multiply tints as base color factors, triangulated before tangents and checked the loaded result. The early pair measured 39,964 and 43,992 triangles. Suppressing minor bevels and simplifying curb detail saved more than the additions cost, about 24% net on each. The extra tangent data and corrected maps mean fewer triangles did not make the first files smaller on disk.
3. Small plank seams left missed floor probes. Added continuous backing under the walking lane. A later path test found a different flaw shared by both collision layouts. A 5 mm gap between deck and apron disconnected the workbench in the sampled grid. Extended the apron proxy 25 mm toward the deck to give a 20 mm overlap. Retested both destinations. The reported failure is reproduced on A. The same original dimensions existed on B, whose pre-fix failure was not separately asserted.

## Equivalent revision after completion

![Matched pre-change and post-change GLB views](../../CODE/Prototypes/LandingArt/Views/Revision.jpg)

Move the entrance about 0.68 m toward the workbench, increase nominal width from 1.88 to 2.36 m and stow the hanging tackle on the eastern jamb. Clear width between newels changed from 1.716 to 2.196 m on A and 1.723 to 2.203 m on B. The front wall, ramp and proxies must agree.

[revise.py](../../CODE/Prototypes/LandingArt/revise.py) opens an existing baseline, replaces six Access objects, translates the tackle and compares every other mesh's name, matrix representation, vertices, polygon indices, UVs and material names. A calls its Python entrance routine. B emits just 32 Three scene meshes for the patch. Both preserved the protected sets across three replays, **88 A and 93 B**. One patch per build, no detected protected-object regressions. No human mesh repair. These checks do not protect arbitrary changes inside replaced objects, shader graphs, custom modifiers or unsaved edits. Full regeneration overwrites the lab files. Keep hand work in the editable source and limit subsequent changes to named groups.

### Movement evidence

[walk.py](../../CODE/Prototypes/LandingArt/walk.py) reimports both visual and proxy files. For each entrance, nine sightlines through the center and ±0.35 m at three heights stayed open. Controls on both sides hit and a former opening point at X −2.599 was blocked after the change. Along 196 stations at 31 mm spacing, center and two flanks had no missed surfaces. Largest central sample step was 38 mm on A, 26 mm on B and 6.38 mm on the proxy. Maximum sampled visual-to-proxy height discrepancy was 36.8 and 26 mm. B's ramp is preferable here. These are samples, not a full surface bound.

![Sampled route from the fire approach into the hall](../../CODE/Prototypes/LandingArt/Views/Route.png)

[route.py](../../CODE/Prototypes/LandingArt/route.py) searches a 10 cm grid with eight-way movement, no diagonal corner shortcuts, 6 cm maximum neighbor step, 31 cm radius sampled at twelve perimeter points plus center and 1.82 m headroom. These are trial assumptions. On a planar approximation of the graded pad both proxies gave a 9.33 m route from (2.6, −6.6) to (−1.9, 0.4), past the hearth and through the gate. A separate four-way flood reached (2.4, 0.4) by the workbench. Eighteen simple solids per shelter, two per hearth. No roof proxy, swept capsule, network movement, camera or live terrain collision test. The tight turn into the side bay needs a real controller check.

## Costs and verification

[Export measurements](../../CODE/Prototypes/LandingArt/Metrics.csv) · [Process times](../../CODE/Prototypes/LandingArt/Times.csv) · [Browser runs](../../CODE/Prototypes/LandingArt/Browser.csv) · [Selected execution output](../../CODE/Prototypes/LandingArt/Trials.txt)

| Delivered visual | Triangles | Split vertices | Primitives | Materials | Images | GLB bytes |
|---|---:|---:|---:|---:|---:|---:|
| Shelter A | 30,152 | 72,259 | 21 | 11 | 19 | 9,129,076 |
| Shelter B | 33,388 | 79,595 | 21 | 11 | 19 | 9,500,624 |
| Hearth A | 4,110 | 11,326 | 6 | 6 | 10 | 2,022,608 |
| Hearth B | 3,872 | 9,335 | 6 | 6 | 10 | 1,925,620 |

All eight binaries had zero Khronos validator errors and warnings. Informational unused tangents and objects remain. After Blender import, zero near-zero triangles under 1e−10 m², missing visual UV triangles or collapsed visual UVs by the 1e−9 cross-product threshold. UVs are tiled with intentional overlaps. There is no unique lightmap unwrap. Split vertices are high for the triangle count because pieces, normals and projections break continuity. Each collision asset adds 216 or 24 triangles for shelter or hearth respectively.

**Materials.** [surfaces.py](../../CODE/Prototypes/LandingArt/surfaces.py) resamples tracked Lowmark timber, weathered joinery, masonry, iron, lime, riven oak and hemp. The internal Reed filename denotes the Brookoak shingle bake. Oak repeats over 3.2 × 0.8 m and the shake field over 1.28 × 2.4 m with pitch compensation. Normal maps are renormalized and data maps carry roughness in green and metal in blue. Shared images and distinct tint factors avoid unique paint per board. Across all visual files there are 19 unique embedded image hashes. Each shelter still carries 5,451,927 PNG bytes and each hearth repeats 1,444,836. A full RGBA8 mip estimate per file is 21.33 and 5.83 MiB respectively. That is arithmetic, not measured VRAM. Consolidate by verified image identity during import, preserving tints and normal settings. Measure actual texture instances before relying on sharing.

| Automated step, three fresh processes per method and stage | A median ms | B median ms |
|---|---:|---:|
| Build and save original shelter | 2,005 | 2,360 |
| Build and save hearth | 1,936 | 2,064 |
| Targeted entrance revision | 2,257 | 2,540 |
| Median of paired run totals | 6,153 | 6,904 |

PowerShell elapsed time includes Blender startup and the extra Node call where used. The second round reversed order. Totals exclude material preparation, packaging, testing, rendering and writing the scripts. Final in-process packaging took 1.314 s for A then 0.127 for its prop, 0.644 for B then 0.132 for its prop. Importer warm-up favors the later files. The 0.751 s difference in median automated totals is small compared with art review. Token counts, active human minutes and total agent labor were unavailable. No Director modeling intervention was required during the run. There is no measured payback in accepted assets per day.

**Browser control.** [preview.mjs](../../CODE/Prototypes/LandingArt/preview.mjs) used local intercepted requests, headless Edge 159, Three 0.187, WebGL antialiasing at 1280 × 720, Radeon 780M through ANGLE D3D11, one shelter plus its hearth. No ground, shadows or gameplay. ABBA with fresh pages, 25 warm-up and 120 moving frames each. Both medians 6.1 ms, P95 6.2–6.3 ms, worst 6.8 ms. Local load through parse 223–225 ms A, 226–231 ms B. Both submitted 26 calls, 30 texture handles, 34,166 versus 36,684 triangles in the last view. Culling explains why submitted and stored geometry can differ. Frame pacing limits this comparison. No isolated GPU cost, settlement throughput or Unity draw count follows.

### Decision for the next location

1. Keep one editable Blender assembly with stable part names. Have the Director set the read from the approach, occupation, damage history and palette. Let the agent fabricate, inspect from both sides, test changed and unchanged parts, and show the exported assets at both zooms.
2. Use the small browser preview for either source. Add Three authoring only for a task that specifically needs live placement, curved geometry or scene manipulation and demonstrates lower correction effort. No persistent second scene database, engine switch or new schema.
3. Before promotion, require a licensed [isolated import](../../CODE/Prototypes/LandingArt/test_import.ps1) for all four packages. Check scale, surfaces and normals, prefab reimport ownership, paths to the hall and the workbench, blocking outside the new opening, overhead camera behavior and the fire approach on the real grade. Compare the chosen version beside the grain shed under shipping light and with smoke at distance. The Director decides if the signal and weathering belong at this landing.
4. Challenge this conclusion with a different building and reversed authorship order. Log hands-on correction minutes, rejected passes and time from brief to accepted in-game result. A single author and common finishing stack favor convergence. A browser-first operator could still win on placement-heavy work. This trial provides no reason to maintain two building pipelines.
