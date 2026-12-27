# Firstlight vestments: geometry

27 December 2026. Passed the independent review in round 3, untextured, both bodies. Changed after the movement check, waiting for its second look. Not in the game.

Brief: `../briefs/mage/08_FIRSTLIGHT_VESTMENTS.md`. Build: `firstlight.py`. Pictures: `firstlight_geometry.jpg`.

## What makes it its own
One pale column with one line of light. No waist, no belt, no trim.

## Counts, male / female
| Piece | Triangles | GPU vertices |
|---|---|---|
| head | 1,156 / 1,155 | 706 / 705 |
| torso | 5,108 / 4,540 | 3,922 / 3,515 |
| hands | 1,344 / 1,344 | 930 / 930 |
| legs | 6,306 / 6,448 | 4,835 / 4,928 |
| feet | 2,174 / 2,174 | 1,656 / 1,653 |
| **Set** | 16,088 / 15,661 | 12,049 / 11,731 |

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
`lab_suite.mjs test`, 45 movements and poses on each body, 90 results, with the bare-finger rule. Skin in 67: 59 are the bare hands against the sleeve, 3 the head, and 5 the thigh (2 to 9 mm: run with a staff at 0.16 s, crouch, kneel, high step, lunge). The test names only the deepest spot of each movement.

Looked at on both bodies: standing from four sides, walk, run at 0.1, 0.16, 0.2, 0.5 and 0.6 s from the front, side and behind, casting at 1.2, 2.4 and 4.4 s, chop at 0.8 s, arms overhead, kneel, crouch, high step, head bowed; the last round also being hit at 0.3 s and the walk at 0.3, 0.7 and 0.8 s from the front and side.

## Changed after the first review
- One deep fold beside each panel instead of hairlines. New sleeve shape.
- The light line at the hip is gone: the skirt's edge tilted there and caught the light.
- Run from behind: the back panel no longer clings to the leg, and a slit at the right hip is closed. The skirt's outline had one long edge there without points.
- Chop: the panel under the arm lies deeper and no longer breaks through.
- The two arms of the fork meet the center line, and the line is a little wider.

## Changed after the second review
- The lining follows the cloth 11 mm behind it. Before, it lay up to 6 cm inside, so the hem had a thick dark underside that showed as a box over a raised heel.
- In front the cloth passes more slowly from one leg to the other, so the panel no longer turns over on itself when the legs close. More room in front of the thighs, thinner trousers, and all hidden parts in the robe's color.
- The cloth under the arm goes with the arm, so no pocket hangs down in the chop.
- Under the yoke the robe is pressed in less in front; the two slits on the woman's chest were her skin.

## Changed after the movement check
- Walk at 0.3 and 0.8 s: the calf and the boot top came through beside the rear fold. The robe has more room there, and the trousers are 13 mm slimmer below the knee.
- Hit at 0.3 s: the patch on the left thigh was the trouser leg. The cloth now begins to follow the shin 10 cm lower, so it stays over a thigh that comes forward.

## Known faults
- Chop at 0.8 s: a few cloth ends and a small dark spot stay under the man's raised arm.
- Hit at 0.3 s: faint patches on the front panel in the robe's color, clearest on the man; a speck on his left thigh.
- Run at 0.2 and 0.5 s: over the raised thigh the fold closes along an uneven line and its dark bottom shows in pieces.
- Run at 0.1 and 0.6 s from behind: the foot lifts the thin hem; the fold in it is angular.
- From close by, a faint dotted line where body and skirt meet. The line of light has a gap between hood and yoke behind.
- Casting at 1.2 and 2.4 s: an uneven armhole under the yoke, and the tip of the yoke crumples at the left.
- Colors are placeholders.
