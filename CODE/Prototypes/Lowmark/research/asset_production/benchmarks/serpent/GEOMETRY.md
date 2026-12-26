# Stillwater Serpent benchmark: untextured geometry

26 December 2026. Second version, reworked after the first independent review (`../review/SERPENT_GEOMETRY.md`). Waiting for its recheck. Not approved, and not in the game.
Built by [serpent.py](serpent.py) with [hide.py](../tools/hide.py). Models: `../glb/stillwaterserpent_<head|torso|hands|legs|feet>_<male|female>.glb`.
Picture: [both bodies and black outlines](serpent_geometry.jpg). Brief: [02_STILLWATER_SERPENT.md](../briefs/02_STILLWATER_SERPENT.md).

| Piece | Triangles, male / female | GPU vertices | Where they went |
|---|---|---|---|
| head | 944 / 944 | 656 / 656 | Pointed hood with a rolled pale edge, a dark lining and a wrapped seam at the back |
| torso | 6,630 / 6,458 | 6,150 / 6,095 | Two rows of separate scales over a soft under-mantle, neck folds, wrapped vest, shirt and sleeves |
| hands | 4,072 / 4,070 | 3,402 / 3,539 | Wrapped bracer with crossed flat straps, scale layers, glove and hand guard |
| legs | 4,580 / 4,580 | 3,951 / 3,941 | Belt and buckle, wrapped skirt, side scale tiers, hanging straps, trousers with a finished cuff |
| feet | 3,534 / 3,534 | 2,870 / 2,866 | Leather shoe with toe and vamp, sole, wrapped shaft with a flat strap and pale edges |
| Whole set | 19,760 / 19,586 | 17,029 / 17,097 | |

One mesh and one material per piece. The colors are placeholders for the painted textures.

## Over the brief's estimates
The brief estimated 10,500 to 14,100 triangles for the set. Torso, hands and feet are above their ranges, legs just above, head at the low end.
- Torso: each mantle scale is its own closed shape with a rounded edge, so the mantle reads as scales from behind. The under-mantle needs enough columns to follow the shoulders.
- Hands: the crossed straps and scale layers are modeled.
- Feet: the shoe, sole, wrapped shaft, strap and two rims are separate shapes.

The first version measured close to Steel in the speed test (`../../integration/BENCHMARK_TESTS.md`). This version is slightly larger and has not been measured.

## Changes after the review
| Point | Change |
|---|---|
| 1 | Front scales sweep out from the brooch to the shoulders, are shorter in the middle and have softer points. The scale beside the brooch has a whole rim |
| 2 | Chest: broad, flat, tapering panels, with one lapped edge each. The pale one swells and narrows |
| 3 | The sleeve now shares its first edge with the shirt. The torn pieces were shirt left under the sleeve |
| 4 | Ties are flat straps, about 1.5 to 2 cm wide, laid on whatever is beneath them |
| 5, 6 | The pale wrist rim is the turned end of the bracer, and the hand guard comes out from under it |
| 7, 8 | Side scales start under the belt and curve out. The four straps lie on top of the skirt |
| 9 | All skirt layers share one set of soft weights, and the trousers behind them follow, so the layers keep their order in the walk and run |
| 10 | Trouser folds above the boots are lower and softer |
| 11, 12, 13 | The sole follows the foot with round corners, the ankle rim is part of the boot, and the vamp has a finished edge |
| Movement | Each scale's share of chest, shoulder and arm grows step by step round the shoulder, so the front scales stay together in casting and the outer one no longer stands off in mining |
| Optional | The woman's neck layer is longer at the back and covers the nape with her head down |

## Motion test
`lab_suite.mjs test`, 44 movements and poses on each body, run on this version: nothing stretches in any of the 88 runs.
Skin is found in 11 runs, all at the neck against the shirt collar: 2 to 7 mm in ten and 12 mm with the head turned 60 degrees.
No skin was seen in the close views looked at.

Looked at on both bodies, most on this build and the rest on the few builds before it: standing, run, walk, bow draw, crossbow, casting, chop, mining, one-handed and two-handed swings, fall, overhead, kneel, bend, twist, and head turned, down and back.
Each piece was also looked at worn alone. The crouch was not looked at again.

## Known faults
- Layers still cross in many movements, by up to 34 mm: neighboring mantle scales, the vest at the belt and the sleeve against the vest. In casting and the one-handed swing a front scale edge can look cut.
- Run, from the front: the raised thigh parts the skirt at the front, and the strap over it shows a cut edge at 0.1 s.
- Man, run from behind: a shoulder scale shows a jagged edge beside the raised arm at 0.88 s.
- Strap edges are slightly uneven where they cross. Close-up only.
- The ankle rim dips into the shoe at the front. Close-up only.
- Skirt and trousers overlap at the gap between the panels, which shows dark cloth.
- Not checked: the mantle at 96 px in gray. The steps between the rows are only slightly deeper than before.
