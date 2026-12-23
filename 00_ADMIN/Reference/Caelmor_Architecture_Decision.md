# Caelmor architecture decision: Three.js + standalone .NET

Milestone record, 23 December 2026. This is experimental evidence for a Director decision. It does not migrate anything. Code: [CODE/Prototypes/Lowmark](../../CODE/Prototypes/Lowmark) ([framework contract](../../CODE/Prototypes/Lowmark/FRAMEWORK.md)). It follows [Brookhollow connected world](Caelmor_Brookhollow_Connected_World.md), [Landing integration](Caelmor_Landing_Integration.md) and [Whisperflow Three world](Caelmor_Whisperflow_Three_World.md).

## Recommendation

**Adopt Three.js with the standalone .NET host as Caelmor's production architecture. Retire Unity as the production runtime once the readiness criteria below are met, and keep it as an archived reference. Do not open new Unity production work in the meantime.**

The decision rests on what this milestone measured, not on novelty:

- **The server question is settled.** The authoritative game is the existing C# gameplay code running on plain .NET 8 with no Unity in the process, under both engines. It held 150 real-socket players for 30 minutes with link stalls and 845 reconnects. It published as a 0.9 MB Linux build.
- **The client framework works.** Three locations are independent folders. The third, Greyharrow, was added without changing core client logic, apart from one bug fix and one small contract extension that came from real location needs.
- **Velocity favours the AI-native path.** A new inhabited town took about 46 agent-minutes of specialist work. An art-debt pass across a whole town took about 81. Every iteration was a 1–3 minute screenshot loop, run unattended, with no editor, import step or licence in the loop. The one thing that stopped work in this milestone was Unity. Its batch build refused to run because the Hub sign-in had expired, which is exactly the kind of friction an unattended agent workflow cannot absorb.
- **Operating cost is negligible at this scale.** About 3 KB/s per player and roughly 2 MB of host memory per resident player. One small VPS (a few euros a month) runs this world with large headroom.

**Art is the one criterion where this milestone does not support the change by itself.** Two independent reviewers agree:

- Whisperflow Landing holds at about 8/10.
- The town-scale locations sit at 5.5–6 after two Gauntlet passes each.

The reviewers place the remaining gap in layout authorship, dusk lighting and gameplay-camera readability, not in what the renderer or materials can do. Closing it is production work in either engine. Unity would not make an agent-generated grid town less grid-like. But Caelmor would pay for Unity in editor-bound iteration, and these Three.js scenes would have to be rebuilt as Unity assets.

So the recommendation is conditional on art. It is definitive on direction: build the production path on Three.js + .NET, and gate the Unity retirement on the art criterion below.

## Readiness criteria before retiring Unity

| # | Criterion | Status now |
| --- | --- | --- |
| 1 | One town-scale location scores ≥ 7/10 with an independent critic at its story time of day, including the gameplay camera | **Not met** (5.5–6). Shared dusk lighting and water passes first. |
| 2 | Weakest supported GPU (Radeon 780M) ≥ 60 fps median at 1080p in every review view and through a full cross-world journey, with no frame over 250 ms | **Partly met.** Views 83–166 fps; journey legs ≥ 92 fps; 0.25–0.75 s transition hitches remain |
| 3 | Host: 150+ players for 30 min on real sockets with no lost saves and bounded memory | **Met** |
| 4 | Accounts, TLS and persistent storage (managed DB or replicated volume) deployed to one public host | **Not started** (bundle, Dockerfile and TLS proxy config only) |
| 5 | Animation, audio and UI pipelines chosen and one location using them | **Not started**: characters are static rigs; there is no audio |
| 6 | Co-op credit follows CDR-6 §3.7; the remaining presentation questions (time of day per player, encounter visibility for a partner on another step) are ruled | **Credit ruled and implemented**; two presentation questions open |
| 7 | A licensed Unity control measured on the same exported geometry | **Blocked** (Hub sign-in). Not required for the direction; it confirms the performance margin. |

## What was built

### 1. Modular architecture (no splices)

Previously the Brook Road trial joined Whisperflow and Brookhollow with Python `bind()`/`splice()` edits to the renderer sources. Those are gone.

