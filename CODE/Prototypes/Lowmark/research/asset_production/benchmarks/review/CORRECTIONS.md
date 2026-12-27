# Benchmark corrections: Collin's review and how I will check it

Collin's review of 27 December 2026 (01:10 UTC), made after Sol reviewed the seven comparison sheets. His words are quoted; the checks are mine.

**What it changes for me.** The review asks for work on points I had passed or listed as accepted: Steel's plates on the woman, Serpent's shoulders and soft sheen, Echohewn's color, sweep and folds. From here on I report a visible flaw or a clear difference from the sheet as an open point, not as accepted, unless Collin has accepted it.

## Steel: "Approved with minor corrections"

| Collin | Passes when |
|---|---|
| "Retain the lighter steel palette" | Metal color is unchanged beside the approved version |
| "Improve visible articulated gauntlet protection" | Overlapping plates on the back of the hand and the fingers read at inspection distance, and the hand is not a dark glove at normal distance. The fist still closes round a weapon |
| "Refine the ankle bands and sabaton proportions" | Stacked bands at the ankle as on the sheet, a longer and flatter foot, no rounded slipper. The ankle bends without a gap |
| "Resolve the female plate deformation" | Plates stay rigid and whole on the woman in idle, walk, run, casting and weapon swings. See the picture |
| "Restore the small guild stamp as a painted detail" | Small, painted, on the left chest as on the sheet, readable at inspection distance and quiet at normal distance |

![Plate faults I found on the woman, painted 67360e5](steel_female_plates.jpg)

## Stillwater Serpent: "Geometry approved"

| Collin | Passes when |
|---|---|
| "Darken and desaturate the teal toward the concept" | Hide moves from about 47, 81, 84 toward the sheet's 42, 62, 66 in neutral light, and still separates from the trousers at normal distance |
| "Darken the abdominal panel and warm the trim" | The panel no longer outshines the face. Trim is warm, not mint |
| "Introduce a controlled satin sheen to the serpent scales" | One clear, soft highlight per panel that moves with the light. No plastic shine, no sparkle in motion |
| "Strengthen material separation between scales, leather and cloth" | The three can be told apart in the paint-only view and in shade |
| "Resolve shoulder artifacts and refine overlapping panel edges" | No layer shows through another in idle, walk, run, bow or casting, on either body. Panel edges are clean close up |

## Echohewn Mantle: "Upper-body construction approved"

| Collin | Passes when |
|---|---|
| "Shift toward muted dusty violet and warm ivory" | Near the sheet: mantle about #5f4961, robe about #7a627d, ivory toward #bea597. The mantle stays the darker cloth |
| "Increase the lower robe's outward flare" | In front view the outer sweep curves out past the hem below it, as on the sheet, and does not tear in the run |
| "Restore greater separation between outer and inner garment layers" | Visible depth between sweep, tails and underskirt. The pale lining shows from the front |
| "Improve painted fabric folds and depth" | Broad folds that start at the belt, elbow or horn. No even streaks |
| "Refine how the horn ornaments sit against the shoulders" | The horns lie along the shoulder, held by their loops. They neither float nor sink in idle, walk, run and casting |

## Casting

"Approve the correction for full-speed playback testing. Test both bodies and all three benchmark sets. Integrate into the development build once motion quality and clearance are verified."

This is six combinations at full speed. The movement thread tests; I judge stills and frame sequences for clearance. I cannot judge the feel of motion from stills and will say so.

## Under the game's lighting

Collin asks for the real lighting, terrain and camera, with daylight, shade and lower light; default distance, maximum zoom and inspection distance; matching weapons; and updated performance and geometry numbers. That is at least nine views per set and body. I check that:
- the pictures come from the development build and not the lab, with the location and commit named;
- each set is recognizable at default distance in all three lights;
- the materials still differ in shade and low light;
- both bodies and the weapon are shown, with no weapon through the armor;
- the numbers name the machine, the character count and the commit.

## Remaining armor families (untextured only)

Collin: "Preserve material-specific silhouettes and construction. Do not turn the three benchmark models into universal templates for every subsequent armor family." Bulk final textures wait until the benchmarks have been judged under game lighting.

For each family, on both bodies:
1. **Its own sheet.** What makes it recognizable on the concept sheet survives.
2. **Black outline.** Beside the benchmark of its class and its neighboring materials, front and side, it can be named without color.
3. **Construction.** It is built the way that material would be made: how plates join, how hide is cut, how cloth hangs.
4. **Reuse.** Shared body measuring, skin clearing, weights and hidden undersuits are fine. A visible benchmark part with changed edges is not.
5. **Movement.** Idle, walk, run and the class's main action, front, side and back, before it passes.

# Results

## Paint samples (c8d02f5), early look

I rendered the man in Serpent and Echohewn from the texture thread's uncommitted files, beside the sheets, and judged the Steel stamp from its picture. Pictures: `../../textures/review/correction1_*.jpg`. **All three go in the right direction. The colors are now close to the sheets.** Nothing is passed yet, because the shapes are still changing.

**Serpent**
- Hide, trousers and gloves: right. Scales, leather and cloth can be told apart in paint only.
- Highlight: on the skirt it reads as a painted streak. Halve the painted part and let lower roughness do the rest, so it moves with the light. The wraps on the chest have almost no sheen, and the sheet shows it clearly there.
- Trim: warm, but so tan that it nearly matches the reed straps. Go half a step paler, toward warm cream. Give the upper mantle scales a thin, muted version of the same trim, not teal.
- Buckle: warm it, as on the sheet. The brooch is too bright and draws the eye before the face. Mute it.
- Belly panel: the brightness is right, but it is flat. Darken it toward its edges.
- Boots: they turn light gray in Landing light. The sheet's are dark green-gray.

**Echohewn**
- Mantle and robe: right, and clearly two cloths.
- Ivory: slightly pink. Collin asked for warm ivory, so move it a little toward yellow.
- Folds: they do not carry far enough. Take two or three per panel down to the hem, getting wider and softer, and darken the cloth under the sweep and tails to separate the layers.

**Steel stamp**
- The chevron in a diamond is the right mark. It is too strong: hard, even, dark lines that catch the eye at normal distance. Make it about 4 cm, with thinner lines in mid gray and a fine light edge below, so it looks struck into the metal.

## Steel shapes, round 1 (84c7c7d)

Both bodies, untextured, standing and in 24 views in movement. **A clear step closer to the sheet. Four points are open; 3 and 4 matter most.**

![Steel corrections](steel_corrections_1.jpg)

| Correction | Result |
|---|---|
| Gauntlets | Mostly there. The hand now reads as armored at normal distance, and the fist closes. Point 2 is open |
| Ankle bands and foot | Better. The foot is longer and flatter, and the bands move with the ankle. Point 1 is open |
| Woman's plates | The visor is clear of the chest, and the front holds in idle and walk. Points 3 and 4 are open |
| Guild stamp | With the texture thread |

1. **Ankle, both bodies.** A dark gap shows between the bands and the heel cup from the side and behind, also standing. The sheet's heel is closed, and its ankle band drops to a point. Raise the heel cup under the lowest band, and give the band that point.
2. **Fingers, both bodies.** The four finger plates end in one straight line, so the hand looks like a block when closed. Step the plates to the finger lengths. They also look darker than the rest of the gauntlet; make them the same steel, unless a darker metal is intended.
3. **Back in the run, both bodies, worse on the man.** The upper back plate slides up and leaves a dark band about as tall as the plate itself. This is the view the player sees most. The lower back plate should reach higher, hidden under the upper one, so that steel shows when they slide apart.
4. **Chest while casting, at 2.4 s, both bodies.** The arm still cuts a large bite out of the chest plate. Collin wants casting tested in all three sets, so it cannot stay. The plate should keep its edge, with the mail passing in front of it or under the shoulder.

The knee and hip plates that tilt in the crouch come from a stress pose, not a game movement. I leave them open for Collin and would not spend time on them now.

## Paint, round 2 (ee451bd)

I rendered Steel on both bodies, standing and in 12 views in movement. For Serpent and Echohewn I used the texture thread's uncommitted files, both bodies, standing only: ee451bd holds their recipes and pictures, but not the repainted models. **My notes from the first look are done, except the belly panel. The colors can go onto the corrected shapes.** Steel's paint passes with two small points; the set stays open for its four shape points.

![Paint, round 2](paint_corrections_2.jpg)

**Steel**
- The stamp is right: quiet at normal distance, readable close up. The lighter steel is kept. The finger plates are now as light as the rest of the gauntlet, so the color part of shape point 2 is closed.
- Point 1, man: a small dark speck shows on the chest plate beside the left armhole, also standing. It looks like cloth coming through the plate, so it may belong to the model.
- Point 2, both bodies: at 2.4 s in casting a gray patch remains on the waist plate, and the plate cuts the belt in a ragged line. I can't tell from a still whether the patch is paint or a real shadow. The belt is a shape fault.

**Serpent**
- Chest sheen, warm buckle, quieter brooch, cream trim and dark boots: right.
- Point 3: the belly panel is still flat in the files I had. The texture thread says it darkened the edges further after its picture, so I will look again on the final paint.

**Echohewn**
- The folds reach the hem, and the darker cloth under the sweep and tails separates the layers. The ivory is warm. The remaining difference from the sheet is shape: the flare and the horns.

**Not checked:** Serpent and Echohewn in movement with the new paint. The flicker numbers are the texture thread's own.

## Casting at full speed, and a first look in the game (0533fc8)

From the movement thread's frame sheets and pictures (`.work/char/suite/`, not committed). Both use the old models and paint.

**Casting: clearance passes in all six combinations.** I looked at the frames of both bodies in all three sets, from the front and one side, and at every second frame of the fast moments. No arm goes through the body, and the start and end blend without a jump. The movement thread measured no hand or forearm point inside the bare body in 386 frames per run. Two things stay open:
- **How it feels.** Neither of us can watch it play. Someone should watch the two videos before the motion counts as verified.
- **Steel's chest plate** is still cut by the arm at about 2.4 s. That is the model's fault (Steel shapes, point 4), not the clip's.

The development build is the real game with the new bodies, sets and clip on its own port, so using the clip there leaves the live game alone.

**Game light, man only.** These are the three sets at the default distance, enlarged:

![Three sets at the default distance in the game](game_light_early.jpg)

- All three sets are recognizable in all three lights, and each differs clearly from the others.
- **Steel in low light** is the weakest. At Brookhollow the gray metal comes close to the gray cobbles, and the navy does most of the work. The new paint keeps the light metal, so compare again before changing anything.
- **Serpent in shade** needs care. The old, brighter teal already sits close to the dark cobbles at Greyharrow, and Collin asked for a darker one. The cream trim and the belly panel must carry the shape there.
- **Echohewn** stands out most. The mantle, the robe and the ivory stay separate in every light. The muted colors should bring it closer to the other two.
- The sheen on metal and scales shows in daylight and almost disappears in shade. That is natural, but it means that sheen alone can't separate the materials.

**For the final pictures:** both bodies, corrected models and paint; no townsperson in front; short grass at the Landing so the feet show; Steel's sword turned so its flat side is visible, because it now shows only its edge; and performance and geometry numbers.

## Serpent torso, round 1 (7ee5b0d)

Both bodies, untextured, standing and in 24 views in movement. **From behind it now holds in idle, walk and run, on both bodies. The front of the shoulders is not finished: four points are open, and 1 to 3 should be fixed before the torso is painted.**

![Serpent torso, round 1](serpent_corrections_1.jpg)

What is right: the scales on the back lie in clear layers with whole rims, the rims are rounder, and the chest strips end cleanly. The bow pose holds.

1. **Open loops under the shoulders, both bodies, standing and idle.** From the front, the rear side scales show edge-on as thin loops, with the background visible between scale and arm. They look like loose straps. On the sheet the shoulder is one closed shape. Give those scales a filled inside and lay them closer to the arm. I did not list this in earlier reviews and should have.
2. **Front rims that stop short, both bodies, standing.** The pale rims of the front scales end in cut-off stubs, and a small dark opening shows beside the brooch. On the sheet each rim runs under the next scale or the collar. Continue them until they are covered.
3. **Casting from behind, 4.4 s.** On the man the mantle splits at the right shoulder and shows a hole. On the woman there are dark nicks in the lower left scales. Holes count as faults in any movement.
4. **Casting from the front, 1.2 and 2.4 s, both bodies.** The scales of the forward shoulder cut into each other and their inner ends look torn. This matters less: it is brief, and I expect archers to cast rarely. Still, Collin asked for this set to be tested in casting, so if it can't be solved within reason, show it to Collin instead of leaving it out.

The nick in the man's pale panel in the walk is too small to hold anything up. I could not tell it apart from the shadow there.

## Steel shapes, round 2 (d07bde8)

Both bodies, untextured, standing and in 16 views in movement. **The shapes pass and can be painted. One fault remains, the arm through the chest plate while casting, and it now needs a change to the clip.**

![Steel corrections, round 2](steel_corrections_2.jpg)

| Point | Result |
|---|---|
| 1. Ankle | Solved. The heel is closed, and the lower band drops to a point |
| 2. Fingers | Solved. In a fist the plates now follow the finger lengths |
| 3. Back in the run | Good enough to paint. The opening is much smaller, and at normal distance it reads as a dark chevron and not as a hole. On the man it is still wider than standing. I will check it again painted, because the navy must not turn black there |
| 4. Chest while casting, 2.4 s | **Open.** The upper arm passes through the breastplate on both bodies, and it shows at normal distance too |
| Speck at the man's armhole, gray hip patch | Gone |

**Point 4, correction.** Earlier I called this the model's fault and not the clip's. The modeling thread has since tried a much smaller arm opening, and the patch stayed the same. The clip was cleared against the bare body, and a breastplate stands further out. So the raised upper arm needs more distance from the chest at that moment, without losing the clearance already reached. If that spoils the gesture, Collin should decide between the two.

**The second hip row** gets up to 21 percent shorter when the leg lifts, by the modeling thread's measure. I can't see it as stretching in the run or in casting, and it is better than a plate coming through. Accepted for my part.

Small and open: narrow dark slits beside the heel, seen from behind close up; the belt's lower edge meets the hip plates a little unevenly in casting.

## Steel, final paint (fe01439), and Serpent legs and hands (2381790)

Rendered from the commit on both bodies: Steel standing and in 12 views in movement, Serpent's lower half standing.

![Steel final paint and Serpent legs](steel_final_paint.jpg)

**Steel passes in my review, shapes and paint, on both bodies.** All five of Collin's points are met: the lighter metal is kept, the gauntlets read as jointed plates, the feet follow the sheet, the woman's plates hold in idle, walk and run, and the small painted stamp is back. The back in the run now shows blue cloth and steel, not a dark hole. Still to come before the set is finished:
- the arm through the chest plate in casting at 2.4 s, which waits for the clip;
- the look in the real game's light, especially Brookhollow;
- Collin's own approval.

Small and open: a few thin pale flecks on the man's navy band in the run, seen from behind close up; and the two small points from round 2.

**Serpent legs and hands pass.** The skirt scales part clearly, the trim is cream, and hide, cloth and leather differ also in paint only. Shade at Greyharrow is still to be checked in the game. The torso waits for its shape.

### Steel, chest while casting: the cause, settled

I was wrong to call for a clip change. The movement thread swung the arm 15 to 45 degrees outward and moved the shoulder back, up and down, and the patch stayed. I checked the model (d07bde8, man): breastplate and backplate each follow one chest bone completely, so neither bends nor gets cut in casting. All three shoulder lames follow the upper arm completely. When the arm swings forward they leave with it, and the armhole between the two plates lies open. The dark patch is the mail in that opening, not an arm through the plate.

