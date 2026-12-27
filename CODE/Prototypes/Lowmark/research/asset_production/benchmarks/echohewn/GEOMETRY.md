# Echohewn Mantle benchmark: untextured geometry

27 December 2026. Fourth version, with Collin's corrections and two small fixes from the independent review. The second version passed (`../review/ECHOHEWN_GEOMETRY.md`, round 2) and Collin approved its upper body. One small fix followed on the woman's legs piece: the trousers sit further in, so no brown corner shows beside the apron in the walk. Not approved, and not in the game.
Built by [echohewn.py](echohewn.py) with [hide.py](../tools/hide.py) and [plate.py](../tools/plate.py). Models: `../glb/echohewn_<head|torso|hands|legs|feet>_<male|female>.glb`.
Picture: [both bodies and black outlines](echohewn_geometry.jpg). Brief: [03_ECHOHEWN.md](../briefs/03_ECHOHEWN.md).

| Piece | Triangles, male / female | GPU vertices | Where they went |
|---|---|---|---|
| head | 882 / 882 | 568 / 568 | Pointed hood that leans back and widens toward the collar, cream edge, dark lining |
| torso | 5,042 / 5,050 | 3,800 / 3,836 | Stiff mantle with an inside, open collar, two horns with loops, robe body, cream column, full sleeves with outer flaps |
| hands | 1,712 / 1,712 | 1,402 / 1,402 | Wraps from wrist to knuckles in overlapping bands, bare fingers |
| legs | 5,312 / 5,312 | 3,915 / 3,916 | Belt and buckle, apron, outer sweep, split back tails, pleated underskirt, trousers |
| feet | 2,572 / 2,572 | 2,014 / 2,008 | Ankle boot with folded cuff, strap, toe piece and sole |
| Whole set | 15,520 / 15,528 | 11,699 / 11,730 | |

One mesh and one material per piece. The colors are placeholders for the painted textures.

## Collin's corrections, 27 December
| Collin | Change |
|---|---|
| "Increase the lower robe's outward flare" | The skirt widens more below the knee (28 mm a side at the hem). The outer sweep curves away from it from knee height, so its corner now stands out past the hem in front and back view |
| "Restore greater separation between outer and inner garment layers" | The sweep stands up to 7 cm off the shared skirt surface at its lower corner, the underskirt lies up to 5 cm inside it. The sweep's lowest point moved behind the hip, so its pale lining shows from the front |
| "Refine how the horn ornaments sit against the shoulders" | The horns lie along the shoulder, sunk slightly into the mantle. Only the last quarter of the thick end lifts off, by about 3 cm instead of 5 |

Files changed: torso and legs, both bodies. Parts and their order are the same.

After the review of 5de1a57:

| Point | Change |
|---|---|
| The sweep's lowest corner stuck out like a flag | It swings out in a round curve and rolls in again at the hem. The hem's low point is broader. One more row of faces, 124 triangles |
| Man, casting at 1.2 s: two small holes on the chest | One was the shirt, which now lies deeper under the mantle. The other was the mantle's own left corner; the pull of the arm now spreads over more of the front |
| Man, run at 0.5 s from behind: ragged patch beside the sweep | Behind, the sweep shares the weights of the skirt below it, like the tail |

## Changes after the first review
| Point | Change |
|---|---|
| 1. Skirt in idle | Both legs carry the middle together, so the apron keeps its width and point, and the cream panel stays visible below it |
| 2. Skirt in the run | The skirt bends at the knee over a longer stretch and follows the lower leg, so the tails lift over the boot with whole edges. Tail and sweep are 7 mm thick, so the lining no longer comes through |
| 3. Mantle in casting | The shoulder's pull now builds up slowly from the middle of the back. The man's slit is gone. On the woman a nick of a few millimetres is left |
| 4. Sleeves | The flap widens to a point near the elbow. The sleeve hangs lowest just above the cuff, with two modeled folds |
| 5. Hood and collar | The point leans back and the hood is widest just above the collar. The collar rises at the sides, dips at the back and leans out less there |
| 6. Horns | Both ends taper. The two loops are kept |
| Collar sliver | It was the end of the hood's rim coming through the woman's collar. The hood is narrower there |

