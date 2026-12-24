# Lowmark location framework

Experimental Three.js client and standalone .NET host for the connected Lowmark
Vale trial. Not a production engine decision. Read with
`00_ADMIN/Reference/Caelmor_Architecture_Decision.md`.

## Adding a location

A location is one folder under `locations/<id>/`. Nothing in `core/`, `Host/`
or `layout/` names a location.

1. `layout.py` exports `layout(L)` returning the location's data: id, name,
   frame (`L.settlement_frame(east, north)` from mapped Lowmark coordinates),
   area, residency distances, quests, the quest flags the client presents,
   navigation (`areas` with walk rectangles, blocks, decks, water, or a
   `mask`), quest target points, waypoints for the route graph, gates and any
   `client` data the module needs. Roads and rivers that join locations live
   in `layout/routes.py`.
2. `location.js` exports `default function create(ctx)` returning hooks.
3. `py layout/build.py` writes `.work/world.json` and `.work/world.bin`. The
   host and the client both read that file. `./tools/build.ps1` also compiles
   the host.

**Open land and solid trees (WS2).** `world.json` `open` makes the land beside
the far-bank roads walkable for the host (minus water, steep ground and the
Landing river keep-out) and lists solid tree trunks. The trunks come from
`layout/verge_trunks.json`, an export of the client's `core/verge.js`
placements. `layout/build.py` drops any trunk near a quest point, gate, spawn,
waypoint or route, and adds 0.25 m of clearance. Regenerate the export whenever
`core/verge.js`, the roads or the rivers change. With a host running, run
`TRIAL_RUN=test LOWMARK_PORT=<port> ID=<guid> node tools/trunks.mjs` (writes
`layout/verge_trunks.json`; it runs `core/verge.js` in its trunks-only mode,
the same draws the client makes, so the same trees) and then `py layout/build.py`.

## Client contract (`location.js`)

`ctx` gives: `def` (the layout record), `frame` (`world(u,v)`, `local(x,z)`,
`group(name)` for a Three group in the location frame), `world` (composed
ground, water, seat and road queries), `rng`, `materials`, `water(silt)` for a
registered water material, `time`, `make` (character kit), `pool` (shared light
pool), `atmosphere`, `cam`, `renderer`, `scene`, and getters `live` (network
state) and `player`.

Every hook is optional.

| Hook | Purpose |
| --- | --- |
| `build()` | Generator. Yield between costly steps; return the location's root group. Residency slices it across frames. |
| `floors`, `lights` | Raycast floors and light-pool requests, enabled only while the location is resident. Never add Three lights directly: the light count must stay fixed. |
| `grade(x,z,base)` | Reshape the shared ground inside the area (streets, plateaus, quays). |
| `surface(x,z)` | `{h, w}` for a location with its own authored terrain mesh (the Landing panel). |
| `water(x,z)` | Local water level (flooded lanes). |
| `seat(x,z)` | Walk height on decks and floors; `undefined` defers to the ground. |
| `shade(x,z,h,color,road,river)` | Tint the shared terrain (fields, yards, trodden ground). |
| `wild(x,z)` | `false` where verge vegetation must not grow. |
| `distance(x,z)` | Residency distance when the area rectangle is not right. |
| `update(t,dt,focus,cam)`, `lens(focus,cam,still)`, `beforeRender(r,cam,t,still)` | Per-frame work while resident. |
| `present(flags)` | Show quest consequences. `flags` is the set of presented flags. |
| `actor(a)` | Visual for a server actor: an object, `null` to hide, `undefined` for the default. |
| `spots`, `overview` | Debug inspection only (`?debug`): landmark list `[label, x, z, text, plate?]` and the overview camera. Players use the approved controls: left-click walk or first option, right-click options, Shift or the run orb to run, right-drag camera, wheel zoom, E, Escape. |
| `climate`, `reach`, `haze(x,z)`, `shadowAnchor` | Location atmosphere: a preset name from `core/atmosphere.js` `CLIMATES` or a full preset object, blended by distance from the area over `reach` metres (default 90) with the open vale between towns; `haze` raises density toward the preset's `near` value; fixed shadow frustum. Light never follows quests, progression or a clock. |
| `show()`, `hide()`, `dispose()` | Residency transitions. |

Shared libraries: `kit/` (below), `core/terrain.js` (materials, tiles, tracks,
ribbons), `core/verge.js` (hedgerows and verges along every road).

## Libraries (`kit/`)

