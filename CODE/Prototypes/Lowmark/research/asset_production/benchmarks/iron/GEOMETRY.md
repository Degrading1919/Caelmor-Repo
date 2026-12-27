# Iron: geometry

27 December 2026. Third version, untextured, both bodies. Its shapes passed the independent review on both bodies (037f75f). Not in the game.

Brief: `../briefs/plate/02_IRON.md`. Build: `iron.py`, with the flat panel helpers in `../tools/slab.py`. Pictures: `iron_geometry.jpg`.

## What makes it its own
Flat slabs with cut corners. The panels are flat between a few key points instead of curving, the helmet is a flat-topped cylinder, the shoulders are square boxes in two layers, and every plate ends in a straight edge. There is no point, ridge or fluting anywhere, which is what separates it from Steel.

## Counts, male / female
| Piece | Triangles | GPU vertices |
|---|---|---|
| head | 1,612 / 1,612 | 1,705 / 1,678 |
| torso | 3,011 / 3,029 | 3,540 / 3,573 |
| hands | 1,610 / 1,608 | 1,872 / 1,917 |
| legs | 4,360 / 4,362 | 4,845 / 4,852 |
| feet | 1,640 / 1,640 | 2,032 / 2,020 |
| **Set** | 12,233 / 12,251 | 13,994 / 14,040 |

GPU vertices are higher than triangles because flat faces cannot share corners.

## After the first review
| Point | Change |
|---|---|
| Face plate open at the sides | It now has a cheek on each side that turns back, lies on the helmet wall and rises to the brow band |
| Helmet tall and narrow, guard like a skirt | Wall 9 % wider on the man and 4 % on the woman, top 1 cm lower. The guard is a flat riveted band that lies on the wall |
| Chest like a barrel | One flat plane in front and angled sides. The nearly level fold is at the widest line (1.29 m on the man, 1.26 m on the woman); from there straight planes taper to the belt, and the waist band continues them |
| Forearm boards | Closer to the arm, six faces with a fold along the middle, cut corners at the elbow |
| Collar | Upright and visible all round, with the riveted slabs on it |
| Toes | A square block about 7 cm tall with a small bevel |
| Woman, casting: belt strap in strands | The hanger straps move as one piece with their slab |
| Optional | Wider bevels on shoulders, chest and forearms; flat shoulder fronts |

## Changes from the sheet
- Second skirt layer and mail are kept, so the thigh is never bare between the slabs.
- The rear yoke is a separate cut-corner plate with four rivets.
- Colors are placeholders.

## Movement test
`lab_suite.mjs test`, 45 movements and poses on each body, 90 results.
- Skin: 6 results, 1 point each at the neck, 2 to 3 mm. Not looked at up close.
- Shape change in plates: the hip slabs and their straps squeeze in 27 results, because they follow the thigh and the hips together. The hip slabs shorten to 0.85 at most in the run and 0.74 in the high step pose; the straps to 0.75 in the crouch. No other piece changes shape.

Looked at on both bodies: standing, walk, run, bow, overhead, casting, chop, two-handed swing, kneel, crouch, bend, head down, arms back.

## Raised arms
- 27 December: a panel behind each armhole now stays with the chest, and the shirt's own side there is gone. Before, chopping opened a hole into the armor. Looked at on both bodies at 0.6 to 0.9 s of the chop and standing; suite run again, no new skin or stretch in the chest.
- Second version, same day: in casting (0.8 to 2.4 s) the first panel came through the shirt on the man as a dark patch. Its upper front now lies deeper, so it stays behind the shirt when the arm comes forward and still closes the opening when the arm goes up. Looked at on both bodies with bare skin marked: casting 0.8, 1.2 and 2.4 s, chop 0.8 s, bow 1 s, run 0.2 s, standing. No skin and no patch. A thin dark crease in the shirt near the front edge is older than the panel and stays.
- Movement test repeated on the second version: skin in 6 of 90 results, 3 mm at most, at the head: as before.

## Known faults
- Casting, arm pulled across the chest: the mail at the armhole shows as a dark patch, as on Steel.
- Overhead: the shoulder boxes turn up beside the helmet and lie over the yoke.
- Walk and run: when a leg swings, the hanger straps slide a little over the belt or away from it. In the run the rear center plate lifts away from the seat.
- Head bent down: the face plate meets the collar.
- Shoulder boxes cross the chest plate by up to 35 mm in about 20 movements by the test's measure. In the views looked at they overlap without a torn edge.
