# Tarnish serpent: geometry

27 December 2026. First version, untextured, both bodies. Not reviewed yet. Not in the game.

Brief: `../briefs/ranged/06_TARNISH_SERPENT.md`. Build: `tarnishserpent.py`. Pictures: `tarnishserpent_geometry.jpg`.

## What makes it its own
Few, wide, nearly straight belly bands with blunt square ends, stacked down the chest, the back and the skirt; the widest belt of the ranged sets; two broad plates on each shoulder under heavy folded cloth. Stillwater serpent has rows of small curved scales; this has none.

## Counts, male / female
| Piece | Triangles | GPU vertices |
|---|---|---|
| head | 1,592 / 1,592 | 1,007 / 1,006 |
| torso | 6,418 / 6,436 | 4,935 / 5,184 |
| hands | 2,988 / 2,986 | 2,429 / 2,465 |
| legs | 4,904 / 4,904 | 3,299 / 3,294 |
| feet | 4,366 / 4,366 | 3,522 / 3,515 |
| **Set** | 20,268 / 20,284 | 15,192 / 15,464 |

## How it is built
- Every plate is one thickness with a rolled edge and a soft bulge like horn (`SCUTE`, `belly`); lower edges are nearly straight with rounded corners (`blunt`, at most a 1 cm dip).
- Chest and back: one broad plate over two bands on a hide vest. They bend with the back only, spread over the lower 27 cm, so the armhole keeps a clean edge; the olive cloth behind takes the pull of the arm.
- Shoulders: two plates that come out from under the cloth and share its weights.
- Skirt: one long slab and a small flap on each hip over hide panels; two bands in front, one behind. The middle shares both thighs, so the bands stay flat when the legs are together.
- Belt 7 cm, large plain buckle.
- Forearms: a tapering plate, a wrist plate and a plate on the back of the hand, over wrapped leather.
- Boots: a broad slanted band at the top, plain shin plate, one strap, stepped ankle plate.
- Hood: two stiff halves with a center ridge, cut off short behind in a thick stepped edge.

## Decisions
- One belly band behind under the belt, following the brief; the sheet is bare there.
- The hood stands about 1 cm higher than the brief says, so the woman's head fits.
- Red edges are left to the paint.

## Movement test
`lab_suite.mjs test`, 45 movements and poses on each body, 90 results.
- Skin in 10 results, all on the man at the head, 2 to 7 mm, inside the hood.

Looked at on both bodies, with bare skin marked: standing from all sides, walk, run at 0.2 and 0.5 s, casting at 0.8, 1.2, 2.4 and 4.4 s, chopping at 0.7 and 0.8 s, kneel, crouch from behind, overhead.

## Known faults
- Walk and run: the two front bands shift sideways with the leading leg.
- Colors are placeholders.
