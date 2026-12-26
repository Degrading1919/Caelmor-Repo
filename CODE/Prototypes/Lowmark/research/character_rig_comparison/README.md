# Character rig comparison, 26 December 2026

**Status: experiment.** Nothing here is in the game. No shipped file, body, budget or requirement changed. The Creative Director decides what is adopted.

Three candidates went through the same importer, the same ten library clips and the shipped runtime (`kit/body.js`, `core/wield.js`), all unmodified:

| | 5k, Caelmor rig | 10k, Caelmor rig | 5k, Tripo rig |
|---|---|---|---|
| Triangles | 10,671 | 19,692 | 10,671 |
| Quads / triangles in the source | 5,034 / 603 | 9,363 / 966 | 5,034 / 603 |
| Separate pieces | 1 | 4 | 1 |
| Open or non-manifold edges | 3 | 302 | 3 |
| Bones in the game file | 39 | 39 | 70 |

"5k" and "10k" are polygon counts. In the game they are about 10.7k and 19.7k triangles. Today's male body is 12,900.

## Recommendation

1. **Mesh: the 5k.** The 10k tears open at its waistband and shows thigh seams.
2. **Rig: Caelmor's pipeline, on one condition.** Its raised-arm armpit is worse than Tripo's and must be fixed before adoption. It wins on bone count, crowd cost, self-intersection, and having one skeleton we control.
3. **Keep the Tripo rig as the quality target for the shoulder**, and as the fallback if we cannot match it. Both 5k candidates are the same mesh, so its shoulder weights can be studied directly.

This is a preference between two workable 5k rigs, not a clean sweep.

## Results

### Deformation

Totals over 14 posed tests (`lab_test.py`). Lower is better.

| | 5k Caelmor | 10k Caelmor | 5k Tripo |
|---|---|---|---|
| Faces crushed below 30% area | 549 | 1,121 | 677 |
| Faces stretched beyond 2.5x area | 457 | 1,050 | 56 |
| New self-intersections | 1,745 | 5,853 | 2,140 |

- The 10k has nearly twice the faces, so its counts are not directly comparable. The visible tearing is the real evidence against it.
- **5k Caelmor:** clean groin, seat, knee, elbow and neck. Weak spot: a pulled-up ridge from armpit to back when the arms rise (chop, slash, overhead).
- **5k Tripo:** the best armpit. Small pinch at the side of the knee in the crouch.
- **10k Caelmor:** the best hands, with separate fingers.

![Poses](poses_1.jpg)
![Poses](poses_2.jpg)
![Close-ups](closeups_1.jpg)
![Close-ups](closeups_2.jpg)

### Animation

- Idle, walk, run, chop, one-hand swing, slash, bow, cast, hit and fall play on all three.
- There are **no crouch or overhead clips** in the library, and no separate sprint. Crouch and overhead were hand-set test poses. Sprint is the run clip at 5.5 m/s.
- Slash and cast are weak takes in themselves. That is the source clip, not the rig.

![Frames from the footage](footage_frames.jpg)

### Foot sliding

Median slip of a planted sole, through the runtime:

| | 5k Caelmor | 10k Caelmor | 5k Tripo | Today's male |
|---|---|---|---|---|
| Walk, 3 m/s | 13% | 14% | 14% | 13% |
| Run, 5.5 m/s | 7% | 6% | 6% | 9% |

No candidate stands out. The walk slip is in the clip and the stride setting. Tripo's own walk and run clips were not measured.

### Weapon, grip and sockets

- **The shipped grip fails on all three.** The hand is sculpted half closed, the importer closes it as if it were flat, and the haft comes out of the wrist side of the hand.
- A gentler close (15 to 30%) with the grip moved 4 to 6 cm into the hand's opening puts the haft through the fist. The thumb and fingers still do not wrap tightly.
- Against the 5k Caelmor rig, the 10k's hand sockets differ by 1.8 cm and 2 degrees. Tripo's differ by 5 cm and 16 to 17 degrees. Mixing Tripo-rigged and Caelmor-rigged bodies would need separate weapon offsets.
- Left-hand contact on two-handed tools, and a drawn bow with a string, were not tested.

![Grip](grip.jpg)

### Drop-in clips need a runtime fix

Clips added through `kit/chars/clips/clips.json` come from a T-posed skeleton. On all three A-posed bodies they put the arms 62 to 66 degrees off (top: correct, bottom: drop-in). The lab importer avoids this. `retarget()` in `kit/body.js` would need the same change before any A-posed body ships.

![Drop-in clip](drop_in_clip.jpg)

### Crowds

Median milliseconds per frame at 1600x900, frame rate uncapped, one shadow light, bare bodies, a mix of idle, walk and run:

