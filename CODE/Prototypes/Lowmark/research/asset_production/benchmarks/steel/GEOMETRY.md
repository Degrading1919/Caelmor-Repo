# Steel benchmark: untextured geometry

26 December 2026. Ready for the independent geometry review. Not approved, and not in the game.
Built by [steel.py](steel.py) with [plate.py](../tools/plate.py). Models: `../glb/steel_<head|torso|hands|legs|feet>_<male|female>.glb`.
Pictures: [grey views and black outlines](steel_geometry.jpg), [both rear plate lengths in hard poses](steel_rear_plate_lengths.jpg)
(top half full length, bottom half 8 cm shorter; made before the last clearance changes at the hips).

| Piece | Triangles, male / female | GPU vertices | Where they went |
|---|---|---|---|
| head | 1,944 / 1,944 | 1,867 / 1,860 | Separate brow, face plate, cheeks, neck guard and mail drape |
| torso | 3,568 / 3,592 | 3,445 / 3,467 | Three domed shoulder plates a side with closed undersides, two-tier collar, V plates front and back |
| hands | 1,780 / 1,778 | 1,532 / 1,556 | One long shaped forearm plate, closed inside, and a hand plate that wraps the outer edge |
| legs | 4,550 / 4,550 | 4,909 / 4,875 | Three plate rows a side, full rear, bordered navy panels, pyramid knees, shin and calf plates |
| feet | 2,012 / 1,970 | 2,016 / 2,018 | Three overlapping foot plates, heel cup, ankle collar, sole that follows the plates |
| Whole set | 13,854 / 13,834 | 13,769 / 13,776 | Prototype Steel: 5,743 / 5,679 triangles |

One mesh and one material per piece. The colors are placeholders for the painted textures.

## Choices
- **Rear center plate: full length.** It stays clear of the legs standing, crouched, kneeling and bent over, and it is the strongest shape on the back.
- Edges follow the three grades in the brief. Rims widen toward a point and fade at the ends.
- Every metal plate moves with one bone. The mail flap behind the rear plate is the only skirt part shared between hip and thigh.
- The waist plate runs 2 cm lower than the brief, under the belt, so no gap opens when the body bends.
- Face plate and front collar were shortened so the chin clears the collar more often.

## Motion test
The character thread's test (`lab_suite.mjs test`), 44 movements and poses on each body, final build: no metal plate stretches.
Skin is found in six of the 88 runs, 1 to 3 points each. Close-ups of the worst one (casting, 20 mm at the neck) show no visible skin.

## Known faults
- **Deep crouch, both bodies: the front of the waist plate swings down through the belt and hides it, leaving part of the buckle in view.**
  Found after handoff. The extra 2 cm below the belt line probably makes it worse; a version without it has not been tested. To be fixed with the review's changes.
- Arm pulled right across the chest (casting, some swings): the mail sleeve bulges through the chest plate.
- Side hip plates still cut the rear plate by up to about 30 mm at the extremes of 6 to 10 movements, down from almost all of them.
- Female, deep crouch: small dark slits in the rear hip plate under the belt.
- Overhead: the lower two shoulder plates flip up beside the helmet.
- Head bent fully down: the chin still meets the collar.
- Small gap between shoulder cap and collar on the male, visible as a light spot in the front outline.
- The hammer and shield carry poses cut the armor. That is a pose fault, also present on the prototype.
- Beards come through the closed face plate. Hiding them is Collin's decision.
