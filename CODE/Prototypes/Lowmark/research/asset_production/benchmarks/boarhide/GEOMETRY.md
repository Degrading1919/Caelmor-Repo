# Boarhide: geometry

27 December 2026. First version for review, untextured, both bodies. Not in the game.

Brief: `../briefs/ranged/01_BOARHIDE.md`. Build: `boarhide.py`, with the cape weights and bristle tufts in `../tools/drape.py`. Pictures: `boarhide_geometry.jpg`.

## What makes it its own
A few thick slabs with a pale raw edge, joined by stitches as big as a hand, under one stiff bristle ridge that runs across the shoulders.

## Counts, male / female
| Piece | Triangles | GPU vertices |
|---|---|---|
| head | 1,088 / 1,088 | 814 / 814 |
| torso | 5,018 / 5,036 | 5,091 / 5,138 |
| hands | 3,180 / 3,178 | 2,887 / 2,925 |
| legs | 3,364 / 3,364 | 2,561 / 2,560 |
| feet | 4,134 / 4,134 | 3,904 / 3,880 |
| **Set** | 16,784 / 16,800 | 15,257 / 15,317 |

## Changes from the brief
- The bristles are 9 tufts on each side with four teeth each, 18 in all.
- 16 stitches instead of 12: the hip slabs carry one in front and one behind.
- The trousers are plain cloth, but the boots, cuffs and everything over the trousers are this set's own.

## Movement test
`lab_suite.mjs test`, 45 movements and poses on each body, 90 results.
- Skin: 11 results at the neck, 1 to 2 points each, up to 7 mm in game movements and 12 mm in the head turn pose.
- No piece is reported as stretched.

Looked at on both bodies: standing, walk, run, bow, overhead, casting, chop, one- and two-handed swing, kneel, crouch, twist, head turned and bent down, arms back.

## Known faults
- Casting, arm pulled across the chest: the cape folds over the front of the vest, and the end of a stitch shows at its edge. At 1.6 s the top of the sleeve makes a small point.
- Crouch and kneel: the thigh comes out between the hip slabs.
- Colors are placeholders.
