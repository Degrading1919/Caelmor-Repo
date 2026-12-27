# Cinderweave silk: geometry

27 December 2026. Second version after review round 1, untextured, both bodies. Waiting for round 2. Not in the game.

Brief: `../briefs/mage/06_CINDERWEAVE_SILK.md`. Build: `cinderweave.py`. Pictures: `cinderweave_geometry.jpg`.

## What makes it its own
Black tailoring, pressed into knife pleats, each drawn with one orange thread. Only straight lines.

## Counts, male / female
| Piece | Triangles | GPU vertices |
|---|---|---|
| head | 1,131 / 1,131 | 771 / 779 |
| torso | 2,806 / 2,792 | 2,190 / 2,195 |
| hands | 2,512 / 2,512 | 2,422 / 2,355 |
| legs | 6,870 / 6,955 | 6,052 / 6,235 |
| feet | 2,510 / 2,510 | 1,970 / 1,959 |
| **Set** | 15,829 / 15,900 | 13,405 / 13,523 |

## How it is built
- Skirt: one stepped shell (`../tools/shell.py`), each place belongs to its topmost layer only. Eight pleats a side, each a flat face that rises to a sharp edge, 6 mm at the waist and 17 mm at the hem, and drops straight back. They fan out from the waist, with one thread down each edge.
- Over them two narrow, short side layers, cut on a slant, and the two pointed panels drawn round with the thread. A brown underskirt shows in front below the panel and under the hem.
- Front panel: the cloth near the middle follows both legs together, so the panel keeps its width when the legs close in the game's standing pose.
- Coat: closed in the middle, with two long seams a side in front and one behind, running together toward the waist. The seams are threads.
- Shoulders: a small collar piece in four flat planes a side with hard edges between them, over a short stiff cape; two points in front, one behind. Both are one shell. Stiff standing collar, one pale six-sided pin.
- Sleeves: fitted, one fold above the elbow, slim below. Leather bands cross on the forearm. Half gloves: the fingers are bare on purpose.
- Left out, as the brief says: the leather hip flaps and the thread on the cape hems.

## Movement test
`lab_suite.mjs test`, 45 movements and poses on each body, 90 results. Skin in 63: 60 are the bare hands and fingers against the half gloves or the skirt, 3 are at the head. No leg skin.

Looked at on both bodies: standing, walk, run from the front and from behind, casting at 0.8, 1.2, 2.4 and 4.4 s, chop at 0.8 s, kneel, crouch, head bowed.

## Changed after the first review
- Skirt in the run: rebuilt as one shell; the torn holes over the raised knee are gone.
- Shoulders: smaller and flat, a few clear planes.
- Pleats: open from belt to hem in front, behind and beside the narrower side layers.
- Hood: a sharp edge down the middle, wider at the bottom.
- Cape in casting: collar piece and cape are one shell, so the lower one cannot come up through the upper one.
- Forearm: flat, wider leather bands.

## Known faults
- Run at 0.2 and 0.5 s from the side: over the raised thigh the threads break off along an uneven line, where the thigh presses against the cloth.
- Run at 0.1 s: a small dark gap in the front panel. Kneel: an uneven edge beside the panel.
- Casting at 1.2 s: the left shoulder still folds up tightly.
- Casting at 1.2 and 2.4 s from behind, man: a small dark notch in the middle of the collar piece.
- Chop at 0.8 s: dark cloth ends under the raised arm; on the woman a small spot of neck skin.
- Colors are placeholders.
