# Tests for the benchmark sets (Steel, Stillwater Serpent, Echohewn)

Experimental, 26 December 2026. Covers section 8 of `benchmarks/BRIEF.md`, the speed half of section 5 and the
matched views of section 9. Nothing here touches the live game. Fitting limits are in `BENCHMARK_LIMITS.md`.

## Slag beetle, Volkhari, Tarnish Serpent again; nine painted sets in mixed outfits and in the game's light; weapon swaps (December 29)

**Unpainted, 45 movements, stills at the closest player zoom in the development build. All pass on both bodies.**

| Set | Commit | Crossings man / woman | Note |
|---|---|---|---|
| Slag beetle | 5e3d0c90 | 342 / 230 | Rear hip shells tear at the edge in the crouching stress pose only |
| Volkhari | ff62abf7 | 279 / 211 | Neck skin for a moment in the woman's casting (5 points), not visible at the closest zoom |
| Tarnish Serpent | 234ec2c4 | 276 / 211 | Deeper chest point; nothing new in motion |

On Slag beetle and Volkhari the hand enters the hip shell or skirt at 1.2 s of casting; it does not stand out at the closest zoom.

**Mixed outfits, painted, a47b19c5 (`lab_suite.mjs mix`).** Copper, Stillsilver, Ashsteel, Hollowglass, Goat leather, Fell Stag, Homespun, Ridge wool and Riverwarden in three groups of three: 27 outfits on each body, five clips and five stress poses, sampled every 0.12 s. Measured on both bodies; pictures looked through for half of them (one body per group). They hold together. Two pairings showed one piece through another:

- Plate bracers through Ridge wool's wide sleeves (Ashsteel; slightly Stillsilver in Riverwarden's sleeve).
- Tall boots over legs that already have shin plates (Fell Stag boots over Ashsteel, Goat leather boots over Stillsilver).

**Covering rule (`tuck` in `lab_suite.js`), a proposal for integration.** Between pieces of different sets, a boot with a shaft hides the shin plates below its top, and a sleeve wider than the bracer at its hem hides the bracer further up. Robes, trousers and narrow sleeves stay as they are. Checked in close views on these four outfits on the woman, and Ashsteel with Fell Stag boots on the man as well (not looked at). The outfits were measured before the rule. It must be added to the live game together with the bare-finger rule.

**Light, painted, a47b19c5 (`devshots.mjs scenes`):** the nine sets on both bodies, daylight on grass, shade on Greyharrow's paving, low light at Brookhollow. Seven read clearly at the default camera and the closest zoom. Ashsteel and Ridge wool come close to the paving in value in shade; the outline still separates them. This is judged by eye, for the texture thread and the Director.

**Weapon swaps (`lab_suite.mjs swap`), painted samples with Steel armor:** 48 changes on each body between the five samples, two existing swords and empty hands, in stance and in the middle of a swing. No fault: every item sits on its hand, nothing stays behind, memory does not grow. This is the test room, not the game's own equipment code.

## Greatsword hold turned; Deepwrought, Tarnish Serpent, Flaremoth and Skirl (December 29)

**Greatsword hold (`lab_suite.mjs grip`, search with `regrip`).** Stance and swing hold the sword 7 cm further forward and 3 cm higher, turned 20 degrees round the haft; the carry sits 6 cm toward the right hand, 4 cm higher and 3 cm forward with the same turn. The swing returns to its old path by .58 s, before the strike at .66 s, and takes the new hold again from 1.08 s; length and strike moment are unchanged. Measured every 0.06 s on both bodies with the matching armor, the green tunic and the bare body, sample weapons at a19da8bd:

- Both sample guards clear the breastplate in stance, walk, run and swing (before: up to 51 cutting edges). Left: Deepwrought's guard touches the upper right sleeve at about .48 s of the swing, 2 to 3 of 25 samples. On the woman without clothes the Deepwrought sword touches the body in the run (7 points).
- Left palm at most 8 mm off the grip (Dawnmetal), 20 mm in the woman's carry. No wrist jumps found by `jumps`.
- The copies are in `.work/char/suite/clip_copies.json` and the development build loads them (`devgame.mjs`). Filmed there at 60 frames a second with the painted samples, default camera and closest zoom (`devshots.mjs film`); checked in 8 stills per sword and body.

**Armor at a7c2bc2d, unpainted, 45 movements, stills at the closest player zoom in the development build:**

| Set | Result | Crossings man / woman |
|---|---|---|
| Deepwrought | **Passes.** The rear hip plate is clean in the run | 280 / 273 |
| Tarnish Serpent | **Passes** | 272 / 237 |
| Flaremoth | **Passes.** In the lab's close views a small dark triangle shows in the rear skirt of the running man; not visible at the closest zoom | 135 / 95 |
| Skirl | **Passes.** The front cloth has a ragged edge against the thigh in the woman's run, only in the lab's close views | 192 / 171 |

Not tested: mixed outfits and the paint of these four sets.

## Five weapon samples, Dawnmetal again and the rebuilt Deepwrought (December 29)

Weapon shapes a19da8bd, unpainted, with armor at 126ff750 (`lab_suite.mjs held`, every 0.06 s, both bodies; stills at the closest player zoom). Not tested: painted files, equipment swaps, playback, the game's own light.

| Item | Result |
|---|---|
| Dawnmetal armor, 8ba193ce | **Passes.** Crossings 194 man, 241 woman |
| Deepwrought armor, 126ff750 | **Held.** Woman, run .45 to .55 s and .15 s from behind: the trouser comes through the rear hip plate, visible at 3.3 m. Crossings 265 / 223 |
| Dawnmetal and Deepwrought shields | **Pass.** Shield bodies clear apart from light touches (hip leaf in the woman's run, thigh plate in her block, one leaf edge on the man's bracer). The forearm strap runs into thick bracers, seen only from inside |
| Dawnmetal and Deepwrought greatswords | **Pass, with one point for Collin:** the inner guard arm goes into the breastplate, Dawnmetal up to 8 cm in stance and walk, Deepwrought up to 12 cm, more at the start of the swing. At 3.3 m it reads as resting against the chest, except Deepwrought from the front left |
| Firstwood staff | **Passes.** Lower end goes into Firstlight's wide robe in stance and casting; the old timber staff does too, so it is robe and pose |

- **Animation fault found and repaired in a copy:** `slash_2h` jumped between two wrist solutions from about .8 to 1.0 s, up to 67 degrees (man) and 91 degrees (woman) from one frame to the next. Earlier greatsword passes missed it because they looked at single moments. `lab_suite.mjs mend` replaces .72 to 1.06 s by an even passage with the left palm kept on the grip (at most 8 mm off). `lab_suite.mjs jumps` scans every clip: no other test clip has such jumps; `run` has one quick turn of the right hand of 24 degrees at .20 s. The original stays as `slash_2h_old`; the copy is in `.work` and not yet in the development build.
- **File fault:** the Deepwrought greatsword and the Firstwood staff carry `grip_L.001`, `tip.001` and `tip.002` instead of `grip_L` and `tip`.

## Six corrected sets and the rebuilt Dawnmetal, unpainted (December 29)

All seven **pass movement** on both bodies. Files: 742680ae (Copper is unchanged there since 6baa40e7), Dawnmetal da45492f. Each had the full suite of 45 moves and twelve held moments in the development build at the closest player zoom (`devshots.mjs moves`). Pictures are still frames, not playback. Not tested: mixed outfits, speed, painted versions.

| Set | Crossings, man / woman | Skin |
|---|---|---|
| Copper | 265 / 261 | man's head, at most 13 points (casting) |
| Goat leather | 306 / 342 | up to 30 points at 0 mm at the man's right upper arm in casting, 17 points at 1.3 mm in rod casting; not seen from the player cameras |
| Ridge wool | 227 / 246 | bare hands, up to 20 points |
| Homespun | 261 / 358 | bare hands, up to 21 points |
| Stillsilver | 241 / 219 | man's head, 3 points |
| Ashsteel | 26 / 69 | man's head, 3 points |
| Dawnmetal, rebuilt | 195 / 221 | man's head, 3 points |

- **Copper:** the hip plates now bend at their upper edge (.36 to 1.26; the version passed on December 27 stayed at .86 to 1). Close up this shows as a small gap or crease under the belt in running. It does not show from the player cameras.
- **Dawnmetal:** the ivory cloth in the arm opening no longer stands out against the metal. Two small points can be seen at the closest zoom and do not hold the set: gray creases in the cloth under the raised arm in chopping (about .7 s), and a short peg with a dark end on each side of the hip that reads as a stray mark.
- Ridge wool's first run failed on a file collision between two of my own test runs; the figures are from the repeat.

## Camera standard for all checks, and casting in the development build (December 29)

**Standard, by Collin's decision of December 29:** a flaw blocks work only if it shows at the default game camera (7.5 m, 32 degrees) or at the closest zoom a player can reach (3.3 m, tilt 12 to 68 degrees), at normal speed. Flaws visible only from nearer are noted and do not block. Close views remain the way to diagnose.

**The corrected casting motion is in the development build.** It is approved for that build only, not for the live game. `devgame.mjs` now stops with a message if the corrected clip is missing, instead of playing the original.

- **Steel, painted, 6baa40e7, both bodies** (`devshots.mjs gamecast`): default camera and closest zoom from the front and the right, and closest zoom at the lowest tilt. From the front at both distances all 375 frames at 60 per second were rendered; the change from frame to frame stays small while the mail is in view (at most 2.5 of 255) and no jump or flicker shows in the frames viewed. The mail reads as a dark area under the arm. Judged from frames, not from watching it play.
- **Arm clearance in the build** (`devshots.mjs inside`): no forearm or hand point inside the bare body in any frame, either arm, both bodies. The original clip still shows up to 68 points, 56 mm.
- **Other plate sets, unpainted, 6baa40e7, both bodies, four moments, the same cameras:** Copper, Iron, Cinderbrand, Deepwrought, Stillsilver, Skirl, Mirewrought, Hollowglass, Dawnmetal and Ashsteel show the same dark undershirt in the arm opening. It stands out most on **Dawnmetal**, dark against pale gold across much of the chest, then on Stillsilver and Deepwrought. It hardly shows on Cinderbrand and Hollowglass. None looks broken at these distances. Nothing blocks; Dawnmetal and Deepwrought are being rebuilt and can take a smaller opening then.

**Low-priority polish:** Steel's mail in the arm opening in casting, about 2.35 to 4.0 s, with the band end and the ragged back plate tip at its lower edge.

## Steel, casting: what the dark patch at the right shoulder is (December 29)

Collin and the reviewer allow the casting motion into the development build if the patch is a minor, brief visual artifact and not exposed geometry or significant clipping. Checked on painted Steel at 657208ed, both bodies, with every layer drawn in its own flat color (`lab_suite.mjs layers`).

