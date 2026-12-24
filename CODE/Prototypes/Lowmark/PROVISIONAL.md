# Provisional register: Lowmark prototype

Nothing listed here is approved geography, canon or balance. Each entry is a placement or value this prototype needs in order to run. It stays provisional until the Director, or the owning specialist for content and data, adopts it. Source of the audit: the reconciliation of 23 December 2026 against the Master Assistant Protocol, Phase 1, the roadmap, the approved schemas, the CDR rulings, `lowmark_controls.json`, the POI requirements and the Terrain Narrative Conflict Register.

## Geography (Director ruling 2026-12-23 (d))

No mapped landmark from the controls file has been moved.

| Element | Prototype placement | Approved source | Status |
| --- | --- | --- | --- |
| Greyharrow core | (3134, 751) | Matches the controls file | Matches |
| Greyharrow town bridge | 28 m east of the flagged crossing, with a walkable deck (`locations/greyharrow/layout.py`) | The controls file flags crossings and invents none | **Provisional** |
| Greyharrow bell tower, gatehouse, jetties, winter boom, ice house, barracks, palisade | `locations/greyharrow/layout.py` | Controls: "crossing, tower and waterfront still require placement". The P25 interior is not built | **Provisional** |
| Greyharrow building count | 28 buildings plus 2 Bank Walk cottages | Controls ask for 28–50; TC-19 (a) is open with the Director | **Provisional** |
| Bank Walk recovery point | On the bank, at bank station 26, radius 40 m (was 160 m) | Not in production JSON ("awaits zone composition") | **Provisional** proposal |
| Bank Walk bank stations | Along the mapped branch, from Greyharrow's quay | "Downstream of Greyharrow docks" is not verified from data | **Provisional** |
| Brookhollow extent | Frame at (2680, 203); built span about 180 m | Controls give 400–650 m; TC-19 (b) is open | **Provisional** |
| Whisperflow Landing frame | Map (2342, 282) | Controls xy is 38.7 m away; TC-13 already marks the centre provisional | **Provisional** |
| Landing to Brookhollow road start | Far-bank slip reached by Maelin's ferry, gated by quest completion; the ferry runs both ways after The True Line (Director 2026-12-24) | P04 places the Landing "a short walk down from the Brookhollow road". The far bank needs map verification (TL §14.4), and Integration L15 says no far-bank destination is invented | **Provisional** under TC-13. Do not promote |
| River between the towns | Hand-placed presentation river | Controls reach `lowerbend_to_brookhollow` not used | **Provisional** |

## Calibration (not approved balance; ruling (e))

| Value | Where | Note |
| --- | --- | --- |
| Quest-enemy return after defeat: 60 ticks (6 s) | `Host/Encounters.cs` `QuestReturn` | Mechanism for CDR-6 late arrival. The time is tuning |
| Presence for shared kill credit: leash +2 m (contributor), +1 m (bystander); return check leash +12 m | `Host/Encounters.cs` | Interpretation of "present for the event" |
| Presence for shared work: 6 m from the action's target | `Host/SharedWork.cs` | Same |
| Shared flock scatter reach: twice the flock's alert radius | `Host/SharedWork.cs` | Same |
| Walk 0.30 m/tick and sprint 0.55 m/tick | `Host/Resident.cs` | Matches production PlayableHost (3 and 5.5 m/s), which itself labels speeds fixture tuning |
| Approach reach 1.15 m (action), 1.48 m (attack) | `Host/Resident.cs` | Fixture tuning |
| Path planning budget 12 ms per tick; at most 6 joins per tick | `Host/Authority.cs`, `Host/Host.cs` | Engineering limits |
| Location climates and their 70–110 m transitions | `core/atmosphere.js`, each `location.js` | Delegated art direction |

## Data ownership

- **Shared actions.** The list of shared actions (`shared` in `locations/greyharrow/layout.py`) is prototype layout data. Adopting it means an additive content-schema field, which belongs to the Schema & Content Engineer.
- **`world.json`.** This is prototype layout data with no schema. The production quest content is schema-checked on every build (`tools/validate.py`).
- **Prototype C# seams.** `Host/Encounters.cs` and `Host/SharedWork.cs` extend the production `GameplaySession` through a partial class: shared enemy state, shared kill, shared action and shared flock. These are prototype seams owned by the Systems Engineer. A production version needs an explicit world-authority interface and parity tests.

