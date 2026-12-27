# Skirl: geometry

27 December 2026. Third version, untextured, both bodies. New torso after review round 2. Passed the independent review. Not in the game.

Brief: `../briefs/plate/06_SKIRL.md`. Build: `skirl.py`. Pictures: `skirl_geometry.jpg`.

## What makes it its own
Thin horn blades lean back from the crown, shoulders, elbows and shins, as if the wearer stood in a high wind. Ribs fan up the chest and back, the slotted hip plates are cut away steeply in front, and two tails hang apart behind.

## Counts, male / female
| Piece | Triangles | GPU vertices |
|---|---|---|
| head | 2,209 / 2,210 | 1,990 / 1,985 |
| torso | 4,972 / 4,982 | 4,482 / 4,485 |
| hands | 2,772 / 2,770 | 2,701 / 2,748 |
| legs | 5,260 / 5,260 | 5,150 / 5,131 |
| feet | 1,762 / 1,762 | 1,547 / 1,530 |
| **Set** | 16,975 / 16,984 | 15,870 / 15,879 |

## How it is built
- Helmet: narrow skull and a face that runs forward to a sharp keel. Two eye slits drop toward the nose, two slots in each cheek. The crest is one tall blade on the center line, rising to a sharp tip that leans back behind the crown, then running down to the nape.
- Collar: two thin layers, each with a dip in front.
- Chest and back: one long plate each, with no step across the chest. It bends a little at the waist like the shirt beneath it. Three even ribs fan up in front and three longer ones behind, all starting above the bend of the waist. A dark band follows the point of the plate.
- Shoulders: small cap, one light plate beneath, and one long blade that grows out of the cap along its inner edge and runs free outward and back.
- Forearms: long close plate with a blade along the outer back edge that passes the elbow. Tapered hand plate, two knuckle plates.
- Hips: one tall plate a side with four slots, two in front and two behind, and one pointed plate beneath. Narrow pointed cloth in front, two long tails behind.
- Knees: narrow kite. Shins: a tall blade outside, a short one inside, two slim flutes. Shoes: three thin pointed plates.
- `fin`, `rib` and `slot` are functions in `skirl.py`. Behind each armhole sits the panel `gore` from `../tools/plate.py`.

## Decisions
- The slots are dark recesses with a raised lip, not holes. The brief allows holes only if they still show at 7.5 m.
- Horn borders only on the hip plate's front and lower front edge and on the tail tips.
- The small horn pieces at the temples on the sheet are left out: the brief lists crown, shoulders, elbows and shins as the only horn parts.
- The ribs stand up instead of being cut in. They catch the light in the same places.

## Changes after review round 1
Taller, thicker crest with a tip; shoulder blades with a long base in the cap; three wider ribs; a drawn-in waist on the man; breast and back plates that reach further round the armhole, so the dark opening in casting is narrower.

## Changes after review round 2
The free tips of the shoulder blades rise and lean back again. The three ribs start closer together and read as one fan.

## Change after the movement check
The hidden seat of the trousers (`seat` in `../tools/plate.py`) now moves with the plates over it, so it no longer shows through them from behind in the run and the crouch. Looked at on both bodies.

## Movement test
`lab_suite.mjs test`, 45 movements and poses on each body, 90 results, repeated on the third version.
- Skin in 6 results, 1 point each at the head, 2 to 3 mm.
- Shape change in 74 results: mostly very short edges on the thin ribs, which bend with the chest plate, and the hip plates and tails, which follow the hips at the top and the thigh below.

Looked at on both bodies, with bare skin marked: standing, neck front and back, walk, run, bow, casting at 0.8, 2.4 and 4.4 s, two-handed slash, chopping at 0.6 and 0.8 s, mining, block, overhead, crouch, kneel, high step, head down, back and turned, arms back. That was the first version. The second was looked at standing, in the run, bow, mining, chopping, the two-handed slash and casting from 0.8 to 4.4 s.

## Known faults
- High step and kneel: the front cloth and the hip plate fold up over the raised thigh.
- Casting at 1.2 to 1.4 s, on both bodies: the tip of the left shoulder blade passes close to the jaw and shows as a small point between helmet and collar.
- With the arms down, the elbow blade lies close to the hip plate.
- Colors are placeholders.
