# Fell Stag: geometry

27 December 2026. Second version, after review round 1; untextured, both bodies. Passed the independent review and the movement check. Not in the game.

Brief: `../briefs/ranged/05_FELL_STAG.md`. Build: `fellstag.py`. Pictures: `fellstag_geometry.jpg`.

## What makes it its own
A long split coat whose lower edge falls from the front strips to a corner at the side and on to long tips beside the split behind. Cape corners point the same way. Lacing down the front and the spine, one goat horn at the throat.

## Counts, male / female
| Piece | Triangles | GPU vertices |
|---|---|---|
| head | 1,186 / 1,186 | 734 / 734 |
| torso | 6,228 / 6,238 | 4,675 / 4,672 |
| hands | 2,604 / 2,602 | 2,335 / 2,385 |
| legs | 4,568 / 4,568 | 3,356 / 3,359 |
| feet | 4,362 / 4,362 | 3,557 / 3,534 |
| **Set** | 18,948 / 18,956 | 14,657 / 14,684 |

## How it is built
- Every hide edge is a thin pale cut edge (`CUT`), 6 mm wide and barely raised, as its own color.
- Cape: two halves; the left one lies over the right behind. The hem rises steeply to both sides of one long point over each arm (to 1.17), and broad folds run from the throat to the points. Along the spine it stays with the chest, at the shoulders it follows the arms.
- Scarf: closes around the neck with one fold of its own; there is no separate collar.
- Hood: narrow, flat sides, the brow drawn far forward to a point, a sharp crown.
- Second layer: a short pointed piece on each upper arm that moves with the sleeve.
- Bodice: narrow panels with raised seams, open by a finger's width over a dark strip, crossed lacing. It bends with the back only, so its armhole stays a clean edge; the dark cloth behind takes the pull of the arm.
- Coat: one piece per side with one weight field (`coat_bind`); a sharp corner at 0.43 beside each shin, seen from the front too. Above the split both legs share the middle; below it each tail goes with its own leg, and from the knee on with the lower leg. It has a dark inner face.
- Forearms: one long keeled Skirl plate with a point past the elbow, two flat straps. Shins: one long tapering keeled plate, strap above, narrow ankle strap.

## Decisions, following the brief
- No Skirl slots; metal only on forearms and shins, so the sheet's steel on the back of the hand is left out.
- One horn, hanging singly.
- The small buckles at the sides of the bodice are left out.
- The instep plate of the brief is left out: it sinks into the boot and leaves chips.
- Swirls are left to the paint.

## Movement test
`lab_suite.mjs test`, 45 movements and poses on each body, 90 results.
- Skin in 21 results, all inside the face opening or at the neck in the shadow of the hood: 2 to 7 mm, 12 mm with the head turned, 15 to 20 mm on the woman at the end of casting and when hit. Looked at there: no skin outside the opening.

Looked at on both bodies, with bare skin marked: standing, walk, run at 0.1, 0.2, 0.5 and 0.6 s, casting at 0.8, 1.2, 2.4 and 4.4 s, staff casting, chopping at 0.7 and 0.8 s, bow, two-handed slash at 0.6 s, kneel, crouch from behind, overhead, head turned, bowed and laid back.

## Known faults
- Casting at 1.2 and 1.3 s, from the front left: the cape folds into itself beside the knot. Softer since the front follows the shoulder from further in, but on the man a dark notch remains.
- Overhead: a gap between cape and bodice shows the shirt.
- Colors are placeholders; the sheet's russet is a little redder than the standard.
