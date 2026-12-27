# Hollowglass: geometry

27 December 2026. Untextured, both bodies. Second version, after review round 1; waiting for its second review. Not in the game.

Brief: `../briefs/plate/09_HOLLOWGLASS.md`. Build: `hollowglass.py`. Pictures: `hollowglass_geometry.jpg`.

## What makes it its own
A plain black soldier's armor with pieces of it replaced by red glass. Broken left, plain right: left shoulder, forearm and knee are glass, one large shard goes through the chest and its tip comes out behind the left shoulder blade. The steel is smooth and quiet, and no two glass edges match.

## Counts, male / female
| Piece | Triangles | GPU vertices |
|---|---|---|
| head | 1,599 / 1,599 | 1,382 / 1,389 |
| torso | 4,057 / 4,075 | 3,705 / 3,722 |
| hands | 2,372 / 2,370 | 2,255 / 2,291 |
| legs | 6,021 / 6,021 | 5,775 / 5,789 |
| feet | 1,570 / 1,570 | 1,319 / 1,325 |
| **Set** | 15,619 / 15,635 | 14,436 / 14,516 |

## How it is built
- Glass driven into steel: `shard`, a thick slab with a broken outline, two broad faces that meet in one soft crease, a slanted rim and a thin metal lip that sags round it. Used for chest, brow and right hip. `spike` is the point that comes out of the back.
- Glass plates: left shoulder, forearm and knee are thick plates over a few large flat planes. `Net` sets the broken edge corner by corner, so the edge is jagged and the face stays broad. The knee glass bends round the leg and sits in a plain metal cup.
- Left and right differ, so most plates are built one-sided (`both=False`); `right` and `rb` give the same surface and bones on the right side.
- Chest and back are one plate each over a waist plate, with a soft center ridge, a break under the chest and a center line down the back. The waist plate reaches high under the back, so it stays closed when bending forward.
- Skirt: uneven leaves in two layers, the right one lapping far across; all share one field of weights. Mail in the gap.
- Helmet: close skull with a slim ridge, brow edge dipping to a point, two cheek plates that leave a narrow Y-shaped opening.

## Decisions, following the brief
- Amount of glass as on the sheet, about a quarter, not the 40 to 55 percent of the material standard. Collin may rule otherwise.
- The helmet shard sits on the left, seen from every side. Belt and straps are black-brown with a black iron buckle.
- Each splinter has its own outline.

## Movement test
`lab_suite.mjs test`, 45 movements and poses on each body, 90 results.
- Skin in 6 results: 1 point each at the head, 2 to 3 mm.
- Shape change in 72 results: the skirt, which follows the hips at the top and the thighs below.

Looked at on both bodies, with bare skin marked. Second version: standing, run at 0.2 and 0.5 s, casting at 1.2 and 2.4 s, chopping at 0.7 and 1.2 s. First version also: walk, casting at 0.8 and 4.4 s, two-handed slash, block, bow, chopping at 0.8 s, kneel, crouch, bend, overhead. No bare skin was visible in the last pictures.

## Known faults
- Casting at 1.2 s: the left shoulder glass touches the upper end of the chest shard.
- The left shoulder glass stands higher than the plain right cap; intended.
- Colors are placeholders.
