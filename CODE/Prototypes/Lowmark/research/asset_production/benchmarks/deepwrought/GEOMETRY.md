# Deepwrought: geometry

29 December 2026. **Rebuilt from the version 2 brief** after Collin's review. Untextured, both bodies. Waiting for the focused review. Not in the game. The earlier version is in the history at 657208ed.

Brief: `../briefs/plate/10_DEEPWROUGHT.md`. Build: `deepwrought.py`. Pictures: `deepwrought_geometry.jpg`, and `deepwrought_beside.jpg` next to Stillsilver, Skirl and Hollowglass.

## What makes it its own
A few great pale stones, locked by dark inner blocks that pass through them. One solid brass wedge on the chest is driven across the joint and is the only brass on the set.

## Counts, male / female
| Piece | Triangles |
|---|---|
| head | 3,164 / 3,164 |
| torso | 7,178 / 7,304 |
| hands | 3,540 / 3,282 |
| legs | 7,330 / 7,514 |
| feet | 2,352 / 2,352 |
| **Set** | 23,564 / 23,616 |

## How it is built
- `stone`: a thick slab on any surface, cut on a grid. Each outer edge has a broad 45 degree face between two narrow bevels, free corners are worn round, large faces swell slightly. Widths differ by stone.
- Helmet of five stones: a dark wedge from brow to nape, two crown halves that end in a thick lintel over the eyes, and two cheek slabs that run round to the nape. Eye slot about 2 cm, center slit about 1.5 cm.
- Chest: a shield stone with a raised upper course lies over two rib stones. The dark block runs down between them and ends in a foot locked into the ribs.
- Back: one monolith held by the same dark block.
- Shoulders: a level lintel with a raised course and one notch in the lower edge, a dark block in the notch, and a separate arm stone below.
- Hips: one tall front stone with a large step laps the side stone, over a dark lower stone. Behind, two stones and a dark tongue.
- Shins: two halves locked by a dark bar, wider at the top. Two stepped stones on the instep, one toe stone.

## Decisions
- The key was a square ring with a dark slit. It looked like a button and held nothing, so it became a solid wedge.
- No key slot on the back, no keys on wrists, belt, knees or helmet.
- Part numbers are new throughout.

## Movement test
`lab_suite.mjs test`, 45 movements and poses on each body, 90 results. Skin in 6 results, 1 point each at the head.
Looked at on both bodies: standing, walk, run, casting at 2.4, 2.8 and 3.2 s, chopping, bow, being hit. Not looked at: kneeling and overhead strikes.

## Known polish
- Behind, the belt's edge is slightly uneven under the stones.
- Colors are placeholders.
