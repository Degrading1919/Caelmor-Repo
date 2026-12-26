# 5k rig refinement: male results, 26 December 2026

**Status: experiment, for review.** The live game, both bodies and all shipped files are unchanged. No body is frozen and no production UV work has begun. Follows the [three-candidate comparison](../character_rig_comparison/README.md).

**The female has not been run.** No A-posed female 5k was available. The older female sculpt is T-posed and fully triangulated, so it cannot stand in for one.

## Results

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
- Two-handed tools need a small runtime step that brings the left hand to the haft. No clip in the library does this by itself. It exists only in the lab page.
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

## Files

`tools/char/lab/`: `lab_rig.py` (weights), `lab_topo.py` (hole and cut lines), `lab_grip.py` (grip fitting), `lab_import.py` (the shipped importer with the fitted grip), `body_patch.mjs` (clip fix), `lab_run.mjs` (`hands`, `dropin`, `tpose`, `measure`, `film`). Models stay on the Director's PC.
