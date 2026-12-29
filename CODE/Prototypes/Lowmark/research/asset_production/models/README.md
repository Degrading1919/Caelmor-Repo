# 3D asset production, 26 December 2026

**Status: experiment, for review.** Nothing here is wired into the live game.

Game-ready equipment meshes for Caelmor, built from the concept thread's own authored shapes. See [STATUS.md](STATUS.md) for every asset, its triangle count and its review state.

## How a model is made

1. The concept thread writes an item as a short script of outlines and measurements (`../concepts/tools/`).
2. `tools/lowkit.py` runs that same script with economical versions of each shape: curves keep only the points that change the outline, round parts lose hidden sides, and marks that belong in the texture are listed instead of modelled.
3. `items/catalog.py` names each item and holds hand adjustments, anchors and extra parts such as a shield's arm strap.
4. `tools/build.py` writes the GLB, the editable `.blend` for the set, and `audit.json`.
5. `tools/shots.py` and `tools/sheet.py` render the comparison: concept, model, wireframe, outline overlap and in-game size.

Bows, staves, crossbows, shields and gathering tools are reduced from their concept scripts by `tools/lowranged.py`. Items without a concept script are authored directly with `tools/amk.py`.

```
blender -b --factory-startup -P tools/build.py -- --set prototypes --shots <folder>
py -3 tools/sheet.py compare <folder> <concept renders> <out.jpg> <ids>
py -3 tools/status.py
```

Worn pieces and hair use the same kernel through `tools/wear.py`; hair is reduced from the concept locks by `tools/conhair.py`. One script measures a fitting body and builds the piece around it, so a design is fitted twice rather than scaled. `items/armour.py` holds the soft layers and the Iron set, `items/plates.py` the shared plate shapes, `items/heavy.py` the common build of a metal set, and `items/steel.py`, `copper.py`, `skirl.py`, `boarhide.py`, `homespun.py`, `cinderbrand.py`, `stillsilver.py`, `mirewrought.py`, `ashsteel.py`, `dawnmetal.py`, `hollowglass.py`, `deepwrought.py`, `goatleather.py` and `ridgewool.py` one set each. `build_wear.py` also poses each set in frames from the game's own chop, bow, run and block clips. `tools/clip_poses.py` stores those frames in `tools/poses.json`. `--close Neck,windup,head` renders a close view of one bone in one pose with the named pieces hidden. `tools/hair_sheet.py` makes the hair review sheets.

```
blender -b --factory-startup -P tools/build_wear.py -- --fit <folder with the fitting bodies> --sets base --shots <folder> --save
blender -b --factory-startup -P tools/build_hair.py -- --fit <folder with the fitting bodies> --shots <folder> --save
```

The fitting bodies are backed up in `research/character_rig_refinement/working_files/fit`.

## Conventions

The full list is in [../integration/CONVENTIONS.md](../integration/CONVENTIONS.md). In short: metres, origin at the centre of the main grip, +Y to the tip and striking edge -X in the GLB (+Z and -X in Blender), wrapped grip no more than 21 mm in radius.

- One mesh, one material and one draw call per item. Bows have a second node, `string`.
- `COLOR_0` holds provisional colour. `_PART` marks the zone for recolouring: 0 metal, 1 wood, 2 wrap, 3 accent, 4 dark.
- In the `.blend` files each zone has its own material slot, so it can be selected in one click.
- `painted_later` in `audit.json` lists marks left for the hand-painted textures.
- Colours come from the Equipment Material Identity Standard. Form light and contact shadow are painted into the vertices as a stand-in. No UVs yet.

RuneScape reference, for feel only: held items in our 47 measured reference models are 46 to 549 triangles and show the wielded item on the character ([Worn Equipment](https://oldschool.runescape.wiki/w/Worn_Equipment)). No RuneScape shape is used.

The Blender add-on's live connection was not available to this thread, so all work runs in separate background Blender processes. The Director's open Blender windows were not touched.