- **What it is:** the outside of the mail shirt, seen through the chest plate's arm opening. The body turns and the shoulder plates move with the upper arm, so the opening faces the viewer. It is not shading.
- **How long:** from 2.35 to 4.0 s on the man and 2.4 to 3.95 s on the woman, about 1.6 of 4.8 seconds.
- **How much:** all visible mail, sleeve included, fills up to 38 percent (man) and 22 percent (woman) of a close front view of the chest; at the start of the clip it is 1 and 6 percent.
- **Not found:** no bare skin in that view in any of 97 moments, on either body. The arm does not come through the front of the chest plate in the views checked. The original clip shows the same patch.
- **Also there:** the end of the navy band and a ragged tip of the back plate show at the bottom of the opening, both bodies.
- **Result:** not a shading artifact and not brief, so the condition is not confirmed. The motion is not taken into the development build as approved; it stays a trial on F9 in the private copy. Collin has been asked.

## Firstlight vestments, untextured, 378699d5 (December 27)

Full movement test, both bodies, bare skin marked, no cast shadow; hands, skirt sides, hem and waist also viewed without the marking. **Held for one fault.** Crossings 195 man, 192 woman. The fingers are bare, so the skin count includes the hands.

- **Holds the set (what looks like the lower leg through the robe):** in the walk at .3 s a ragged pale strip stands out of the rear side fold at calf height on the left, both bodies, longest on the woman, where it reaches the hem. In the walk at .8 s a smaller one on the right, both bodies.
- **Probably the same cause:** a pale patch on the left thigh in the hit at .3 s, both bodies, larger on the man.
- **Run from behind, .1 and .6 s:** the raised foot lifts the hem into an angular fold, and calf and shoe come out beneath it.
- **Smaller:** an uneven line over the raised thigh in the run at .2 and .5 s; a thin dotted line at the waist behind in the run; the yoke crumples at the left shoulder in casting at 1.2 and 1.3 s, more on the woman; cloth ends under the arm in the chop.
- **Fine:** hands free standing, walking and running; no thigh through the front or rear cloth in the walk; hood from above, bow, slash, mining.

Not done: speed, mixed outfits, painted version.

**Update, b803464c: passes.** The modeling thread confirmed the cause with colored test builds: calf and boot top. The trousers are slimmer below the knee and the robe has more room at the rear. Full test repeated, crossings 167 man, 144 woman. The walk at .3 and .8 s is clean on both bodies. In the hit at .3 s a speck remains on the man's left thigh and faint patches on the front panel. The test counts 7 mm of skin at the woman's left thigh in the run with a staff at .16 s; that combined pose cannot be pictured, and in the plain run at .16 s no thigh skin is visible from five sides. The smaller points above were not worked on.

## Flaremoth silk, untextured, 3e2200d2 (December 27)

Full movement test, both bodies, bare skin marked, no cast shadow; hands and the left side of the skirt also viewed without the marking. **Held for one fault.** Crossings 161 man, 153 woman. The fingers are bare, so the skin count includes the hands.

- **Holds the set (geometry or weighting, layers too close):** the dark red layer comes through the black panel on the left side of the skirt. Woman: ragged points in the walk at .64 to .95 s and a patch in the run at .6 s; man: small specks at those moments. In the hit at .3 s a patch about the size of a hand, both bodies. Clean when standing.
- **From behind, man:** a dark red nick in the run at .1 s and red specks in the black half in the run at .5 s and the walk at .3 s.
- **Smaller:** an uneven line over the raised thigh in the run at .2 s; cape points stand off the left shoulder in casting at 1.2 and 1.3 s, more on the woman; crowded layers in the chop.
- **Fine:** hands free standing, walking and running; no thigh through the skirt, front or back; hood from above, bow, slash, mining.

**Update, 378699d5: still held.** What comes through is the trouser leg, not a second skirt layer as written above. The left leg is now black like the panel over it; the shape is unchanged. Full test repeated, crossings 161 man, 153 woman. On the man the walk and run look clean from the side. On the woman the black leg now cuts ragged notches into the edge of the red panel in the walk at .64 to .95 s; in the hit at .3 s a faint patch outline remains on both bodies; the nick from behind in the run at .1 s remains on the man. The colors are placeholders, so a matching color does not solve the crossing. Asked for the trouser legs to be pulled in under the skirt.

**Update, b803464c: passes.** The trousers are slimmer and the skirt has more room in front of the thighs. Full test repeated, crossings 134 man, 125 woman. Nothing comes through the panels in the walk at .3 to .95 s, the run at .6 s or the hit at .3 s, both bodies. From behind the nick in the run at .1 s is gone; a small dark one remains in the black half in the run at .5 s, man. In the run at .5 s and the kneel the trousers show in pieces where the skirt opens, without skin. The smaller points above were not worked on.

**Update, b6d5a9f0: passes.** The reviewer asked for a wider hem, and the leg piece changed. Full test repeated, crossings 126 man, 103 woman. The thigh views stay clean in the walk, the run at .6 s and the hit; hands free standing and walking. The front swings further forward in the walk at .3 s and the run at .5 s and reads as cloth. In the crouch it stands out like a stiff apron, accepted as a stress pose; look again if a real movement goes that low. Small: fine crease lines on the right side of the red skirt at hand height.

## Cinderweave silk, untextured, 176e47ca (December 27)

Full movement test, both bodies, bare skin marked, no cast shadow; hands also viewed without the marking. **Passes, with the faults below.** Crossings 174 man, 162 woman. The fingers are bare, so the skin count includes the hands.

- **Casting 1.2 and 1.3 s, both bodies:** the left side of the stiff cape crumples into sharp pieces that stand off the shoulder; a small hole on the man at 1.2 s. To improve before painting.
- **Standing:** a thin pale sliver along the edge of the skirt's side panel below the belt, clearest on the woman.
- **Run .2 and .5 s:** the orange threads break off along an uneven line over the raised thigh. **Chop:** dark cloth ends under the arm.
- **Fine:** hands free standing, walking and running; no thigh through the skirt, front or back; hood from above, bow, slash, mining, hit.

Not done: speed, mixed outfits, painted version.

## Memorywarden wrap, untextured, c3004c37 (December 27)

Full movement test, both bodies, bare skin marked, no cast shadow; hands also viewed without the marking. **Held for one fault.** Crossings 218 man, 140 woman. The set leaves the fingers bare, so the skin count now includes the hands.

- **Holds the set (geometry, skirt too wide at hand height), woman:** the hanging hands sink into the sides of the skirt. Standing, only a sliver of the right hand shows at 0 s and about half at 2.72 s; in the walk at .24 and .64 s parts of the hands are hidden. Finger points up to 35 mm deep. On the man up to 16 mm, and the hands look right.
- **Run .2 and .56 s, from the side of the raised thigh, both bodies:** the dark lining shows as jagged patches on the front of the skirt.
- **Casting 1.3 s, woman:** two cape layers cross in a long ragged strip at the left shoulder; a few flecks on the man.
- **Smaller:** ragged cloth ends in the chop; in the crouch the front panel folds up over the belt.
- **Fine:** no thigh through the skirt, front or back, in the run and walk; hood from above, bow, slash, mining, hit.

**Update, 176e47ca: passes.** The skirt is narrower at hand height and the cape is one shell. Full test repeated, crossings 248 man, 161 woman. The hands are free standing at 0 and 2.72 s, in the walk at .24 and .64 s and in the run at .64 s, both bodies; the deepest finger point in the one-handed ready pose is 4 mm on the woman (35 before; not viewed). The lining is lighter and reads as a fold. In casting at 1.3 s the woman's cape still crosses itself through the gold bands, smaller than before. The cape is with the independent reviewer again.

## Volkhari flameward, untextured, 1388e704 (December 27)

Full movement test, both bodies, bare skin marked, no cast shadow. **Passes, with the faults below.** Crossings 268 man, 172 woman. Skin: up to 7 points at the man's head, none on the woman; the views show skin only in the hood opening.

- **Casting 1.3 s, both bodies:** the cape comes through the light band on the left shoulder with a ragged edge, larger on the woman. At 1.2 s a scarf corner comes through the band on the woman.
- **Chop .8 s:** a narrow strip of open air between band and cape.
- **Run .5 s:** the skirt's front edge is slightly ragged beside the knot. No thigh through the skirt, front or back, in the run and walk.
- **Fine:** hood from above, bow, slash, mining, crouch and kneel.

Not done: speed, mixed outfits, painted version.

## Slag beetle plate, untextured, eca4fa3 (December 27)

Full movement test, both bodies, bare skin marked, no cast shadow. **Passes, with the faults below.** Crossings 330 man, 242 woman. Skin: up to 7 points at the man's head and 5 at the woman's; the views show skin only in the hood opening.

- **Run .5 s, both bodies:** the raised thigh hides about half of the short front tab. Passed because tab and trousers share one brown; needs a fix if the tab is painted in its own color.
- **Casting 2.4 s, both bodies:** a straight dark panel edge on the chest and small pale pieces at the armhole.
- **Chop .7 s:** ragged cloth ends beside the shoulder, more on the man.
- **Fine:** rear plate in the run and walk, hood from above, bow, slash, mining, crouch and kneel.

Not done: speed, mixed outfits, painted version.

## Ember-hardened hide, untextured, d0e0ca4 (December 27)

Full movement test, both bodies, bare skin marked, no cast shadow. **Held for one fault.** Crossings 264 man, 197 woman. Skin: up to 7 points at the man's head, none on the woman; the views show skin only in the hood opening.

- **Holds the set:** the raised thigh comes through the green front cloth in the run at .1, .2 and .5 s, both bodies. Clean at .4 and .6 s and in the walk.
- **Smaller:** a dark hole and a slit in the cape's lower layer from behind in casting at 4.4 s (woman); a nick in the front cloth in the hit at .3 s (woman); a notch in the rear hem in the run at .5 s (woman); ragged cloth ends under the arm in the chop at .8 s; the hip plates cut into each other in the crouch.

**Update, 15588c4: passes.** Only the legs changed: the front cloth is longer, lies further out and moves with both thighs. Full test repeated, crossings 258 man, 186 woman, skin as before. No thigh through the front or rear cloth in the run or walk, both bodies. In the run at .5 s and in the kneel the cloth's upper corner folds up over the belt as a stiff flap; the front cloths of Steel and Deepwrought rise the same way. Standing, the hem has a step. The cape hole in casting and the cloth ends in the chop are unchanged.

**Update, eca4fa3: passes.** The front cloth was changed once more after the independent review. Full test repeated, crossings 258 man, 185 woman. Run looked at closely at .05 to .55 s: no thigh through the cloth except one narrow notch at the lower edge on the woman at .5 s. The folded corner stands higher on the man than before, up to the edge of the chest plate.

**Update, 1388e704: passes.** Only the man's front cloth changed: wider and more even. Full test repeated, crossings 258 man, 185 woman. The folded corner at .45 to .5 s in the run still reaches the edge of the chest plate, and the man now shows the narrow notch at the lower edge too.

## Tarnish serpent, untextured, d0e0ca4 (December 27)

Full movement test, both bodies, bare skin marked, no cast shadow. **Held for one fault.** Crossings 277 man, 250 woman. Skin: up to 7 points at the man's head, none on the woman; the views show skin only in the hood opening.