## Changes after the painted set was reviewed (weights only, no shape changed)
| Point | Change |
|---|---|
| Woman, mantle in the walk | The weights now run evenly over the front instead of in small steps, and start further from the center, so the painted slots and the hem stay whole. Her horns stay fully on the shoulder, like the man's, so in the walk their tips lie over part of the slots; the slots are to be moved in the paint |
| Both bodies, back tail in casting | Behind, the tail shares the weights of the underskirt right below it (man 50%, woman 78%), so the underskirt no longer breaks the cream edge |

Files changed: woman's torso, both legs. Checked by laying the new weights on the painted models in a scratch folder.

## Over the brief's estimates
The brief estimated 9,100 to 13,200 triangles for the set. Torso and legs are just above their ranges; hands and feet are well above.
- Torso and legs: the mantle, tails, sweep and apron have a real inside face, because it shows in motion.
- Hands: the brief suggested one thickness step with painted strips. The bands are modeled, so the wraps read from the side.
- Feet: the strap, toe piece, cuff and sole are separate shapes.

## Differences from the brief
- The sleeve cuff ends higher than the brief's 0.88 / 0.92 m, so the wraps show.
- Skirt and apron: the middle follows both legs together instead of being split. In a long step a trouser leg can show beside the cream panel.
- The mantle follows the upper arm at up to 80% of the shoulder's share in front and 50% behind, not about a third. With less, the arm came through it.
- Slots and flutes are left for the paint.

## Motion test
`lab_suite.mjs test`, 44 movements and poses on each body, run again on the corrected shapes: nothing stretches.
Skin is found in 60 runs, all at the hands, where the palm or thumb base comes through the wraps, by 5 to 31 mm. None was noticed in the close views.
The first version ran at 11.3 ms a frame on the RTX 5070 and 14.2 ms on the Radeon with 50 characters (`../../integration/BENCHMARK_TESTS.md`). This version has slightly fewer triangles and has not been measured again.

Looked at closely on both bodies, some on this build and the rest on the few builds before it: standing, idle, walk and run from front, side and behind, casting with and without a staff, bow draw, crossbow, block, one-handed and two-handed swings, thrust, chop, mining, hit, fall, kneel, crouch, overhead, arms back, and head turned, down and back. Each piece was also looked at worn alone, except the hood.

Corrected shapes looked at on both bodies: standing, walk, run and casting from several sides, kneel and crouch.

## Known faults
- Deep crouch, from the front: patches of the layer below show through the tails on both thighs. The kneel tears the sweep's edge. Both are test poses, not game movements.
- Woman, casting at 0.88 to 0.96 s from behind: a nick of a few millimetres in the tail's cream edge.
- Layers cross in many movements, by up to 35 mm: hood and collar, robe and belt in the chop, sleeve and robe.
- Casting, from behind: a nick of a few millimetres in the woman's mantle below the collar. At 1.8 s, with the arm across the back, a corner of the sleeve comes through beside the mantle.
- Run at 0.19 and 0.85 s, from behind: on the woman a small tip of brown shows through the underskirt's hem above the boot.
- Run at 0.45 to 0.55 s, from the front: small brown spots of trouser show beside the apron on both bodies. On the man, brown also shows in a narrow gap above the belt from 0.4 to 0.55 s.
- Run at 0.5 s: the underskirt's hem is stepped between the tails, and small dark slits show at the edge of the outer sweep on the man's right hip.
- Run at 0.3 and 0.4 s: a small uneven fold of shirt behind the woman's arm.
- Bow draw and deep crouch from behind: uneven pieces, accepted by the reviewer.
