# Status, 26 December 2026

**For review: six items painted with approach B.** Sheets: `review/set_one.jpg` (concept, before, painted) and `review/set_one_threejs.jpg` (game lighting, recoloring). Not in the live game. The Creative Director has not reviewed the look yet.

## Textured so far

| Item | Triangles, unchanged | UV coverage | Detail at working size | In-game map | GLB |
|---|---|---|---|---|---|
| Skirl Warhammer | 670 | 64% | 24 px per cm | 512 x 512 | 336 KB |
| Iron Shield | 532 | 75% | 16 px per cm | 512 x 512 | 337 KB |
| Iron Sword | 360 | 52% | 19 px per cm | 256 x 512 | 140 KB |
| Steel Greatsword | 338 | 53% | 17 px per cm | 256 x 512 | 136 KB |
| Timber Bow | 452 with string | 69% | 28 px per cm | 256 x 512 | 156 KB |
| Iron Helmet, male | 488 | 50% | 28 px per cm | 512 x 512 | 175 KB |

`tools/verify.py` finds the same triangles, node names and skins as the delivered GLB for all six. No UV overlaps.

## Results of this round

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

- Not tested on a character or in the live game.
- Helmet: only the male fit is painted. The female fit has its own mesh and needs its own run.
- Exported GLBs drop the provisional vertex color. The recolor shader reads `_PART`.
- Recoloring was judged by eye, not against a separately painted steel or Skirl version.
- A shared atlas is not tested yet.

Next: eleven battleaxes, one per metal, to tune a material for each.
