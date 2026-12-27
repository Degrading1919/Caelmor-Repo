# Stillwater Serpent benchmark: untextured geometry

27 December 2026. Sixth version: Collin approved the geometry on 27 December and asked for clean shoulders and refined panel edges. Those corrections are here, with the reviewer's second round, and passed the review. One small opening on the man's back was closed afterwards. Not in the game.
Built by [serpent.py](serpent.py) with [hide.py](../tools/hide.py). Models: `../glb/stillwaterserpent_<head|torso|hands|legs|feet>_<male|female>.glb`.
Picture: [both bodies and black outlines](serpent_geometry.jpg). Brief: [02_STILLWATER_SERPENT.md](../briefs/02_STILLWATER_SERPENT.md).

| Piece | Triangles, male / female | GPU vertices | Where they went |
|---|---|---|---|
| head | 944 / 944 | 656 / 656 | Pointed hood with a rolled pale edge, a dark lining and a wrapped seam at the back |
| torso | 7,784 / 7,614 | 7,244 / 7,238 | Two rows of separate scales over a soft under-mantle, neck folds, wrapped vest, shirt and sleeves |
| hands | 4,456 / 4,454 | 3,731 / 3,785 | Wrapped bracer with crossed flat straps, scale layers, glove and hand guard |
| legs | 4,580 / 4,580 | 3,936 / 3,927 | Belt and buckle, wrapped skirt, side scale tiers, hanging straps, trousers with a finished cuff |
| feet | 3,534 / 3,534 | 2,803 / 2,803 | Leather shoe with toe and vamp, sole, wrapped shaft with a flat strap and pale edges |
| Whole set | 21,298 / 21,126 | 18,370 / 18,409 | |

One mesh and one material per piece. The colors are placeholders for the painted textures.

## Over the brief's estimates
The brief estimated 10,500 to 14,100 triangles for the set. Torso, hands and feet are above their ranges, legs just above, head at the low end.
- Torso: each mantle scale is its own closed shape with a rounded edge, so the mantle reads as scales from behind. The under-mantle needs enough columns to follow the shoulders.
- Hands: the crossed straps and scale layers are modeled.
- Feet: the shoe, sole, wrapped shaft, strap and two rims are separate shapes.

The second version (19,760 / 19,586 triangles) passed the movement and speed tests (`../../integration/BENCHMARK_TESTS.md`). So did the third (19,998 / 19,906). This one has about 1,200 more triangles in the torso than the fourth and its speed has not been measured again.

## Collin's corrections, 27 December
Only the torso changed, on both bodies. The other four pieces are the same files as before.

| Correction | Change |
|---|---|
| Shoulder artifacts | Pale chips and slits on the shoulder came from hidden parts of one scale poking through the scale over it. Each scale now lies fully below the ones that cover it, and the soft layer, shirt collar and neck folds lie below the front scales |
| Panel edges | Scale rims have more points and are rounder. On the chest, the hidden top of each strip stays under the lapped edge above it, so no strip ends in a loose line |

Second round, after the review of 7ee5b0d:

| Point | Change |
|---|---|
| Thin loops beside the arms, from the front | The scales behind the arm are shorter and have a closed inside. A small tip still shows below the front scales |
| Rims that ended in stubs, opening beside the brooch | The front scales now start under the neck folds, so their rims run on until something covers them |
| Mantle splitting in casting at 4.4 s | The turn from chest to shoulder is spread over more of the back, and the soft layer and vest lie lower under the rear scales |

After the paint, man's torso only:

| Point | Change |
|---|---|
| Two slits on the back in the bow, 0.4 to 0.9 s, from behind | The second chest strip runs 34 mm instead of 16 mm up under the strip above it, so the lap no longer opens. Same parts, order and counts |

## Changes after the third review
| Point | Change |
|---|---|
| Boots | The slit beside the toe is closed, on both bodies |
| Man's front armhole | The pale panel has more columns there and the shirt stays behind it, so its edge is one curve |
| Shoulder scales, walk and idle | Rims of the lower row came through the upper row. The scales behind and beside the shoulder now share one smooth set of weights with the layer below them, and the shirt under the mantle's back follows it too. Only weights changed: points, faces and colors are the same as before |
| Woman's front shoulder scales, run and arms overhead | Hidden edges of the next scale came through the front scale, on the left and the right. Those edges now move with the scale in front. Only the woman's torso weights changed |
| Woman's back, run at 0.2 and 0.3 s | The vest lies up to 12 mm lower under the big middle scale and no longer comes through it. No other part changed, and the triangle count is the same |

## Changes after the second review
| Point | Change |
|---|---|
| 1 | The pale panel is one band across the chest, with two teal panels above and one below. It goes on round the back as a pale band and narrows under the arm |
| 2 | Man's armhole: the shirt now lies under the panels at the arm, as on the woman |
| 3 | Bracer: the last scale ends in one clean edge above the pale rim, and the straps lie down at the back of the arm |
| 4 | The hanging straps lie a little higher at the back, so the hem no longer cuts them |
| 5 | The neck folds gather behind the brooch, and the scales beside it have no loose underside |
| 6 | Run at 0.88 s: the shirt and sleeve sit lower at the top and back of the shoulder, under the mantle |
| 7 | Casting: scales and the soft layer below them now use the same mix of chest, shoulder and arm, led by the chest in front |
| Boots | The shoe goes in under a whole ankle rim, and the upper stays inside the sole, which shows as one line. Same parts, order and triangle count as before |

## Changes after the first review
| Point | Change |
|---|---|
| 1 | Front scales sweep out from the brooch to the shoulders, are shorter in the middle and have softer points. The scale beside the brooch has a whole rim |
| 2 | Chest: flat, tapering panels, with one lapped edge each (changed again above) |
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
Skin is found in 11 runs, 1 point each, all at the neck against the shirt collar: 2 to 7 mm in ten and 12 mm with the head turned 60 degrees.
No skin was seen in the close views looked at.

Looked at on both bodies, most on this build and the rest on the few builds before it: standing, run, walk, bow draw, crossbow, casting, chop, mining, one-handed and two-handed swings, fall, overhead, kneel, bend, twist, and head turned, down and back.
Each piece was also looked at worn alone. The crouch was looked at from the front only.

## Known faults
- Layers still cross in many movements, by up to 35 mm: neighboring mantle scales, the vest at the belt and the side scales against the shirt.
- In casting and the bow draw, seen from behind, a pale line crosses a shoulder scale on the drawn-in side, and small dark nicks show at some lower scale edges on the woman.
- In casting, the scales on the shoulder that swings forward still cut each other from the front (1.2 and 2.4 s, both bodies). From behind at 4.4 s one lower left scale is still cut at its edge.
- Man, walk at 0.8 s: a small dark nick at the armhole end of the pale panel. Two hairline marks on the front scales show at rest, close-up only.
- In casting at 2.4 s the bracer cuts into the vest, which shows a pale fringe above the belt. The animation causes it: a bare forearm enters the body at the same moment.
- Run, from the front: the raised thigh parts the skirt, and the strap over it shows a cut edge at 0.1 s. The reviewer accepted this.
- Some scale tips and strap edges are slightly uneven. Close-up only.
- Man, from behind: a ragged edge of dark shirt shows beside the vest at the back of the armhole. Moving the shirt further in let skin through in the run.
- Man, from behind: a thin slit shows light between the heel and the side piece of the boot. The reviewer called it optional.
- Worn without the belt, the man's vest hem shows two small notches at the back.
- Not checked: the mantle at 96 px in gray.
