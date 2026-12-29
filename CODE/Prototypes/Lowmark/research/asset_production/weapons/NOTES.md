# Weapon samples, first five

Gray shapes, 29 December 2026; all five passed the shape review and are open for painting. No textures yet. Nothing in `models/` or `textures/` is changed; these files replace nothing until they are approved.

- `glb/` the five models, `blend/samples.blend`, `audit.json` counts, sizes, parts and materials
- `tools/build.py` builds them (`blender -b --factory-startup -P weapons/tools/build.py`), `tools/samples.py` holds the shapes, `tools/hand.mjs` takes the pictures in hand at the game's cameras
- `review/` gray views, gray in hand on both bodies, and plain part colors in hand

## Choices

- **Broader greatswords.** The standard's provisional range is a blade of 5.5 to 7.5% of the length and a guard of 20 to 26%. In hand at 7.5 m that read as a one-handed sword. The blades are now 10 to 12% wide at the middle and 16 to 18% at the base, the guards 32 to 33%, close to the sheets. Length 1.55 m, grip and `grip_L` are unchanged.
- **Dawnmetal greatsword:** the eye at the base of the blade is a real opening; the second eye below the guard is a pale inlay.
- **Deepwrought greatsword:** the dark tenon is its own part, 10 to 13 mm below the pale faces. Its brass key is the sheet's upright lozenge; the shield has the sheet's downward wedge.
- **Dawnmetal shield:** three nested shapes: deep gold rim with a bronze field, three pairs of broad leaves rising across it, and the inner oval with its pale line.
- **Deepwrought shield:** the cross joint sits below the middle, so the upper stones are larger; the joints close at the outer rim, which runs unbroken.
- **Firstwood staff:** the head is flat, and is turned 55 degrees in the hand so that the opening shows from in front, behind and the side. The part near the hand is straight and round; the winding stem starts 7.5 cm below it.