Procedural, location-neutral building blocks. A location keeps its own
construction idiom (Brookhollow's timber frames in `buildings.js`, Greyharrow's
stone in its own modules) and composes these. New exports are added beside old
ones; existing signatures do not change.

| Module | Provides |
|---|---|
| `geometry.js` | `Acc` vertex-colour triangle accumulator. |
| `finishes.js` | Shared surface materials (`finishes().M`), `seeded`, `canvasTexture`, `atlas`, and `lamps(night)` for lamplit glass. |
| `shore.js` | Curvilinear shore skin along rivers through the `surface` hook, plus depth-edged river water for segments a location claims with `ownsWater`. |
| `glass.js` | Window glass that follows `atmosphere.night` (dark by day, lamplit at night), handed to a location's Meshers. |
| `mesher.js` | `Mesher` transform-stack builder (box, span, lathe, quad, rope) merged per finish; `Clusters` merges many built groups per material per key (one mesh per material per district). |
| `masonry.js` | Stone and timber architecture parts: `wall`, `quoins`, `windowFill`, `doorFill`, `frame`, `gable`, `roof`, `chimney`, `stair`, and the spec-driven `building()`. |
| `props.js` | Barrels, crates, sacks, baskets, carts, benches, ladders, lanterns; household goods (chairs, tables, chests, bedrolls, bundles), sandbags, flood boards, braziers (return the flame foot), skiffs, lantern posts (return the lamp), washing lines; `woods`/`cloths` palettes. |
| `lights.js` | `flicker()` for LightPool requests; `glowPoints()` lamp halos that follow `atmosphere.night`; `flames()` instanced camera-facing animated flames; `Smoke` billboard columns; `contactShade()` ground darkening under buildings. Real lights still go only through LightPool requests. |
| `water.js` | `stillWater()` flood/pond shader registered with `atmosphere.waters`; `WaterFeed` lamp mirrors and ripple rings; `wetness()` wet-margin weight for `shade()`; `tideBand()`/`tideMesh()` tide marks on walls; `hullRings()` waterlines on boats; `contactFoam()` shader foam only along contact edges (posts, hulls, walls, debris); `wrack()` caught flood debris (split planks, staves, straw) that returns its foam footprint. Lamp mirrors are thin wave-broken streaks, clamped and faded from the lamp foot. |
| `figure.js` | The shared human (`make`, `human`, `traveller`, `named`): one closed head surface with the nose, brow and chin shaped into it; ears, hair, beards, caps, kerchiefs and hoods fitted to it; hands with a palm, fingers and thumb joined at the wrist; a mantle yoke the cape hangs from; cloth drapes. One shared material; rig part names are what `core/anim.js` and `crowd.js` drive. |
| `crowd.js` | `bake()` / `bakeZones()` merge posed figures; `dress()` per-figure clothing palettes; `pose()` (sit, ground, kneel, crouch, warm, fold, hold, shoulder, reach, lean, slump, child); `route()` waypoint walkers. |
| `trees.js` | `crown`, `roots`, `riverTree`, `log`, `stump`. |
| `creatures.js` | `creature(id)` small animals (geese and the like). |

## Host contract

The host reads the same world file. `Host/Content.cs` places quest targets
from layout points; `Host/Nav.cs` builds collision from each location's
navigation record and joins locations through route corridors and a route
graph. Gameplay rules come from the existing C# gameplay session and the
production quest JSON. Shared encounters are in `Host/Encounters.cs`.

## Checks

* `./tools/host.ps1 -Run bench proof`: plays all three quests across the world
  and restores them from checkpoint.
* `./tools/host.ps1 -Run bench coop 4|churn 120|spread 300|graph`.
* `node tools/look.mjs <dir> [views]` against a running host for review stills.

## Presentation pipelines

Client-only layers over the existing gameplay. The host frames and journal
(`core/net.js`) are the only source: none of these modules decides an outcome,
moves an actor on the server or adds a gameplay rule. Each is one core file;
nothing in them names a location.

* **Residency upload (`core/residency.js`).** Programs are compiled against a
  render target, as the finishing pass draws, one mesh per distinct material
  and at most one new program per frame (a burst of links stalls the driver
  even with parallel compile). A streamed location is staged only once its
  programs are linked, and before it is shown: its meshes are drawn a batch
  per frame (starting at 8 meshes, halving after a batch over 30 ms, up to 32
  meshes, 3 MB and 2 new textures) into a 1×1 target on a private layer, then
  the group's visibility flips. Parking and dropping queue their buffers, and on drop the
  materials and textures no longer drawn elsewhere, for disposal at 120 per
  frame. Terrain tiles and verge groups go through the same staging, one per
  frame. A hidden specimen of each creature keeps their programs warm. A
  point light found inside a location group is moved into the LightPool, so
  hiding a location never changes the scene's light count (which relinks
  every lit program). Figures for people and travellers are built one per frame.
