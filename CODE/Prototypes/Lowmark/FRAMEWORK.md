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
| `spots`, `overview` | Debug inspection only (`?debug`): landmark list `[label, x, z, text, plate?]` and the overview camera. Players use the approved controls: left-click walk, Shift sprint, right-drag camera, wheel zoom, E, Escape. |
| `climate`, `reach`, `haze(x,z)`, `shadowAnchor` | Location atmosphere: a preset name from `core/atmosphere.js` `CLIMATES` or a full preset object, blended by distance from the area over `reach` metres (default 90) with the open vale between towns; `haze` raises density toward the preset's `near` value; fixed shadow frustum. Light never follows quests, progression or a clock. |
| `show()`, `hide()`, `dispose()` | Residency transitions. |

Shared libraries: `kit/` (geometry accumulators, creatures, architecture and
props kits), `core/terrain.js` (materials, tiles, tracks, ribbons),
`core/verge.js` (hedgerows and verges along every road).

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
