# Lowmark three-location prototype: reconciliation audit (2026-12-23)

Scope: `CODE/Prototypes/Lowmark` at HEAD `d77e3b9`, plus the **uncommitted working tree** (11 modified files under core/, Host/, layout/, locations/, index.html). Line numbers are for HEAD unless marked WT. Classes: FIX = no Director authority needed; PROVISIONAL = label only; DIRECTOR = needs his authority.

## P1. Gameplay-contract defects (fix first)

**G-1 Quest-enemy return lets credited players fight again, collect loot again and lose loot they have not collected (FIX)**
- *Source:* CDR-6 §3.7 items 2 and 2a (Rulings L100–101): credit goes only when the player's own step consumes it, and personal rewards stay individual. Production gives `respawn:0` quest enemies one life per player (LowmarkGameplay.json: boar, silt, geese, wreck, BW and FK enemies).
- *Now:* `Encounters.cs:77-78` brings an enemy back 6 s (`QuestReturn=60`, :29) after defeat whenever a nearby player still needs it. `Before()` (:51) then pushes the shared health into every `Active` player, including players who already hold the kill flag. The boar has `none:[]`, so after the boar returns, every player who lifted sack 3 can fight it again. They gain melee XP per hit (`GameplaySession.cs:244`) and a re-armed `boar_harvest`: game meat plus 28 Hunting XP (`GameplaySession.cs:246`, `Encounters.cs:126`). `SharedEnemyIn` also sets `loot=false` (:117), so a player who has not yet collected their harvest loses it.
- *Fix:* in `Active()`/`Before()`, exclude any player who already holds `def.killFlag` for an enemy with `respawn==0`. Never clear `loot` on a player whose own copy has `health==0`.

