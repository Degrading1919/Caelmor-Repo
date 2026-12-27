# Volkhari flameward: geometry

27 December 2026. First version, untextured, both bodies. Not reviewed yet. Not in the game.

Brief: `../briefs/ranged/09_VOLKHARI_FLAMEWARD.md`. Build: `volkhari.py`. Pictures: `volkhari_geometry.jpg`.

## What makes it its own
One long supple band the eye can follow from the left shoulder across the chest to the waist, the knot and the sash. No plates, buckles or pins.

## Counts, male / female
| Piece | Triangles | GPU vertices |
|---|---|---|
| head | 1,034 / 1,034 | 655 / 655 |
| torso | 6,792 / 6,794 | 4,562 / 4,597 |
| hands | 2,336 / 2,334 | 1,793 / 1,830 |
| legs | 5,216 / 5,216 | 3,521 / 3,529 |
| feet | 4,598 / 4,598 | 3,291 / 3,357 |
| **Set** | 19,976 / 19,976 | 13,822 / 13,968 |

## How it is built
- Bands (`ribbon`) are closed strips between two edge curves, both long edges folded over. The wide band runs round the left shoulder and lies on the cape behind.
- Torso: dark vest, two low wraps, one crossing wrap, a thin dark layer with a cape layer over it, two scarf turns at the neck, one short string of beads at each shoulder.
- Legs: three waist turns, a knot at the left, the skirt right over left with an opening beside the sash, a dark inner panel. The sash follows the left thigh, the knot stays with the waist.
- Forearms: wrapped bracer with a folded band at each end. Boots: folded cuff and one band that spirals to the ankle.
- Hood: soft, low, folded rim.

## For Collin to approve
- The marks on the cloth are paint only and not made yet. They need Collin's approval.

## Movement test
`lab_suite.mjs test`, 45 movements and poses on each body, 90 results. Skin in 6 results, all at the head.

## Known faults
- Casting at 0.8 to 1.3 s: where the left arm swings across the chest, the wide band and the cape layer cut through each other and the edge looks torn, on both bodies.
