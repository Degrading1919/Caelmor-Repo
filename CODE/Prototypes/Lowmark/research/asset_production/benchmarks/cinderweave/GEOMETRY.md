# Cinderweave silk: geometry

27 December 2026. Passed the independent review in round 3, untextured, both bodies. Skirt narrowed at the hands since then. Passed the independent review and the movement check. Not in the game.

Brief: `../briefs/mage/06_CINDERWEAVE_SILK.md`. Build: `cinderweave.py`. Pictures: `cinderweave_geometry.jpg`.

## What makes it its own
Black tailoring, pressed into knife pleats, each drawn with one orange thread. Only straight lines.

## Counts, male / female
| Piece | Triangles | GPU vertices |
|---|---|---|
| head | 1,131 / 1,131 | 771 / 779 |
| torso | 2,806 / 2,792 | 2,167 / 2,165 |
| hands | 2,512 / 2,512 | 2,422 / 2,355 |
| legs | 6,888 / 6,909 | 6,077 / 6,184 |
| feet | 2,510 / 2,510 | 1,970 / 1,959 |
| **Set** | 15,847 / 15,854 | 13,407 / 13,442 |

## How it is built
- Skirt: one stepped shell (`../tools/shell.py`), each place belongs to its topmost layer only. Eight pleats a side, each a flat face that rises to a sharp edge, 6 mm at the waist and 17 mm at the hem, and drops straight back. They fan out from the waist, with one thread down each edge.
- Over them two narrow, short side layers, cut on a slant, and the two pointed panels drawn round with the thread. A brown underskirt shows in front below the panel and under the hem.
- Front panel: the cloth near the middle follows both legs together, so the panel keeps its width when the legs close in the game's standing pose.
- Coat: closed in the middle, with two long seams a side in front and one behind, running together toward the waist. The seams are threads.
- Shoulders: a small collar piece in four flat planes a side with hard edges between them, over a short stiff cape; two points in front, one behind. Both are one shell. Stiff standing collar, one pale six-sided pin.
- Sleeves: fitted, one fold above the elbow, slim below. Leather bands cross on the forearm. Half gloves: the fingers are bare on purpose.
- Left out, as the brief says: the leather hip flaps and the thread on the cape hems.

## Movement test
`lab_suite.mjs test`, 45 movements and poses on each body, 90 results. Skin in 62: 59 are the bare hands and fingers against the half gloves or the skirt, 3 are at the head. The test names only the deepest spot of each movement; in the pictures no leg skin shows either.

Looked at on both bodies: standing, walk, run from the front and from behind, casting at 0.8, 1.2, 2.4 and 4.4 s, chop at 0.8 s, kneel, crouch, head bowed.

## Changed after the first review
- Skirt in the run: rebuilt as one shell; the torn holes over the raised knee are gone.
- Shoulders: smaller and flat, a few clear planes.
- Pleats: open from belt to hem in front, behind and beside the narrower side layers.
- Hood: a sharp edge down the middle, wider at the bottom.
- Cape in casting: collar piece and cape are one shell, so the lower one cannot come up through the upper one.
- Forearm: flat, wider leather bands.

## Changed after the second review
- The pin moves exactly like the two edges it holds and stands a little further out, so it stays whole in casting.
- The middle of the collar piece behind moves with the back, so the coat no longer comes through it.
- The orange line runs round the whole front and back panel at the width of the pleat lines. A mistake in `shell.py` had made all side edges too thin.

## Changed after the third review
- Beside the hanging hands the skirt is narrower and its layers lie closer together, so bare hands no longer sink into it.
- The inside of the cloth is lighter, so a fold over the raised thigh stands out less.

## Known faults
- Run at 0.2 and 0.5 s from the side: over the raised thigh the threads break off along an uneven line, where the thigh presses against the cloth.
- Run at 0.1 s: a small dark gap in the front panel. Kneel: an uneven edge beside the panel.
- Casting at 1.2 s: the left shoulder still folds up tightly.
- Chop at 0.8 s: dark cloth ends under the raised arm; on the woman a small spot of neck skin.
- Colors are placeholders.
