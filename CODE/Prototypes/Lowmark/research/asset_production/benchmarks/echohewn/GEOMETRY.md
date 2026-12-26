# Echohewn Mantle benchmark: untextured geometry

26 December 2026. First version sent for independent review. Not approved, and not in the game.
Built by [echohewn.py](echohewn.py) with [hide.py](../tools/hide.py) and [plate.py](../tools/plate.py). Models: `../glb/echohewn_<head|torso|hands|legs|feet>_<male|female>.glb`.
Picture: [both bodies and black outlines](echohewn_geometry.jpg). Brief: [03_ECHOHEWN.md](../briefs/03_ECHOHEWN.md).

| Piece | Triangles, male / female | GPU vertices | Where they went |
|---|---|---|---|
| head | 882 / 882 | 566 / 566 | Pointed hood with a cream edge, dark lining, soft swell at the nape |
| torso | 5,118 / 5,122 | 3,841 / 3,845 | Stiff mantle with an inside, open collar, two horns with loops, robe body, cream column, full sleeves with outer flaps |
| hands | 1,712 / 1,712 | 1,402 / 1,402 | Wraps from wrist to knuckles in overlapping bands, bare fingers |
| legs | 5,188 / 5,188 | 3,831 / 3,834 | Belt and buckle, apron, outer sweep, split back tails, pleated underskirt, trousers |
| feet | 2,572 / 2,572 | 2,014 / 2,008 | Ankle boot with folded cuff, strap, toe piece and sole |
| Whole set | 15,472 / 15,476 | 11,654 / 11,655 | |

One mesh and one material per piece. The colors are placeholders for the painted textures.

## Over the brief's estimates
The brief estimated 9,100 to 13,200 triangles for the set. Torso and legs are just above their ranges; hands and feet are well above.
- Torso and legs: the mantle, tails, sweep and apron have a real inside face, because it shows in motion.
- Hands: the brief suggested one thickness step with painted strips. The bands are modeled, so the wraps read from the side.
- Feet: the strap, toe piece, cuff and sole are separate shapes.

## Differences from the brief
- The sleeve cuff ends higher than the brief's 0.88 / 0.92 m, so the wraps show.
- Skirt and apron: the two halves blend across the middle instead of being split, so no gap opens at the center.
- The mantle follows the upper arm at up to 80% of the shoulder's share, not about a third. With less, the arm came through it.
- Slots and flutes are left for the paint.

## Motion test
`lab_suite.mjs test`, 44 movements and poses on each body, run on this version: nothing stretches.
Skin is found in 60 runs, all at the hands, where the palm or thumb base comes through the wraps, by 5 to 31 mm. None was noticed in the close views.
Speed has not been measured for this set.

Looked at closely on both bodies, most on this build and the rest on the few builds before it: standing, run and walk from front, side and behind, idle, casting with and without a staff, bow draw, one-handed swing, fall, kneel, crouch, overhead, and head turned and back. Each piece was also looked at worn alone, except the hood.

## Known faults
- Layers cross in many movements, by up to 35 mm: hood and collar, robe and belt in the chop, sleeve flap and forearm in casting.
- Casting at 1.2 s: a long thin crease in the man's mantle at the back, and a small dark nick near its front hem.
- Bow draw from behind: a dark patch at the mantle hem and, on the woman, jagged pieces of shirt over the robe.
- Run at 0.5 s from behind: the raised leg opens the outer sweep, and a few small torn pieces of its lining show beside the tail, more on the man.
- Run from the front: the apron folds sharply between the legs.
- Run at 0.2 and 0.88 s: a small uneven fold of shirt behind the woman's arm.
- Crouch from behind: the sweep and tails cross and show ragged edges at the hips.
