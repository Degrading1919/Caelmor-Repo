# Copper: geometry

27 December 2026. First version for review, untextured, both bodies. Not in the game.

Brief: `../briefs/plate/01_COPPER.md`. Build: `copper.py`, with the round helpers in `../tools/dish.py`. Pictures: `copper_geometry.jpg`.

## What makes it its own
A few plump, hammered domes tied over a leather jerkin. Every outline bulges, nothing ends in a point, most of the chest is leather round one disc, and rawhide lacing holds it together instead of rivets.

## Counts, male / female
| Piece | Triangles | GPU vertices |
|---|---|---|
| head | 1,374 / 1,374 | 1,102 / 1,114 |
| torso | 5,250 / 5,244 | 4,268 / 4,302 |
| hands | 2,548 / 2,546 | 2,317 / 2,346 |
| legs | 4,552 / 4,552 | 4,156 / 4,154 |
| feet | 1,830 / 1,830 | 1,514 / 1,492 |
| **Set** | 15,554 / 15,546 | 13,357 / 13,408 |

## Movement test
`lab_suite.mjs test`, 45 movements and poses on each body, 90 results.
- Skin: 8 results at the neck. Four are 1 point of 2 to 3 mm. The other four are in casting: 7 points up to 13 mm on one body, 1 point of 14 mm on the other, both under the collar. No skin was seen there from behind at close range.
- Shape change in plates: only the upper hip petals, in 26 results, because they follow the thigh and the hips together. They shorten to 0.86 in the run and to about 0.76 in the crouch and high step.

Looked at on both bodies: standing, walk, run, bow, overhead, casting, block, chop, one- and two-handed swing, kneel, crouch, head down.

## Known faults
- Casting, arm pulled across the chest: the shirt and the edge of the jerkin show in the armhole, as on Steel and Iron.
- Overhead: the shoulder caps turn up beside the helmet and stay clear of the brim.
- Crouch: the petals leave the front of the thigh bare.
- Colors are placeholders.