- **Holds the set:** the back of the left thigh comes through the dark rear cloth, both bodies, in the run at .5 s and smaller in the walk at .3 s. Clean in the run at .1, .4 and .6 s. Seen from behind, the usual play view.
- **Smaller:** ragged cloth ends under the raised arm in the chop at .7 to .9 s, more on the man (known to the modeling thread); a pale sliver at the man's right armhole in casting at 2.4 s; a dark nick beside the hood ridge on the man with the head bowed.
- Front of the skirt in the run, bow, slash, mining, crouch and kneel: no fault seen.

**Update, f4ec3e7: passes.** The rear cloth now follows the thighs. Full test repeated, crossings 243 man, 207 woman, skin as before. From behind, no thigh through the cloth in the run at .05, .1, .3, .45, .5 and .6 s or the walk at .3 and .8 s, both bodies; a small notch in the hem remains in the run at .5 s. The nick beside the hood ridge is closed. The sliver in casting and the cloth ends in the chop are unchanged.

## Fell Stag, and Dawnmetal again, untextured, f3b275c; closed crowns, 9a6fac0 (December 27)

Full movement test, both bodies, bare skin marked, no cast shadow. **Both pass.**

| Set | Crossings man / woman | Skin, most points man / woman |
|---|---|---|
| Dawnmetal | 139 / 122 | 1 / 0 |
| Fell Stag | 239 / 112 | 2 / 1 |

- **Dawnmetal:** no trousers through the front plate in the run at .1 to .6 s or in the hit reaction; a few specks remain at the plate edges. The ragged shirt edge in casting and the nick at 4.4 s are unchanged.
- **Fell Stag:** the skin points lie at the face opening and neck; none seen outside the opening. In casting at 1.3 s layers cross on the left front of the cape beside the knot, both bodies, more on the man (sent back, no hold).
- **Crowns:** the holes on Steel, Stillwater serpent (both also painted), Copper, Dawnmetal, Ash hound pelt, Fell Stag and Tarnish serpent are closed on both bodies. Left over: a crease beside the center line on Dawnmetal, dark notches beside the center strip on the Tarnish serpent man, single dark dots on Fell Stag and Cinderbrand.
- **Development build:** painted Steel and Stillwater serpent rendered again at 9a6fac0, both bodies, three lights, three distances and with weapons. No faults seen; at these distances they look like the earlier pictures.

Not done: speed, mixed outfits, painted versions of these two families.

**Update, 973cd52:** Fell Stag's cape front follows the shoulder from further in. Compared side by side with f3b275c in 16 views on both bodies, and full test repeated: passes, crossings 239 man, 111 woman, skin as before. In casting at 1.3 s the woman is clean and the man has one dark notch beside the knot instead of several torn pieces. At 1.2 s a small ragged spot shows beside the scarf on the woman. Chop, bow, mining, slash and run are no worse. Dawnmetal's crown: the crease is gone; a faint line across the center strip remains.

## Pinhole in helmet crowns (December 27)

After Dawnmetal, the crowns of ten more closed helmets were looked at from above, both bodies, bare skin marked. **My earlier passes missed this fault.**

- **Steel, untextured and painted (4e8e251):** a pinhole at the top of the crown, both bodies, with the head showing through. A few dark dots run along the ridge beside it on the man.
- **Copper:** a thin gap around the rivet at the top of the crown, both bodies.
- **Cinderbrand:** no hole seen, a few faint dark dots near the top.
- **Iron, Stillsilver, Skirl, Mirewrought, Ashsteel, Hollowglass, Deepwrought:** nothing seen, at a smaller size than the three above.

It is about one or two pixels at these close views, so it hardly shows at play distance. It is a fault of the shape, not of movement.

**Update:** the review thread checked all 21 head pieces at 63f8d8c and found crown holes on four more: Stillwater serpent (the largest, painted version included), Ash hound pelt, Fell Stag and Tarnish serpent, both bodies. The other 14 show none. Close game pictures of painted Steel and Stillwater serpent have to be taken again once the corrected heads are in.

## Dawnmetal, untextured, 90648ca (December 27)

First full movement test, both bodies, bare skin marked, no cast shadow. **Held for two faults.** Crossings 135 man, 115 woman. Skin 1 point at the head on the man, none counted on the woman.

- **Run, from the front, .1, .2 and .5 s, both bodies, also .6 s and the hit reaction on the man (weighting or geometry):** dark pieces of the trousers come through the front plate just below the belt. Easy to see, dark on pale.
- **Helmet, both bodies, in every pose (geometry):** a pinhole on the center line of the crown, in front of the top. Marked skin shows through it on the woman in casting at 2.4 s. The skin count does not find it: its head point is lower, against the chest piece.
- **Casting .8 to 2.4 s:** the shirt under the shoulder ends in a ragged edge at the top of the armhole, and small dark chips show beside it, both bodies. At 4.4 s a small dark nick behind the right shoulder, both bodies.
- **Run:** the light center line kinks above the belt.
- **Stress poses:** in the kneel the front plate folds over the thigh; with the arms overhead the woman's shoulder caps pass through the back plate.

## Hollowglass and Deepwrought, untextured, bd84d28 (December 27)

First full movement test, both bodies, bare skin marked, no cast shadow. **Both pass, with the faults below.**

| Set | Crossings man / woman | Skin, most points man / woman |
|---|---|---|
| Hollowglass | 176 / 202 | 1 / 0 |
| Deepwrought | 49 / 94 | 1 / 0 |

The chest stays closed under the raised arm in the bow, the chop and casting. The skin point the test finds at the chest of the Hollowglass man in casting (27 mm at 1.2 s) is not visible in the views made at that moment.

- **Hollowglass, run from the front, woman (weighting or geometry):** a piece of the front cloth comes through the right hip plate at .5 s, about the size of the buckle, and a small spot shows on the left one at .2 s. First to fix.
- **Hollowglass, casting:** ragged small ends at the top of the armhole at .8 to 2.4 s, more on the man. The left shoulder glass touches the chest shard at 1.3 s.
- **Deepwrought, run .1 s, from behind, both bodies:** two small dark nicks on the rear plate.
- **Deepwrought, casting:** a small dark chip beside the shoulder on the man at .8 and 1.2 s, a small pale chip low at the armhole on both at 2.4 s. The left shoulder block reaches the brass key on the chest at 1.3 s.
- **Kneel (stress pose):** the front cloth opens beside the raised thigh on both sets.

Not done: speed, mixed outfits, painted versions.

**Update, 86607a8:** on Hollowglass no cloth comes through the hip plates in the run any more, at .1, .2, .5 and .6 s from the front and at .5 s from the side and behind, both bodies. Full test repeated: passes, crossings 176 man, 196 woman, skin as before. The smaller points stay open.

## Ashsteel, untextured, cc8d215 (December 27)

First full movement test, both bodies, bare skin marked, no cast shadow. **Held for one fault in the run.** Crossings 19 man, 66 woman, the lowest of the untextured sets so far. Skin 1 point at the head on the man, none on the woman.

- **Run, from the front, .1, .2, .5 and .6 s, both bodies (weighting or geometry):** the raised thigh comes out through the front strip beside the middle plate, up to just below the belt. Ordinary play and easy to see. The crossing count does not show it; the pictures do.
- **Clean:** walk from the front, the tower shoulders beside the head in casting at 1.2 and 2.4 s, the bow, the chop from both sides, the back in casting at 4.4 s, arms overhead.
- **Casting .8 s, man:** a small dark triangle beside the armhole, where two layers cross.
- **Run .5 s, from behind:** a small dark nick on the rear middle plate, both bodies, and the edge of the strip beside it steps.
- **Kneel (stress pose):** the thigh stands bare between the strips, the same fault as in the run.

**Update, 8dabced: passes.** The front strips now lie on the raised thigh in the run, both bodies. The thigh shows in the opening between them and the middle plate, which stays with the hips, so thigh and middle plate still cross along its edge at .2 and .5 s. It reads as a skirt that opens. In the crouch the front of the thighs stands bare. Full test repeated: crossings 30 man, 73 woman (19 and 66 before), skin as before. The nick at the back and the triangle in casting are unchanged.

**Reopened, 8dabced (seen again at 15588c4): held.** The crossing between thigh and middle plate described above was judged too gently. In the run at .1 to .6 s, clearest at .2 and .5 s, the raised thigh cuts away the lower part of the middle plate up to the orange line, both bodies. Ember-hardened hide was held for the same fault, so the same standard applies here. The walk is clean.

**Update, eca4fa3: passes.** The front middle plate is shorter and ends above the raised thigh. In the run at .1, .2, .4, .5 and .6 s the thigh no longer cuts it, both bodies, apart from a small bite at its lower left edge at .5 s. Full test repeated, crossings 30 man, 73 woman.

**Update, 1388e704: held again.** Two wide inner plates, each following its thigh, replace the inner strips and close the wedge below the short plate. Standing and walking they look right. In the run from the front the raised inner plate goes through the short middle plate at .2 and .45 to .55 s, both bodies, and on the man at .5 s across the belt and through the buckle's opening. In the kneel it stands over the belt. Crossings 25 man, 70 woman; the count does not show this. The version at eca4fa3 passed.

**Update, c085bf51: passes.** The inner plates begin just above the short plate's lower edge and follow the thigh gradually; a small plate fixed to the hips closes the space above. Full test repeated, crossings 26 man, 69 woman, skin as before. Belt and buckle stay clear in the run at .05 to .6 s, the hit and the kneel, both bodies. The inner plate still crosses the lower part of the short plate at .1 to .2 and .45 to .55 s; on the man a few small dark nicks show there at .15 s.

## Mirewrought, untextured, a2f796e (December 27)

First full movement test, both bodies, bare skin marked, no cast shadow. **Passes, with the faults below.** Crossings 218 man, 216 woman. Skin at most 4 points on the man (neck, casting at 2.7 s) and 1 on the woman; looked at from three sides at that moment, none is visible.

- **Clean:** the run from behind at .1 and .5 s, the crouch from behind, the chest under the raised arm in the bow and the chop, casting at .8 and 2.4 s.
- **Casting 4.4 s, from behind, both bodies (geometry or weighting):** a dark piece of the shirt comes through the back plate beside the right shoulder. The first one to fix.
- **Chop .7 s, woman:** the front tiers overlap at the armhole edge and their ends stand off a little. Thin folds of the shirt show inside the armhole on both bodies.
- **Casting 1.2 s, woman:** the chest plate and the shirt cross in a small ragged patch beside the armhole.
- **Arms overhead, from behind (stress pose):** the shoulder plates pass through the back plate, more on the woman.
- **Kneel (stress pose):** the skirt tiers fold up over the thigh and cross.
- **Shape change:** in up to 36 of 45 moves, on the skirt, which follows hips and thigh on purpose.

Not done: speed, mixed outfits, painted version.

**Update, cc8d215:** the piece through the back plate was the soft pad under the shoulder plates. In casting at 4.4 s only a small dark point is left, both bodies. Full test repeated: passes, crossings 218 and 216, skin as before.

## Fixes in the run and on the sleeves, 0a8cb9f and 7491bdf (December 27)

Full movement test repeated on the four changed sets, both bodies. **All pass.**

