# Whisperflow Landing · Three.js as a world workshop

19–20 December 2026 · Experimental review for the Creative Director

[Open the offline prototype](../../CODE/Prototypes/Whisperflow/Whisperflow.html) · [Watch the recorded walk](../../CODE/Prototypes/Whisperflow/Walk.webm) · [Edit or reproduce](../../CODE/Prototypes/Whisperflow/README.md) · [First and final passes](../../CODE/Prototypes/Whisperflow/Views/Passes.jpg) · [Static transfer sample](../../CODE/Prototypes/Whisperflow/Landing.glb)

**Use Three.js for whole-location art direction and playable staging. Keep Unity as the production runtime.** The strongest evidence for Three is the change in this particular place when ground, crowd, sightlines, water, buildings and motion were revised together. A broken ferry could look credible in isolation while appearing to balance on the player's head from shore. The bank composition and the player's stopping point solved that. A separate asset test would have missed it.

The experiment passes my **scene exploration** gate. The independent critic reached the same conclusion on the second moving review. **Revise before gameplay acceptance.** The notice reads clearly up close. The fresh timber is conspicuous, but a player may still infer the wrong explanation from its color alone. The declared rule, two notch heights and waterline should eventually be understood without a hint. No Director sign-off, novel canon, release integration or engine change is implied.

![View across the river from the running scene](../../CODE/Prototypes/Whisperflow/Views/Landing.jpg)

## What to look for

Open the local HTML in Edge. Choose **Explore → The waiting carts**. Walk between the grain wagon and the toll counter and press **E**. Read the white order over the chalk. Press E again, turn towards the posts and step onto the narrow strip of grass. Try to find the discrepancy before inspecting the bank. Follow the pier, find the crewman beside the fire, then walk downriver. The other direction leads to the geese, pale stone and empty socket. **H** hides the interface. The recording includes a continuous queue-to-counter-to-bank passage and deliberate cuts to other locations.

[Gameplay and long zoom](../../CODE/Prototypes/Whisperflow/Views/Camera.jpg) · [Walking perspectives](../../CODE/Prototypes/Whisperflow/Views/Walk.jpg) · [Close inspection](../../CODE/Prototypes/Whisperflow/Views/Clues.jpg) · [Cart and notice](../../CODE/Prototypes/Whisperflow/Views/Queue.jpg)

The [previous asset trial](Caelmor_Landing_Art_Trial.md) asked which method could make a building more cheaply. This run removes its common Blender finishing stage. Geometry, canvas textures, shaded surfaces, fog, fire, smoke, reflection, contact shading, foliage, animation, camera and interactions are authored in JavaScript. Python extracts a measured height window and lays out diagnostic plates. Blender was not involved. No prior shelter, dock, tree, texture library, generated image or external model is rendered in the scene.

### How the community experiments changed this run

