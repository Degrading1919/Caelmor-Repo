# Steel worn and moving: review

26 December 2026. Meshes 079a7af with paint 3eeeae9, both bodies. This follows the movement test in
`integration/BENCHMARK_TESTS.md`. It is advice. Collin alone approves art.

**Verdict: Pass after two small fixes. The set moves well, the plates stay rigid and the shoulders stay stacked. It can be shown to Collin now, with these two named.**

![Evidence](steel_fitted_review.jpg)

## Must fix
1. **Mail on top of the shoulder (paint).** It is plain brown, and in the two-handed swing it can pass for bare skin close up. Paint it as dark mail. I missed this in my final paint check, where I said nothing was left.
2. **Navy band across the back in the run (geometry).** The waist plate pushes up through it in jagged pieces at 0.4 and 0.88 s. It is clearest on the man and still shows faintly at the gameplay camera, from behind, which is the most common view.

## Ruling on the ragged mail at the backplate's armhole
It does not show at the gameplay camera on either body, straight from behind or 30 degrees to the side. It is plain only in close views. **Not a must-fix by itself.** Point 2 opens the torso anyway, so clean this edge in the same pass.

## Accepted
- Hip rows cutting each other in the one-handed swing at 0.64 s: brief, and not visible at the gameplay camera. Fix it if the hips are opened again.
- Bare mail at the front of the shoulder in the two-handed swing and casting: it reads as mail.
- Collar and shoulder cap folding together beside the neck in casting, stretched mail links and light specks at the armpit: close up only.
- Dark undersides of the shoulder plates in the run: they read as the inside of a plate.
- Belt, buckle and row ends in the deep crouch: the game has no crouch. Look again if one is added.

## Method
32 views per body in the movement lab: close, middle distance, and about gameplay size. I looked at stills, not at every frame. The live game's lighting was not tested here.

## Recheck of the torso (commit 4c12726)

**The back band passes on both bodies.** It is unbroken in the run at 0.1, 0.4 and 0.88 s, in the bend, overhead, mining and the swings.
The mail no longer breaks over the backplate's edge at the armhole in the run. The standing shape still passes from the front and back.

![Back band, run and standing](steel_back_band.jpg)

- The shoulder paint is the only required fix left. Its preview looks right; I will check it on the final torso.
- Correction to point 1: the painter measured the patch as dark blue-gray. It has no visible links, so it looks plain, and brown in warm light.
- For the painter: the band sits deep and looks almost black unpainted. Check that it still reads as navy from behind.
- Optional: a thin dark slit in the mail at the front of the man's left armhole in the two-handed swing. Close up only.

## Final check (paint commit 5b0fa2d, torso 4c12726)

**Steel passes on both bodies: shape, paint and movement. No required fixes are left. Collin decides whether it is approved.**

![Standing in Landing light, running, and the two-handed swing](steel_final.jpg)

- The shoulder top reads as mail in the two-handed swing.
- The back band is whole and reads as navy in the run, close up and at gameplay size. In storm light it goes nearly black, like the rest of the set.
- A small piece of steel lip shows at the point of the band at 0.4 s of the run, close up only. Accepted.
- Not tested: the live game's lighting, which needs the shared reflection or a matte fallback first.
