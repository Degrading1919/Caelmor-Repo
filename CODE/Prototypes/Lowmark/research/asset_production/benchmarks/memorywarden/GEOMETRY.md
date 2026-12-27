# Memorywarden wrap: geometry

27 December 2026. Second version after review round 1, untextured, both bodies. Waiting for round 2. Not in the game.

Brief: `../briefs/mage/05_MEMORYWARDEN_WRAP.md`. Build: `memorywarden.py`. Pictures: `memorywarden_geometry.jpg`.

## What makes it its own
A dark green mound of heavy cloth that goes down to the ground in steps, like terraces, with broad ochre edges.

## Counts, male / female
| Piece | Triangles | GPU vertices |
|---|---|---|
| head | 1,183 / 1,183 | 740 / 740 |
| torso | 5,098 / 5,100 | 3,658 / 3,655 |
| hands | 2,528 / 2,528 | 2,068 / 2,072 |
| legs | 5,920 / 5,918 | 4,865 / 4,882 |
| feet | 2,622 / 2,622 | 2,046 / 2,042 |
| **Set** | 17,351 / 17,351 | 13,377 / 13,391 |

## How it is built
- Skirt: three side layers a side, three panels in front folded over each other, three wide panels behind, and an under-robe to just above the ground. Every layer is cut from one bell. The front levels fall between the side levels.
- All skirt layers take the weights of the bare bell straight below them (`on_bell`), so layers lying over each other move side by side. The two cape layers do the same (`pressed` in `../tools/drape.py`).
- The under-robe starts at .32 m, where it can first be seen. Higher up it would only come through the layers.
- The trousers have the dark color of the under-robe, so a piece that shows between two layers does not stand out.
- Hood with a flat band over the crown, two square-cut shoulder layers, wide sleeves with a double turned cuff, wrapped forearms. The fingers are bare on purpose.
- Belt of two leather layers with a plain square iron buckle. Two toggles hold the upper panel closed; two more hold the cape.
- Not modeled, because they are paint: the cut marks and the dim light under the cape edge.

## Movement test
`lab_suite.mjs test`, 45 movements and poses on each body, 90 results. Skin in 63: nearly all are the bare fingers and hands against the wraps or the skirt; 3 at the thigh, 2 at the head.

Looked at on both bodies: standing, walk, run from the front and from behind, casting at 0.8, 1.2 and 2.4 s, chop at 0.8 s, hit at 0.3 s, crouch, kneel, high step, head bowed, arms overhead.

## Changed after the first review
- Front panels: the cloth near the middle follows both legs together, so the panels keep their width in the game's standing pose and the three steps stay visible.
- Run: the skirt follows the raised thigh more evenly; the dome with dark teeth and the bare thigh are gone in the pictures.
- Steps: every layer flares another 1.7 cm toward its own hem, and the ochre bands are 32 mm wide instead of 22.
- Shoulder wrap: a blunt point in the middle of the back, flatter shoulders, the lower layer stands off at its edge.
- Hood: widest at its lower edge.

## Known faults
- Run at 0.5 s: thin dark marks beside the front panels at the raised knee. Kneel: dark torn pieces beside the panels.
- Crouch from behind: the upper side layers cross in a jagged edge beside the belt.
- Chop at 0.8 s: small ragged dark ends under the raised arm, and a narrow open slit beside the belt.
- Casting at 1.2 s from behind, woman: an uneven edge at the left shoulder.
- Run from behind: the trailing boot comes out from under the robe.
- Colors are placeholders.