* **Animation (`core/anim.js`).** `figure(o, t, dt, cues)` drives a
  `make()` figure's authored tick from its measured speed. The gait cycle
  covers two step lengths, and the planted foot moves back at exactly the
  ground speed, so feet stay planted at walk 3 m/s and run 5.5 m/s. The run is
  upright: the hip stays near standing height, the stance sits ahead of the hip
  at touch-down and behind it at toe-off (where the heel lifts), half the cycle
  is in the air, the heel kicks up behind before the knee drives through, and
  the arms pump against the legs. It adds breathing, a slight lean from the
  hips at a sprint, work (channelled action), guard (enemy in reach), strike and
  recoil. `creature(o, t, dt, cues)` gives breathing, trot, windup
  crouch, lunge, hit recoil and flash, and the defeat fall. Cues come from
  `net.js` view differences: enemy health drop (hit), player health change
  (hurt), windup start, an engaged enemy leaving the view (defeat), `w` ticks
  (channel). Location-owned actors (`userData.owned`) keep their own animation.
* **Audio (`core/audio.js`).** WebAudio synthesis, no recorded assets; starts on
  the first click or key, quiet by default, M or the Sound button mutes and the
  choice persists. Footsteps fire on the figure's footfalls and are voiced by
  footing: a location may answer `footing(x, z)` with `road`, `stone`,
  `boards`, `grass` or `water`; otherwise water, decks, own terrain, paving,
  road or grass is inferred. The river bed follows the distance to water. Beds
  are keyed by the climate preset name the location already uses for light
  (`vale`, `landing`, `floodcloud`, `plateau`; a climate object may name one
  with `sound`), blended by the same weights; a murmur rises with the people in
  view. Cues: action start and finish, strike, hit, hurt, heal, windup,
  defeat, journal progress, notice, click.
* **Interaction feedback (`core/feedback.js`).** One fixed set of meshes and a
  pool of DOM elements: walk-destination ring (cleared on arrival), a hover
  outline round the hovered thing's own shape (an inverted hull sharing each
  mesh's geometry; props in merged location meshes are outlined inside their
  pick cylinder; a ground ring only for a marked zone with nothing to outline)
  and pointer cursor for anything the journal offers or any enemy (clicking it
  chooses it like its tag), enemy reach ring within 8 m, windup telegraph (a
  red fill growing to the strike reach as the windup runs out), channel
  progress ring above the player, floating numbers for server health changes,
  and a hurt vignette.
* **Front screens (`core/ui/front.js`).** Title with a display-name login (no
  password or account; the host cookie is the identity), a loading screen with
  progress and tips while locations build and the land streams, and character
  creation once for a new character (host `me.create`) over a live close view of
  the player's figure. Automated runs skip them unless `?ui`.
* **Appearance (`core/ui/look.js`).** Dresses the existing traveller rig from the
  host look array (frame, skin, hair style and colour, mantle, breeches, boots)
  by repainting its vertex colours; hair styles add pieces on the rig's own
  material, so no shader program is added. Peers are dressed from `pl`.
* **Interface (`core/ui/hud.js`, `minimap.js`, `dialogue.js`, `icons.js`,
  `style.js`, `hudart.js`, `iconsmith.js`).** Painted oak, fieldstone, bronze
  and vellum surfaces generated once at start (`hudart.js`); item, tab and skill
  icons rendered from 3D models offscreen and cached (`iconsmith.js`), with the
  drawn icons as fallback. Minimap (the world rendered from above once per 48 m square on
  a quiet frame, with dots, quest starts, click to walk and a compass that faces
  north), health and run orbs, a tabbed side panel (inventory slots with drawn
  icons and drag to swap, worn equipment, skills, quest list with a journal
  window, settings with sound, controls and log out), the chatbox for game
  messages, hover text with the first option, the right-click menu (options,
  Walk here, Examine, Cancel) and the dialogue box with the speaker's own head
  drawn live into its window. No floating labels. Explore, Overview, F3 (WASD),
  I, O and the debug action list exist only with `?debug`.
* **Wielded item (`core/wield.js`).** The main-hand item drawn in the right
  fist of this player (view `gear.main_hand`) and of peers (`pl` entry 4).
