# Texture pipeline, 26 December 2026

**Status: experiment, for review.** Nothing here is wired into the live game. The delivered models in `../models/` are never saved over.

Paints finished, hand-painted-looking base colour maps for Caelmor's equipment models. Runs locally with Blender in the background and plain Python (numpy, Pillow). No AI image generation, photo textures or third-party assets are used. See [STATUS.md](STATUS.md) for results and the recommendation.

## The three approaches

- **A, projection.** Six straight renders of the concept source are projected onto the model, matched by zone and depth, with nearby colour filling what no view sees.
- **B, procedural.** The model's own shape drives the paint: distance to edges, corners, contact shadow, part and direction. Each material has a carved height layer (forge dents, wood rings, cord, flutes) that shades the tone.
- **C, hybrid.** B, plus the concept's broad light and dark averaged over 9 mm, and a third of its colour.

## Steps

**Usual run, approach B:** `bash textures/tools/run.sh W 2048 512 <ids...>` copies, unwraps, paints, reduces and exports each item. Then `py textures/tools/verify.py` checks every painted GLB against its delivered model.

Single steps, run from `asset_production/`. `W` is a scratch folder outside git, such as `../../.work/tex/full`.

```
blender -b --factory-startup -P textures/tools/prep.py -- W 2048 <ids>            # copy, UVs, geometry buffers
blender -b --factory-startup -P textures/tools/concept_views.py -- W 2400 <id>    # A and C only
py textures/tools/paint.py W <id> A,B,C                                           # maps
blender -b --factory-startup -P textures/tools/shots.py -- W W/r <id> O,M,A,B,C side,three,rear,back unlit 1500
blender -b --factory-startup -P textures/tools/shots.py -- W W/r <id> M,A,B,C three,rear,play lit 1100
py textures/tools/study.py W/r W <id> "<title>" textures/review                   # comparison sheets
py textures/tools/sizes.py W <id> "<title>" textures/review                       # runtime sizes and extra maps
blender -b --factory-startup -P textures/tools/export.py -- W textures <id> B 512 # GLB, maps, editable .blend
```

`export.py` and `study.py` need the smaller sizes (`<id>_B_512.png`), a plain box reduction of the 2048 px map. `sizes.py` needs renders of B with suffixes `_1024`, `_512`, `_256` in `W/r1024` and so on, and variant N in `W/rN`.

`reduce.py` makes the smaller sizes, `set_sheet.py` a before and after sheet for several items. Long items get a half-width sheet (1024 x 2048 working, 256 x 512 in game). Helmets come from the armour .blend and are exported unskinned with the origin at the head socket, like the delivered ones.

`KEEP=512` stores only the in-game map beside each GLB, which keeps the repository small; the 2048 px master is remade by the same command. `JOBS=6` sets how many items run at once.

`tools/report.py` prints time per item and memory per family, and packs one metal's maps into a shared atlas for comparison.

## Three.js check and recoloring

From the Lowmark folder: `node research/asset_production/textures/tools/three/check.mjs <output folder>`. It loads the GLBs in a separate page with the game's own light presets and final color pass. It does not touch the live game. With a list of ids it lines the items up instead: `check.mjs <out> "id,id"`, close and at play distance, on grass, road and in storm light. `tools/game_sheet.py` turns those into one sheet.

`tools/three/recolour.js` recolors a painted item without a second map. Each pixel's lightness is looked up in a small table, one row per `_PART` zone, that maps the painted palette onto another material's palette from `library.json`.

## Changing a look

- `materials/library.json` holds the reusable materials: five-step palette, gradient, reflection, edge wear and how broken it is, recess shadow, grain or hammer scale, streaks, accent wear. Edit a value and repaint every item that uses it.
- `materials/assets.json` maps each item's zones to materials and holds its seed and hand-placed marks such as flutes.
- `materials/marks.json` holds the small painted marks (dimples, brand edges, cut marks, rust) as outlines read off the concept sources by `tools/marks.py`. The models leave these out on purpose, see `painted_later` in `../models/audit.json`.
- Items need no entry of their own. `auto()` in `paint.py` takes the metal or wood from the item's name, the rest from its family table, and tells accents apart by the model's own colour. `assets.json` only adds exceptions.
- Light in the paint is the same from left and right, so an item looks right when it turns.

## References

- RuneScape first: the 2008 RuneScape HD update brought detailed textures and lighting ([RuneScape HD](https://runescape.wiki/w/RuneScape_HD)). No source was found on its weapon textures specifically. Caelmor keeps the readable, material-first idea and paints its own art.
- Hand-painted practice: [stylized textures from baked maps](https://sketchfab.com/blogs/community/viking-shield-creating-stylized-textures-using-baked-maps).
- Colours and surface rules come from the Equipment Material Identity Standard.
