# Tarnish serpent: geometry

27 December 2026. Third version, passed the independent review; rear cloth reworked after the movement check, untextured, both bodies. Not in the game.

Brief: `../briefs/ranged/06_TARNISH_SERPENT.md`. Build: `tarnishserpent.py`. Pictures: `tarnishserpent_geometry.jpg`.

## What makes it its own
Few, wide, nearly straight belly bands with blunt square ends, stacked down the chest, the back and the skirt; the widest belt of the ranged sets; two broad plates on each shoulder under heavy folded cloth. Stillwater serpent has rows of small curved scales; this has none.

## Counts, male / female
| Piece | Triangles | GPU vertices |
|---|---|---|
| head | 1,568 / 1,568 | 1,000 / 991 |
| torso | 6,128 / 6,130 | 4,745 / 4,860 |
| hands | 2,988 / 2,986 | 2,427 / 2,460 |
| legs | 4,904 / 4,904 | 3,309 / 3,312 |
| feet | 4,142 / 4,142 | 3,474 / 3,458 |
| **Set** | 19,730 / 19,730 | 14,955 / 15,081 |

## How it is built
- Every plate is one firm layer, slightly curved, with a crisp edge about 8 mm thick (`SCUTE`, `belly`); lower edges are nearly straight with rounded corners (`blunt`, at most a 1 cm dip).
- Chest and back: one broad plate over two bands on a hide vest. They bend with the back only, spread over the lower 27 cm, so the armhole keeps a clean edge; the olive cloth behind takes the pull of the arm.
- Shoulders: two broad plates that lie almost flat like a roof, square at both ends, the upper stepped over the lower. They come out from under the cloth and share its weights.
- Skirt: one long slab and a small flap on each hip over hide panels; two bands in front, one behind. The middle follows the hips and only its lower end gives way, so the bands stay level in walk and run.
- Belt 7 cm, large plain buckle.
- Forearms: a tapering plate, a wrist plate and a plate on the back of the hand, over wrapped leather.
- Boots: a broad slanted band at the top, plain shin plate, one strap, stepped ankle plate.
- Hood: two firm shells that meet in a long ridge, low and flat on top, with a thick stepped edge behind that stops short of the neck cloth.

## Decisions
- One belly band behind under the belt, following the brief; the sheet is bare there.
- The hood stands about 1 cm higher than the brief says, so the woman's head fits.
- Red edges are left to the paint.

## Movement test
`lab_suite.mjs test`, 45 movements and poses on each body, 90 results.
- Skin in 10 results, all on the man at the head, 2 to 7 mm, inside the hood.

Looked at on both bodies, with bare skin marked: standing from all sides, walk, run at 0.2 and 0.5 s, casting at 0.8, 1.2, 2.4 and 4.4 s, chopping at 0.7 and 0.8 s, kneel, crouch from behind, overhead.

## Known faults
- Chopping at 0.7 and 0.8 s: under the raised arm the cloth edge still shows a few angular ends.
- Round 3 changes: the ridge cord is wider and higher and covers the nicks beside it; the brow trim follows the hood's own points and no longer sinks in; armhole rebuilt the way Fell Stag has it.
- Rear cloth: below the wide band it goes with the thighs, so a leg swung back no longer comes through it.
- Colors are placeholders.