* **Probes.** `tools/hitch.mjs` moves a camera ghost along the journey to time
  every frame (phases and residency events around long frames);
  `tools/smoke.mjs --towns` visits every location; `bench.mjs journey` records
  long frames with their phases.

## In-game viewer (`tools/eye.mjs`, `tools/eye-mcp.mjs`)

A persistent browser session on a running host for looking at and playing the
game between steps (Director, 12/24). Commands, one per line, as words or JSON
`{"cmd", "args"}`; each prints one JSON result line.

    TRIAL_RUN=test LOWMARK_PORT=<port> node tools/eye.mjs [commands.txt]   # or commands on stdin

| Command | Does |
|---|---|
| `open [?query] [id=<guid>] [size=WxH]` | Fresh identity (or a seeded test guid); `?auto` (default) skips the front screens, `?review` hides the HUD |
| `goto <loc \| x,z \| loc:u,v> [ghost]` | Walk there on the server path (waits for arrival); `ghost` moves only the camera |
| `plate <loc\|world> u,v,y,dist,yaw,pitch[,fov]`, `plate off` | Fixed review camera, as `tools/look.mjs` |
| `camera yaw,pitch,zoom` | Gameplay camera (`-` keeps a value) |
| `click`, `rightclick`, `hover <x,y \| entity id or name>` | Mouse at a screen point or a thing in view; hover returns the hover text |
| `menu <text>` | Choose an entry of the open Choose option menu |
| `key <Key>`, `type <text>`, `wait <ms \| settle>` | Keyboard and waits |
| `shot <name> [x,y,w,h]` | PNG to `.work/eye/<name>.png`, optionally cropped |
| `state` | Position, quest stage, open panel, hover text, open menu, camera, nearby things with options and screen points |
| `eval <js>` | Inspection only |
| `quit` | Close |

`tools/eye-mcp.mjs` is a stdio MCP server (JSON-RPC 2.0, `tools/list` and
`tools/call`, no dependencies beyond playwright-core) with the same commands as
tools `eye_open`, `eye_goto`, `eye_camera`, `eye_click`, `eye_rightclick`,
`eye_hover`, `eye_menu`, `eye_key`, `eye_type`, `eye_wait`, `eye_shot` (returns
the image), `eye_state`, `eye_eval`, `eye_quit`. It is not registered anywhere.
To register it for Claude Code (project scope, against a test host on 4395):

    claude mcp add caelmor-eye --scope project -e TRIAL_RUN=test -e LOWMARK_PORT=4395 -- node CODE/Prototypes/Lowmark/tools/eye-mcp.mjs

Start the host first (`TRIAL_RUN=test LOWMARK_PORT=4395 dotnet <bin>/LowmarkHost.dll`).
`EYE_HEADED=1` shows the browser window.

## Instructions, cutscenes and crossings (WS4)

Data-driven onboarding that any later quest can reuse. Content owns the words
and conditions (`instructions`, `cutscenes`, `crossings` in
`LowmarkGameplay.json`, shape in `GameplayContent.schema.json`); the host
(`Host/Lessons.cs`) decides; the client presents. RuneScape reference:
pre-EoC Tutorial Island (titled instruction panel, tracker, hint arrows, tabs
revealed as taught, skip with confirmation, warned point of no return with a
travel scene). Structure only; every word is Caelmor's.

* **Conditions (`lessonCondition`).** All listed parts must hold: quest stage
  range (`stageFrom`/`stageTo`, `#complete`), `flags`, `none` (none of),
  `any`, `event` (something the player did: `walk`, `talk`, `examine`, `eat`,
  `equip`, `stance`, `bank`, `run`, `level`, `cross`, and the client-only
  `camera`, `zoom`, `minimap`, `journal`, `tab:<id>`), `items`, `worn`,
  `bankAvailable` (reads `banks[].availability`), `healthFull`, `crossed`,
  `carrying` (WS5: `*` any load, `-` empty hands, or a carry id) and `anyOf`.
* **Instruction sets.** Steps run in order. A step opens when `when` holds,
  is done when `done` holds (or passed if `until` holds), and the first open,
  undone step is current. A step can reveal tabs and orbs (`reveal`), point a
  hint arrow at a quest target, a crossing, a bank, a tab or an orb (`arrow`),
  count progress over flags (`progress`); arrow entries can carry their own
  `when` condition (WS5: the first entry whose condition holds is used, so
  one step can point at the next load, then at the drop zone), stay quiet during a scene or a
  discovery (`quiet`), or be optional (the panel names what comes next).
  `initialTabs`/`initialOrbs` start the interface small. `reminders` give a
  person a conditional line (`Name: line`) when they have no topic. `skip`
  and `death` are the confirmation and the recovery note. Skipping reveals
  everything and keeps the journal. Saved in `extras.lessons` (additive).
