# Ash hound pelt: geometry

27 December 2026. Second version, after review round 1, untextured, both bodies. Not in the game.

Brief: `../briefs/ranged/03_ASH_HOUND_PELT.md`. Build: `ashhound.py`, with the fur and small buckles in `../tools/fur.py`. Pictures: `ashhound_geometry.jpg`.

## What makes it its own
One lopsided pelt, long over the right arm and to a point behind it, short on the left, tied in a leather knot on the left collarbone. Everything else is slim, dark and strapped.

## Counts, male / female
| Piece | Triangles | GPU vertices |
|---|---|---|
| head | 1,012 / 1,012 | 710 / 710 |
| torso | 7,498 / 7,516 | 5,513 / 5,558 |
| hands | 3,708 / 3,706 | 3,171 / 3,205 |
| legs | 6,560 / 6,560 | 5,081 / 5,089 |
| feet | 5,018 / 5,018 | 4,109 / 4,099 |
| **Set** | 23,796 / 23,812 | 18,584 / 18,661 |

## How the fur is built
- Three continuous sheets lie one over the other. On the pelt all three start and end at the knot; on the hips there are two, and they start below the belts.
- The lower edge of each sheet breaks into large, plump, tapering tips of uneven width, some with a nick at one side. The valleys between them run up into the sheet as long furrows, so there are no roots and no separate blades.
- The sheet is dark. Only the last 3 to 5 cm of a tip turn pale, point by point.
- Each tip moves almost as one stiff piece.

## Changed after review round 1
- Fur on pelt, chest and hips rebuilt as above; before, it was made of single clumps that read as leaves.
- The fur crosses the chest to the knot, and the scarf is one thin fold.
- Shin plates as wide as the shin, still plain and blunt. Iron cuffs closer to the arm.
- The dark patch on the vest below the fur was the shirt showing through; it is gone.

## Changes from the sheet
- Iron plates at elbow, wrist and shin only, and a plain blunt shield below the knee, as the brief rules.
- Behind, the tips fall straighter than on the sheet and only their ends bend to the right. Combed along the slanting edge they broke into slivers.

## Movement test
`lab_suite.mjs test`, 45 movements and poses on each body, 90 results.
- Skin in 10 results, 1 point each at the head, up to 7 mm.
- No stretched parts.

Looked at on both bodies, without cast shadow: standing from all sides, walk, run, bow from behind, casting at 2.4 and 4.4 s from behind, high step. The bow was drawn with the right arm only: the test has no movement for the other arm.

## Known faults
- Bow drawn: the fur behind the right shoulder folds up under the raised arm.
- High step: the raised thigh pushes the center tab and cloth out of sight.
- Colors are placeholders.
