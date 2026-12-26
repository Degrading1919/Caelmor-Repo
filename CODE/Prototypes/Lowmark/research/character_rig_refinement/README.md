# 5k rig refinement: male and female, 26 December 2026

**Status: experiment, for review.** The live game, both bodies and all shipped files are unchanged. No body is frozen and no production UV work has begun. Follows the [three-candidate comparison](../character_rig_comparison/README.md).

The male sections come first, then [the slash and bow repairs](#slash-and-bow-repairs) and [the female](#female-5k).

## Male results

| 5k male | Before | Refined | Tripo rig (benchmark) |
|---|---|---|---|
| Stretched faces, shoulders, 14 poses | 428 | **38** | 33 |
| Stretched faces, whole body | 457 | **46** | 56 |
| Crushed faces, whole body | **549** | 620 | 677 |
| New self-intersections | 1,745 | **1,447** | 2,140 |
| Arm error on separately loaded clips | 62 to 66 deg | **1 deg** | 63 to 66 deg (1 deg with the same fix) |
| Left hand to a long haft at the raised chop | 29 cm | 12 cm, **0 cm** with a reach step | 22 cm |
| Walk / run foot slip | 13% / 7% | 13% / 7% | 14% / 7% |
| Bones | 39 | 39 | 70 |

Stretched means over 2.5 times the resting area; crushed means under 30% of it.

## Shoulders and armpits: weighting alone was enough

Both rigs share the same vertices, so each cause was tested separately (stretched shoulder faces):

| Joints | Weights | Stretched |
|---|---|---|
| Ours | Ours, before | 428 |
| Tripo's collarbone | Ours, before | 324 |
| All of Tripo's arm and spine joints | Ours, before | 252 |
| Ours | Tripo's | **22** |
| Tripo's | Tripo's | 35 |

The fault was in our smoothing. It counted every edge equally, so weights still jumped sharply across the tiny edges in the armpit fold. Counting edges by length fixed it with our own weights; none of Tripo's are used. **No shoulder loops were added, because none were needed.**

What remains: with the arms raised in the chop, a softer version of the armpit ridge is still visible. Tripo's rig folds there too. More faces are crushed than before, because the armpit now folds where it used to stretch.

![Close-ups](closeups_1.jpg)
![Close-ups](closeups_2.jpg)
![Poses](poses_1.jpg)
![Poses](poses_2.jpg)

## Hands and equipment

- The haft position and the finger angles are now fitted to a real haft by contact, instead of a fixed curl. The socket moved 5 cm, into the hand's opening.
- Relaxed hand, fist, one-handed weapon and two-handed tool were all tested. The fitted poses exist for both hands.
- **An extra finger bone is not worth adding.** It changed the average gap round the haft from 7.6 mm to 7.3 mm. The mitten keeps its three finger joints and two thumb joints.
- Two-handed tools need a small runtime step that brings the left hand to the haft. The slash and woodcutting clips now have this built in for hatchet-length hafts (below). Longer hafts still need the runtime step, which exists only in the lab page.
- Still imperfect: small gaps remain round the haft, because the fingers are sculpted as one block.

![Hands](hands.jpg)

## Topology and modular boundaries

- The three-edge hole is closed with one triangle. The mesh is now fully closed. All 5,034 original quads remain.
- Cut lines are stored as named point sets on one intact quad master. Nothing is separated.
- Each line follows existing edges, and its vertices were slid along the surface until level. The surface moved by 0.7 mm at most.

| Cut | Points | Uneven before | After |
|---|---|---|---|
| Neck | 24 | 10 mm | level |
| Upper arm | 17 | 26 mm | level |
| Forearm | 15 | 8 mm | level |
| Wrist | 14 | 10 mm | level |
| Waist | 30 | 13 mm | level |
| Thigh | 15 | 7 mm | level |
| Shin | 13 | 2 mm | level |
| Ankle | 13 | 7 mm | level |

**Forearm boundary: worth keeping.** It costs no polygons, and it gives rolled sleeves, bracers and long gloves a place to end that is clear of both the elbow and the wrist.

![Cut lines](cut_lines.jpg)

## Clothing test

The same test tunic shows skin at 5 to 10% of tested points on the refined body, 5 to 9% before and 6 to 10% on Tripo's. About 7% already shows at rest, so this measures the crude test tunic more than the rig. The refined weights neither helped nor hurt it.

![Tunic](tunic.jpg)

## Animation compatibility

- Clips built into the body file and clips loaded separately now agree to about 1 degree on the arms, on both 5k rigs.
- The fix acts only on a limb whose resting direction differs from the clip's by more than 20 degrees.
- Both shipped T-posed bodies give exactly the same result with and without it: 15,780 values each, no difference.
- It is in `tools/char/lab/body_patch.mjs` and is applied only by the lab server. `kit/body.js` is untouched.

![Footage](footage_frames.jpg)

## Dialogue head plan

RuneScape's own refresh pairs its avatar with [matching chatheads](https://runescape.wiki/w/Update%3APlayer%20Avatar%20Refresh%20has%20arrived!) for conversations. Proposed for Caelmor, nothing built:

1. **Shape:** a denser head made from the gameplay head, with the same skull, so gameplay hair and beards still fit.
2. **Join:** it ends on the same neck line, at the same 24 points. Extra detail starts above it.
3. **New geometry:** the gameplay face has a sealed mouth and sculpted eyes. The dialogue head needs an open mouth with inner lips, teeth and tongue, separate eyeballs, and eyelids that can close.
4. **Movement:** jaw, two eyes and eyelids as bones; expressions as blend shapes. The gameplay body keeps its single head bone.
5. **Hair and beards:** one shared origin on the head bone. Beards that cross the jaw need a second set of weights that follows it.
6. **Appearance:** one saved choice of skin, hair, beard and colours drives both heads.
7. **Portrait:** shown with the neck and the top of the worn garment, so the clothing matches.

## Slash and bow repairs

The Director spotted both faults in the first footage.

**Slash.** The source take is a two-handed swing, but its left hand floats 11 to 17 cm off the haft (9 to 16 cm on the female). Woodcutting is the same take, trimmed, so it had the same fault. The left hand is now placed on the haft just above the right, closes as it arrives and opens as it leaves. It averages 0.2 cm off while held, with a brief worst case of 4.6 cm (male) and 3.4 cm (female) near the edges of the hold. This is baked into each body's clips, so it needs no runtime code. It suits hatchet-length hafts only.

![Slash](slash_strip.jpg)

**Bow.** The `shoot` clip from Tripo's preset library is a kneeling rifle pose, so it was dropped, not adjusted. The replacement is an original clip: standing side-on, raise, draw to the jaw, hold, loose at 1.25 s, lower. It lasts 2 seconds. The bow, string and arrow are plain test props.

RuneScape reference: its bows were once held in the right hand, which made every archer left-handed, and this was later corrected ([RuneScape Wiki, Bows](https://runescape.wiki/w/Bows)). Caelmor's shipped `core/wield.js` also puts the bow in the right hand. Adopting this clip means moving bows to the left hand, and giving the string and arrow a small runtime step.

![New bow draw](bow_strip.jpg)
![The old clip](old_shoot_strip.jpg)

## Female 5k

Source: `V4/5k_poly_female.fbx`, run at 1.663 m through the same tools, with the same 39 bones, names, sockets and eight cut lines. "Before" is the same mesh with the earlier weighting.

| 14 poses, with the repaired clips | Female before | Female refined | Male before | Male refined |
|---|---|---|---|---|
| Stretched faces, shoulders | 102 | **21** | 455 | **38** |
| Stretched faces, whole body | 148 | **69** | 484 | **46** |
| Crushed faces, whole body | 502 | **498** | **547** | 587 |
| New self-intersections | 2,372 | **2,185** | 1,577 | **1,320** |
| Stretched faces in the bow draw | 6 | **2** | 38 | **0** |

The male figures differ slightly from the first table because the bow, slash and woodcutting poses changed. The Tripo benchmark has not been re-run with the new clips, and there is no Tripo-rigged female.

- **Clips:** separately loaded clips match to about 1 degree on the arms and 2 on the thighs. Foot slip is 17% walking and 9% running (male 13% and 8%).
- **Tunic:** skin shows at 3 to 6% of tested points, 3 to 8% before.
- **Shoulders:** the same soft armpit ridge as the male remains when the arms are raised to chop.

| Cut | Female points | Male points |
|---|---|---|
| Neck | 20 | 24 |
| Upper arm | 13 | 17 |
| Forearm | 13 | 15 |
| Wrist | 9 | 14 |
| Waist | 28 | 30 |
| Thigh | 16 | 15 |
| Shin | 13 | 13 |
| Ankle | 13 | 13 |

The boundaries sit at matching places, but the point counts differ, so a garment or head must be fitted to each body and cannot share one edge.

**Two things to settle in the sculpt:**

1. **Hands.** Her fingers are sculpted apart and splayed, while the male's are one mitten. The shared bones close them as one block, so her grip encloses 67% of the haft against 81% for the male, her thumb stands off, and her fist stays partly open. A stricter fit and an extra finger bone did not help. Sculpting her fingers together like the male's would.
2. **Face pieces.** Both eyebrows and one eye are separate pieces laid on the head, and there are 160 open edges around the brows, eyes and mouth. They were left alone, because filling them would change the face. One closed head would be safer for the dialogue head.

![Female close-ups](female_closeups_1.jpg)
![Female close-ups](female_closeups_2.jpg)
![Female poses](female_poses_1.jpg)
![Female poses](female_poses_2.jpg)
![Hands](hands_both.jpg)
![Female cut lines](female_cut_lines.jpg)
![Female tunic](female_tunic.jpg)
![Both bodies](both_footage_frames.jpg)

## Female 5k, reworked on a copy

The Director asked to try the hands and face on a copy. `tools/char/lab/lab_sculpt.py` reads
`5k_poly_female.fbx` and writes a new file; the original is never written to.

![Face before and after](female_face_rework.jpg)
![Hands before and after](female_hand_rework.jpg)
![Fists and grips: male, female before, female after](female_grip_rework.jpg)

- **Face.** The brows, eyeballs and lids were eight loose sheets over the skin. Each now has a hidden
  back and is fused with the skin where it lay, and the opening behind the lips is closed. Her
  original shading is carried across. A first attempt that stretched the skin to meet the sheets
  changed her expression and was dropped.
- **Hands.** The facing sides of the fingers meet halfway, moving at most 5.3 mm. The outline stays.
- **Fist and grip.** Both are now solved for her own hand; the old fist used the male's angles.

| | Before | After |
|---|---|---|
| Separate pieces, open edges | 4 pieces, 160 edges | 1 piece, 0 edges |
| Triangles | 10,556 | 10,768 |
| Haft enclosed, mean gap (20 mm radius) | 67%, 9.8 mm | 75%, 8.8 mm |
| Stretched, 14 poses | 69 | 27 |
| Crushed, 14 poses | 498 | 487 |
| Surface crossings, 14 poses | 2,185 | 1911 |

Largest measured surface shift on the head is 2.4 mm, at the sockets and seams. Still imperfect: her thumb lies along the haft instead of
wrapping round it, the fist is not as tight as the male's, and the brow seams added small triangles
to the forehead that a hand retopology would clean up.

## Files

`tools/char/lab/`: `lab_rig.py` (weights), `lab_topo.py` (hole and cut lines), `lab_grip.py` (grip fitting), `lab_import.py` (the shipped importer with the fitted grip), `lab_clips.py` (second hand and bow draw), `body_patch.mjs` (clip fix), `lab_run.mjs` (`hands`, `dropin`, `tpose`, `measure`, `strip`, `near`, `film`). Models stay on the Director's PC.