| Set | Commit | Crossings man / woman, before | Now | Skin, most points |
|---|---|---|---|---|
| Skirl | 0a8cb9f | 224 / 197 | 193 / 173 | 1 / 0 |
| Stillsilver | 0a8cb9f | 288 / 307 | 229 / 246 | 1 / 0 |
| Homespun | 7491bdf | 268 / 354 | 265 / 357 | 9 / 8 |
| Goat leather | 7491bdf | 331 / 339 | 310 / 343 | 1 / 2 |

- **Skirl:** the dark patch on the rear plate is gone in the run at .1, .5 and .6 s, and so is the one in the crouch.
- **Stillsilver:** the pieces on the thigh and the patch in the crouch are gone. A few dark specks remain on the lower rear plate in the run at .5 s, both bodies. In the crouch a part from the front still shows at the seat, more on the woman.
- **Homespun:** the loose flaps are gone in casting at 2.4 s and in the run at .4 s. In the bow and the chop the sleeve hangs from the arm as one piece. Small pointed pieces remain in the armpit there (bow 1 s from behind, chop .8 s).
- **Goat leather:** still a dark ragged edge on the man and loose quilt pieces on the woman in the chop at .8 s.

## Stillsilver and Skirl, untextured, 3aeefc8 (December 27)

First full movement test, both bodies, bare skin marked, no cast shadow. **Both pass, with the faults below.**

| Set | Crossings man / woman | Skin, most points man / woman |
|---|---|---|
| Stillsilver | 288 / 307 | 1 / 0 |
| Skirl | 224 / 197 | 1 / 0 |

The chest stays closed under the raised arm in the bow, the chop and casting, and nothing shows through the shirt in casting at .8, 1.2 and 2.4 s.

- **Run, .5 s, from behind (geometry or weighting):** a dark patch across the rear plate on Skirl, larger on the woman; small pale pieces on the back of the raised thigh on Stillsilver, both bodies. This is ordinary play, so it is the first one to fix.
- **Crouch, from behind (stress pose):** a wide dark patch across the seat on both sets.
- **Arms overhead, from behind (stress pose):** shoulder parts pass through the back plate: Stillsilver's points at the left shoulder, Skirl's horn blades near the middle, both more on the woman.
- **Casting 1.3 s:** Skirl's left shoulder blade shows between helmet and collar on both bodies, not only on the man.
- **Shape change:** in 29 to 36 of 45 moves on skirt plates, tails, ribs and shoulder parts. The skirt parts follow hips and thigh on purpose.

Not done: speed, mixed outfits, painted versions.

## Raised arm, second version, 80f4f70, and the painted Steel, a5541d9 (December 27)

Full movement test repeated on eight untextured sets and on the painted Steel, both bodies. **All pass.** Views without cast shadow, bare skin marked.

| Set | Crossings man / woman | Skin, most points man / woman |
|---|---|---|
| Steel | 267 / 213 | 3 / 0 |
| Iron | 218 / 249 | 1 / 0 |
| Copper | 276 / 287 | 4 / 0 |
| Cinderbrand | 274 / 339 | 1 / 0 |
| Homespun | 268 / 354 | 9 / 8 |
| Ridge wool | 227 / 246 | 15 / 6 |
| Goat leather | 331 / 339 | 1 / 2 |
| Riverwarden | 261 / 236 | 9 / 6 |
| Steel, painted | 267 / 224 | 3 / 0 |

- **Plate sets:** the panel no longer shows through the shirt in casting at .8, 1.2 and 2.4 s, the chest stays closed in the chop, and no bare body shows there.
- **Cloth sets:** closed under the raised arm. The side still looks ragged in the chop, most on Goat leather. **Homespun's loose flaps below the arm are still there**: bow at 1 s, chop at .8 s from 120 degrees, casting at 2.4 s (man).
- **Goat leather and Riverwarden man:** the test finds bare skin at the right upper arm in 5 and 13 moves, up to 1 and 9 points and 30 and 35 mm. In 12 views of those moments the cape covers it. It would matter only if the cape is ever removed or made shorter.
- **Painted Steel, left over:** a pale surface inside the man's armhole in the chop (the review holds chopping pictures for it), and a thin slit in the shirt beside the chest plate in casting.
- **Painted Steel, geometry:** triangles 18,828 / 18,830, vertices on the card 27,926 / 28,191. Flicker at default distance, walk / run: 2.19 / 2.31 man, 2.18 / 2.34 woman, as before. Speed not measured again; the set is less than 1 percent larger than the measured one.

This replaces the hold on 284b99a below.

**Update, 4e8e251:** the pale surface in the armhole is painted dark. Chop at .6 to .9 s and casting at 1.2 and 2.4 s viewed on both bodies, next to a5541d9: passes, nothing else changed. By the texture thread's account only paint changed, so the counts above stand.
The review passed it too. Rendered in the development build at 4e8e251, both bodies, in daylight, shade and low light, at the three distances and with sword and shield: no faults seen. The figures are standing still there; chopping and casting were viewed in the lab only.

## Painted Steel with the chest panel, 284b99a (December 27)

**Held, for the shape and not the paint.** On the man, in casting at .8 and 1.2 s, the new panel shows through the mail as a dark, sharp-edged rectangle in the open shoulder. fe01439 does not have it.
The texture thread also sees it at 2.4 s at the edge of the chest plate. The darker patch noted below on the untextured Steel man is this panel; Copper and Iron show the same kind of patch.
A thin strip of bare body also remains in the chop on the man. Both went back to the modeling thread. Until the next shape, fe01439 stays the version for game pictures.

- Movement: crossings 276 man, 237 woman. Skin: at most 3 points at the man's head in 7 moves, none on the woman. Size change: second hip row only, as before.
- Triangles, man / woman: 18,820 / 18,822 (18,668 / 18,662 before). Vertices on the card: 28,574 / 28,166 (29,047 / 27,975 before). Still 5 pieces, one material each.
- Flicker, woman, default distance, walk / run: 2.18 / 2.33, the same as fe01439 measured today.
- Speed: not measured again. Other threads were working, and the set grew by less than 1 percent.

## Chest panel on the plate sets, untextured, 4c33b13 (December 27)

Steel, Iron, Copper and Cinderbrand have a new panel behind each armhole that stays with the chest. Full movement test repeated on both bodies, and the chop viewed from .6 to 1.0 s on both sides.

**The hole is closed on all four sets.** Dark cloth or mail now shows there instead of the inside of the armor.

| Set | Crossings man / woman | Skin, most points man / woman |
|---|---|---|
| Cinderbrand | 279 / 344 | 1 / 0 |
| Copper | 277 / 287 | 4 / 0 |
| Steel | 280 / 229 | 3 / 0 |
| Iron | 213 / 244 | 1 / 0 |

Left over:
- Steel man, chop .8 to .9 s: a thin strip of bare body at the front edge of the opening. Cinderbrand man: a speck in the same place.
- All four: small ragged pieces at the front edge of the panel in the chop, most on Copper.
- Casting at 1.2 s: an edge of the panel or the shirt shows as a darker patch in the open shoulder, most on the Copper, Iron and Steel man.

These are the untextured torsos. The painted Steel shown to Collin still has the older torso, so its paint must be fitted to the new one, and its triangle count and speed measured again.

## Cinderbrand, Riverwarden and the sleeve fix, untextured (December 27)

Cinderbrand at 30e0aed; Riverwarden linen, Ridge wool, Homespun and Goat leather at a1dd410. Seen without cast shadow. All five pass on both bodies, with one shared fault to fix before painting.

| Set | Crossings man / woman | Skin, most points man / woman |
|---|---|---|
| Cinderbrand | 279 / 344 | 1 / 0 |
| Riverwarden linen | 256 / 185 | 8 / 6, at the hands |
| Ridge wool | 223 / 236 | 15 / 6, at the hands |
| Homespun | 265 / 313 | 8 / 8, at the hands |
| Goat leather | 305 / 312 | 1 / 2 |

**The sleeve fix works.** In casting at 4.4 s no sleeve comes through the back of the cape on Ridge wool, Homespun, Goat leather or Riverwarden.

**Shared fault, before painting: the side of the chest under a raised arm.** Seen while chopping, from the character's right.
- Cinderbrand and Copper: an open hole into the armor from about .6 to 1.0 s. On the Cinderbrand man some bare body shows inside. The Copper entry below calls it only a ragged hole; it is larger than that and lasts as long.
- Ridge wool, Goat leather and Riverwarden: ragged pieces of the side panel.
- Homespun: loose flaps of the armhole hang below the arm, also with the bow drawn and in casting at 2.45 s (man). They were there at 058a8e8 too and were missed in that test.

**Other known points.**
- Cinderbrand: the hip rows and the belt and waist plates change shape, .59 to 1.33.
- Two-handed slash at .6 s: a fingertip through the front of the mantle on the Homespun and Riverwarden woman; the hand partly through the front on the Ridge wool man.
- Riverwarden: skirt and sash are clean in the walk, run and casting. Three small parts on the woman change size by at most 7 percent, in 2 moves.
- Homespun: the two small parts at the rope still change size, .45 to 1.81.

Not done for these: speed, mixed outfits, painted version.

## Ash hound pelt, untextured, c4287a2 (December 27)

Passes on both bodies, seen without cast shadow. Crossings: 300 man, 275 woman; the largest are at the knee, where the trouser meets the knee guard. Skin: at most 2 points at the man's head in 11 moves, none on the woman. Nothing stretches.
Known, from this test: the trouser laps over the upper rim of the knee guard with a ragged edge in the walk; small dark slits between the fur locks at the chest in casting at 1.2 s and the one-handed slash at .5 s;
two specks on the seat in the deep crouch.
Known, from the review: sharp points in the fur fold with the bow drawn at 1.2 s; the man's sleeve tip through the pelt in casting at 4.4 s; small gaps at the man's chest at 2.4 s; specks on the woman's right thigh.

Not done: speed, mixed outfits, painted version.

## Homespun and Ridge wool, untextured, 058a8e8 (December 27)

Both pass on both bodies. Views were taken without cast shadow, at nine moments of the walk and six of the run.

**Homespun, fourth test.** The boots no longer come through the hem and the under-robe wedge has not returned. Crossings: 264 man, 291 woman. Skin: at most 8 points at the hands, and at the man's head in 3 moves.
Two small parts, by the modeler's account the rope ends, still change size, .45 to 1.81.

**Ridge wool, first test.** Crossings: 266 man, 267 woman, most where hood and collar meet. Skin at the hands, at most 15 points man, 7 woman, and at the man's head in 1 move. Nothing stretches.
Known: ragged front edge of the skirt in the run at .2 s, and there a bit of boot at the woman's hem; sleeve tip through the back of the cape in casting at 4.4 s; the man's hand partly through the cape in the
two-handed slash at .6 s; ragged bits at the side of the chest while chopping at .9 s.

Not done for either: speed, mixed outfits, painted version.

## Goat leather and Homespun, untextured, 39e889f (December 27)

