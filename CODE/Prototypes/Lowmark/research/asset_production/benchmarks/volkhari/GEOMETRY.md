# Volkhari flameward: geometry

27 December 2026. Third version after review round 2, untextured, both bodies. Passed the independent review and the movement check. Not in the game.

Brief: `../briefs/ranged/09_VOLKHARI_FLAMEWARD.md`. Build: `volkhari.py`. Pictures: `volkhari_geometry.jpg`.

## What makes it its own
One long supple band the eye can follow from the left shoulder across the chest to the waist, the knot and the sash. No plates, buckles or pins.

## Counts, male / female
| Piece | Triangles | GPU vertices |
|---|---|---|
| head | 1,034 / 1,034 | 655 / 655 |
| torso | 6,586 / 6,568 | 4,478 / 4,513 |
| hands | 2,560 / 2,558 | 1,903 / 1,939 |
| legs | 5,616 / 5,616 | 3,933 / 3,942 |
| feet | 4,726 / 4,726 | 3,353 / 3,419 |
| **Set** | 20,522 / 20,502 | 14,322 / 14,468 |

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
- Chop at 0.8 s: a narrow strip of open air is left between band and cape near the neck, mostly on the woman.
- Seen by the reviewer: casting at 1.2 s, woman, a corner of the scarf through the band at the neck; casting at 0.8 s, an uneven band edge at the left shoulder with a short dark slit on the woman.
- Seen in the movement check: casting at 1.3 s, the cape comes through the band on the left shoulder with a ragged edge; run at 0.5 s, a slightly ragged skirt edge beside the knot.
- Casting at 1.2 s from behind: a small uneven light corner at the left shoulder.
- In the build pose only, man: a small gap beside the beads under the left arm. Not visible standing in the game pose.
- Round 3 changes: band 19 mm thick, so its inner side no longer shows through; it lies closer to the back; the thin lower layer ends behind the shoulder.
- The marks on the cloth are paint and wait for approval. Colors are placeholders.

