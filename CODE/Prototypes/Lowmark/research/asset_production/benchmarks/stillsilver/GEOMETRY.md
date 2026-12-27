# Stillsilver: geometry

27 December 2026. First version, untextured, both bodies. Not reviewed yet. Not in the game.

Brief: `../briefs/plate/05_STILLSILVER.md`. Build: `stillsilver.py`. Pictures: `stillsilver_geometry.jpg`.

## What makes it its own
Pale metal that looks poured, with one wave running round the whole body: from the right ribs over the breast to the bead, over the left shoulder, and down the back to the right ribs. The set is lopsided on purpose, its edges are S-curves, and no strap or rivet shows.

## Counts, male / female
| Piece | Triangles | GPU vertices |
|---|---|---|
| head | 2,758 / 2,757 | 2,086 / 2,075 |
| torso | 6,236 / 6,248 | 5,398 / 5,443 |
| hands | 3,604 / 3,602 | 3,079 / 3,183 |
| legs | 5,996 / 5,996 | 5,443 / 5,484 |
| feet | 1,810 / 1,810 | 1,509 / 1,518 |
| **Set** | 20,404 / 20,413 | 17,515 / 17,703 |

## How it is built
- Helmet: smooth round skull. One raised band runs from behind the right cheek over the brow side and swells into a crest that lies on the crown and lifts only at its tip. Calm rounded face plate, curved eye slit, one soft upright slot a side, one bead at the left temple.
- Chest: breast and belly part along one long ripple, higher on the left. The wave is narrow at the right ribs, full over the breast, and ends in a curl round the bead. The same wave falls wider and simpler over the back.
- Shoulders: on the left the wave rolls over the cap and breaks the outline, and two plates step out below it. On the right a plain rounded cap with two plates lying close.
- Forearms: one shell with a wrapped seam from the inner elbow to the wrist and one curl. A smooth hand plate over two knuckle ripples.
- Skirt: two sweeps a side, front and back turned against each other, over blue-gray inner panels. Each side follows its own leg, and the seam lies under the counter-sweep. Outer thigh plates sit under the sweep.
- Knees: one long drop of metal, tip down, a little flatter on the inside. Shin bands taper out without a curl, as ruled in the brief.
- Feet: slim shoe, soft point, two rippled plates.
- The bands (`wave`), curls and bead seats are functions in `stillsilver.py`.
- Behind each armhole a mail panel stays with the chest (`gore` in `../tools/plate.py`), so a raised arm does not open the armor.

## Movement test
`lab_suite.mjs test`, 45 movements and poses on each body, 90 results.
- Skin in 6 results, 1 point each at the head, 2 to 3 mm.
- Shape change in 74 results, 1 to 9 edges each: mostly the skirt sweeps, which follow the hips at the top and the thigh below (down to 0.4 in chopping, up to 1.4 in walking with a shield).

Looked at on both bodies, without cast shadow: standing, walk, run, bow, casting at 2.4 and 4.4 s, two-handed slash, chopping at 0.6 to 0.9 s, overhead, crouch, kneel, high step, bend, head down, back and turned. The bow, slash, kneel, high step, bend and head poses were looked at before the last change to the shoulders.

## Known faults
- High step and kneel: the sweeps fold up over the raised thigh.
- A small pale corner of the breast plate's edge shows under the arm when standing.
- Casting at 2.4 s: the front and back sweeps meet at the right hip in a visible patch.
- A tiny mark stays at the back of the waist where two sweeps overlap.
- Colors are placeholders.