## WS2 movement and combat tuning (provisional, Systems Engineer, 23 Dec 2026)

Calibration for the Director's playtest fixes (pursuit, leash, roaming, hit chance, run energy, open land). None is approved balance; all are prototype values in `Host/` or `layout/`.

| Value | Where | Note |
| --- | --- | --- |
| Run energy 0-100: drain 100 per 90 s of running (0.111/tick), x1.5 while carrying a load; refill 100 per 60 s walking or standing (0.167/tick) | `Host/Resident.cs` | Phase 1.3 §1 amendment: "generous values". No item weights exist, so the carried load stands in for weight |
| Roles by family: shallows vermin Aggressive, Marsh Fen Goose Defensive, Furrow Boar Passive; unknown families Aggressive | `Host/Encounters.cs` `RoleOf` | From the encounter requirements; not a content field (schema is strict) |
| Threat radius: Aggressive = authored leash; Defensive = authored range + 0.5 m; Passive none | `Host/Encounters.cs` | Measured from spawn. Authored `boundaryTarget` territories still apply |
| Maximum range from spawn: Aggressive leash + 8 m, Defensive leash + 1 m, Passive leash + 10 m; target out of reach 3 s also leashes | `Host/Encounters.cs` | Then walk home at 3 m/s and recover full health |
| Roaming box half-size: Aggressive 2.5 m, Defensive 1.5 m, Passive 4 m; roam 1.2 m/s, pause 4-10 s; only when a player is within 40 m | `Host/Encounters.cs` | |
| Chase 3.2 m/s (walk 3, run 5.5); strike resolves within reach + 0.8 m | `Host/Encounters.cs` | Walking away does not escape; running to the leash does |
| Hit chance: player accuracy 20 + 4 x Melee level, player defence 16 + 4 x Melee level; enemy accuracy = defence = 8 + 2 x authored damage; uniform rolls, hit if accuracy roll > defence roll | `Host/Encounters.cs` | Caelmor values from existing stats; RuneScape roll structure only. Novice: about 56% against a boar, 68-76% against vermin; vermin hit a novice 24-33%, the boar 48% |
| Armour mitigation: damage x 100 / (100 + armour), at least 1; armour 0 for everyone until equipment exists | `Host/Encounters.cs` | Placeholder for Phase 1.3 material mitigation |
| Auto-retaliate default on | `Host/Resident.cs` | Setting persists |
| Path search wall-clock budget 15 ms per search; timed-out searches retried up to 8 ticks; enemy local routes 2,500 nodes / 4 ms | `Host/Nav.cs`, `Host/Resident.cs` | Engineering limits (spread 60 worst path was 230 ms) |
| Nearest-walkable snap radius 16 m; up to 3 fallback points back along the click line | `Host/Nav.cs`, `Host/Resident.cs` | |
| Open land: 34 m each side of both far-bank roads; water + 1.2 m dry margin, regional slope over 0.7 and the Landing river keep-out refused | `layout/routes.py`, `Host/World.cs` | Verge tree trunks are solid: `layout/verge_trunks.json` (client export), +0.25 m clearance, trunks within 1.5 m of a quest point, gate, spawn or waypoint, or near a route, dropped |

## WS3 people and NPC life (provisional, 23 Dec 2026)

Calibration for the Director's notes on people: NPCs were static, figures needed refinement, the cape was rigid, and Brookhollow walkers teleported, slid and stuck. Every value here is a prototype value, and none changes a quest rule, a saved field or a schema.

Reference, read first: on the OSRS wiki, each NPC has an invisible square round its spawn (its wander radius). It picks a tile inside, walks there and repeats. It stops walking in combat or while interacting, and constantly faces the player during dialogue. Stationary NPCs have a radius of 0. Caelmor follows that structure with its own values and art.