- **Location folders.** A location is `locations/<id>/layout.py` plus `location.js`. `layout/build.py` discovers the folders. It writes one world file that both the browser client and the .NET host read: frame, area, residency, quests, presented flags, navigation, quest points, waypoints and gates.
- **Whisperflow Landing.** It is a location module that calls the authored Whisperflow renderer modules in their original order. The only fork is `grove.js`, with a hook that sinks plants under the far-bank road. The new client renders the reviewed Landing pixel-for-pixel the same, which both critics confirmed against the pre-modular capture.
- **Contracts.** These are hooks in [FRAMEWORK.md](../../CODE/Prototypes/Lowmark/FRAMEWORK.md):
  - terrain: `grade`, `surface`, `shade`, `water`, `seat`;
  - vegetation: `wild`, plus the shared verge along every road;
  - architecture and props: `build` generator, the `kit/` libraries;
  - NPCs and interactive entities: `actor`, `present(flags)`;
  - navigation: layout navigation records, consumed by the host;
  - residency: area, distances, `floors`, `lights` through a fixed light pool;
  - atmosphere: `haze`, `tint` with density cap, story phases.
- **Shared authoritative C# backend.** One host for all three towns, built on the existing gameplay session and the production quest JSON. Its identity hashes are unchanged (`4E421480…ED8`).

What changed in core while the third location and the art passes were added:

- One bug: river ribbon triangles faced downward, so every river was culled. The Greyharrow builder found and fixed it.
- A four-line extension: a fog-density cap in `tint`, requested by the Brookhollow artist.
- One line in the Landing module (`ownsWater`).

Neither specialist needed any other core change.

### 2. Third location: Greyharrow with The Bank Walk

**Why Greyharrow:**

- **Canonical geography.** POI P05 has a mapped provisional core at Lowmark (3134, 751), wrapped by the Whisperflow side branch. The controls file gives a road from Brookhollow, built here as 703 m of road over real Lowmark terrain. No landmark was moved.
- **Narrative continuity.** The Bank Walk is the authored follow-on to the flood: who keeps a river bank, and which trees stay.
- **Production readiness.** It is the one remaining location whose quest already exists in approved, schema-validated `LowmarkGameplay.json` (quest 1). No new schema or canon was needed.

**What was built** (two passes, about 46 agent-minutes):

- a stone gatehouse at a timber bridge;
- a bell tower with an outside stair and the three-colour rope;
- militia barracks and a roster board;
- tally house, ice house, quay and jetties, crane, winter boom;
- a continuous palisade;
- Rope Day trestles and bunting;
- about 25 people in purposeful square groups, plus 15 walkers;
- the Bank Walk bank. Its props switch visibly with each quest flag: the jam is cut, then swung; the leaner is notched, then felled; the holder is read; the landing stage is built.

Reusable libraries:

| File | Lines | Contents |
| --- | --- | --- |
| `kit/masonry.js` | — | walls with openings, frames, slate, thatch and board roofs, stairs, building composer |
| `kit/props.js` | — | about 30 props |
| `kit/trees.js` | — | river trees and roots |
| `kit/finishes.js` | — | procedural textures and night glow |
| `kit/mesher.js` | — | per-material merging |
| `kit/crowd.js` | — | baked crowd groups |
| **Total** | **1,137** | |

Greyharrow-specific composition is 1,500 lines.

Presentation choices that are not canon are listed in the Director decisions below.

### 3. Brookhollow art debt

Two passes, about 81 agent-minutes. Items are marked: **resolved**, **partly**, or **open**.

- **Resolved:**
  - *Night lighting:* lamplit windows driven by the story phase, braziers, a shelter interior light and a doorway fill, all through the light pool.
  - *Empty streets:* 66 residents with roles; families at braziers; a queue; carriers and waders.
  - *Distance fog:* a dusk tint with a fog cap.
  - *Shelter:* bedding, line, Nan's trunk and stores, flood-mark board with "Tonight" lowest.
- **Partly:**
  - *Flooding:* knee-deep lanes with a water shader that matches the river; window and lantern reflections; ripple rings; sunk carts, skiffs, sandbags, debris. Round-two reviewer: "the flood now clearly reads as water". Edges are still straight in places.
  - *Quay:* the Drowned Lamb river door, moorings, crates and people on the steps, waterlines.
- **Open:**
  - *Repetitive layout:* houses vary in storeys, jetties, pitch, gable orientation, lean-tos and up to ±14° turns, and the back row follows a bent lane. Both reviewers still read the aerial view as a grid.

