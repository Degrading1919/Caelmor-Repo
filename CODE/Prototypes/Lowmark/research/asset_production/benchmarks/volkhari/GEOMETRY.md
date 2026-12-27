# Volkhari flameward: geometry

27 December 2026. Second version after review round 1, untextured, both bodies. Waiting for round 2. Not in the game.

Brief: `../briefs/ranged/09_VOLKHARI_FLAMEWARD.md`. Build: `volkhari.py`. Pictures: `volkhari_geometry.jpg`.

## What makes it its own
One long supple band the eye can follow from the left shoulder across the chest to the waist, the knot and the sash. No plates, buckles or pins.

## Counts, male / female
| Piece | Triangles | GPU vertices |
|---|---|---|
| head | 1,034 / 1,034 | 655 / 655 |
| torso | 6,542 / 6,534 | 4,413 / 4,437 |
| hands | 2,560 / 2,558 | 1,903 / 1,939 |
| legs | 5,616 / 5,616 | 3,933 / 3,942 |
| feet | 4,726 / 4,726 | 3,353 / 3,419 |
| **Set** | 20,478 / 20,468 | 14,257 / 14,392 |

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
- Casting at 1.2 s: one small dark spot on the band (man), a small pointed end of the thin lower layer in front of the band (woman), and from behind a small light corner at the left shoulder (woman).
- Chop: open air between band and back is smaller but not gone.
- Round 2 changes: the band lies on the shoulder instead of the upper arm, and the cape layers end under it; flat folded knot; flat folded bands at forearm and knee; slanted flat panels behind; the lower cape layer is red like the sheet.
- The marks on the cloth are paint and wait for approval. Colors are placeholders.

