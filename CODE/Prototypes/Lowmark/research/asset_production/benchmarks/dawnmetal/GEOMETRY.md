# Dawnmetal: geometry

27 December 2026. First version, untextured, both bodies. Not reviewed yet. Not in the game.

Brief: `../briefs/plate/11_DAWNMETAL.md`. Build: `dawnmetal.py`. Pictures: `dawnmetal_geometry.jpg`.

## What makes it its own
The least detail of all sets. Few, long, slender plates without rim, rivet, strap or buckle, and one pale line that forks at the collarbones and runs down the whole body: crown, chest, front plate, knees, shins, shoes and spine.

## Counts, male / female
| Piece | Triangles | GPU vertices |
|---|---|---|
| head | 1,600 / 1,600 | 1,204 / 1,200 |
| torso | 4,208 / 4,206 | 3,095 / 3,086 |
| hands | 2,028 / 2,026 | 1,581 / 1,622 |
| legs | 4,376 / 4,376 | 3,329 / 3,343 |
| feet | 1,634 / 1,634 | 1,292 / 1,293 |
| **Set** | 13,846 / 13,842 | 10,501 / 10,544 |

## How it is built
- `ray`: the line of light, a slim band 6 mm wide laid along any path on a surface. It is its own part, so paint can treat it alone.
- Edges: only a soft chamfer (`E`), no borders anywhere.
- Chest and back: one plate each from collar to waist, bending from `Spine1` to `Spine2`. Soft ridges run under the line and its fork, so the light breaks there.
- Skirt: one long leaf on each hip, its front edge one falling curve; the two meet at the spine line. Behind them one smooth tail plate, in front one oval that hangs from the hips and shares both thighs.
- Knees are plain ovals with the line through them; shins are one form with a soft fork at the top.
- Helmet: one arc from brow to nape, with a Y opening.

## Decisions, following the brief
- Belt, straps and buckle of the sheet are gone; a slim ivory band closes the waist.
- The stacked hip rows, faceted knees and chest step of the sheet are gone, because they belong to Steel.
- A strip of mail hangs in the front gap, so the legs do not show bare to the hip.
- No line on hands or shoulders.

## Movement test
`lab_suite.mjs test`, 45 movements and poses on each body, 90 results.
- Skin in SKIN results: 6 of 90, all 2 to 3 mm at the head, hidden under the helmet.
- Shape change in SHAPE results: the skirt, which follows the hips at the top and the thighs below.

Looked at on both bodies, with bare skin marked: standing, walk, run at 0.1, 0.2, 0.5 and 0.6 s from the front, casting at 0.8, 1.2, 2.4 and 4.4 s, chopping at 0.7, 0.8 and 1.2 s, bow, two-handed slash at 0.6 s, kneel, crouch from behind, overhead. No bare skin was visible in the last pictures.

## Known faults
- Kneel: the front oval folds over the raised thigh.
- Colors are placeholders.