**Goat leather passes** on both bodies. Crossings: 343 man, 376 woman, most where the hood meets the fleece collar; they look like two soft rolls pressed together. Skin: 1 to 2 points in 6 and 5 moves. Nothing stretches.
Known: tiny pale slivers beside the cheeks inside the hood; ragged bits at the side of the chest while chopping at .9 s.

**Homespun, third test: held.** The under-robe wedge in the walk is gone (eight moments viewed without shadow). New, on both bodies: the boot shafts stand in front of the hem in the walk (.2 to .3 s and .8 s), and boot and
trouser come through the lower front of the skirt in the run (.2 s, smaller at .5 s). Crossings: 255 man, 277 woman. Skin at most 8 points at the hands. Two small parts, by the modeler's account the rope ends, change size, .44 to 1.78.

Not done for either: speed, mixed outfits, painted version.

## Copper and Homespun, untextured, 07e34af (December 27)

**Copper passes** on both bodies. Crossings: 295 man, 303 woman. Skin: 1 to 4 points at the man's head, none on the woman. The four thigh plates shrink to .76 at most.

- Casting at 1.2 and 2.45 s: undersuit shows at the right shoulder, as on Steel and Iron. Waits for Collin's answer on Steel.
- Chopping at .6 to .9 s: the leather opens at the side of the chest in a large ragged hole. Known, not fixed.

**Homespun is held** for two spots, on both bodies. Crossings: 250 man, 272 woman. Skin only at the bare hands (at most 8 points) and the man's head. One small leg part changes size, .62 to 1.40.

- Walk at .2 to .4 s: the under-robe breaks through the outer skirt between green patch and front slit.
- Run at .2 s: a small dark hole low in the back of the skirt.
- Known, not a reason to hold it: on the woman, part of a hand comes through the cape in the two-handed slash at .6 s.

**Homespun again, f5a8a23: still held.** The hole in the run is closed. The under-robe wedge in the walk is only a little smaller, on both bodies, and widest from 20 to 80 degrees round to the figure's left.
It is geometry, not a cast shadow: it stays with the sun's shadow off (`near --no-shadow`). Crossings: 280 man, 309 woman. Skin at the hands, at most 8 points, and at the man's head in 3 moves.

Not done for either: speed, mixed outfits, painted version.

## Boarhide, untextured, 95dc919 (night of December 26)

Passes the movement test on both bodies. Crossings: 271 man, 285 woman, most where hood and collar meet in the run and chop. Skin: 1 to 2 points at the man's head in 11 moves, none on the woman. Nothing stretches.
The mantle closes the shoulders in casting, bow and overhead, so the opening seen on Steel and Iron does not appear. Not done: speed, mixed outfits, painted version.

Bare fingers: the lab now treats `homespun_hands` like `echohewn_hands` and hides only the skin under the wraps (`lab.html`, `cover`). Echohewn's result is unchanged. The live game has no such rule yet.

## Iron, untextured, 037f75f (night of December 26)

Passes the movement test on both bodies. Crossings: 211 man, 237 woman. Skin: 1 point at the man's head in 6 moves, none on the woman. Only the hip slabs change size, on both thighs in some moves.

- Casting at 1.2 and 2.45 s: a large dark area of undersuit shows between breastplate and right shoulder. Same cause as Steel's armhole, larger here. Waits for Collin's answer on Steel.
- Deep crouch (stress pose): the slabs leave the front of the thighs bare.
- Not done: speed, mixed outfits, painted version.

## Final painted sets: movement, geometry and speed (night of December 26)

All three sets as in da3c322 (Steel unchanged since fe01439, Echohewn since 579662b, the woman's Serpent since 1a2e9f6).

**Movement:** nothing stretches except Steel's second hip row, as noted below. Crossings, man / woman: Steel 275 / 230, Serpent 228 / 227, Echohewn 185 / 171. Skin: Steel and Serpent only at the man's head
(at most 3 points and 1 point), Echohewn only at the bare hands (at most 13 and 7).

**Flicker**, man, default distance, walk / run: Steel 2.19 / 2.33, Echohewn 2.05 / 2.42, Serpent 1.64 / 1.85 (Serpent before its last torso change).

**Geometry and textures**, armor only, without body, face or weapon:

| Set | Triangles, man / woman | Vertices on the card, man / woman | Pieces and materials |
|---|---|---|---|
| Steel | 18,668 / 18,662 | 29,047 / 27,975 | 5 and 5 |
| Stillwater Serpent | 21,298 / 21,126 | 36,563 / 36,790 | 5 and 5 |
| Echohewn | 15,520 / 15,528 | 21,673 / 21,798 | 5 and 5 |

Serpent is over the provisional 20,000 triangles; its torso alone has 7,784 and 7,614. Textures are the same for every set: color 1024 for torso and legs, 512 for head, feet and hands; a second map at half that size.

**Speed:** milliseconds a frame at 25 / 50 / 100 characters, man, sword, shadows, 1600 by 900, painted with reflection, median of four shuffled rounds, laptop with RTX 5070 and Radeon 780M, Windows plan Silent.
The modeling and texture threads had paused; StableProjectorz stayed open (about 3 percent of the RTX). 0 of 240 rounds were flagged. Each set ran on its own, with the bare body in every run as the control.

| | RTX 5070 | RTX 5070, pieces merged | Radeon 780M | Radeon 780M, merged |
|---|---|---|---|---|
| Steel | 5.8 / 8.8 / 16 | 3.4 / 7.1 / 12.4 | 6.9 / 11.2 / 22 | 6.1 / 10.3 / 19.5 |
| Stillwater Serpent | 6.6 / 9.2 / 16.7 | 3.9 / 7.5 / 12.9 | 7.6 / 12.3 / 23.9 | 6.8 / 11.8 / 21.6 |
| Echohewn | 6.3 / 9.3 / 16.4 | 3.4 / 7.2 / 12.4 | 7.1 / 11.7 / 22.3 | 6 / 10.4 / 19.8 |
| Bare body | 2.2 to 2.2 / 4.5 to 4.9 / 9.9 to 10.5 | | 3.5 to 3.6 / 6 to 6.1 / 10.9 to 11.8 | |

- The sets differ by at most about 1 ms at 50 characters. Serpent's extra triangles and vertices show only on the Radeon, by about 1 to 2 ms at 100.
- Drawing five separate pieces costs more on the RTX than triangles do: merging saves 2 to 4 ms there and .5 to 2.5 ms on the Radeon.
- These are crowds of the lab scene, not frame times of the game.

## Corrected sets, movement (night of December 26)

| Set | Commit | Crossings, man / woman | Skin | Size change |
|---|---|---|---|---|
| Steel, untextured | d07bde8 | 273 / 224 | man's head, 1 to 3 points, 7 moves | second hip row only |
| Steel, painted | fe01439 | 275 / 230 | the same | the same |
| Stillwater Serpent, untextured | 1651bfb | 229 / 232 | man's head, 1 point, 11 moves | none |
| Stillwater Serpent, painted | e38054f | 231 / 227 | the same as untextured | none |
| Echohewn, untextured | 5de1a57 | 178 / 184 | hands only | none |
| Echohewn, untextured, fixed | 1e5d245 | 182 / 184 | hands only, at most 13 / 7 points | none |

- Steel's second hip row shares its turn between hips and thigh on purpose and shrinks at most 22 percent in the run. It looks whole in the views checked, so this is accepted.
- Steel, casting at 2.4 to 3 s: a dark patch shows at the right shoulder. It is mail seen through the breastplate's armhole, because the shoulder guard turns away with the upper arm. It is not the arm
  cutting the plate. Turning the arm or shoulder by up to 45 degrees (`lab_suite.mjs swing`) does not remove it, and the modeling thread's smaller armhole did not either. Collin has been asked to judge it.
- Serpent, chopping at .6 to .9 s: undersleeve breaks through the wrap at the side of the chest, as in 5de92d1. Known, not fixed.
- Echohewn, man, run at .5 s from behind: a ragged patch showed in 5de1a57 where back skirt and sweep meet. It is gone in 1e5d245. Left over: in the bow pose at 1 s a horn's tip pokes through the mantle's edge.
- Flicker in motion, man, default distance, walk / run: Serpent e38054f 1.64 / 1.85, Steel fe01439 2.19 / 2.33.
- Serpent's final game pictures wait for one more small paint fix. In the trial render the teal is close to the cobbles at Greyharrow at default distance.
- Painted Steel in the development build (`devshots.mjs scenes`): readable at all three distances in all three lights on both bodies. Brookhollow is the weakest. Also passed in the independent review.

## Casting at full speed in the development build (Collin's review of December 26)

The build (`tools/char/lab/devgame.mjs`) is the real game with the new bodies, the benchmark sets and the corrected cast, on its own port. Nothing live changes. The live game
has no spellcasting and its shipped bodies are not these, so this build is where the clip is integrated; F9 plays it, F6 to F8 change armor, weapon and body.

- Played at 60 frames a second at Whisperflow Landing, both bodies, all three sets (paint 8054980), front and side, 386 frames each, half a second of idle before and after.
- Clearance: `devshots.mjs inside` tests which forearm and hand points are truly enclosed by the bare trunk. Corrected: none, either arm, any frame, both bodies, blends included.
  The same test on the original clip finds up to 68 of 230 points, 56 mm deep (male), and 67 of 259, 41 mm (female), in the three known moments. Every 30th of a second for the original.
- The older front-of-trunk measure reads wrongly when an arm hangs beside the body, so its negative values for the right arm and for the idle are not faults.
  Its 189 and 152 mm above are distances behind the front of the skin, not depth.
- Armor: no stretching in any frame. Steel and Serpent arms do not cross the body armor. Echohewn sleeves graze robe and mantle at up to 5 points, as already accepted. Skin at most 13 points, at Echohewn's bare hands.
- Motion: the first run started too abruptly (left hand 5.1 m/s in the first tenth of a second), so the blend is now .4 s in and .45 s out. After that the left hand peaks at 2.6 m/s (male) and 2.3
  (female), largest change between frames .73 and .56. The right hand's thrust at 2.4 s is the original's own, 3.8 and 3.3 m/s. No pop seen in the fast moments viewed frame by frame.
- Judged from frames and numbers, not by watching it play. The independent review passes clearance; motion quality stays open until Collin has watched the two videos.

## Corrected Steel models, untextured (84c7c7d)

Passed on both bodies. No stretching; skin 1 to 3 points at the man's head in seven moves, none on the woman; 332 and 288 crossings, equal to the modeling thread's own run.
Fists viewed from four sides holding sword, warhammer, spear, shield and bow on the man, bow only on the woman: the plates close round the handle and stay on the fingers.
Attachment, not geometry: at full draw the arrow runs through the left fist, as it did through the bare glove in 67360e5.

## How to run (from the Lowmark folder; pictures and numbers go to `.work/char/suite/`, not committed)

| Command: `node tools/char/lab/lab_suite.mjs ...` | What it does | Time |
|---|---|---|
| `test --wear steel --from benchmarks --sheet --out steel_new` | 29 movements scanned every 0.08 s and 15 stress poses, both bodies; a picture of each at its worst moment, close-ups of the 12 worst findings | 1 min |
| `near --wear steel --from benchmarks --spots "STRESS crouch@0:shin_L:40"` | close view of any moment and bone | seconds |
| `mix --sets benchmarks:steel,models:boarhide,models:ridgewool` | nine outfits in which every neighbouring pair of pieces from three sets meets once | 2 min |
| `hair --heads benchmarks:steel_head` | every hairstyle and beard under a head piece, with the share that comes out through it | seconds |
| `board --sets models:steel,benchmarks:steel --concept research/.../sheet.png` | matched before-and-after sheet: concept, shape only, neutral light, game daylight and finish, game camera at true pixels, mesh, without head piece, poses, single pieces, pack icons, counts | 20 s |
| `cost --wear steel --gpu high-performance` or `low-power` | crowds of 1, 25, 50, 100 in shuffled order with the background load recorded | 2 to 4 min |

Give each run its own `--out` name: two threads use this folder. Each run writes `build_<mode>_<out>.json` with a hash and
save time per piece, and warns when a piece was saved again during the run.
Add `--rev <commit>` to test the benchmark pieces as committed, which avoids that altogether.

## What the test looks for

- **skin**: visible skin that came out through the shell that covered it at rest.
- **layer**: one shell come out through another that covered it at rest. Some are out of sight, so look at the close-up.
- **stretched**: a metal shell whose edges change length by more than 5 percent.
- **item**: a held item cutting into a worn piece, away from the hands.
- **open**: places where skin was removed and nothing lies over it. Counts high at bent toes and knees without a visible
  hole, so it is only a hint. Hands are left out.

A flagged item is a place to look, not a verdict. Every problem is then labelled by eye:
**geometry** (shape or clearance), **weighting** (which bone, how much), **animation** (the pose itself drives it) or
**attachment** (socket, held-item position or head-piece mounting).

There is no clip for crouch, kneel, an overhead hold, lunge or head turns. Those are hand-set stills and every
picture says STRESS POSE. Hit reaction and defeat are real clips; the hit is laid over the idle, as in the game.

## Casting clip: the left arm went through the body

Cause: animation. On the bare body the left forearm is inside the trunk at 1.04 to 1.2 s, 2.32 to 2.56 s and 3.76 to 4.0 s, up to 189 mm behind the
front of the skin on the male and 152 mm on the female. Earlier notes only had the moment at 2.4 s.

`lab_suite.mjs armfix` makes a corrected copy, `cast_clear`, for each body. It swings only the left upper arm forward, at most 35 to 36 degrees, blended in and out. Every
other bone and the length are unchanged. The original clip and the live game are untouched. The copy is lab data in `.work`; the command rebuilds it.

- Bare body: at least 60 mm clear at every moment measured, both bodies.
- Steel (67360e5) and Serpent (bc22f58): gauntlets, bracers and hands stay outside vest, belt and buckle in the close views, both bodies.
- No stretching, and crossings are the same within 5 points (Steel) or equal (Serpent), so the shoulders did not get worse.
- The right arm was checked too: it passes beside the body, not through it.
- Smoothness at 60 frames a second (`smooth`), every frame from 2.2 to 2.58 s also viewed: the hand peaks at 3.2 m/s against 2.7 on the male and 2.7 against 2.3
  on the female. The largest change of speed between two frames is 1.4 against 1.6 m/s on the male and .91 against .88 on the female, so the copy adds no jolt.
- Reviewed: passes from stills (`benchmarks/review/CASTING_CLIP.md`). No person has watched it play yet. For the live game it needs approval and the same change in the game's own clip.

## Painted Steel, final torso and ring mail (67360e5)

Full movement run repeated because the torso's shape changed (5b0fa2d). No stretching; skin as before (single points on the male, up to 3 in casting; none on the
female). The male's mail no longer breaks through the backplate at the armhole in the run; the female's plate edge there still looks slightly
dented. Mail on top of the shoulder reads as mail. The comparison sheets were remade from this commit. Speed was not measured again: same triangles, about 2 percent
more GPU vertices.