### Independent visual reviews

Two separate reviewers saw the same stills; neither had seen the other's report.

| Location | Round 1 | Round 2 (fresh reviewer, after second passes) |
| --- | --- | --- |
| Whisperflow Landing | 8/10, no regression | the bar |
| Brookhollow (dusk flood) | about 5.2 | 5.5. Best frame in the set: the Drowned Lamb. Remaining: grid plan, black crush on cobbles at dusk, straight flood edge, cone flames, cloned crowds. |
| Greyharrow | about 5.8 afternoon / 4.3 dusk | 5.5–6. The afternoon "approaches the bar". Remaining: dusk grade, faceted water shading, the square, weak fortified/plateau read, small story objects. |
| Gameplay camera at the Greyharrow bank, dusk ([film](../../CODE/Prototypes/Lowmark/Evidence/Bank_Walk_coop.mp4)) | — | **Poor.** Bright water against a near-black bank inverts value; the hazard telegraph cannot be seen. |

The round-two verdict, in short: material and modelling quality are no longer the blocker; lighting, layout and readability are. The reviewer estimated 4–6 focused passes per town, with shared lighting and water passes worth about 1–1.5 points to both.

## Production viability

### Shared encounters and co-op

**One world-owned enemy state per encounter.** Health, windup, target and leash belong to the world, while each player's gameplay session still resolves its own hits, damage taken, flags and rewards.

At the Greyharrow jam (5 skitters):

| Players | Fight ticks | Shared kills | Credits | Divergent health | Persisted after reconnect |
| --- | --- | --- | --- | --- | --- |
| 1 | 182 | 5 | 0 shared | none | yes |
| 2 | 82 | 5 | 10 | none | yes |
| 4 | 82 | 5 | 20 | none | yes |
| 8 | 82 | 5 | 40 | none | yes |

The [recorded co-op session](../../CODE/Prototypes/Lowmark/Evidence/Bank_Walk_coop.mp4) shows two real players (one browser, one socket) sharing the fight, the jam cut and the leaner felling. The film stops at stage 4. The script did not pause before the landing step, so that step was refused. The headless proof completes the whole quest.

### Quest participation, rewards and persistence boundaries

- Each player keeps a private quest state, inventory and checkpoint, which is the existing gameplay contract.
- Shared things: enemy health and position, and visible world state. Each player sees the presented flags from their own progress.
- Rewards are per player and never contested.

### Co-op rules already ruled, and what is still open

**Already ruled.** The Director settled co-op credit in CDR-6 (14 November 2026) and its clarification §3.7 item 2a (15 November 2026), in [Caelmor_Director_Rulings_Combat_Ranged_Release.md](../../04_CONTENT_PRODUCTION/Quests/Caelmor_Director_Rulings_Combat_Ranged_Release.md). The prototype implements those rulings. It does not propose new ones:

- **Shared credit (§3.7 items 2 and 2a).** Every eligible participant whose own active step consumes the kill is credited. Eligible means present for the event and on a step that consumes it. The prototype's test of presence is damaging the enemy, being its target, or standing inside its leash at the defeat. Eight eligible players at the jam each receive credit for the 5 shared kills (40 credits in total). That is the ruled behaviour, not an open question.
- **Late arrival (§3.7 item 2a).** A player who was not eligible completes the step through their own play. The prototype makes this possible by returning a quest enemy that has no authored respawn 6 s after its defeat, if a nearby player still needs it. The 6 s is a delegated tuning value.
- **Presentation from the player's own quest state (§3.7 items 2a and 3).** Each player sees the encounter and the props as their own flags present them. Players at different stages share the place, but each sees the fight and the props as their own step has them.
- **Leaving and solo completion (§3.7 items 1 and 4)** hold in the proof. Each player completes and restores from their own checkpoint.

**Still open for the Director:**

1. **Story-driven time of day.** Should the light follow each player's story (afternoon, then dusk after The True Line, then morning after The Flood Kitchen)? Partners at different stages would then see different light in the same town. §3.7 item 6 files shared-world presentation conflicts as presentation questions, so this is open but does not block solo play.
2. **A partner on a different step during a quest encounter.** CDR-6 says partners may fight together. In the prototype, a partner whose quest state does not activate the encounter cannot see the enemies or help.
3. **Greyharrow placement.**
   - The timber town bridge stands 28 m east of the flagged crossing.
   - Tower, docks and boom have no approved XY.
   - TC-19 scope is held at 30 roofs.
   - A bank-top recovery point is proposed for The Bank Walk.

