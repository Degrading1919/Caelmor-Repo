# Memorywarden wrap: geometry

27 December 2026. Passed the independent review in round 3, untextured, both bodies. Changed after the movement check, waiting for its second look. Not in the game.

Brief: `../briefs/mage/05_MEMORYWARDEN_WRAP.md`. Build: `memorywarden.py`. Pictures: `memorywarden_geometry.jpg`.

## What makes it its own
A dark green mound of heavy cloth that goes down to the ground in steps, like terraces, with broad ochre edges.

## Counts, male / female
| Piece | Triangles | GPU vertices |
|---|---|---|
| head | 1,183 / 1,183 | 740 / 740 |
| torso | 5,634 / 5,628 | 4,049 / 4,080 |
| hands | 2,528 / 2,528 | 2,068 / 2,072 |
| legs | 8,828 / 8,745 | 6,804 / 6,733 |
| feet | 2,622 / 2,622 | 2,046 / 2,042 |
| **Set** | 20,795 / 20,706 | 15,707 / 15,667 |

## How it is built
- Skirt: three side layers a side, three panels in front folded over each other, three wide panels behind, and an under-robe to just above the ground. Every layer is cut from one bell. The front levels fall between the side levels.
- All skirt layers take the weights of the bare bell straight below them (`on_bell`), so layers lying over each other move side by side. The cape is one shell as well.
- The under-robe starts at .32 m, where it can first be seen. Higher up it would only come through the layers.
- The trousers have the dark color of the under-robe, so a piece that shows between two layers does not stand out.
- Hood with a flat band over the crown, two square-cut shoulder layers, wide sleeves with a double turned cuff, wrapped forearms. The fingers are bare on purpose.
- Belt of two leather layers with a plain square iron buckle. Two toggles hold the upper panel closed; two more hold the cape.
- Not modeled, because they are paint: the cut marks and the dim light under the cape edge.

## Movement test
`lab_suite.mjs test`, 45 movements and poses on each body, 90 results. Skin in 59: all of it bare hands and fingers against the wraps or the skirt, and 2 at the head. The test names only the deepest spot of each movement; in the pictures no leg skin shows either.

Looked at on both bodies: standing, walk, run from the front and from behind, casting at 0.8, 1.2 and 2.4 s, chop at 0.8 s, hit at 0.3 s, crouch, kneel, high step, head bowed, arms overhead.

## Changed after the first review
- Front panels: the cloth near the middle follows both legs together, so the panels keep their width in the game's standing pose and the three steps stay visible.
- Run: the skirt follows the raised thigh more evenly; the dome with dark teeth and the bare thigh are gone in the pictures.
- Steps: every layer flares another 1.7 cm toward its own hem, and the ochre bands are 32 mm wide instead of 22.
- Shoulder wrap: a blunt point in the middle of the back, flatter shoulders, the lower layer stands off at its edge.
- Hood: widest at its lower edge.

## Changed after the second review
The pictures I judged the run by were taken only from the front, where the fault is hidden. From the side the skirt was torn, as the review says.
- The skirt is one stepped shell now (`../tools/shell.py`). Each place belongs to its topmost layer only, so no layer can come through another. Complete layers on top of each other cannot survive the raised knee: the cloth shears there more than any gap between them.
- The front panels lie over the side layers all the way down and are wider; the change from leg to leg has no jump in the middle any more. All three steps stay visible when standing.
- The inside of the cloth and the trousers under it have the skirt's own colors. Over a raised knee the skirt makes a real fold that shows its inside.

## Changed after the movement check
- Beside the hanging hands the skirt is narrower and its layers lie closer together, so bare hands no longer sink into it.
- The inside of the cloth is lighter, so a fold over the raised thigh stands out less.
- The two cape layers are one stepped shell too, so they no longer cross at the shoulder in casting.

## Known faults
- Run at 0.2 and 0.5 s from the side: over the raised thigh the bands break off along an uneven line, where the thigh presses against the cloth; the fold beside it is darker.
- Run at 0.5 s from behind: one small dark spot on the middle panel, and a dark fold beside it.
- Chop at 0.8 s: small ragged dark ends under the raised arm.
- Casting at 1.2 s from behind, woman: an uneven edge at the left shoulder.
- Run from behind: the trailing boot comes out from under the robe.
- Colors are placeholders.
