# Skirl: geometry

29 December 2026. **Fourth version: refined fins** after Collin's review ("Preserve its successful foundation"). Untextured, both bodies. Waiting for the focused review. Not in the game. The earlier version is in the history at 657208ed.

Brief: `../briefs/plate/06_SKIRL.md`. Build: `skirl.py`. Pictures: `skirl_geometry.jpg`.

## What makes it its own
One tall horn crest stands over a slim, windswept outline. Lower horn blades lie along the shoulders, elbows and shins and sweep back. Ribs fan up the chest and back, the slotted hip plates are cut away steeply in front, and two tails hang apart behind.

## Counts, male / female
| Piece | Triangles |
|---|---|
| head | 2,209 / 2,210 |
| torso | 4,996 / 5,006 |
| hands | 2,844 / 2,842 |
| legs | 5,076 / 5,076 |
| feet | 1,762 / 1,762 |
| **Set** | 16,887 / 16,896 |

## How it is built
- Helmet: narrow skull and a face that runs forward to a sharp keel. Two eye slits drop toward the nose, two slots in each cheek. The crest is one tall blade on the center line, rising to a sharp tip that leans back behind the crown, then running down to the nape.
- Collar: two thin layers, each with a dip in front.
- Chest and back: one long plate each, with no step across the chest. It bends a little at the waist like the shirt beneath it. Three even ribs fan up in front and three longer ones behind, all starting above the bend of the waist. A dark band follows the point of the plate.
- Shoulders: small cap, one light plate beneath, and one broad blade seated along the top of the cap from front to back. It rises about 4 cm at most and runs on 5 cm behind the cap.
- Forearms: long close plate with a blade along the outer back edge that just passes the elbow. Tapered hand plate, two knuckle plates.
- Hips: one tall plate a side with four slots, two in front and two behind, and one pointed plate beneath. Narrow pointed cloth in front, two long tails behind.
- Knees: narrow kite. Shins: one low blade outside, two slim flutes. Shoes: three thin pointed plates.
- Every fin except the crest ends round, 6 to 7 mm in radius (`blunt`).
- `fin`, `rib` and `slot` are functions in `skirl.py`. Behind each armhole sits the panel `gore` from `../tools/plate.py`.

## Decisions
- The slots are dark recesses with a raised lip, not holes. The brief allows holes only if they still show at 7.5 m.
- Horn borders only on the hip plate's front and lower front edge and on the tail tips.
- The small horn pieces at the temples on the sheet are left out: the brief lists crown, shoulders, elbows and shins as the only horn parts.
- The ribs stand up instead of being cut in. They catch the light in the same places.

## Changes after Collin's review, 29 December
Shoulder blades no longer stand up beside the head. Elbow blades shorter, inner shin blades removed, outer ones half as proud, round ends. The crest is unchanged apart from a slightly fuller rear edge.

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

Fourth version looked at on both bodies: standing, walk, run, casting at 2.8 and 3.2 s, chopping, bow, being hit. Not looked at: kneeling and overhead strikes. The shape-change figures are from the third version.

## Known faults
- High step and kneel: the front cloth and the hip plate fold up over the raised thigh.
- Casting: the left shoulder blade stands up beside the helmet as the arm goes back. It does not touch it at 2.8 and 3.2 s.
- With the arms down, the elbow blade lies close to the hip plate.
- Colors are placeholders.