| Read on 20 December, with earlier review on 19 December | Choice tested at the Landing |
|---|---|
| [Matt Shumer’s Gauntlet Loop](https://somethingbig.ai/gauntlet-loop) | Give an independent critic the actual target and visible result. Require a named defect, a repair and another viewing. The critic saw rendered frames and the brief separately from the builders' internal work. |
| [Claude Bandicoot experiment](https://www.reddit.com/r/ClaudeAI/comments/1v9m76g/claude_bandicoot_shumers_gauntlet_loop_on_a_3d/) | Split ownership, then reunite the contributions in a running build. Cross-component repairs mattered more than making an isolated roof increasingly ornate. |
| [Mediterranean town with a reference image](https://www.reddit.com/r/aigamedev/comments/1vixpx2/the_gauntlet_loop_with_a_reference_image/) | Use one hard composition reference, retain comparable screenshots across waves and test at player height. The local Landing painting set the bar. No attempt at its community example's social simulation. |
| [Wizard Sandbox / Small Magic construction notes](https://patch.gg/blog/threejs-destructible-buildings) | Model physical relationships between parts where the eye expects them. Supports, deck, rope, cargo and hull must agree. Destructibility and GPU physics were outside the task. |
| [Kiln authoring workflow](https://kilnstudio.tools/text-to-3d/) | Keep revisable source, programmatically render it, then export a separate object and check the result. Direct Three modules provided that loop here without installing Kiln. |

These are methodology references. I did not run those games, reuse their material or verify other authors' labor claims. The named projects were matched by the descriptions above. This was a bounded adaptation. Two specialist builders owned architecture plus dock and the human/animal/cart kit respectively. I built and integrated terrain, nature, river, props, composition, traversal, lighting, postprocessing and tests. One independent critic returned for multiple rounds, so there was continuity and possible anchoring. No claim of a fresh blind panel for every change.

## Geography, identity and evidence

The principal local reference is `MEDIA/Concept Art/Whisperflow Landing.png`. In the painting the road runs down through a canopy towards a bright patch of water, and the small black panel at the center contradicts a pale scrap of paper. Its hierarchy is more informative than counting houses. I retained the sloping queue, visual interruption at the station, wood under cover, a cold reflective foreground, reeds, the ferry and the dangerous wreck. I used `in_game_concept.png` for the light on roofs and tracks, plant scale and muted interface. Both local references remain untouched and unbundled. The [earlier Director controls](../../CODE/Prototypes/Whisperflow/../LandingArt/Views/Controls.jpg) informed the grain shed's generous opening and quieter plaster. The marker heights follow [The True Line, sections 5.1–5.2](../../04_CONTENT_PRODUCTION/Quests/Caelmor_Lowmark_Quest_The_True_Line.md) even where the painting suggests exposed cuts. Five old centers are 54 mm below water. The new one is 125 mm above it. Those distances are art assumptions.

**A proposal on the real bend.** The browser uses a 67 × 58 float32 window from the tracked [regional composite](../../MEDIA/Maps/Lowmark_Terrain/Local_Refinement/composite_regional_height.npy), 8 m interval, array columns 262–328 and rows 8–65. Local (0,0) is east 2342, north 282. Add (X+Z)/√2 east and (X−Z)/√2 north. Water is Y=0 near the sampled 59.65 m datum. The [terrain function](../../CODE/Prototypes/Whisperflow/land.js) interpolates regional heights, blends a hand-shaped bank, fits pads, cuts a continuous channel and raises the distant skyline. The near shore is strongly art-directed. Survey alignment and flood simulation remain unverified.

The local proposed CSV distributes a wider area than the single painting. I chose a compact **experimental restaging**. The original E point at 2338,304 is inland relative to the channel samples near 2376–2384 at north 304. Keeping all proposed points would leave the notches on land. The settlement moves with the new staging. Approximate world positions below are rounded to metres and represent selected cues or arrival points. These offsets must not flow back into placement data.

| Area | Proposed east, north | Study east, north | Visible cue |
|---|---|---|---|
| A | 2226,305 | 2309,297 | Stop on Brookhollow approach |
| B | 2306,317 | 2335,289 | Slate and counter |
| C | 2285,301 | 2328,282 | First grain wagon |
| D | 2315,342 | 2339,302 | Crew shelter, fire outside |
| E | 2338,304 | 2341,281 | High cut on fresh post |
| F | 2393,357 | 2365,305 | Disturbed reeds and nest |
| G | 2428,375 | 2376,314 | Hole at the edge |
| H | 2315,231 | 2332,265 | Skiff against dark stumps |
| I | 2245,375 | 2303,274 | Cut stools and new growth |
| J | 2252,353 | 2305,287 | Cold fire circles on rising ground |

The compact arrangement supports the painted sightline at a cost. It shortens investigation distances, changes sector relationships and does not prove a flood-safe high camp. The crew and storage buildings are proposals. The plate from across the water uses an art camera around 31 m back, 41° vertical FOV and 20° pitch. Normal crossing view uses 7.5 m, 58° vertical and 32° pitch. The long-zoom control moves to 12 m. Landmark presets use varied orbits. Inspection cameras are explicitly closer. A pretty overview is insufficient evidence that all four arrival cues read together from normal play.

## What changed under criticism

![Paired first and final scenes](../../CODE/Prototypes/Whisperflow/Views/Passes.jpg)

| Round | What was visible | Change and recheck |
|---|---|---|
| Specialist assembly | The dark roof substrate cut through shingle courses. Reins, clothes and running poses showed attachment or clipping defects. | Conformed the roof boarding, deepened rafters and changed bindings, boot placement and garment shapes. Rechecked isolated assets and assembled positions. |
| First integrated pass | Critic reviewed eleven views. A team crossed a tree, a fence crossed the grain shed, the road resembled two rails and the cargo boat held water. | Shifted trees and fence. Built tread stains over irregular gravel, pools and drift leaves. Added a raised hold, curved awning, lashed goods, sleepers and mooring. Rechecked the crossing and dock from matched cameras. |
| Light and movement | First graded shader failed compilation from a stray newline escape. Fixed and rerendered. Grass cards still read dark and the first walking reel showed an obscured post, skiff aligned with the avatar and a wall of shrubs. | Blended foliage normals upwards, restored highlights, reduced near-shore glints and separated the far plant masses. Shifted camera stops, broke the skiff sheer, added ribs and opened foreground grass. Cleared intervening foliage between camera and player. |
| Whole-scene return | Independent critic sampled 15 then 20 decoded frames from successive recorded walks, plus stills. The new ferry, people and road cohere. Notch height and the old footing remained hard to infer. | Added eight E inspection compositions. Cut the marker recess more deeply, exposed the socket, added a continuous walk and observed a wrong camera selection at the counter. Counter now takes precedence. Repeated the input assertion and inspected frames from the final capture. |

**Remaining art debt.** The layered rooflines and loaded dock hold up best. The repaired sail and distinct silhouettes make an occupied workyard. From the road the procession gives direction, but the wet ground is still more evenly speckled than the painting. Trees repeat fork shapes. The reflected far bank can shimmer, low-angle foliage can pop, and an orbit can catch a bright puddle or a near roof. The avatar and horses read as small carved figures. Gestures, head and tail movement do not create believable routines. Fire, smoke and cutaway transitions remain stylized approximations. The empty post hole and animal nest benefit substantially from directed framing. Some foreground detail still needs a human paint and animation pass.

The critic judged the second moving review sufficient for this environment experiment. I stopped after addressing the outstanding legibility issues and repeating the walk. Repeating visual polish indefinitely would not tell us if an unaided player understands the river rule. That is the next meaningful test.

## Execution and resource evidence

[Machine record](../../CODE/Prototypes/Whisperflow/measurements.json) · [Offline browser test](../../CODE/Prototypes/Whisperflow/proof.mjs) · [Capture script](../../CODE/Prototypes/Whisperflow/play.mjs) · [Transfer check](../../CODE/Prototypes/Whisperflow/transfer.json)

Windows host, AMD Ryzen 9 270 with Radeon 780M. Headless Edge 159 via ANGLE Direct3D 11, Playwright Core 1.66.1, Node 24.19, Three.js 0.187.0. No dedicated test machine. The offline performance build opened from disk with HTTP and HTTPS requests blocked. The final 680,123-byte bundle trims whitespace in generated shader strings. It was also opened offline and checked through marker inspection with no WebGL errors. Both benchmark modes reached ready with no captured page or console errors. All twelve arrival points passed the local movement predicate. The script exercised the menu, ground click, orbit, zoom, inspect and keyboard movement. The recorded path uses the scene's own route and visit functions plus key events. The video is real canvas output at up to 30 fps, with jumps between locations. The recorder omits the HTML overlay.

Each mode used a fresh page, 1280 × 720 and 20 settling frames plus 100 measured animation-frame intervals per view. The full mode includes a multisampled target with depth shading, grading and mild highlight spread. Both use a 2048² directional shadow map refreshed every third frame, 640 × 360 mirrored draws every other frame, animated water, procedural vegetation, four teams, twelve residents and the walker. Submission ranges include additional passes as recorded by Three. No VSync override or manual GPU synchronization.

| Full mode | Median ms | P95 ms | Worst ms | Mean fps | Submission range |
|---|---:|---:|---:|---:|---:|
| Overview | 12.1 | 18.1 | 18.5 | 90.6 | 388–1,067 |
| Crossing | 11.9 | 12.3 | 18.3 | 103.7 | 268–858 |
| Ferry | 6.1 | 6.3 | 18.0 | 155.5 | 52–382 |
| Crew | 11.9 | 18.1 | 18.5 | 102.4 | 302–922 |

An additional 2.8 s movement and orbit sample measured 373 intervals, 6.1 ms median and 12.2 ms P95. The ungraded second page measured 367, 6.1 and 12.3 ms. Time to the ready probe was 4.15 s then 3.07 s. Order, driver caching, frame pacing and the short run limit causal claims. Turning off the screen pass did not establish a consistent improvement.

The scene survey found 359 meshes, 978,989 stored triangles, 46 material instances, 19 directly bound base maps and 99,419,736 geometry buffer bytes. This omits shader-only textures, intermediate copied geometry and GPU targets. The heap API repeatedly returned the same rounded 322 MB, unsuitable as precise resident memory. The overview reached 2.49 million submitted triangles on combined refresh frames. Even facing the water the renderer submits over 800,000 triangles on a light frame because entire terrain and plant batches remain visible. Split these by visible area before trying to scale this layout to the region. This is a small single-client environment. No lower-spec or production multiplayer claim.

## What can travel to Unity

[Landing.glb](../../CODE/Prototypes/Whisperflow/Landing.glb) is a **static transport proof** exported by [Three's exporter](../../CODE/Prototypes/Whisperflow/transfer.mjs). It contains five buildings, the dressed dock, barge hull, marker set and wreck. The first attempt loaded but had 48 invalid COLOR_0 components above 1. Clamping the authored highlight fixed the defect. Final validation reported zero errors, zero warnings and informational unused data. A separate Three loader recovered matching bounds, 34 meshes, 93,328 triangles, 14 materials and nine maps in 14,381,760 bytes. Thirty-one meshes use vertex colors. All 34 carry UVs. Matching counts establish a structural round trip. They do not prove the rendered appearance in a second engine.

* **Strong candidates** are the timber frames, boat, signs, boards and static cargo. Test one family with a Unity shader that multiplies sampled color by vertex color and respects two-sided faces. Check UV scale, color space, mirrored axes, shadows, normals and the damp base tints on the actual player camera.
* **Separate work** is needed for prefab origins, per-asset batches, simplified colliders, ownership metadata, navigation, LODs and repeated texture bindings. The combined sample has none of the project's required architecture sidecars. The existing [Unity importer](../../UNITY/Assets/_Project/Tools/Editor/ArchitectureImport.cs) cannot consume this as a complete architecture package.
* **Recreate or bake** the layered soil, camera-dependent water and depth treatment, wind, movement, smoke and reflection. The export deliberately excludes those systems, terrain, dynamic actors and background scatter. The HTML contains authored programs for them. They are not render-equivalent portable assets.

No Unity Editor launch, license change, prefab import or runtime validation took place in this experiment. The previous entitlement failure is historical evidence only. No production files were modified.

## Case record and decision

The run started from [218c76b](https://github.com/Degrading1919/Caelmor-Repo/tree/218c76bc749faa9e3d636dbba14866296aaf4ca5). The local work windows were approximately 20:44–20:56 on 19 December and 05:58–06:10 on 20 December Eastern through the final recording. Roughly **24 minutes of observed working windows through capture**, including executable waits and overlapping agent work. The long interruption is excluded. Including the review record and publication checks, the two observed windows total approximately 28 minutes. This is elapsed session time, including concurrent work and waits. Two builder turns hit their usage ceiling after writing their contributions. The user resumed work. No human asset repair or code editing was requested. No active labor timer, agent-hours, token usage, monetary cost or reliable Astra-specific serving configuration was available. This is evidence about this run with Codex and its tools. It is not a model ranking.

**Inputs and rights.** Project-owned code and procedural imagery in the designated lab. No imported community art or scripts. Internal local files below are preserved and excluded from the bundle. SHA-256 identities for review follow.

| Internal reference | SHA-256 |
|---|---|
| MEDIA/Concept Art/Whisperflow Landing.png | `891D2560DD52AD3A552B4C6221E60405FB4E20AF821B682DA0CCDB501B23648C` |
| MEDIA/Concept Art/in_game_concept.png | `CF8EFEA6F6A856320AD893C2637EEF1870F648985426F5B2BED3148F92CFEA9F` |
| MEDIA/Maps/Lowmark_Blockout/Whisperflow_Landing_Proposed_Blockout_Coordinates.csv | `E33D91EE5F4EF70AEA610CF8136BC0630D615D2EE6B223F339523B4CE0596F9A` |

[Dependency lock](../../CODE/Prototypes/Whisperflow/package-lock.json) records package origins and integrity. The HTML embeds Three's MIT notice. esbuild 0.28.2 is MIT. Playwright Core and glTF Validator 2.0.0-dev.3.10 use Apache-2.0. Diagnostic layout and decoded frames used Pillow and FFmpeg via imageio-ffmpeg 0.8.2. Those executables are not shipped.

**Production recommendation.** For a new location, give the agent a painted target, movement lane, physical rule and a list of protected world anchors. Make a complete first read quickly and criticize it from several approach paths. Keep the code-first scene when it lets one person direct staging, atmosphere and revisions. Export only the individual pieces that merit reuse. Before adopting it as a permanent production step, compare the time to place and accept one exported family in licensed Unity against existing Blender assets under the same grade, encounter and light. An impressive browser scene is a reason to trial that transfer. It does not pay for a runtime migration by itself.
