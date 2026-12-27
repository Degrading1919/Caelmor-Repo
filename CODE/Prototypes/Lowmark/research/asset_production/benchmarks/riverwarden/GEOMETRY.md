# Riverwarden linen: geometry

27 December 2026. Second version, after the first review, untextured, both bodies. Not in the game.

Brief: `../briefs/mage/03_RIVERWARDEN_LINEN.md`. Build: `riverwarden.py`. Pictures: `riverwarden_geometry.jpg`.

## What makes it its own
Thin linen in crossing layers: every hem runs in a slanting wave and turns over in folds, and a green plaited sash ties it at the waist.

## Counts, male / female
| Piece | Triangles | GPU vertices |
|---|---|---|
| head | 1,108 / 1,108 | 694 / 694 |
| torso | 6,278 / 6,296 | 4,267 / 4,279 |
| hands | 2,768 / 2,768 | 2,261 / 2,268 |
| legs | 8,284 / 8,318 | 5,797 / 5,824 |
| feet | 2,622 / 2,622 | 2,050 / 2,044 |
| **Set** | 21,060 / 21,112 | 15,069 / 15,109 |

## How it is built
- Skirt: a dark under-robe to the ankle, a left layer, a right layer that crosses in front and behind, and a short swag on the right hip. The folds at the hems really turn over, so the inside shows.
- Cape: a lower layer and a short yoke that cross the other way, held by a drop of Riverglass.
- Sleeves: narrow above with one lapped layer, then open into a long drop at the back.
- Thin pale lines on the hems are geometry.

## Sleeve and cape
In every caped set so far the sleeve came through the back of the cape in casting at 4.4 s. Here the top of the sleeve and the armhole take the weights of the cape itself and pass over to the arm below its hem. The fault is gone on both bodies. The other caped sets can get the same change when they are opened again.

## Changed after the first review
- Under-robe: it widens toward the feet and ends in a waving hem, and the cloth at the sides follows the closing legs less, so it stays the widest part when standing.
- Chest: two fronts that share one slanting edge, with long folds from each shoulder into the sash. The torn-looking flaps are gone.
- Hems: four turned folds on the left layer and six on the right, each hanging lower than the cloth beside it, with long folds up toward the sash.
- Sleeves: the drops taper to a point, and their ends follow the forearm less, so they lag a little.
- The seam round the upper arm slants.

## Movement test
`lab_suite.mjs test`, 45 movements and poses on each body, 90 results.
- Skin: at the head in 3 results, 5 to 6 mm. At the hands, in 50 results: the lab now shows the bare fingers, and they or the palm cross the edge of the hand wraps, 3 to 20 mm.
- Stretched in 2 results: 3 edges of the sash in the crouch and in the high step.

Looked at on both bodies, without cast shadow: standing, walk, run, casting at 2.4 and 4.4 s, bow at 1.2 s, chopping at 0.9 s, two-handed slash at 0.6 s, crouch, high step, arms overhead.

## Known faults
- Run: the trailing boot and shin come out from under the robe behind.
- High step, woman: the front of the sash opens at its lower edge.
- Casting at 2.4 s: the wraps of the left hand touch the sash.
- Colors are placeholders.
