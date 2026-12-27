# Ash hound pelt: geometry

27 December 2026. Third version, after review round 2, untextured, both bodies. Not in the game.

Brief: `../briefs/ranged/03_ASH_HOUND_PELT.md`. Build: `ashhound.py`, with the fur and small buckles in `../tools/fur.py`. Pictures: `ashhound_geometry.jpg`.

## What makes it its own
One lopsided pelt, long over the right arm and to a point behind it, short on the left, tied in a leather knot on the left collarbone. Everything else is slim, dark and strapped.

## Counts, male / female
| Piece | Triangles | GPU vertices |
|---|---|---|
| head | 1,012 / 1,012 | 710 / 710 |
| torso | 5,138 / 5,156 | 3,599 / 3,612 |
| hands | 3,708 / 3,706 | 3,171 / 3,205 |
| legs | 4,256 / 4,256 | 3,180 / 3,179 |
| feet | 5,018 / 5,018 | 4,109 / 4,099 |
| **Set** | 19,132 / 19,148 | 14,769 / 14,805 |

## How the fur is built
- The pelt is one thick sheet, about 2.5 cm deep, made of 19 locks side by side. Each lock has a rounded section and ends in a tapering tip.
- The valleys between the locks run up the whole sheet as furrows.
- Two soft steps in each lock, at uneven heights, give the look of layers. Nothing lies on top of anything else.
- The root is dark. Only the last 4 cm of a tip turn pale.
- The hip fur is the same surface, with nine locks and one step.
- The weights are blended over 5 cm on the man and 6.6 cm on the woman, so a raised arm folds the fur instead of creasing it.

## Changed after review round 2
- Three layers of plates replaced by the one sheet above.
- Chest: narrower locks that end in a point. Left shoulder: the locks run down and outward from the knot.
- Beside the right arm the locks are wider.
- The specks on the woman's trousers no longer show in close views standing and walking.

## Changed after review round 1
- The fur crosses the chest to the knot, and the scarf is one thin fold.
- Shin plates as wide as the shin, still plain and blunt. Iron cuffs closer to the arm.
- The dark patch on the vest below the fur was the shirt showing through; it is gone.

## Changes from the sheet
- Iron plates at elbow, wrist and shin only, and a plain blunt shield below the knee, as the brief rules.
- Behind, the tips fall straighter than on the sheet and only their ends bend to the right. Combed along the slanting edge they broke into slivers.

## Movement test
`lab_suite.mjs test`, 45 movements and poses on each body, 90 results.
- Skin in 11 results, 1 or 2 points each at the head, up to 12 mm (head turned).
- No stretched parts.

Looked at on both bodies, without cast shadow: standing from all sides, walk, run, bow at 0.64 and 1.2 s from behind, casting at 2.4 and 4.4 s from behind. The test has no bow movement for the left arm.

## Known faults
- Bow drawn at 1.2 s: the fur behind the right shoulder lies in a soft fold, and a few tips show their underside there.
- High step: the raised thigh pushes the center tab and cloth out of sight.
- Colors are placeholders.
