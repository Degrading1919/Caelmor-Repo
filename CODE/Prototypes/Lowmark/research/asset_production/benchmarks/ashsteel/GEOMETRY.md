# Ashsteel: geometry

27 December 2026. Second version, untextured, both bodies. Reworked after review round 1. Passed the independent review. Front middle plate shortened after the movement check, which it then passed; inner plates widened after the reviewer's second look, then changed again after the movement check. Passed both checks. Not in the game.

Brief: `../briefs/plate/08_ASHSTEEL.md`. Build: `ashsteel.py`. Pictures: `ashsteel_geometry.jpg`.

## What makes it its own
Pale stone columns split by one ember seam. Upright six-sided tower shoulders, large flat facets that meet at firm angles, a skirt of upright strips broken off at different lengths, and a body that leans forward at brow, chest and toes.

## Counts, male / female
| Piece | Triangles | GPU vertices |
|---|---|---|
| head | 1,336 / 1,336 | 1,838 / 1,878 |
| torso | 2,070 / 2,098 | 2,779 / 2,813 |
| hands | 1,476 / 1,474 | 2,010 / 2,067 |
| legs | 3,812 / 3,814 | 5,533 / 5,563 |
| feet | 1,660 / 1,660 | 2,026 / 2,056 |
| **Set** | 10,354 / 10,382 | 14,186 / 14,377 |

## How it is built
- Shoulders: class `Tower`, a six-sided prism with rows for cap, roof, ledge, column and foot rim. It leans inward by about 11 degrees in the fitting pose, so that it stands nearly upright when the arm hangs. It follows the upper arm, with one small plate beneath. A lid closes the roof from below.
- Chest, back, belly and skull: class `Net`, large planes given by their corners, so every edge between two planes stays hard. The upper block juts forward and breaks at 1.24 m; the belly falls back below it, with a slanting side facet. The back has the same break.
- Seam: two plates with a gap of about 8 mm, and a narrow floor of its own color about 5 mm deep. It runs over crown, chest, back, middle plates, shins and feet.
- Collar: six-sided, open at the throat, on a sloped base.
- Helmet: faceted cone, brow roof jutting forward, face plate slanting out toward the chin, eight slots, six-sided boss, flared guard in flat panels.
- Skirt: upright strips side by side, cut at different lengths, every second one standing forward; three short tabs a side over them; a long middle plate behind and a short one in front, which ends above the raised thigh. Below the short plate two wide inner plates meet in the middle and form the sheet's point; they begin just above the lower edge of the short plate and follow their own thigh only gradually, so nothing rises over the belt. A small plate fixed to the hips closes the space above them. In the build pose they stand about 3 to 4 cm apart at the tip, because the legs come closer together when standing in the game. Strips have parallel sides and six-sided ends. They and the rear plates share one field of weights (`mid`), so they do not cross in the run. The front middle plate is stiffer (`stiff`) and follows the hips more than the thighs. In front the strips go fully with the thigh and are long enough to lie on it when it is raised in the run.
- Knees: a large upright wedge with a six-sided flat front and a ridge above and below it. Its foot laps over the angled collar on the shin. Boots: a wedge toe of three flat planes on a square sole, three faceted plates in two halves, toe lifted by 1 cm.
- Gauntlets: six-sided plate, wide at the elbow, six-sided wrist ring, hand plate, two knuckle blocks.

## Decisions, following the brief
- Towers stand at 1.48 / 1.43 m at the cap, 1.41 / 1.36 at the ledge, higher than the brief's 1.44 and 1.36. Lower, the shoulder itself comes through the roof. In motion they stay clear of the head.
- No seam on shoulders, hips and knees. No emblem on the buckle.
- The rear middle plates follow both thighs; the front one mostly the hips.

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
- Standing, man: the two inner plates overlap a little at the tip, so the point has a small step.
- Run at 0.1 s: the upper edge of the inner plate crosses the tip of the short plate for a moment.
- Colors are placeholders.
