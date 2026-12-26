# Concept status

Written by the item thread ("Design Caelmor's item model families"). Updated 26 December 2026.

## How the sheets are made

No image generator was used. Each item is modeled and painted by the scripts in `tools/` in a separate
background Blender 5.3, then laid out with Pillow. The paint is a preview driven by the approved palette,
not a final texture. Concept meshes are dense where curves and wraps need it, so model from the shapes,
not from the triangle count.

- `sheets/` finished sheets, `silhouettes/` black side views at 1 mm a pixel with `scale.json`
  (grip origin in pixels), `blend/` source files, one collection per item.
- Rebuild: `blender -b --factory-startup -P tools/prototypes.py -- <out> <items> <pixels per metre> side,three <samples> [file.blend]`,
  then `py tools/make_prototype_sheets.py <out> <items>`.
- Axes: metres, origin at the centre of the main grip, +Z to the tip, edge or face -X, thickness Y.
- Wrapped grips stay within 0.021 m radius, as in `integration/CONVENTIONS.md`.

## Assets

| Asset | State | Sheet | Notes |
|---|---|---|---|
| Skirl Warhammer, combined | Approved by the coordinator, revision 3 | `sheets/skirl_warhammer.png` | Head 49% of length, haft 5%, narrow under both hands (`grip_L` at 0.18 m). Flutes are painted |
| Iron sword | Ready to model | `sheets/iron_sword.png` | Edge strip and core can be one mesh |
| Steel greatsword | Ready to model | `sheets/steel_greatsword.png` | Revision 2: blade wider at the base, ring at -0.075 m, `grip_L` at -0.15 m |
| Common timber bow | Ready to model | `sheets/timber_bow.png` | 1.33 m with horn tips. Wraps can be painted bands |
| Iron shield | Ready to model | `sheets/iron_shield.png` | Front faces -Y, fist at the origin |
| Eleven battleaxes | Approved for experimental production, revision 2 | `sheets/battleaxes.png` | `tools/families.py`: class per metal, method `battleaxe`. Origin and grips match the warhammer |
| Weapon family sheets, 11 metals | Ready to model, coordinator review open | `sheets/<metal>_weapons.png` | `tools/weapons.py`: `ALL[metal]().<category>()`; categories in `CATS`. Source `blend/<metal>_weapons.blend`. Rebuild with `tools/make_family.py` |
| Iron armor set | Ready to model, coordinator review open | `sheets/iron_armor.png` | `tools/armour.py` class `Iron`, five pieces on both fitting bodies. Reads the local fitting bodies, which are never committed |
| Hair, 16 male, 16 female, 12 facial | In progress | | Next |

## Decisions for Collin

- The bow's horn tips add 3 cm to the standard's 1.30 m length.
