# Ash hound pelt: geometry

27 December 2026. First version for review, untextured, both bodies. Not in the game.

Brief: `../briefs/ranged/03_ASH_HOUND_PELT.md`. Build: `ashhound.py`, with the fur clumps and small buckles in `../tools/fur.py`. Pictures: `ashhound_geometry.jpg`.

## What makes it its own
One lopsided pelt, long over the right arm and to a point behind it, short on the left, tied in a leather knot on the left collarbone. Everything else is slim, dark and strapped.

## Counts, male / female
| Piece | Triangles | GPU vertices |
|---|---|---|
| head | 1,012 / 1,012 | 710 / 710 |
| torso | 5,700 / 5,718 | 4,392 / 4,401 |
| hands | 3,708 / 3,706 | 3,172 / 3,206 |
| legs | 3,864 / 3,864 | 2,977 / 2,978 |
| feet | 5,018 / 5,018 | 4,128 / 4,133 |
| **Set** | 19,302 / 19,318 | 15,379 / 15,428 |

## How the fur is built
- One smooth sheet carries long pointed clumps that grow out of it. They overlap in three rows and lie densest along the edge.
- Every clump differs in length, width, direction and bend. The color fades from the root to a pale tip without steps.
- Each clump moves almost as one stiff piece, so it does not crumple where the pelt folds.

## Changes from the sheet
- Iron plates at elbow, wrist and shin only, and a plain blunt shield below the knee, as the brief rules.
- The longest clumps are longer than the brief's 14 cm, up to about 24 cm at the tip behind, because short ones looked like scales.

## Movement test
`lab_suite.mjs test`, 45 movements and poses on each body, 90 results.
- Skin in 11 results, 1 point each at the head, up to 7 mm in game movements and 12 mm in the head turn pose.
- No stretched parts.

Looked at on both bodies: standing, neck, walk, run, bow from front and back, casting at 2.4 and 4.4 s from front and back, two-handed swing, chopping, crouch, kneel, high step, arms overhead, arms back. The bow was drawn with the right arm only: the test has no movement for the other arm.

## Known faults
- Casting, from behind: part of the left sleeve shows between the short clumps.
- High step and crouch: the raised thigh pushes the center tab and cloth out of sight.
- Colors are placeholders.
