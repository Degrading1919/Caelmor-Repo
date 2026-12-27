# Firstlight vestments: geometry

27 December 2026. Second version after review round 1, untextured, both bodies. Waiting for round 2. Not in the game.

Brief: `../briefs/mage/08_FIRSTLIGHT_VESTMENTS.md`. Build: `firstlight.py`. Pictures: `firstlight_geometry.jpg`.

## What makes it its own
One pale column with one line of light. No waist, no belt, no trim.

## Counts, male / female
| Piece | Triangles | GPU vertices |
|---|---|---|
| head | 1,156 / 1,155 | 706 / 705 |
| torso | 5,108 / 4,540 | 3,910 / 3,512 |
| hands | 1,344 / 1,344 | 930 / 930 |
| legs | 6,254 / 6,398 | 4,712 / 4,821 |
| feet | 2,174 / 2,174 | 1,656 / 1,653 |
| **Set** | 16,036 / 15,611 | 11,914 / 11,621 |

## How it is built
- Body and skirt are two pieces, as the game needs, but cut from one surface with the same panels and the same weights. They meet flush at the hip; the skirt runs on 4 cm under the body.
- A wide panel in front and behind stands in front of one deep fold a side, which opens steadily toward the hem. The bottom of each fold is a darker strip, so it reads at the game's distance. One soft fold more at each side. The hem is level at 0.10.
- The line of light is a raised bead in a shallow groove. It runs from the collar to the hem in front and behind, forks along the two edges of the collar, and crosses the hood.
- Yoke: one smooth piece with a soft point in front and behind. The sheet's shoulder caps are merged into it.
- Collar: grows out of the yoke in one curve, low and open in front.
- Sleeves: slim at the top, widening slowly, fullest just before they are gathered in on the forearm. Smooth lower sleeve to the palm with two faint folds; the fingers are bare on purpose.
- Pale plain shoes.
- `level` in the build file evens out the painter's gradient, or the body would be darker than the skirt at the join.

## Movement test
`lab_suite.mjs test`, 45 movements and poses on each body, 90 results, with the bare-finger rule. Skin in 67: 59 are the bare hands against the sleeve, 3 the head, and 5 the thigh (3 to 9 mm: run with a staff at 0.16 s, crouch, kneel, high step, lunge). The test names only the deepest spot of each movement. In the pictures of the run at 0.16 s and the crouch no thigh skin shows.

Looked at on both bodies: standing from four sides, walk, run at 0.1, 0.16, 0.2, 0.5 and 0.6 s from the front, side and behind, casting at 1.2, 2.4 and 4.4 s, chop at 0.8 s, arms overhead, kneel, crouch, high step, head bowed.

## Changed after the first review
- One deep fold beside each panel instead of hairlines. New sleeve shape.
- The light line at the hip is gone: the skirt's edge tilted there and caught the light.
- Run from behind: the back panel no longer clings to the leg, and a slit at the right hip is closed. The skirt's outline had one long edge there without points.
- Chop: the panel under the arm lies deeper and no longer breaks through.
- The two arms of the fork meet the center line, and the line is a little wider.

## Known faults
- Chop at 0.8 s: a small dark pocket with cloth ends stays under the raised arm, larger on the man. Cutting away more of the shirt bares the upper arm.
- Run at 0.1 and 0.6 s from behind: the raised foot lifts the hem, and calf and shoe come out beneath it along a hard edge.
- Run at 0.5 s from the side: the fold over the raised thigh still has an uneven edge.
- Kneel: a small patch of the trousers shows on the raised thigh. Crouch: pieces of them behind the thigh.
- From close by, a faint dotted line where body and skirt meet.
- Casting at 1.2 and 2.4 s: an uneven armhole under the yoke, and the tip of the yoke crumples at the left.
- Colors are placeholders.
