# Mirewrought: geometry

27 December 2026. Second version, untextured, both bodies. Reworked after review round 1. Passed the independent review. After the movement check the soft pad under the shoulder slabs was cut back behind (it came through the back plate in casting at 4.4 s), and the stone is now widest at the bottom. Not in the game.

Brief: `../briefs/plate/07_MIREWROUGHT.md`. Build: `mirewrought.py`. Pictures: `mirewrought_geometry.jpg`.

## What makes it its own
Thick, soft-lipped layers stacked like cut peat, heavier and wider the lower they go. Tiers run level and drop at their ends in square steps. No collar: only mail stands at the neck.

## Counts, male / female
| Piece | Triangles | GPU vertices |
|---|---|---|
| head | 2,914 / 2,914 | 2,574 / 2,560 |
| torso | 5,280 / 5,302 | 4,834 / 4,863 |
| hands | 3,004 / 3,002 | 2,884 / 2,988 |
| legs | 5,986 / 5,986 | 5,731 / 5,729 |
| feet | 1,886 / 1,886 | 1,679 / 1,675 |
| **Set** | 19,070 / 19,090 | 17,702 / 17,815 |

## How it is built
- Helmet: low dome whose edge is a thick ledge sloping down to the back, a brow ledge that runs round into the first tier behind, narrow eye slit, wide face plate with three short slots a side. Two more tiers follow behind and flare.
- Chest and back: two thick tiers over a plain belly plate, with blunt lips about 1.5 cm proud. They are one plate drawn over steps, so they share one smooth border at the armhole. An uneven mudstone block hangs from the second tier on a leather loop.
- Shoulders: two wide, sloping terraces over one broad plate. All follow the upper arm.
- Forearms: thick tapered shell, a separate heavy cuff with a leather strap, broad hand plate, two knuckle bars.
- Belt: brown, with a large plain iron frame. Two short straps run down to the skirt.
- Skirt: three terraces a side, each wider than the last, a small stepped front plate, green cloth between. Behind, one terrace runs across the seat, a second below it, then the lower tiers part.
- Knees: two plates with a real step, the lower one wider, open in the middle. Shins: broad, with a thick top band and an ankle cuff in two steps. Boots: the forefoot spreads outward and ends square on a thick slab, three foot plates.
- `steps` and `both_ends` in `mirewrought.py` draw the stepped lower edges. Behind each armhole sits the panel `gore` from `../tools/plate.py`.

## Decisions, following the brief
- Level tiers with a dip of about 1 cm instead of the sheet's V edges, and a rounded crown instead of the point.
- The three cut marks are left to the paint. Only the helmet has real slots.
- Dark iron buckle instead of brass.

## Movement test
`lab_suite.mjs test`, 45 movements and poses on each body, 90 results.
- Skin in 14 results: 1 point each at the head, 3 to 5 mm, and in the two casting clips on the man 4 points at the neck, up to 24 mm.
- Shape change in 72 results: the skirt, which follows the hips at the top and the thigh below.

Looked at on both bodies, second version, with bare skin marked: standing, walk, run (also from behind), casting at 0.8, 1.2, 2.4 and 4.4 s, chopping at 0.7 and 0.8 s, kneel, crouch from behind. No bare skin was visible. The neck in casting at 2.7 s, where the test counts skin, was looked at on the first version only; that area has not changed. Bow, two-handed slash and overhead were looked at on the first version only.

## Known faults
- Kneel: the terraces fold up over the raised thigh and cross.
- In the standing pose the forearm cuffs hang close to the skirt.
- Casting at 1.2 s: small dark marks where the shoulder slab meets the chest.
- Casting at 4.4 s: points of the far shoulder show behind the back.
- Colors are placeholders.
