# Steel benchmark: geometry recheck, round 2

26 December 2026. Reviewed build: commit 97e43b6, both bodies, untextured. Advice only; Collin alone approves art.
First review: [STEEL_GEOMETRY.md](STEEL_GEOMETRY.md).

**Verdict: torso, legs and hands pass. Feet and head do not pass yet, for two small, specific faults.**
Texturing can start on torso, legs and hands. Hold the feet and head until the items below are fixed and I have looked again.
If all five pieces will share one texture layout, wait for the feet and head before fixing that layout.

Evidence: [steel_geometry_recheck.jpg](steel_geometry_recheck.jpg). Top row: my clay renders. Middle: heels in run, walk and run, toes standing,
helmet alone. Bottom: hips in a two-handed swing (close, then far), hips from behind in walk and run, casting (close, then far).
I checked the must-fix list on my own renders first, then ran the movement test and took close views, then read the modeler's notes.
Far views show the figure about 170 pixels tall, roughly its size at the default game camera. They are not the game camera itself.

## Must fix

**Feet, both bodies**
1. The dark mail shoe tears through the steel heel plate in ordinary walking and running, in large ragged patches. The player sees their own heels
   more than any other part of the boot. It shows clearly in close and zoomed views, and is too small to make out in my far view.
   The heel plate and the mail under it do not move together. Remove the mail that lies under the heel plate, or give both the same movement.
   The movement test flags the heel and shoe parts of the feet but they are not in its worst-twelve list, and the modeler's notes do not mention it.
2. Neighboring foot plates cut through each other when standing still: a grey patch on the tip of the toe, another on the instep. They will show as
   broken shapes under any texture. Separate the surfaces.

**Head, man**
1. Worn alone, the neck breaks through the mail at the nape and leaves torn black pieces hanging below the neck guard. It shows from behind while standing.
   Widen the mail to clear his neck, or end it higher under the neck guard. The woman's is whole when standing, with a small notch at the nape; fix it the same way.

## The first list, item by item
| Item | Result |
|---|---|
| Head: crown | Fixed. Round dome, small point |
| Head: face plate | Fixed. Cheek planes and a strong ridge |
| Torso: shoulder cap gap | Fixed. No light through, and the raised peak still shows in black |
| Torso: barrel waist | Fixed. The side panels work, and both waists are narrower |
| Torso: waist plate over the belt in a crouch | Partly. Better on the woman. On the man the plate still covers the belt and the buckle tilts. Wait for the fitted review |
| Legs: hip rows two and three | Fixed. They now sweep from the navy panel as on the sheet |
| Legs: dark triangle, third row | Fixed |
| Legs: knee size and gap | Fixed. The best single improvement |
| Legs: knee uncovered in a crouch | Fixed in my pose and in the lab's |
| Legs: buckle | Fixed. Symmetrical and clear |
| Hands: hand plate | Fixed. The knuckle plate suits it |
| Feet: open slot and hollow heel | Fixed standing. The closed shoe causes the new fault above |
| Feet: torn mail when worn alone | Fixed |
| Feet: toe | Rounded, but see the grey patch above |

## The faults the modeler reports as open
| Fault | Far view | Close or inventory view | When to fix |
|---|---|---|---|
| Hip plates crossing in ordinary movement, up to about 35 mm | Not visible | Standing, as in the inventory: none. Close up in the two-handed swing, a jagged overlap line in the side rows. Walk and run looked clean in the moments I viewed | Fitted review |
| Mail sleeve over the chest plate | Visible in casting, as a dark patch across the chest | Clear in casting and arms crossed | Fitted review, but it must be solved there. Mostly the arm's path, so adjust the movement or slim the sleeve |
| Dark slits behind the belt, deep crouch | Not visible | Clear close up, on both bodies. The man's belt is broken up too | Fitted review. No game movement uses this crouch yet |
| Chin meeting the collar | Not visible | Slight. The chin sits behind the collar rim, which reads as natural | Can wait. Optional |

None of these four needs new plate shapes, as far as I can judge, so painting torso, legs and hands now is a small risk. If a later fix changes a shape, that area will need repainting.

## Is any of the 15,742 / 15,736 wasted?
Some, and it is modest. I counted triangles that no outside direction could see, from four points on each triangle, at rest.