| Value | Where | Note |
| --- | --- | --- |
| Hidden roaming box per placed quest/resident NPC: half-size 2.5 m by default; camp epilogue people 1.6 m, Ansel 1.8 m, Maelin at the footing and Brookhollow Nan 2 m, Tamsin 3 m, the bank households 1.2 m, the kitchen households, crew and family 0.9-1 m | `Host/Wander.cs` `Boxes` | Host ticks; the live position is the target's position for every reader (reach, sight, views), as with enemies |
| Walk 1.1 m/s (0.11/tick); stand 4-13 s between walks; goals must be walkable with 0.35 m clearance, and a clear straight line on the 20 cm collision grid, or a bounded local route (at most 3 × box + 2 m) for posts in narrow places | `Host/Wander.cs` | Never through walls, props or trunks (proof: every step is a clear straight line) |
| Hold: stop where they stand while any player is within 3 m, walking to them, in their dialogue, or channelling an action at them | `Host/Wander.cs` | Clients turn a stopped person to face a player within 3.6 m (`core/net.js`) |
| Return to post: while a player within 30 m has a non-dialogue action at the person on offer (inspect, channel), they walk home and stay | `Host/Wander.cs` | Checked every 10 ticks |
| Simulated only while a player is within 40 m; otherwise back at the post | `Host/Wander.cs` | |
| A player walking to a person who has moved re-plans up to 4 times before the action fires | `Host/Resident.cs` | Reach rule (2.3 m, `GameplaySession.CanUse`) unchanged |
| View lists a roaming person at their post; live positions go in the frame's additive `np` [id, x cm, z cm] within 24 m (on change), `ng` for those who left | `Host/Host.cs`, `core/net.js` | Keeps the view from being resent every tick; additive, old clients ignore it |
| Client walkers: Brookhollow street, back-lane, wader and dock people and Greyharrow routed residents walk the location's own walkable record (walk rects minus nav blocks, 0.3-0.35 m margin); blocked route segments get a detour point or the route ends | `kit/crowd.js` `walkable`, `Walker`, `cleanRoute` | Speeds 0.7 (waders) to 1.25 m/s; legs follow measured speed (`core/anim.js figure`) |
| Brookhollow walker culling: up to 9 within 44 m (hysteresis 11 / 50 m); a walker appears or disappears only outside the camera frustum or beyond 46 m; hidden walkers keep walking | `locations/brookhollow/location.js` | Fixes the pop and teleport |
| Cloth: verlet cape, hood, dress skirt, coat tails and apron; stepped within 28 m of the player, every other frame beyond 12 m; settled once for posed and baked figures | `kit/figure.js` | About 0.35 ms per frame at the Landing on the review machine |

People who stay put on purpose:

| Who | Why |
| --- | --- |
| Dace (crossing) and Dace (high landing camp) | Seated at the crew fire. His scene is the bandaged deckhand by the fire, and his option is "Sit by the fire". He keeps his authored facing |
| Greyharrow gate watch (post at the gate) | A sentry at his post; his partner patrols the gate line |
| Greyharrow ice poler | Works a pole from the deck in place |
| Greyharrow sitter, and Brookhollow households that queue, sit, kneel, wait at doors or work the slip | Posed and baked, for draw-call cost. They have varied postures (`kit/crowd.js pose`) and their own clothes |
| Brookhollow skiff polers | Row their loop on the water, not on foot |

## Combat and progression foundation (23 December 2026)

Model, formulas and XP rules are the Director's CPF Section 10 rulings, read from `combat`, `skills`, `items[].equipment`, `enemies[].stats` and `.behaviour`, `banks`, `bankRules` and `death` in `LowmarkGameplay.json`. The values below are host choices that the content does not set yet. RuneScape reference (pre-EoC): accuracy roll against defence roll, equipment bonuses per style, hitpoint regeneration over time, the bank and deposit box, and the item-retention rule on death (keep the 3 most valuable, the rest on a grave/pile for a limited time). These are translated into Caelmor's values and are not copied.

