# Cinderweave silk: geometry

27 December 2026. First version, untextured, both bodies. Waiting for review round 1. Not in the game.

Brief: `../briefs/mage/06_CINDERWEAVE_SILK.md`. Build: `cinderweave.py`. Pictures: `cinderweave_geometry.jpg`.

## What makes it its own
Black tailoring, pressed into knife pleats, each drawn with one orange thread. Only straight lines.

## Counts, male / female
| Piece | Triangles | GPU vertices |
|---|---|---|
| head | 1,074 / 1,073 | 729 / 732 |
| torso | 3,202 / 3,204 | 2,561 / 2,583 |
| hands | 3,088 / 3,088 | 2,756 / 2,659 |
| legs | 5,446 / 5,446 | 5,113 / 5,092 |
| feet | 2,510 / 2,510 | 1,970 / 1,959 |
| **Set** | 15,320 / 15,321 | 13,129 / 13,025 |

## How it is built
- Pleats: one sheet a side with nine pleats, open in front. Each pleat is a flat face that rises to a sharp edge, 5 mm at the waist and 15 mm at the hem, and drops straight back. They fan out from the waist. One raised thread runs down each edge.
- Over them two flat side layers, cut on a slant, and the two pointed panels drawn round with the thread. A brown underskirt shows in front below the panel and under the hem.
- Everything takes the weights of one bare bell (`on_bell`), so the pleats open together.
- Front panel: the cloth near the middle follows both legs together, so the panel keeps its width when the legs close in the game's standing pose.
- Coat: closed in the middle, with two long seams a side in front and one behind, running together toward the waist. The seams are threads.
- Shoulders: a flat angular collar piece with few, hard planes over a short stiff cape; two points in front, one behind. Stiff standing collar, one pale six-sided pin.
- Sleeves: fitted, one fold above the elbow, slim below. Leather bands cross on the forearm. Half gloves: the fingers are bare on purpose.
- Left out, as the brief says: the leather hip flaps and the thread on the cape hems.

## Movement test
`lab_suite.mjs test`, 45 movements and poses on each body, 90 results. Skin in 13, all at the head. The hands were tested as closed gloves, because the lab did not have the bare-finger rule for this set yet.

Looked at on both bodies: standing, walk, run from the front and from behind, casting at 0.8, 1.2, 2.4 and 4.4 s, chop at 0.8 s, kneel, crouch, head bowed.

## Known faults
- Run at 0.5 s and kneel: a small dark or ragged spot beside the front panel at the raised knee.
- Run from behind: the ends of the pleats are ragged for a moment where the trailing boot lifts them.
- Crouch from behind: the upper side layers cross beside the belt.
- Chop at 0.8 s: dark cloth ends under the raised arm.
- Casting at 0.8 s: the lower edge of the collar piece waves on the right side of the chest; the left shoulder is crowded.
- Colors are placeholders.
