# Dawnmetal: geometry

27 December 2026. Third version, after review round 2: the mail now ends hidden under the front plate. Untextured, both bodies. Passed the independent review and the movement check. Not in the game.

Brief: `../briefs/plate/11_DAWNMETAL.md`. Build: `dawnmetal.py`. Pictures: `dawnmetal_geometry.jpg`.

## What makes it its own
The least detail of all sets. Few, long, slender plates without rim, rivet, strap or buckle, and one pale line that forks at the collarbones and runs down the whole body: crown, chest, front plate, knees, shins, shoes and spine.

## Counts, male / female
| Piece | Triangles | GPU vertices |
|---|---|---|
| head | 1,795 / 1,793 | 1,312 / 1,306 |
| torso | 4,224 / 4,210 | 3,097 / 3,083 |
| hands | 2,028 / 2,026 | 1,581 / 1,622 |
| legs | 4,444 / 4,444 | 3,372 / 3,385 |
| feet | 1,366 / 1,398 | 1,028 / 1,040 |
| **Set** | 13,857 / 13,871 | 10,390 / 10,436 |

## How it is built
- `ray`: the line of light, a slim band 6 mm wide laid along any path on a surface. It is its own part, so paint can treat it alone.
- Edges: only a soft chamfer (`E`), no borders anywhere.
- Chest and back: one plate each from collar to waist. The bend from `Spine1` to `Spine2` is spread over its lower 27 cm, so the line stays straight in the walk. Fullest at chest height, hollow toward the waist, a soft center ridge under the line.
- Skirt: one long leaf on each hip, its front edge one falling curve; the two meet at the spine line. Behind them one smooth tail plate, in front one long oval that hangs from the hips and shares both thighs.
- Knees are plain ovals with the line through them; shins are one form with a soft fork at the top.
- Shoe: one smooth plate from the instep to the tip, without a seam, about 10% slimmer than the foot.
- Helmet: one arc from brow to nape, with a Y opening.

## Decisions, following the brief
- Belt, straps and buckle of the sheet are gone; a slim ivory band closes the waist.
- The stacked hip rows, faceted knees and chest step of the sheet are gone, because they belong to Steel.
- A strip of mail hangs in the front gap, so the legs do not show bare to the hip.
- No line on hands or shoulders.

## Movement test
`lab_suite.mjs test`, 45 movements and poses on each body, 90 results.
- Skin in 6 results, all 2 to 3 mm at the head, hidden under the helmet.
- Shape change in 74 results: the skirt, which follows the hips at the top and the thighs below.

Looked at on both bodies, with bare skin marked: standing, walk, run at 0.1, 0.2, 0.5 and 0.6 s from the front, casting at 0.8, 1.2, 2.4 and 4.4 s, chopping at 0.7, 0.8 and 1.2 s, bow, two-handed slash at 0.6 s, kneel, crouch from behind, overhead. No bare skin was visible in the last pictures.

## Known faults
- Kneel: the front oval folds over the raised thigh.
- Overhead: on the woman the shoulder caps pass through the back plate.
- Casting at 4.4 s: a small dark nick at the top of the armhole behind, on the woman.
- Colors are placeholders.
