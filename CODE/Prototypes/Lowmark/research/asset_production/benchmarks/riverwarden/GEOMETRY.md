# Riverwarden linen: geometry

27 December 2026. First version for review, untextured, both bodies. Not in the game.

Brief: `../briefs/mage/03_RIVERWARDEN_LINEN.md`. Build: `riverwarden.py`. Pictures: `riverwarden_geometry.jpg`.

## What makes it its own
Thin linen in crossing layers: every hem runs in a slanting wave and turns over in folds, and a green plaited sash ties it at the waist.

## Counts, male / female
| Piece | Triangles | GPU vertices |
|---|---|---|
| head | 1,108 / 1,108 | 694 / 694 |
| torso | 6,048 / 6,066 | 4,131 / 4,135 |
| hands | 2,768 / 2,768 | 2,261 / 2,268 |
| legs | 8,402 / 8,402 | 5,844 / 5,847 |
| feet | 2,622 / 2,622 | 2,050 / 2,044 |
| **Set** | 20,948 / 20,966 | 14,980 / 14,988 |

## How it is built
- Skirt: a dark under-robe to the ankle, a left layer, a right layer that crosses in front and behind, and a short swag on the right hip. The folds at the hems really turn over, so the inside shows.
- Cape: a lower layer and a short yoke that cross the other way, held by a drop of Riverglass.
- Sleeves: narrow above with one lapped layer, then open into a long drop at the back.
- Thin pale lines on the hems are geometry.

## Sleeve and cape
In every caped set so far the sleeve came through the back of the cape in casting at 4.4 s. Here the top of the sleeve and the armhole take the weights of the cape itself and pass over to the arm below its hem. The fault is gone on both bodies. The other caped sets can get the same change when they are opened again.

## Movement test
`lab_suite.mjs test`, 45 movements and poses on each body, 90 results.
- Skin in 12 results, 1 point each at the head, up to 7 mm.
- Stretched in 2 results, woman only: 3 edges of the sash in the crouch and in the high step.

The lab hides the skin of the fingers under this set, so the hands look cut off at the wraps. The fingers are meant to be bare.

Looked at on both bodies, without cast shadow: standing, walk, run, casting at 0.8, 2.4 and 4.4 s, bow at 1.2 s, chopping at 0.9 s, crouch, high step, arms overhead, head turned.

## Known faults
- Run at 0.2 s: a small dark mark on the right layer beside the slit, man; a boot shows through the under-robe behind the shin, woman.
- Run: the long sleeve drops swing with the forearm as stiff pieces.
- Casting at 2.4 s: the wraps of the left hand touch the sash.
- Colors are placeholders.
