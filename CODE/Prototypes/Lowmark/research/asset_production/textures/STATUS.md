# Status, 26 December 2026

**Superseded for new work:** the armor direction in `benchmarks/BRIEF.md` calls for a higher standard. See `METHOD2.md` for the revised method and where the textures below fall short. They stay as they are for now.

**For review: 177 painted items.** All 167 weapons, shields, bows, staves, crossbows and tools, and the Iron armor set on both bodies (10 pieces). Painted with approach B, experimental, not in the live game. The Creative Director has not reviewed the look yet.

| Sheet | Shows |
|---|---|
| `review/weapons_by_metal.jpg` | 121 weapons, eleven per metal |
| `review/others_game.jpg` | Shields, crossbows, bows, staves, tools |
| `review/iron_armor_game.jpg` | Iron armor on both bodies, beside the delivered models |
| `review/battleaxes_game.jpg` | One battleaxe per metal, close, at play distance and in storm light (first version) |
| `review/set_one.jpg`, `review/set_one_threejs.jpg` | The first six items (first version) and the recolor test |

No other armor set is painted. That is on hold until the Creative Director decides whether Iron is finished first.

## Time and memory

Median seconds per item, with the range, at 2048 px on a busy, shared PC with up to nine items at once. On a quiet machine, painting took 22 to 30 s. Memory is calculated for uncompressed color with mipmaps at the in-game size, not measured in the game.

| Family | Items | Prepare, seconds each | Paint, seconds each | Graphics memory, MB | GLB files, MB |
|---|---|---|---|---|---|
| Ashsteel | 13 | 16 (6 to 58) | 95 (36 to 183) | 15.4 | 2.9 |
| Bows and staves | 18 | 8 (2 to 62) | 35 (8 to 84) | 16.4 | 2.7 |
| Cinderbrand | 13 | 16 (4 to 48) | 104 (41 to 208) | 15.4 | 3.1 |
| Copper | 13 | 15 (5 to 26) | 104 (39 to 145) | 15.0 | 3.0 |
| Dawnmetal | 13 | 5 (2 to 14) | 40 (14 to 90) | 12.6 | 1.8 |
| Deepwrought | 13 | 16 (8 to 44) | 110 (58 to 198) | 16.1 | 3.4 |
| Tools | 6 | 16 (5 to 47) | 49 (10 to 70) | 6.3 | 1.2 |
| Hollowglass | 13 | 16 (6 to 28) | 95 (39 to 188) | 16.1 | 2.8 |
| Iron | 13 | 17 (5 to 30) | 133 (57 to 254) | 16.8 | 3.5 |
| Iron armor | 10 | 46 (38 to 107) | 93 (68 to 130) | 14.0 | 2.9 |
| Mirewrought | 13 | 18 (8 to 32) | 145 (76 to 187) | 16.8 | 4.0 |
| Skirl | 13 | 14 (5 to 22) | 102 (40 to 140) | 16.1 | 3.4 |
| Steel | 13 | 10 (2 to 20) | 76 (16 to 216) | 13.3 | 2.6 |
| Stillsilver | 13 | 18 (5 to 25) | 70 (14 to 93) | 14.0 | 2.7 |
| **All** | 177 | | | 204.1 | 39.8 |

## Checks

- `tools/verify.py`: all 177 have the same triangles, node names and skins as the delivered GLB. The Mirewrought Dagger was repainted after its source file was corrected in c4beae1.
- Iron armor was painted from the meshes in b41c109.
- Small UV overlaps remain on five items: Ashsteel Crossbow (940 texels of 2048 px working size), Iron Torso male (792) and female (339), Deepwrought Crossbow (7), net (1). None is visible in the sheets.
- Mirewrought has paler, wider edges so it stands off the grass. Cinderbrand's edges are brighter for storm light.
- In Brookhollow storm light, Iron, Cinderbrand and the dark half of Hollowglass still sit close in value. Shape, brand marks and the red glass tell them apart. Pushing further would change their colors in normal light; the light preset is the better place to fix it.

## Shared atlas

Thirteen iron items packed into one 2048 x 2048 sheet (`review/atlas_iron.png`) fill 75% of it and need 22.4 MB, against 16.8 MB as separate maps. A family atlas also loads whole when one item is in view. Separate maps are the better default. An atlas could help later for many small items always shown together.

## Repository size

Each item stores its GLB, its in-game map and a small editable .blend. The 2048 px masters are remade by `tools/run.sh`, not stored. Iron armor also stores 1024 px maps, because its large pieces have fewer pixels per centimetre than the weapons. Working buffers take about 200 MB per item, so `run.sh` now deletes them after each export.

## Results of the first round

- **Iron carries over.** Shield, sword and helmet use one iron entry in `library.json`. The sword blade has a small tone offset per part.
- **Three.js.** Shown in a separate page under the landing, Brookhollow and Greyharrow light presets with the game's final color pass, at the play camera (58 degrees, 7.5 m). The paint reads better than the delivered models at both distances. Edges flicker on thin parts at play distance in both versions, because the scene is rendered with 2 samples.
- **Recoloring works from one map.** Iron Sword, Shield and Helmet were recolored to steel and Skirl in the shader, with wood and grip changed separately. The surface pattern stays that of the painted material, so a recolored Skirl keeps iron's hammer marks. That suits dyes and variants; each metal should still get its own paint.
- **Fixed since the first review:** board tone and warmth differ, wear sits on striking edges and corners, Stormwood grain follows the haft, the wool wrap is softer, and the haft joint line is gone.

## Method, decided by the three-way test

| | A projection | B procedural | C hybrid |
|---|---|---|---|
| Match to the concept | Closest from the front | Same design, richer surface | As B, slightly closer tone |
| Same quality from all sides | No | Yes | Yes |
| Visible faults | Dull back, seam down the grip, stray marks | None left that I know of on the two test items | As B |
| Needs a lined-up concept source | Yes | No | Yes |
| Suits a batch | No | Yes | Partly |

B is the working method. C stays available for single hero items. The sheets for that test (`skirl_warhammer_*`, `iron_shield_*` in `review/`) show the first version of the paint.

## Measured

- Painting B at 2048 px: 30 and 22 s for hammer and shield on a quiet machine; 8 to 155 s per item in the last batch, with three at once on a busy, shared PC. Unwrapping and buffers: 2 to 39 s.
- Runtime size, mean difference from 2048 px out of 255 (hammer, shield; first version): 1024 px 0.8, 0.9 close and 0.6, 0.6 at play distance; 512 px 2.0, 2.2 and 1.1, 1.1; 256 px 4.1, 4.3 and 1.9, 2.2. **512 px on the long side is enough.** 256 px blurs up close.
- Graphics memory, calculated for uncompressed color with mipmaps: 1.3 MB for 512 x 512, 0.7 MB for 256 x 512. Not measured in the game.
- Normal and roughness maps made little visible difference at play distance and would triple the memory. Base color only.

## Known limits

- Iron armor was checked in rest pose only, not in motion, and nothing was checked in the live game.
- Exported GLBs drop the provisional vertex color. The recolor shader reads `_PART`.
- Recoloring was judged by eye, not against a separately painted steel or Skirl version.

Next: the Creative Director reviews the look. The other armor sets wait for that decision.
