# Riverwarden linen: geometry

27 December 2026. Fourth version, passed review round 4, untextured, both bodies. Not in the game.

Brief: `../briefs/mage/03_RIVERWARDEN_LINEN.md`. Build: `riverwarden.py`. Pictures: `riverwarden_geometry.jpg`.

## What makes it its own
Thin linen in crossing layers: every hem runs in a slanting wave and turns over in folds, and a green plaited sash ties it at the waist.

## Counts, male / female
| Piece | Triangles | GPU vertices |
|---|---|---|
| head | 1,108 / 1,108 | 694 / 694 |
| torso | 6,366 / 6,376 | 4,322 / 4,346 |
| hands | 2,768 / 2,768 | 2,261 / 2,268 |
| legs | 7,944 / 7,974 | 5,659 / 5,682 |
| feet | 2,622 / 2,622 | 2,042 / 2,038 |
| **Set** | 20,808 / 20,848 | 14,978 / 15,028 |

## How it is built
- Skirt: a dark under-robe to the ankle, a left layer, a right layer that crosses in front and behind, and a short swag on the right hip. The folds at the hems really turn over, so the inside shows.
- Cape: a lower layer and a short yoke that cross the other way, held by a drop of Riverglass.
- Sleeves: narrow above with one lapped layer, then open into a long drop at the back.
- Thin pale lines on the hems are geometry.

## Sleeve and cape
In every caped set so far the sleeve came through the back of the cape in casting at 4.4 s. Here the top of the sleeve and the armhole take the weights of the cape itself and pass over to the arm below its hem. The fault is gone on both bodies. The other caped sets can get the same change when they are opened again.

## Changed after the first review
- Under-robe: it widens toward the feet and ends in a waving hem, and the cloth at the sides follows the closing legs less, so it stays the widest part when standing.
- Chest: two fronts that share one slanting edge, with long folds from each shoulder into the sash. The torn-looking flaps are gone.
- Hems: four turned folds on the left layer and six on the right, each hanging lower than the cloth beside it, with long folds up toward the sash.
- Sleeves: the drops taper to a point, and their ends follow the forearm less, so they lag a little.
- The seam round the upper arm slants.

## Changed after the second review
- Sash: the chest cloth ends higher, so it no longer comes through the band. The sash tail folds outward only.
- Run: the cloth in front passes from leg to leg at an even rate, so the front boot stays under the robe.
- Casting: the inner side of the turned layers bends exactly like the outer side (`paired` in `tools/plate.py`), so thin cloth no longer comes through itself.
- The under-robe is pressed back on the right side and left open there, where the right layer hides it.

## Changed after the third review
- The folds of the right layer overhang only close to the hem, so they no longer open into slits higher up.
- The inner side of the swag and the right layer is kept only in the lowest fifth, where it can be seen.
- The under-robe lies deeper behind the right layer, and its opening reaches a little lower.

## Movement test
`lab_suite.mjs test`, 45 movements and poses on each body, 90 results.
- Skin: at the head in 3 results, 5 to 6 mm. At the hands, in 56 results: the lab shows the bare fingers. In 50 the hand crosses the edge of the wraps, 3 to 20 mm; in 6 a finger or the thumb goes through cloth, 9 to 35 mm.
- Stretched in 2 results: 3 edges of the sash in the crouch and in the high step.

Looked at on both bodies, without cast shadow: standing, walk, run, casting at 2.4, 2.6, 2.8 and 3.4 s, two-handed slash at 0.6 s, falling, crouch, kneel, lunge, high step. Bow, chopping, casting at 4.4 s and arms overhead were looked at on earlier builds of this set.

## Known faults
- Run: the trailing boot and shin come out from under the robe behind.
- High step, woman: the front of the sash opens at its lower edge.
- Casting at 2.4 s: the wraps of the left hand touch the sash.
- Casting at 2.6 to 3.4 s, woman: two short, thin dark marks between the folds of the right layer.
- Run at 0.5 s from behind, and crouch: a few thin dark marks remain at the lowest part of the right hem.
- Run at 0.2 s: a small stepped edge where the right layer folds over beside the sash tail.
- Standing, man: a narrow dark gap at the slanting chest edge just above the sash.
- For whoever paints it: near the right hem, give the inner side of the front layer and the under-robe behind it nearly the tone of the front layer, so the thin marks do not show.
- Colors are placeholders.

## Raised arms
- 27 December: with a raised arm the hidden shirt tore and its pieces came through the side of the tunic. A panel (`gore` in `../tools/plate.py`) now stays with the chest behind each armhole, and the shirt is gone where another layer hides it. Looked at on both bodies with bare skin marked: casting 0.8, 1.2 and 2.4 s, chop 0.8 s, bow 1 s, run 0.2 s, standing. No skin beyond face and hands. The panel shows as a slightly darker area under the raised arm, in the same cloth.
- Movement test repeated on the second version: skin in 61 of 90 results. The hands and head are as before; new are points of the right upper arm behind the armhole, up to 35 mm in casting. Looked at in casting and mining: covered by the cape and sleeve, apart from a speck behind the arm in mining. In the artificial overhead pose one small patch of skin shows at the right armpit on the man.
