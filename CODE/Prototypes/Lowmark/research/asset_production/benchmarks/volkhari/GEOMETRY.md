# Volkhari flameward: geometry

29 December 2026. **Rebuilt from the version 2 brief** after Collin's review ("Currently appears too ordinary for ancient equipment."). Untextured, both bodies. Changed after the first focused review; waiting for the second look. Not in the game. The earlier version is in the history at 657208ed.

Brief: `../briefs/ranged/09_VOLKHARI_FLAMEWARD.md`. Build: `volkhari.py`. Pictures: `volkhari_geometry.jpg`.

## What makes it its own
One long band, folded with great care: three flat folds from the right ribs over the left shoulder, gathered behind into a flat fold shaped like a flame, round the waist, tied in a large knot, and hanging in two long tails. The outermost edge of each piece turns out a strip of pale lining. No plates, buckles or pins.

## Counts, male / female
| Piece | Triangles |
|---|---|
| head | 1,612 / 1,612 |
| torso | 7,816 / 7,806 |
| hands | 3,084 / 3,082 |
| legs | 7,500 / 7,496 |
| feet | 4,762 / 4,762 |
| **Set** | 24,774 / 24,758 |

## How it is built
- `ribbon`: closed strips between two edge curves. `part` cuts a band into folds, `turned` lays the pale strip along an edge, `spiral` winds one band round a limb so that each turn covers the edge of the last.
- Chest band: three lapped folds of uneven width, told apart by their shadow, together about 24 mm deep. Only the outermost has the pale edge, because several even lines read as sport stripes. The cape layers end beneath it.
- Flame fold: three nested layers on one even curve (`FS`) over band and cape, with the gathered cloth beneath, so no light shows behind it.
- Knot: larger, bound with seven ember beads. The bead strings at the shoulders are gone.
- Tails: in front to 0.42 / 0.44, following the left thigh and, below the knee, the shin. Behind to 0.38 / 0.40, hanging from both legs.
- Skirt: longer on the right and behind, rising to the knot.
- Forearms and shins: five even turns of one band under a folded cuff.
- Hood: a flat fold on each side, from the brow over the crown to the nape, and one pale edge around the face. Collar in two flat turns with the scarf over it.
- A hidden ball of cloth fills the armhole.

## For Collin to approve
- The marks on the cloth are paint only and not made yet. They must be drawn and approved first.

## Movement test
`lab_suite.mjs test`, 45 movements and poses on each body, 90 results. Skin in 8, 1 point each, at the head or the neck, up to 5 mm in the ones read.
Looked at with bare skin marked, both bodies: standing, walk, run at 0.2 and 0.5 s, casting at 1.2, 2.8 and 3.2 s, chopping, bow, being hit. Not looked at: kneeling, crouching and overhead strikes.

## Known faults
- Casting at 1.2 s: the hand goes into the skirt, as with other wide hips.
- Colors are placeholders.
