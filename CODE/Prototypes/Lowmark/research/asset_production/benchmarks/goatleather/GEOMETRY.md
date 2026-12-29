# Goat leather: geometry

29 December 2026. Fifth version: the cloth under a raised arm now goes with the arm and is one brown, so nothing looks torn when chopping. Untextured, both bodies. Ran through the movement suite. Not in the game.

Brief: `../briefs/ranged/02_GOAT_LEATHER.md`. Build: `goatleather.py`, with the quilting, fleece and horn toggles in `../tools/soft.py`. Pictures: `goatleather_geometry.jpg`.

## What makes it its own
Thick rolls of fleece at every opening, large soft quilted diamonds, and horn toggles. A round, bundled outline without corners.

## Counts, male / female
| Piece | Triangles | GPU vertices |
|---|---|---|
| head | 2,112 / 2,096 | 2,668 / 2,649 |
| torso | 7,444 / 7,074 | 8,951 / 8,464 |
| hands | 3,308 / 3,306 | 3,010 / 3,078 |
| legs | 4,912 / 5,040 | 5,306 / 5,530 |
| feet | 4,558 / 4,630 | 4,114 / 4,223 |
| **Set** | 22,334 / 22,146 | 24,049 / 23,944 |

The set is about 2,000 triangles over the provisional 20,000: the round cushions and the fuller collar need them. The GPU count is higher than in other sets, because color changes along every seam and between tufts of fleece.

## Changed after round 1
- Quilting: larger diamonds, each a broad cushion with smooth shading that falls away only at a thin seam.
- Collar: two full rolls all the way round the neck that meet at the toggle, without flat faces behind.
- Breast toggle: lies flat and level on the chest, held by a loop on each side.
- Casting, 2.4 s: the collar sits lower in front and beside the neck. It reaches the chin at most.
- Casting, 4.4 s: the back of the cape stays closed, and the collar stays whole in front.
- Fleece along the cape hem is thicker.
- Renamed from `goat` to `goatleather`, like the overnight pieces.

## Changed after round 2
- Casting, 2.4 s: the man's collar sits lower beside the neck and leaves the mouth free.
- Hood: the seams meet in a small leather button that closes the tip.

## Changes from the sheet
- The center panels end in a soft, rounded lozenge, as the brief rules.
- Diamonds: about three across the chest, modeled as valleys. The sides of the coat under the arms are plain.
- The diamonds on the hood and skirt sides are larger than on the sheet.

## Changed after the review of Riverwarden
- The armhole and the top of the sleeve now take the weights of the cape itself (`cape_sleeve` in `tools/drape.py`), so the sleeve no longer comes through the back of the cape in casting at 4.4 s.

## Movement test
`lab_suite.mjs test`, 45 movements and poses on each body, 90 results.
- Skin in 11 results, 1 to 2 points each at the head and neck, 7 mm at most. The movement test was repeated after the sleeve change, with the same counts.
- No stretched parts.

Looked at on both bodies: standing from six sides, the neck from front and back, run, casting with and without a staff, bow, two-handed swing, mining, crouch, kneel, high step, head turn, head down, head back, arms back.

## Known faults
- Kneel and high step: the raised thigh comes out through the front opening of the skirt.
- Casting, 2.4 s: the collar touches the chin when the head bends down.
- Colors are placeholders.

## Raised arms
- 27 December: with a raised arm the hidden shirt tore and its pieces came through the side of the tunic. A panel (`gore` in `../tools/plate.py`) now stays with the chest behind each armhole, and the shirt is gone where another layer hides it. Looked at on both bodies with bare skin marked: casting 0.8, 1.2 and 2.4 s, chop 0.8 s, bow 1 s, run 0.2 s, standing. No skin beyond face and hands. The panel shows as a slightly darker area under the raised arm, in the same cloth.
- Movement test repeated on the second version: skin in 16 of 90 results (11 before). The new ones are single points of the right upper arm behind the armhole, up to 30 mm in casting. Looked at in casting and rod casting from four sides: they lie under the cape and do not show.
- 27 December, third version: the loose sleeve now follows the arm bones only. Before, a few points on the inside of the arm picked up the chest beside them and drew out a flap below the raised arm. Looked at on both bodies in chopping, bow, mining and casting. Movement test repeated: same counts as before.