| Choice | Where | Note |
| --- | --- | --- |
| Bank points: Brookhollow bank at `fk_stores` +1.2, +1.2 m; Landing deposit chest at the crew fire +1.6, -1.2 m; any other bank at its location anchor (Greyharrow) | `Host/Progress.cs BankPoint` | Placeholders until the bank props are placed in the world |
| Health regeneration: starts 8 s after the last combat; full health in 4 minutes of rest | `Host/Progress.cs RegenDelay, RegenFullTicks` | Resting by the fire is not implemented |
| Eating: 1.8 s between bites; eating delays your next swing by 1.2 s | `Host/Progress.cs FoodTicks, FoodAttackDelay`, `Host/Host.cs Ate` | Food heal values were rescaled to the 40-HP base (see content changes) |
| Ammunition: one arrow per shot, and only arrows that match the bow | `Host/Progress.cs SpendAmmunition, Bonus` | No arrow recovery yet |
| Death ranking: each unit of a stack counts separately; worn items rank ahead of the bag at equal value; unvalued items rank last | `Host/Progress.cs Died` | `death.stackCountsAsOne` is not set in content. The crew hatchet has no value, so it goes to the pack |
| A character has one live recovery pack. Dying again before reclaiming moves the earlier pack to the recovery keeper | `Host/Progress.cs Died` | Nothing is ever dropped. Proven by the 12-death proof |
| The pack's 15 minutes count play time only (paused offline). It then moves to the keeper | `Host/Progress.cs AfterCommit` | `death.recoveryPackMinutes` |
| Keeper reclaim is free at any respawn point (default respawn and `respawnRegions`) | `Host/Progress.cs ClaimKeeper, KeeperPoints` | No fee is set in content |
| Quest combat XP goes to the equipped weapon's style unless the player picks a skill (`questskill`) | `GameplayProgression.cs CombatQuestSkill`, `Host/Progress.cs SyncQuestSkill` | |
| An enemy that cannot reach its attacker for `behaviour.unreachableTicks` (default 30) walks home, cannot be damaged on the way and heals in full | `Host/Encounters.cs` | Anti safe-spot. The maximum-range leash is unchanged |
| Bank: 400 distinct stacks; everything stacks in the bank; a deposit chest refuses withdrawals | `Host/Progress.cs Deposit, Withdraw` | |

## WS4 onboarding, cutscenes and the crossing (provisional, 23 December 2026)

The instruction steps, reminder lines, cutscene captions and crossing texts are data in `LowmarkGameplay.json` (`instructions`, `cutscenes`, `crossings`). New lines in them are narrative proposals (see `research/onboarding_ws4.md`), not canon. RuneScape reference (pre-EoC Tutorial Island): titled hint panel, tracker, hint arrows, tabs revealed as taught, a skip with confirmation and a warned point of no return with a travel scene. Translated, not copied.

| Choice | Where | Note |
| --- | --- | --- |
| New-player spawn moved from the high landing to (-14, -15), up the road from the argument | `locations/whisperflow/layout.py` | So the first walk is down into the stalled crossing (TL opening). Proven legal and reachable |
| Crossing lands the player at the route's far end (4, 24.6), where the Brookhollow road starts | `Host/Lessons.cs Land`, `crossings[].route` | **TC-13**: the far bank is not map-verified. Do not promote |
| A player who has crossed and then dies on the far side is set down at the far slip, not at the Landing's default respawn; one who dies inside the Landing (open again after the tutorial) wakes there, unprotected | `Host/Lessons.cs KeepCrossed` | The Landing's respawn is never a free ride back over the river. A far-bank respawn region in content would replace this |
| The ferry lane is shut to walking at all times; the crossing happens only as Maelin's cutscene | `Host/Lessons.cs LaneNotice`, `Host/Resident.cs Shut` | Tools that walked the lane (`bench.mjs`, `film.mjs`, `hitch.mjs`, `netbots.mjs`, `seedmany`) now cross with the `cross` op or stay on one bank |
| Cutscene camera offsets and shot lengths | `cutscenes[].shots` | World (x, up, z) metres from the shot's anchor. Values chosen by eye in browser rounds |
| Cutscene light presets `nightcamp` and `firstlight` | `core/atmosphere.js CLIMATES` | Used only while a scene plays (lighting ruling). Never a place's light |
| The Landing's access entries: MQ12 Beat 4 (live once that quest exists), ME01, ME08 and the MQ2 Beat 0 / Act I barks (each live once its content exists), and `landing_after_true_line` (live: flag `quest_done`) | `crossings[0].access` | **Ruled 2026-12-24 14:43Z**: the post-tutorial Whisperflow content stays at the Landing, so the Landing is open by the ferry after The True Line. The tutorial is not repeatable: no lessons, tutorial cutscenes (`Resident.PastTutorial`), True Line stages or protected death after the crossing (proven by `ws4`) |
| Optional steps (hunting, firewood, cooking, eating) can be passed by carrying on | `instructions[0].steps[].optional` | Soft guidance, as Tutorial Island's lessons recommend |
| Deposit chest lesson (step 21 of 28, first at the camp in S09, before the optional food chain): open, deposit, take back out; the Landing chest gives things back only while learning (`banks[].withdraw: duringTutorial`, additive) and is deposit-only after The True Line; chest option reads "Open" while learning | `instructions` step `bank`, `banks[landing_deposit_chest]`, `Host/Progress.cs CanWithdraw` | **Ruled 2026-12-24** (teach it in the tutorial). Never blocks: the step closes when the stage moves past S09. Supersedes CPF D8's "none during the tutorial" |
| Arrival and the crossing scenes need a character (profile); automated runs without `?ui` skip creation and so skip scenes | `Host/Lessons.cs LessonTick` | Proof drives the profile itself |

