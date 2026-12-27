# Memorywarden wrap: geometry

27 December 2026. First version, untextured, both bodies. Waiting for review round 1. Not in the game.

Brief: `../briefs/mage/05_MEMORYWARDEN_WRAP.md`. Build: `memorywarden.py`. Pictures: `memorywarden_geometry.jpg`.

## What makes it its own
A dark green mound of heavy cloth that goes down to the ground in steps, like terraces, with broad ochre edges.

## Counts, male / female
| Piece | Triangles | GPU vertices |
|---|---|---|
| head | 1,183 / 1,183 | 741 / 741 |
| torso | 5,098 / 5,100 | 3,660 / 3,655 |
| hands | 2,528 / 2,528 | 2,068 / 2,072 |
| legs | 5,920 / 5,920 | 4,762 / 4,765 |
| feet | 2,622 / 2,622 | 2,046 / 2,042 |
| **Set** | 17,351 / 17,353 | 13,277 / 13,275 |

## How it is built
- Skirt: three side layers a side, three panels in front folded over each other, three wide panels behind, and an under-robe to just above the ground. Every layer is cut from one bell. The front levels fall between the side levels.
- All skirt layers take the weights of the bare bell straight below them (`on_bell`), so layers lying over each other move side by side. The two cape layers do the same (`pressed` in `../tools/drape.py`).
- The under-robe starts at .32 m, where it can first be seen. Higher up it would only come through the layers.
- The trousers have the dark color of the under-robe, so a piece that shows between two layers does not stand out.
- Hood with a flat band over the crown, two square-cut shoulder layers, wide sleeves with a double turned cuff, wrapped forearms. The fingers are bare on purpose.
- Belt of two leather layers with a plain square iron buckle. Two toggles hold the upper panel closed; two more hold the cape.
- Not modeled, because they are paint: the cut marks and the dim light under the cape edge.

## Movement test
`lab_suite.mjs test`, 45 movements and poses on each body, 90 results. Skin in 62 results; the deepest point of each result is: hand in 46, 3 to 20 mm; x_LeftHandIndex1 in 4, 26 to 35 mm; thigh in 3, 7 to 30 mm; head in 2, 4 to 6 mm; x_RightHandThumb2 in 2, 29 to 35 mm; x_RightHandIndex3 in 2, 23 to 28 mm; x_RightHandThumb1 in 1, 10 to 10 mm; x_LeftHandIndex3 in 1, 34 to 34 mm; x_LeftHandThumb2 in 1, 21 to 21 mm. The hands count because the fingers are bare. The thigh points are the inner side of one thigh against the other trouser leg, under the closed skirt.

Looked at on both bodies: standing, walk, run from the front and from behind, casting at 0.8, 1.2 and 2.4 s, chop at 0.8 s, hit at 0.3 s, crouch, kneel, high step, head bowed, arms overhead.

## Known faults
- Run at 0.5 s from behind: a dark, ragged strip at the right side of the skirt, clearest on the man.
- Run and kneel from the front: thin dark marks along the edge of the front panels. In the kneel and high step a few small dark spots on the left side layer.
- Crouch from behind: the upper side layers cross in a jagged edge beside the belt.
- Chop at 0.8 s: small ragged dark ends under the raised arm, and a narrow open slit beside the belt.
- Casting at 1.2 s from behind: an uneven edge at the left shoulder.
- Run from behind: the trailing boot comes out from under the robe.
- Colors are placeholders.
