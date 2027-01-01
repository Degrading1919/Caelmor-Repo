# Lowmark connected world: modular Three.js client and .NET host (trial)

Three inhabited locations connected over real Lowmark terrain:

- **Whisperflow Landing:** the reviewed Landing art.
- **Brookhollow:** a flooded river town, at dusk.
- **Greyharrow:** a fortified river town; home of The Bank Walk.

One authoritative .NET 8 host runs the existing Caelmor gameplay code and the production quest JSON. This is experimental. The decision record is [Caelmor_Architecture_Decision.md](../../../00_ADMIN/Reference/Caelmor_Architecture_Decision.md). The location contract is [FRAMEWORK.md](FRAMEWORK.md).

## Run

Run these from this folder in PowerShell with Node 20 or later and Edge. The build uses a .NET 8 SDK on PATH or the .NET 8 SDK bundled with the installed Unity Editor.

```powershell
npm ci
./tools/build.ps1                  # world file + host
./tools/host.ps1 -Run local        # http://127.0.0.1:4216
```

To use a different port, set `$env:LOWMARK_PORT` before starting the host. To start the host from the staged bundle, set `$env:LOWMARK_ROOT` to the bundle folder.

## Checks and evidence tools

### Headless host checks

| Command | What it checks |
| --- | --- |
| `./tools/host.ps1 -Run bench proof` | All three quests across the world, then a checkpoint restore |
| `coop N` | N players share one encounter |
| `churn N` | N players rejoin at once |
| `spread N` | Load with N players spread over the world |
| `graph` | The navigation route graph |
| `seed <guid> [brook\|grey]` | Creates a test character |
| `seedmany N` | Creates N test characters for socket soaks |

### Node tools

Point these at a running host with `TRIAL_RUN=test|bench`.

| Tool | Use |
| --- | --- |
| `tools/look.mjs` | Review stills from fixed plates |
| `tools/bench.mjs views\|journey\|soak` | Frame pacing per GPU and resolution, cross-world journeys, client soak |
| `tools/hitch.mjs` | Accelerated streaming comparison, build and upload phases, optional CPU, GPU and memory profiles |
| `tools/netbots.mjs` | Real-socket bots through a latency and jitter proxy |
| `tools/film.mjs journey\|bankwalk` | Recorded gameplay |
| `tools/export.mjs` | GLB export for the matched Unity player in `unity/` (`tools/unity-matched.ps1`) |

See the [runtime optimization record](research/Runtime_Optimization.md) for the physical-hardware results, experiment flags and reproducible controls.

The [architecture experiments](research/Runtime_Architecture_Frontier.md) compare a standalone renderer and alternative replication layouts using test workloads built from Caelmor assets.

The [unified runtime experiments](research/Runtime_Unified.md) measure direct replication, 96-player character costs and compiled fields up to 100,000 placements.

The [renderer and authority trials](research/Runtime_Renderer_Trials.md) compare WebGL2 draw paths, WebGPU presentation, character palettes and direct authority field replication.

The [playable runtime comparison](research/Runtime_Playable_Comparison.md) includes launch commands, local archive formats, matched progression checks and constrained live socket tests.

### Deployment

`py tools/stage.py` assembles the deployable bundle. The Dockerfile and Caddyfile are in `deploy/`.

## Layout

- `core/`: client shell, world composition, terrain, verge, residency, atmosphere, network.
- `kit/`: reusable geometry, materials, masonry, props, trees and crowd.
- `locations/<id>/`: `layout.py` (data for the host and client) and `location.js` (art and hooks).
- `Host/`: the authoritative server (C#).
- `layout/`: the world builder.
- `Evidence/`: films, stills, benchmark and soak data, the economics timeline and critic summaries.

Everything is procedural, project-owned code, with no third-party assets. Saves, secrets and exports stay in the ignored `.work/` folder.