**G-2 Shared task credit (§3.7 item 2a) is not implemented (FIX)**
- *Source:* Rulings L101. Integration §8.1 (L602–603). BW.8 (Work_and_Skills L414): "`cut_jam`, `notch` or `back_cut` partners do together credits every present partner … nobody cuts it twice". FK.9 (L643): the flock is shared, so one player scattering it scatters it for both.
- *Now:* only enemies are shared (`Encounters.cs`). `BW_cut_jam`, `BW_leaner_notch` and `BW_leaner_back` are per-session actions, so each partner repeats them. `reed_margin_flock` is per `GameplaySession`. The Architecture Decision (L71) says the film shows players "sharing … the jam cut and the leaner felling". No host mechanism supports that claim.
- *Fix:* add host-side shared credit for channelled actions. When an action completes, credit every eligible resident who is present (inside the target's reach and leash) and whose own predicates (`all`/`none`/stage) offer that action. Share the flock state. Which actions are shared should be data. If that needs a field, the Schema & Content Engineer adds it as an additive schema change. Correct the claim in the Architecture Decision.

**G-3 Sprint is dropped by the host (FIX, working tree)**
- *Source:* UNITY/README.md L32 ("Hold Shift to sprint"). PlayableHost.cs L50: walk 3 m/s, sprint 5.5 m/s.
- *HEAD:* there is no sprint input. Every player moves at 0.55 m/tick, which is sprint speed (`Resident.cs:99`). The host auto-slows to walking speed near flocks and reports rushing on its own (`Resident.cs:98,117`), so the player can never trigger the Flood Kitchen's "sprinting approach" warning.
- *WT:* the client sends `sprint` and the host submits command type 8, but `Authority.cs:192` registers handlers 1–7 only. The command consume hook skips commands it has no handler for (`RuntimeIntegrationZeroGcHardening.cs:634`), so everyone now walks at 3 m/s.
- *Fix:* register type 8 (`i<=8`). Add a proof step: a sprinting flock approach warns, a walking one does not.

**G-4 Checkpoints are rejected after any layout change (FIX)**
- *Now:* `Resident.Read` (:37) throws when `s.layout != Layout`. `Layout` hashes every placed target and recovery position (`Content.cs:334`), so moving one prop locks every saved player out. That works against the milestone's planned iterative geography fixes and reconnect tests.
- *Fix:* key the checkpoint on content `Identity` only. On a layout mismatch, restore the state and move the player to spawn or the nearest legal recovery point. The production save contract is unaffected.

**G-5 Prototype C# grafted onto the production class (PROVISIONAL)**
- *Now:* `Encounters.cs:106-137` adds `SharedEnemyIn`, `DraftEnemy` and `SharedKill` to the production `partial class GameplaySession`. `SharedKill` duplicates the quest stage-advance loop (:130-134).
- *Action:* label it a prototype seam owned by the Systems Engineer (it already says so). Do not promote it without an explicit world-enemy authority interface. Give it a parity test against own-kill progression.

## P2. Controls and camera (ruling c)

**Approved model.** Phase 1.3 §1 (L29, L45, L53–57): walk and sprint, sprint with no stamina; "Player retains full camera control at all times"; "Player-controlled zoom only"; "No automatic camera adjustments based on combat or tight spaces"; a collision-correcting camera. UNITY/README.md L32–33 adds: left-click terrain to move, click a person or prop to select, E for the nearby interaction, hold Shift to sprint, right mouse button orbits, wheel zooms, Escape stops, and "F3 enables optional WASD debugging, off initially". POI L17/L21 and Enemies L31/L39 repeat this.

| ID | HEAD divergence | WT status | Class |
|---|---|---|---|
| C-1 | WASD is on by default and advertised (`app.js:124,167-170`) | Only with `?debug` + F3 | FIX, done in WT |
| C-2 | Combat pitch override `live?.combat ? max(53,pitch)` (`app.js:171`) | Removed | FIX, done in WT |
| C-3 | Pressing E within 14 m snaps the camera to an authored "plate" (`app.js:123`); E reads clue text instead of interacting | E → `interactNearest`; plate moved to debug `i` | FIX, done in WT |
| C-4 | Overview button and `O` key (`app.js:127-131,144`); Explore list auto-routes to any landmark (`app.js:146-152`, `index.html:20`) | Hidden unless `?debug` | FIX, done in WT |
| C-5 | Left-drag orbits; Q/R rotate (`app.js:134-135,167`) | Right-drag only, Q/R removed | FIX, done in WT |
| C-6 | No sprint | See G-3 | FIX |
| C-7 | `window.lab` (shot, focus, freeze, go) is always exposed (`app.js:210`) | Unchanged | FIX: create only under `?debug`/`?review` |
| C-8 | Escape does not stop movement | Sends `cancel` | FIX, done in WT |
| C-9 | The `lens()` hooks (Brookhollow L591, Greyharrow L168, Whisperflow L143) pull the camera in at walls. That is the approved collision correction, not an automatic adjustment. | Ground clamp added | Compliant |

FRAMEWORK.md L49 still describes `spots`/`overview` as player features and should say "debug only". There are no agility triggers (Phase 1.3 §1). The authored fallbacks (BW cut-steps, TL reed path) apply, so this is compliant as a fallback.

## P3. Lighting (ruling b)

**Progression-driven light at HEAD (all FIX; the WT replaces it with location climates):**
- `layout/build.py:165-168`: a `story` list (afternoon → dusk after `01_true_line` → morning after `flood_kitchen`).
- `app.js:202-203`: `atmosphere.set(phaseOf(W.json.story, j.done))`. The player's completed quests set the global sun, fog and sky (`atmosphere.js:225-264`).
- Location hooks that depend on the phase: `brookhollow/location.js:608` `tint(phase)`; `greyharrow/location.js:166` `tint(phase)`, which also references a non-existent `night` phase; the lamps and water `night`/`dusk` uniforms (`brookhollow:581-585`, `greyharrow:167`, `app.js:192`, `atmosphere.js:264`).
- The Architecture Decision's open question 1 (L159) is now answered by ruling (b). Remove it.
- Compliant: the shelter hearth light keyed to `FK_fire_lit` (`brookhollow:623`) is a per-player quest-state prop (Integration M44, P01 "light the fire"). It is not ambient light.

**What the sources specify per location.** The zone documents give no lighting or time of day for any location. The Heartlands tone is "working river country", and the ambient signature is audio only (POI L50). The WT's choices are delegated art: Landing `landing` afternoon, Brookhollow `floodcloud` (dusk tones, lamps lit), Greyharrow `plateau`. They do not contradict P01, P04 or P05. Transitions are blended by distance (WT `app.js`, 70–110 m `reach`).

**Time-sensitive narrative events at these three places:**
- Whisperflow, TL `S10_night` "Night at the High Landing" (TL L187, L261). P04 lists the night camp as a W window, and MQ12 has a night crossing.
- Brookhollow, FK: "Tonight's line", the crew "out at first light" (FK L553, L711). FK has no EV13 window, so a flood-night location atmosphere satisfies it with no conflict. Brookhollow also has the ME02 midday window (P01 Interactions, L80), the UL evening-bell grate window (Settlements L117, L206) and the "NO HIDES AFTER DARK" sign.
- Greyharrow: BW has no time cue. Night Ferry (P19, offered at dusk, defend until dawn; L737–741) is not built.

**L-1 (DIRECTOR): quest time windows versus location-only light.**
- *Conflict:* Integration G15 (L62), EV13 (L111) and M04 (L543) define a per-player quest clock in which a keep-watch interaction "starts its spawns and lighting profile". That is lighting driven by the player's quest step, which ruling (b) excludes. It is a genuine same-tier conflict. Under fixed location atmospheres, TL S10 plays in afternoon light and ME02 (midday) plays under Brookhollow's storm cloud.
- *Options:*
  - (A) A window is an event. It applies a scoped light overlay only to the owning player, only while that window's step is active, then returns to the location atmosphere.
  - (B) Windows carry no light change, only props, NPC schedules, lanterns, audio and text.
  - (C) Each location's fixed atmosphere matches its key event, and the other windows use props only.
- *Recommendation:* (A). It keeps the purpose of the events. Light still never follows completion, progression, parties or a clock.

## P4. CDR-6 compliance (Host/*.cs)

| Rule | Code | Verdict |
|---|---|---|
| Solo completion (item 1) | Proof.cs drives all three quests solo | Met |
| Active-step eligibility (item 2) | `Active()` uses the enemy's `all`/`none` flags (`Encounters.cs:34`), a stand-in for "the step consumes it" | Partly met: fails for enemies with no `none` flags (G-1) |
| Shared encounter credit (2a) | Credit goes to anyone who did damage or was targeted within leash+2, or anyone within leash+1 (`:92`) | Met for enemies. The +1/+2 margins are calibration |
| Shared task credit (2a) | None | **Not met** (G-2) |
| Late arrivals (2a) | 6 s return (`:77-78`) | Met, but causes G-1 |
| Independence and choices (item 3) | `exclusiveFlags` per `GameplaySession`; props come from the player's own `j.flags` (`app.js:204`) | Met; no simultaneous-choice test exists |
| Leaving (item 4) | `Forget()` (`:100-103`); per-player checkpoints | Met; no test leaves mid-fight or mid-channel |
| No duplicate rewards | `SharedKill` returns false if the player's own hit already scored the kill this tick (`:125`) | Same-tick case met; repeats after the return are **not** (G-1) |
| No party system (ruling a) | The `Shared.Party` field (`:23`) and the comment "The party wades in" (Proof.cs:87) are a contributor list, not a party system | FIX: rename to `Contributors` |
| Partner on a different step cannot see the enemy | `Active()` gates visibility | Permitted by §8.1's shared-boss row (M45 visibility). No change |

**Tests to add** (Proof.cs has only the case where all N players are on the same step, :79-115):
1. A partner on an earlier step, present at the kill, gets no credit and later completes the step alone.
2. A partner who already holds the kill cannot fight or loot the returned enemy; unclaimed loot survives.
3. A jam cut and leaner notch or back-cut done together credits both players exactly once; a player who is not on that step still has to do it.
4. A shared flock scatters for both players.
5. Two players pick different holder choices at the same moment and see their own props.
6. A partner disconnects mid-fight and mid-channel; the other finishes alone; the leaver resumes at their own step.
7. The same tick contains an own-kill and a `SharedKill`.
8. Reconnect after a layout edit (G-4).
9. A sprinting flock approach warns (G-3).

## P5. Geography (ruling d)

Approved inputs: `lowmark_controls.json` (settlement xy, routes; crossings policy "Flag water intersections; no bridge, ford or runtime navigation invented"); POI P01/P04/P05/P25/M04; TC-13 and TC-19.

| Element | Prototype | Versus source | Class |
|---|---|---|---|
| Greyharrow core | (3134, 751), `greyharrow/layout.py:74` | Matches controls (0.9069, 0.2444) | OK |
| Town bridge | 28 m east of the flagged crossing, with a walkable deck (`layout.py:7-8,113`). `routes.py:3-6` says structures "stand where the controls file flags a water crossing" | The controls file invents no crossings; the two files contradict each other | PROVISIONAL; FIX the comment |
| Tower (0,45), gatehouse, jetties (26/36,59), boom, ice house, barracks, palisade | `layout.py:19-48,97-113` | Controls: "Crossing, tower and waterfront still require placement". P25 needs a multi-level interior; only the exterior is built | PROVISIONAL |
| Building count | 28 `BUILDINGS` plus 2 BW cottages ("30 roofs") | Controls ask for 28–50 buildings; bible P05 says micro-settlement; TC-19 (a) is already the Director's | PROVISIONAL |
| BW recovery point | bank(26,22), **radius 160 m**, `all:[BW_started]` (`layout.py:118`), injected at runtime (`Content.cs:325-329`) | Not in production JSON ("awaits zone composition", Architecture Decision L166). 160 m covers almost the whole town (area ±140) | PROVISIONAL; FIX: shrink to the bank stretch |
| BW bank (M04) | Stations along the real branch from (19,76) | "Downstream of Greyharrow docks" is not verified from the data | PROVISIONAL |
| Brookhollow | Frame at (2680, 203) | Matches controls. Shelter on the high street, low lanes below the revetment, reed margin east (+u) of the docks: consistent with P01. Tan-yard not built (not needed by FK). Span about 180 m against the controls' 400–650 m (TC-19 b) | PROVISIONAL |
| Landing frame | Origin is map (2342, 282) | The controls xy (2336.6, 320.3) is 38.7 m away; TC-13 already marks the centre provisional | PROVISIONAL |
| Landing ↔ Brookhollow | The road starts at an invented far-bank slip [4, 24.6] and the ferry lane is gated by `quest_done` (`routes.py:27-35`) | P04: the landing is "a short walk down from the Brookhollow road", and TL opens with the player arriving by that road. The far bank is MAP VERIFICATION REQUIRED (TL §14.4). LowmarkGameplay_Integration L15: "No far-bank destination is invented" | PROVISIONAL under TC-13. Do not promote |
| River between the towns | Hand-placed art river (`routes.py:47-52`, "trial presentation, not hydrology") | Controls reach `lowerbend_to_brookhollow` not used | PROVISIONAL |

No landmark position from the controls file was moved. Bank Walk and Flood Kitchen targets replace greybox coordinates, which is documented.

## P6. Reuse, calibration and schemas (ruling e)

- **Reuse.** `Host.csproj` compiles `CODE/Systems/**` (GameplaySession, tick, sessions, lifecycle, persistence) and `DESIGNS/Networking & Persistence/*.cs`. The 10 Hz loop is `Host.cs:180` (`due+=100`). The JS client is presentation and intent only. New prototype C#: Authority (a PlayableHost counterpart), Resident movement and approach, Nav A* (replacing the Unity NavMesh), Encounters.
- **FIX: build depends on Unity.** The "standalone" build points `DOTNET_ROOT` at Unity's bundled SDK (`tools/build.ps1:5`). It also builds `ResourceNodeRuntimeSystem.cs` from a design-folder file rewritten by `build.py:147-152`. Use a stock .NET 8 SDK. Have the Systems Engineer move a Unity-free resource node system into `CODE/Systems`.
- **PROVISIONAL: calibration constants.** None is approved balance; list them once as prototype calibration: `QuestReturn=60`, leash +12/+2/+1, stride 0.55/0.3 (matches PlayableHost), reach 1.48/1.15, recovery radius 160, `BudgetMs=12`, `MaxJoinsPerTick=6`. The quest numbers are already labelled "provisional playable calibration; not canon-locked balance" (LowmarkGameplay_Integration L10). The Architecture Decision's "40 credits … ruled behaviour" (L152) is correct for the credit rule, but the counts are calibration.
- **Schemas.** LowmarkGameplay.json is checked only by the C# DTO validator (`Data.Validate()`, `Content.cs:310,333`). The host never runs `GameplayContent.schema.json` against the file, and it rewrites target positions and adds respawn regions in memory. The authoritative host also consumes `.work/world.json` (nav, gates, routes, recovery), which has no schema. **FIX:** run the JSON Schema check in `tools/build.ps1`. Mark `world.json` as prototype layout data. Route any adopted recovery region through the Schema & Content Engineer.

## P7. Roadmap

- This work spans Stage 30.2 (input to intent; 30.2.B2 buffering at 10 Hz), 33.1/33.7 (zone layout, encounter pockets), 37 (art) and 39.3 (multiplayer test).
- The roadmap and Phase 1.4 §1 ("Engine Selection — Unity Personal", L11) still name Unity: 30.1.B Unity UI prefabs, 33.1.B Unity Scene, Stage 38 Unity Integration.
- **PROVISIONAL:** add a roadmap note that Three.js with .NET is a parallel candidate track and the Unity baseline stays intact. Revising Phase 1.4 stays with the Director's retirement decision, which is already reserved.
- Stages 24 (quest runtime) and 28 (world simulation) are still open. The prototype uses GameplaySession as its quest runtime; it should not be reported as completing them.
- The current re-entry directive (equipment, economy, gathering design order) is not touched. Do not add resources under "resource growth".

## Decisions that need the Director

1. **L-1:** how quest time windows (M04/EV13) present light under ruling (b). Recommendation: option A, a scoped per-player overlay while the window is active.
2. Already open and not new: TC-19 scope for Greyharrow and Brookhollow; TC-13 Landing far bank and the road relationship. Everything else above is FIX or PROVISIONAL.
