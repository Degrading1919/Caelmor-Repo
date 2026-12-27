# Ember-hardened hide: geometry

27 December 2026. Fourth version, passed the independent review and the movement check; front cloth changed again after the reviewer's second look, untextured, both bodies. Not in the game.

Brief: `../briefs/ranged/07_EMBER_HARDENED_HIDE.md`. Build: `emberhide.py`. Pictures: `emberhide_geometry.jpg`.

## What makes it its own
Hide hardened over embers: flat faces, straight edges and lower rims that curl outward, each with a thin ember-colored edge. A two-layer short cloak closed off-center on the left collarbone, olive cloth between the plates.

## Counts, male / female
| Piece | Triangles | GPU vertices |
|---|---|---|
| head | 836 / 836 | 657 / 671 |
| torso | 5,028 / 5,030 | 4,263 / 4,348 |
| hands | 2,596 / 2,594 | 2,947 / 3,011 |
| legs | 3,596 / 3,596 | 3,496 / 3,489 |
| feet | 3,598 / 3,598 | 3,380 / 3,365 |
| **Set** | 15,654 / 15,654 | 14,743 / 14,884 |

## How it is built
- Plates are cut from flat faces (`flat`) and curl at the lower edge (`curl`); few columns and a low smoothing angle keep the facets.
- Torso: a hide vest with a wedge-shaped chest plate in two steps, front and back, and straps at the sides. The plates bend with the back only, so the armhole keeps a clean edge; the olive sleeve takes the pull of the arm.
- Cloak: two layers with an ember rim, a gathered fold at the throat and a six-sided pin. It stays with the chest along the spine and follows the arms at the sides.
- Hips: three curled plates on each side, one over the other; olive cloth in front and behind.
- Knees: a six-sided flat cap that follows the thigh. Shins: one long wedge plate on straps.
- Forearms: a wedge plate with an elbow point, a wrist plate and a plate on the hand.
- Hood: boiled leather in flat faces, wide at the lower edge, straight up to a point.

## Movement test
`lab_suite.mjs test`, 45 movements and poses on each body, 90 results.
- Skin in 11 results, all at the head, 2 to 7 mm, inside the hood.

Looked at on both bodies, with bare skin marked: standing from all sides, walk, run at 0.2 and 0.5 s, casting at 0.8, 1.2, 2.4 and 4.4 s, chopping at 0.7 and 0.8 s, kneel, crouch from behind, overhead, head bowed.

## Changed after round 1
- Trousers close to the leg, without a step around the thigh.
- Cape shorter behind with a point in the middle; folds run to the pin.
- The lower edges and corners of the chest plates stand off the body, by different amounts.
- Armhole rebuilt the way Fell Stag has it.

## Known faults
- Front cloth: the change from one thigh to the other is spread over the whole width. In the run at 0.1 and 0.2 s the hem still has a step beside the raised thigh, and at 0.5 s the upper corner lies over the buckle.
- Casting at 4.4 s from behind, woman: a dark hole and a slit in the lower cape layer.
- Chop at 0.8 s: ragged green cloth ends under the arm.
- Colors are placeholders.

