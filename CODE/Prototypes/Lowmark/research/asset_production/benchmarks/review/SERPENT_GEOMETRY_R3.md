# Stillwater Serpent: untextured review, round 3

26 December 2026. Boots 2260d88; torso, hands and legs bc22f58. Both bodies. Advice only. Collin alone approves art.

**Verdict: hands and legs pass, and so does the woman's torso. Two small fixes remain: the man's armhole and a gap in the boots.**

![Evidence](serpent_geometry_round3.jpg)

| Round 2 point | Result |
|---|---|
| 1. Pale chest panel | Fixed. It now reads as one diagonal band, front and back. It is still wide on the woman; accepted |
| 2. Man's front armhole | **Not fixed.** The shirt is there, but the edge of the pale panel still has steps and a notch at the arm (top row, pictures 1, 2 and 4) |
| 3. Bracer edge and straps | Fixed |
| 4. Back straps at the hem | Fixed |
| 5. Neck folds and slivers | Fixed |
| 6. Run at 0.88 s | Fixed |
| 7. Casting, front scales | Fixed |

## Must fix
1. **Man's armhole:** give the pale panel and the teal panel under it one smooth curved edge, as on the woman.
2. **Boots, both bodies:** the rim is whole and the sole is one clean line. But from the front, a slit beside the toe shows the background straight through the shoe (middle row, pictures 1 and 2). Close it before the boots are painted.

## Optional
- A few pale slivers show between shoulder scales when casting and bending far forward.
- A small scrap sits beside the front strap, just under the belt.

## Left for the fitted review
The bracer still cuts into the vest and belt in casting. The movement test found the cause in the animation: with the bracer off, the bare forearm sinks into the vest at the same place on both bodies. The clip needs the arm moved outward; the bracer stays as it is.

## Method
view.py close views of both bodies, and 16 lab views per body in motion. Speed was not measured here; the movement thread's quiet run is in `integration/BENCHMARK_TESTS.md`.

## Recheck: boots d74bd22, and a correction

- **Boots pass on both bodies.** The slit beside the toe is closed. Optional, man only: from behind, a thin slit still shows light between the heel and the side piece.
- **Correction: the woman's torso needs one fix.** I passed it at bc22f58 without checking this view. In the run, at 0.2 and 0.3 s, dark pieces of a layer underneath break through the big scale in the middle of the back. It is in the model as well as the painted copy, and it shows at middle distance. The man is clean at the moments checked (0.2, 0.3, 0.4 and 0.6 s).

![Woman, run at 0.2 and 0.3 s: painted above, model below](serpent_run_back_scale.jpg)

- The man's front armhole is still open; no new torso was committed at the time of this check.

## Final shape check (torso 3c008c7)

**Pass on both bodies. All Stillwater Serpent shapes have now passed.**

![Man: chest, back of the arm. Woman: run at 0.2 and 0.27 s](serpent_geometry_final.jpg)

- **Woman's back scale:** fixed. Clean from behind at six moments of the run, two of the walk, and in mining, chopping and bow shots.
- **Man's armhole:** the pale panel now ends in one curve. A small notch under the teal panel remains in the three-quarter view. It is plain only close up; accepted.
- **Dark shirt edge behind the man's arms:** dark on dark, not noticeable in the run or walk. Accepted, because moving it lets skin through.

Optional: on the outer shoulder scales, small slivers of pale rim from a covered scale poke through the scale above. They show on the man at rest and on both bodies in the walk, close up. Painting the covered part of those rims teal would hide them without changing the model.

### Correction: the mantle needs one more fix

I listed the pale slivers on the shoulders as optional. The movement thread's closer pictures (223d4ff) show I judged them too lightly. In the walk and idle, seen from behind, rims of the lower scale row come through the upper row on both shoulders. On the woman the marks are up to half a scale long. Players mostly see this view, so it is a **must fix on both bodies**.

![Walk at 0.825 and 0.2 s: woman above, man below](serpent_shoulder_rims.jpg)

- The scales sit correctly in the rest pose, so correct how they follow the arm and shoulder: each covered scale must stay below the one above it in the walk and idle.
- Painting the covered rims teal may help with small remains, but it is not the fix.
- The rest of the torso stays passed.

### Mantle recheck (torso 60c1d1c, weights only)

**Pass on both bodies. All Stillwater Serpent shapes have now passed.**

![Walk, idle, casting, bow, bow at middle distance: woman above, man below](serpent_mantle_fixed.jpg)

- Walk, idle and run are clean from behind, and the scales keep their order. Side and front views, sword, mining, chopping and block are clean too.
- **Bow draw:** close up, one pale line crosses a scale on the drawn-in side, and the lower rims there have small dark nicks. At middle distance the mantle still reads as clean rows. Accepted, but it is the pose this set is made for, so it is the first thing to improve if the torso is opened again.
- **Casting at 1.2 and 2.4 s:** the vest cuts the woman's lower scale rim in two places, and the man has dark gaps between scales at one shoulder. Brief, and rare in a ranged set. Accepted.
