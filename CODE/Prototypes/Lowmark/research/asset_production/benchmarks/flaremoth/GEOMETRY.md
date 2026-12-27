# Flaremoth silk: geometry

27 December 2026. Passed the independent review in round 3, untextured, both bodies. The slimmer legs and wider skirt passed the movement check at b803464c; the hem was widened after that and passed the independent review and the movement check at b6d5a9f0. Not in the game.

Brief: `../briefs/mage/07_FLAREMOTH_SILK.md`. Build: `flaremoth.py`. Pictures: `flaremoth_geometry.jpg`.

## What makes it its own
Thin red-gold layers that hang like broken glass over black. Nothing is the same on both sides.

## Counts, male / female
| Piece | Triangles | GPU vertices |
|---|---|---|
| head | 1,299 / 1,296 | 850 / 856 |
| torso | 5,376 / 5,322 | 4,052 / 4,064 |
| hands | 2,528 / 2,528 | 2,068 / 2,071 |
| legs | 4,720 / 4,752 | 3,598 / 3,670 |
| feet | 3,182 / 3,182 | 2,578 / 2,579 |
| **Set** | 17,105 / 17,080 | 13,146 / 13,240 |

## How it is built
- Skirt: one stepped shell (`../tools/shell.py`), each place belongs to its topmost layer only. Four outer layers and a narrow ribbon over a black under-robe with a broken hem. Short at the left front, long at the right and behind, with one great point behind the right leg.
- Every layer runs in long slants to one main point, with one or two minor breaks. A ridge runs from each low point up to the waist, so a layer hangs in flat facets. No modeled gold: the bright edge is paint.
- Cape: two layers in one shell, longest behind on the right. The ends cross at the left front. A loose cowl in two folds over it.
- One amber glass drop, six-sided, 9 cm, in a loop of charred wire. It hangs on a short dark strap that comes out from under the cowl, and leans against the chest.
- Body: fitted black, one red strip that crosses to the left shoulder. Thin silk wound round the waist, no knot.
- Sleeves: three thin layers that open at the elbow, each with one long point behind it. Dark wrappings; the fingers are bare on purpose.
- Hood: slim. One layer grows out of it behind and stands free only toward its point on the right.
- Trousers under the skirt have its colors, so a raised thigh that presses against the cloth reads as cloth.

## Movement test
`lab_suite.mjs test`, 45 movements and poses on each body, 90 results. Skin in 59: 57 are the bare hands and fingers against the wrappings, 2 are at the head. The test names only the deepest spot of each movement; in the pictures no leg skin shows either.

Looked at on both bodies: standing from four sides, run at 0.2 and 0.5 s from the front and side, casting at 1.2 and 2.4 s, chop at 0.8 s, kneel, head bowed.

## Changed after the first review
- The gold cords are gone and the layers lie 4 to 6 mm apart instead of 8 to 9, so the cloth reads thinner.
- Cape and sleeves: long slants to one main point instead of rows of even teeth.
- Hood layer, glass drop on its strap, and looser sleeves as described above.
- Left shoulder from behind in casting: coat and shirt lie deeper under the cape and no longer break through.
- Beside the hanging hands the skirt is narrower and its layers lie closer together, so bare hands no longer sink into it.
- The inside of the cloth is lighter, so a fold over the raised thigh stands out less.

## Changed after the second review
- The three sleeve layers are one stepped shell, like the skirt and the cape. The holes and the dark spikes in casting are gone.

## Changed after the movement check
- The red patches on the black panel were the trousers, which were dark red on both legs. The left leg is black now, like the skirt over it.
- Color alone did not hide them. The trouser legs are 13 to 19 mm slimmer under the skirt, and the skirt has 2 to 3 cm more room in front of the thighs and a rounder corner. The side view is a little fuller for it. The new room goes on down to the hem (3 to 4 cm more at the front), and the front follows the shins less, so it falls outward when standing and does not draw in.
- The trousers cannot go much further in: the game takes the skin away only where cloth lies close over it.

## Known faults
- Run at 0.5 s from the side: over the raised thigh the edges break off along an uneven line.
- Chop at 0.8 s: the sleeve layers and cape points crowd at the raised arm.
- The free edge of the outer layers is thicker than the brief's 2 mm.
- The long rear point ends at 0.125 instead of 0.09, as the brief's note on the run suggests.
- Colors are placeholders.
