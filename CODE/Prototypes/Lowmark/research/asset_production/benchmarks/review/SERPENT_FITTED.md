# Stillwater Serpent: finished set, worn and moving

26 December 2026. Commit d479aea, both bodies. Advice only. Collin alone approves art.

**Verdict: nearly done. The set works as a whole, with three fixes left, all on dark cloth or the shoulders.**

![Finished set and the three points](serpent_fitted_review.jpg)

## What works
- It is recognizable as Collin's sheet: tall hood, scale mantle, diagonal wrap with one pale band, tiered skirt with reed straps, wrapped boots.
- At gameplay size it reads as deep blue-green with a pale diagonal, and it stays apart from the dark cloth. Both bodies match.
- The man's torso paint matches the woman's. The pale band has no square patches.
- The glove stitches and the inside edge of the boots (2076865) are better. Both close.
- Walk, run from behind, sword, mining, chopping, block and falling look right. The bow draw is as accepted before.

## Must fix
1. **Model, woman: left front shoulder in the run.** A dark piece of the undershirt comes through the scale from about 0.2 to 0.5 s, up to a third of the scale wide. That is a large part of every stride and shows from the front. The man is clean there.
2. **Paint, both bodies: sleeves are flat.** In the paint-only view the sleeve is one even dark color, and the trousers have only faint streaks. The brief asks for painted folds, and the sheet has them. Next to the finished hide this looks unfinished. Paint a few broad, soft folds: at the elbow and armpit, behind the knee, and where the trousers enter the boots. Keep the cloth nearly black.
3. **Paint, both bodies: dark smudges on the upper shoulder scales beside the hood.** They are visible when the mantle moves in the run, for example at 0.36 s. They look like baked shadow, like the swirl already fixed in the chop. If they turn out to be geometry, pass them to the modeling thread.

## Differences from the sheet for Collin to judge
- The sheet's hide is glossier and a little darker. Ours follows the approved standard's color, with a softer shine.
- The sheet's pale panel is shorter and tapers more. Ours is a full diagonal band.
- The sheet's folds and scales stand out more strongly. Ours are simpler, to stay within the game's detail budget.

## Method
lit.mjs: whole figure, close views and gameplay size in neutral, Landing and storm light. Lab: 24 moments per body. Shimmer was measured by the texture thread on draft torsos only. The live game was not tested.

## Recheck (paint dbb0578, woman's torso model bc5abda)

**All three fixes pass.** One step is left before the set can go to Collin: the woman's torso paint must move to bc5abda.

![Woman's shoulder in the run, unpainted; sleeve; trousers; man's run with the smudges gone](serpent_fitted_recheck.jpg)

1. **Woman's left shoulder:** the scale stays whole at eight moments of the run, and in the walk, bow draw and with arms overhead. The back of the mantle is still clean.
2. **Dark cloth:** soft folds at the elbow, knee and boot top. The cloth stays nearly black and now looks finished next to the hide.
3. **Smudges beside the hood:** gone on both bodies.

Accepted, close up only:
- Woman, right shoulder in the run: corners of a teal layer come through a teal scale. The colors are close, so it reads as a shadow.
- Man, left shoulder: a very small sliver near the neck folds.
- Woman, run at 0.28 s: one pale speck on a left scale.

I checked the shoulder on the unpainted model and the paint on the older torso, not yet both together.

## Last look (5de92d1)

**The finished set passes on both bodies and is ready for Collin.** The woman's paint is on the final model, 033cd29. I looked at paint and shape together in 12 views of the body that changed: idle, walk, run, bow and casting. Both shoulders stay whole and the paint sits where it should. The man's torso and the other pieces have not changed since dbb0578. For Collin to judge: the three differences from the sheet listed above.

**Color compared with the sheet.** The movement thread asked whether I agree that ours is brighter, more teal and less glossy, with paler trim. I do. Rough median colors: hide about 47, 81, 84 in ours in neutral light and 42, 62, 66 on the sheet; trim 140, 156, 128 against 136, 143, 122. The brief chose the standard's brighter color so the set reads at a distance. If Collin prefers the sheet, I recommend a darker, grayer hide with one crisp highlight per panel. That is a paint change only.
