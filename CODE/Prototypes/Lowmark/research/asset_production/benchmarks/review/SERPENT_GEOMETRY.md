# Stillwater Serpent: untextured geometry review

26 December 2026. Commit 1d2ac76, both bodies. I rendered the models and formed my view before reading the maker's notes.
This is advice. Collin alone approves art.

**Verdict: Revise. The design is right and nothing needs a rebuild. The hood passes. The other four pieces have required fixes.**

![Evidence](serpent_geometry_review.jpg)

| Piece | Verdict | Why |
|---|---|---|
| Head | Pass | Pointed hood, thick pale rim and the S-shaped sweep all match the sheet |
| Torso | Revise | Front scales hang like a bib, chest panels look padded, armholes are torn at rest |
| Hands | Revise | Ties read as wire, the wrist rim is a loose hoop, the hand guard floats |
| Legs | Revise | Skirt starts as a shelf below the belt, a strap cuts through the back |
| Feet | Revise | Slab sole, hoop at the ankle, broken vamp edge |

## The judgments

| Judgment | Result |
|---|---|
| Silhouette | Hood, shoulders and skirt read. The waist has a hard notch where the skirt starts |
| Proportions | Good on both bodies. The woman's version is fitted, not just scaled |
| Construction | Weakest point: loose hoops, torn armholes, a strap through a panel |
| Material identity | Mantle and hood read as hide. The chest reads as quilted padding |
| Cohesion | Strong. The same wrapped line runs through every piece |
| Front to back | Good. The back is designed, and the pale panel continues round |
| Character art direction | Close to the sheet from behind, less so from the front |
| Texture | Not judged yet |

## Must fix

**Torso**
1. Front mantle scales. They hang straight down as long rounded tongues and cover the upper chest. On the sheet they sweep out from the brooch to the shoulders, broad and leaf-shaped, and leave the chest wrap open. Turn the front ones outward, shorten those beside the brooch and give the tips a soft point. The scale beside the brooch also has a broken rim.
2. Chest panels. They are near-parallel rolls of similar width. Make them broad, flatter and tapering, with one clear overlapping edge each. The large pale one should swell and narrow as on the sheet.
3. Armholes. Jagged black pieces stand out from the armpit at the back while the figure is simply standing, on both bodies and worst on the man. The bow draw opens a black hole in the same place. Give the sleeve and shirt one clean joined edge.

**Hands**

4. Ties on the bracers and boots. They are round tubes standing off the surface. Make them flat woven straps, about 1.5 to 2 cm wide, lying on the hide. This also saves triangles.
5. The pale wrist rim is a hoop that floats around the wrist, with ragged dark bits under it on the woman. Join it to the end of the bracer.
6. The hand guard is a separate patch with a gap above it. Let it come out from under the bracer.

**Legs**

7. The top of the side scales is a flat, wide shelf below the belt. Tuck them under the belt and let them curve out from there.
8. The back left strap goes into the skirt, disappears and comes out again. Lay it on top. The corner of the right side scale beside the belt is also torn.
9. In the run, the side scales cut each other with jagged edges at the front, and the rear panel breaks into dark wedges. Players see this movement most, so it matters more than the crouch.
10. Trousers above the boots have sharp notches in their outline. Make them soft folds.

**Feet**

11. The sole is a flat slab with square corners that sticks out behind the heel. Follow the foot's outline.
12. The ankle rim is a hoop with air around it. Seat it on the boot.
13. The vamp ends in a ragged edge on the side of the shoe, with a loose piece near the sole. Finish that edge. Clearest on the man.

## Optional
- Mantle depth. In gray at 96 px from behind it reads as a smooth cape with a point. It does not read as feathers or leaves, so it does not fail, but the scales are lost. Deeper steps between the rows would help. The pale edges carry it in color.
- Woman's neck shows a strip of skin at the nape with the head fully down. A slightly longer neck layer fixes it.
- Add the ankle strap from the sheet, and a paler under-panel in the skirt.
- Crouch from behind: torn edges and an open gap. The game has no crouch, so this can wait.
- Overhead: scales lift beside the head but stay out of the hood. Acceptable.

## Size
18,816 and 18,646 triangles are above the estimate, which was not a limit. The speed test (`integration/BENCHMARK_TESTS.md`) says Serpent needs no trimming. Do not cut the mantle.

## Method
view.py in gray, color and black from six sides, close views of each area, crouch and overhead poses, and 16 moments per body in the movement lab.
I looked at stills, not at every frame.
