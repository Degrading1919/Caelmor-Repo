# Deepwrought: geometry

27 December 2026. Third version, after review round 2: the back plate's front edge keeps further back at the top, so it no longer shows on the shirt while casting. Untextured, both bodies. Passed the review and the movement check. Not in the game.

Brief: `../briefs/plate/10_DEEPWROUGHT.md`. Build: `deepwrought.py`. Pictures: `deepwrought_geometry.jpg`.

## What makes it its own
Armor put together like masonry. Thick blocks with wide, even chamfers, level and upright edges, and toothed joints in which an upper block bites into the lower one. The square within a square returns on chest, belt, wrists, knees and helmet.

## Counts, male / female
| Piece | Triangles | GPU vertices |
|---|---|---|
| head | 1,576 / 1,576 | 1,672 / 1,671 |
| torso | 2,930 / 2,956 | 3,557 / 3,595 |
| hands | 1,508 / 1,506 | 1,890 / 1,927 |
| legs | 3,746 / 3,746 | 4,325 / 4,345 |
| feet | 1,068 / 1,068 | 1,040 / 1,034 |
| **Set** | 10,828 / 10,852 | 12,484 / 12,572 |

## How it is built
- `block`: a thick slab on any surface, cut on a grid. A mask says which cells are there, so every stepped or toothed outline is real geometry with the same chamfer all round and an inner face. All plates use it.
- `key_`: the square within a square, always on one flat plane, so it does not twist on a curved chest.
- Joints: on chest and back the upper block ends in three large square teeth across the whole width, the middle one largest, about 5 to 6 cm deep and 8 to 9 mm above the lower block. Smaller echoes at elbow, shin band and rear wall. Chest and back have flat faces with chamfered sides.
- Shoulders: a level block with closed front and back faces, and raised faces on top, outside, in front and behind. All follow the upper arm. The cloth sleeve is an even band along the lower edge.
- Skirt: two courses and a side slab on each side, with one large step at each front corner; behind, a full wall with a keyed upper course and a square gap. Cloth panels beneath. In front everything goes fully with the thigh.
- Helmet: squared block, level slot, raised T, bar from brow to nape with a key at each end, square bosses.
- Boots: a tall blunt block for a toe, with an upright front face, on a thick square sole.

## Decisions, following the brief
- Brass only on the chest and the wrists; the belt clasp is purple metal. No rivets or buckles.
- No ember core. The cloth hem has no teeth.
- The shoulder's lower edge has no step: in motion it stood out like a thorn.

## Movement test
`lab_suite.mjs test`, 45 movements and poses on each body, 90 results.
- Skin in 6 results: 1 point each at the head, 2 to 3 mm.
- Shape change in 74 results: the skirt, which follows the hips at the top and the thighs below.

Looked at on both bodies, with bare skin marked: standing, walk, run at 0.1, 0.2, 0.5 and 0.6 s from the front and 0.5 s from behind, casting at 0.8, 1.2, 2.4 and 4.4 s, chopping at 0.7 and 0.8 s, two-handed slash at 0.6 s, bow, kneel, overhead. No bare skin was visible.

## Known faults
- Casting at 1.2 s: the left shoulder block reaches the brass key on the chest, more on the woman.
- Kneel: the front cloth opens beside the raised thigh.
- Colors are placeholders.
