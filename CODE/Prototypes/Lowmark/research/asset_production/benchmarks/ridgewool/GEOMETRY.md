# Ridge wool: geometry

27 December 2026. First version for review, untextured, both bodies. Not in the game.

Brief: `../briefs/mage/02_RIDGE_WOOL.md`. Build: `ridgewool.py`. Pictures: `ridgewool_geometry.jpg`.

## What makes it its own
A great felt bell: skirt and sleeves widen steadily to heavy hems, every edge is a thick round roll, and there is one warm stripe.

## Counts, male / female
| Piece | Triangles | GPU vertices |
|---|---|---|
| head | 1,096 / 1,096 | 680 / 680 |
| torso | 4,566 / 4,584 | 2,591 / 2,602 |
| hands | 2,528 / 2,528 | 2,072 / 2,072 |
| legs | 5,024 / 5,024 | 3,132 / 3,129 |
| feet | 2,342 / 2,342 | 1,768 / 1,762 |
| **Set** | 15,556 / 15,574 | 10,243 / 10,245 |

Felt has few folds, so the set stays well below 20,000.

## Changes from the sheet
- The curly surface is left out, as the brief rules.
- The skirt has a few broad, shallow folds only.
- The stripe is geometry in two values, so its edges stay sharp.
- Bare fingers: only the wraps are modeled. The game needs the same rule for hiding skin as for Echohewn and Homespun.

## Movement test
`lab_suite.mjs test`, 45 movements and poses on each body, 90 results.
- Skin in 60 results, all at the edge of the wraps on the bare hands: 1 to 13 points, up to 19 mm at the thumb. None elsewhere.
- No stretched parts.
- Each wide sleeve follows its own arm only, so it keeps its round opening beside the skirt.

Looked at on both bodies: standing, neck from front and back, walk, run from four sides, casting at 2.4 and 4.4 s from front and back, casting with a staff, bow, slash, mining, fall, crouch, kneel, high step, arms overhead.

## Known faults
- High step and kneel: the overlapping front folds over itself on the raised thigh, with a dark, uneven edge at the slit.
- Casting: the hand resting at the waist comes through the hem of the cape.
- Colors are placeholders.
