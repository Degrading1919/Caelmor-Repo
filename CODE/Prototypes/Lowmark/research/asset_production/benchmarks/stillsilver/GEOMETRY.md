# Stillsilver: geometry

29 December 2026. Fifth version: clean line at the waist and collar, and the gray patch on the wave is gone. Polish left, only seen very close: a pale sliver at the left armhole. Untextured, both bodies. Ran through the movement suite. Not in the game.

Brief: `../briefs/plate/05_STILLSILVER.md`. Build: `stillsilver.py`. Pictures: `stillsilver_geometry.jpg`.

## What makes it its own
Pale metal that looks poured, with one wave running round the whole body: from the right ribs over the breast to the bead, over the left shoulder, and down the back to the right ribs. The set is lopsided on purpose, its edges are S-curves, and no strap or rivet shows.

## Counts, male / female
| Piece | Triangles | GPU vertices |
|---|---|---|
| head | 2,840 / 2,839 | 2,218 / 2,218 |
| torso | 5,886 / 5,896 | 5,081 / 5,148 |
| hands | 3,604 / 3,602 | 3,079 / 3,183 |
| legs | 5,772 / 5,772 | 5,256 / 5,258 |
| feet | 1,810 / 1,810 | 1,509 / 1,518 |
| **Set** | 19,912 / 19,919 | 17,143 / 17,325 |

## How it is built
- Helmet: smooth round skull. One raised band runs from behind the right cheek over the brow side. The crest is one long wave along the head, low near the brow and highest behind the crown. It climbs from the wearer's left, breaks over toward the right and runs out toward the nape. The band picks it up behind and runs down to the left. Calm rounded face plate, curved eye slit, one soft upright slot a side, one bead at the left temple.
- Chest: breast and belly part along one long ripple, higher on the left. The wave is narrow at the right ribs, full over the breast, passes the bead and runs on over the left shoulder, where the back takes it up. The same wave falls wider and simpler over the back.
- Shoulders: on the left the wave rolls over the cap and breaks the outline, and two plates step out below it. On the right a plain rounded cap with one plate below it, both with a clear S-edge.
- Forearms: one shell with a wrapped seam from the inner elbow to the wrist and one curl. A smooth hand plate over two knuckle ripples.
- Skirt: in front two curved leaves a side part from the center, one over the other, and close over the back sweeps at the side in one curve. Behind, two sweeps a side cross. All lie over blue-gray inner panels. Each side follows its own leg, and the seam lies under the counter-sweep. Outer thigh plates sit under the sweep.
- Knees: one long, narrow drop of metal, its tip leading into the shin, narrower and flatter on the inside. Shin bands taper out without a curl, as ruled in the brief.
- Feet: slim shoe, soft point, two rippled plates.
- The bands (`wave`), curls and bead seats are functions in `stillsilver.py`.
- Behind each armhole a mail panel stays with the chest (`gore` in `../tools/plate.py`), so a raised arm does not open the armor. Its upper front lies deeper, so it does not come through the shirt in casting (second version, 27 December).

## Changes after review round 1
Crest, chest wave, front of the skirt, knees and right shoulder as described above. The belly plate no longer breaks the line above the waistband on the man, and the back shoulder plates no longer show as points in casting at 4.4 s.

## Changes after review round 2
New crest, hip leaves joined to the back sweeps, narrower knees with a gap on the man, and breast and back plates that reach further round the armhole, so the dark opening in casting is narrower.

## Change after review round 3
The crest is stretched along the head; before, it was a round ball from the side. Only the helmet changed.

## Change after the movement check
The hidden seat of the trousers (`seat` in `../tools/plate.py`) now moves with the plates over it, so it no longer shows through them from behind in the run and the crouch. Looked at on both bodies.

## Movement test
`lab_suite.mjs test`, 45 movements and poses on each body, 90 results, repeated on the fourth version.
- Skin in 6 results, 1 point each at the head, 2 to 3 mm.
- Shape change in 74 results: the skirt, which follows the hips at the top and the thigh below.

Looked at on both bodies, with bare skin marked: standing, walk, run, bow, casting at 0.8, 1.2, 2.4 and 4.4 s, two-handed slash, chopping at 0.8 s, overhead, crouch, kneel, high step, lunge, head back. The right shoulder, crest and chest wave are the final ones in all of these; front panels, thigh plates and knees were narrowed afterwards and looked at again standing, walking, running and casting. The third version was looked at standing, in the run, in casting at 0.8, 2.4 and 4.4 s, the two-handed slash and chopping.

## Known faults
- High step, kneel and crouch: the leaves and panels fold up over the raised thigh and cross.
- A small pale corner of the breast plate's edge shows under the arm.
- A thin dark crease in the shirt shows in the open armhole in casting.
- Casting at 4.4 s: thin points of the far shoulder still show behind the back.
- A few pale flecks on the band near the left shoulder.
- A tiny mark stays at the back of the waist where two sweeps overlap.
- Colors are placeholders.
