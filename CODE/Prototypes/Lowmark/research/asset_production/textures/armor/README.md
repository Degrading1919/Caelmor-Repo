# Benchmark armor textures

METHOD2 painting for the benchmark sets. 26 December 2026. **Steel helmet, hands, legs and boots are ready for the independent texture review; nobody but the painter has judged them yet.** The body armor waits for its new geometry. Not in the live game. The final texture standard is Collin's to approve.

Pictures in `../review/`: [male, unlit and neutral](../review/steel_armor_male_neutral.jpg), [female, Landing and storm light](../review/steel_armor_female_game.jpg), [helmet](../review/steel_armor_helmet.jpg), [boots](../review/steel_armor_boots.jpg), [hips close up](../review/steel_armor_close_landing.jpg), [hands from both sides](../review/steel_armor_hands_sides.jpg).

## Files

- `out/<piece>.glb`: a copy of the reviewed model with new UVs and two standard maps (base color; roughness and metal). `out/<piece>_packed.png`: the single map for our own shader, roughness and metal in alpha. The reviewed models in `../../benchmarks/glb` are not touched.
- `prep_armor.py` makes UVs and buffers in Blender, `steel.py` holds the plates and hand-placed marks, `recipes.py` the materials, `paint_armor.py` paints, `verify.py` checks the copies, `shots.py` renders.
- Optional `layers/<piece>_detail.png` (gray, .5 = no change) and `layers/<piece>_hand.png` (RGBA) are laid over the painting, so extra detail can be added without repainting. None are used now. No AI-generated pixels are in these textures.

## Measured

| Piece | Map | Detail, px per cm | GPU vertices, before to after (male / female) |
|---|---|---|---|
| Helmet | 512 | 6.3 / 5.9 | 2,029 to 2,707 / 2,007 to 2,754 |
| Hands | 512 | about 3.9 | 1,970 to 3,698 / 1,994 to 3,526 |
| Legs | 1024 | 3.4 | 4,741 to 6,227 / 4,707 to 6,235 |
| Boots | 512 | 3.5 / 3.7 | 2,457 to 4,200 / 2,432 to 4,126 |

- The woman's helmet follows its ce74fa1 mesh, whose changed chin mail the geometry reviewer had not yet accepted when it was painted.
- `verify.py`: positions, normals, joints, weights and skeleton data identical to the reviewed models at every triangle corner, 8 of 8.
- Open steel averages OKLab lightness .69 to .74; the standard #9aa5ae is .716, the review criteria name #929ca5 at .690.
- UV overlap: none on helmet, hands, legs. On the boots 4 texels at 512, inside single strips on the mail shoe's top edge where both spots are within 0.6 mm of each other, so nothing shows.

## Known weak points

- Detail on the body is below the 5 px per cm target. Doubling the maps reaches it at four times the memory.
- A few small dark ticks on the skull just above the brow band, and along the join of shin and calf.
- In Landing light the navy panels lean toward gray, because they pick up warm light from the ground.
- Not yet seen on an animated body, with the approved head, or in the live game.

## Run

```
blender -b --factory-startup -P prep_armor.py -- <work> 2048 <glb files>
py paint_armor.py <work> 0 steel_legs_male ...
py verify.py ../../benchmarks/glb
```
Delete the large `.npz` files in the work folder afterwards.