**Delegated presentation choices, recorded only:** roster position and illegible names, rope and bunting dyes, stalls, well, crane and militia props; Brookhollow's sandbags, skiffs and handcarts; the hen (a scaled goose).

### Checkpoint stalls, joins and reconnects

- **Saves.** Checkpoint read and parse happen off the world thread. Saves publish through an ordered background queue, staggered across 300 ticks.
- **Churn.** All 120 players reconnecting at once, with saves:
  - peak 9.0 ms per tick, 0 deadlines, worst join 0.86 ms;
  - the Brook Road trial stalled about 500 ms under the same churn.
- **Soak.** Over the 30-minute soak:
  - 845 reconnects, p95 218 ms through an 80 ms link;
  - 837 resumed within 2 m of their last seen position. The other 8 had last frames delayed behind injected link stalls, so the client view was stale, not the save;
  - 9,983 saves with 0 failures.

### Replication and bandwidth

- **Frames.** Delta frames with centimetre integers, peers only within 24 m when they move, a full refresh every 5 s, and the journal only when it changes.
- **Per player.** About 3 KB/s down per player while walking and fighting through towns (soak median), against about 27 KB/s at 300 in the Brook Road trial.
- **Host.** 300 spread residents: outbound 1.7 KB/s per client, tick p99 61.6 ms, 0 deadlines (before the fix: max 600 ms with 15 deadlines).

### Long-duration memory and residency

**Host** (30 minutes):

- working set flat at 292–297 MB with 150 players;
- 37 gen-2 collections;
- 5 late ticks in 19,050 (0.03%).

**Client:** see the journey and soak results below.

### Real network conditions and deployment

**Network.** 150 bots ran through a proxy adding 80 ms ± 30 ms per round trip, with 250–600 ms whole-link stalls every 45 s.

- Input round trip: median 155 ms, consistent with 80 ms of link plus up to one 100 ms tick; p99 230–550 ms during stalls.
- Frame gaps: p99 about 135 ms.

**Deployment.**

- `dotnet publish -r linux-x64`: 0.9 MB framework-dependent, or 95.7 MB self-contained.
- [tools/stage.py](../../CODE/Prototypes/Lowmark/tools/stage.py) assembles a 46-file, 3.3 MB bundle (host, client, Three.js, quest data, navigation mask).
- The bundle ran standalone with `LOWMARK_ROOT` and served a fresh player. The first attempt found a missing navigation mask, which shows the bundle check is a real dependency test.
- [Dockerfile](../../CODE/Prototypes/Lowmark/deploy/Dockerfile) and [Caddyfile](../../CODE/Prototypes/Lowmark/deploy/Caddyfile) cover TLS and WebSocket proxying. Docker is not installed here, so no image was built.
- Hosting estimate: Hetzner's CX22-class 2 vCPU / 4 GB plan launched at about €3.79/month, and current listings after Hetzner's 2026 increases range up to about €5.49 for its successor. Bandwidth at 3 KB/s is about 7.8 GB per continuously present player per 30 days. Accounts, a database, backups and TLS certificates are not costed. Verify prices before buying.

## Performance (actual hardware, renderer strings verified)

Headless Edge with vsync off, full effects (post pipeline, reflections, shadows), live session.

| GPU | Resolution | Landing fps (p95 ms) | Brookhollow street | Greyharrow square |
| --- | --- | --- | --- | --- |
| RTX 5070 Laptop | 1280×720 | 179 (8.9) | 329 (4.0) | 391 (3.7) |
| RTX 5070 Laptop | 1920×1080 | 182 (8.5) | 321 (4.2) | 364 (4.0) |
| RTX 5070 Laptop | 2560×1440 | 178 (9.0) | 299 (4.7) | 379 (4.4) |
| Radeon 780M | 1280×720 | 115 (12.8) | 187 (7.2) | 216 (6.5) |
| Radeon 780M | 1920×1080 | 83 (29.3) | 125 (9.9) | 166 (11.5) |
| Radeon 780M | 2560×1440 | 61 (40.9) | 86 (13.9) | 124 (12.8) |