## WS5 first-time playtest fixes (provisional, 24 December 2026)

RuneScape reference (pre-EoC): Tutorial Island's hint arrow moving from object to object, the quest journal (done steps struck through, the current step plain), the chatbox echo of spoken lines, single-target first fights, and the run orb taught early. Translated, not copied. Sources noted in `research/onboarding_ws4.md`.

| Choice | Where | Note |
| --- | --- | --- |
| Pick cylinders per kind: NPC 0.6 x 1.95 m, enemy 0.85 x 1.2 m, post 0.55 x 1.9 m, cart 1.7 x 1.9 m, camp 2.6 x 0.7 m and others | `core/net.js PICK` | Chosen by eye. They move with the drawn figure |
| Footing creatures come one at a time (silt2 after silt1, silt3 after silt2, leech after silt3) | `LowmarkGameplay.json targets[].all` | The first fight is a single fair opponent |
| Aggressive enemies do not engage a player who is still in the tutorial | `Host/Encounters.cs` (`Learning`) | They still fight back when attacked |
| The carry step points at the next load, then at the camp drop zone (ring, pulsing fill, "Set down" label) | `instructions` carry step `arrow[].when`, `core/feedback.js carry` | Drop zone radius 2.2 m |
| Escape stops a channel or fight but keeps a carried load; no "You stop" line | `Host/Resident.cs Intent` type 4 | |
| With lessons off: a compact "Your task" tracker and a minimap quest flag at the current target | `Host/Lessons.cs LessonView`, `core/ui/lessons.js`, `core/ui/minimap.js` | |
| A person with no authored reminder names the current objective | `Host/Lessons.cs` reminder fallback | Generic line built from the stage objective |
| Solo kills read "You defeat the X."; geese and other creatures lie for 30 s, then sink away | `Host/Encounters.cs SharedKill`, `core/anim.js` | |
| Run is taught right after walking | `instructions` run step | The 60 s refill (`RegenPerTick` 100/600) is unchanged |
| Camera pull-in never closer than 60% (55% in the towns); it eases in fast and out slowly; a house in the way loses its roof; trunks near the line of sight fade | `locations/*/location.js lens`, `core/app.js`, `core/verge.js` | |
| The weathered post disappears once picked up; the new yellow post stands at its target; the shallows at the footing are drawn as water; the river's reading is a welling of water with rings | `locations/whisperflow/` | `present: post_found` |
| **Training boars, approved wildlife** (Director 2026-12-24: "naturally situated wildlife away from the road"): three respawning furrow boars (`verge_boar1`-`3`, respawn 300 ticks, passive, roaming their 4 m box, harvestable) in the field margin under the tree line south-east of the Brookhollow road, world (103, 209.5), (107, 206), (103.5, 204): 22-28 m off the road, about 40 m short of the west gate | `LowmarkGameplay.json` (ids starting `verge_boar`), `locations/brookhollow/layout.py` points | The spot is approved; the exact coordinates stay provisional geography with Brookhollow's extent (TC-19 (b)). The foundation proof trains here |
| A labelled enter action (for example "Wade into the shallows") is offered as a walk-there option on the target | `Host/Resident.cs Options` (`op="move"`), `core/app.js` | The session still triggers the action on arrival within 2.3 m |
| A defeated enemy that can still be harvested stays listed (`dead`), lies in place and stays pickable | `Host/Resident.cs Nearby`, `core/net.js`, `core/anim.js` | It sinks once nothing is left to do |
| With lessons off, the tracker and flag skip steps whose completion is client-only (camera, zoom, minimap, journal, tabs) | `Host/Lessons.cs LessonView` | Otherwise the flag never appeared after a skip |
| The minimap quest flag is drawn 1.7x larger | `core/ui/minimap.js` | Readable at a glance |