RuneScape looked at for weight and proportion only, no shapes copied: [Rune 2h sword equipped](https://runescape.wiki/w/File:Rune_2h_sword_equipped.png), [Armadyl godsword equipped](https://runescape.wiki/w/File:Armadyl_godsword_equipped.png), Dragonwilds [greatswords](https://dragonwilds.runescape.wiki/w/Greatswords) and [shields](https://dragonwilds.runescape.wiki/w/Shields). Both put the width and the craft in the lower third of the sword.

## Parts

One mesh per item, `_PART` gives the part number of every vertex, vertex color is the intended base color. Limit 1,000 triangles.

### Dawnmetal Greatsword: 960 triangles, 0.49 x 0.06 x 1.55 m

| No. | Part | Material | Color | Other colors | Triangles |
|---|---|---|---|---|---|
| 0 | blade | dawnmetal | #d3b46c | #8c7040 #efd896 #fffaf0 | 530 |
| 1 | guard_l | dawnmetal | #efd896 |  | 68 |
| 2 | guard_r | dawnmetal | #efd896 |  | 68 |
| 3 | socket | dawnmetal | #d3b46c |  | 60 |
| 4 | inlay_f | ivory line | #fffaf0 |  | 8 |
| 5 | inlay_b | ivory line | #fffaf0 |  | 8 |
| 6 | grip_upper | bronze leather | #5f4229 |  | 48 |
| 7 | grip_lower | bronze leather | #5f4229 |  | 32 |
| 8 | swelling | dawnmetal | #efd896 |  | 76 |
| 9 | pommel | dawnmetal | #efd896 |  | 62 |

### Dawnmetal Shield: 996 triangles, 0.54 x 0.27 x 0.93 m

| No. | Part | Material | Color | Other colors | Triangles |
|---|---|---|---|---|---|
| 0 | shell | dawnmetal rim, bronze field | #d3b46c | #8c7040 | 288 |
| 1 | inner_oval | dawnmetal | #efd896 | #fffaf0 | 252 |
| 2 | leaf_low_r | dawnmetal | #efd896 |  | 60 |
| 3 | leaf_side_r | dawnmetal | #efd896 |  | 50 |
| 4 | leaf_crown_r | dawnmetal | #efd896 |  | 50 |
| 5 | leaf_low_l | dawnmetal | #efd896 |  | 60 |
| 6 | leaf_side_l | dawnmetal | #efd896 |  | 50 |
| 7 | leaf_crown_l | dawnmetal | #efd896 |  | 50 |
| 8 | leaf_crown | dawnmetal | #efd896 |  | 20 |
| 9 | handle | bronze leather | #5f4229 |  | 60 |
| 10 | strap | bronze leather | #5f4229 |  | 56 |

### Deepwrought Greatsword: 678 triangles, 0.51 x 0.10 x 1.55 m

| No. | Part | Material | Color | Other colors | Triangles |
|---|---|---|---|---|---|
| 0 | blade | deepwrought pale | #7a5069 | #a093a4 | 226 |
| 1 | tenon | deepwrought dark | #3f2a39 |  | 80 |
| 2 | guard | deepwrought pale | #a093a4 |  | 108 |
| 3 | collar | deepwrought dark | #3f2a39 |  | 44 |
| 4 | key_f | old brass | #b08a45 |  | 12 |
| 5 | key_b | old brass | #b08a45 |  | 12 |
| 6 | grip | gray hide | #8b8378 |  | 108 |
| 7 | neck | deepwrought dark | #3f2a39 |  | 28 |
| 8 | pommel | deepwrought pale | #a093a4 |  | 60 |

### Deepwrought Shield: 704 triangles, 0.60 x 0.25 x 0.74 m

| No. | Part | Material | Color | Other colors | Triangles |
|---|---|---|---|---|---|
| 0 | stone_upper_r | deepwrought pale rim, plum face | #7a5069 | #a093a4 | 138 |
| 1 | stone_upper_l | deepwrought pale rim, plum face | #7a5069 | #a093a4 | 138 |
| 2 | stone_lower_r | deepwrought pale rim, plum face | #7a5069 | #a093a4 | 118 |
| 3 | stone_lower_l | deepwrought pale rim, plum face | #7a5069 | #a093a4 | 118 |
| 4 | dark_block | deepwrought dark | #3f2a39 |  | 48 |
| 5 | key | old brass | #b08a45 |  | 28 |
| 6 | handle | gray hide | #8b8378 |  | 60 |
| 7 | strap | gray hide | #8b8378 |  | 56 |

### Firstwood Staff: 916 triangles, 0.18 x 0.24 x 1.70 m

| No. | Part | Material | Color | Other colors | Triangles |
|---|---|---|---|---|---|
| 0 | shaft | firstwood | #b48c5a |  | 188 |
| 1 | stem_r | firstwood | #b48c5a |  | 206 |
| 2 | stem_l | firstwood | #b48c5a |  | 206 |
| 3 | line_r | dawnmetal | #f3e2ae |  | 76 |
| 4 | line_l | dawnmetal | #f3e2ae |  | 76 |
| 5 | vine | firstwood | #b48c5a |  | 116 |
| 6 | leaf_mid | leaf | #839a55 |  | 16 |
| 7 | leaf_r | leaf | #839a55 |  | 16 |
| 8 | leaf_l | leaf | #839a55 |  | 16 |


## Paused 29 December 2026, 19:43 UTC (Creative Director's request)

- Dawnmetal: 11 shaped. Eight passed the gray review; the warhammer, battleaxe and mace are corrected and wait for a second look.
- Skirl: 13 shaped, checked in hand on both bodies, waiting for the gray review.
- Deepwrought: 11 shaped in `tools/families/deepwrought.py`, 0 open edges, picture `review/families/deepwrought_shapes.jpg`. First draft: seen only as a gray board, not yet in hand and not handed to review.
- Next: check Deepwrought in hand with `tools/family_hand.sh deepwrought`, correct, hand over; then Stillsilver, Hollowglass, Ashsteel, Mirewrought, Cinderbrand, Steel, Iron, Copper, and the nine woods.
- Still open: wider forearm strap on the painted Dawnmetal and Deepwrought shields, staff clearance with long robes, movement tests of each family, inventory and audit update.
- Gray review, received during the pause (`benchmarks/review/WEAPONS.md`): all 11 Dawnmetal and 12 of 13 Skirl shapes may be painted. First on resuming: two or three low raised ribs from the guard to the slots on the Skirl greatsword (no second gray review needed). Polish: the split point of the tools on the Skirl sword pommels. For painting: carry the ribs onto the other Skirl blades as light and shadow, and separate the weapon blue from the armor blue. Repeat the greatsword comparison once Stillsilver and Hollowglass are rebuilt.
