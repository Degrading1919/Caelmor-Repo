# Mirewrought: geometry

27 December 2026. First version, untextured, both bodies. Not reviewed yet. Not in the game.

Brief: `../briefs/plate/07_MIREWROUGHT.md`. Build: `mirewrought.py`. Pictures: `mirewrought_geometry.jpg`.

## What makes it its own
Thick, soft-lipped layers stacked like cut peat, heavier and wider the lower they go. Tiers run level and drop at their ends in square steps. No collar: only mail stands at the neck.

## Counts, male / female
| Piece | Triangles | GPU vertices |
|---|---|---|
| head | 3,234 / 3,234 | 2,948 / 2,940 |
| torso | 6,530 / 6,552 | 6,034 / 6,158 |
| hands | 3,004 / 3,002 | 2,884 / 2,988 |
| legs | 6,178 / 6,178 | 5,894 / 5,906 |
| feet | 1,886 / 1,886 | 1,629 / 1,647 |
| **Set** | 20,832 / 20,852 | 19,389 / 19,639 |

## How it is built
- Helmet: low broad dome in two terraces, heavy brow ledge, narrow eye slit, wide face plate with three short slots a side. The back steps down in three tiers and flares.
- Chest and back: three stacked tiers over a plain belly plate, the lowest reaching furthest round the ribs. Behind, the tiers reach lower. A mudstone block hangs from the second tier on a leather loop.
- Shoulders: two wide, sloping terraces over one broad plate. All follow the upper arm.
- Forearms: thick tapered shell, a separate heavy cuff with a leather strap, broad hand plate, two knuckle bars.
- Belt: brown, with a large plain iron frame. Two short straps run down to the skirt.
- Skirt: three terraces a side, each wider than the last, a small stepped front plate, green cloth between. Behind, one terrace runs across the seat, a second below it, then the lower tiers part.
- Knees: two stacked trapezoids, the lower one wider. Shins: broad, with a thick top band and an ankle cuff in two steps. Boots: flat and wide, three foot plates.
- `steps` and `both_ends` in `mirewrought.py` draw the stepped lower edges. Behind each armhole sits the panel `gore` from `../tools/plate.py`.

## Decisions, following the brief
- Level tiers with a dip of about 1 cm instead of the sheet's V edges, and a rounded crown instead of the point.
- The three cut marks are left to the paint. Only the helmet has real slots.
- Dark iron buckle instead of brass.

## Movement test
`lab_suite.mjs test`, 45 movements and poses on each body, 90 results.
- Skin in 14 results: 1 point each at the head, 3 to 5 mm, and in the two casting clips on the man 4 points at the neck, up to 24 mm.
- Shape change in 72 results: the skirt, which follows the hips at the top and the thigh below.

Looked at on both bodies, with bare skin marked: standing, walk, run, bow, casting from 0.8 to 4.4 s, two-handed slash, chopping at 0.8 s, kneel, head down, overhead. No bare skin was visible, also not at the neck in casting at 2.7 s, where the test counts it.

## Known faults
- Kneel: the terraces fold up over the raised thigh and cross.
- In the standing pose the forearm cuffs hang close to the skirt.
- Casting at 1.2 s: small dark marks where the shoulder slab meets the chest.
- Casting at 4.4 s: points of the far shoulder show behind the back.
- Colors are placeholders.