**So the clip stays as it is, and its clearance result stands.** What remains is a question of cover on the model:
- Try once to keep the armhole covered, for example with the top lame following the shoulder bone instead of the upper arm, or a small fixed plate under it. It must not spoil idle, walk, run and the weapon swings.
- Clean up the thin pale slivers at the lower edge of the opening in either case.
- If the cover does not work in one try, leave it. Mail showing at the armhole is believable armor. Collin should then see that moment and decide.

## Serpent torso, round 2 (1651bfb), and Steel's armhole

Both bodies, untextured, standing and in 16 views in movement. **The Serpent torso passes for painting. One moment in casting goes to Collin.**

![Serpent torso, round 2](serpent_corrections_2.jpg)

| Point from round 1 | Result |
|---|---|
| 1. Open loops under the shoulders | Solved. Only a small closed tip shows below the front scales, and it reads as one more scale |
| 2. Front rims that stop short | Solved. The rims start under the neck folds, and the opening beside the brooch is closed |
| 3. Casting from behind, 4.4 s | The hole on the man and the dark nicks on the woman are gone. The modeling thread reports one cut edge left on a lower left scale. That is minor |
| 4. Casting from the front, 1.2 and 2.4 s | **Open, for Collin.** The scales of the forward shoulder still cut into each other. At normal distance the shoulder looks a little untidy, but nothing looks torn off |

