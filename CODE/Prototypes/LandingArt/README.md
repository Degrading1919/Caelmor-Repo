# Whisperflow Landing · Crew shelter and hearth

[Decision and visual review](../../../00_ADMIN/Reference/Caelmor_Landing_Art_Trial.md) · [Case record](../../../00_ADMIN/Reference/Caelmor_Landing_Art_Case_Study.md) · [Gameplay comparison](Views/Approach.jpg) · [Revision](Views/Revision.jpg) · [Walking test](Views/Route.png)

These are isolated, revised art candidates. Keep this folder intact for editable source. The GLBs embed their own maps. No Unity runtime acceptance or promotion.

| Asset | Edit in Blender | Visual GLB | Simplified collision | Import metadata |
|---|---|---|---|---|
| Shelter A | [Crew_A](A/Crew_A.blend) | [Visual](A/Crew_A.glb) | [Proxy](A/Crew_A.collision.glb) | [Sidecar](A/Crew_A.caelmor.json) |
| Shelter B | [Crew_B](B/Crew_B.blend) | [Visual](B/Crew_B.glb) | [Proxy](B/Crew_B.collision.glb) | [Sidecar](B/Crew_B.caelmor.json) |
| Hearth A | [Kettle_A](A/Kettle_A.blend) | [Visual](A/Kettle_A.glb) | [Proxy](A/Kettle_A.collision.glb) | [Sidecar](A/Kettle_A.caelmor.json) |
| Hearth B | [Kettle_B](B/Kettle_B.blend) | [Visual](B/Kettle_B.glb) | [Proxy](B/Kettle_B.collision.glb) | [Sidecar](B/Kettle_B.caelmor.json) |

## Edit or place

Open one shelter and use Material Preview. Keep `../maps` relative to each source. Collections separate framing, roof, access, fittings and repairs. Select linked geometry in Edit Mode to move one timber within a shared object. Bevels and UVs are editable mesh data. The objects share a site origin. Move whole assemblies with a parent or use the cursor for a local pivot. The scripts do not read back manual sculpting.

Local Blender XYZ is east, north, up in metres. The front faces south. Use the shelter anchor at the leveled site datum and hearth at (2, −5, 0) in Blender or (2, 0, 5) in glTF space. Keep visual and collision roots coincident. Origins include buried footings. A full visual measures 10.19 × 8.27 m in plan with ramp, B 10.11 × 8.09 m. Reserve space for the hearth separately. Recheck against the actual landscape before use.

## Recheck the delivered exports

Use PowerShell here on Windows, Node 24, Blender 5.3, Edge and Python with Pillow for plates. Blender includes NumPy. The commands below refresh measurements and temporary captures. Read the committed [data](Metrics.csv) and [transcript](Trials.txt) first if preserving the original measurements.

```powershell
New-Item -ItemType Directory -Force .work | Out-Null
npm ci --ignore-scripts --no-audit --no-fund
$b='C:/Program Files/Blender Foundation/Blender 5.3/blender.exe'
node audit.mjs
& $b --factory-startup -b --python-exit-code 1 -P walk.py
& $b --factory-startup -b --python-exit-code 1 -P route.py
node preview.mjs
```

`audit.mjs` validates all eight GLBs. Inspect both errors and warnings. `walk.py` reloads the binaries, checks object identities and samples the entry. MESH columns are triangles, near-zero area, missing UV, collapsed UV and affected objects. UV checks apply to visuals. `route.py` uses only the simplified collisions and an inclined pad. `preview.mjs` loads the GLBs via intercepted local requests in an ephemeral headless browser. No external hosting.

## Replay the trial

**Rebuild overwrites all four study sources, their exports and timing data.** Run only on untouched experimental copies in this lab. It does not preserve manual edits in regenerated groups. Use `package.py -- A B` alone through Blender for a derived export from the current sources. Update the proxy layout by hand for alterations outside the parameterized entrance. The packager expects the study naming, UVs and material palette.

```powershell
.\replay.ps1 -Rebuild
& $b --factory-startup -b --python-exit-code 1 -P route.py
node preview.mjs
foreach($k in 'A','B'){
  & $b --factory-startup -b --python-exit-code 1 -P render.py -- $k export hero play max door bench line cook east rear roof west
  & $b --factory-startup -b --python-exit-code 1 -P render.py -- $k ref wide play
}
py plates.py
```

The timed script runs three builds each, changing order in the second round. Round three also packages and checks the original entrance and renders it before the edit. The revised sources are the end state. The edit is single use per fresh baseline. `A/make.py` uses Blender Python, `B/make.mjs` builds a Three scene and `B/finish.py` consumes intermediate geometry in `.work`. `revise.py` patches the existing Blender files and verifies protected data. `finish.py` and `package.py` serve both methods. `surfaces.py` can recreate the supplied maps from internal material files. It overwrites maps so it is unnecessary for replay.

The optional `ref` renders require the Director's two local Blender files under `MEDIA/Maps/Lowmark_Blockout`. Skip them on hosts without these originals and use the [recorded controls](Views/Controls.jpg). `plates.py` needs all captures including those controls. No reference models are bundled. Composition uses the tracked regional height array.

## Unity boundary

With a valid Editor license, `.\test_import.ps1` stages ProjectSettings, Packages and Assets/_Project under a fresh ignored `.work/Import-*` folder and requests each import through [ArchitectureImport](../../../UNITY/Assets/_Project/Tools/Editor/ArchitectureImport.cs). It stops on the first failure. Check the log for the success marker per key. Then inspect material bindings, scale, prefab ownership, collision and movement inside that test environment. The import script alone cannot establish any of those in play. This host stopped at licensing. Keep all staged test assets outside the live Unity project.