* **Cutscenes.** A `trigger` condition plays the scene once per character
  (only with a profile, only inside its `location`). Shots are anchored to a
  quest target (or a scene hook), with camera offsets in world metres, look
  offset, seconds and a caption. `atmosphere` names a `core/atmosphere.js`
  preset used only for the scene (lighting ruling). `scene` calls the
  location's `scene(name, k, data)` hook (the Landing's ferry), which returns
  the camera focus and where the player stands. Frame field `cs`, op `scene`
  ends a skippable scene early.
* **Crossings.** A route whose lane is never walked: the host refuses the
  lane (`closedText`/`laneText`), offers a pseudo-entity `ferry:<id>` with
  Cross and Examine, warns once before the first outbound crossing
  (`warning`), plays the outbound or return cutscene, then sets the player at
  the far or near end. `access` lists who may come back (quest stage, flags,
  `requiresContent`); an entry with `requiresContent` is closed until that
  content exists. A player who has crossed and dies on the far side is kept
  there. Ops `cross`
  (x 1 confirm, -1 not yet), `learn`, `lessons` (0 skips).
* **Client.** `core/ui/lessons.js` (panel above the chatbox, tracker, hint
  arrow over the target, tab or orb, skip and crossing dialogs, recovery
  note), `core/cutscene.js` (letterbox, captions, camera plate, preset light,
  scene hook, Escape or Skip), `hud.js` reveal of tabs and orbs and the
  minimap hint arrow (`minimap.js s.hint`).
* **Proof.** `LowmarkHost.dll ws4` plays a new character through every step
  (including the deposit chest lesson: open, deposit, withdraw), the scenes, a
  protected death, the warning and the crossing, the refused walk back over the
  river, the ferry back to the Landing after The True Line and out again, and
  checks that the tutorial never repeats there: no lessons, no tutorial
  scenes, no True Line stage and no protected death (72 checks).
* **After the tutorial (Director ruling 2026-12-24).** The Landing stays
  reachable by Maelin's ferry once The True Line is done, and shows its settled
  after-state from `quest_done` (the carts gone over, a settled camp; Landing
  `client.settled` in `layout.py`) (access entry
  `landing_after_true_line`). Content entries such as ME01 keep their own
  reasons. A player who has crossed never replays the tutorial's cutscenes
  (`Resident.PastTutorial`). A bank's `withdraw` (`always`, `never`,
  `duringTutorial`) decides whether it gives things back. `tools/validate.py` cross-checks every
  condition, stage, flag, target and access entry.

### WS5 additions (first-time playtest fixes)

* **View fields.** Besides `lessons` {tabs, orbs, flash, teaching, step,
  arrow, quiet, skip, fell, cross, ferry}, the host sends `lessons.track`
  (the current quest stage as title, label, done and of) and `lessons.goal`
  (the world target of the current step) while lessons are off, so the
  client keeps a compact "Your task" tracker and a quest flag on the
  minimap. `carry` {id, load, drop {target, key, label, name, x, z}, lifts
  [...]} lists the carried load, its drop zone and the loads still to lift
  (`Host/Lessons.cs CarryView`); `core/feedback.js carry()` draws the rings
  and the "Set down" label, and `core/net.js` shows the load as a model.
* **Near entries and options.** A `near` entry may carry `dead: true` (a
  defeated enemy with an action still offered, such as Harvest); the client
  keeps it lying and pickable. An option may carry `op: "move"` with `x, z`
  (a labelled enter action offered as a walk-there choice); the client
  sends `move` and the session triggers the action on arrival.
* **Picking.** `core/net.js PICK` gives each entity kind a vertical
  cylinder (radius, height) that moves with the drawn actor; `core/app.js`
  picks the nearest cylinder along the mouse ray, with a 16 px screen
  fallback for small things.
* **Front screens.** The title screen and character creation always show.
  Only `?auto` (or the review mode) skips them; `tools/harness.mjs` and
  `film.mjs` add it. Logout returns to the title screen.
* **Catalogue.** Each quest entry carries `steps` (stage objectives), which
  the journal lists RuneScape-style: done steps struck through, the current
  step plain.
