# Steel benchmark: untextured geometry

27 December 2026. Seventh version: Collin's corrections of 27 December and the reviewer's second round (`../review/CORRECTIONS.md`). Passed the independent review and the movement check. Paint is separate. Not in the game.
Built by [steel.py](steel.py) with [plate.py](../tools/plate.py). Models: `../glb/steel_<head|torso|hands|legs|feet>_<male|female>.glb`.
Pictures: [grey views and black outlines](steel_geometry.jpg), [both rear plate lengths in hard poses](steel_rear_plate_lengths.jpg)
(top half full length, bottom half 8 cm shorter; made before the last clearance changes at the hips).

| Piece | Triangles, male / female | GPU vertices | Where they went |
|---|---|---|---|
| head | 2,144 / 2,144 | 2,028 / 2,008 | Round dome, brow, ridged face plate with cheek planes, neck guard and mail drape |
| torso | 4,220 / 4,216 | 4,008 / 4,048 | Three domed shoulder plates a side with closed undersides, two-tier collar, V plates, shaped waist with side panels |
| hands | 4,196 / 4,194 | 3,971 / 4,007 | One long shaped forearm plate, a wide hand plate, a knuckle plate, three finger plates and two thumb plates a hand |
| legs | 4,450 / 4,450 | 4,813 / 4,775 | Three plate rows a side, full rear, bordered navy panels, knee shields, shin and calf plates |
| feet | 3,658 / 3,658 | 3,699 / 3,673 | A closed mail shoe with a toe plate, three instep bands, a deep heel plate and two stacked ankle bands |
| Whole set | 18,668 / 18,662 | 18,519 / 18,511 | Prototype Steel: 5,743 / 5,679 triangles |

One mesh and one material per piece. The colors are placeholders for the painted textures.

## Collin's corrections, 27 December
- **Gauntlets.** New finger plates (three rows, one for each finger joint) and two thumb plates. Each lies on one bone and slides under the row before it, so the closed fist reads as steel. The glove is drawn in behind them.
- **Ankles and feet.** Two stacked ankle bands with a raised point in front, three narrow bands up the instep instead of two wide plates, a deeper heel plate, and a longer, flatter foot that is narrower toward the toe. The boot hides the foot, so it may be slimmer than the body's own broad foot.
- **Woman's plates.** The visor is 1 to 2 cm shorter at the lower edge, so it no longer sinks into the chest plate in the run. The waist plate now follows the middle of the spine, which narrows the bare navy band behind in the run.
  The chest plate's arm opening is smaller, so less mail shows when an arm crosses the chest. The mail in front between the panels moves as one sheet; before, it split in two in the idle and the walk.
- **Both bodies** share the waist, arm opening, front mail and navy band changes. The front of the waist plate no longer pokes through the band in the walk.
- Test: 44 movements on each body, nothing stretches. Skin in seven runs, 1 to 3 points: 2 to 3 mm at the neck, 20 mm in casting. That is the same six as before plus the corrected casting copy, which was added since.
- Still open: in the crouch, which the game does not have, the knee and hip plates stand off.

### Second round
| Point | Change |
|---|---|
| Ankle | The heel plate goes up under the ankle bands, the lower band drops to a point over each ankle bone, and the mail no longer shows between heel and instep |
| Fingers | The finger plates end at four different lengths. The divisions stay at quarters of the width |
| Back in the run | The backplate reaches 2 cm lower. Below the navy band, a new steel plate slides out of the waist with it, so the opening is a navy band over steel |
| Hip plates in casting | The gray patch was the second hip row coming through the first. The second row now takes 38 percent of its turn from the hips and 62 percent from the thigh |
| Belt in casting | The waist plate tucks in further, so it no longer cuts the belt's top edge. The belt's lower edge still meets the first hip row in a slightly uneven line |
| Speck by the man's left armhole | The navy band is drawn in there |
| Chest in casting | Not solved, see Known faults |

- The second hip row is the one plate that follows two bones, so it gets shorter when the thigh lifts: by the test's measure up to 21 percent in the run and up to 38 percent in the stress poses. It is flagged in 36 of 90 results for this reason. On one bone it cut through the first row in the same moments. No other plate changes size.
- Test on this version: skin in the same seven runs, 1 to 3 points. Hip rows no longer appear in the list of crossings.

