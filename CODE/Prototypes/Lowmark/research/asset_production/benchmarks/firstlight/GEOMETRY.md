# Firstlight vestments: geometry

27 December 2026. First version, untextured, both bodies. Waiting for review round 1. Not in the game.

Brief: `../briefs/mage/08_FIRSTLIGHT_VESTMENTS.md`. Build: `firstlight.py`. Pictures: `firstlight_geometry.jpg`.

## What makes it its own
One pale column with one line of light. No waist, no belt, no trim.

## Counts, male / female
| Piece | Triangles | GPU vertices |
|---|---|---|
| head | 1,156 / 1,155 | 706 / 705 |
| torso | 4,914 / 4,414 | 3,690 / 3,370 |
| hands | 1,344 / 1,344 | 930 / 930 |
| legs | 4,742 / 4,792 | 3,560 / 3,600 |
| feet | 2,174 / 2,174 | 1,656 / 1,653 |
| **Set** | 14,330 / 13,879 | 10,542 / 10,258 |

## How it is built
- Body and skirt are two pieces, as the game needs, but cut from one surface with the same panels and the same weights. They meet flush at the hip; the skirt runs on 4 cm under the body.
- A wide panel in front and behind. Two long folds a side, which begin at the hip and deepen toward the hem. The hem is level at 0.10.
- The line of light is a raised bead in a shallow groove. It runs from the collar to the hem in front and behind, forks along the two edges of the collar, and crosses the hood.
- Yoke: one smooth piece with a soft point in front and behind. The sheet's shoulder caps are merged into it.
- Collar: grows out of the yoke in one curve, low and open in front.
- Sleeves: slim at the top, full below the elbow, gathered in on the forearm. Smooth lower sleeve to the palm with two faint folds; the fingers are bare on purpose.
- Pale plain shoes.
- `level` in the build file evens out the painter's gradient, or the body would be darker than the skirt at the join.

## Movement test
`lab_suite.mjs test`, 45 movements and poses on each body, 90 results. Skin in 20: 18 at the head and neck, and the thigh twice (2 mm in the fall, 8 mm in the high step). The hands were tested as closed gloves, because the lab does not have the bare-finger rule for this set yet. The test names only the deepest spot of each movement.

Looked at on both bodies: standing from the front and behind, walk, run at 0.1, 0.2 and 0.5 s from the front, side and behind, casting at 0.8, 1.2 and 2.4 s, arms overhead, kneel, crouch.

## Known faults
- Run at 0.5 s from behind: a small piece of the trousers comes through the back panel behind the knee.
- From behind, a faint light line across the back panel where body and skirt meet, clearest on the man.
- Run and kneel: over the raised thigh the front panel folds along an uneven line and shows the inside of the cloth.
- Crouch: small pieces of the trousers show at the back of the thigh.
- Casting at 1.2 s from behind: the edge of the armhole shows as a rough patch under the yoke, clearest on the woman.
- Casting at 2.4 s: the tip of the yoke crumples at the left side.
- Colors are placeholders.
