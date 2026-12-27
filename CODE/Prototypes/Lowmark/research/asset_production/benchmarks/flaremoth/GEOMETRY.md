# Flaremoth silk: geometry

27 December 2026. First version, untextured, both bodies. Waiting for review round 1. Not in the game.

Brief: `../briefs/mage/07_FLAREMOTH_SILK.md`. Build: `flaremoth.py`. Pictures: `flaremoth_geometry.jpg`.

## What makes it its own
Thin red-gold layers that hang like broken glass over black. Nothing is the same on both sides.

## Counts, male / female
| Piece | Triangles | GPU vertices |
|---|---|---|
| head | 1,254 / 1,253 | 955 / 962 |
| torso | 6,382 / 6,349 | 4,740 / 4,752 |
| hands | 2,528 / 2,528 | 2,068 / 2,071 |
| legs | 6,105 / 6,231 | 5,093 / 5,238 |
| feet | 3,182 / 3,182 | 2,578 / 2,579 |
| **Set** | 19,451 / 19,543 | 15,434 / 15,602 |

## How it is built
- Skirt: one stepped shell (`../tools/shell.py`), each place belongs to its topmost layer only. Four outer layers and a narrow ribbon over a black under-robe with a broken hem. Short at the left front, long at the right and behind, with one great point behind the right leg.
- Every hem is a row of long slants that each end in one steep break. A ridge runs from each low point up to the waist, so a layer hangs in flat facets.
- Cape: two layers in one shell, five or six uneven points, longest behind on the right. The ends cross at the left front. A loose cowl in two folds over it.
- One amber glass drop, six-sided, 9 cm, in a loop of charred wire on the left breast. It moves with the chest.
- Body: fitted black, one red strip that crosses to the left shoulder. Thin silk wound round the waist, no knot.
- Sleeves: three thin broken layers that open at the elbow. Dark wrappings; the fingers are bare on purpose.
- Hood: slim, with one layer that splits off behind and ends in a point on the right.
- Trousers under the skirt have its colors, so a raised thigh that presses against the cloth reads as cloth.

## Movement test
`lab_suite.mjs test`, 45 movements and poses on each body, 90 results. Skin in 15, all at the head and neck. The hands were tested as closed gloves, because the lab did not have the bare-finger rule for this set yet.

Looked at on both bodies: standing from four sides, walk, run at 0.1, 0.2, 0.35 and 0.5 s from the front, side and behind, casting at 0.8, 1.2 and 2.4 s, chop at 0.8 s, kneel, crouch, head bowed.

## Known faults
- Run at 0.5 s from the side: over the raised thigh the edges break off along an uneven line, where the thigh presses against the cloth.
- Kneel: a dark opening beside the ribbon.
- Chop at 0.8 s: the sleeve layers and cape points crowd at the raised arm.
- A fine dark line on the left shoulder where the ends of the cape cross.
- The brief sets the long rear point at 0.09; it ends at 0.125, as its note on the run suggests.
- Colors are placeholders.
