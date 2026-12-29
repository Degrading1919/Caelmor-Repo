# Painted weapon samples

The first five, painted 29 December 2026 on the reviewed shapes in `../../weapons/glb/` (a19da8bd; the staff at c1c36235): Dawnmetal and Deepwrought greatswords and shields, Firstwood staff. Samples only: they wait for independent review and the Creative Director's approval, and nothing is in the live game.

- `out/<id>.glb` has color and roughness/metal maps inside; `out/<id>_packed.png` is the 1024 px map for the game's equipment shader (roughness and metal in alpha), as for armor.
- Make them again: `armor/prep_armor.py` (UVs and buffers, with the weapon GLBs), then `py weapons/paint_weapon.py <work folder> <glb folder> <id>`. All paint is made locally from this file; the concept sheets are only looked at, never projected.
- Pictures: [close](../review/weapons_five_close.jpg), in hand in the development build on the [man](../review/weapons_five_game_male.jpg) and the [woman](../review/weapons_five_game_female.jpg): daylight, shade and low light, each at the default camera, closest zoom three-quarter and closest zoom from behind. The armor in them is unpainted.

| Sample | Triangles | Vertices drawn | GLB | Packed map |
|---|---|---|---|---|
| Dawnmetal greatsword | 960 | 1138 | 514 KB | 1024 px, 490 KB |
| Dawnmetal shield | 996 | 1380 | 734 KB | 1024 px, 708 KB |
| Deepwrought greatsword | 678 | 1018 | 702 KB | 1024 px, 710 KB |
| Deepwrought shield | 704 | 1262 | 775 KB | 1024 px, 758 KB |
| Firstwood staff | 916 | 1213 | 595 KB | 1024 px, 566 KB |

**Materials.** Dawnmetal: pale gold that grew, soft light down one half of each leaf, an ivory lip and ridge, gold-bronze only under overlaps. Deepwrought: cut stone metal, one tone for each face, worn pale edges, dark plum joints, old brass key, gray hide. Firstwood: matte wood, grain follows each stem, deeper in the lower shaft so the hand stands out. Nothing is emissive.

**Different from the sheets.** The sheets' fine scratches and wood figure are left out, because they vanish at 7.5 m. The Dawnmetal greatsword is a little lighter and yellower than its sheet, to match the armor. The staff's golden line runs only inside the opening, where the model has it.

**Checked.** Positions, normals and nodes equal to the reviewed shapes. Seen in the development build on both bodies in three lights. Not checked here: full-speed footage and flicker.