- On the RTX the Landing is CPU- and draw-call-bound (933 calls, about 180 fps at every resolution).
- On the 780M, the Landing at 1440p is the weakest case: 61 fps with a 41 ms p95, from the reflection and post passes.
- The new towns run at 214–243 calls, under half the Landing's. The merged-cluster kit works.

### Cross-world journeys and client soak

Each journey is a full walk from the Landing over the ferry, the Brookhollow road, Brookhollow and the Greyharrow road into Greyharrow, or the reverse. It runs with 30 socket bots in the world, at 1080p ([film](../../CODE/Prototypes/Lowmark/Evidence/Journey_three_towns.mp4)).

| Run | Result | Lowest leg median fps | Worst single frame |
| --- | --- | --- | --- |
| RTX 5070, Landing → Greyharrow (first run) | completed, 340 s | 158 | 756 ms on arriving in Brookhollow |
| Radeon 780M, Greyharrow → Landing (first run) | completed, 334 s | 92 | 624 ms leaving Greyharrow; 14 frames over 100 ms |
| RTX 5070, both directions (after upload pacing) | completed | 177–184 | 354 ms (Greyharrow), 724 ms (Landing unloading near Brookhollow) |

- **Transition hitch.** It shrank but is not gone, and it is the client's main open performance defect. Arriving or departing a town still stalls for 0.25–0.75 s once per transition. A per-frame trace ties it to the GPU upload of a town's first visible frame and to the Landing's release. The next fix would warm the upload in hidden frames before the reveal. It is not blocking, but it fails readiness criterion 2 as written.
- **Client soak, first run.** Thirty minutes of repeated journeys with 30 bots ran six laps on the RTX 5070. Every lap completed, at a lowest median fps of 158–186, with host tick p95 under 6 ms and no client errors.
  - GPU geometry grew from 1,260 to 4,495 across the laps. The cause: other players' figures were rebuilt every time they came back into view, and nothing released them.
  - Players' figures are now kept and reused, holding at most 48.
- **Client soak, after the fix.** A 14-minute rerun (three laps) held geometry flat at 1,015, 1,016 and 1,051. Textures still rise slowly (59 to 69); this is not yet explained. The JS heap swings between about 570 and 960 MB with garbage collection, with no monotonic trend in a separate three-cycle check. The fix has not had a full 30-minute rerun.

## Matched Unity comparison

**The comparison is built but could not be measured.**

