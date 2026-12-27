# Homespun: geometry

27 December 2026. Third version, after review round 2 (passed) and the movement test, untextured, both bodies. Not in the game.

Brief: `../briefs/mage/01_HOMESPUN.md`. Build: `homespun.py`, with the skirt surface, frayed hems and twisted rope in `../tools/robe.py`. Pictures: `homespun_geometry.jpg`.

## What makes it its own
A plump twisted rope with a full knot and two hanging ends, sleeves pushed up in two fat folds, torn hems at three heights, and one square, crooked patch.

## Counts, male / female
| Piece | Triangles | GPU vertices |
|---|---|---|
| head | 1,044 / 1,044 | 652 / 652 |
| torso | 4,386 / 4,404 | 2,975 / 2,981 |
| hands | 3,120 / 3,120 | 2,689 / 2,687 |
| legs | 8,049 / 7,816 | 6,181 / 6,003 |
| feet | 2,342 / 2,342 | 1,768 / 1,762 |
| **Set** | 18,941 / 18,726 | 14,265 / 14,085 |

## Changed after round 1
- Patch: moved outward. The change from one leg to the other now lies near the slit, so both front panels stay flat and the patch keeps its size when standing and walking.
- Dark pieces in the skirt: they were the inner lip of the outer cloth coming through its own front. The lip is now narrow.
- Cape: a clear point in front and behind. The tunic lies deeper under it, so nothing opens in casting.
- Rope: thicker, with round strands and shallow grooves. The knot is three tight turns with one strand drawn over them.
- Hems: torn nicks of mixed size at uneven distances.
- Sleeve folds lie at a slant and run into each other on one side.
- Hood: a seam over the crown, as on the sheet, closes the tip.
- Bare fingers: the glove is gone. The test page treats this set like Echohewn since 6123626. The game needs the same rule when the set is integrated.

## Changed after round 2 and the movement test
- Walk: the under-robe no longer breaks through beside the patch. In front, each place on it now bends exactly like the outer cloth before it.
- Run: the trouser leg no longer comes through the back of the skirt. The trousers follow the cloth lower down.
- The tunic lies deeper under the cape, and the trousers end below the rope.

## Changes from the sheet
- Three hems instead of five, and no leather tabs on the cape, as the brief rules.
- A thin linen sleeve covers the elbow, because the chest piece hides the skin of the whole arm.

## Movement test
`lab_suite.mjs test`, 45 movements and poses on each body, 90 results.
- Skin in 61 results. Nearly all are 2 to 8 points at the edge of the wraps on the bare hands, up to 21 mm at the thumb. The rest are at the head and neck, up to 7 mm in game movements and 12 mm in the head turn pose. None at the legs.
- 71 results report small parts that change size, at the hanging rope and the patch with its stitches, which bend with the skirt.

Looked at on both bodies: standing, walk, run from four sides, casting, crouch, kneel, high step.

## Known faults
- Crouch: one or two small specks of the under-robe come through the outer cloth over the right thigh.
- Kneel and high step: the patch turns out of sight as the cloth folds between the legs. The start of the hanging rope ends lifts off the hip.
- Colors are placeholders.