| Piece | Triangles, man / woman | Hidden even when worn alone |
|---|---|---|
| Head | 2,048 / 2,048 | 14% / 14% |
| Torso | 4,172 / 4,168 | 17% / 18% |
| Hands | 2,228 / 2,226 | 6% / 8% |
| Legs | 4,406 / 4,406 | 9% / 10% |
| Feet | 2,888 / 2,888 | 27% / 29% |
| Set | 15,742 / 15,736 | 2,276 (14%) / 2,495 (16%) |

- The feet are the one real case: the full mail shoe continues under the plates. Removing it there saves triangles and fixes the heel fault together.
- The rest is mostly closed undersides, some of which appear in motion. Do not cut them by this number.
- The rise since round one went into shapes that show. I would not reduce the visible geometry. No speed was measured for this build.

GPU vertices are 15,256 / 15,266, one material per piece, matching the modeler's table.

## Judgments that changed
Silhouette, proportions and front-to-back consistency: **Pass**. Construction and cohesion: **Revise**, only for the feet and head faults above.
Character art direction: **Pass for shape**, still not judged with the approved hair. Texture and full animation: not judged.

## Optional
- The mail drape under the helmet ends in a plain straight cut in front. A rolled or scalloped edge would look finished when worn alone.
- The tail plate still stands away from the body in side view. The modeler's reason, clearance for the leg, is sound.
- The overhead pose still flips the lower shoulder plates up beside the helmet.

## Limits
Movements were judged from selected moments, not watched in full. The game's own daylight, terrain, 20 m distance and mixed outfits were not tested here.

---

# Round 3: feet and head

26 December 2026. Build: commit 9611b2b, both bodies. Pictures: [steel_geometry_round3.jpg](steel_geometry_round3.jpg), man above, woman below.

**Verdict: feet pass, head passes. All five pieces of the untextured set have now passed.**
The torso is being changed to solve the mail sleeve, so its pass covers the 97e43b6 version only. The new torso needs its own check before painting.

| Item | Result |
|---|---|
| Mail through the heel plate | Fixed. Clean from behind at four moments each of walk and run, standing, and in the deep crouch |
| Grey patches on toe and instep | Fixed. Two small creases remain at the toe's lower edge, optional |
| Man's neck through the helmet mail | Fixed. Clean standing, walking, running and with the head turned. The two short dark ends beside his neck are the edge of the mail |
| Woman's notch at the nape | Fixed |

Feet are now 2,634 / 2,610 triangles, down from 2,888. The head is 2,144 on both, up from 2,048.

**For the fitted review:** the helmet mail now ends higher at the back. With the full set on, a strip of the woman's bare neck shows between helmet and
collar when her head bends fully down (a test pose, visible even in the far view), and a thin sliver shows at one moment of casting. The other thirteen
game moments I viewed from behind were covered. The man showed none. A slightly taller mail collar at her nape would close it. That sits on the torso,
so it is cheapest to do now, with the sleeve.

## Torso opening and collar (commit ce74fa1)

**Passes on both bodies; the torso can be painted.** The dark chest patch in casting is the breastplate's own arm opening, uncovered when the shoulder plate swings away. The sleeve does not come through the plate. The opening's edge sits about 2 cm inside the shoulder joint, so making it smaller would put steel in the arm's path when the arms cross. It reads as a hole mainly because the mail is one flat dark tone. The paint must show clear mail there, and I will check cast@2.4 and cast@3.84 again on the painted torso.

The woman's higher mail collar and the fuller mail under her helmet's chin also pass, with and without the helmet.

## Shoulder plates on the upper arm (commit 079a7af)

**Passes on both bodies; paint this version.** I compared it with ce74fa1 in idle, walk, run, casting, bow, hit, block, chop, mining, both sword swings, arms crossed and overhead. The ragged cut between cap and second plate was real and is gone: the three plates now stay evenly stacked. The caps lying over the back plate in mining and overhead look natural. I saw no mail coming through the caps in these poses.

The cost is that more bare mail shows at the front of the shoulder in the two-handed swing (slash_2h@.6). It reads as an arm opening, so I accept it, but it is one more reason to paint that mail well. I will look at it again in the fitted review, along with the roughly 30 cap-against-mail counts the test gives on the man.