| Bodies | 5k Caelmor | 10k Caelmor | 5k Tripo | Today's male |
|---|---|---|---|---|
| RTX 5070 Laptop, 50 | 5.5 | 6.5 | 7.8 | 9.6 |
| RTX 5070 Laptop, 100 | 10.8 | 11.6 | 16.9 | 17.6 |
| Radeon 780M, 50 | 7.5 | 8.9 | 10.8 | 11.2 |
| Radeon 780M, 100 | 14.2 | 17.9 | 18.5 | 21.0 |

Bone count costs more here than triangles: the 10k with 39 bones beats the 5k with 70. This was one run on mains power with other programs open, without world, clothing or interface, so read it as a ranking and not as a frame-rate promise.

### Clothing, armour and NPC variants

A test tunic with its own polygons (about 2,740 triangles on the 5k) took its weights automatically from the nearest skin. It followed the body in every pose on all three. Skin showed through at 5 to 9% of the tested points on the 5k Caelmor rig, against 6 to 10% on Tripo's, and about 6.5% already at rest on both. Most breaks are at the sleeve and armpit.

- Close-fitting clothes: automatic transfer is good enough as a first pass. Skin fully covered by a garment should also be hidden, which removes most show-through.
- Rigid armour: attach to one bone or socket instead of blending. Not tested.
- Skirts, cloaks and long coats: will need their own bones. Not tested.
- Swapping body parts: workable, because every body would share one skeleton. Cut lines need identical vertices and weights on both sides.
- Dialogue heads: a separate, denser head can share the neck line and bone. Not built here.

![Tunic](tunic.jpg)

## Topology corrections worth making

Quads are kept in the editable lab files. The originals are untouched.

**5k**
1. Two or three more edge loops around the shoulder and armpit, running down onto the back. This is the correction most likely to help our weak spot.
2. One more supporting loop at the elbow and the knee.
3. Close the small three-edge hole.
4. A slightly more open hand, so a haft fits and the thumb can wrap.
5. UVs. Neither unrigged source has any, and texture painting needs them.

**10k, only if it is kept:** remove the leftover shorts, then weld the waist and thighs into one surface.

## Fit for modular customization (added after the Director's 26 December direction)

The direction: two standard bodies, one fixed face per gender, swappable hair and facial hair, separate tops, bottoms and footwear, palette recolouring. Assessment only; nothing was cut or built.

Closed edge loops that already circle the body at each cut (`lab_seams.py`). Both 5k candidates share one mesh, so they score the same.

| Cut | 5k | 10k |
|---|---|---|
| Neck | 1, uneven (40 mm height spread) | 2 (26 to 29 mm) |
| Waist | 3 (23 to 25 mm) | 2 (30 to 52 mm), beside the open waistband |
| Upper arm (sleeve) | **none** | 3 |
| Wrist | 2 | 2 |
| Thigh | 4 | 9 |
| Shin (boot top) | 7, nearly level | 6, nearly level |
| Ankle | 1 | 2 |

- **5k, Caelmor rig: best fit.** One closed surface, 39 bones, a skeleton we define for both genders. Needs a level sleeve loop, tidier neck and waist loops, and the armpit fix, because every top inherits that area.
- **5k, Tripo rig: workable.** Same cuts, but 70 bones on every garment, and sockets that differ from our rig.
- **10k: weakest.** More loops, but the leftover shorts must be removed and the body welded first.

Concerns for the workflow:

1. Freeze each body's mesh and cut lines before any garment is made. Later changes break every fitted piece.
2. Both sides of a cut need identical vertices, normals and weights, or a crack shows in motion.
3. The male and female meshes will not share vertices, so expect garments fitted per gender, on one shared skeleton.
4. Head, face and scalp are fused to the body on all three. A fixed face makes hair and beards simple: attach them to the head bone. If dialogue heads get a moving jaw, beards must follow the jaw too.
5. Hats and hair will clash unless each hat states which hair it hides or swaps.
6. Trousers and boots need one rule for which covers which at the shin.
7. Recolouring needs UVs and colour masks. The unrigged sources have no UVs.
8. Separate pieces multiply draw calls, so worn pieces should be merged per character. The crowd figures above are for one-piece bodies.

## The pipeline

`tools/char/lab/`, separate from the shipped tools:

- `lab_rig.py` finds the joints on an A-posed body, builds the skeleton with mitten hands, weights it, cleans the weights and saves an editable quad file.
- `lab_test.py` and `sheet.py` pose, measure and render. `lab_cloth.py` runs the tunic test.
- `lab.html` and `lab_run.mjs` run the shipped runtime: `measure`, `grip`, `grip-shots`, `stills`, `dropin`, `film`, `crowd`.

It ran on both unrigged males without hand placement. **It has not been tried on a female body**, so the claim that it serves both foundations is unproven.

## Next steps, if approved

1. Fix the armpit (loops 1 above, then weights) and compare again with Tripo's.
2. Fit the grip and socket to the sculpted hand, and correct `retarget()` for A-posed bodies.
3. Run a female 5k through the same pipeline.

The source models, their verified backup and the lab GLB files stay on the Director's PC and are not in this repository.