## Echohewn Mantle, final paint (8054980)

Passes the full movement run on both bodies: nothing stretches, skin only at the hands, crossings 807 points on the male and 719 on the female. In idle, walk, run and casting nothing
shows beyond the reviewer's accepted list. Comparison sheets made from this commit.

- **Shimmer at the game's camera** (same method and scale as Serpent below, male / female; Steel is 67360e5):

| Camera | Movement | Echohewn painted | Echohewn plain | Steel painted |
|---|---|---|---|---|
| Default, 7.5 m | slow turn | 1.54 / 1.53 | .64 / .66 | 1.20 / 1.15 |
| Default, 7.5 m | walk | 2.14 / 2.07 | 1.11 / 1.08 | 2.17 / 2.14 |
| Default, 7.5 m | run | 2.46 / 2.46 | 1.51 / 1.49 | 2.34 / 2.36 |
| Close, 3.6 m | walk | 1.89 / 1.90 | 1.02 / 1.04 | 2.02 / 2.08 |
| Far, 12 m | walk | 1.54 / 1.49 | .81 / .78 | 1.51 / 1.46 |

  About the same as Steel when moving, somewhat higher in a slow turn.
- **Speed**, male, milliseconds a frame. Little else was running; none of 104 rounds was disturbed:

| Graphics chip | Characters | Pieces, untextured | Pieces, painted | One merged mesh, painted |
|---|---|---|---|---|
| RTX 5070 | 25 / 50 / 100 | 6.9 / 12.5 / 21.3 | 7.2 / 12.2 / 21.6 | 4.5 / 9.1 / 16.2 |
| Radeon 780M | 25 / 50 / 100 | 7.3 / 12.5 / 26.1 | 8.3 / 12.8 / 26.0 | 6.0 / 11.5 / 21.7 |

  Paint costs at most 1 ms. Merging the pieces saves more than any cut in triangles would.

## Echohewn Mantle, the woman's torso with solid horns (c8546de), untextured

Passes. Full movement run on the female: nothing stretches, skin only at the hands, crossings 714 points (749 before). The horns keep their length and no longer sink into the mantle at the start
of the cast. The mantle is smooth in front at six moments of the walk. This replaces the two horn faults listed for a77bf30.

## Echohewn Mantle, new weights (a77bf30), untextured

Passes. Full movement run on both bodies: skin only at the hands; crossings 817 points on the male and 749 on the female (846 and 785 before).

- **Fixed:** the back tail is whole in casting (8 moments from behind) and the run (16); the female's mantle is smooth in front in the idle, walk and run.
- **Small, weighting:** the female's horns shrink by up to 15% for a moment in casting, the chop and the fall. It is the only part of any benchmark set that changes length. Hard to see.
  At the start of her casting clip the lower half of the right horn sinks into the mantle. Both acceptable.
- The female's ragged brown tip at the hem in the run (.19, .25 and .875 s) is still there.

## Echohewn Mantle, second build (a7c9a7f; the woman's legs from 9adab45), untextured

Passes; ready for paint. Full movement run on both bodies, the female on 9adab45: nothing stretches, no skin outside the hands, crossings 846 points on the male and
785 on the female (860 and 901 before).

- **Fixed:** the torn skirt in the run, 16 even steps viewed on each body from behind; the slit in the mantle in casting; the nick under the right horn at 3.84 s;
  the trouser corner in the female's walk, 12 steps viewed.
- **Small, left as it is:** a ragged brown tip at the female's hem at .19, .25 and .85 s of the run, and small slits at the male's right hip at .5 s.
- **Small, animation:** the female's left thumb dips into the skirt for a moment in the walk (1.65 s). Her arm swings close to the body; the shape is not at fault.
- **Stress pose only:** in the crouch, dark patches of the layer below show on the front of the skirt, clearest on the female, and the edges at the back of the hips are ragged.
- Beards all fit in the reshaped hood; other hair must still be hidden. Nine mixes on each body with Steel and Serpent look sound. In the two-handed swing Serpent's bracers cross Echohewn's sleeves.
- **Speed:** a repeat was spoiled by other programs (26 of 32 rounds flagged) and is not used. The figures of the first build stand: this one has 76 fewer triangles on the male.

## Echohewn Mantle, first build (3d4b738, untextured)

Full movement run on both bodies (45 movements and poses). Nothing stretches. Crossings: 157 with 860 points on the male, 176 with 901 on the female, fewer than Serpent.
The skin found at the hands is the bare palm and thumb beside the wraps, as designed; one tiny spot on the male in the one-handed swing. Walk and idle look clean from behind.

- **Worth fixing, weighting:** the back of the skirt in the run, both bodies. The boot of the trailing leg comes through beside the middle tail and leaves dark ragged gaps
  (.19 to .25 s, smaller at .81 to .88 s), and torn bits of the outer sweep's lining show at the right hip (.42 to .5 s, more on the male). Players run seen from behind.
- **Smaller, weighting:** casting at 1.04 to 1.2 s, a long dark slit in the back of the male's mantle, a short one on the female. Casting at 3.84 s, a dark nick in the mantle under the right horn.
- **Stress poses only:** in the crouch the sweep and tails cross at the hips with ragged edges.
- **Hair:** must be hidden under the hood, as with Serpent (coiled 80% outside on the female). All ten beards fit in the opening.
- **Mixed outfits** with Steel and Ridge Wool: nine mixes on each body look sound; the crossings are at hoods, collars and waists.
- **Speed**, male, milliseconds a frame; 4 of 80 rounds flagged and left out:

| Graphics chip | Characters | Pieces | One merged mesh |
|---|---|---|---|
| RTX 5070 | 25 / 50 / 100 | 7.8 / 11.3 / 21.3 | 4.1 / 8.7 / 15.9 |
| Radeon 780M | 25 / 50 / 100 | 8.0 / 14.2 / 27.8 | 6.6 / 10.9 / 21.1 |

  About the same as Serpent with 4,500 fewer triangles: the number of separate pieces costs more than the triangles do. No trimming needed.

## Stillwater Serpent, final paint (5de92d1)

Passes the full movement run on both bodies: no stretching; crossings 1,250 points on the male and 1,306 on the female (1,381 before). The holes in the female's front shoulder scales are closed
on both sides at the six run moments viewed. Small marks remain in casting, the bow draw and the run, accepted by the reviewer. Comparison sheets made from this commit. Shimmer and speed not measured again.

## Stillwater Serpent, painted (d479aea)

Full movement run on both bodies: no stretching, skin as in 60c1d1c (single points on the male, none on the female), crossings about the same.

- **Open, weighting, worth fixing before Collin's review:** a ragged dark hole in the female's left front shoulder scale, where a corner of the layer below comes
  through. Seen in the run at .2, .3, .4, .5, .7 and .9 s and with the arms overhead (stress). In 3c008c7 it was there at .4 and .5 s only, so the new mantle weights widened it.
  The male has only a small dark speck at .2 s. Her right shoulder is fine.
- **Shimmer at the game's camera** (`shimmer`: 1600 by 900 with the game's finish pass, against the same frame at four times the size; brightness steps of 255,
  average over the character, male / female; plain = same shape in one color per piece):

