# Stillwater Serpent benchmark: untextured geometry

26 December 2026. First version for independent review. Not approved, and not in the game.
Built by [serpent.py](serpent.py) with [hide.py](../tools/hide.py). Models: `../glb/stillwaterserpent_<head|torso|hands|legs|feet>_<male|female>.glb`.
Picture: [both bodies and black outlines](serpent_geometry.jpg). Brief: [02_STILLWATER_SERPENT.md](../briefs/02_STILLWATER_SERPENT.md).

| Piece | Triangles, male / female | GPU vertices | Where they went |
|---|---|---|---|
| head | 944 / 944 | 656 / 656 | Pointed hood with a rolled pale edge, a dark lining and a wrapped seam at the back |
| torso | 6,906 / 6,738 | 6,276 / 6,251 | Two rows of separate scales over a soft under-mantle, neck folds, wrapped vest, shirt and sleeves |
| hands | 3,776 / 3,774 | 3,045 / 3,187 | Wrapped bracer with crossed cords, scale layers, glove and hand guard |
| legs | 4,036 / 4,036 | 3,517 / 3,509 | Belt and buckle, wrapped skirt, side scale tiers, hanging straps, trousers with a finished cuff |
| feet | 3,154 / 3,154 | 2,408 / 2,416 | Leather shoe with toe and vamp, sole, wrapped shaft with cord and pale edges |
| Whole set | 18,816 / 18,646 | 15,902 / 16,019 | |

One mesh and one material per piece. The colors are placeholders for the painted textures.

## Over the brief's estimates
The brief estimated 10,500 to 14,100 triangles for the set. Torso, hands and feet are above their ranges, legs just above, head at the low end.
- Torso: each mantle scale is its own closed shape with a rounded edge, so the mantle reads as scales from behind. The under-mantle needs enough columns to follow the shoulders.
- Hands: the crossed cords and scale layers are modeled. This is the first place to save triangles.
- Feet: the shoe, sole, wrapped shaft, cord and two rims are separate shapes.

The set is also above the 16,000 triangles that `integration/BENCHMARK_TESTS.md` calls fine. Its speed has not been measured.

## Choices
- Hide, not plate: rounded edges and no center ridges. Edges follow the brief's three grades.
- Mantle scales each follow one bone. The under-mantle, shirt and vest are soft and follow the chest more than the arms, which stopped them tearing when an arm swings forward.
- The shirt is drawn in under the mantle so it stays below the scales.
- The rear skirt scale is shaped to stay under its cover when standing and walking.
- The cord just above the ankle was removed: it ran into the pale boot edge.

## Motion test
`lab_suite.mjs test`, 44 movements and poses on each body, run on this version: nothing stretches in any of the 88 runs.
Skin is found in 11 runs, all at the neck against the shirt collar: 2 to 7 mm in ten and 12 mm with the head turned 60 degrees.
Close-ups of the run, two-handed thrust and head turn show no skin breaking through; the other eight were not looked at for this.

Looked at on both bodies, not on every build: standing, run, walk, bow draw, casting, chop, crossbow, two-handed swing, fall, overhead, kneel, crouch, bend, head turned and head back.
Each piece was also looked at worn alone. The boots were not looked at alone again after their last change.

## Known faults
- Skirt parts cross each other, the hips and the trousers in up to 25 movements, by up to 35 mm. In the crouch from behind, scale edges cut raggedly into the side scales.
- Mantle: chest scales and shoulder scales cross in 11 to 16 movements, by up to 34 mm. In some moments a scale edge looks cut.
- The sleeve crosses the shirt in 27 to 29 movements. Both are black; a jagged line shows at the armhole in some poses, such as the crossbow and the bend.
- Run, from behind: the rear skirt scale is partly hidden by the cloth over it at 0.88 s.
- Overhead: the shoulder scales flip up beside the head.
- Shoe: small notches where the toe meets the sole, and an uneven edge where the vamp lies over the toe (clearest on the man). Close-up only.
- The gap between the skirt panels shows dark trousers.
- Not checked: the mantle at 96 px, and bow draw close-ups of the left hand.
