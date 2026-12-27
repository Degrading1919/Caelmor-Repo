# Homespun: geometry

27 December 2026. First version for review, untextured, both bodies. Not in the game.

Brief: `../briefs/mage/01_HOMESPUN.md`. Build: `homespun.py`, with the skirt surface, frayed hems and twisted rope in `../tools/robe.py`. Pictures: `homespun_geometry.jpg`.

## What makes it its own
A real twisted rope with a big knot and two hanging ends, sleeves pushed up in two fat rolls, frayed hems at three heights, and one square, crooked patch.

## Counts, male / female
| Piece | Triangles | GPU vertices |
|---|---|---|
| head | 928 / 928 | 582 / 582 |
| torso | 4,130 / 4,148 | 2,760 / 2,766 |
| hands | 3,548 / 3,546 | 2,936 / 2,973 |
| legs | 7,671 / 7,444 | 6,480 / 6,251 |
| feet | 2,342 / 2,342 | 1,768 / 1,762 |
| **Set** | 18,619 / 18,408 | 14,526 / 14,334 |

## Changes from the sheet
- Three hems instead of five, and no leather tabs on the cape, as the brief rules.
- A thin linen sleeve covers the elbow, because the chest piece hides the skin of the whole arm.
- The fingers wear a thin glove, because a hand piece hides the whole hand. On the sheet they are bare, as on Echohewn. They can be bare here too once the test page and the game treat this set like Echohewn.

## Movement test
`lab_suite.mjs test`, 45 movements and poses on each body, 90 results.
- Skin: 13 results at the head and neck, 1 to 2 points each, up to 8 mm in game movements and 12 mm in the head turn pose. None at the legs.
- The skirt cloth stretches with the legs, as on Echohewn. It is reported in most movements.

Looked at on both bodies: standing, walk, run from three sides, casting with and without a staff, overhead, crouch, kneel, high step.

## Known faults
- Crouch: a few small specks of the under-robe come through the outer cloth over the thighs.
- Run, kneel and high step: the patch narrows as the cloth folds between the legs. In the kneel the start of the hanging rope ends lifts off the hip.
- Casting: the cape bunches over the raised arm.
- Colors are placeholders.
