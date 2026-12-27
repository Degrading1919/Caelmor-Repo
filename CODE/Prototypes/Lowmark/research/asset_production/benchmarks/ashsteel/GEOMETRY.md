# Ashsteel: geometry

27 December 2026. First version, untextured, both bodies. Not reviewed yet. Not in the game.

Brief: `../briefs/plate/08_ASHSTEEL.md`. Build: `ashsteel.py`. Pictures: `ashsteel_geometry.jpg`.

## What makes it its own
Pale stone columns split by one ember seam. Upright six-sided tower shoulders, large flat facets that meet at firm angles, a skirt of upright strips broken off at different lengths, and a body that leans forward at brow, chest and toes.

## Counts, male / female
| Piece | Triangles | GPU vertices |
|---|---|---|
| head | 1,472 / 1,472 | 1,810 / 1,850 |
| torso | 2,486 / 2,514 | 3,017 / 3,063 |
| hands | 1,476 / 1,474 | 1,834 / 1,899 |
| legs | 3,970 / 3,970 | 5,010 / 5,056 |
| feet | 1,786 / 1,786 | 1,944 / 1,938 |
| **Set** | 11,190 / 11,216 | 13,615 / 13,806 |

## How it is built
- Shoulders: class `Tower`, a six-sided prism with rows for cap, roof, ledge, column and foot rim. It leans inward by about 11 degrees in the fitting pose, so that it stands nearly upright when the arm hangs. It follows the upper arm, with one small plate beneath. A lid closes the roof from below.
- Chest and back: `Flat` panels. The upper block juts forward and breaks at 1.24 m; the belly falls back below it, with a slanting side facet. The back has the same break.
- Seam: two plates with a gap of about 8 mm, and a narrow floor of its own color about 5 mm deep. It runs over crown, chest, back, middle plates, shins and feet.
- Collar: six-sided, open at the throat, on a sloped base.
- Helmet: faceted cone, brow roof jutting forward, face plate slanting out toward the chin, eight slots, six-sided boss, flared guard in flat panels.
- Skirt: upright strips side by side, cut at different lengths, every second one standing forward; three short tabs a side over them; long middle plates in front and behind. All share one field of weights (`mid`), so they do not cross in the run.
- Knees: a wedge of eight planes round a flat front, with a separate angled collar on the shin. Boots: three faceted plates in two halves, toe lifted by 1 cm.
- Gauntlets: six-sided plate, wide at the elbow, six-sided wrist ring, hand plate, two knuckle blocks.

## Decisions, following the brief
- Towers stand at 1.48 / 1.43 m at the cap, 1.41 / 1.36 at the ledge, higher than the brief's 1.44 and 1.36. Lower, the shoulder itself comes through the roof. In motion they stay clear of the head.
- No seam on shoulders, hips and knees. No emblem on the buckle.
- The middle plates follow both thighs.

## Movement test
`lab_suite.mjs test`, 45 movements and poses on each body, 90 results.
- Skin in 6 results: 1 point each at the head, 2 to 3 mm.
- Shape change in 72 results: the skirt, which follows the hips at the top and the thighs below.

Looked at on both bodies, with bare skin marked: standing, walk, run (also from behind), bow, casting at 0.8, 1.2, 2.4 and 4.4 s, two-handed slash, chopping at 0.7 and 0.8 s, kneel, crouch, head down and turned, overhead. No bare skin was visible.

## Known faults
- Casting at 1.2 s: corners of the tower's ledge and foot come through the chest front.
- Kneel: the thigh pushes the front strips aside and stands bare of plates.
- Crouch from behind: the strips bunch at the sides.
- Run at 0.5 s from behind: a small dark nick on the rear middle plate.
- Colors are placeholders.