- **What exists.** [unity/](../../CODE/Prototypes/Lowmark/unity) holds a player and a batch build script that render GLB exports of the client's own geometry ([tools/export.mjs](../../CODE/Prototypes/Lowmark/tools/export.mjs); the Landing export is 111 MB). They use the same camera plates, sun, ambient and fog. [tools/unity-matched.ps1](../../CODE/Prototypes/Lowmark/tools/unity-matched.ps1) copies them into a disposable `Assets/__ThreeMatched` folder, builds, removes the folder, and runs 720p, 1080p and 1440p on a chosen GPU.
- **Why it stopped.** Unity 6000.5.5f1 batch mode exited with code 198: "No valid Unity Editor license found", after "Access token is unavailable". The Hub sign-in had expired, and I cannot sign in on the user's behalf.
- **Licence position.** Unity Personal is free up to $200,000 in revenue and funding, and the runtime fee was cancelled in 2024 ([Unity terms](https://unity.com/legal/editor-terms-of-service/software), [pricing changes](https://unity.com/pricing-updates)), so licensing itself permits the comparison.
- **To finish it.** After signing in to Hub, run `tools/unity-matched.ps1 -Build -Tag rtx` and then `-Device 1 -Tag 780m`.
- **Without it,** no claim is made that either engine renders this content faster. The Three.js numbers above stand on their own against the 60 fps criterion.

## Development economics (observed)

The timeline is kept in `.work/economics.csv` and summarised here. Times are UTC on 23 December 2026.

| Phase | Wall time | Notes |
| --- | --- | --- |
| Canon research (parallel agent) | 3.5 min | 218k tokens; chose Greyharrow + Bank Walk |
| Modular host and proof | 03:20–03:49 | 9 correction cycles: graph legs, asymmetric sight, credit rule ×2, planner budget ×2, river-aligned bank, PowerShell encoding damage |
| Modular client core, two location modules, first light | 03:49–04:05 | 1 correction (name clash); Landing pixel-identical on first run |
| Greyharrow and Brookhollow, first passes (parallel specialists) | 04:09–04:56 | 40 and 47 agent-minutes; 176k and 352k tokens; 5 and 6 capture/fix rounds |
| Network soak and deployment (lead, in parallel with specialists) | 04:12–04:43 | 1 correction (missing navigation mask in bundle) |
| Independent critic | 1.5 min | 134k tokens |
| Second passes (parallel) | 05:01–05:36 | 6 and 34 agent-minutes; 212k and 192k tokens |
| Critic round 2 | 1.3 min | 123k tokens |
| Benchmarks, journeys, client soaks, film | 05:40–07:25 | 3 corrections: upload pacing, page-load timeout, peer-figure leak |

- **Total elapsed: about 4 hours 10 minutes from assignment to commit.** At most three agents worked at once. Subagent tokens total about 1.41 M. Lead-session tokens are not exposed as a total. The account's Pro 5-hour window was at 87% by 04:20, an hour in, so plan limits are a real pacing constraint for this method on that plan.
- **Human intervention: none in code or art.** One request was made (Unity sign-in) and is still outstanding. No Director review minutes were spent inside the loop.
- **Reuse:**
  - Shared client core and kit: 2,256 lines (core 1,119, kit 1,137).
  - Host: 1,439. Layout tool: 242. Tools: 538.
  - Location-specific code: Whisperflow 302 (plus its 2,133-line original renderer, reused unchanged), Brookhollow 1,782 (about 800 inherited from Astra's kit), Greyharrow 1,500.
- **Marginal effort of the third location:**
  - Architecture side: one folder, no host or core change. Layout and quest points took under an hour of lead work before the art began.
  - Art side: about 46 agent-minutes for a 5.5–6/10 town.
  - Duplication: the two specialists, working in parallel, each wrote their own water and props modules. Brookhollow reuses none of Greyharrow's kit. Designate the shared kit before fanning out, or have a later pass fold duplicates into `kit/`.

### Remaining migration and maintenance

The [Landing integration](Caelmor_Landing_Integration.md) range of 60–145 remaining six-hour days (judgment) can now be revised with evidence:

- **Retired by this milestone:**
  - shared encounters (prototype semantics);
  - multi-location residency and navigation;
  - repeated location integration without splicing;
  - real-socket soak, reconnects, deployment bundle;
  - the second and third location pattern.

  Those were roughly 30–60 of the earlier range.
- **Still ahead** (my estimate, not measured), **about 45–100 days** before Unity retirement:

| Item | Days |
| --- | --- |
| Production accounts, persistence store, TLS deployment and operations | 8–15 |
| Animation, audio and UI pipelines with one location using them | 15–35 |
| Art lift to ≥ 7 for town scale: shared lighting and water passes, then organic layout | 10–25, mostly agent time |
| Navigation and interaction parity: interiors, doors, ramps | 8–15 |
| Remaining co-op presentation rulings implemented, plus test coverage | 3–8 |

- **Maintenance burden:** the stack is plain JS modules, one .NET project and a Python layout tool, with no engine upgrades, editor licences or binary scene files. Three.js releases monthly with occasional breaking changes; it is pinned at 0.187.0 here. Browser GPU variance is the main ongoing risk, and the 780M numbers are the guard.

## Limits of this evidence

- **Automation.**
  - All play was automated: headless bots, scripted browsers, one recorded co-op session. No human playtest.
  - Reviews were by AI critics on stills and film frames, not by the Director.
- **Measurement.**
  - Headless Edge frame pacing is not display refresh.
  - The network proxy simulates latency and stalls on loopback, not a WAN with packet loss.
- **Not tested here.**
  - The Unity control (blocked).
  - Docker build and public hosting.
  - Accounts and a database.
  - Mobile.
- **Scope.** Presentation-only residents carry no simulation.

Tools: Three.js 0.187.0 (MIT), Playwright Core 1.66.1 (Apache-2.0), local Edge, the .NET 8 SDK bundled with the installed Unity Editor, Python, imageio-ffmpeg 0.8.2 (in the ignored `.work`). There are no third-party assets. Player saves, cookies, secrets and exported GLBs are not distributed.
