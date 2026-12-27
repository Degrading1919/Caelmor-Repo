# Boarhide: geometry

27 December 2026. Second version, after review round 1, untextured, both bodies. Not in the game.

Brief: `../briefs/ranged/01_BOARHIDE.md`. Build: `boarhide.py`, with the cape weights and bristle tufts in `../tools/drape.py`. Pictures: `boarhide_geometry.jpg`.

## What makes it its own
A few thick slabs with a pale raw edge, joined by stitches as big as a hand, under one stiff bristle ridge that runs across the shoulders.

## Counts, male / female
| Piece | Triangles | GPU vertices |
|---|---|---|
| head | 1,204 / 1,204 | 958 / 958 |
| torso | 4,710 / 4,728 | 5,268 / 5,275 |
| hands | 3,196 / 3,194 | 3,060 / 3,100 |
| legs | 3,364 / 3,364 | 2,565 / 2,564 |
| feet | 4,246 / 4,246 | 4,644 / 4,638 |
| **Set** | 16,720 / 16,736 | 16,495 / 16,535 |

## Changed after round 1
- Bristles: 70 narrow, ridged strands of uneven length on each side, in two rows over a base strip. The boot tops are a thick roll with two rows of the same strands.
- Cape, hip slabs and cuffs have a flat, wide, uneven raw edge. Cape and hip slabs are thicker.
- Man: the cape stands further out behind the arm and the sleeve is slimmer under it, so the cape lies over the sleeve.
- Clasp: a round leather disc with a cross. Forearm cuffs: flat, flared bands.
- Hood: the seam runs down to the edge above the forehead and carries a cross. The trousers are wider and fold over the boots.

## Changes from the brief
- 18 stitches instead of 12, about as many as on the sheet.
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
