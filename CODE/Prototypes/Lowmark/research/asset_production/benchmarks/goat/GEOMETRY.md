# Goat leather: geometry

27 December 2026. First version for review, untextured, both bodies. Not in the game.

Brief: `../briefs/ranged/02_GOAT_LEATHER.md`. Build: `goat.py`, with the quilting, fleece and horn toggles in `../tools/soft.py`. Pictures: `goat_geometry.jpg`.

## What makes it its own
Thick rolls of fleece at every opening, large soft quilted diamonds, and horn toggles. A round, bundled outline without corners.

## Counts, male / female
| Piece | Triangles | GPU vertices |
|---|---|---|
| head | 1,804 / 1,788 | 2,703 / 2,653 |
| torso | 5,784 / 5,588 | 7,457 / 7,221 |
| hands | 3,308 / 3,306 | 3,010 / 3,078 |
| legs | 4,288 / 4,416 | 4,878 / 5,131 |
| feet | 4,558 / 4,630 | 4,114 / 4,223 |
| **Set** | 19,742 / 19,728 | 22,162 / 22,306 |

The GPU count is higher than in other sets, because every quilted seam is a real edge that splits the shading.

## Changes from the sheet
- The center panels end in a soft, rounded lozenge, as the brief rules.
- Diamonds: about four across the chest, modeled as valleys. The sides of the coat under the arms are plain.
- The diamonds on the hood and skirt sides are larger than on the sheet.

## Movement test
`lab_suite.mjs test`, 45 movements and poses on each body, 90 results.
- Skin in 10 results, 1 to 2 points each at the head and neck. Most are 3 to 7 mm, the fall 13 mm and one point in the bow 27 mm under the collar. Seen from four sides at that moment, no skin shows on the neck.
- No stretched parts.

Looked at on both bodies: standing from six sides, the neck from front and back, run, casting with and without a staff, bow, two-handed swing, mining, crouch, kneel, high step, head turn, head down, head back, arms back.

## Known faults
- Kneel and high step: the raised thigh comes out through the front opening of the skirt.
- Casting: the collar covers the chin when the head bends down.
- Colors are placeholders.
