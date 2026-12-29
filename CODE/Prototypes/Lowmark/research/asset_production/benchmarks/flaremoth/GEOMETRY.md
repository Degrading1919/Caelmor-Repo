# Flaremoth silk: geometry

29 December 2026. **Rebuilt from the version 2 brief** after Collin's review. Untextured, both bodies. Waiting for the focused review. Not in the game. The earlier version is in the history at 657208ed.

Brief: `../briefs/mage/07_FLAREMOTH_SILK.md`. Build: `flaremoth.py`. Pictures: `flaremoth_geometry.jpg`, and `flaremoth_beside.jpg` next to Stillsilver, Skirl and Hollowglass.

## What makes it its own
Seven thin lengths of red silk fall from the left hip over a black robe, some round the front and some round the back, each lower than the last. The longest ends in a point behind the right heel. No two are alike.

## Counts, male / female
| Piece | Triangles |
|---|---|
| head | 1,298 / 1,297 |
| torso | 5,750 / 5,724 |
| hands | 2,528 / 2,528 |
| legs | 4,534 / 4,540 |
| feet | 3,182 / 3,182 |
| **Set** | 17,292 / 17,271 |

## How it is built
- Skirt: one stepped shell (`../tools/shell.py`), so each place belongs to its topmost layer only and nothing underneath can come through. Down to the knee the lengths are lapped edges on one surface; over the last 30 cm each lifts off the one below.
- Every length runs to one main point, with one or two small breaks.
- Cape: three slim petals on each side over a short yoke, all six different. One light cowl with two small folds.
- Sleeves: a slim black sleeve, and over it two lengths of silk that fall open from the elbow in three points.
- Drop: six-sided glass, about 10 cm with its setting, 50% wider than before.
- Waist: one flat wrap with a narrow one crossing it.
- Hood: two layers. The upper one slips to the right and ends in the rear point.

## Movement test
`lab_suite.mjs test`, 45 movements and poses on each body, 90 results. The skin it reports is the bare hands and fingers against the wrappings, and the face against collar and hood. Fingers are bare on purpose. The test names only the deepest spot of each movement.
Looked at on both bodies with skin marked: standing, walk, run at 0.2, 0.35 and 0.5 s, casting at 2.8 and 3.2 s, chopping, bow, being hit. No leg showed.

## Known faults
- The long sleeve point ends at the wrist, above the brief's 0.84. Longer, it stood out like a spike.
- Run, seen from the side: the inside of the skirt shows below the raised knee.
- Colors are placeholders.
