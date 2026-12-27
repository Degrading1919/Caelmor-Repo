# Hollowglass: geometry

27 December 2026. First version, untextured, both bodies. Not reviewed yet. Not in the game.

Brief: `../briefs/plate/09_HOLLOWGLASS.md`. Build: `hollowglass.py`. Pictures: `hollowglass_geometry.jpg`.

## What makes it its own
A plain black soldier's armor with pieces of it replaced by red glass. Broken left, plain right: left shoulder, forearm and knee are glass, one large shard goes through the chest and its tip comes out behind the left shoulder blade. The steel is smooth and quiet, and no two glass edges match.

## Counts, male / female
| Piece | Triangles | GPU vertices |
|---|---|---|
| head | 1,587 / 1,587 | 1,358 / 1,367 |
| torso | 3,783 / 3,801 | 3,429 / 3,441 |
| hands | 2,372 / 2,370 | 2,303 / 2,328 |
| legs | 5,640 / 5,640 | 5,427 / 5,432 |
| feet | 1,570 / 1,570 | 1,319 / 1,325 |
| **Set** | 14,952 / 14,968 | 13,836 / 13,893 |

## How it is built
- Glass driven into steel: `shard`, a broken outline with a ridge, drawn in centimeters on the surface under it, with a thin metal lip that sags round it. Used for chest, back, brow, right hip and left knee (there without the lip).
- Glass plates: left shoulder and left forearm are thick `plate` pieces over a few large flat planes, with broken teeth at the edge.
- Left and right differ, so most plates are built one-sided (`both=False`); `right` and `rb` give the same surface and bones on the right side.
- Chest and back are one smooth plate each over a waist plate. The waist plate reaches high under the back, so it stays closed when bending forward.
- Skirt: uneven leaves in two layers, the right one lapping far across; all share one field of weights. Mail in the gap.
- Helmet: close skull with a slim ridge, brow edge dipping to a point, two cheek plates that leave a narrow Y-shaped opening.

## Decisions, following the brief
- Amount of glass as on the sheet, about a quarter, not the 40 to 55 percent of the material standard. Collin may rule otherwise.
- The helmet shard sits on the left, seen from every side. Belt and straps are black-brown with a black iron buckle.
- Each splinter has its own outline.

## Movement test
`lab_suite.mjs test`, 45 movements and poses on each body, 90 results.
- Skin in 9 results: at the head 2 to 3 mm, and under the left shoulder glass up to 10 mm (casting, chop, fall); not visible in the pictures.
- Shape change in 72 results: the skirt, which follows the hips at the top and the thighs below.

Looked at on both bodies, with bare skin marked: standing, walk, run (also from behind), casting at 0.8, 1.2, 2.4 and 4.4 s, two-handed slash, block, bow, chopping at 0.7, 0.8 and 1.2 s, kneel, crouch, bend, overhead. No bare skin was visible in the last version.

## Known faults
- Casting at 1.2 s: the left shoulder glass touches the upper end of the chest shard.
- The left shoulder glass stands higher than the plain right cap; intended.
- Colors are placeholders.