The set now has 21,298 triangles on the man and 21,126 on the woman (the modeling thread's count), above the provisional 20,000. The speed test with the final sets should show whether that matters. Collin should see the number.

**Steel's armhole in casting.** The modeling thread tried a smaller opening twice, and the mail came through the added steel. A top lame on the shoulder bone had already failed in an earlier version. It stops there, and I agree. The mail at the armhole stays, and Collin decides whether that is acceptable.

## Echohewn shapes, round 1 (5de1a57)

Both bodies, untextured, standing and in 24 views in movement. **The flare, the layers and the horns now follow the sheet. Two small points remain before painting.**

![Echohewn corrections, round 1](echohewn_corrections_1.jpg)

| Collin | Result |
|---|---|
| "Increase the lower robe's outward flare" | Met. The sweep curves out past the hem in front and back view, and the skirt holds in walk, run and casting |
| "Restore greater separation between outer and inner garment layers" | Met. Sweep, tails and underskirt stand clearly apart. The pale lining shows when the skirt swings, and a little from the front |
| "Refine how the horn ornaments sit against the shoulders" | Met. They lie along the shoulder, held by both loops, and stay seated in idle, walk, run and casting |
| "Upper-body construction approved" | Unchanged apart from the horns |

1. **Sweep corners, both bodies, standing.** The lowest corner of the sweep ends in a hard point that sticks out like a flag. On the sheet it is a broad, round curve that rolls inward. Round the corner over a hand's width.
2. **Mantle, man, casting at 1.2 s.** Two small holes or slivers show on the chest, one of them near the front rim. The woman has none.

Small, no need to act: on the woman the boot top pokes through the hem from behind in the run; the layer below shows through on the thighs in the deep crouch (the modeling thread's note), which is a stress pose.

## Steel in the real game (fe01439)

The movement thread's final pictures: development build, both bodies, daylight at Whisperflow Landing, shade at Greyharrow, low light at Brookhollow, each at default distance, closest zoom, inspection distance and with sword and shield.

![Steel in the game](steel_game_light.jpg)

**Steel passes under the game's lighting.**
- Daylight is the strongest: bright metal, clear plates, blue as the second color.
- In shade it stands out well from the dark cobbles.
- **Brookhollow is the weakest.** The metal has almost the same brightness as the paving and loses its highlights. The blue cloth, the dark mail and the outline keep the figure readable at default distance. I would not change the paint for this one place: lighter metal would look chalky in daylight.
- The gauntlets, ankle bands and feet read at inspection distance. The stamp is quiet in the game and hardly visible at the closest zoom; it is a detail for inspection.
- Sword and shield sit well in the hands and do not cut the armor.

Optional: the shin plates look darker than the feet and the chest, mostly in daylight, so the feet stand out a little. On the sheet they are the same steel. A slightly lighter shin would tie them together.

Still missing for Steel: the speed and geometry numbers, which will come with all three sets.

## Stillwater Serpent, full paint (e38054f)

Rendered from the commit on both bodies: standing in neutral, Landing and flood cloud light, paint only, and 12 views in movement. The game pictures are the texture thread's, man only. **Collin's color and material points are met. One small paint fix and one check remain.**

![Serpent, full paint](serpent_final_paint.jpg)

| Collin | Result |
|---|---|
| "Darken and desaturate the teal toward the concept" | Met |
| "Darken the abdominal panel and warm the trim" | Met. The panel is a muted sage with darker edges; the trim is warm cream |
| "Introduce a controlled satin sheen to the serpent scales" | Met. Soft highlights on scales and hood, none on the cloth. The hip scale is the brightest spot in daylight |
| "Strengthen material separation between scales, leather and cloth" | Met, also in paint only |
| "Resolve shoulder artifacts and refine overlapping panel edges" | Met standing, in walk and run. Casting at 1.2 and 2.4 s stays open for Collin, as noted above |

1. **Hard edge above the belt.** Beside the belly panel the teal changes from dark to light along a straight vertical line. It shows from behind on both bodies and from the front on the man. It looks like a painted shadow that stops at a seam. Fade it out or remove it.
2. **Pale slivers, man, bow at 0.64 s from behind.** Two small light spots show along a fold on the right side of the back. The woman has none. I can't tell from the picture if it is paint or a gap in the shape.

**Greyharrow's shade, for Collin to weigh.** At default distance the chest is now about as bright as the cobbles (52 against 54 to 58 of 255; 60 before the correction). These are small samples from one picture. The face, belly panel and rims still show where the figure is, but it stands out less than before. This follows from the darker teal Collin asked for, so I would not change it without Collin. At inspection distance it reads well, and in daylight and at Brookhollow at every distance shown.

## Echohewn shapes, round 2 (1e5d245)

Both bodies, untextured, standing and in 12 views in movement. **The Echohewn shapes pass for painting on both bodies.**

![Echohewn corrections, round 2](echohewn_corrections_2.jpg)

- The sweep's lower corner is now a round curve that rolls in at the hem. The hard point is gone in front, side and back view.
- Both holes in the man's mantle are gone in casting at 1.2 s, and none show at 1.6, 2.4 and 4.4 s.
- Flare, layers and horns are unchanged from round 1, which met Collin's points.

Small, no need to act:
- Casting at 1.6 s: thin purple slivers show on the ivory front below the mantle's edge, on both bodies.
- Run at 0.5 s from behind: the hem on the lifted side looks a little ragged for a moment, more on the woman.

For Collin: the sheet's horns are larger and more hooked than ours. Collin approved the upper body and asked only how the horns sit, so this is a note and not a correction.

## Serpent in the real game, trial pictures (e38054f)

The movement thread's pictures, both bodies, same places and distances as Steel. The final ones follow after the small paint fix, with the same colors.

![Serpent in the game](serpent_game_light.jpg)

- **Daylight and Brookhollow pass** on both bodies at every distance. The belly panel, trim and scales read clearly, and the bow matches the set.
- **Greyharrow's shade is weak at default distance, on both bodies.** The hood, face, belly panel and rims show where the figure is, but the legs and boots nearly merge with the cobbles. At inspection distance it reads well. This is weaker than Steel at Brookhollow.

I would not hold the set back for this, and I would not lighten the teal, because Collin asked for the darker one. **It is Collin's choice.** If Collin wants more separation there, I suggest lighter boots and slightly lighter shin scales first: they are the parts that disappear, and the teal of the upper body could stay as approved.

## Stillwater Serpent, full paint, round 2 (1a2e9f6)

Both bodies, standing, paint only and 8 views in movement.
- **The hard edge above the belt is gone** on both bodies, front and back. **The Serpent paint passes.**
- **The pale slivers on the man's back are still there** in the bow, from 0.4 to 0.9 s, seen from behind at close zoom. The texture thread showed that they are a small opening between the wraps, that no skin shows, and that darker paint did not hide it. The camera sits behind the archer in exactly this movement, so the opening should be closed in the shape. At default distance it can hardly be seen.

**Final game pictures of the woman (1a2e9f6):** seen in all three places and four views. They match the trial pictures, so the result above stands: the woman's set passes, and Greyharrow's shade is Collin's choice. The man follows after the torso change.

**Man's torso shape (38e6f0f):** the opening in the back wraps is closed. Seen untextured and brightened in the bow at 0.4, 0.64, 0.8 and 0.9 s, and in idle, run and casting. It passes; the paint has to be carried over.

**Man's torso paint (da3c322):** the pale slivers are gone in the bow at 0.4, 0.64 and 0.9 s, and the colors match 1a2e9f6. The texture thread found that they were the glossy underside of the upper wrap, so they were paint after all, not only the opening. **The Serpent set passes on both bodies.** The man's final game pictures are still to come.

## Echohewn, final paint (579662b)

Both bodies, standing in neutral and Landing light, paint only, and 12 views in movement. The game pictures are the texture thread's, man only. **The Echohewn set passes on both bodies.**

![Echohewn, final paint](echohewn_final_paint.jpg)

| Collin | Result |
|---|---|
| "Shift toward muted dusty violet and warm ivory" | Met. The hood and mantle are darker than the skirt; the ivory is warmer and yellower than the sheet's pinkish trim |
| "Increase the lower robe's outward flare" | Met |
| "Restore greater separation between outer and inner garment layers" | Met. The lower robe is a step darker than the sweep, with shade under its hem. The layers part in Greyharrow's shade too |
| "Improve painted fabric folds and depth" | Met. Long folds follow the skirt to the hem and hold in walk, run and casting |
| "Refine how the horn ornaments sit against the shoulders" | Met |

In the game the man stands out well in all three lights, best of the three sets at Greyharrow.

Small, no need to act: in casting at 1.2 s the two marks on the man's chest widen, because the mantle stretches there; the slivers on the ivory front at 1.6 s and the ragged hem in the run at 0.5 s are as noted for the shapes.

## All three sets in the real game, final

Steel fe01439, Serpent da3c322 (man) and 1a2e9f6 (woman), Echohewn 579662b. The movement thread's pictures, both bodies, three places, default distance, closest zoom, inspection distance and with a weapon.

![All three sets at default distance](game_light_final.jpg)

**All three sets pass under the game's lighting on both bodies.** They can't be confused with each other, even at default distance.

| Set | Strongest | Weakest |
|---|---|---|
| Steel | Daylight and shade | Brookhollow, where the metal is about as bright as the paving. Still readable |
| Serpent | Daylight and Brookhollow | Greyharrow at default distance, where legs and boots nearly merge with the cobbles |
| Echohewn | All three. The woman reads as clearly as the man | None that matters |

**Numbers.** I counted triangles and vertices again from the committed files, and they match the table in `integration/BENCHMARK_TESTS.md`: 18,668 / 18,662 for Steel, 21,298 / 21,126 for Serpent, 15,520 / 15,528 for Echohewn. I did not repeat the speed run. It was measured in crowds of the lab scene on the man, so it compares the sets but doesn't give the game's frame time. The sets differ by at most about 1 ms at 50 characters.

**For Collin to decide or accept:**
1. Serpent at Greyharrow: keep the darker teal as it is, or lighten boots and shins.
2. Serpent is over the provisional 20,000 triangles. In the speed run the difference is small.
3. Steel in casting at about 2.4 s: mail shows at the open armhole.
4. Serpent in casting at 1.2 and 2.4 s: the front shoulder scales cut into each other. In chopping at 0.6 to 0.9 s the undersleeve breaks through the wrap at the side of the chest (the movement thread's finding).
5. The casting motion itself: only Collin can judge it, from the two videos.

# New families, untextured

## Iron, round 1 (1528067)

Both bodies next to the sheet and Steel, standing and in 16 views in movement. **Iron has its own silhouette and construction and is not a reworked Steel. It is not ready for painting yet.**

![Iron, round 1](iron_1.jpg)

**What works:** the flat-topped helmet, the box shoulders in two layers, the square hip slabs at two lengths, the square knees and the straps. In black outline it can't be confused with Steel, from the front or the side. The hanging slabs read as heavy.

**Heavy or unfinished?** Shoulders, skirt and shins read as heavy iron. Helmet, forearms, chest and feet still read as unfinished:

1. **Face plate.** It stands in front of the helmet and is open at both sides, so one looks into a dark hollow in three-quarter view. On the sheet it closes against the crown. Carry it round to the sides and let it meet the helmet.
2. **Helmet proportions.** The crown is taller and narrower than on the sheet and looks like a pipe. The neck guard sticks out as a separate skirt; on the sheet it is nearly straight. Make the crown a little wider and lower and pull the guard in.
3. **Chest.** It bulges like a barrel and hardly narrows at the waist. The sheet has a flat front plane that tapers clearly to the belt, with angled side planes.
4. **Forearms.** They are flat boards, wider than the arm, with a sharp outer corner at the elbow. On the sheet they are fitted, folded along the middle, with cut corners.
5. **Collar.** Only small pieces show under the face plate. On the sheet it is an upright band, clearly visible all round, with the riveted slabs on it.
6. **Feet.** The toe slopes to a thin front edge. The sheet has a tall, square toe block.
7. **Loose strap, woman, casting at 2.4 s.** A belt strap stretches into thin strands at the hip.

Optional: the plate edges are thin. A wider bevel on shoulders, chest and forearms would add weight without many triangles; the set has room at 11,680. The front face of the shoulder box has a soft dent in the light, where a flat plane should be flat.

**Accepted for now:** mail at the armhole in casting, as on Steel; the shoulder boxes over the yoke with raised arms.

**For Collin:** the brief leaves out two things that are on the sheet, to keep Iron apart from Steel: the V-shaped lower edge of the front and rear center plates, and the angled chest fold. It adds a riveted plate on the upper back. I find the flat edges convincing for Iron, but they differ from the approved sheet.

## Iron, round 2 (937fcb4)

Both bodies, untextured, standing and in 16 views in movement. **Six of the seven points are solved. The chest needs one more pass, mainly on the man.**

![Iron, round 2](iron_2.jpg)

| Point | Result |
|---|---|
| 1. Face plate | Solved. The cheeks close it from the side and three-quarter view |
| 2. Helmet | Solved. The guard is a riveted band on the wall. The crown is still a little taller than on the sheet, but the head leaves no room below it |
| 3. Chest | **Open.** The planes are flatter, but the man's chest is still widest low down and then steps in to a narrow waist band, so it reads as a barrel. On the sheet the fold sits high, and from there straight planes taper to the belt without a step. The woman's chest is closer, with the same step |
| 4. Forearms | Solved. Fitted, folded along the middle, cut corners |
| 5. Collar | Solved. Upright and visible all round |
| 6. Toes | Solved. A square block |
| 7. Strap in casting | Solved. It keeps its shape |

The wider bevels help: shoulders, forearms and skirt now read as heavy iron on both bodies.

Small, no need to act: the belt hangers slide off the belt a little in walk and run. In casting, the woman's front hanger stands loose on the plate.

## Iron, round 3 (037f75f)

Both bodies, untextured, standing and in 8 views in movement. Only the chest changed. **Iron's shapes pass on both bodies.**

![Iron, round 3](iron_3.jpg)

The fold now sits at the widest line, and straight planes run from there to the belt. The barrel and the step at the waist are gone, and the three-quarter view is close to the sheet. It holds in walk, run, the two-handed swing, block and casting.

Small, no need to act: the waist band's upper edge rises a little in front, over the chest plate.

Painting waits, because Collin holds bulk textures until the benchmarks are judged in the game. The two differences from the sheet noted in round 1 (flat center plates, added back plate) stay open for Collin; the chest fold is now close to the sheet's.

## Copper, round 1 (7bfe0aa)

Both bodies next to the sheet, Iron and Steel, untextured, standing and in 16 views in movement. **Copper has its own silhouette and construction. The shoulder caps and the helmet need another pass.**

![Copper, round 1](copper_1.jpg)

**What works:** the brimmed helmet, the single disc on a leather jerkin, the round hip petals and knee domes, and the lacing. Next to Iron's boxes and Steel's tapered plates it can't be mistaken.

1. **Shoulder caps.** The inner edge runs in steps and has a notch where the cap turns down, visible from the front and from behind on both bodies. On the sheet it is one smooth, round cap with a rolled edge. The two rings below it should also stay clearly separate.
2. **Helmet.** From the side and behind, a tall, dark, straight tube stands between brim and collar. On the sheet the dome comes down further at the back, the brim slopes down, and the face guard narrows to the chin. Lower and deepen the dome, tilt the brim, and draw the dark part in toward the neck.
3. **Rolled edges.** They are the sheet's signature: thick, round rims on shoulders, petals, forearms and shins. Ours are mostly thin lips. Make them fuller.
4. **Straps of the disc.** The two upper straps end on the jerkin just before the disc. Let them reach it, or leave them out as on the sheet.

Small: the shin lacing sits at the side; on the sheet it is in front.

**Skin under the collar in casting:** I looked from behind at 1.2 and 2.4 s on both bodies and saw shirt and strap, no skin.

## Boarhide, round 1 (7bfe0aa)

Both bodies next to the sheet, untextured, standing and in 16 views in movement. **Boarhide has its own silhouette and is not a reworked Serpent. The bristles and edges, which make the material, need another pass.**

![Boarhide, round 1](boarhide_1.jpg)

**What works:** the short cape over a stitched vest, the hip slabs, the green undershirt, the boots, and the large crosses. The number of stitches is right: the sheet shows about as many. It moves well, including the bow.

1. **Bristles.** They read as leaves or feathers: broad, flat triangles in one row. The sheet has many narrow strands of uneven length in overlapping rows. Use narrower tufts in two staggered rows. The same goes for the tops of the boots, which are a thick, combed roll on the sheet.
2. **Slab thickness.** The slabs look like cloth with a cord sewn on. On the sheet a broad, pale, raw edge with nicks shows how thick the hide is. Replace the round cord with a flat, wide edge, first on cape and hip slabs.
3. **Cape and sleeve, man.** At rest the sleeves cover the lower corners of the cape from behind. The cape should lie over them, as on the woman.
4. **Clasp.** The sheet has a round leather disc with a cross; ours is a shield-shaped tab.
5. **Forearm cuffs.** The upper ring is a thick tube standing off the arm. The sheet has a flat, flared band.

Small: the dark strip on the hood ends in a loose step above the forehead; the sheet has a cross there. The trousers are tighter than on the sheet, where they fold over the boots.

## Copper, round 2 (95dc919)

Both bodies, untextured, standing and in 16 views in movement. **Much closer to the sheet. The shoulder caps and one spot at the collar remain.**

![Copper, round 2](copper_2.jpg)

Solved: the helmet with its sloping brim and narrower face guard, the full rolled edges, the two separate rings, the disc without loose straps, the lacing in front, and the smooth edge of the caps.

1. **Shoulder caps look like balls,** as the modeling thread suspected. They bulge and then curl in under themselves, most clearly from the side and at rest. On the sheet the cap is a broader, flatter dome that lies over shoulder and upper arm, and its rolled rim is the widest point. Flatten the dome, make it reach further down, and let the rim flare out.
2. **Collar, from the side and behind.** Between collar and shoulder cap small, ragged, dark pieces show, on the man more than the woman. Close or smooth them.

## Boarhide, round 2 (95dc919)

Both bodies, untextured, standing and in 16 views in movement. **Boarhide's shapes pass on both bodies.**

![Boarhide, round 2](boarhide_2.jpg)

- The two rows of narrow strands read as stiff bristles, on the ridge and the boot tops.
- The flat, uneven raw edge shows the thickness of the hide and is still clear further away.
- Clasp, cuffs, the cross on the hood and the wider trousers follow the sheet. The cape now lies over the man's sleeves.
- It holds in walk, run, bow and casting.

Small, no need to act: close up, single strands are broad and pointed; paint can split them with thin lines.

## Copper, round 3 (e2d0ecd)

Both bodies, untextured, standing and in eight views each in movement. **The shoulder caps pass on both bodies:** broad, flared domes with the rim as widest point, as on the sheet. The ragged pieces between collar and cap are gone. Three small spots at the neck remain; once they are closed, Copper passes.

![Copper, round 3](copper_3.jpg)

1. **Man, front:** on both sides of the collar, between collar and jerkin, you can see straight through to the background.
2. **Back of the neck:** the gray shirt comes through the dark leather, a clear patch on the woman, two specks on the man.
3. **Woman, front:** the dark leather ends in a jagged edge below the face guard, inside the collar.

## Homespun, round 1 (e2d0ecd)

Both bodies next to the sheet, untextured, standing and in 24 views in movement. **Homespun has its own silhouette and construction and is not a reworked Echohewn. It needs another pass.**

![Homespun, round 1](homespun_1.jpg)

**What works:** the straight fall, the hood, the bloused tunic with darker sides, the side flaps, the forearm wraps, the hanging rope ends and the three hem heights. The linen at the elbow is a fair solution.

1. **Patch.** With the legs together, the normal standing pose, the cloth folds under it. On the man it shrinks to a thin strip, on the woman to about half its width. It is one of the set's four marks and must stay readable at rest. Move it outward, away from the fold, or keep that part of the cloth flat.
2. **Openings and pieces coming through.** Casting at 4.4 s from behind: a dark, jagged opening in the cape on both bodies. Walk at 0.15 s: dark pieces through the lower front strip. Run at 0.5 s from the side: large dark pieces through the front. A small black dot sits at the top of the hood on both bodies.
3. **Rope and knot.** The rope reads as thin, twisted ribbon with sharp edges, and the knot as a crumpled ring with a hole. The sheet has a plump rope with shallow grooves and a full, rounded knot. Also, pale points of cloth stick out just below the rope at the side flaps.
4. **Cape.** Its front is almost round and its hem nearly smooth. The sheet has a clear point in front and a frayed edge.
5. **Frayed hems.** The nicks on the skirt are large enough at game distance, but few and even, so they read as scallops. Mix large and small nicks at uneven distances.

Small: the two sleeve rolls are fat enough, but look like two separate rings. On the sheet they are soft, slanted folds that run into each other. The gloved fingers can wait for the answer about bare hands.

## Copper, round 4 (07e34af)

**Copper's shapes pass on both bodies.** I looked at the neck from four sides on both: the yoke closes it all the way round, no shirt comes through at the nape, and the jagged edge under the chin is gone.

![Copper, round 4](copper_4.jpg)

## Homespun, round 2 (07e34af)

Both bodies, untextured, standing and in 24 views in movement. **Homespun's shapes pass on both bodies.**

![Homespun, round 2](homespun_2.jpg)

- The rope is plump with shallow grooves, and the knot is full and reads as a knot from a distance.
- The patch keeps its shape at rest and in the walk.
- The cape has a clear point and stays closed in casting at 4.4 s. The hood has no dot any more.
- The torn edges are uneven, and the sleeve folds run into each other. Bare fingers follow the sheet.
- The dark areas on the raised thigh in the run are shadows of arm and rope, not cloth coming through.

Small, no new round needed: on the man, a brown strip shows between tunic and rope in the run at 0.5 s, and a pale speck on the front of the cape in casting at 1.2 s.

## Goat leather, round 1 (07e34af)

Both bodies next to the sheet, untextured, standing and in 16 views in movement. **Goat leather has its own silhouette and is not a reworked Boarhide or Serpent. Its softness, the point of this set, is not there yet.**

![Goat leather, round 1](goat_1.jpg)

**What works:** the round, bundled outline, fleece at every opening, the skirt with its rounded center panel, the forearm toggles and the boots.

1. **Quilting is too hard.** The diamonds have flat faces and sharp edges and read as cut studs, on the hood as a pine cone. The sheet has large, flat, gently puffed cushions with thin seams between them. Shade each cushion smoothly, keep the middle broad and put the depth only at the seam. Make the diamonds larger, first on chest and hood.
2. **Fleece collar.** In front it ends in four separate, hanging lobes, and behind it has flat faces and corners. On the sheet it is one full double roll that wraps the neck and meets at the toggle. Round it and bring its ends together.
3. **Breast toggle.** Ours is a dark hook that stands upright and away from the chest. The sheet has a toggle lying flat and level, held by a loop on each side.
4. **Casting, 2.4 s:** the collar covers the face up to the nose on both bodies. The notes speak of the chin only. Let the front of the collar follow the chest, not the head or the raised arm.
5. **Casting, 4.4 s, from behind:** two dark openings in the cape on both bodies, as on the first Homespun cape.

Small: the fleece along the cape hem is thinner than on the sheet.

## Goat leather, round 2 (f5a8a23)

Both bodies, untextured, standing and in 24 views in movement. **Goat leather's shapes pass on both bodies.**

![Goat leather, round 2](goat_2.jpg)

The quilting now reads as large, soft cushions, the double fleece collar is full and meets at the toggle, the toggle lies flat, the cape hem is thicker, and the cape stays closed at 4.4 s.

Two small points to take along, no new round needed:

1. **Casting, man, 2.4 s:** the collar still covers the mouth, more than the chin the notes mention. At 2.1 and 2.7 s it is clear of it, and on the woman it reaches the chin and lower lip.
2. **Tip of the hood, both bodies:** a small dark opening where the cushions meet. The game's camera looks down on it.

The set has about 22,000 triangles, 2,000 over the provisional limit, like Serpent. The cushions are worth it in my view; the limit is Collin's to decide.

## Homespun, third version (f5a8a23)

A short look at both bodies, standing, walk and run, 12 views each. **It still passes.** The under-robe no longer breaks through beside the patch in the walk, and the back of the skirt stays closed in the run. The pale speck on the cape is gone. A thin brown line still shows between tunic and rope on the man in the run at 0.5 s; not worth another change by itself.

## Ridge wool, round 1 (f5a8a23)

Both bodies next to the sheet, untextured, standing and in 24 views in movement. **The construction is its own: bell sleeves, round cape, horn pin and stripe set it apart from Homespun and Echohewn. The heavy felt bell is not there yet.**

![Ridge wool, round 1](ridgewool_1.jpg)

**What works:** the round cape, the big sleeves with their round openings, the horn pin, the belt, the stripe, and very quiet movement in walk and casting.

1. **The bell disappears at rest.** With the legs together, the skirt falls as a narrow column and the sleeves are wider than the hem. The bell is this set's first mark, and standing is the most common view. The hem should keep most of its width when the legs close.
2. **Collar.** Two thin, smooth loops hang around an open neck like cords, and the rim of the hood ends in two blunt tubes beside the throat. The sheet has a soft, thick standing collar that wraps the neck closely and runs into the hood.
3. **Edges.** They read as pale cord sewn onto the cloth. On the sheet hems and cuffs are broad, heavy turned edges of the same felt. Make them about twice as wide, flatter toward the cloth, and give them the color of the cloth. The rolled hem below the stripe is the most important one.
4. **Front overlap.** On the sheet the upper cloth sweeps across in a clear diagonal and ends in a turned-back corner, and its thick edge also runs up the chest beneath the cape. Ours is a soft S-shaped line, and the chest is plain.
5. **Pieces coming through.** Casting at 4.4 s from behind: the sleeve comes through the cape, a sliver on one side and a peak on the other, on the man most clearly. Run at 0.1 and 0.2 s from the right: dark, torn pieces at the front fold, on both bodies.

Small: the hand comes through the hem of the cape in casting, as the notes say. The hanging belt end is narrower than on the sheet.

## Ridge wool, round 2 (39e889f)

Both bodies, untextured, standing and in 16 views in movement. **Ridge wool's shapes pass on both bodies.**

![Ridge wool, round 2](ridgewool_2.jpg)

- The bell stays at rest: the hem is now as wide as the sleeves and clearly wider than the hips.
- The collar is two soft, thick folds that run under the hood, and the blunt tube ends are gone.
- The edges read as heavy, turned felt in nearly the cloth's own color.
- The front has a clear diagonal, and the edge on the chest is back. The turned-back corner of the sheet is missing; the modeling thread tried it and it tore in the walk. A fair simplification, and a difference from the sheet that Collin should know about.

Still open, small:

1. Casting at 4.4 s from behind, both bodies: a pointed tip of the sleeve comes through the cape above its hem, larger on the man.
2. Run at 0.2 s from the right: small torn pieces beside the front edge, more on the man. At 0.5 s the edge has a nick at its upper corner.
3. Casting: the hand comes through the hem of the cape.

## Goat leather and Homespun, small changes (39e889f)

**Both still pass on both bodies.** Goat leather: the man's mouth is free in casting at 2.4 s, and the tip of the hood is closed. Homespun: standing, walk and run, eight views each; the skirt is clean and the patch keeps its shape.

## Ash hound pelt, round 1 (058a8e8)

Both bodies next to the sheet, untextured, standing and in 16 views in movement. **The lopsided outline, the lean dark body and the straps are its own and follow the sheet. The fur does not read as a pelt yet, and it is the whole point of this set.**

![Ash hound pelt, round 1](ashhound_1.jpg)

**What works:** the short left and long right side with the slanting back, the knot and chest strap, the crossed belts, the seamed vest, the plain hood, and the slim legs next to Boarhide and Goat leather.

1. **The fur reads as leaves or feathers,** most of all on the left shoulder and from behind. Each clump is a broad, separate blade with a ridge down its middle, a narrow root and its own outline, and all of it is equally pale. On the sheet the pelt is one continuous, darker mass that sweeps down and outward in one direction. Only its lower edge and a few places on the shoulder break into tips, and those are narrow, curved and gathered in groups. Make the sheet of the pelt itself carry the shape, with long, shallow furrows; let the clumps grow out of it without visible roots; narrow them, drop the middle ridge, and keep the pale color for the last third.
2. **The front of the pelt is missing.** On the sheet the fur itself crosses the chest and is gathered at the knot. Ours has a thick, smooth scarf there, which covers the pelt on both shoulders. Bring the fur over the chest to the knot and make the scarf a thin collar. The pale scraps of fur at the throat, behind the knot, look like torn paper and should go.
3. **Hip fur.** Single pale petals lie on the leather with gaps between them. On the sheet the whole lower part of each panel turns into fur that sweeps to a long outer point.
4. **Bow and casting from behind.** With the bow drawn, the pelt behind the right shoulder is pulled into a smooth, torn patch. In casting at 4.4 s the clumps on the left part and the black sleeve shows as jagged holes. A continuous sheet under the clumps should help with both.
5. **Knee plates** are about half as large as on the sheet and get lost. They can stay plain and blunt, as the brief rules, but should cover the width of the shin.

Small: the iron cuffs at the elbow flare like cups; on the sheet they lie close to the arm.

The longer clumps are no problem: length is not what makes them look like leaves.

## Homespun and Ridge wool, new weights at the front hem (058a8e8)

Eight views each on both bodies, standing, walk and run. **Both still pass.** The front hem stays before the boots in the walk. On Ridge wool the small torn pieces at 0.2 s and the nick at 0.5 s in the run remain, as noted in round 2.

## Ash hound pelt, round 2 (2bf6506)

Both bodies, untextured, standing and in 16 views in movement. **Better, but it does not pass yet. From the back at game distance it now reads as a ragged pelt. From the front and up close it reads as torn paper or bark.**

![Ash hound pelt, round 2](ashhound_2.jpg)

Solved: the fur crosses the chest to the knot, the scarf is one thin fold, the shirt no longer shows through the vest, the shin plates have the right size, the cuffs lie closer, and in casting at 4.4 s the back stays closed.

1. **Chest and shoulder tops.** The fur here is flat, pale plates with cut, angular edges. On the sheet it is a thick, dark, soft mass that only turns pale at the ends. Three things make the difference: the pale color covers whole plates instead of the ends; the tips are flat, without a rounded section; and there are no furrows on the surface.
2. **Back.** The tips now lie on top of each other as flat, angular plates, close to feathers again. The draft picture the modeling thread sent me before this version, with long furrows running up into the sheet, was closer to the sheet. I would go back to that surface and keep this version's wider groups at the lower edge.
3. **Bow at 1.2 s from behind, most on the man.** The fur under the raised arm crumples into sharp spikes. The draw is this set's main action, so it should become a soft fold. Fewer layers there, or one layer under the arm, should do it.

Small: the hip fur is still thin, sharp slivers; the same surface as in point 2 would solve it. On the woman, a few tiny specks show on the front of the trousers.

The set has about 23,800 triangles, well over the provisional 20,000. The overlapping plates cost much of that. One thick sheet with furrows and fewer tips should look better and cost less.

## Ash hound pelt, round 3 (c4287a2)

Both bodies, untextured, standing and in 16 views in movement. **Ash hound pelt's shapes pass on both bodies.**

![Ash hound pelt, round 3](ashhound_3.jpg)

The fur is one thick, dark pelt with furrows and tapering tips, from the front, from behind and at game distance. The tips on the chest are pointed, the locks on the left shoulder run down from the knot, and the set is back at about 19,100 triangles.

It is still simpler than the sheet, whose tips curl and sweep further to the right. Paint can add much of the softness.

Still open, small:

1. Bow at 1.2 s from behind, both bodies: the fur under the raised arm folds with a few sharp points.
2. Casting, man: a dark tip of the sleeve comes through the pelt from behind at 4.4 s, and small dark gaps show at the chest at 2.4 s.
3. Woman, standing: one or two tiny specks on the front of the right thigh are still there.

## Riverwarden linen, round 1 (c4287a2)

Both bodies next to the sheet, untextured, standing and in 16 views in movement. **A strong first version with its own silhouette: slanting layers, the green sash with its long tail, the glass drop and the pale hem lines. It can't be mistaken for Echohewn. Four points before it passes.**

![Riverwarden linen, round 1](riverwarden_1.jpg)

**What works:** the crossing cape, the wave seam on the hood, the sash and knot, the slanting outer layer in front and behind, the wraps. The sleeve no longer comes through the cape in casting at 4.4 s on either body; that solution is worth carrying over.

1. **Under-robe at rest.** With the legs together it closes to a dark tube that narrows toward the feet, with an almost level hem. On the sheet it is the widest part of the robe and ends in a flowing wave. Same cause and same cure as the bell of Ridge wool.
2. **Chest.** The sheet has linen folds crossing in a V from the shoulders into the sash. Ours is smooth, with a few short, torn-looking flaps below the cape. Replace them with two or three long, crossing folds.
3. **Waves and folds.** The outer hems run in one long slant with a single turn. On the sheet each layer swings in two or three S-curves that show the inside, and long folds fan out from the sash. This is the set's first mark, so it should be clearer, above all in front on the right and behind.
4. **Sleeve ends.** The long drops end in a blunt, cut-off edge and stand out like stiff cones in the run. Let them taper to a soft, rounded point, and let the last part lag behind the forearm a little if the weights allow it.

Small: the seam around the upper arm reads as a short sleeve over a long one; on the sheet it is a slanting, lapped layer. The boot through the under-robe on the woman in the run at 0.2 s, as the notes say; a wider under-robe may solve it.

## Cinderbrand, round 1 (bc13951)

Both bodies next to the sheet, untextured, standing and in 16 views in movement, walk included. **Cinderbrand has its own silhouette and is not a reworked Steel or Iron. It moves well. Its two main marks, hooks and shackles, are still too weak, and the plates look thin.**

![Cinderbrand, round 1](cinderbrand_1.jpg)

**What works:** the hooked shoulder hems, the scooped edges, the layered hip rows with their points, the tail plate, the slotted face plate, and the few brands in the right places.

1. **Temple hooks read as horns.** They are thin, round, stand out to the sides from a small ball, and look like a bull's from the front. Give them a broad, flattened base that grows out of the brow band, and lay them closer to the dome, so they sweep back and lift only at the tip.
2. **Chest and waist.** The chest plate stops high, like a bib over a long, smooth belly, and the waist is a plain band. On the sheet the plate runs down in a deep point almost to the belt, with scooped flanks. Bring the point down far enough that it and the waist plate read as two closing jaws.
3. **Shackles.** Collar and cuffs should be the heaviest parts of the set. The collar nearly disappears under the helmet, the wrist cuffs hardly stand proud, and the ring behind is a flat, thin loop lying on the plate. Make the collar and cuffs thicker, with a clear rim, and the ring round and heavy, hanging from a visible loop.
4. **Knees.** The brief calls them the strongest knees in the game. Ours are small, the side hooks are little spikes, and with the legs together a dark gap opens between cap and shin plate. The sheet has a large, ridged cap with broad hooks that curl down over a long, scooped shield.
5. **Plate thickness.** Edges are thin and mostly without a bevel, so the shoulders and long hip panels look like stiff leather or cloth. The sheet shows a raised, beveled rim on almost every plate. There is room: the set has 16,600 triangles.

Small: the armhole beside the chest plate is wide and shows the shirt from the front. The boots are round and soft for this set.

**Asked by the modeling thread.** The hooks: horns for now, see point 1. The number of brands: right, as in the brief. The upper hip rows: their change of shape in the run is not visible in my pictures; I did not look at the high step.

## Riverwarden linen, round 2 (0ab8044)

Both bodies, untextured, standing and in 24 views in movement. **The design now passes: the outline, the hems and the sleeves are right. The set does not pass yet, because the new shapes brought four places where layers come through each other.**

![Riverwarden linen, round 2](riverwarden_2.jpg)

**The four points of round 1:**
- Under-robe: solved. It stays the widest part with the legs together, and its hem waves.
- Hems: solved. They turn over several times, and long folds run up toward the sash.
- Sleeve ends: solved. They taper to a point and no longer look cut off.
- Chest: better. The torn flaps are gone and one slanting edge remains. The folds are still short and faint next to the sheet; paint can carry the rest.

**To fix:**
1. **Sash, woman, standing.** The chest cloth comes through the upper band of the sash, which looks bitten off along the top. This shows in the ordinary standing pose, so it matters most. The man's sash is whole.
2. **Boot through the under-robe in the run, both bodies.** At 0.2 s the front boot comes through the side of the robe; on the woman it also shows at 0.5 s from the side. This is a different fault from the trailing boot in the notes.
3. **Casting at 2.4 s.** The dark under-robe breaks through the front layer near its hem: a long, torn-looking patch on the woman, a small mark on the man. At 2.2 s it is clean on both.
4. **Sash tail in the run at 0.2 s, both bodies.** The tail cuts into the front layer at the thigh and shows as green streaks.

Small: a narrow dark gap at the slanting chest edge just above the sash, both bodies. The trailing boot and shin behind the robe in the run, as the notes say; I would accept that in a long robe at full stride.

## Cinderbrand, round 2 (fb83b18)

Both bodies, untextured, standing and in 24 views in movement. **Four of the five points are solved and the set now looks heavy, closed and hooked. One point is left before it passes: the knees run into each other when standing.**

![Cinderbrand, round 2](cinderbrand_2.jpg)

**The five points of round 1:**
- Temple hooks: solved. They grow out of the brow, lie along the dome and lift at the tip.
- Chest and waist: solved. Three points one above the other read as closing jaws. The chest plate still stops higher than on the sheet, but the belly plate below it carries the shape on.
- Shackles: solved. Collar and cuffs have weight and a clear rim, and the ring is round.
- Rims: solved. They hold the plates together at game distance too.
- Knees: the larger cap, the hooks and the long shield are right, and no gap opens between cap and shield. But see point 1.

**To fix:**
1. **Knees, standing, both bodies.** With the legs together the two caps merge at the inside, and their inner hooks and rims cut into each other. This is the pose players see most. Make the inner side of each cap flatter with a short hook, and keep the broad hook on the outside.

**Small, does not hold it up:**
2. Casting at 2.4 s: under the raised arm the rims and upper clamp at the side of the chest cross each other like loose strips, more on the man.
3. Run at 0.1 s: under the bent knee one sees into the hollow cap, with slivers of the shield inside. Closing the cap from below would solve it.
4. The loop that holds the ring behind is hard to see on the man; on the woman it is clear.

## Cinderbrand, round 3 (30e0aed)

Knees standing, walking and running, the ring, and the whole set once more, both bodies. **Cinderbrand's shapes pass on both bodies.**

![Cinderbrand, round 3](cinderbrand_3.jpg)

The caps now meet with flat inner sides and stay two separate knees, and the broad outer hooks remain. From straight in front the inner rims still touch; that reads as contact.

Still open, small: the crossing rims under the raised arm in casting at 2.4 s, the view into the hollow cap in the run at 0.1 s, and the ring's loop on the man, which is still largely hidden under the collar.

## Riverwarden linen, round 3 (5bf52c5)

The four points of round 2 and the robe in 26 views, among them crouching and kneeling, both bodies. **Sash, boot and sash tail are solved. One fault is left before the set passes: dark slits in the front layer.**

![Riverwarden linen, round 3](riverwarden_3.jpg)

**To fix:**
1. **Slits in the front layer.** The patch at 2.4 s is gone, but the same fault shows elsewhere:
   - Casting from 2.6 to 3.4 s: two long dark slits on the woman, small marks on the man. The body holds this pose for about a second, and casting is what this set is for.
   - Run at 0.5 s from behind on the right: a comb of dark slits beside the hem, on both bodies. This is not in the notes.
   - Crouch, woman, from the right: a few slits at the same place. Crouch, both, behind on the right hip: a small dark patch where the swag folds.

   If the inner side of the layer comes through the outer side, as the notes say of 2.4 s, one change should cure all of them: let both sides move exactly alike, or keep the inner side only near the hem, where it can be seen.

**Checked, no fault:** the opening in the under-robe on the right. I saw no hole or empty space in the crouch, kneel, run, walk or casting. I did not look at the lunge, high step or fall.

Small: the narrow dark gap at the chest edge on the man, and the stepped edge beside the sash tail in the run at 0.2 s.

## Riverwarden linen, round 4 (6d44c41b)

The slits of round 3, and the set once more in standing, walk and run, both bodies. **Riverwarden linen's shapes pass on both bodies.**

![Riverwarden linen, round 4](riverwarden_4.jpg)

Still open, small:

1. Slits: casting from 2.8 to 3.2 s leaves one short dark mark on the woman and a dot on the man; the run at 0.5 s and the crouch leave a few thin marks at the lowest part of the hem. The mark on the woman can still be found at game distance if one looks for it. When the set is painted, giving the inner side and the under-robe behind it nearly the tone of the front layer near this hem would hide most of it. Check it again then.
2. The narrow gap at the man's chest edge, and the stepped edge beside the sash tail in the run at 0.2 s.
3. The set is at about 21,000 triangles, over the provisional 20,000, like Serpent and Goat leather.

## Sleeve under the cape: Ridge wool, Homespun, Goat leather (a1dd410)

Eight views each on both bodies: casting at 1.2, 2.4 and 4.4 s, standing, run, and the two-handed slash or the bow. **Solved on all three sets. The sleeve stays under the cape in casting at 4.4 s on both bodies, and I found no new fault from the change.**

![Sleeves in casting at 4.4 s](sleeve_fix.jpg)

This closes the open sleeve point of Ridge wool, Homespun and Goat leather. Ridge wool's short dark crease at the elbow is visible on the woman in the run and in casting; it is small and reads as a fold.

## Raised arm: Steel, Iron, Copper, Cinderbrand (4c33b13)

Chopping at 0.7, 0.8 and 0.9 s from the side and behind, and standing, on both bodies. **Passes on all four sets. Behind the open armhole there is now a closed dark panel; I saw no ground or empty space through any of them.** Stillsilver has the same panel and is closed too.

![Chopping with a raised arm](raised_arm.jpg)

**Steel, standing:** unchanged. I rendered the old and the new version of both bodies from four sides around the chest and compared them pixel by pixel: at most 0.01 percent of a picture differs visibly, in the shadow under the arms. Its passed review stands.

**The painted Steel is a separate file and does not have this fix yet.** It needs the new torso pieces before Collin judges the set in the game, and the new panel needs paint.

## Stillsilver, round 1 (4c33b13)

Both bodies next to the sheet, untextured, standing and in 18 views in movement. **The idea is right: pale, lopsided, with a wave from chest to back and no straps. But the wave reads as separate ornaments rather than one movement, and many edges are straight where the sheet flows. Five points before it passes.**

![Stillsilver, round 1](stillsilver_1.jpg)

**What works:** the wave across the back, the wave over the left shoulder from behind, the wrapped forearms, the shin bands, the calm face plate, the two beads. It moves well.

1. **Helmet crest.** It is a thin roll that lies on the skull and sticks up at the end, like a finger or a feather, and from the side it looks detached. On the sheet the skull itself rises into a broad wave that sweeps back and curls over at the tip. Let it grow out of the helmet with a wide base, and taper only at the curl.
2. **Chest wave.** The blue band is closed at both ends and looks like a leaf laid on the plate. On the sheet it widens from the right ribs, passes the bead and runs on over the left shoulder. Carry the band and its two rims on to the shoulder, so chest, shoulder and back are one wave.
3. **Skirt.** In front the sweeps are two nearly straight bands crossing in an X at the waist, like a folded cloth. The sheet has broad, curved leaves that part from the center and end in rolling S-edges, one over the other. The back is closer. Bend the edges, let their width swell and thin, and drop the small crossing ends at the waist. The straight, pointed tips of the inner panels also want a curve. So to the question whether it reads as one wave: not yet.
4. **Knees.** Two large, round drops side by side. With the legs together they form one heart-like shape that is hard to overlook. Make them narrower and longer, flatter in the middle, and lead the lower tip into the shin.
5. **Shoulders beside Steel.** From behind and from the left the outline is its own. From the front the right shoulder, with three plates and straight lower edges, is still close to Steel's. Two plates with a clear S-edge would separate them.

**Small:** in casting at 4.4 s the plates of the far shoulder show as sharp points behind the back; a broken line runs above the waist band on the man in front; the tiny mark behind and the patch at the right hip in casting, as the notes say.

The set is at 20,400 triangles. Simpler inner panels could pay for the curves.

## Painted Steel with the closed armhole (284b99a)

Chopping, standing, run, casting and the two-handed slash, 12 views on each body, next to the previous painted version. **Passes on both bodies. The painted Steel is again complete for Collin's look in the game.**

![Painted Steel, armhole](steel_painted_arm.jpg)

- **Armhole:** before, one looked through it on to pale inner surfaces and the ground. Now there is dark mail behind it, in the same paint as the shirt.
- **Plate sides under the shoulder:** the flat patch with the dark edge on the backplate at 0.7 s is gone. The faint soft shadow that remains reads as a shadow.
- **Standing:** unchanged to the eye from the front, back and both sides. Between 0.01 and 0.2 percent of each picture differs clearly, along the edges of the armhole.
- **Flicker, man:** the same as before in all eight tests that finished (for example 2.19 against 2.19 when walking at the default camera). The slightly coarser texture on the torso makes no difference there. The program crashed before the near run and before the woman's tests, so for the woman flicker is not measured.

## Raised arm: pass withdrawn (4c33b13 and 284b99a)

**I passed the new panel behind the armhole too early, on the untextured plate sets and on the painted Steel. In casting it comes through the shirt on the man.** The movement thread found it; the texture thread confirmed it. I had looked at casting only once, at 2.4 s and from further away, and wrote that it looked right.

![Panel in casting at 1.2 s, man](raised_arm_casting.jpg)

Checked again in casting at 0.8, 1.2 and 2.4 s, from the front and from 30 degrees to the side, both bodies:

- **Man, all five sets** (Steel, Iron, Copper, Cinderbrand, Stillsilver): a dark, sharp-edged patch in the open right shoulder at 0.8 and 1.2 s. At 2.4 s a small dark mark remains on Cinderbrand and Stillsilver, and a dark edge on Steel.
- **Woman:** clean on Steel and Iron. On Copper, Cinderbrand and Stillsilver dark edges show in the same place, less clearly.
- The version before had clean mail there, so the change caused it.

**To fix:** the panel must stay behind the shirt when the arm comes forward, and still close the hole when the arm goes up. The fault is in the shape, not in the paint. The passed standing looks of these sets are not affected.

**Next check, on every set with the panel:** casting at 0.8, 1.2 and 2.4 s from the front and from the side, chopping at 0.7 to 0.9 s, and standing, both bodies.

## Raised arm, round 2, nine sets (80f4f70)

Casting at 0.8, 1.2 and 2.4 s close up from the front, at 1.2 s from the side, chopping at 0.7, 0.8 and 0.9 s and standing, both bodies, on all nine sets.

![Raised arm, round 2](raised_arm_2.jpg)

**Steel, Iron, Copper, Cinderbrand and Stillsilver pass.** The dark patch in casting is gone on both bodies, and the armhole stays closed in chopping. The thin dark crease in the shirt at 2.4 s remains and is small. The painted Steel can now be repainted on these shapes.

**Homespun, Ridge wool, Goat leather and Riverwarden pass, with an open point.** The hole is closed, casting shows nothing new, and the men look clearly better than before. On the woman, the side still shows jagged, torn-looking edges under the raised arm: most on Ridge wool and Goat leather, less on Riverwarden and Homespun. These were there before the change. At game distance only a small dark spot remains on Ridge wool. Worth cleaning up when those torsos are next opened; giving the panel the same color as the cloth beside it will help too.

I did not look at mining or at the overhead pose, where the notes name specks of skin on Riverwarden.

## Stillsilver, round 2 (80f4f70)

Both bodies next to the sheet, standing and in 23 views in movement. **The chest wave, the front of the skirt and the right shoulder are solved, and the set now has its own flowing look. Three points are left.**

![Stillsilver, round 2](stillsilver_2.jpg)

- **Chest wave: solved.** It runs past the bead over the left shoulder and is taken up on the back. It is the best part of the set.
- **Skirt, front: solved.** The leaves part from the center with S-edges.
- **Right shoulder: clear enough.** Two plates with an S-edge; from the front it is no longer Steel's.

**To fix:**
1. **Crest.** The wide base is right, but the tip now hooks backward and down like a nightcap. From behind the dark underside of the hook looks like a bird on the helmet, and from the front only a round knob is left. On the sheet the wave climbs from the right, leans to the left and curls upward, so it is seen from the front. Shorten the overhang, turn the tip up and to the side, and let the blue band run into it.
2. **Ends at the hips.** In front, the leaves end at the sides in several thin, hanging strips, clearest on the man beside the hands. From the front they look frayed. Join them to the sweeps from behind, or let them end in one broad curve.
3. **Knees, man.** Better on the woman, where two long drops can be told apart. On the man they are still wide and pressed together into one round shape. Narrow them as on the woman and leave a gap.

Small: in casting at 4.4 s thin points of the far shoulder still show behind the back on both bodies, although the notes call them gone; small white flecks on the band near the left shoulder; the mark at the back of the waist.

## Skirl, round 1 (c6ea87c)

Both bodies next to the sheet, untextured, standing and in 16 views in movement. **A very good first version. The pale blades and the open, cut-away hips give it an outline no other plate set has, at game distance too. Four points before it passes.**

![Skirl, round 1](skirl_1.jpg)

**What works:** blades on arms and shins, hip plates with their pale edge and slots, the split tail, the face with its keel, the narrow knees. The blades stay clear of the helmet, and the armhole is closed in chopping and clean in casting.

1. **Crest.** From the side it is a low, rounded comb that is cut off almost straight behind, like a rooster's comb. On the sheet it is a tall, pointed spearhead. Let the back edge sweep up to a sharp tip that leans back, and make it taller above the crown. It should also be a little thicker at the base, because from the front it is only a thin line.
2. **Shoulder blades.** They lie on the cap like loose leaves with a round, separate base. On the sheet the horn runs along the inner edge of the cap and rises out of it. Give them a long base that follows that edge and let them grow from the metal, as those on the arms do.
3. **Chest ribs.** Raised ribs are fine in principle, but these are thin, uneven and slightly kinked, so they look like scratches. In the run at 0.1 s they break up into a jagged line across the belly, on both bodies. Make three clear, wider ribs of even curve that taper at both ends, and end them above the bend of the waist.
4. **Waist, man.** The brief asks for the slimmest waist of the plate sets. On the man the chest plate goes down almost straight, like a barrel. Draw in the sides toward the belt; the woman is right.

**The modeling thread's questions:** the crest is not tall or pointed enough yet (point 1). Standing ribs are fine (point 3). The steeper cut at the hips is good and helps the outline. Leaving out the horn at the temples follows the brief, and I don't miss it.

There is room for this at 17,100 triangles.

## Painted Steel torso, round 2 (a5541d9)

Casting at 0.8, 1.2 and 2.4 s, chopping at 0.7, 0.8 and 0.9 s and standing, both bodies, partly from very close. **Casting and standing pass on both bodies. One point is left in chopping, on the man.**

![Painted Steel torso, round 2](steel_painted_arm_2.jpg)

- **Casting: solved.** The dark patch is gone at all three moments. The thin crease in the shirt is small and older than this change.
- **Standing:** looks as it did when the set passed.

**To fix:**
1. **Chopping, man, from behind on the right.** The panel now ends lower, and above it a pale, gray-brown surface with smeared texture shows in the armhole, from 0.7 to 0.9 s. It is brighter than the mail beside it, so the armhole looks open again, though no ground shows. On the woman only a narrow strip of it is visible. The previous version had dark mail there. I missed this when I passed the shape, because the unpainted surface is nearly black.

If that surface has its own place in the texture, painting it as dark as the mail in shadow would be enough. Otherwise the panel has to reach a little higher at the back while staying low in front.

The set can be used for game pictures of standing, walking and casting now. Flicker was not measured on this version.

## Painted Steel torso, round 3 (4e8e251)

Chopping at 0.7, 0.8 and 0.9 s, casting at 0.8, 2.4 and 4.4 s, running at 0.1, 0.3 and 0.5 s from behind, and standing, both bodies. **Passes on both bodies. The raised-arm fix is now finished for Steel, in shape and paint.**

![Painted Steel torso, round 3](steel_painted_arm_3.jpg)

- **Chopping: solved.** The pale surface is now dark, and the armhole looks like shadow inside the armor, close up and at game distance.
- **Casting and standing:** as before.
- **Running:** the arm still shows its rings.

Small, no new round needed: in the run at 0.5 s, from behind, the repainted patch at the back of the armpit is a warm brown without rings beside the blue-gray mail. If the torso is opened again, shift that dark tone toward the mail's cool gray. The small pale flap at the right edge of the armhole at 0.9 s remains.

Flicker and the movement test were not repeated; only paint changed.

## Stillsilver, round 3, and Skirl, round 2 (eb74b77)

Both bodies next to the sheets, standing and in 22 views in movement each, including kneel, crouch and overhead. **Both are close: one point left on each.**

![Stillsilver, round 3](stillsilver_3.jpg)

**Stillsilver.** The hip ends close in clean curves; with the legs apart small steps remain at the outer edge, which is fine. The man's knees are solved. The crest is right from the front and from behind, where the wave leans to the side and the blue band runs into it.

1. **Crest from the side and at an angle.** There it is a round ball on top of the skull, like a bun, and casting at 1.2 s shows it as a knob. Stretch the wave along the head: let it start low near the brow, rise to its highest point behind the crown and run out toward the nape, so that it is a long swell from the side. Keep the front view as it is.

![Skirl, round 2](skirl_2.jpg)

**Skirl.** The crest is solved and makes the set easy to recognize. The ribs stay clean in the run. The man's waist is drawn in enough.

1. **Shoulder blades.** The long base on the cap is right, but the free tip now lies almost level and points sideways, so from the front they look like small bull horns. On the sheet and in the brief they rise. In round 1 the tip was higher and cleared the helmet in every moment I looked at. Keep the new base and lift the tip again, leaning it back, not inward. About the height of round 1 is enough.

Optional: the three ribs now stand apart like separate notches, shortest on the woman. If their lower ends come closer together, they will read as one fan.

**Casting at 2.4 s from behind, both sets.** The opening is closed with dark cloth and is no larger than I would accept: painted Steel has a similar one, broken up by its straps, and it lasts only a moment. No more shape work is needed. It looks like a hole now because the unpainted cloth is nearly black. When these sets are painted, that cloth must be readable mail, not black, and I will check this moment again.

**Kneel, crouch and overhead:** the front cloth and hip plates fold up over the thighs, as noted before. Overhead is clean on both.

Left as small: the shoulder points at 4.4 s and the flecks on Stillsilver's band; the small tip of Skirl's blade beside the collar at 1.2 s.

## Stillsilver, round 4, and Skirl, round 3 (3aeefc8)

New helmet on Stillsilver, new torso on Skirl. Both bodies standing, close up and in casting; Skirl also in the run. **Both pass untextured, on both bodies.**

![Stillsilver round 4 and Skirl round 3](stillsilver_4_skirl_3.jpg)

- **Stillsilver:** from the side the crest is now one long swell that runs out toward the nape, and the front view is kept.
- **Skirl:** the blades rise from the cap and lean back, and they read as fins at game distance. The ribs stand closer together.

Small, not blocking: Skirl's blades bend twice, so from the front they still have a little of a curved horn; a straighter edge would be cleaner if the torso is opened again. On the man a small tip shows beside the collar in casting at 1.2 s. The woman's outer ribs are short.

To recheck when painted: both sets in casting at 2.4 s from behind.

## Mirewrought, round 1 (3aeefc8)

Both bodies next to the sheet, untextured, standing and in 16 views in movement, and the man beside Iron, Steel and Copper. **The idea is right and the set is not a reworked benchmark: level layers, low head without a collar, big belt and stepped skirt belong to no other set. It is still too light and too soft for "thick layers like cut peat". Five points.**

![Mirewrought, round 1](mirewrought_1.jpg)

1. **Tiers are too thin.** On chest, belly and skirt the steps are little more than narrow raised lines, so the torso looks like ribbed or quilted cloth. Make each lower edge a thick, blunt lip that stands out clearly from the plate below, and let each tier be visibly wider than the one above. Fewer, thicker steps are better than more. This matters most.
2. **Helmet.** To the question: yes, the upper terrace reads as a lid. Its edge is a level line all the way round. Lower the dome, make the step a thick soft ledge, and let it slope down to the back. At the side the brow and the rear tiers end against each other in a cut corner; let the brow ledge run into the first rear tier.
3. **Weight at the bottom.** Beside Iron the boots are narrower and rounder, although they should be the widest of all. Make them wider and flatter, with a thick square sole as on the sheet, and the ankle cuffs clearly thicker. The knees are flat bands that join into one wide panel when the legs are together: make the lower plate wider than the upper one with a real step between them, and leave a gap in the middle.
4. **Stone.** It is a flat plate with a frame and looks like a luggage tag. It should be a thick, blunt block with uneven edges on a leather loop.
5. **Armhole.** Each tier ends there with its own edge. In chopping, and in casting at 2.4 s, these edges bunch up into torn-looking points, on both bodies. Let the tiers end in one common, smooth border.

**Good already:** shoulders, wide low neckline, forearms with their heavy cuffs, the skirt from behind, the plain iron buckle.

**Triangles:** 20,850 is acceptable for now. Fewer tiers and one common armhole border should bring it down.

Small: the shoulder points at 4.4 s and the terraces folding in the kneel, which I did not look at myself.

## Mirewrought, round 2 (a2f796e)

Both bodies next to the sheet, untextured, standing and in 20 views in movement, boots beside Iron. **Passes untextured, on both bodies.**

![Mirewrought, round 2](mirewrought_2.jpg)

- **Tiers:** two thick, blunt steps on the chest and three on the skirt, clearly visible at game distance. The torso now looks like stacked plates and no longer like cloth.
- **Helmet:** the dome slopes to the back and the brow runs into the rear tier. From the side it is now one of the best plate helmets.
- **Boots:** wide, square and flat on a thick slab. By eye the sole is about as broad as Iron's and flatter; I did not measure it.
- **Knees:** a real step and a narrow gap.
- **Armhole:** one border front and back, no more torn points in chopping on the man; on the woman the front tiers still overlap a little at 0.7 s. Casting is clean.
- **Bow, two-handed slash and overhead:** clean on both bodies. In the kneel the terraces stand up over the thigh, as on the other sets.

Small, for the next time the torso is opened: the stone narrows downward and has a pale top inside the loop, so it looks a little like a small bucket. Make it widest at the bottom, as on the sheet.

## Small changes to four sets that had passed (0a8cb9f, 7491bdf)

- **Skirl and Stillsilver, legs:** in the run at 0.1, 0.3 and 0.5 s from behind nothing shows through the plates, on both bodies. Standing looks right. On Stillsilver a small dark nick shows on the hip plate at 0.5 s.
- **Homespun and Goat leather, torso:** no loose flap under the raised arm in chopping, and standing and running look right. The ragged edges at the woman's side remain open on Goat leather.

All four still pass.

## Ashsteel, round 1 (dd75313)

Both bodies next to the sheet and the man beside Steel, untextured, standing and in 20 views in movement. **A strong first version. The upper body is recognizable at once; the lower body does not reach that level yet. Four points.**

![Ashsteel, round 1](ashsteel_1.jpg)

**What works:** the towers. They stay clear of the helmet in casting at 0.8, 1.2, 2.4 and 4.4 s, two-handed slash, block, chop, bow and overhead, on both bodies. The jutting brow, the open standing collar, the six-sided forearms and buckle and the single seam are right too.

1. **Knees and top of the shins.** The knee is a small, separate lump that looks like a stone lying on the leg, and it tilts away from the shin when standing. Make it a large, upright wedge with a clear ridge line above and below its flat front, wide enough to cover the knee, and let it overlap the collar plate on the shin. The shin's top edge stands far off the leg at the outside and back, so one looks into an empty tube; bring it closer.
2. **Front of the skirt.** The strips narrow like leaves, and the middle plate folds around the thighs, so its seam bends when standing with the legs together. That looks like pleated cloth, against "nothing curves". Give the strips straight parallel sides and square or six-sided ends, and make the middle plate one stiff, flat plate that follows the hips more than the thighs. The sides and back are better.
3. **Boots.** The toes are round and soft, like shoes with straps. Make a wedge toe of a few flat planes, lifted slightly, on a square sole.
4. **Clean planes.** On the upper chest, at its sides and around the helmet's crown the shading runs softly from one plane into the next, more on the woman, so the surface looks dented. Give each plane its own hard edge, as on towers and forearms.

**The modeling thread's questions:**
- *Casting at 1.2 s:* acceptable. The corners show as small points beside the seam for a moment and cannot be seen at game distance.
- *Outline against Steel:* far enough. The towers and the brow separate them at once, from the front and from behind.
- *Knees:* blunter is right, but see point 1.

The higher towers are fine. In the kneel the thigh stands bare, and the dark nick on the rear plate at 0.5 s in the run is small; both can stay. At 11,200 triangles there is ample room.

## Ashsteel, round 2 (cc8d215)

Both bodies, untextured, standing from all sides and in 8 views in movement. **Passes untextured, on both bodies.** The lower body now matches the towers, and the set looks cut from stone from head to foot.

![Ashsteel, round 2](ashsteel_2.jpg)

- **Planes:** hard edges on chest, belly, back and skull, on the woman too. This is the biggest gain.
- **Skirt front:** straight strips with six-sided ends; the middle plate is flat and its seam stays straight when standing and walking.
- **Boots:** a clear wedge toe on a square sole.
- **Knees:** large, ridged and joined to the shin when standing apart and walking. The shin top lies closer.

Small, no new round needed: standing with the legs together, the bent knee still turns and sinks into the shin collar, so close up it looks a little like a loose stone. The dark nicks on the rear plate at 0.5 s in the run remain.

I did not repeat kneel, crouch, overhead and bow on this version.

**Mirewrought torso (same commit):** still passes on both bodies. The back is clean in casting at 4.4 s, and the stone now reads as a hanging block.

## Hollowglass, round 1 (8dabced)

Both bodies next to the sheet, untextured, standing and in 21 views in movement. **The idea carries: one broken side, one plain side, readable at once at game distance and like no other set. The glass and the plain steel both need one more pass. Three points.**

![Hollowglass, round 1](hollowglass_1.jpg)

**What works:** the uneven outline, the narrow Y of the helmet, the lopsided skirt with its torn tails, the metal lips around the shards, the plain boots.

1. **Glass.** To the question: it reads as neither broken glass nor polished stone, but as a cut gem or folded paper, because every piece is a fan of similar triangles around a peak. In the run the shoulder looks like a many-sided ball. On the sheet each piece is a thick slab: one or two broad, almost flat faces, a clear beveled rim, and long pointed ends. Build it that way, with a few uneven bites and one or two sharp breaks in the edge, no center peak. The chest shard should be longer and more blade-like. The tip on the back is a small lump now; make it a real sharp point.
2. **Knees.** The left glass is a flat shield with a notched top that stands in front of the leg; from the side and in the run it floats. Wrap it around the knee and set it into a strap or metal lip. The plain right cap sinks into the shin cuff when standing.
3. **Plain steel.** To the question: it is empty rather than quiet, and chest and back look inflated, like a padded shirt. The brief asks for smooth and *severe*. Without adding ornament: a soft center ridge, a clear break under the chest, firm sides toward the waist, a center line down the back, and the slim ridge on the helmet, which I cannot see in the views from behind and from the side.

**The modeling thread's other questions:**
- *Left shoulder higher:* yes, keep it. It is the main feature of the outline.
- *Casting at 1.2 s:* acceptable. The glass lies over the end of the chest shard for a moment and does not look like a fault.
- *Mail gap in front:* fine; paint will fill it.

## Ashsteel, longer front strips (same commit)

Still passes on both bodies. In the run the strips follow the thigh and the middle plate stays flat; standing looks as before.

## Deepwrought, round 1 (23355f8)

Both bodies next to the sheet and the man beside Mirewrought, untextured, standing and in 25 views in movement. **A good base with its own outline: square helmet with its bar, level shoulders, square keys. It is clearly apart from Mirewrought. The masonry idea is not strong enough yet on the torso. Four points.**

![Deepwrought, round 1](deepwrought_1.jpg)

**What works:** the helmet, the square forearms and wrist keys, the knees with their raised square, the shoulders seen from the side, the rear wall with its gap.

1. **Chest and back.** To the question about the joints: not large enough. In front there are only small tabs at both sides, the middle is a plain line, and at game distance the joint disappears. Make two or three large teeth across the whole width, the middle one the largest, with a step deep enough to throw a shadow. The upper chest is also round and inflated; square it off with a flat front and chamfered sides, so that it looks like a block. The same for the back joint. The joints on elbow and shin band are fine as small echoes.
2. **Shoulders from the front and back.** From the side the block is right. From the front and above all from behind it is a large blank face with a rounded top, like a cushion. Give it a level top edge with a hard chamfer there too, and carry the raised step around to the front and back faces. Leaving out the step in the lower edge is right. The purple sleeve beneath shows as an uneven torn triangle; let it follow the block's lower edge as an even band.
3. **Boots.** To the question: not blocky enough. The top slopes down to a thin front edge, like a wedge, which is Ashsteel's shape. Make a tall, blunt toe with a vertical front face and a thick sole, as on the sheet.
4. **Skirt, outer edges.** The sides end in many small steps on top of each other, which look frayed from the front. One large step per corner is enough.

**Casting at 1.2 s:** the shoulder swallows half of the brass key, on both bodies. It is short, but the key is the brightest spot of the set. Set the key flatter into the plate, or a little higher, if that helps. Not a condition for passing.

Small: the notch at the top of the forearm shows as a dark window when standing; close it behind.

At 10,500 triangles there is ample room.

## Hollowglass and Deepwrought, round 2 (8c4d513)

Both bodies, untextured, standing from all sides and in 11 to 12 views in movement each. **Both are much better, and one point is left on each.**

![Hollowglass, round 2](hollowglass_2.jpg)

**Hollowglass.** The glass is solved: thick slabs with broad faces, a slanted rim and long points, and the shoulder no longer looks like a ball in the run. The chest shard is the center of the set, and the point on the back explains it. The knee sits in its cup and wraps round the leg.

1. **Plain steel.** The question was whether the ridge and the line carry: they don't. From behind I see neither the helmet ridge nor the line on the back, close up or at game distance, and the chest ridge only as a faint fold. The chest is still round like a padded shirt, on the man most of all. Use real planes, not a soft crease: two broad, nearly flat front faces meeting in a visible center edge, firm sides, and the same on the back and along the helmet's crown. On the woman the break under the chest also pinches into two small points beside the shard; let it run through evenly.

![Deepwrought, round 2](deepwrought_2.jpg)

**Deepwrought.** All four points are solved. The three teeth run across the whole chest and back and can be seen at game distance, the shoulders are blocks from every side, the boots are blunt and heavy, and the skirt edges are calm. It now looks built, like masonry.

1. **Casting at 2.4 s, front.** Beside the right armhole loose pieces of the chest plate's edge show on top of the dark shirt, like scraps, on both bodies and most clearly on the woman; also at 2.8 s. The arm's cloth covers the rest of the plate. Pull the plate's front armhole edge in or let it follow the chest more than the arm, so that it is either fully in front or fully hidden.

The shoulder over the brass key at 1.2 s is acceptable now; only a small corner shows.

I did not repeat kneel, bow, block and overhead on these versions.

## Hollowglass and Deepwrought, round 3 (bd84d28)

![Hollowglass and Deepwrought, round 3](hollowglass_deepwrought_3.jpg)

**Hollowglass passes on both bodies.** The chest now has broad flat faces with firm sides and reads as severe plate beside the glass. The center edge shows on the back and down the helmet in the game's test light, though faintly on this dark metal, so the paint should give those edges a light touch. The break under the chest runs through evenly on the woman. I looked at casting at 1.2 and 2.4 s from the front, chopping at 0.7 s and the run, and saw no body through the shirt; I did not look for the one reported point from other sides.

**Deepwrought passes on both bodies.** The scattered scraps in casting are gone. What is left at 2.4 s is one narrow strip of plate beside the man's shoulder and a small chip at the lower armhole on both. That is small and short; worth closing if the torso is opened again.

## Dawnmetal, round 1 (bd84d28)

Both bodies next to the sheet, untextured, standing and in 24 views in movement. **The idea is right and has its own outline: long forms, no rims, one pale line. A set this plain has nowhere to hide faults, and four points show.**

![Dawnmetal, round 1](dawnmetal_1.jpg)

**What works:** the helmet with its line, the long forearms, the shins with their fork, the hip plates in the run and from the side, the fork on chest and back.

1. **Chest.** To the question whether it is calm or inflated: calm on the woman, inflated on the man. His chest is an even barrel from collar to waist. Without adding detail, give it a form: fullest at chest height, a long hollow toward the waist, and a very soft center ridge under the line, as the sheet suggests. The line must also stay straight in ordinary movement. It bends to the side above the waist in the walk, not only in the run, and it is the first thing one looks at. Spread the bend over a longer stretch or let the front plate move as one piece.
2. **Armhole and shoulder edges.** The plate's edge is ragged, and dark cloth breaks over it in torn flaps: standing from behind, casting at 1.2 s, and casting at 4.4 s, where it covers the end of the pale line. On the man at 1.2 s a thin edge also stands off beside the armhole like a wire. This needs a clean curve and cloth that stays beneath it.
3. **Hips from the front.** They look unfinished. The small oval sits above a large dark gap, and on the man the mail strip beneath hangs as a stiff, blocky flap. The brief names the remedy: bring back a second hip plate, long and smooth, that narrows the gap. Or let the front oval run clearly longer. The mail should lie as one smooth surface.
4. **Toe.** To the question about the seam: it stands open with a wavy, broken edge, and the tip has a flat patch cut into it. The foot is also broad and round where the brief asks for slim. One smooth plate over the whole shoe, without a seam, suits this set best.

Small: the back of the collar has a dark notched opening beside the shoulder, seen from the side.

The kneeling fold over the raised thigh is acceptable; that pose is rare.

## Dawnmetal, round 2 (86607a8)

![Dawnmetal, round 2](dawnmetal_2.jpg)

Both bodies, untextured, standing and in movement. **Three of the four points are solved, and one small part of the third is left.** The chest has a form now, full above and hollow toward the waist, and the line stays almost straight in the walk. The back plate has a clean edge, the shoe is one smooth form, and the longer front plate gives the hips a finished look.

1. **Mail under the front plate, on the man.** With the legs together, as he stands in the game, it still hangs as stiff, overlapping blocks. It looks smooth only with the legs apart, as in the modeling pose. On the woman it is flatter but ends in a square corner. Make it one surface that lies against the thighs, or leave it out, since the trousers beneath are dark already.

The nick at the woman's armhole at 4.4 s and the bend in the run are small and short; I accept them as open remarks. I did not repeat the overhead pose, where the notes say the woman's shoulder caps pass through the back plate.

**Hollowglass** still passes with the changed trousers on the woman, seen standing and in the run.

## Fell stag, round 1 (86607a8)

Both bodies next to the sheet, untextured, standing and in 22 views in movement, with the hood beside Ash hound's. **A good coat with a clear idea: laced front and spine, one horn, long tails that lift in the run. What the sheet lives from, the sharp swept points, is still too round. Five points.**

![Fell stag, round 1](fell_stag_1.jpg)

**What works:** the bodice with its narrow panels, the lacing, the horn on the scarf, the coat from the side and in the run, the plates on forearms and shins, and drawing the bow.

1. **Cape.** To the question about the corners: not sharp enough. It is a smooth bell with an almost level hem, and when standing the corners disappear beside the arms. On the sheet two long points stand out over the arms, and the hem rises steeply between them, in front and behind. The crossing at the back is only a line on a flat surface; make it a real overlap with a few broad folds that run from the throat to the points.
2. **Coat from the front.** When standing it reads as a plain round skirt. The outer corners are rounded and the tails hide behind the legs. Give each outer corner a real point and let the front edge sweep back in one long curve, so that the points show beside the shins from the front as well. The brief lets the back view decide the length, and that still holds.
3. **Hood.** To the question whether it is distinct from Ash hound's: no. From the front and side it is nearly the same round hood in another color. Make it taller and narrower, with the brow drawn forward to a point and flatter, more angular sides. The crown also ends in a small blunt notch, and there is a dent at the back of the head.
4. **Neck.** Between scarf and throat a brown collar stands off with dark gaps around it, and in casting at 0.8 s it shows as loose dark strips. Let the scarf close around the neck, as on the sheet, and drop the collar.
5. **Chopping.** Large ragged pieces of dark cloth hang under the arm on both bodies. It is a common action and seen from close by, so this needs fixing. The shirt showing in the overhead pose is acceptable.

Small: on the woman two dark slits show in the bodice seams on the chest. Leaving out the instep plate is fine.

## Dawnmetal, round 3, and Fell stag, round 2 (90648ca)

![Dawnmetal and Fell stag](dawnmetal_3_fell_stag_2.jpg)

**Dawnmetal passes on both bodies.** The front plate now ends over plain dark trousers, clean with the legs together, in the walk and in the run. The kneeling fold remains, as accepted.

**Fell stag passes on both bodies.** All five points are solved: the cape has two long points that carry at game distance, the coat shows its corners beside the shins, the hood is tall and drawn forward and no longer Ash hound's, the scarf closes the neck, and the armhole stays clean while chopping. To close before painting:

- The dark tab above the knot. It sits in the middle of the chest and looks like a hole when seen close by, on both bodies.
- The broad folds on the cape are barely visible in the shape; the cape still looks smooth. The paint can carry them.
- The two dark slits in the woman's bodice seams did not stand out in this round's pictures.

## Tarnish serpent, round 1 (90648ca)

Both bodies next to the sheet and beside Stillwater serpent, untextured, standing and in 20 views in movement. **It is a family of its own: wide level bands, a broad belt, heavy and low. Nobody will take it for a recolored Stillwater. But the plates look padded, like cushions, where they should look like horn. Five points.**

![Tarnish serpent, round 1](tarnish_serpent_1.jpg)

**What works:** the band idea on front and back, the wide belt, the folded cloth, the skirt slabs with their cut corners, the wrapped forearms, drawing the bow.

1. **Shoulders.** To the question whether they are flat and square enough: no. They are round balls that look like sports pads, most of all in the run on the man. Make two broad plates that lie almost flat over the shoulder, each with a nearly straight lower edge and blunt square corners, the upper one clearly stepped over the lower.
2. **Plates in general.** Chest bands, shin cuffs and ankle bands are puffed with rolled edges. A belly plate is one firm layer: a slight curve across, a crisp lower edge about 8 mm thick, and a clear shadow step onto the next one. The third step above the belt disappears, because it lies level with the body; let it stand out like the other two. The cuff below the knee should be a broad slanted plate and not a roll.
3. **Front bands in walk and run.** They tilt far to the side with the leading leg and look like wrapped cloth. The level bands are the idea of this set and walking is its most common movement, so please fix it. Let them follow the hips, with only the lowest one giving way a little.
4. **Hood.** To the question whether it is distinct: only the ridge is. The shape is the same round hood as on other ranged sets, and the ridge ends in a small stub on the crown. The brief has the answer: two large firm shells that meet in a center ridge, lower and flatter, with a thick stepped edge behind that stops short of the neck cloth.
5. **Loose ends in movement.** The red collar straps end in the air; when casting and chopping they stick out like tags. Fix both ends to a plate. While chopping, ragged dark cloth hangs under the arm, clearest on the woman; the fix used on Fell stag should work here.

Small: from behind in the run a dark slit opens in the woman's green skirt cloth.

## Crowns seen from above, all 21 head pieces (63f8d8c)

The movement thread found small holes at the top of three helmets that I had passed. I had never looked from above. I then checked all 21 head pieces on both bodies with the head bowed and the skin marked pink, from the front, side and back, and the hoods once more from further away.

![Crowns with holes](crowns.jpg)

**Holes at the crown, seven sets, on both bodies:**

- Steel and Dawnmetal: a pinhole. Copper: a thin gap around the top rivet. These three are the movement thread's finds; I see Steel's and Dawnmetal's in my pictures too, but did not look closely enough at Copper's rivet to confirm it.
- **Stillwater serpent: the largest one**, at the front end of the pale seam. It is in the painted version as well, as is Steel's.
- Ash hound: openings on both sides of the center seam. Tarnish serpent: the same beside the ridge. Fell stag: a pinhole at the tip.

The game's camera looks down on the figure, so these need closing. The likely place is where the panels meet in one point: close it with a small cap or join the points. **Steel, Copper, Stillwater serpent, Ash hound, Fell stag and Dawnmetal keep their pass for everything else, with this open.**

**Also:** Goat leather has a small gap above the middle of the brow trim, on both bodies.

**No hole seen at the crown:** Iron, Cinderbrand, Stillsilver, Skirl, Mirewrought, Ashsteel, Hollowglass, Deepwrought, Boarhide, Goat leather, Homespun, Ridge wool, Riverwarden linen and Echohewn.

**Only in the bowed pose:** skin at the back of the neck, on the woman in Copper and in most hoods. The pose is extreme. If a head piece or collar is opened anyway, Copper on the woman is the one worth closing.

From now on every review includes this view.

## Closed crowns (f3b275c, painted heads 9a6fac0)

I looked at all seven again with the head bowed and the skin marked, on both bodies. **All seven are closed**, and so is Goat leather's gap above the brow. **The painted Steel and Stillwater serpent heads pass** with unchanged paint; standing and in the run they look as before. The pale seam ending in a point suits Stillwater, and the 0.6 mm ring at the tip cannot be seen at any distance in the game. Both can stay.

**One new fault: Dawnmetal.** Closing the hole left a small star-shaped crease beside the pale line at the crown, on both bodies, visible from above. On this set the smooth surface is everything, so please smooth the shading there. Dawnmetal's pass otherwise stands.

## Tarnish serpent, round 2 (f3b275c)

![Tarnish serpent, round 2, and crowns](tarnish_serpent_2_crowns.jpg)

**Three of five points are solved, and most of the other two.** The shoulders are broad flat plates with square ends, the bands have crisp edges and three clear steps, the front bands stay level in the walk and the run, the straps are fixed, and the hood has its own outline from the side and behind.

1. **Hood, details.** On the man two dark openings show beside the ridge with the head bowed, large enough to see from the game's camera. On both bodies the brow trim sinks in and out of the shell and looks wavy when casting.
2. **Armhole while chopping.** Not solved. At 0.7 and 0.8 s the dark cloth under the arm still breaks into ragged pieces on both bodies, worst on the woman. Fell stag's build solved exactly this.

The slit in the woman's skirt did not show in the run.

## Ember-hardened hide, round 1 (f3b275c)

Both bodies next to the sheet and beside Fell stag and Ash hound, untextured, standing and in 22 views in movement. **A strong first version with its own character: dark lacquered plates in flat faces, iron pins, the cape with its six-sided pin. Four points.**

![Ember-hardened hide, round 1](ember_hide_1.jpg)

**What works:** the chest wedge, the hip plates in the run, the long forearm and elbow plates, the shin plates, the belt, casting and drawing the bow.

To the question about the **hood**: distinct enough. From the side and behind the flat faces set it apart from both others; only from straight in front are the three close, and there color and rim carry it.

1. **Trousers.** They balloon out below the hip plates and show a hard step around the thigh, so that they look like short breeches over a second pair. The sheet has plain trousers with a few folds. Bring them in close to the leg and remove the step.
2. **Cape from behind.** One large smooth bell that hides the whole back. Give it a few broad folds that run to the pin, and let it end in a clear point at the middle, as on the sheet, so that more of the back plates shows.
3. **Curled edges.** They are the one feature no other set has, and on the chest I cannot see them: the rims look like a cord laid on a flat plate. Lift the lower edges and above all the corners off the body so that they throw a shadow, by different amounts from plate to plate. The hip plates show the way already.
4. **Armhole while chopping.** Better than Tarnish serpent, but at 0.8 s an angular dark piece of cloth still stands out under the man's arm, and the woman's green cloth folds sharply.

Small: the bright slivers in the crouch and the dark spot at 0.8 s of casting are acceptable as open remarks.

## Tarnish serpent, round 3, and Ember-hardened hide, round 2 (973cd52)

![Tarnish serpent and Ember-hardened hide](tarnish_3_ember_2.jpg)

**Tarnish serpent passes on both bodies.** The brow trim runs evenly and the ridge covers the openings on the woman. To the question about the armhole: it is enough. The ragged pieces are gone; what is left is a few angular folds, dark on dark. One small dark nick remains beside the ridge on the man with the head bowed; please close it before painting.

**Dawnmetal:** the crease at the crown is gone, on both bodies.

**Ember-hardened hide: all four points are solved, and one fault is left.** The trousers sit close, the cape ends in a point and shows the back plates, the chest edges stand off the body, and chopping is clean.

1. **Right hip from behind, standing.** Bright slivers of one hip plate cut through the next one, on both bodies, clearest on the woman. I had accepted this for the crouch only. Here it shows in the pose seen most, and on one side, so please move those plates apart.

Small: the cape's outline has a sharp notch at the right shoulder from behind.

## Slag beetle plate, round 1 (973cd52)

Both bodies next to the sheet, untextured, standing and in 20 views in movement. **The right idea: swollen shells over black hide, and nothing else in the ranged class looks like it. The shells need to be larger, calmer and rounder. Five points.**

![Slag beetle plate, round 1](slag_beetle_1.jpg)

**What works:** the hood, the hip shells from the front, the forearm shells, the knees, the shins with their sweeping ridges, the wire, drawing the bow.

To the question about the **hood's outline**: distinct. The three ridges and the wide straight lower edge set it apart from Tarnish, Ember and Fell stag, and it does not look like an insect's head.

1. **Domes.** To the question: with the arms down and from the side, yes. From the front and in the open pose, no; there they are sloping leaves with a pointed lower corner. On the sheet they are the largest shapes of the set. Make them clearly bigger and evenly round, rising from under the neck cloth, with a round lower edge. The small shell beneath ends in several dark points that look torn; one plain rounded edge is enough.
2. **Ridges on the chest.** To the question: yes, they turn into a chevron. Two V shapes of even thickness with blunt ends lie on the plate like a badge. Let them grow out of one center ridge, thin out along the way and run up to the edge of the shell, so that they look like part of it.
3. **Wing cases.** This is the second strong view the brief promises, and it is not there yet. They are short, dented and uneven at the edge, and the ridges form a cross. Two long smooth shells from the neck cloth almost to the belt, a clean dark line between them, each with one or two long ridges running down.
4. **Hips from behind.** The three round shells look like bare buttocks, above all in the run. Make the center shell longer and flatter with a ridge down the middle, and let the side shells overlap it further out.
5. **Armhole in casting.** At 2.4 s the dark cloth on the man's chest breaks into sharp pieces, with a pale sliver between them. At 1.2 s the left dome pushes into the neck cloth on both bodies; test this again once the domes are larger.

With about 20,630 triangles it lies just above the provisional 20,000. The wire and the ridges are the places to save.

## Slag beetle plate, round 2, and Ember-hardened hide, round 3 (d0e0ca4)

![Slag beetle plate and Ember-hardened hide](slag_beetle_2_ember_3.jpg)

**Ember-hardened hide passes on both bodies.** The right hip plates now lie in clean steps, standing and walking, from four directions behind. I did not repeat the crouch.

**Slag beetle plate: four of five points are solved, and the set has become what the brief promised.** The domes are round bowls from every side, the ridges grow out of the chest shell, the wing cases give a strong back view, and the hips look like shells in the run as well.

1. **Armhole in casting, man.** At 1.2 s black cloth teeth cut across the light dome, and at 2.4 s torn cloth points with pale slivers remain on the chest. This is in plain view from the front. The woman is acceptable at both times.

Small: from behind, two dark gaps show between the belt and the rear shells. While drawing the bow and at 0.8 s of casting, a dark area with a sharp edge covers part of the left dome. I could not tell whether it is a shadow or the sleeve coming through; please check.

## Volkhari flameward, round 1 (d0e0ca4)

Both bodies next to the sheet, untextured, standing and in 24 views in movement, with the head from above. **A set of its own: the only one built from a wrapped band, and close to the sheet from the front. Five points.**

![Volkhari flameward, round 1](volkhari_1.jpg)

**What works:** the crossing band from the front, the neck folds, the hood (closed at the crown), the sash in the walk and the run, the wrapped skirt from the front, the spiral on the boots.

1. **Left shoulder in casting.** To the question: yes, this blocks it. From 0.8 to 1.2 s the band and the cape layer cut through each other in large torn pieces on both bodies, and on the woman a spike stands out behind. Let one layer end under the other here, or give both the same weights at the shoulder.
2. **Band at the shoulder.** From the side it stands off the arm like a stiff collar, and in chopping there is open air between band and body. A supple band lies on the shoulder. Bring it down onto the cape and let it bend with the arm.
3. **Knot.** It looks like a ball in a ring. This is the center of the set. Make a flat, folded knot, with the band visibly going in and the long end coming out of it.
4. **Rolls at the forearms and below the knee.** They are as thick as fur cuffs. The brief asks for folded bands: flat, about a third of the thickness, with a visible fold. The forearms also show a dark open slit on the outer side.
5. **Skirt from behind.** Smooth, rounded tiers that follow the seat. The sheet has flat panels that overlap on a slant. Take that over, so that the diagonal lines continue around the back.

The marks on the cloth stay paint, and Collin has to approve them first.

## Slag beetle plate, round 3, and Ember-hardened hide, the longer front cloth (15588c4)

![Slag beetle plate and Ember-hardened hide](slag_beetle_3_ember_4.jpg)

**Slag beetle plate passes on both bodies.** The black teeth over the dome and the torn points on the chest are gone, and so are the gaps behind the belt. The dark area on the left dome that I asked about is most likely a shadow: close up from two sides the dome is one unbroken surface. Two small remarks can stay open: the straight dark edge on the man's chest at 2.4 s of casting, which the paint must not make lighter, and small dark cloth ends under the arm in chopping.

**Ember-hardened hide: the longer cloth is right, its movement is not yet.** The length suits the sheet, and no thigh comes through in the walk, the run or the lunge. But the pass of the set does not cover the new cloth, and it has one fault:

1. **Front cloth in movement.** The half over the raised thigh is pulled up on its own, with a hard step near the middle. In the walk at 0.7 s the hem has a square notch, clearest on the man; in the run at 0.1 and 0.3 s and in the lunge a square flap seems to lie on a second cloth, on both bodies. Players see this in every run. Spread the change from one thigh to the other over the whole width of the cloth, so that it lifts in one slanting fold.

At 0.5 s of the run its corner also lies over the buckle, on the man as the notes say; this should go away with the same change. The rest of the set still passes.

## Volkhari flameward, round 2 (15588c4)

![Volkhari flameward, round 2](volkhari_2.jpg)

**Three of five points are solved.** The knot is flat and folded with the long end coming out of it, the bands at forearm and knee are flat, and the skirt has slanted panels behind. Standing, the band now lies on the shoulder. The large tears in casting are gone on both bodies. Two points are left:

1. **Band in chopping.** From 0.7 to 0.8 s it still arches free over the left shoulder blade, with open ground to be seen between band and back, on both bodies, widest on the woman. Chopping is among the most repeated movements in the game, and the band is the whole idea of this set. Give it the weights of the cape beneath it there, or join the two behind the shoulder.
2. **Casting at 1.2 s.** On the woman a dark pointed end stands up in front of the band, and at the neck a small piece of the scarf pokes through it. On the man there is one dark hole in the band. All are in plain view from the front. End the thin lower layer further back under the band.

Small: from behind, a bright frayed edge shows on the left shoulder at 1.2 s, on both bodies. With about 20,470 triangles it lies just above the provisional 20,000; the bands on the boots are a place to save.

## Volkhari flameward, round 3 (eca4fa3)

![Volkhari flameward, round 3](volkhari_3.jpg)

**Passes on both bodies.** In chopping the band now follows the back; on the woman a narrow slit is left near the neck at 0.8 s, which is acceptable. In casting at 1.2 s the hole in the man's band and the dark pointed end on the woman are gone.

To fix before painting, small:
- Casting at 1.2 s, woman: I still see a corner of the scarf coming through the band at the neck, from 0 and from 40 degrees. The notes say it is gone.
- Casting at 0.8 s: the band's edge at the left shoulder is uneven, with a short dark slit on the woman.
- The light corner on the left shoulder from behind at 1.2 s, both bodies.

The marks on the cloth still wait for Collin.

## Ember-hardened hide, front cloth, second version (eca4fa3)

![Ember-hardened hide and Ashsteel](ember_5_ashsteel_front.jpg)

**Enough on the woman, not yet on the man.** The walk and the lunge now lift in a slant on both. On the woman the run shows only a small step in the hem.

1. **Man, front cloth.** At 0.1 s of the run a narrow square flap still hangs beside the raised thigh, apart from the rest of the cloth. Standing, the cloth is pinched to a narrow strip with a step in the hem, while the woman's hangs wide and even. Build the man's the way the woman's is built, with the same width at the hem. That should solve both.

The corner over the buckle at 0.5 s can stay as an open remark; it lasts a moment and the arm covers it from most sides.

## Ashsteel, shorter front plate (eca4fa3)

To the question whether it hurts the outline: **yes, and I take back the pass for the front of the skirt.** On the sheet the long pointed center plate closes the skirt and carries the ember seam down to the thighs. Now a black wedge stands open below the belt, standing and walking, on both bodies, and the plates left and right of it end in unrelated steps. The run, the crouch and the lunge are clean, so the reason for the change is solved.

1. **Close the center again without the long plate.** Keep the short plate, and widen the inner plate on each side until the two meet below it in the middle, each following its own thigh. Cut their lower edges on a slant, so that together they form the sheet's point. The gap between them then opens only when a leg is raised.

The rest of Ashsteel still passes.

## Ember-hardened hide and Ashsteel, last look (1388e704)

![Ember-hardened hide and Ashsteel](ember_6_ashsteel_front_2.jpg)

**Both pass again, on both bodies.**

- **Ember-hardened hide:** the man's cloth hangs wide and even when standing, and the square flap in the run is gone. Open remark: at 0.1 and 0.2 s of the run the hem ends in short steps beside the raised thigh, now about the same on both bodies.
- **Ashsteel:** the wedge below the belt is closed, standing and walking, and the two slanted plates bring back the sheet's point. Open remarks: at 0.3 s of the run an inner plate cuts across the short plate with a jagged edge, and the small step at the tip on the man when standing.

## Memorywarden wrap, round 1 (1388e704)

Both bodies next to the sheet, untextured, standing and in 24 views in movement, with the head from above. **The layout is right and it is clearly its own set: the only one that reaches the ground, with clay toggles and a banded hood. But the terraces, its main idea, get lost in the game's standing pose. Five points.**

![Memorywarden wrap, round 1](memorywarden_1.jpg)

**What works:** the stacked wrap from the front, the toggles, the crossed cloth, the double cuffs and dark wrappings with bare fingers, the belt, the walk. The hood is closed at the crown, and casting is clean from the front.

1. **Front panels when standing.** In the build pose they form three steps. In the game the legs stand together and the panels are squeezed into a thin pointed wedge, on both bodies, so that the lower two steps disappear. Most players will see exactly this view. Let the panels follow the hips and the middle between both legs, not each thigh, so that they keep their width.
2. **Skirt in the run.** At 0.5 s the front balloons into a round dome with dark ragged teeth, large on the man and smaller on the woman. From behind, the right hip bulges out and a torn strip shows beside it on the man. The kneel shows torn edges along the panels. The run is the most used movement, so this has to be clean.
3. **Terraces.** The skirt is nearly a smooth cone with lines around it. On the sheet each tier stands out clearly over the next and throws a shadow, and the bound edges are broad. Let every tier flare more at its hem, by at least the 2 cm in the brief and better 3 to 4, and make the ochre bands about half as wide again.
4. **Cape.** From the side and behind it is a smooth ball with an almost straight edge. The sheet has a heavy cloth with a clear blunt point in the middle of the back. Take over the point, flatten the shoulders a little, and let the lower layer stand off visibly.
5. **Hood.** Round like a helmet and drawn in at the bottom. The brief says wide and heavy: let it widen toward the lower edge, as the sheet's does from behind.

Small: the slit and dark cloth ends at 0.7 and 0.8 s of chopping, and the uneven left shoulder from behind at 1.2 s of casting.

## Ashsteel, front of the skirt (c085bf51)

**Confirmed, the pass stands on both bodies.** Standing and walking it looks as before, and in the run nothing rises through the belt or buckle any more. The uneven upper edge of the inner plate at 0.1 and 0.3 s of the run stays an open remark.

## Memorywarden wrap, round 2 (c085bf51)

![Memorywarden wrap, round 2](memorywarden_2.jpg)

**Three of five points are solved:** the tiers stand out from each other with broad bands, the cape has its blunt point and flatter shoulders, and the hood is wide at the bottom. The two points about movement are not solved in my pictures, and the run has become worse than in round 1.

1. **Front panels when standing.** The upper panel keeps its width now. Below it the side tiers of both legs still close over the panels: the middle one is a narrow strip, the lowest a thin wedge, and near the feet dark torn pieces show, on both bodies. Lay the panels over the side tiers all the way down, and let the inner edges of the tiers follow the middle as the panels do.
2. **Skirt in the run.** At 0.2 and 0.5 s the front is torn open over the raised knee, with large ragged holes and loose pieces of the bands, on both bodies. The notes say this is gone. I rendered the files of this commit, so please check whether the pictures were made with the same ones. From behind, the torn strip on the right side is still there too.

Small, as before: the slit in chopping, and the uneven left shoulder from behind at 1.2 s of casting.

## Cinderweave silk, round 1 (c085bf51)

Both bodies next to the sheet, untextured, standing and in 24 views in movement, with the head from above. **A set of its own: dark, tailored and drawn with thin orange lines; nothing else in the mage class is close. Standing and walking from the front it is already convincing. Five points.**

![Cinderweave silk, round 1](cinderweave_1.jpg)

**What works:** the fitted coat with its seams, the pin and the six-sided buckle, the pointed front panel, which keeps its width when standing, the walk, the pointed panel behind, the crown.

1. **Skirt in the run.** At 0.2 and 0.5 s the pleats and the front panel tear open over the raised knee, with ragged dark holes on both bodies. The same fault as on Memorywarden, so one solution should serve both, and Flaremoth and Firstlight after them.
2. **Shoulders.** The brief asks for flat, angular and sharp. In the game's standing pose they become two round, puffed layers, from the side almost a ball, with a few facets that look accidental. On the sheet the collar piece is small and flat, with crisp corners. Make it smaller and build it from a few clear planes with hard edges between them.
3. **Pleats.** They are what sets this family apart, and they hardly show: from the side and behind, the smooth side layers and the wide back panel cover them down to the last quarter. The sheet has them running from belt to hem. Make the side layers narrower and shorter, and show three open pleats on each side of the back panel, as in the brief. In the run the side layers also bulge like a hip pad.
4. **Hood.** Crisp and pointed in the brief; here smooth, round and drawn in at the bottom. Give it a sharp center edge and let it widen below.
5. **Cape in casting.** At 0.8 and 1.2 s the lower layer comes up through the upper one with a wavy edge, clearest on the man, and the left shoulder crumples on both bodies.

Small: on the woman one chest seam is broken by a red piece; short dark nicks on the collar piece from the side; the bands on the forearm are round like rope, where the sheet has flat leather; dark cloth ends in chopping.

## Memorywarden wrap, round 3 (5c84e30c)

![Memorywarden wrap, round 3](memorywarden_3.jpg)

**Passes on both bodies.** Standing, all three front panels lie over the side tiers and keep their width, and the steps are the first thing one sees. In the run the skirt no longer tears: one shell in steps, instead of whole layers over each other, is the right idea, and it also cleans up the kneel and the crouch.

What remains, and why it can: over the raised thigh the skirt makes a deep fold with an uneven edge that shows a dark inside. From further away it reads as a fold in shadow.

Before painting, small:
- Paint the inside and the trousers in the same middle green as the outside. The fold is noticeable mainly because its inside is so much darker.
- The dark spots on the middle back panel at 0.5 s of the run.
- As before, the slit in chopping and the uneven left shoulder from behind at 1.2 s of casting.

## Cinderweave silk, round 2 (fa3d9a36)

![Cinderweave silk, round 2](cinderweave_2.jpg)

**The five points of round 1 are solved except for one moment in casting.** The skirt holds together in the run, the collar piece is flat with crisp corners and a clear point behind, the pleats run open from belt to hem and carry the set from every side, and the hood has its edge. It now looks as tailored as the brief asks. Two points:

1. **Casting at 1.2 s.** The collar piece cuts through the pin, so that only half of it can be seen, on both bodies and in plain view from the front. Behind, a star-shaped black hole opens in the collar piece on the man. Give the pin and the cloth around it the same weights, and check the point behind where the hole opens.
2. **Edge of the front panel.** The brief keeps the orange line on this panel, and it is the center of the sheet. Now only the tip has it; along the sides there is a hair-thin line that breaks into dots at the game's distance. Make it as wide as the lines on the pleats, or leave it entirely to the paint.

Small: faint dotted shading on the man's collar piece at 2.4 s of casting, and two dark nicks on the inside of the man's standing collar. The dark ends in chopping stay an open remark.

## Cinderweave silk, round 3 (c3004c37)

![Cinderweave silk, round 3](cinderweave_3.jpg)

**Passes on both bodies.** The pin stays whole in casting, the hole behind is closed, and the orange line now draws the front and back panel clearly, also at the game's distance. Before painting, small: the dotted shading on the man's collar piece at 2.4 s of casting and the nicks inside his standing collar are still there.

**Leg skin under the three robes:** the modeling notes rightly say that the test cannot prove there is none. I looked with the skin marked at eight poses on both bodies for Memorywarden, Cinderweave and Flaremoth (run at 0.1, 0.2, 0.3 and 0.5 s, kneel, high step, crouch). Only faces and hands show. Memorywarden still looks as I passed it.

## Flaremoth silk, round 1 (c3004c37)

Both bodies next to the sheet, untextured, standing and in 24 views in movement, with the head from above. **Unmistakable already: lopsided, broken, red over black. The skirt holds in the run from the start. What is missing is the lightness: it should be the thinnest cloth of all, and it looks like cut plates. Five points.**

![Flaremoth silk, round 1](flaremoth_1.jpg)

**What works:** the uneven skirt with its ribbon, the crossing strip, the wrapped waist, the dark wrappings, the run and the walk. From behind it does not read as wings.

1. **Edges.** Every edge carries a thick gold cord of the same width, and the lower edges of cape and sleeves run in zigzags of nearly equal teeth. The brief asks for 2 mm edges, one main point per layer and two or three minor ones, and gold only in the last few centimeters, in paint. Take the cords off, thin the edges, and let each layer run in a long slant to one point. The woman's cape is closer to this than the man's, whose front edge is almost level.
2. **Hood layer behind.** It looks like a patch with a cord around it. From above its two edges stand off like sticks and meet in a small dark gap at the crown, and in the run the left one can be seen from the front. On the sheet a fold splits off and falls to a point on the right. Let it grow out of the hood and stand free only toward the tip.
3. **Glass drop.** Its wire hangs on nothing, and from the side the drop floats clear of the chest, most on the woman. Fasten it to a short dark strap from the shoulder, as on the sheet, and let it lie on the cloth.
4. **Sleeves.** Three tight zigzag rings around the upper arm, with thin dark spikes under the lowest. The sheet has loose layers that open at the elbow and fall to a long point at the back. Open them more and lengthen the point.
5. **Left shoulder from behind in casting.** At 1.2 s dark pieces and holes break through the cape on both bodies, clearest on the woman.

Small: a dark mark on the red strip on the man's chest, visible when standing; crowded points in chopping; the dark opening beside the ribbon in the kneel.

## Memorywarden and Cinderweave, second look after changes (176e47ca)

![Memorywarden and Cinderweave after the changes](memorywarden_4.jpg)

**Both still pass.** The hands now hang free beside the skirt on both sides; before, most of the woman's right hand was inside it, which I had missed. Memorywarden's cape as one shell is an improvement: the two bands stay parallel at 0.8, 1.2 and 2.4 s of casting and in the run, and still read as two layers. The narrower sides make its skirt a little more bell-shaped, which suits it.

## Flaremoth silk, round 2 (176e47ca)

![Flaremoth silk, round 2](flaremoth_2.jpg)

**Much lighter, and close to the sheet. One point left.** The cords are gone, the layers run in long slants to one point, the hood layer belongs to the hood, and the drop hangs on its strap and lies against the chest.

1. **Sleeves.** Dark square holes open near the lower edge of the man's left sleeve, in the walk at 0.7 s, the run at 0.1 s and casting at 1.2 s, in plain view. From behind at 1.2 s, rows of dark spikes break through the left sleeve on both bodies, on the woman also along the edge of the cape. The layers cross each other there. One shell in steps, as for skirt and cape, should solve it.

Small: a light hair-thin line on the side of the hood; the ragged strip in the kneel; chopping, as before. The edges are thicker than 2 mm but no longer look it.

## Firstlight vestments, round 1 (176e47ca)

Both bodies next to the sheet, untextured, standing and in 24 views in movement, with the head from above.

![Firstlight vestments, round 1](firstlight_1.jpg)

**The idea is there: one pale column, one line, nothing else, and no other set looks like it. But a set this plain lives from its few folds and a flawless surface, and both are still missing. Six points.**

**What works:** the single yoke with its soft point, the smooth tall hood with the line over it, the pale shoes, the line's calm bend in walk and run, a closed crown, and no skin but face and hands in the marked views.

1. **Folds.** Standing in the game, the front is a smooth tube with two hairlines. The sheet has a wide center panel standing clearly in front of one deep fold a side, and that is the whole design. Make the folds several centimeters deep, opening toward the hem, so that they cast a shadow at the game's distance.
2. **Sleeves.** They are balls above the elbow over a lumpy forearm. The brief asks for slim at the top, widening slowly and fullest just before the gathering, at 0.96 / 0.99, then a smooth fitted lower sleeve with two faint folds.
3. **Line across the back.** A light edge runs across at the waist on both bodies, standing and running. On the one set without a waist it draws exactly that. Body and skirt probably have separate normals or a tiny step there; join the vertices or copy the normals across.
4. **Back panel in the run.** At 0.5 s a piece of the trousers comes through beside the line, on both bodies, and a dark slit opens at the right.
5. **Under the raised arm.** In chopping a torn hole with loose pieces opens below the yoke, large on the man, smaller on the woman. The rough armhole at 1.2 s of casting has the same place and probably the same cause.
6. **Raised thigh.** The fold in the run has a saw-toothed edge with loose bits. The other robes hide this in dark cloth; here everything is pale and it shows. Smooth the edge.

Small: the two arms of the fork end beside the center line instead of joining it; the line breaks up into dots in places at the game's distance, so lift it slightly or leave its edges to the paint; a dark nick beside the front panel on the man's left thigh.

## Flaremoth silk, round 3 (3e2200d2)

![Flaremoth silk, round 3](flaremoth_3.jpg)

**Passes on both bodies.** The sleeve as one stepped shell closes the holes in the walk, the run and casting, and the spikes behind are gone. Before painting, small: a few cloth ends on the woman's left shoulder from behind at 1.2 s of casting, and as before the hair-thin line on the hood, the strip in the kneel and chopping.

## Firstlight vestments, round 2 (3e2200d2)

![Firstlight vestments, round 2](firstlight_2.jpg)

**Standing it is now the set from the sheet.** The folds draw the center panel even at the game's distance, in front and behind, the sleeves have the right shape, and nothing marks a waist any more. The fork meets the line. What is left are places where cloth is pierced, and in this pale, plain set each one shows. Four points:

1. **Raised foot in the run, from behind.** At 0.1 and 0.6 s the back panel lies over the heel like a small box, with a black opening under it, on both bodies. This is the view the player has most of the time, so it matters more than the trousers it replaced. Let the hem of the back panel follow the lower leg less and fall behind the foot, or slide off it in a soft curve.
2. **Trousers through the front.** A gray patch with a ragged edge comes through beside the left fold at shin height in the walk at 0.3 s, on both bodies. A smaller one sits on the front panel at the man's left thigh when he only stands, and more appear in the kneel and the high step. Take the trousers further in or away under the skirt where no pose bares the leg; in the skirt's own color the rest would hardly show.
3. **Under the raised arm.** In chopping the dark pocket with loose cloth ends is still plain to see on the man, also from further away. On the woman it is small enough. Since cutting the shirt bared the arm, a gusset may do it: a few faces that close the gap between sleeve and body and stretch with the arm.
4. **Slits beside the line on the woman's chest.** Two narrow dark slits lie left and right of the gold line below the yoke when she stands.

Small: the fold over the raised thigh is still uneven at 0.5 s, now acceptable; a row of fine dots across the back at the hip in the run; behind, the line has a gap between hood and yoke; the uneven armhole at 1.2 s of casting.

## Firstlight vestments, round 3 (378699d5)

![Firstlight vestments, round 3](firstlight_3.jpg)

**Passes on both bodies.** Standing and walking it is a calm, pale column with clear folds, and nothing dark breaks through the front any more. The box over the heel is gone: the foot lifts a thin hem, as cloth would. The pocket under the man's arm has shrunk to a few cloth ends that do not show from further away, and the slits on the woman's chest are closed. The front folds are a little narrower than in round 2, and still clear.

Before painting, small:
- A ragged strip at the side fold near the hem in the walk at 0.3 s, clearest on the woman.
- From the front in the run, the fold over the raised thigh shows its dark bottom in pieces. Paint that bottom only a little darker than the cloth.
- As before, the gap in the line behind between hood and yoke, the dots at the hip and the armhole at 1.2 s of casting.

**Flaremoth silk, second look (378699d5):** still passes. The black trouser leg removes the red patches.

**With this, the untextured shapes of all 25 remaining families pass.** This is advice for Collin, not an approval.

## Under the raised arm: painted Echohewn and Serpent (378699d5)

![Echohewn and Serpent under the raised arm](raised_arm_painted.jpg)

These two had not been checked for this yet. No hole and no skin on either body. The cloth does crumple there: on the man a few folded edges, on the woman loose dark points at the ribs, in both sets, faintly visible from further away as well. Worth the same treatment as Firstlight's sleeve, whose underside now goes with the arm. Not a reason to hold the two sets back.

## Flaremoth and Firstlight after making room for the legs (b803464c)

![The two robes after the change](robes_room.jpg)

**Firstlight still passes.** The outline has hardly changed, and the ragged strip at the side fold in the walk is almost gone; a small rest is left near the woman's hem. In the run with a staff at 0.16 s, skin marked, I see only face and hands from four sides.

**Flaremoth: movement is clean, one point on the outline.** No leg comes through any more in the walk, the run and the hit. But the skirt now swells over the thighs and draws in again toward the hem, on both bodies, clearest from the side and at 45 degrees. It reads as a filled sack, just where the sheet has thin cloth falling outward. Keep the new room, and carry it on downward: from the fullest point the front should fall straight or slightly outward to the hem, so 2 to 3 cm more at the lower front as well. If the hem then meets the shins less in the walk, that helps too.

## Flaremoth silk, outline of the skirt (b6d5a9f0)

![Flaremoth silk, outline](flaremoth_4.jpg)

**Passes on both bodies.** The front now falls straight to a wider hem, standing, from both sides and at 45 degrees. The sack is gone. The wider swing in the walk and the run suits thin cloth; the skirt opens like a tent and shows the uneven layers well.

In the crouch it does stand out like an apron. As a stress pose that is acceptable. If a real movement ever goes that low, such as lighting a fire or picking something up, it needs another look.