## Choices
- **Rear center plate: full length.** It stays clear of the legs standing, crouched, kneeling and bent over, and it is the strongest shape on the back.
- Edges follow the three grades in the brief. Rims widen toward a point and fade at the ends.
- Every metal plate moves with one bone, except the second hip row (see above). The mail flap behind the rear plate is the only skirt part shared between hip and thigh.
- The waist plate, buckle and front of the belt lean together. The back of the belt stays on the hips.
- The first hip row and the rear plate flare at the hem, so the lower rows swing under them.
- The bottom of the tail plate stands further out again. Set closer, the thigh came through it when a leg swung back.
- The mail behind the plates is drawn in, and mail that can never be seen under the chest plate is removed.
- The mail shoe follows the foot up to the top of the heel plate and only then blends into the shin. Mail always hidden by a boot plate is removed.
- The helmet's mail widens at the neck and ends under the neck guard at the back, with a finished edge.
- All three shoulder plates follow the upper arm. `integration/BENCHMARK_LIMITS.md` puts the top plate on the shoulder bone, but then the second plate cut through
  the cap whenever the arm swung forward (casting, bow, hit). Sharing the turn between the plates bent them. Checked by eye in casting, bow, run, walk, hit, swings, chop, mining and overhead.
- The extra triangles since the first version went into the closed boots, knuckles, waist and helmet.

- The navy band on the back runs down inside the waist plate, and the plate's top edge turns in. When the chest leans forward in the run, the band slides out instead of tearing open.
- The back plate stands up to 1 cm further out toward its arm edge, so the mail no longer breaks over that edge in the run.

## Motion test
Run again on the fifth torso, before a last change of a few millimetres to the hidden lower edge of the band: 88 runs, nothing stretches, and skin in the same number of runs (six) as before.
The run, walk, bend, chop, cast, twist and two-handed swing were looked at from behind; the last change was looked at in the run and the bend. The results below are from the fourth version.

The character thread's test (`lab_suite.mjs test`), 44 movements and poses on each body, run again on this version: no metal plate stretches in any of the 88 runs.
Skin is found in six runs, 1 to 3 points each: 2 to 3 mm at the neck in five, 20 mm in the casting pose. The casting close-up shows no visible skin; the 2 to 3 mm ones were not looked at.

Crossings counted by the test, first version of these changes against this build:
- Left hip rows through the first row: from 19 movements to 4 on the male, 3 to 2 on the female.
- Right hip rows through the first row: from 18 movements to 15 on the male, and no longer in the female list. Close-ups of the sword swing show the rows staying in order, with thin edges still meeting.
- Right hip rows or thigh parts through the rear plates: from 7 movements to 4 on the male, 6 to 3 on the female.

Each body piece was also looked at worn alone on the bare body, both bodies: no torn edges, no open slots and no skin inside a boot. The helmet worn alone was checked for this version, standing, walking, running, drawing a bow and turning the head: no skin breaks through the mail.

## Raised arms
- 27 December: a panel behind each armhole now stays with the chest, and the shirt's own side there is gone. Before, chopping opened a hole into the armor. Looked at on both bodies at 0.6 to 0.9 s of the chop and standing; suite run again, no new skin or stretch in the chest.
- Second version, same day: in casting (0.8 to 2.4 s) the first panel came through the shirt on the man as a dark patch. Its upper front now lies deeper, so it stays behind the shirt when the arm comes forward and still closes the opening when the arm goes up. Looked at on both bodies with bare skin marked: casting 0.8, 1.2 and 2.4 s, chop 0.8 s, bow 1 s, run 0.2 s, standing. No skin and no patch. A thin dark crease in the shirt near the front edge is older than the panel and stays.
- Movement test repeated on the second version: skin in 7 of 90 results, 20 mm at most, at the head: as before.

## Known faults
- Arm pulled right across the chest (casting, about 2.4 to 3 s): a dark patch of mail shows on the chest. The shoulder plates ride on the upper arm and turn away with it,
  which uncovers the armhole; the mail in it is the front of the shoulder. The movement thread tried other arm positions in the clip and the patch stayed.
  Tried twice here with a much smaller armhole (its edge moved from 60 to 71 and then 80 degrees round the chest): the patch kept nearly the same size, because the mail then came through the added steel.
  The top shoulder plate on the shoulder bone was tried in an earlier version and let the second plate cut through it. Left as it is, for Collin to judge. Small pale slivers of plate edge show at its lower corner.
- Deep crouch: small dark slits remain at the back of the belt, clearest on the female and seen from the side. On the male, the buckle tilts.
- Casting, leg swung back: the thigh still touches the rear plates, up to 35 mm by the test's measure.
- The waist plate can cross the chest plate by about 25 mm in 10 movements when the body leans.
- Overhead: the lower two shoulder plates flip up beside the helmet.
- Head bent down: the face plate meets the collar in 3 to 4 movements, up to 28 mm. The helmet's mail also crosses the mail at the neck in up to 16 movements;
  in the six moments looked at this was dark mail against dark mail and did not show.
- The hammer and shield carry poses cut the armor. That is a pose fault, also present on the prototype.
- Beards come through the closed face plate. Hiding them is Collin's decision.