| Camera | Movement | Serpent painted | Serpent plain | Steel painted (67360e5) |
|---|---|---|---|---|
| Default, 7.5 m | slow turn | 1.10 / 1.08 | .44 / .40 | 1.20 / 1.15 |
| Default, 7.5 m | walk | 1.82 / 1.81 | .98 / .91 | 2.17 / 2.14 |
| Default, 7.5 m | run | 1.98 / 1.99 | 1.15 / 1.14 | 2.34 / 2.36 |
| Close, 3.6 m | walk | 1.66 / 1.69 | .97 / .97 | 2.02 / 2.08 |
| Far, 12 m | walk | 1.35 / 1.28 | .70 / .63 | 1.51 / 1.46 |

  Serpent is steadier than Steel in every test. The reed straps are quiet. What flickers is the thin pale rims, the clasp and the belt buckle; on Steel the buckle,
  the mail at the neck and the bright chest border. A measurement, not a person watching the game; the live game was not used.
- **Speed**, male, milliseconds a frame, clean rounds only. Other programs were busy: 36 of 104 rounds flagged and left out, and some figures rest on one clean round.

| Graphics chip | Characters | Pieces, untextured | Pieces, painted | One merged mesh, painted |
|---|---|---|---|---|
| RTX 5070 | 25 / 50 / 100 | 6.9 / 11.7 / 21.5 | 6.8 / 12.6 / 21.8 | 4.5 / 9.1 / 15.9 |
| Radeon 780M | 25 / 50 / 100 | 8.9 / 14.4 / 27.6 | 9.0 / 14.8 / 28.6 | 7.7 / 12.4 / 24.1 |

  Painting costs at most about 1 ms. It raises GPU vertices, body included, from 25,475 to 42,228 on the male.

## Stillwater Serpent, new mantle weights (60c1d1c, untextured)

Passes; ready to be painted. Full movement run on both bodies: no stretching, skin as before. Crossing points nearly halved, from 2,492 to 1,221 on the male and
from 2,400 to 1,405 on the female (both runs include the corrected casting copy).

- **Fixed:** no rims through the upper row in the walk (5 moments), idle (3) or run (5), both shoulders, both bodies.
- **Small, weighting, casting only:** on the male's right shoulder from behind, a narrow ragged tear between two scales (1.2, 2.4 and 4.4 s); on the female, a dark
  corner of the layer below shows through a lower back scale (0.6, 1.2 and 2.4 s). Both are smaller than the gaps in 3c008c7 at the same moments. Worth a try if the weights are opened again.
- **Bow draw:** scales on the drawn-in shoulder bunch and overlap unevenly, clearest on the male. Acceptable.

## Stillwater Serpent, final torso (3c008c7, untextured)

Full movement run on both bodies: no stretching, skin as in the third build, crossing points 2,395 on the male and 2,309 on the female (2,433 and 2,316 before).

- **Fixed:** the big scale in the middle of the back is whole on both bodies, at 24 even steps through the run and 24 through the walk. The male's armhole is smooth in the run.
- **Open, weighting, worth fixing:** seen from behind, the pale rims of the lower scale row poke through the upper row at the back of both shoulders. Walk, at every step viewed:
  long marks on the female, small ones on the male. Idle: marks on both. In the rest pose they are almost gone, so the rows drift apart in motion. It was already in bc22f58 and was missed there.
- Speed not measured again; not needed for a change this small.

## Stillwater Serpent, third build (bc22f58, untextured)

Passes the movement test on both bodies: 44 movements and poses, no stretching, skin as in the second build (one or two points on the male, none on the
female). Crossing points fell again, to 2,433 on the male and 2,316 on the female. Both must-fix flaws are gone in the views taken: the front mantle scales in casting
(2.4 and 3.84 s) and the male's sleeve in the run (0.88 s). The strap tips are clean in the walk and run.

- **Open, animation:** cast 2.4 s, the left bracer cuts into the vest and belt, both bodies. Without the bracer the bare forearm sinks into the vest at the
  same place, so the clip puts the arm inside the body. A slimmer bracer would only shrink the mark; the arm needs moving outward in the clip.
- Mixed outfits (numbers for both bodies, pictures of the male) show nothing new: the Ridge Wool tunic's hem through the skirt, and its hood in the front scales. Hair is as
  before, hidden under the hood; the hood did not change.

## Stillwater Serpent, second build (bc90068, untextured)

Passes the movement test, with two flaws for the modeler to fix or accept. Full run on both bodies: 44 movements and poses, nine mixed outfits, all hair,
close views with skin marked and a bright background. No stretching. Skin: one point in 10 movements and two in the bow draw on the male, none on the female.
Crossing points fell from 4,296 to 3,003 on the male and from 3,900 to 2,823 on the female.

- **Fixed in the views taken:** skirt in walk, run and swings; sleeves in the two-handed swing; shoulder scale in mining; the middle of the chest in casting; the gap at the hip in
  the fall; the nape with the head down. The hole in the female's rear scale is down to a dot of a few pixels.
- **Open, weighting:** cast 2.4 and 3.84 s, a front mantle scale is cut off by the cloth and neck folds over it, clearest on the male.
- **Open, geometry:** run 0.88 s from behind, the male's sleeve pushes a jagged point into the mantle at the armhole.
- **Minor, geometry:** the tips of the hanging straps look nibbled where the skirt edge cuts them, seen from behind.
- Hair must still be hidden under the hood. In mixed outfits the Ridge Wool tunic's hem still comes through the skirt, and its hood cuts the front scales.

## Stillwater Serpent, first build (1d2ac76, untextured)

Superseded: it is being revised after `benchmarks/review/SERPENT_GEOMETRY.md`. 44 movements and poses on both bodies: no stretching, at most one skin
point in any of them. Faults sent to the modeler for the same pass:

| Problem | Where seen | Label |
|---|---|---|
| Skirt scales sink into each other and leave jagged wedges | walk and run 0.88 s from behind, one-handed swing 0.64 s, both | weighting |
| Front mantle scales leave with the arms and bare the plain under-mantle | cast 2.4 s, both | weighting |
| Outer shoulder scale stands off the raised arm | mine 0.56 s, both | weighting |
| Sleeve and shirt break through each other | two-handed swing 0.6 s, cast 3.84 s, run 0.88 s, male | geometry |
| Neck folds cut each other under the chin | cast 2.4 and 3.84 s, clearest on the male | geometry |
| Small dark hole in a rear mantle scale | run 0.88 s, female | geometry |
| Small gap between skirt and belt at the hip | fall 1.52 s, both | geometry |
| Skin at the nape | head fully down (stress), female | geometry |

Hair must be hidden under the hood (coiled up to 71 percent outside it); beards sit in the opening. Mixed: the Ridge Wool tunic's hem comes through
the skirt, and the Ridge Wool hood cuts the neck folds.

## Painted Steel (paint commit ea7f15a, meshes of 079a7af)

Full run on both bodies, 26 December: 29 movements, 15 stress poses, nine mixed outfits, all hair and beards, close views in neutral light with the
reflection. No plate stretches. Skin through the armor: single points in 6 movements on the male (at most 3 points), none on the female.
Same triangles as the untextured build, and the same crossings within a few counts. Nothing here stops the comparison sheets.

| Problem | Where seen | Label | Weight |
|---|---|---|---|
| Mail on top of the shoulder is painted plain brown and reads as bare skin when the cap lifts. It is not skin and not a hole (checked with skin marked and a bright background) | two-handed swing 0.6 s, stronger on the male | paint | fix |
| Mail breaks raggedly over the backplate's edge at the armhole. Paint makes it much plainer than before | run 0.4 and 0.88 s, both, worse on the female | geometry | fix when the torso is next opened |
| Hip rows cut through each other: jagged pieces beside the belt | one-handed swing 0.64 s, both; two-handed swing 0.96 s is mild | weighting: hips against thigh | fix or accept; brief moments |
| Row ends fold up through belt and rear plate | crouch (stress), both, worse on the male | geometry | no such clip in the game yet |
| Buckle sinks between the thighs | male crouch (stress) | geometry | as above |
| Bare mail at the front of the shoulder | two-handed swing, casting | weighting: the known cost of the stacked plates | acceptable; reads as mail |
| Collar and shoulder cap fold into each other beside the neck | cast 3.84 s, two-handed blow 0.4 s | attachment: chest collar against upper arm cap | minor |
| Thin light line between skirt and belt | male defeat 1.52 s | geometry | minor |
| Specks of skin at the nape | head fully down (stress), both | geometry | minor |
| Hammer and shield pass through armor | carry, run, block | animation | not the armor |

**Final paint, 3eeeae9:** the shoulder-top mail is now dark and no longer reads as skin (two-handed swing 0.6 s, both bodies). Positions, weights and
triangles are byte for byte those of ea7f15a in all ten files, so the movement results stand. Comparison sheets were made from this commit with
`board --sets models:steel,painted:steel --rev 3eeeae9`; they show the concept sheet, so they stay out of git.

Casting is otherwise clean: the three shoulder plates stay stacked and the arm opening shows painted mail.
The helmet must hide hair and beards, as before. In mixed outfits the Ridge Wool hood on Steel's collar is still the weakest pair.

## Steel, fifth build (commit 079a7af): shoulder plates all on the upper arm

