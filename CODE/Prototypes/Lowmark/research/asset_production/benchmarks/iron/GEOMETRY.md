# Iron: geometry

27 December 2026. First version, untextured, both bodies. It waits for the independent review. Not in the game.

Brief: `../briefs/plate/02_IRON.md`. Build: `iron.py`, with the flat panel helpers in `../tools/slab.py`. Pictures: `iron_geometry.jpg`.

## What makes it its own
Flat slabs with cut corners. The panels are flat between a few key points instead of curving, the helmet is a flat-topped cylinder, the shoulders are square boxes in two layers, and every plate ends in a straight edge. There is no point, ridge or fluting anywhere, which is what separates it from Steel.

## Counts, male / female
| Piece | Triangles | GPU vertices |
|---|---|---|
| head | 1,216 / 1,216 | 1,330 / 1,321 |
| torso | 2,893 / 2,897 | 3,387 / 3,395 |
| hands | 1,610 / 1,608 | 1,836 / 1,877 |
| legs | 4,320 / 4,322 | 4,805 / 4,808 |
| feet | 1,640 / 1,640 | 2,014 / 1,988 |
| **Set** | 11,679 / 11,683 | 13,372 / 13,389 |

GPU vertices are higher than triangles because flat faces cannot share corners.

## Changes from the sheet
- Second skirt layer and mail are kept, so the thigh is never bare between the slabs.
- The rear yoke is a separate cut-corner plate with four rivets.
- Colors are placeholders.

## Movement test
`lab_suite.mjs test`, 45 movements and poses on each body, 90 results.
- Skin: 6 results, 1 point each at the neck, 2 to 3 mm. Not looked at up close.
- Shape change in plates: the hip slabs and their straps squeeze in 27 results, because they follow the thigh and the hips together. The hip slabs shorten to 0.85 at most in the run and 0.74 in the high step pose; the straps to 0.75 in the crouch. No other piece changes shape.

Looked at on both bodies: standing, walk, run, bow, overhead, casting, chop, two-handed swing, kneel, crouch, bend, head down, arms back.

## Known faults
- Casting, arm pulled across the chest: the mail at the armhole shows as a dark patch, as on Steel.
- Overhead: the shoulder boxes turn up beside the helmet and lie over the yoke.
- Run: the front straps sink partly under the slabs, and the rear center plate lifts away from the seat.
- Head bent down: the face plate meets the collar.
- Shoulder boxes cross the chest plate by up to 35 mm in about 20 movements by the test's measure. In the views looked at they overlap without a torn edge.
