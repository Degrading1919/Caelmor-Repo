# Slag beetle plate: geometry

27 December 2026. Third version after review round 2, untextured, both bodies. Passed the independent review and the movement check. Not in the game.

Brief: `../briefs/ranged/08_SLAG_BEETLE_PLATE.md`. Build: `slagbeetle.py`. Pictures: `slagbeetle_geometry.jpg`.

## What makes it its own
Whole glossy beetle shells wired over black hide. Two smooth domes on the shoulders, swollen shells with a plain blunt lip everywhere else, low rounded ridges that fan out in pairs over hood, chest and back, and wing cases that part along the spine.

## Counts, male / female
| Piece | Triangles | GPU vertices |
|---|---|---|
| head | 1,370 / 1,369 | 864 / 863 |
| torso | 7,024 / 7,034 | 5,269 / 5,298 |
| hands | 2,604 / 2,602 | 2,254 / 2,308 |
| legs | 4,362 / 4,362 | 3,125 / 3,124 |
| feet | 4,086 / 4,086 | 3,345 / 3,339 |
| **Set** | 19,446 / 19,453 | 14,857 / 14,932 |

## How it is built
- Shells are one curved surface each (`CASE`, `swell`), without rims or facets. The ridges (`vein`) are laid on the finished face of a shell (`Lie`).
- Torso: dark cloth vest, one chest shell that narrows to the belt, a pair of wing cases behind, dark wire laced across the open sides, two short straps under the neck cloth. The shells bend with the back only.
- Shoulders: a round bowl (`Bowl`), set flatter than the arm hangs, that rises from under the neck cloth, with a small dark shell of one plain rounded edge beneath it. Both follow the upper arm.
- Hips: two round shells on each side, the upper over the lower; a hide tab in front, a smooth shell behind that shares both thighs.
- Knees: a smooth egg on one band. Shins: one shell with two sweeping ridges, wired behind. Plain black boot.
- Forearms: one swollen shell with an elbow point and one ridge, double wire underneath, a small shell on the hand.
- Hood: a round bowl with a thick lip, flared behind, one ridge over the crown and one curving back on each side.

## Choices against the brief
- No legs, jaws, horns or eyes; the ridges stay low.
- The gloss is left to the paint.

## Movement test
`lab_suite.mjs test`, 45 movements and poses on each body, 90 results.
- Skin in 18 results, all at the head, 2 to 7 mm, inside the hood.

Looked at, with bare skin marked, not every version from every side: standing from all sides, walk, run at 0.1, 0.2, 0.5 and 0.6 s, casting at 0.8, 1.2, 2.4, 2.8 and 4.4 s, chopping at 0.7 and 0.8 s, bow, kneel, crouch, high step, lunge, overhead, head turned and bowed.

## Known faults
- Casting at 2.4 s: the side panel shows a straight dark edge on the chest, no torn points.
- Raised knee in the run: the front tab turns up behind the belt with the thigh.
- Casting at 2.4 s: small pale pieces at the armhole. Chop at 0.7 s: ragged cloth ends beside the shoulder.
- For whoever paints it: keep the front tab the brown of the trousers, or fix the tab first, because the raised thigh hides half of it in the run.
- Colors are placeholders.

