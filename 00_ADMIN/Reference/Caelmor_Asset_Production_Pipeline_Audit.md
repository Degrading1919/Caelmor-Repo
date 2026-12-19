# Caelmor asset production pipeline audit

**Independent review for the Creative Director · 19 December 2026 · Revise before scaling**

Reviewed [main at aba8515](https://github.com/Degrading1919/Caelmor-Repo/tree/aba8515b3ddc81b1534f2e0fdca39369e03cf328). This report proposes production choices. It changes no canon, roadmap, shipping assets or runtime contracts.

[Findings](#findings) · [Capability inventory](#capability-inventory) · [Whisperflow](#whisperflow-landing) · [Production method](#production-method) · [Priorities](#remediation-order) · [Verification](#verification-record) · [Case study](Caelmor_Asset_Audit_Case_Study.md)

## Executive assessment

**Build one working landing. Suspend expansion of the building catalog until the player can read, reach and use it.** Keep the terrain math, structural generator, material bakes and masked scatter. Spend the next production effort connecting hand-built sites to those tools and to Unity. The present pipeline is a capable offline workshop with several working, isolated engine demonstrations. It has yet to demonstrate repeatable delivery of a finished location.

The strongest evidence comes from cases where the tools disagree.

* A generated cottage and grain store passed validation. Both exported solid walls across their visibly open, stair-served bays. Eighteen of eighteen approach rays hit invisible barriers.
* All 80 region/type defaults validated. Across nine three-seed comparisons, only the Lowmark smithy and Thornfell gatehouse changed the measured massing in all three samples. Changing household means did more to the Lowmark cottage than changing its seed.
* The Director's open shed communicates covered work and storage better than the generic grain store from the tested approach. The joined shed has 25 materials, nine roots and no architecture sidecar. Its authoring value and runtime readiness differ substantially.
* The road-head brief requires four cues in one glance. Two are over 110 m away in the local proposal. The playable technical scene finishes fading to fog at 65 m. This is a layout and presentation decision to resolve before detailing the bank.
* On the existing settlement player, merging visible foliage submissions preserved the captured frame and reduced median frame time from 26.09 to 13.30 ms. Forcing distant low-detail plants reduced submitted triangles but left the median at 26.81 ms. Fix submission before thinning the meadow.
* No measured labor comparison establishes a whole-world return on procedural development. There is evidence to reuse it for constraints, repetition and verification. There is insufficient evidence to finance a universal architecture or settlement generator.

**Recommended production unit** — a walk from one recognizable landmark to the next, including the work people do there, both approaches, collision, state changes, lighting and one neighboring sightline. Use sectors to locate and divide work. Release a site for reuse only after the Director accepts the view and a player build passes traversal and cost checks.

## Authority and evidence

The [Core Vision](../../01_PRE-PRODUCTION/1.1%20Core%20Vision/Caelmor_Phase1_1_Core_Vision.md), [Pillars](../../01_PRE-PRODUCTION/1.2%20Pillars%20%26%20Tenets/Caelmor_Phase1_2_Pillars_and_Tenets.md), [Feature Set](../../01_PRE-PRODUCTION/1.3%20Feature%20Set%20%26%20Scope/Caelmor_Phase1_3_FeatureSet_and_Scope_Boundaries.md) and [Technical Foundation](../../01_PRE-PRODUCTION/1.4%20Technical%20Foundation/Caelmor_Phase1_4_Technical_Foundation.md) favor quiet discovery, grounded spacing, authored landmarks, player camera control and host authority. Apply the no-procedural-generation boundary to the delivered world. Offline variants are candidates for deliberate selection and placement. No runtime lottery, automatic camera rescue or new replicated simulation is proposed.

[Protocol §5.6](Caelmor_Master_Assistant_Protocol.md), [artistic methodology](Caelmor_Artistic_Methodology.md), [manifest](Caelmor_File_Manifest.txt), [consolidation](Caelmor_Repository_Consolidation.md), [AGENTS](../../AGENTS.md) and [roadmap stages 37–38](../Roadmaps/Caelmor_Roadmap.md) govern delivery. Those stages remain unchecked. Treat older PRs, the legacy workspace, recovered ZIPs, galleries and performance summaries as historical controls. In particular, PR 85 and the 0.12 studies predate the production geometry change at the reviewed head. No milestone is advanced here.

**Evidence key** — **V** verified in source, files or this run. **D** reproduced defect or incompatibility. **H** historical result or feedback. **J** independent judgment. **?** hypothesis needing a test. **CD** decision reserved to the Director. Blocker means unsafe to accept the affected use. High means likely repeated rework or loss of a critical player cue. Medium means contained risk. Confidence attaches to the observation, with the limit stated separately.

Paths below use these roots. All references resolve against the reviewed commit unless marked local.

| Key | Source |
|---|---|
| A | [CODE/Scripts/architectural_generator](../../CODE/Scripts/architectural_generator) · Python modules under `caelmor_architecture/` unless stated |
| T | [CODE/Scripts/terrain_generation](../../CODE/Scripts/terrain_generation) |
| Vg | [CODE/Scripts/vegetation_scatter](../../CODE/Scripts/vegetation_scatter) |
| M / P | [MEDIA/Materials](../../MEDIA/Materials) / [procedurally_generated](../../MEDIA/Materials/procedurally_generated) |
| B / R | [MEDIA/Maps/Lowmark_Blockout](../../MEDIA/Maps/Lowmark_Blockout) / [Lowmark_Terrain](../../MEDIA/Maps/Lowmark_Terrain) |
| U | [UNITY/Assets/_Project](../../UNITY/Assets/_Project) · Editor tools under `Tools/Editor/` |
| S | [A/evidence/lowmark_settlement](../../CODE/Scripts/architectural_generator/evidence/lowmark_settlement) |
| Z | [Lowmark POI requirements](../../04_CONTENT_PRODUCTION/Zones/Caelmor_Lowmark_POI_and_Zone_Requirements.md) and [terrain conflict register](../../04_CONTENT_PRODUCTION/Zones/Caelmor_Lowmark_Terrain_Narrative_Conflict_Register.md) |

## Current pipeline architecture

1. Dossiers and quest requirements establish place and action. Planning maps, control points, provisional offsets and local Blender scenes express different stages of site design. Only some share a recoverable global datum.
2. T generates continuous hydrology and surfaces, local refinements, GLBs, map sheets and a Unity inspection payload. Blender can align these, then the operator must choose grades, bearings, walk lines and footprints.
3. A creates editable structures from plans or fitted boxes. The separate wall-kit route uses authored modules and standalone roofs. Handbuilt sheds, gates and site props have no automatic ownership relationship to A.
4. Finishes can originate in generator palettes and per-building atlases, painting baselines, high-poly Blender bakes, Material Maker graphs or local Substance work. The showcase selectively rebinds and repairs assets. No single operation transfers that art direction to the next site.
5. Vg places linked vegetation from guides and masks. S demonstrates site-specific assembly and export. Its player has special material conversion and foliage rendering code.
6. A exports a visual GLB, collision GLB and format-1 metadata. Unity imports through glTFast and project-specific validation into generated resources and a reusable wrapper. A raw manual GLB, the terrain inspector, architecture validation player, settlement benchmark and technical playable scene end on **different paths**. Combining their separate passes into a claim of one playable settlement would be incorrect.

## Findings

### F1 · Blocker · The open service bay collides as a closed wall

**D, high confidence on the exports.** Fresh recommended Lowmark Cottage and Grain Store, seed 17, have stairs to an open platform. In each visual GLB nine rays entered freely. In each collision GLB the same nine struck `Collider Wall 02-01`. The sidecars themselves describe approximate proxies. This is a real mismatch for a usable platform, even where an exterior backdrop might deliberately deny access.

![The same openings with the actual exported wall proxy highlighted](Caelmor_Asset_Audit_Collision.jpg)

**Reproduce** — import visual and collision files separately into factory Blender. Read the service-wing bounds from `construction_zones`. From front Y minus 1.2 m cast 2.2 m north at center X and ±0.30 m, Z = base 0.45 plus 0.4, 1.0 and 1.6 m. Cottage center/front (10.85, 0.48), hits Y 0.390. Grain store (13.758, −0.864), hits Y −0.954. Use evaluated scene ray casts. Orange is a diagnostic material on the imported proxy. No gameplay movement was simulated.

**Cause and remedy** — A/`world_lowmark_thornfell.py::build_lowmark` reserves open edges and adds steps. In `blender_backend.py::_colliders` the open-edge exclusion sits inside the functional-program or open guided-door branch. Both exported programs were null. Ordinary walls fall back to full boxes. Honor explicit open edges independently, preserve closed leaves, keep actual posts solid and give designated steps a walkable approach. Re-run those rays, side-post and closed-wall controls, then capsule, camera and click-path tests in Unity. Merely deleting a collider would leave the raised floor and host path unresolved.

### F2 · High · Structural generation is worth retaining within limits

**V, high for sampled geometry. J, medium for recognition.** A/`engine.py`, `world.py`, `model.py`, `profiles.py`, `geometry.py`, `facade.py` and `roof.py` work from semantic volumes, directed wall edges, opening schedules and polygonal buffers. The roof solver clips competing supported planes, partitions hips, welds seams and splits T junctions. Cover, deck, structural timbers, caps and trim can differ. Regional routines add terrace slopes, bowed spans, piers or stepped masonry. This is a better foundation for editable construction than deforming a completed shell.

It is still an orthogonal, bounded vocabulary. A valid support surface does not establish footings on a riverbank, runoff at a porch, adequate stair access or a credible repair sequence. S/`README.md` records fixes for floating porch supports, eave gaps and terrain stripes. These are historical corrections in that scene. Do not count them as current regressions or assume every newly created building inherits them.

**Test** — 20 types × four regions at seed 17 plus 27 additional generations. All 107 passed the engine validator. The nine extended cases used 17, 42, 93, then 17 again. The three distinct seeds gave three geometry hashes per case, with exact final replay. Counted distinct ordered tuples of zone bounds and eave rounded to centimetres, roof mode and first rectangle axis, following A/`tests/test_seed_massing.py`.

| Cases | Different measured massing out of three | What changes for the player |
|---|---:|---|
| Cottage in each of four regions | 1 in each | Regional section matters more than seed |
| Lowmark barn, grain store, boathouse | 1 in each | A different mesh can retain the same building outline |
| Lowmark smithy, Thornfell gatehouse | 3 in each | Bay proportions and roof hierarchy change. The functional family stays recognizable |

![Matched authoring comparisons](Caelmor_Asset_Audit_Form.jpg)

A further 20 cottage runs crossed four regions with base, modest, affluent, age 100 with maintenance 0.1, and rough workmanship. All validated. Lowmark modest, established and affluent yielded 2, 3 and 4 volumes, main footprints about 5.9 × 4.4, 8 × 6 and 10.1 × 7.6 m. The age pair retained base bounds everywhere and the exact geometry hash in three regions. Surface variation remains possible. The signature misses internal layout, profile subtleties and material changes. It does not prove two meshes identical.

**Art judgment** — Lowmark reads horizontally through work ranges but the repeated front stair, same pale fields and regular roof rhythm make boat and grain use hard to infer without water access or cargo. The exposed truss, furnace and stack make the smithy stronger. Thornfell reads as enclosed and weighty, yet the narrow window rows and clean masonry need an actual retaining slope and approach to explain them. The Mire stair and undercroft change the whole section. Emberholt's parapet and dark reinforced edges are distinct, but the entry loses contrast in shade. Test a lit work opening or reflected court light before adding trim. The camera crops roofs at working distance. The entry and ground cue must carry the read.

**Action** — keep custom programs for Smithy, Market Hall, Stable and Gatehouse (`functional.py`, `function_work.py`, `function_yard.py`). The other sixteen menu entries are not sixteen equally developed operational plans. Author a few distinct arrangements of arrival, service and storage. Test unlabelled silhouettes, then entrances and working routes. Add a new generator rule only when a second location needs the same change. Avoid random skew, ornamental clutter or more seed ranges as a substitute for plan design.

[Regional dossiers](../../LORE/Regions), A/`WORLD_ARCHITECTURAL_LANGUAGES.md` and [Part 6 material readiness](Caelmor_Part6_Regional_Material_Culture_Readiness.md) inform these proposals. Lowmark can show trade and postwar recovery through a patched sill above a wet line, Thornfell through retaining and bridge work, the Mire through replaceable deck ends and raised stores, Emberholt through heat exhaust, angular towers and elevated work access. Assign a specific old use, repair and current owner to focal assets. Do not turn proposed stock names or trade routes into canon.


### F3 · High · The best hand work is outside the recoverable build

**V/D, high on this workstation.** I opened all 34 non-backup Blender files in local `M/working` with script execution disabled. Four were saved in mesh edit mode. Switching only the loaded copies to Object Mode corrected three apparent empty meshes and changed the gate count. Never inventory these through raw polygon data alone. No files in that folder are tracked. The Blender 5.3 user_default directory contained architecture 0.22.0 and lacked the scatter extension in user_default. I installed both tracked ZIPs under isolated preferences and verified their enabled state. Source Python members matched after newline normalization. A successful local install still lacks some inputs.

| Local group | Observed evaluated geometry and use | Decision |
|---|---|---|
| `lowmark/Building_Assets/wood_trimmed_plaster` | Nine wall variants. 1 or 2 m nominal widths, 3 m high, about 0.2 m thick. 36–172 triangles, 2–8 material datablocks per assembly. Ledges project beyond the core. | Reuse the core datum, keep trim out of snap calculations, share finishes. |
| `Building_Assets/roofs`, `test_scene.blend` | Nine two-triangle slope planes at 30/45/60°, differing origins and minor endpoint offsets. Test scene 5,954 triangles, 156 referenced materials. | Retire manual slope tiling for ordinary roofs. Preserve atypical profiles and source files. |
| Stone wall studies under `working` | Wall 3,728 vs hybrid 400 triangles. Endcap 9,076 vs hybrid 812. Hybrid layout 1,882 with 38 referenced material datablocks. Fence gate 344. | Hybrid saves geometry but can multiply bindings. Compare actual joins and silhouette at turn corners before standardizing. The models differ in construction and have no established LOD equivalence. |
| Full-scene and finish studies | Blue-roof house 23,300 triangles and one unresolved direct image reference. Relief review 130,840 triangles across the scene. | Keep as authoring studies. Do not use scene totals as a building budget. |

A/`tests/test_roof_autocomplete_blender.py` loads the local 2 m trimmed, doorway and trimmed-window files. Its ten cases passed locally. A tracked-only checkout lacks these exact fixtures. Preserve original sources and obtain rights evidence for any embedded material. Supply a project-owned untextured fixture for the structural test if the originals cannot travel. Separate optional Director-scene checks from required tests.

**A useful hybrid experiment.** Local B/`carters_rest_hut.blend` has a 7 × 5 m wall shell, top at 2.65 m, 22 render-enabled meshes, 350 triangles, two materials and one mesh without a slot. Both the single Walls selection and all objects failed `roof_selection.infer_bearing`. It expects at least four elongated evaluated cores. In memory I made four 0.15 m thick rectangular guides along the perimeter, inferred a bearing centered at (3.5, 2.5, 2.65), removed the guides and called `build_roof_collection` with 2.2 m rise, 0% modeled shingles and 0.35 m overhang. Seven roof meshes, 1,240 triangles. The rendered ridge and gable closed the silhouette cleanly from the approach. Actual join clearances still require review. Use guides or the existing bearing controls first. Add a rectangle-from-bounds shortcut only if repeated use warrants it.

**Edit safety** — A/`blender_backend.build` stages changes, retains untagged work, handles protected buffers and explicit overrides. Preserve the source box, compatible protected edits and non-generated attachments. Standalone `roof_autocomplete.py` explicitly removes previously tagged roof parts on replacement. Separate an artist's patched eave from that collection's generated ownership. Vg replaces named batches. Pin plants before editing. No blanket guarantee applies to arbitrary edits, renamed slots, structural conversions or links to external textures.

### F4 · Blocker for import · The manual shed needs a separate prefab pass

**V/D, high.** B local files, evaluated meshes and independent GLB decoding. The two Blend files differ in bounds and contents. Joining alone cannot be credited with any reduction.

| Stage | Meshes / triangles | Distinct materials | World bounds size in m | Risks |
|---|---:|---:|---|---|
| `covered_grain_holding_shed.blend` | 80 / 14,785 | 31 | 14.99 × 20.94 × 12.80 | 51 non-unit scales, 8 negative determinants. Missing direct texture nodes on three burlap materials and one iron. Cycles logged eight failed image loads. |
| `covered_grain_holding_shed_joined.blend` | 9 / 12,192 | 25 | 13.93 × 20.11 × 10.95 | Unit scales. Lowest geometry about 1 m below origin. Verify intended embed depth. |
| Same-stem GLB, reopened | 9 / 12,192 | 25 | Same as joined | 77,369,580 bytes, 26 primitives, up to 16 on one mesh, 27 embedded 1K images. Nine scene roots. |
| Generated Lowmark grain store | 248 authoring → 53 exported / 12,038 | 10 | 16.58 × 13.09 × 8.39 | 3,910,708-byte visual GLB, 15 collision meshes. Different capacity and program. See F1. |

**J, medium.** At equal wide framing the open truss, braced posts and stack of cargo explain what the shed protects and where work happens. Its deep void reads more clearly than the generated store's mostly blank upper wall. At the near approach the stock and framing can obscure the interior. The joined GLB is the more reliable visual comparator given the missing links in the other file. Neither view proves cart clearance. Retain the main braced opening, dry stock, exposed apron and headroom. Test approach from the cart and water sides. Trim secondary material uniqueness before simplifying those braces.

**D** — `UNITY/Import-Architecture.ps1` rejected the joined GLB at line 18 for missing metadata before staging. Even with a sidecar, U/`Tools/Editor/ArchitectureImport.cs:292–321` requires one root and bounded glTF features. The standalone roof test export also has seven roots. A raw GLB can open in Blender while failing this specific path. Do not fabricate building metadata. For a manual site, first try an ordinary authored prefab with a stable, declared ground pivot, named visual sections, shared bindings, separate collision and authored interactions. Keep those outside generator-owned children. A change to the format-1 contract requires explicit review.

### F5 · High · Geometry cost is tractable, renderer and UV ownership need testing

**V, high.** [Project asset budgets](../../DESIGNS/Templates%20%26%20Schemas/Asset_Detail_Budgets.md) A, §5 and D specify one material per mesh, two only where unavoidable, building modules ≤2,000 triangles, static environment, distance-driven client LOD and no authoritative tick cost for decoration. Small, medium and large prop bands are 100–300, 500–1,000 and 2,000–4,000 triangles. Interactive props have their own 500–1,500 guidance. Apply those design constraints at the specified granularity. Performance still needs measurement on the actual assembly. Do not create more draws solely to meet a file-count convention.

| Fresh native case | Visual meshes | Evaluated triangles | Materials | Collision objects |
|---|---:|---:|---:|---:|
| Lowmark cottage | 216 | 10,918 | 13 | 15 |
| Thornfell / Mire / Emberholt cottages | 79 / 94 / 94 | 3,420 / 7,864 / 5,282 | 10 / 9 / 6 | 10 / 5 / 10 |
| Lowmark smithy 17 / 42 | 86 / 93 | 7,902 / 8,514 | 12 / 12 | 5 / 5 |
| Thornfell gatehouse 17 / 42 | 238 / 256 | 23,972 / 24,676 | 11 / 11 | 15 / 15 |
| Lowmark boathouse | 176 | 9,594 | 11 | 10 |

A/`blender_backend._runtime_visuals` groups ordinary components by compatible source and floor. Cottage exports 56 one-primitive meshes, largest 1,776 triangles. Store maximum 1,364. Each collision GLB has 180 triangles. The shed's three largest GLB meshes have 2,208, 2,306 and 3,180 triangles. Check prop vs building ownership before judging each. Its 25 material records remain distinct even ignoring names. Compare actual scale, phase and factors before sharing. One joined object can still make many submissions.

**D, high for data, medium for visible impact.** Decode indexed triangles, discard areas below 10⁻⁹ m² for UV testing and sample the base-color texture's selected channel including scale. Cottage/store have zero geometric degenerates, no unit normal deviations over 0.002 and no opposing mean normals by the tested dot product. Yet 140/437 UV0 triangles collapse. On base-color coordinates, 130/396 collapse, all horizontal by face normal. A/`floor_backend.py` fills cuts by copying adjacent material UVs and regenerates lightmap charts. This may explain the result. The proportion visible to players is unknown. Inspect with upper floors hidden and a striped diagnostic finish. Give visible caps a proper end or planar projection. Verify lightmap overlap and actual bake density separately.

The joined shed has four near-zero triangles, five suspect winding versus mean-normal comparisons and one collapsed base-color triangle. Inspect before welding or applying transforms to a derived export. Vg's 93-mesh source GLB has 32,881 triangles across all variants, two materials, two 2,468-triangle yarrow LOD0s and 380 collapsed base-color triangles. Inspect cutout edges in motion before increasing density. This counts all stored variants together.

**Measured density** — P10 / median / P90 of square root of mapped pixel area divided by physical area, computed per textured triangle as √(pixel area / m²), unweighted. Generated cottage and store about 32 / 97 / 128 texels per metre, shed 85 / 432 / 849. UV0 in the generated pair is near one UV unit per metre at all three percentiles. Different channels, repeated charts and small faces make a universal density misleading. At 1080p and 58° vertical FOV a front-facing metre at depth 10 m spans about 97 pixels, at 3 m about 325. Spend resolution on readably close signs, thresholds and the hero repair. Validate oblique filtering and mips on roofs.

### F6 · High · Material quality and material delivery have diverged

**H + V.** [P/README](../../MEDIA/Materials/procedurally_generated/README.md) and the [Brookoak case](https://github.com/Degrading1919/lessons-learned/blob/e4f4044d3071924c1c0f38db9ae4e536d71af8f6/models/codex/cases/2026-11-14-caelmor-brookoak-material-bake.md) document the rejected smooth, strongly outlined graph shingles and better reception of constructed laps. The tracked graph has 25 top-level nodes, Timber Study 57. More grain did little for the ends. I rendered registered, Timber Study, tracked Riven and a new draft bake on the same plane, scale and lighting.

![Matched Brookoak material study](Caelmor_Asset_Audit_Brookoak.jpg)

**J, medium.** The first two read as clean rectangles with a dark groove. Riven's broken ends, uneven highlights and grain following the split survive even at draft resolution. The repeated dark board sequence is also easier to spot. Flat normals cannot supply an undercut at the silhouette. Use the field on broad slopes, a visible edge course when the lens earns it, and a wood-only finish on individually modeled boards. Avoid doubled lap shading. The comparison controls mapping and light. Palette and resolution vary. It does not isolate a single causal parameter.

**D, high.** MaterialPilot reported offline with zero connected projects. Native Material Maker 1.8 (Godot 4.7.2, Vulkan) exported four maps from the tracked Brookoak graph using absolute paths. Default output was 2,048² vs registered 1,024². The exported albedo hash began `717a70e47ab7` vs `8095fab4a470`. With expected filenames, the new maps were rejected by A/`roof_autocomplete.py:137–150`. The gate checks albedo against `brookoak_courses.py`. The other channels lack a matching provenance check. This is correct protection against an unreviewed assignment. Re-export needs explicit verification. Log warnings included unavailable user export targets and cleanup leaks. Relative input produced no maps. Check output files even on apparent success.

S binds Riven after generation and its performance notes call it approved. P still describes a review candidate and the tool binds the original. **CD** confirm which field is the reusable art standard. Preserve registration until approval and an aligned course, normal and roughness test. Record graph version, profile, size, map hashes, scale and Blender assignment together. No generator rewrite is needed for that decision.

**V** — an unchanged scratch copy of P/`build_brookoak.py` at the same relative depth read the actual joint data. Cycles CPU, 512², mesh detail 48, 234,901 source faces. Repeated albedo, tangent normal, roughness and displacement matched pixel-for-pixel before publication. The code uses a plane, selected-to-active rays, 85 mm cage extrusion, 130 mm distance, zero margin and explicit gap fills. The fixture builds a repeating exposed surface. Do not reuse these ray distances or zero margin for a unique prop atlas. Check skew, padding at the smallest mip, normal direction and gaps separately. No 2K rebake equivalence is claimed.

| Reusable P sources documented as accepted | Application and control |
|---|---|
| Fieldstone `961efc2`, structural timber `c1e9fee` | 2.40 × 1.80 m masonry, U along wall. Timber 4 × 1 m, 4096 × 1024, longest edge along U. Assign the 0.36 m clamped end patch deliberately. |
| Lime `57ff832`, iron `90f2085`, worked oak `587d964` | 2.4 m plaster square, 0.384 m hardware square, 2.88 × 1.20 m plank repeat. Preserve rectangular images. Pick exposure by splash, abrasion and maintenance. |
| Glass `d4fb8bd` | Approved authored optical appearance. S/PERFORMANCE reports 682,404 triangles in 27 panes with optical information lost at export. Timings exclude these panes. Use a simple opaque sky-value proxy and frame first, reserving transmission for an approved exception. |
| Earth and paths `4474247`, natural plants `df80efa` | Along-path U and signed cross-path V drive soil transition and verge. Use the same curve to clear scatter. Sparse ground is a separate study, with no inferred approval. |

**Channel handoff.** A/`surface_atlas.py` fingerprints local charts and bakes color, normal and ORM. Preserve UV0 metric, UV1 lightmap, UV2 surface, UV3 detail and recalculate tangents from the actual normal UV. Shared defaults and per-building atlases have different costs. Use shared meter-scaled materials for broad stock and local color, masks or small unique patches for damage and history. Do not manufacture a new atlas per hut by habit.

U/`World/ArchitecturePbr.shader` uses Standard surface lighting, sRGB color, linear R occlusion, G roughness, B metallic and normal data, converting roughness to smoothness. `UNITY/Tools/stage_material_library.py` instead puts metallic in R and smoothness in A for explicitly bound Standard painting baselines. The importer replaces all slots on a bound renderer and uses UV0. Do not interchange the packs. Its normal-channel and extension checks exclude arbitrary Blender node networks. Build and inspect one color/normal/roughness reference swatch with actual engine lighting before converting a family.

**D, local only.** One of 100 painting ZIPs differed from its working master, `M/masters/split_oak_shingle.png`. The stage suite stopped on that guard. Retesting the same two tests against the HEAD catalog, two ZIPs and masters in isolation passed. Preserve the working painting. Resolve its intended baseline separately. It is unrelated to Brookoak registration.


### F7 · High · The terrain foundation is reproducible. Its planning squares do not stream a game

**V, high.** I regenerated T/`terrain.py` at 8 m and `local_refinement.py` at 2 m into isolated output. All 14 regional NPZ arrays compared equal including NaNs. The three local height NPYs, composite parent, regional delta and regional height also matched. Zero unintended regional sinks, zero composite sinks, maximum regional conditioning raise 7.343 m. Internal generation timers reported 3.10 and 5.48 seconds respectively. These exclude Blender, planning views, QA and site work.

B/`grids/grid_index.csv` has 72 distinct IDs with exact expected bounds. 9 × 8 sectors of 384 m square span **3,456 × 3,072 m = 10.616832 km²**. Each contains four 192 m quadrants, 288 total. A01 starts at the southwest corner. Blender east/north/up is X/Y/Z, terrain glTF east/up/negative north is X/Y/Z, Unity inspection east/up/north is X/Y/Z. Respect the actual importer basis. Blindly negating twice would mirror the site.

| R mesh checked via T/`verify_glb.verify` | Vertices | Triangles | Coverage |
|---|---:|---:|---|
| Regional | 166,705 | 331,776 | 433 × 385 samples |
| Crestbridge–Drowsebank | 246,085 | 490,176 | X 1104–2208, north 552–1440 |
| Greyharrow | 75,429 | 149,760 | X 2800–3376, north 520–1040 |
| Reedmere | 59,045 | 117,120 | X 56–536, north 1456–1944 |

Vertical error below 0.000008 m regional and 0.000004 m local. Local face coverage and winding passed. T/`tests/verify_blockout_blender.py` verified adjacent D03 PNG and E03 SVG at X 1536. The existing TerrainInspection player loaded four grids, 45 chunks and 1,041,516 terrain triangles and passed four spawns, collision and 3 m movement smoke. The logged composite hash matched U/`World/TerrainInspection/LowmarkTerrain.json`. This is a real executable test of an inspector. It does not show a walked P04.

**Consequence** — U/`World/TerrainInspectionSurface.cs` reads an immutable payload and constructs chunks up front. T/`local_controls.json` expressly limits its proxies. Use offline baked geometry for gameplay under existing budgets. Do not draw overlapping parent and child surfaces, infer active world loading from the chunk count or use the quantized PNG for drainage. No Landing patch exists. Keep the shared float surface, reconcile boundaries and author grades, bank cuts and structures locally. Preserve crossing gaps for authored bridge decks, abutments and nav tests. T/`LOCAL_REVIEW.md` still flags the unseparated Cut mouth and weir crest, mill access constraints and Hall/Depot water interfaces. No automatic plot fill can resolve those narrative constraints.

### F8 · High · Submission cost dominates this foliage comparison

**V, high for this player, medium for transfer.** Re-executed two existing local Windows development players per [benchmark procedure](../../CODE/Scripts/architectural_generator/evidence/lowmark_settlement/PERFORMANCE.md). [All 24 measured cases](Caelmor_Asset_Audit_Unity.csv). Same baseline player, Settlement view, 1920 × 1080, 64 warm-up and 96 measured frames per case. CPU and other work ran concurrently. These frame intervals establish neither GPU time nor shipping targets.

| Foliage mode | Median / P95 ms | Standard / instanced draw counters | SetPass | Triangles incl. passes |
|---|---:|---:|---:|---:|
| Off | 0.57 / 10.26 | 295 / 0 | 78 | 3,696,136 |
| Full | 26.09 / 27.90 | 1,639 / 9,142 | 127 | 12,516,624 |
| Merged visible | **13.30 / 14.41** | 533 / 650 | 92 | 12,797,334 |
| Half | 20.99 / 22.99 | 2,489 / 8,154 | 128 | 8,352,748 |
| Individual, half density | 44.21 / 47.12 | 122,131 / 0 | 128 | 8,221,028 |
| Distance LOD | 26.81 / 33.83 | 1,639 / 9,142 | 127 | 7,095,966 |

Baseline full and merged JPEGs were byte-identical to each other and the tracked captures. Historical medians were 26.32 and 13.32 ms. U/`World/LowmarkPerformance.cs` frustum-tests cluster bounds, then packs surviving matrices by specimen into groups up to 1,023. Retain spatial culling before merging. The fixture has 217,621 transforms, foliage shadows off and no gameplay. JPEG equivalence at one view does not establish no popping, overdraw, temporal shimmer or shadow cost.

**Action** — use the existing grouped submission idea only where the visible population warrants it. Spatially own plants, share mesh and material, preserve excluded walks and authored exceptions, tune deterministic distance bands through a moving camera. Do not blindly carry the fixture's 18 m switch or use Vg's authoring anchor as the moving player. Test billboards only beyond legibility. Avoid whole-sector combined meshes that stay visible for a single plant.

**Memory** — in the Settlement foliage-off cases, the player's referenced native texture estimate was 637,548,996 bytes baseline vs 159,399,408 compressed/streaming, mesh 61,761,256 vs 30,917,336 with CPU copies released. 33 streaming textures active in the optimized run. Its merged median was 15.95 ms. The evidence supports a memory trial. The speed effect remains uncertain. BC7 color/data and BC5 normals are fixture settings. U/`Tools/Editor/ArchitectureImport.cs:357,433` explicitly imports uncompressed mipmapped textures. Keep collision readable as needed and generate tangents before releasing CPU visuals. Validate color and normal parity, minification, residency and supported targets. A 2K RGBA32 map with a full mip chain costs roughly 21.3 MiB before extra copies, an 8-bit-per-pixel block format about 5.3 MiB. These estimates exclude driver behavior and actual residency.

### F9 · Blocker for acceptance · Native ownership exists, end-to-end gameplay evidence does not

**V, high.** [Unity workflow](../../UNITY/ARCHITECTURE_PIPELINE.md), U/`Tools/Editor/ArchitectureImport.cs`, `ArchitectureGuidedUpdate.cs`, `ArchitectureValidation.cs`. Pin glTFast 6.14.1, preserve stable root and section identities, source hashes, colliders and wrapper overrides. Positive scale and offset transforms are supported within bounds despite older wording in the guide. No arbitrary UV rotation, independent AO mapping, blended optical shader or unsupported extension should pass silently. The guided update path is specialized to a Lowmark main hall. It is not generic migration for all remodeled buildings.

Across the two tracked generated prefabs, 288/288 floor and 374/374 gatehouse owned entries matched ledger hashes, as did all six source files. YAML inspection found 228 MeshRenderers, 30 MeshColliders, all 351 static flag entries zero, no LODGroup, and instancing flags off in all 23 inspected architecture materials. These settings provide no evidence of production batching. Shared references in the earlier validation player prove reuse only. Match Built-in Standard lighting in the actual project (`GraphicsSettings.asset` has no custom render pipeline), test sun and ambient changes, shadows and UV1 bakes. No basis here for a pipeline migration.

The isolated Unity Editor twice exited 198 before import, with unavailable access token and zero matching entitlements. No account changes were attempted. The source-check build passed against the existing runtime DLL. The older validation executable passed with 307 renderers, 45 colliders and two shared instances. **No fresh Editor import, updated prefab, new executable, navigation bake or user playtest was demonstrated.**

U/`Tools/Editor/CaelmorBuild.cs` and `World/PlayableFoundation.unity` describe a technical floor and connected hub. `World/TerrainNavigation.cs::TryPath` checks the host's ground hit, NavigableTerrain, a valid baked surface and a complete path. A visual ramp, MeshCollider and floor-hiding adapter alone do not enable a click destination. Use an independently owned site scene. Verify walk surfaces, approach anchors, door leaf states, camera collision and floor visibility together. Never edit the generated technical fixture as the world layout.

### F10 · High · Green validators and historical failures both require interpretation

**D, high for results.** A/`tests/test_facade_raycast.py` produced 75 failing subtests across two methods, all probing glazing at window centers. Searching every pane still failed. A/`facade.py:1126–1146` seats four panes around iron divisions. In a disposable copy, casting at 65% across and up each opening against all glass instead of at 50% passed both methods including the wall checks. Add center-iron and four off-center glazing assertions. Do not fill the center with extra glass to turn the test green.

A/`tests/test_seed_massing.py` also failed five legacy gatehouse geometry-hash comparisons against the v0.11 before manifest (7, 17, 19, 91, 408). Exact historical replay fails on today's code. Current-version self-replay remains deterministic in the sample. Compare protected revisions by semantic diff before reauthoring. Archive the appropriate generator revision with source settings, linked maps and baked export. Never silently update the expected hashes. The latest authoring flags and edited opening placements are Blender-owned state outside the format-1 settings contract. A GLB sidecar alone cannot reconstruct the editable scene.

**H** — A/[selectable openings evidence](../../CODE/Scripts/architectural_generator/evidence/selectable_openings/README.md) reports 1,862 Unity Editor checks including update identity. The current Blender rerun reproduced its 114 authoring meshes, 27 exported visual nodes and 28 primitives. The corresponding Editor run could not be repeated here. Preserve the proven ordinary-window path while fixing the separate service-wing issue.

**V, sampled clearance.** In Blender 5.3, A/`tests/test_roof_clearance.py` passed its 21 cases in 1,249.974 s. It checks vertices, edge midpoints and face centroids against roof planes, with 2 mm tolerance, 10 mm wall contact tolerance and 120 mm target frame clearance. The rectangular, L, T and U pitch sweeps plus tight buildings and selected regional examples exercise the single-plan path. They do not certify all world-aware junctions. Keep this slower sweep for releases and roof changes. Run targeted opening and collision tests during edits.

**D, high for the test failure, unresolved for unintended penetration.** A/`tests/test_glass_timber_bvh.py` failed after 182.911 s. Its seed-17 single-plan farmhouse, townhouse, boathouse and inn reported 644, 2,024, 828 and 2,852 intersecting triangle pairs. This counts contacts, not broken windows. In a separate run with the same functions, regions and seed, I used the current generation recipe below, reset Blender between cases, updated the view layer after building and repeated the test's evaluated world-space BVH query at epsilon 1e−6. The layouts differ. Lowmark farmhouse and Mire boathouse gave 1,092 and 756 pairs across 13 and nine glass objects. The first four positive object pairs inspected in each case were panes against their own sash, 84 triangle pairs each. Thornfell townhouse and Emberholt inn had 11 and 31 glass objects but zero structural objects matching the timber material prefix. Those two comparisons provide no clearance evidence.

A/`facade.py:1126–1146` deliberately beds panes 4 mm into the surround. A blanket zero-overlap test conflicts with that geometry. Assert the permitted seat depth against the owning sash, reject hits against unrelated structural members, flag empty comparison groups and include a deliberately misplaced post as a failing control. Do not exempt whole timber layers. The counted pairs alone cannot distinguish seating from a post through the view.

## Capability inventory

| System and dependencies | Demonstrated boundary | Disposition and reason |
|---|---|---|
| A 0.23 package, `__init__`, `authoring_ui`, `blockout`, `openings`, `guide_backend` | Blender 5.3 installation, creation, fitted edits, material overrides, stale-draft rejection, selected openings and reimport exercised. Guide-specific edits remain bounded to fitted Lowmark Cottage. | **Retain / refine** artist actions. Prefer saved settings and visibly protected work. Report local version drift on startup or delivery. |
| A geometry, profiles, world regional modules, construction resolver/library, curve profiles and sweeps | Python core plus Blender conversion. Standalone plan and world-aware modes differ. Working programs reserve use, other categories often share shells. | **Retain** the solver. **Defer** new catalog entries. **Redesign** how new variations are chosen around a real site task. |
| A `construction_geometry`, `crafted_geometry`, `construction_relief`, `material_relief`, `relief_cage`, curtain masonry, pigment, benchmark modules | Specialized depth, fabrication, stock and appearance paths. Historic galleries and 0.23 compatibility code. No blanket rerun of treatments. | **Retain** replay paths. **Retire** dense geometric surface relief as routine production work. Keep hero edge and bake use. |
| A `roof_selection`, `roof_autocomplete`, `brookoak_courses` | Requires clear bearing and registered maps. On the 6 × 4 m local fixture, 1.8 m rise gave 1,096 / 2,960 / 3,540 triangles at 0/50/100%. At 3 m rise, 1,096 / 3,578 / 4,348. Last export includes a 3,256-triangle shingle mesh. | **Refine** guide input and registration. **Replace** repetitive plane-by-plane assembly on ordinary slopes. Flat first. |
| A Blender backend, floors, floor backend, package, install verification, stress and gallery utilities | ZIP installation proven separately. GLB grouping works. Source validation misses F1. Floor preview is presentation. `verify_install.py` repackages, evidence scripts can overwrite outputs. | **Consolidate** release checking around installed ZIP, current options and disposable output. Keep old reports as comparisons. |
| M `build_library`, `build_templates`, `texture_design`, `review_library`, `return_paint`, `paint_map_io`, `derive_height/normal/atlas`, Blender atlas UV/fixture, verify utilities | 100 grayscale packages, eight template OBJs, paint return, derived relief and explicit staging. Local Python tests passed. No new iPad or production repaint proof. | **Retain** for intentional paint, signage and masks. **Defer** bulk finishing. Do not duplicate accepted stock through painting. |
| P `build_brookoak`, `build_lowmark_{fieldstone,structural_timber,lime_plaster,forged_iron,planked_oak,handcrafted_glass,packed_earth,sparse_vegetation,natural_grass}` | Blender, NumPy, Cycles, colocated resources. 16 tracked ptex graphs parsed, including two roof graphs. Several other projects wrap baked fields for review/export. Only Brookoak freshly baked here. | **Consolidate** by physical material and approved revision. **Replace** modeled review glass in the runtime derivative. |
| Material Maker, MaterialPilot, local Substance integration and Tripo bridge | CLI verified. MCP offline. Painter, Sampler, Blender Substance and Tripo add-on files present. Local SBSARs, texture folders and presets are outside Git. No live Substance export, remote generation or rights determination. | **Retain** the CLI and graph editing where editable. **Defer** bridge dependencies and generative asset acquisition. Don't make a cloud seat or paid library necessary for a rebuild. |
| T regional synthesis, local refinement, resolution study, prototype, inspection, GLB export, map rendering, sector helpers, verification | NumPy and pinned support packages, Blender, resvg for maps. Rebuilt data and verified saved meshes. Script defaults still point to Blender 5.0 here. | **Retain** math, offline inspection and sector placement. **Refine** handoff from site-local changes. **Defer** automated town layouts. |
| Vg 0.1 `distribution`, Blender backend and sidebar | Evaluated surfaces, linked library, Geometry Nodes batches, masks, guide clearance, candidate and triangle caps, pins. Installed 8 m square produced 3,344 instances / 188,085 represented triangles twice. Repeat counts alone do not establish identical transforms. | **Retain** authoring. **Consolidate** paths and exclusion proxies. Separate deployment from editor points. |
| S `build_settlement`, `export_performance`, `summarize_performance`, Unity build/benchmark/inspection scripts | Evidence-specific staging, reviewed captures, separate runtime fixtures. Ground, glass and specular treatment differ across Blender and Unity. | **Retain** as controls. **Retire** copy-and-edit showcase scripts as a per-site production pattern. |
| U import, bindings, update, prefab wrappers, client presentation, host navigation | Bounded installation semantics. Earlier players and current source verified at different levels. | **Refine** existing path. **Redesign** the hand-authored delivery step around an ordinary prefab first. |
| Character and other assets | In `DESIGNS/Character Design/Player Characters/V3`, PC_v3 Blender 3,939 triangles, 37 bones, one UV layer, one material. Its FBX reimported with 3,939 triangles, 46 bones, 1.79 m height and extra scene objects. PC_v3.1 had 3,940 triangles, 37 bones and no material slot. Painter sources and maps exist. | **Retain** as scale/rig studies. Verify export-only selection, bone mapping, body-plus-gear budget and LOD separately. No comparable shipping NPC, gear, animation or VFX set demonstrated. |

## Whisperflow Landing

### F11 · Blocker for site acceptance · Resolve the arrival before dressing it

![Provisional metric arrangement, sightlines and nominal bank](Caelmor_Asset_Audit_Landing.png)

**V, high for the numbers. J, conditional on the chosen camera and final location.** Z/P04, §6.3 and TC-13 require the cart queue, crew smoke, half-sunk skiff and one pale post together before dialogue. The local `Whisperflow_Landing_Proposed_Blockout_Coordinates.csv` is a proposal. Z also requires a shallow approach, old footing, downstream drowned pier, high landing, coppice, fallback and later crossing states. The river bend and far-bank solution remain provisional.

| Area | Proposed east, north m | Sector quadrant | Practical test and immediate choice |
|---|---|---|---|
| A road head | 2226, 305 | F01.NE | Establish the first view, leave the route discoverable with UI hidden. |
| B tollpost | 2306, 317 | G01.NW | 7 × 6 m proposal crosses the X 2304 seam. Place one owner and preserve the notice, slate and public side. |
| C cart stand | 2285, 301 | F01.NE | Test the queue and turning space before placing stock. Sampled height span 1.33 m across the 33 × 16 m bounding rectangle. |
| D crew fire | 2315, 342 | G01.NW | Shelter and fire need separate footprints. Keep smoke clear of the post. |
| E marker bank | 2338, 304 | G01.NW | Five grey posts and one pale yellow. Preserve spacing and state replacement. About 11 m outside nominal bank. |
| F reed walk | 2393, 357 | G01.NW | About 15 m outside. Paint the nest exclusion, retain the mud shelf and driftroot fallback. |
| G old footing | 2428, 375 | G01.NW | About 8 m outside. Test actual wading, the stone, drag trace and upstream pool. |
| H pier/skiff | 2315, 231 | G01.NW | About 12 m inside. Establish downstream relation, visibility and exposed pilings. |
| I renewal coppice | 2245, 375 | F01.NE | 18 m depth reaches the north sector edge. Keep the gathering edge intentional. |
| J high landing | 2252, 353 | F01.NE | 1.17 m sampled height span across 32 × 19 m. Verify freeboard, old rings and route back. |

Distances project onto T/`lowmark_controls.json` eastern hairpin polyline scaled by the frame less 18 m nominal half-width. Height spans are a 3 × 3 bilinear screen on engineered regional samples, covering the box even for elliptical pads. B and D spans were 0.35 and 0.47 m. Neither a surveyed bank nor a foundation design follows from an 8 m grid. The worksite profile's 4° slope screen and 0.6 m freeboard target require local sections and actual water stages. The broader envelope reaching water does not settle the exact approach.

**Coordinate check.** Local `F01-G01.blend` contains actual image planes centered near (−223.351, −63.866) and (160.649, −63.866). Their seam is X −31.351. Relative to the official sector centers the candidate local-to-world XY translation is (+2335.351, +255.866) m. The joined shed origin maps near (2313.31, 276.92). On the 644-vertex terrain piece the nearest-grid elevation offset had median 59.96 m, range 58.49–66.00. The translation does not establish an exact terrain transform, especially after edits. Twelve low ramp samples hit ground 0.007–0.251 m above them. Embedded posts may be intentional. Test a smooth usable ramp on the derived assembly. Preserve the local scene, align three control points plus a vertical datum, log the residual and seat footings individually.

**Sightline experiment.** U/`Bootstrap/PlayableBootstrap.cs:126–138` uses pitch 15–70°, initial 32°, zoom 3–12 m initially 7.5, focus 1.25 m above the player with a 0.2 m sphere cast. The technical scene has 58° vertical perspective and linear fog 24–65 m. A to E is 112.0 m horizontally, A to H about 115.7 m. With the default north-facing yaw the cues are largely east and southeast. Orient the authored approach before adding prompts.

I projected C/D/E/H as points 1.5/3/1/1 m above interpolated ground at 1920 × 1080. Looking 3° south of east from A at 15° pitch, the four camera depths were about 65, 92, 117 and 98 m. All fit without fog. At 32°, smoke was above frame and the pale post near the top. A 2 m search over east 2200–2328, north 251–341, headings −80° through 78° from east in 2° steps, 7.5 m orbit, required all four centers on screen. The best maximum depth was 70.1 m at 32° and 71.7 m at 15°. Moving the observer alone within this sample never brought all four inside 65 m. This excludes occlusion, object widths, lens collision and player recognition. Other compositions may still work.

**Proposed trial order** — first preserve the river relationship and test a manually composed lower-pitch arrival with site-specific visibility and clear foreground. Compare a compacted queue, smoke and bank grouping that keeps H downstream. A closer viewpoint alone risks losing the cart and fire. Do not globally remove fog or force player framing. Reject either layout if a first-time viewer cannot point out all four cues before dialogue, if the low bank cannot be walked or if night and return states contradict the crossing. **CD** chooses composition, crossing and any far-bank canon after that comparison.

### A buildable first pass

1. **Compose the arrival.** Mark the four required cues, wet and dry edges and route back. Local `MEDIA/Concept Art/Whisperflow Landing.png` groups a working queue and small shelters behind posts and a broken water line. `in_game_concept.png` uses a legible doorway, dark framing and restrained warm activity. These inform intent only. They do not set the camera or world scale.
2. **Take two sections.** Place F01 and G01 with T/`place_blockout_sector.py`. Preserve the global origin. Cut one section through E–G and another at H. Test grades, dry cart space and wade depth. Use common centerlines for path mapping, exclusion and navigation review. Two carts, crew silhouettes, a smoke proxy, six posts and the broken skiff are enough to test framing.
3. **Use the Director's strongest work selectively.** Retain the shed opening and braces if its footprint can sit without screening the river. Try the hut plus a simple generated roof only if its job fits. Model the leaning pilings, replaceable post, half-sunk hull, old stone and notice deliberately. Pin the emergency notice through the old chalk. Add tally marks to sacks, the soaked boot, upstream drag marks and old rings as separate discoveries. Keep working space clear.
4. **Prepare the derivative.** Set the ground pivot, use rights-verified timber, earth and hardware at measured scale. Put damp and abrasion where boots, cargo and water touch. Share sacks, barrels, wheels, boards and posts. Keep notice, hooks, tender-marks and quest state separate. Reinforce post color with placement and silhouette.
5. **Walk it.** Test A–C–E, reed and fallback paths, safe shallows, old footing, pier interaction, return to J and the later night approach. Check crowd and smoke occlusion, camera pull-in behind the shelter, clicks on steps and the view from the river. Preserve the quiet near the stone. Move a queue, roof or path before adding a new material if the read fails.
6. **Repeat at Brookhollow.** Reuse the pier bay, cargo grouping, dry threshold and cleared walk. Keep drowned crossing clues unique. Time the work on that second site.

## Production method

| Asset class | Primary method and useful automation | Human decision |
|---|---|---|
| Bridges, unusual halls, shrines, hero trees and quest clues | Hand-built silhouette and play space. Automate sections, proxy and UV checks. | Spatial hierarchy, history, recognition, rights |
| Familiar cottages, stores and workshops | Fitted shell or selected program. Generate bearings, openings, stairs, bays and stable export. | Work route, status, access, later additions and yard |
| Docks, sheds, walls, fences and narrow streets | Modular cores, corners, ends, openings. Repeat along guides, snap cores and remap finishes. | Termination, seams, irregular bays, adaptation and weather |
| Carts, rope, tools, sacks and lamps | One convincing source, linked instances, functional variants, checked pivots and LOD. | Load, wear and grouping. Empty and loaded carts communicate different events. |
| Reeds, grasses, scree, pebbles and ground clutter | Authored specimens, shared atlases, masked distribution and grouped survivors. | Water-edge silhouettes, visibility exclusions and pinned plants |
| Trees, boulders, outcrops and background stock | Curated kit or screened external sources. Normalize pivots, scale, LOD and materials. | Species, geology and framing. No comparable tracked canopy or rock kit established. |
| Regional land, roads and water | Offline math plus authored banks and crossings. Automate grade, drainage and seam checks. | Route choice, flood adaptation, meaningful distance and sightlines |
| Characters, gear and animation | Edited bases, deliberate rigs, shared attachments, automated bone and assembled-budget checks. | Acting, readable tells, gear fit and cultural identity. Use a dedicated rig import path. |

### One authoring loop

**Brief → section → assembly → finish → export → walk → reuse.** Write one sentence naming the action and intended read. Compare two compositions. Protect routes and record global origin, heading, units and contact. Select a building program only if it fits without moving the required path. Preserve scene, seed, operator settings and linked sources. Keep artist changes in supported overrides, compatible protected parts or separately owned attachments.

Finish in order of viewing scale. Begin with mass, values and voids. Resolve bays, joints, courses and work surfaces. Finish with scuffs, grain and tool marks. Model thickness, undercuts or laps when they change silhouette or contact. Bake detail that mainly changes shading. Use graphs for continuous masks, color and roughness. Reserve paint for identifiable human activity. Avoid whole-settlement unique textures.

**Export gate** — one named stable root per reusable object, metre scale, declared forward direction, measured foundation height, applied transforms on the derived copy, named slots and no unresolved dependencies. Keep the master editable. Check bounds, tangents, selected UVs, visible projected area, collision, interaction clearance and distance LOD. Choose generated triplet or manual prefab by ownership. Compare wrapper references, overrides and floor keys before and after an edit. Reopen the scene before review. Preserve the imported wrapper GUID and the generated child IDs. Treat changes to renderer names, material-slot counts and floor grouping as explicit migration work.

**Runtime gate** — profile a fixed approach and turn plus occluded and elevated views with neighboring content resident. Include gameplay, intended actors, shadows, water, UI and quest states. Capture cold load, repeat traversal, median/P95, CPU main/render threads, GPU when available, draw counters, texture and mesh allocations, GC and transition stalls. Compare on target devices. Keep ordinary walls static where beneficial. Instance repeated stock. Keep authoritative navigation independent of client LOD. Trial a small resident site with a neighboring margin and persistent landmark silhouettes before selecting runtime cells. Do not equate a planning square with a loading unit.

**Solo economics** — compare a second usable store or shed with the same grade, route, finish, collision and review requirements. Record hands-on minutes for blockout, correction, binding, transfer and rework separately from machine time. Count rejected attempts, lost edits and accepted reuses. Automate where likely uses multiplied by observed hands-on savings exceed build and upkeep cost. Stop if savings are nonpositive. No measured hours per settlement or valid extrapolation to 72 copies exist.

**Responsibilities** — the Director owns composition, distinctive irregularities, exemplars, canon and acceptance. AI-assisted operators can prepare bounded alternatives, measure fit, script repeated fabrication, compare outputs and flag defects. World & Quest owns place and story requirements. Gameplay owns interaction and readability tests. Systems owns C# and deployment. Schema & Content owns approved schemas and production JSON. Use matched evidence for milestone reviews. Keep unpublished sources local and preserve rights records.

### External checks and alternatives

Reviewed 19 December 2026. These are references for production decisions. No external tool code, concept art, downloaded asset or local Substance texture is supplied with this audit.

| Option and source | Tradeoff and disposition |
|---|---|
| [Burgess and Purkeypile, GDC 2016 modular production](https://www.youtube.com/watch?v=QBAM27YbKZg) | Transfer the connection between kit design and real location assembly. Fit two actual sites with a shared bay and explicit exceptions. A large studio's catalog and maintenance budget would be a poor target. Talk and images remain the respective owners' work. |
| [Unity 6 instancing](https://docs.unity3d.com/6000.0/Documentation/Manual/GPUInstancing.html) and [batching](https://docs.unity3d.com/6000.0/Documentation/Manual/static-batching.html) | Repeated meshes and materials permit grouping. Ownership and culling needs differ. Compare in the existing Built-in player before changing architecture. Documentation only. |
| [Material Maker 1.8](https://github.com/RodZill4/material-maker/releases/tag/1.8) and [command line](https://rodzill4.github.io/material-maker/doc/command_line.html) | Repository defaults to MIT with exceptions. The CLI works without a live bridge. Keep editable graphs and pin profile, size and linked inputs. Native export did not automatically reproduce registration. |
| [Building Tools 0216534](https://github.com/ranjian0/building_tools/commit/0216534645b15b3f8aac0bd1d7e6674e2972b9b3) and [polyskel c4f855e](https://github.com/Botffy/polyskel/commit/c4f855e29f848a0dd627e0b2d5280187c982e887) | Per A/THIRD_PARTY, MIT and LGPL-3.0 respectively. No demonstrated preservation of these volume IDs, cultural programs, aperture cuts or update contracts. Translation cost outweighs an unproven benefit on unusual roofs. No replacement trial claimed. |
| [meshoptimizer v1.3](https://github.com/zeux/meshoptimizer/releases/tag/v1.3) | MIT. Defer offline simplification until geometry proves limiting. Check seams, openings, identity and bounds on one derivative. Avoid unsupported compression extensions and destructive hierarchy changes. |
| [Poly Haven asset license](https://polyhaven.com/license) and [API terms](https://polyhaven.com/our-api) | CC0 assets are candidates for generic geology or neutral lighting reference. Site content and API terms are separate. No service integration needed. Record asset URL, digest, license snapshot and edits. Reject noisy scans or expensive cleanup. |

## Remediation order

Complexity is judgment. S means a bounded action, M crosses an authoring or engine interface, L spans systems and validation passes. No elapsed labor estimate is implied.

| Priority and work | Dependency · size | Benefit and risk | Acceptance evidence |
|---|---|---|---|
| **Immediate** — recoverable inputs | Inventory and rights · S–M | Removes local-only success. Risk of unlicensed publication. | Tracked-only fixture loads, versions match, links resolve and originals remain intact. |
| **Immediate** — F1 bay collision | Walkable-edge decision · M | Avoids invisible walls. Risk of opening closed buildings. | All 18 interior rays clear, post and closed-leaf controls block. Player walks stairs, clicks inside and rotates camera freely. |
| **Immediate** — A-to-water graybox | Provisional bend, bank grade and composition · M | Protects the opening. Risk of altering story geography. | Unprompted viewer identifies C/D/E/H at once. Player reaches G/H, J and fallback under intended conditions. |
| **Immediate** — licensed import gate | Editor entitlement, manual derivative, fresh triplet · M | Proves delivery. Risk of losing prefab overrides. | Both assets import at scale into a separate scene. No-op and deliberate edit preserve references. Host path and player build pass. |
| **High return** — test repair and roof registration | F3/F6/F10 · S–M | Reduces misdiagnosis. Risk of blessing regressions. | Pane, center-iron, seating and misplaced-post controls, explained hash differences, approved map set and channel checks. |
| **High return** — shared palette and export checks | Accepted P finishes and F4/F5 · M | Fewer duplicate bindings. Risk of uniform wear. | Two structures share material references. No unexplained excess slots, missing maps or collapsed visible charts. Near and approach views accepted. |
| **High return** — common path and planting guides | Accepted grade and routes · M | Reduces duplicate painting. Risk of erasing exceptions. | One edit updates tread and vegetation without moving pins, filling crossings or duplicating roots at the seam. |
| **High return** — deployment trial | Matched licensed player · M | Tests memory and draw savings. Risk of pops and softened mips. | Grouped and compressed variants improve the constrained counter without visible regressions or worse gameplay P95. Retain mixed findings if any. |
| **Medium term** — repeat at Brookhollow | Working P04 · M | Validates reuse. Risk of cloned streets. | Second accepted worksite, distinct handling route and measured hands-on cost against manual assembly. |
| **Medium term** — neighboring content and LOD | Measured pressure and sightlines · L | Contains growth. Risk of stalls and broken navigation. | Cross both ways repeatedly without holes, duplicate ownership, lost state or disappearing landmarks. Record stalls. |
| **Optional** — bearing shortcut, specialist roofs, automated LOD or external stock | Repeated measured pain · S–L | Narrow savings versus maintenance. | Adopt individually only after controlled second-use benefit and preservation tests. |

## Independent final review

* **Could the generator finish Lowmark alone?** Wealth and regional variation argue for keeping it. Repeated entrances, the bay defect and manual corrections argue against shipping the defaults. The seed sample is small.
* **Could manual work win?** The shed's clear use and the hut experiment support this. Unequal dressing favors the shed. Missing links and material cost also matter. Compare equal briefs before extending either toolset.
* **Could materials solve the gap?** Riven improves the field, but lighting, palette and resolution can amplify the difference. Preserve support, access and silhouette first. Approval remains separate.
* **Are the timing claims durable?** One laptop, old binaries, concurrent work, no simulation and no GPU times limit inference. The grouping result is repeatable evidence for one workload only.
* **What stays open?** Final crossing geography, freeboard, fog, art acceptance, reusable roof registration, manual-source rights, target hardware and actual labor savings. No new canon, schema, framework or roadmap commitment follows from this audit.

## Verification record

### Reproduction and scope

**Workspace** — Windows, PowerShell 7, Python 3.13 via `py`, system NumPy 2.5.4 and Pillow 13, checkout-local NumPy 2.3.4 for terrain. Blender 5.3.0 build `02f0899d78e3`. Unity 6000.5.5f1, Built-in, D3D11, RTX 5070 Laptop 7,891 MiB reported, driver 32.0.16.1742, Ryzen 9 270. Tests kept temporary projects, renders and builds in the existing checkout. Production sources were read-only. No installation in the Director profile. The audit diagrams use project-generated geometry and maps. Local-only work is identified by SHA-256 prefixes below, without redistributing it.

| Local input | SHA-256 prefix | Local input | SHA-256 prefix |
|---|---|---|---|
| F01-G01.blend | d5e7d5aa34f5522a | Proposed coordinate CSV | e33d91ee5f4ef70a |
| carters_rest_hut.blend | 1d7ab8a7400b8c7d | covered_grain_holding_shed.blend | 8d33c25c35de7ed1 |
| joined Blend | b46af3b873d87213 | joined GLB | 152ed0d15dc965c3 |
| Landing concept | 891d2560dd52ad3a | in_game_concept | cf8efea6f6a85632 |
| split_oak_shingle master | 2f8e62b178a16da3 | Architecture / scatter tracked ZIPs | 7b4c516b03f0c800 / 553024c2472316c7 |

**Blender runs** — use factory background mode, disable auto-executed scripts when loading artist files and use Python exit code 1 for errors. For install verification, point BLENDER_USER_CONFIG, BLENDER_USER_SCRIPTS and BLENDER_USER_EXTENSIONS at scratch, add a private local extension repository and install both dist ZIPs with enable. See A/`verify_install.py` for the pattern. Use the tracked packages directly to avoid rebuilding them. For the render sweep also extracted and registered the ZIP modules in scratch. The installed operator created a Lowmark Cottage and Vg generated the repeated test plane. A/`tests/test_artist_workflow_blender.py`, `test_selectable_openings_blender.py` (main with scratch path, pass marker 114/27/28), `test_roof_autocomplete_blender.py` (CAELMOR_ROOF_TEST_OUTPUT to scratch) and Vg/`tests/test_scatter.py` (7 tests) passed. Some code emitted Blender 6.0 deprecation warnings for material node settings. Do not assume future compatibility.

**Current generation recipe** — use the values in A/`authoring_ui.py:121–126`. The bare Settings defaults differ. Run inside Blender with the architecture package on the Python path. The following minimal recipe describes the inspected export. Supply a previously unused audit output path.

```python
from caelmor_architecture.model import Settings
from caelmor_architecture.engine import generate, validate
from caelmor_architecture.blender_backend import build, export_building

def inspect_case(region, function, seed, unused_glb_path):
    s = Settings(region=region, function=function, seed=seed,
                 use_grammar=True, world_aware=True, construction_overrides={},
                 geometry_mode="EFFICIENT", detail="MEDIUM", crafted_curves=True,
                 seed_massing=True, production_geometry=True)
    plan, buffers = generate(s)
    assert validate(plan, buffers)["valid"]
    collection, metrics = build(s)
    export_building(collection, str(unused_glb_path))
    return metrics
```

For the mechanical sweep iterate `model.FUNCTIONS` and all four regions, using only generate and validate. For F1 use LOWMARK and COTTAGE or GRAIN_STORE, seed 17. Sidecar source geometry hashes begin `a87407385248cc31` and `c028efb25cce0d41`. The 80 primary unpartitioned buffer triangle sums span 1,584 (Emberholt smithy) to 26,364 (Mire gatehouse). Native builds in the ten-case Blender series took 3.92–18.16 s individually before export and rendering under concurrent load. These timings cover machine execution only. Blender evaluated bounds include protruding decorations. Whole object bounds, footprint, sampled face and visible pixel counts are different quantities.

**Camera control** — Cycles CPU, AgX, 800 × 450, 4 samples denoised, same sun (rotation radians 0.64, −0.54, −0.28, energy 2.5), world and plane per architectural view. For the player lens place a virtual player 7 m from the bounds center along normalized (0.48, −0.877), feet at lowest bound, then use 1.25 m focus, 7.5 m zoom, 32° pitch and 58° vertical FOV. Other views use 32 mm lens, 21° pitch, 19 or 35 m distance and 2.4 or 4 m focus height respectively. No collision pull-in, fog, HUD or actual Unity lighting. Wide views checked roofs clipped by the approach. The floor datum can bias comparisons with embedded posts. Material plate uses a 3.7 m orthographic width, identical 1.28 × 2.40 m repeat, AgX and six samples. Local kit/contact checks were performed on loaded copies only.

**Terrain and materials** — run Python unittest discovery on T with its pinned dependencies (55 passed), on M (19 passed), and on UNITY/Tools for the staging cases (F6). Use `terrain.py --output <scratch>`, then `local_refinement.py --regional <scratch>/terrain_arrays.npz --output <separate scratch>`. Compare loaded array values. Material Maker CLI used `--export-material --target Blender -o <absolute scratch folder> <absolute ptex copy>`. Brookoak script used `--size 512 --mesh-detail 48 --bake-only --verify-repeat`. The first copy was too shallow to find the course source. Repeating with the script three directories below the checkout root restored that relative dependency.

**Unity evidence** — an isolated Systems Engineer probe ran `UNITY/Tools/Caelmor.Unity.SourceCheck.csproj` Release under the Editor's bundled SDK, zero warnings/errors, with existing `CODE/bin/Release/netstandard2.1/Caelmor.Runtime.dll` hash `021d22e0f8962671`. No fresh core build. Batch Editor with D3D11 and again without graphics failed before the isolated importer method ran. The following players were local, pre-existing binaries. Exact build revisions unknown.

| Player under UNITY/Builds | Verification and executable evidence |
|---|---|
| ArchitectureValidation | Assembly-CSharp SHA-256 prefix `452f412ee76f62cd`, level0 `233b337617417a37`. Batch D3D11 64×64. Exit 0, CAELMOR_ARCHITECTURE_PLAYER_PASSED. |
| LowmarkPerformance | Assembly `56d1c8ed42187f17`. Compressed/streaming/nonreadable level0 `543d2691701c4002`, then baseline `116fa7bba138d7b1`. Separate 1080p runs with CAELMOR_PERF_FORCE_RESIDENT=0 and isolated output. Both exit 0. S/`summarize_performance.py` produced 2,304 measurements summarized in the linked CSV. Blanks denote unavailable data. |
| TerrainInspection | Assembly `c9966784652bb858`, composite source `2e28fdf509db2ad2`, tracked payload `7c03b660921a856c`. Batch without graphics using `--caelmor-terrain-smoke`. Exit 0. |

**Historical controls** — [architecture correction chain](https://github.com/Degrading1919/lessons-learned/blob/e4f4044d3071924c1c0f38db9ae4e536d71af8f6/models/codex/cases/2026-11-02-caelmor-procedural-architecture.md), [procedural baseline](https://github.com/Degrading1919/lessons-learned/blob/e4f4044d3071924c1c0f38db9ae4e536d71af8f6/research/procedural-assets/PROCEDURAL_ASSET_BASELINE.md) and [construction-first materials](https://github.com/Degrading1919/lessons-learned/blob/e4f4044d3071924c1c0f38db9ae4e536d71af8f6/research/procedural-assets/CONSTRUCTION_FIRST_PBR_MATERIALS.md). Earlier interchangeable regional galleries prompted structural change. Better regional recognition still did not establish function, traversal or acceptance. The older [Blender showcase](../../CODE/Scripts/architectural_generator/evidence/lowmark_settlement/Lowmark_Settlement.png) and [Unity capture](../../CODE/Scripts/architectural_generator/evidence/lowmark_settlement/performance/settlement-full.jpg) were inspected. The neutral pale terrain and disconnected foliage in the player remove much of the warm path hierarchy. That fixture deliberately omits blended ground, optical glass and dressing. Evaluate engine art direction again with equivalent materials and dressing.

### Minimal collision retest

This diagnostic runs in **a disposable background Blender session with an empty startup file**. Give it one exported GLB per process. Use the bounds from F1 and run it once against the visual and once against the collision file. The center column alone misses partial obstruction, so keep the nine rays. Retain the negative controls on posts and enclosed walls when implementing a fix.

```python
import bpy
from mathutils import Vector

def check_entry(glb, center_x, front_y, base_z=0.45):
    # Isolate imported geometry without changing existing objects.
    prior = set(bpy.context.scene.objects)
    bpy.ops.import_scene.gltf(filepath=str(glb))
    dg = bpy.context.evaluated_depsgraph_get()
    meshes = [o.evaluated_get(dg) for o in bpy.context.scene.objects
              if o not in prior and o.type == "MESH"]
    hits = []
    for x in (-0.3, 0, 0.3):
        for z in (0.4, 1.0, 1.6):
            a = Vector((center_x + x, front_y - 1.2, base_z + z))
            b = a + Vector((0, 2.2, 0))
            for obj in meshes:
                inv = obj.matrix_world.inverted()
                segment = inv @ b - inv @ a
                ok, pt, _, _ = obj.ray_cast(inv @ a, segment.normalized(),
                                            distance=segment.length)
                if ok:
                    hits.append((x, z, obj.name, tuple(obj.matrix_world @ pt)))
    return hits
```

The routine above is a portable per-object equivalent of the scene-ray probe. It can report multiple intersections per ray. Compare unique (x, z) samples. For a new seed derive bounds from the new sidecar. A pass still requires a capsule and a destination path.

### Reuse decision at the second site

Record one row per **accepted** asset, retaining costs of discarded attempts. A like-for-like comparator must match capacity, approach, grades, lighting and interactive state. Keep the title of the source asset, dependencies and rights with the authoring file.

| Measure | What to capture | When to change course |
|---|---|---|
| Time to usable derivative | Artist minutes for build, correction, materials, placement, collision, transfer and repeat edit. Machine wait separately. | A faster generator that loses the advantage during correction stays a blockout aid. |
| Change cost | Move the entry one bay or reverse the loading side. Count manual breaks, lost references and material repairs. | Preserve working modules if a regeneration requires rebuilding the location. |
| Recognition | Ask a fresh viewer where goods arrive, what is dry and where to walk. Test at first approach and while turning. | Revise layout before increasing texture resolution. |
| Runtime | Same content, same path, same lighting. Record frame distribution, active materials, memory and crossings. | Revisit the measured limiting resource, then confirm the new result still looks and plays the same. |
