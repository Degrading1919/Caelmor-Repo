# Fell Stag: geometry

27 December 2026. First version, untextured, both bodies. Not reviewed yet. Not in the game.

Brief: `../briefs/ranged/05_FELL_STAG.md`. Build: `fellstag.py`. Pictures: `fellstag_geometry.jpg`.

## What makes it its own
A long split coat whose lower edge falls from the front strips to a corner at the side and on to long tips beside the split behind. Cape corners point the same way. Lacing down the front and the spine, one goat horn at the throat.

## Counts, male / female
| Piece | Triangles | GPU vertices |
|---|---|---|
| head | 1,238 / 1,238 | 768 / 768 |
| torso | 5,996 / 6,006 | 4,520 / 4,534 |
| hands | 2,604 / 2,602 | 2,335 / 2,385 |
| legs | 4,376 / 4,376 | 3,234 / 3,233 |
| feet | 4,362 / 4,362 | 3,557 / 3,534 |
| **Set** | 18,576 / 18,584 | 14,414 / 14,454 |

## How it is built
- Every hide edge is a thin pale cut edge (`CUT`), 6 mm wide and barely raised, as its own color.
- Cape: two halves on one surface; the left one crosses over the right behind. The hem is a pointed line with one corner over each arm. Along the spine it stays with the chest, at the shoulders it follows the arms.
- Second layer: a short pointed piece on each upper arm that moves with the sleeve.
- Bodice: narrow panels with raised seams, open by a finger's width over a dark strip, crossed lacing.
- Coat: one piece per side with one weight field (`coat_bind`). Above the split both legs share the middle; below it each tail goes with its own leg, and from the knee on with the lower leg. It has a dark inner face.
- Forearms: one long keeled Skirl plate with a point past the elbow, two flat straps. Shins: one long tapering keeled plate, strap above, narrow ankle strap.

## Decisions, following the brief
- No Skirl slots; metal only on forearms and shins, so the sheet's steel on the back of the hand is left out.
- One horn, hanging singly.
- The small buckles at the sides of the bodice are left out.
- The instep plate of the brief is left out: it sinks into the boot and leaves chips.
- Swirls are left to the paint.

## Movement test
`lab_suite.mjs test`, 45 movements and poses on each body, 90 results.
- Skin in 14 results: single points at the head and neck, 2 to 7 mm, 12 mm with the head turned; the face is open and the neck lies in the shadow of the hood.

Looked at on both bodies, with bare skin marked: standing, walk, run at 0.1, 0.2, 0.5 and 0.6 s, casting at 0.8, 1.2, 2.4 and 4.4 s, staff casting, chopping at 0.7 and 0.8 s, bow, two-handed slash at 0.6 s, kneel, crouch from behind, overhead, head turned, bowed and laid back.

## Known faults
- Chopping: ragged dark cloth edge at the armhole under the cape.
- Overhead: a gap between cape and bodice shows the shirt.
- Colors are placeholders; the sheet's russet is a little redder than the standard.
