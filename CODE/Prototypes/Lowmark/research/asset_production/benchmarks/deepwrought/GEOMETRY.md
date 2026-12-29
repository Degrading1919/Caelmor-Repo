# Deepwrought: geometry

29 December 2026. **Rebuilt from the version 2 brief** after Collin's review. Untextured, both bodies. Waiting for the focused review. Not in the game. The earlier version is in the history at 657208ed.

Brief: `../briefs/plate/10_DEEPWROUGHT.md`. Build: `deepwrought.py`. Pictures: `deepwrought_geometry.jpg`, and `deepwrought_beside.jpg` next to Stillsilver, Skirl and Hollowglass.

## What makes it its own
A few great pale stones, locked by dark inner blocks that pass through them. One solid brass wedge on the chest is driven across the joint and is the only brass on the set.

## Counts, male / female
| Piece | Triangles |
|---|---|
| head | 2,328 / 2,328 |
| torso | 5,750 / 5,792 |
| hands | 2,452 / 2,450 |
| legs | 8,590 / 8,610 |
| feet | 1,684 / 1,684 |
| **Set** | 20,804 / 20,864 |

## How it is built
- `stone`: a thick slab on any surface, cut on a grid. Faces are flat and every outer edge has one hard 45 degree chamfer, as on dressed stone. Widths differ by stone.
- Helmet of five stones: two crown halves, each an upright wall with a thick lintel over the eyes and a flat slab that leans in to the middle; a dark wedge from brow to nape that stands clearly above them; two cheek slabs. One level eye slot, no upright slit.
- Chest: a shield stone with a raised upper course lies over two rib stones. The dark block runs down between them and ends in a foot locked into the ribs.
- Back: two great stones locked by one dark block down the whole spine.
- Shoulders: one great lintel stone, wider and higher than before, with a raised course. The end of a dark block stands about 2 cm out of its outer face.
- Hips: two levels all round. A short upper course laps the lower one; only the front stones and the lower rear ones end in a step, so the row stays calm from afar. They open outward over a dark lower stone. In front, a dark stepped center stone over a shorter cloth. Behind, a dark tongue between the stones.
- Shins and forearms: two halves locked by one broad dark bar, closed behind. A raised cuff stone round the top of the shin. One stone on the instep, one toe stone.

## Decisions
- The key was a square ring with a dark slit. It looked like a button and held nothing, so it became a solid wedge.
- No key slot on the back, no keys on wrists, belt, knees or helmet.
- The first version of this rebuild had soft round bevels and more middle-sized pieces, and read as a modern trooper. Hence hard edges, fewer stones and the new helmet.
- After the second review the shoulders grew and the hips open outward, against the brief's "no larger than version 1": the outline had read as one straight box.
- Part numbers are new throughout.

## Movement test
`lab_suite.mjs test`, 45 movements and poses on each body, 90 results. Skin in 6 results, 1 point each at the head.
Looked at on both bodies: standing, walk, run, casting at 2.8 and 3.2 s, chopping, bow, being hit. Not looked at: kneeling and overhead strikes.

## Known polish
- Behind, the belt's edge is slightly uneven under the stones.
- The seat of the trousers is cut away under the rear stones, where it came through on the woman in the run.
- Colors are placeholders.
