# Skirl: geometry

27 December 2026. First version, untextured, both bodies. Not reviewed yet. Not in the game.

Brief: `../briefs/plate/06_SKIRL.md`. Build: `skirl.py`. Pictures: `skirl_geometry.jpg`.

## What makes it its own
Thin horn blades lean back from the crown, shoulders, elbows and shins, as if the wearer stood in a high wind. Narrow flutes fan up the chest and back, the slotted hip plates are cut away steeply in front, and two tails hang apart behind.

## Counts, male / female
| Piece | Triangles | GPU vertices |
|---|---|---|
| head | 2,209 / 2,210 | 1,976 / 1,971 |
| torso | 5,060 / 5,074 | 4,600 / 4,603 |
| hands | 2,772 / 2,770 | 2,701 / 2,748 |
| legs | 5,260 / 5,260 | 5,150 / 5,131 |
| feet | 1,762 / 1,762 | 1,547 / 1,530 |
| **Set** | 17,063 / 17,076 | 15,974 / 15,983 |

## How it is built
- Helmet: narrow skull and a face that runs forward to a sharp keel. Two eye slits drop toward the nose, two slots in each cheek. The crest is one tall blade on the center line, highest just behind the crown, running down to the nape.
- Collar: two thin layers, each with a dip in front.
- Chest and back: one long plate each, with no step across the chest. It bends a little at the waist like the shirt beneath it. Three ribs fan up in front, five behind around a narrow spine. A dark band follows the point of the plate.
- Shoulders: small cap, one light plate beneath, and one long blade from the cap's front inner side, rising outward and back.
- Forearms: long close plate with a blade along the outer back edge that passes the elbow. Tapered hand plate, two knuckle plates.
- Hips: one tall plate a side with four slots, two in front and two behind, and one pointed plate beneath. Narrow pointed cloth in front, two long tails behind.
- Knees: narrow kite. Shins: a tall blade outside, a short one inside, two slim flutes. Shoes: three thin pointed plates.
- `fin`, `rib` and `slot` are functions in `skirl.py`. Behind each armhole sits the panel `gore` from `../tools/plate.py`.

## Decisions
- The slots are dark recesses with a raised lip, not holes. The brief allows holes only if they still show at 7.5 m.
- Horn borders only on the hip plate's front and lower front edge and on the tail tips.
- The small horn pieces at the temples on the sheet are left out: the brief lists crown, shoulders, elbows and shins as the only horn parts.
- The ribs stand up instead of being cut in. They catch the light in the same places.

## Movement test
`lab_suite.mjs test`, 45 movements and poses on each body, 90 results.
- Skin in 6 results, 1 point each at the head, 2 to 3 mm.
- Shape change in 74 results, up to 29 edges: mostly very short edges on the thin ribs, which bend with the chest plate, and the hip plates and tails, which follow the hips at the top and the thigh below.

Looked at on both bodies, with bare skin marked: standing, neck front and back, walk, run, bow, casting at 0.8, 2.4 and 4.4 s, two-handed slash, chopping at 0.6 and 0.8 s, mining, block, overhead, crouch, kneel, high step, head down, back and turned, arms back. The shoulder blades stay clear of the helmet in all of them.

## Known faults
- High step and kneel: the front cloth and the hip plate fold up over the raised thigh.
- With the arms down, the elbow blade lies close to the hip plate.
- Colors are placeholders.