Movement test rerun on the committed files, 26 December. **The shoulder plates stay stacked on both bodies**, in every movement viewed (cast, chop,
bow, slashes, hit, run, walk, fall, crossbow, overhead). No plate stretches; skin shows in 1 movement on the male (3 points), none on the female.
What it costs: the cap now sinks into the chest plate and collar more often, with a clean edge that reads as overlap (geometry, acceptable);
from behind, the cap's inner edge lifts off the collar in walk and run (geometry, minor); more mail shows at the front of the shoulder.
Also seen, and already there in the build before: the mail breaks raggedly over the edge of the backplate at the armhole when the arm
goes forward in the run, worse on the female (geometry: mail too close to the plate's edge).

## Steel, fourth build (commit ce74fa1): woman's neck closed

Movement test rerun on the committed files, 26 December. Her chin speck with the head back is gone. No plate stretches; skin counts as before.
With the head fully down (stress pose only) a small spot of skin still shows high on the man's nape and slivers at both sides of hers,
seen from behind under the helmet's rim (geometry, minor).
**Correction:** the ragged edge in the cast at 3.84 s, on both bodies, is the second shoulder plate cutting up through the shoulder cap. It is not
the sleeve or the chest plate, as the tables below say. Label: weighting and clearance, cap on the shoulder bone, second plate on the upper arm.
The dark patch in the same moment is separate: the breastplate's arm opening, uncovered when the shoulder plate swings away.

## Steel, third build (commit 9611b2b): feet and helmet changed

Movement test rerun on the committed files, 26 December. **The heel is fixed on both bodies**: close views in idle, chop, crouch, run and the
fall show nothing through the heel plate. No plate stretches; skin shows in 1 movement on the male (3 points) and none on the female.
The ankle cuff still crosses the soft inner boot in 20 to 26 movements, but no close view shows it. The wider helmet mail crosses the
collar's under-layer more often (up to 16 movements on the female), mail on mail and not noticeable in the close views.
New and small: a speck of the female's chin shows under the face plate with the head tipped back (stress pose; geometry).
Everything else in the list below still stands.

## Steel, second build (commit 97e43b6), untextured

Full run, 26 December, no file changed during it. 15,742 / 15,736 triangles and 15,256 / 15,266 GPU vertices (male / female), 5 meshes, 5 materials.
No plate stretches in any of the 44 movements and poses. Skin shows in 2 / 0 movements, at most 3 points.

| Problem | Where seen | Label |
|---|---|---|
| **Heel: the soft inner boot comes through the heel plate in ragged patches** | both bodies, already visible standing, worst in chop and crouch; about 20 movements | weighting: the inner boot follows the shin 70% and the heel plate follows the foot. Below the ankle it should follow the foot only |
| Side hip row through the first row and rear plate, 24 to 35 mm | male 15 movements, female 7 | weighting: hips against thigh |
| Buckle and belt front sink between the thighs | male crouch (stress); female is clean | geometry |
| Dark corners where the hip rows meet the belt at the back | crouch (stress), both | geometry |
| Sleeve and shoulder plate against the chest plate, 35 mm | cast 3.84 s, overhead | geometry and attachment |
| Knee cap leaves the inner knee bare at the deepest bend; kneeling is covered | crouch (stress) | geometry, minor: much better than before |
| Helmet against collar, up to 28 mm (chin into collar) | 3 movements each | geometry, minor |
| Hammer and shield carry poses | carry, run, block | animation, not the armor |

Fixed since the first build: waist plate over the belt, slit beside the buckle, toe and foot plates through the sole.
Hair fits better but the helmet must still hide it (male shoulder 28%, female coiled 66%). Beards are unchanged.
Mixed outfits have the same weak places as before: Ridge Wool hood on Steel's collar, and Steel hips under the other sets' coats.

## Steel, first build: overnight set against the revised, untextured set

Full run on commit efd7a9b (files saved 9:47 AM Eastern, 26 December; none changed during the run). The independent review
(`benchmarks/review/STEEL_GEOMETRY.md`) asks for shape changes, so the next build needs this run again.

| | Overnight, male / female | Revised, male / female |
|---|---|---|
| Metal plates that stretch | 10 on each body, down to about 35% of their size | none in any movement or pose |
| Movements with skin coming through | 19 / 4 of 44 | 2 / 0 of 44, at most 3 points |
| Triangles worn | 5,743 / 5,679 | 13,854 / 13,834 |
| GPU vertices worn | 5,870 / 5,986 | 13,769 / 13,777 |
| Meshes and materials | 5 and 5 | 5 and 5 |

Open, both bodies unless noted. Depths are the deepest point found.

| Problem | Where seen | Label |
|---|---|---|
| Sleeve and mail bulge through the chest plate at the armhole, 34 mm | cast, 26 movements (male), 14 (female) | geometry: see the trial below |
| Shoulder plate and chest plate cross with a ragged edge | cast 3.84 s | attachment: two rigid plates on different bones |
| Side hip rows cut the rear plate, about 30 mm, down from about 30 movements | 10 and 6 (male), 7 and 6 (female) | weighting: hips against thigh |
| Waist plate crosses the belt and hip layer, up to 35 mm | hit 1.04 s, chop 0.56 s, bends | geometry: clearance at the belt |
| Dark slits below the belt at the back | female crouch (stress) | geometry |
| Dark slit in the front hip plate beside the buckle | female chop 0.56 s | geometry |
| Knee front is bare mail at deep bend | crouch (stress) | weighting. An earlier version of this page called the knee good; the test cannot see bare mail and the reviewer is right |
| Helmet neck layer against the collar, 28 mm | 3 movements (male), 9 (female) | geometry: collar height |
| Toe plate and foot plates cross the sole, 35 mm | 10 movements with a bent toe | weighting: rigid plates over a soft sole |
| Lower shoulder plates flip up beside the helmet | overhead (stress) only | geometry, minor |
| Hammer passes through helmet and hips; shield edge cuts glove and breastplate | carry, run, block | animation: the overnight set has it too |

**Weighting trial for the armhole.** In memory only, the under-layer points covered by a chest or hip plate were tied to that
plate's bone. Tying trunk points only (99 on the male) changed none of the crossings. Tying sleeve points as well lowered the count by 8%
but raised movements with skin showing from 2 to 9 and tore the sleeve on the female. So weights alone do not cure it. Remove the
covered part of the sleeve and mail under the plate, keeping a margin at the armhole, or cut the armhole wider.
The female's trunk-only trial is void, because her files were saved again before it ran.

**Hair.** Most hairstyles come out through the closed helmet (male tousled 21%, shoulder 35%; female coiled 79%, twin braids 36%), so it
must hide hair. Beards come out too: goatee 38%, braided 30%, long 25%, full 23%, circle 18%, short 11%. Moustaches fit.

**Mixed outfits** with the overnight Boarhide and Ridge Wool, worst first: the Ridge Wool hood against Steel's collar (33 mm, visible
standing and walking), the Steel helmet's neck layer against other collars (up to 34 mm), Steel's waist plate over other sets' legs
(up to 35 mm in a run), Steel's hips through the Boarhide coat (up to 24 mm), and Steel forearms against other torsos in casting (24 mm).
Collar height and waist need one shared limit across sets.

Not tested yet: anything textured, Serpent and Echohewn.

## Speed

Clean baseline, 26 December 12:26 to 12:32 PM Eastern, after the leftover hidden browser was gone. It replaces the morning's flagged runs.
Three shuffled rounds a row, background load recorded, rounds flagged when other programs average over 15% processor or 8% of the card under
test, or when a round is 25% slower than its own kind. Every row has at least one clean round and most have three; the figures use clean rounds only.
Windows power plan: Silent. Male body, sword, shadows, 1600 by 900, untextured, median frame in ms. The two sets were run one after the other, not mixed in one shuffle, so
differences between them under about 1 ms are noise. The revised files were saved again during the RTX run; triangle counts match the Radeon run.

| Build | Draws per character | RTX 5070: 25 / 50 / 100 characters | Radeon 780M: 25 / 50 / 100 |
|---|---|---|---|
| No armor (two runs) | 2 | 2.6 to 2.8 / 6.0 to 6.3 / 12.2 to 12.5 | 3.9 / 6.8 to 7.1 / 12.4 to 14.8 |
| Overnight Steel, five pieces and sword | 14 | 6.6 / 11.6 / 21.7 | 6.7 / 12.0 / 23.7 |
| Revised Steel, five pieces and sword | 14 | 6.7 / 11.6 / 20.7 | 6.9 / 11.8 / 25.0 |
| Overnight Steel, merged into one mesh | 6 | 4.2 / 8.6 / 16.0 | 4.9 / 8.8 / 18.2 |
| Revised Steel, merged | 6 | 4.0 / 8.9 / 15.5 | 6.0 / 9.8 / 19.5 |
| Revised, merged, twice the triangles | 6 | 4.2 / 8.8 / 15.7 | 6.8 / 11.4 / 24.2 |
| Revised, merged, four times the triangles | 6 | 4.9 / 9.9 / 16.8 | 8.8 / 15.2 / 30.0 |
| Revised, merged, no shadows | 4 | 3.0 / 7.1 / 13.5 | 4.6 / 8.0 / 15.9 |

**Painted Steel and untextured Serpent**, 1:20 to 1:28 PM, four shuffled rounds a row, same scene. Textured and untextured Steel were in one shuffle.
Flagged rounds: 9 of 256; the figures use clean rounds only.

| Build | RTX 5070: 25 / 50 / 100 | Radeon 780M: 25 / 50 / 100 |
|---|---|---|
| No armor | 2.6 / 5.8 / 11.6 | 4.0 / 6.5 / 13.0 |
| Steel pieces, untextured | 7.0 / 11.1 / 20.6 | 7.4 / 12.7 / 25.3 |
| Steel pieces, color map only | 7.0 / 11.3 / 21.5 | 7.2 / 12.9 / 26.4 |
| Steel pieces, two maps and metal reflection | 7.1 / 12.0 / 21.4 | 7.4 / 12.3 / 26.3 |
| Steel merged, untextured | 4.1 / 9.1 / 15.5 | 6.3 / 9.8 / 18.9 |
| Steel merged on one 2048 sheet, color map only | 4.5 / 9.3 / 16.9 | 5.8 / 10.2 / 18.9 |
| Steel merged on one 2048 sheet, two maps and reflection | 4.4 / 8.9 / 16.6 | 6.5 / 10.8 / 22.4 |
| Serpent pieces, untextured (18,816 triangles; separate run) | 6.7 / 11.6 / 21.7 | 8.5 / 13.3 / 25.9 |
| Serpent merged, untextured | 3.8 / 8.5 / 15.6 | 5.7 / 11.2 / 20.5 |

- Texture and reflection together cost at most about 1 ms at 50 characters on either card, close to the noise. Only the merged set
  with reflection at 100 characters on the Radeon shows a clear cost, about 3.5 ms; the color map alone avoids it.
- Merging still saves more (2 to 4 ms at 50) than leaving out the reflection.
- All characters wore the same set here, so texture memory was not tested. One Steel set for one body is about 31 MB on the card with both maps,
  uncompressed (calculated from the map sizes); many different sets on screen will need compressed textures.
- Serpent does not need trimming on this evidence.

**Serpent, second build (19,760 triangles)**, 2:11 to 2:14 PM. Possibly contaminated: 32 of 80 rounds were flagged, mostly for Blender and Python work in other
threads. Clean rounds only: RTX 5070 pieces 6.5 / 10.4 / 21.6, merged 3.8 / 8.2 / 15.6; Radeon pieces 8.0 / 13.6 / 27.4 (one clean round at 100), merged
5.9 / 11.4 / 22.1. That is within about 0.3 ms of the first build at 50 characters, except where it was faster, so it needs no trimming either.

**Serpent, third build (19,998 triangles)**, 2:33 to 2:35 PM, other threads paused, 1 of 80 rounds flagged. RTX 5070: no armor 2.8 / 5.4 / 11.3, pieces
6.7 / 11.2 / 20.8, merged 3.7 / 8.9 / 16.7. Radeon: no armor 3.6 / 6.1 / 11.4, pieces 7.3 / 12.9 / 25.9, merged 5.7 / 10.6 / 20.5. This is the clean
figure to use for Serpent; no trimming needed.

What this shows:
- The revised set has almost three times the overnight set's triangles and costs about the same: no measurable difference on the RTX 5070, and
  at most about 1 ms at 50 characters on the Radeon.
- Separate pieces cost more than triangles. Merging saves 2 to 3 ms at 50 characters on both cards.
- Triangles do matter on the Radeon beyond this: four times the revised count adds about 5 ms at 50 characters.
- At 50 characters most of the frame is processor work preparing draws and skeletons.
- Suggested provisional budget: up to about 20,000 triangles a set (16,000 before Serpent was measured), one mesh and one material per piece, merged when worn. Pieces can only
  merge with one draw when they share a texture sheet or array, so decide the texture layout with that in mind.
- For distance, a merged low version without its own shadow should save most. Untested.

Still missing: many different textured sets at once, low versions for distance, phones or older laptops.
