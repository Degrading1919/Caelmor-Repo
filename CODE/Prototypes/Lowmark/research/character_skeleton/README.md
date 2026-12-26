# Caelmor character skeleton: reference extraction

What the game actually ships today, read out of the body files the runtime loads. This is reference material only. It describes the current implementation; it sets no new requirement and nothing in the game was changed to produce it.

- **Source of truth:** `kit/chars/male.glb` and `kit/chars/female.glb` (built by `tools/char/import_body.py` from the Tripo3D bodies), with conventions from `tools/char/rig.py`, `tools/char/clips.py`, `tools/char/import_body.py` and `kit/body.js`.
- **Regenerate:** `py -3 tools/char/skeleton_ref.py kit/chars/male.glb kit/chars/female.glb --out research/character_skeleton`
- **Files here:**
  - `male_skeleton.glb` and `female_skeleton.glb`: the skeletons alone, in their rest pose, with the same node names, parents and local transforms copied verbatim from the shipped files, plus a small marker at each joint. Blender imports each as an armature. Checked: after import into Blender 5.3, all 71 joints of each sit within 0.1 mm of the extracted positions.
  - `male_skeleton.json` and `female_skeleton.json`: every node, with local rest transforms, world positions (glTF and Blender axes), world rotation, bone lengths, sockets and the clip data from the file's extras.
  - `joints_front_side.png`: front and side views of both skeletons to scale, on a 0.1 m grid.

## Which figure this is

The game has two character systems. This document covers the second.

1. **`kit/figure.js`, the default in play.** This is what every player and NPC uses unless the game is opened with `?body=glb`. It is not skinned and has no bones. It is a hierarchy of shaped parts (Doublet, Head, Sleeve, Cuff, Breeches, Gaiter, Boot) moved in code by `core/anim.js` and `kit/crowd.js`. Its leg measures are hip 0.882, thigh 0.408, shin 0.378 and sole 0.099 m.
2. **The skinned GLB bodies (`kit/body.js`).** These are for players only, behind `?body=glb`. Their skeleton is the "21-bone" rig, documented below.

The `?body=hero` bodies (`hero_male.glb`, `hero_female.glb`) were a review experiment. They have their own measured skeleton and are not this reference.

## Bone count: 21 core, 71 nodes in the file

`rig.py` defines 21 core deforming bones, and the shared clips and the runtime address them by name. The shipped files carry more nodes than that, because the importer keeps every bone from the source auto-rig that has no Caelmor name and prefixes it `x_`.

| Group | Count | Names |
|---|---|---|
| Root node | 1 | `male` or `female` (the armature object; holds the `caelmor` extras) |
| Core bones | 21 | hips, spine, chest, neck, head; shoulder, upperarm, forearm, hand (L and R); thigh, shin, foot, toe (L and R) |
| Kept source bones | 44 | `x_Spine1` (a middle spine joint **between spine and chest**); 40 finger joints (`x_LeftHandIndex1` to `x_RightHandThumb4`, four per finger); `x_HeadTop_End`; `x_LeftToe_End` and `x_RightToe_End` |
| Sockets | 5 | `socket_hand_R`, `socket_hand_L`, `socket_head`, `socket_back`, `socket_hips` (do not deform) |

Things to know:
- In the file, `chest`'s parent is `x_Spine1`, not `spine`. The chain runs hips â†’ spine â†’ x_Spine1 â†’ chest. The diagram in `rig.py` (chest under spine) describes the naming, not this file.
- The finger joints are what the `grip_R` pose closes. Every clip in the file keys all 70 bones (rotation, translation and scale).
- `x_HeadTop_End` sits at 1.773 m (male), above the top of the mesh. It is an end marker from the source rig.
- The source rig is not perfectly symmetric. For example, the female's `foot_R` sits 3 cm further out than `foot_L`, and the male's right forearm is 0.7 mm longer than the left.

## Hierarchy

```
male (root)
â””â”€ hips
   â”œâ”€ spine â”€ x_Spine1 â”€ chest
   â”‚                      â”œâ”€ neck â”€ head â”€ x_HeadTop_End
   â”‚                      â”‚               â””â”€ socket_head
   â”‚                      â”œâ”€ shoulder_L â”€ upperarm_L â”€ forearm_L â”€ hand_L â”€ socket_hand_L, 20 x_LeftHand* finger joints
   â”‚                      â”œâ”€ shoulder_R â”€ upperarm_R â”€ forearm_R â”€ hand_R â”€ socket_hand_R, 20 x_RightHand* finger joints
   â”‚                      â””â”€ socket_back
   â”œâ”€ thigh_L â”€ shin_L â”€ foot_L â”€ toe_L â”€ x_LeftToe_End
   â”œâ”€ thigh_R â”€ shin_R â”€ foot_R â”€ toe_R â”€ x_RightToe_End
   â””â”€ socket_hips
```

## Axes and orientation conventions

- **In the GLB and three.js:** +Y is up, the character faces +Z, its left is +X, and units are metres. **In Blender** after import: Z is up, it faces -Y, and its left is +X. The Blender point is (x, -z, y) of the glTF point.
- **Placement** (import_body.py step 3): the feet stand at 0. The hips joint sits over the origin in the ground plane. The body is turned so the shoulder line faces forward.
- **Bone frame** (rig.py, set in Blender by import_body.py step 4): each core bone's local Y runs along the bone, from head to tail. Local Z points to the character's forward, or up for feet and toes, which already point forward. X = Y Ã— Z. A positive rotation about a bone's X swings its tail toward its Z, for example hip flexion or raising an arm forward.
- **Standing pose for clips** (`rig.standing_frame`): the clip angles are measured from arms hanging and legs straight, whatever the bind pose. Spine, clavicles and feet keep the body's own modelled rest. So a T-posed and an A-posed body take the same clip.
- **Rest pose of the shipped bodies:** a T-pose for both. The arms are horizontal at shoulder height: male hand joints at y 1.385 to 1.387 m, female at 1.323 to 1.325 m.
- **Joint and length:** a joint is the bone's head. Lengths below are joint to the next joint in the chain. A glTF file stores no bone tails, so end bones have no stored length. The importer sets these Blender tails:
  - head: the top of the mesh (about 0.170 m on the male, 0.172 m on the female)
  - hand: 1.6 times the distance from the wrist toward the finger roots (about 0.145 m)
  - toe: 0.06 m forward
  - foot: the toe joint, so its length is ankle to ball

## Rest-pose joints, bone lengths and local rotations

Local rotations are the glTF node rotations (relative to the parent) in the shipped file. Full local translations and scales are in the JSON files.

### Male (`kit/chars/male.glb`)

| Bone | Parent | Joint, glTF x, y, z (m) | Joint, Blender x, y, z (m) | Length (m), to | Local rest rotation (x, y, z, w) |
|---|---|---|---|---|---|
| hips | male | 0.000, 0.922, 0.000 | 0.000, -0.000, 0.922 | 0.067 to spine | -0.050, 0.000, -0.000, 0.999 |
| spine | hips | 0.000, 0.989, -0.007 | 0.000, 0.007, 0.989 | 0.133 to x_Spine1 | 0.037, 0.000, 0.000, 0.999 |
| x_Spine1 (extra) | spine | 0.000, 1.122, -0.007 | 0.000, 0.007, 1.122 | 0.127 to chest | -0.013, -0.000, -0.000, 1.000 |
| chest | x_Spine1 | 0.000, 1.249, -0.013 | 0.000, 0.013, 1.249 | 0.186 to neck | 0.026, -0.000, -0.000, 1.000 |
| neck | chest | 0.000, 1.435, -0.013 | 0.000, 0.013, 1.435 | 0.103 to head | 0.130, -0.000, 0.000, 0.992 |
| head | neck | 0.000, 1.535, 0.013 | 0.000, -0.013, 1.535 | (end; see note) | -0.130, 0.000, -0.000, 0.992 |
| shoulder_L | chest | 0.053, 1.375, -0.033 | 0.053, 0.033, 1.375 | 0.127 to upperarm_L | -0.037, 0.037, -0.706, 0.706 |
| upperarm_L | shoulder_L | 0.180, 1.375, -0.047 | 0.180, 0.047, 1.375 | 0.241 to forearm_L | 0.011, 0.001, -0.014, 1.000 |
| forearm_L | upperarm_L | 0.420, 1.369, -0.067 | 0.420, 0.067, 1.369 | 0.225 to hand_L | 0.147, 0.004, 0.055, 0.988 |
| hand_L | forearm_L | 0.639, 1.387, -0.019 | 0.639, 0.019, 1.387 | (end; see note) | 0.007, -0.007, -0.030, 1.000 |
| shoulder_R | chest | -0.060, 1.375, -0.033 | -0.060, 0.033, 1.375 | 0.121 to upperarm_R | -0.039, -0.039, 0.706, 0.706 |
| upperarm_R | shoulder_R | -0.180, 1.375, -0.047 | -0.180, 0.047, 1.375 | 0.241 to forearm_R | 0.014, -0.001, 0.014, 1.000 |
| forearm_R | upperarm_R | -0.420, 1.369, -0.067 | -0.420, 0.067, 1.369 | 0.226 to hand_R | 0.153, -0.004, -0.051, 0.987 |
| hand_R | forearm_R | -0.639, 1.385, -0.017 | -0.639, 0.017, 1.385 | (end; see note) | -0.027, 0.009, 0.045, 0.999 |
| thigh_L | hips | 0.093, 0.896, 0.020 | 0.093, -0.020, 0.896 | 0.415 to shin_L | 0.003, 0.042, -0.998, 0.048 |
| shin_L | thigh_L | 0.133, 0.483, 0.027 | 0.133, -0.027, 0.483 | 0.389 to foot_L | -0.102, -0.001, 0.013, 0.995 |
| foot_L | shin_L | 0.180, 0.103, -0.047 | 0.180, 0.047, 0.103 | 0.153 to toe_L | 0.561, -0.233, 0.044, 0.793 |
| toe_L | foot_L | 0.240, 0.030, 0.073 | 0.240, -0.073, 0.030 | (end; see note) | 0.241, 0.057, -0.223, 0.943 |
| thigh_R | hips | -0.093, 0.896, 0.020 | -0.093, -0.020, 0.896 | 0.415 to shin_R | 0.003, -0.042, 0.998, 0.048 |
| shin_R | thigh_R | -0.133, 0.483, 0.027 | -0.133, -0.027, 0.483 | 0.390 to foot_R | -0.102, 0.002, -0.021, 0.995 |
| foot_R | shin_R | -0.186, 0.103, -0.047 | -0.186, 0.047, 0.103 | 0.153 to toe_R | 0.559, 0.236, -0.036, 0.794 |
| toe_R | foot_R | -0.246, 0.030, 0.073 | -0.246, -0.073, 0.030 | (end; see note) | 0.241, -0.057, 0.223, 0.943 |

| Socket | Parent bone | Position, glTF x, y, z (m) |
|---|---|---|
| socket_hand_R | hand_R | -0.728, 1.383, -0.001 |
| socket_hand_L | hand_L | 0.714, 1.389, -0.002 |
| socket_head | head | 0.000, 1.612, 0.013 |
| socket_back | chest | 0.000, 1.309, -0.159 |
| socket_hips | hips | -0.000, 0.922, -0.000 |

Spans: body mesh height 1.705 m; shoulder joints (upperarm L to R) 0.3596 m apart; hip joints (thigh L to R) 0.1864 m apart; upperarm to hand joint 0.4598 m; thigh to foot (ankle) joint 0.8001 m.

### Female (`kit/chars/female.glb`)

| Bone | Parent | Joint, glTF x, y, z (m) | Joint, Blender x, y, z (m) | Length (m), to | Local rest rotation (x, y, z, w) |
|---|---|---|---|---|---|
| hips | female | 0.000, 0.900, 0.000 | 0.000, -0.000, 0.900 | 0.073 to spine | 0.090, 0.000, -0.000, 0.996 |
| spine | hips | 0.000, 0.971, 0.013 | 0.000, -0.013, 0.971 | 0.143 to x_Spine1 | -0.116, -0.000, -0.000, 0.993 |
| x_Spine1 (extra) | spine | 0.000, 1.114, 0.013 | 0.000, -0.013, 1.114 | 0.105 to chest | -0.036, 0.000, -0.000, 0.999 |
| chest | x_Spine1 | 0.000, 1.218, 0.000 | 0.000, -0.000, 1.218 | 0.163 to neck | 0.022, -0.000, -0.000, 1.000 |
| neck | chest | 0.000, 1.380, -0.013 | 0.000, 0.013, 1.380 | 0.111 to head | 0.069, -0.000, 0.029, 0.997 |
| head | neck | -0.006, 1.491, -0.006 | -0.006, 0.006, 1.491 | (end; see note) | -0.029, -0.001, -0.029, 0.999 |
| shoulder_L | chest | 0.039, 1.341, 0.000 | 0.039, -0.000, 1.341 | 0.112 to upperarm_L | -0.091, 0.162, -0.732, 0.655 |
| upperarm_L | shoulder_L | 0.143, 1.329, -0.039 | 0.143, 0.039, 1.329 | 0.263 to forearm_L | 0.116, -0.006, 0.024, 0.993 |
| forearm_L | upperarm_L | 0.403, 1.309, -0.071 | 0.403, 0.071, 1.309 | 0.204 to hand_L | 0.258, 0.011, 0.080, 0.963 |
| hand_L | forearm_L | 0.590, 1.325, 0.008 | 0.590, -0.008, 1.325 | (end; see note) | -0.116, -0.022, -0.074, 0.990 |
| shoulder_R | chest | -0.045, 1.341, -0.000 | -0.045, 0.000, 1.341 | 0.106 to upperarm_R | -0.098, -0.171, 0.733, 0.651 |
| upperarm_R | shoulder_R | -0.143, 1.329, -0.039 | -0.143, 0.039, 1.329 | 0.263 to forearm_R | 0.126, 0.007, -0.028, 0.992 |
| forearm_R | upperarm_R | -0.403, 1.309, -0.071 | -0.403, 0.071, 1.309 | 0.213 to hand_R | 0.255, -0.010, -0.073, 0.964 |
| hand_R | forearm_R | -0.599, 1.323, 0.010 | -0.599, -0.010, 1.323 | (end; see note) | -0.188, 0.012, 0.057, 0.981 |
| thigh_L | hips | 0.091, 0.861, 0.006 | 0.091, -0.006, 0.861 | 0.419 to shin_L | -0.006, -0.074, -0.995, 0.062 |
| shin_L | thigh_L | 0.143, 0.445, -0.006 | 0.143, 0.006, 0.445 | 0.357 to foot_L | -0.048, -0.000, 0.002, 0.999 |
| foot_L | shin_L | 0.188, 0.094, -0.052 | 0.188, 0.052, 0.094 | 0.147 to toe_L | 0.562, -0.184, 0.027, 0.806 |
| toe_L | foot_L | 0.234, 0.029, 0.071 | 0.234, -0.071, 0.029 | (end; see note) | 0.224, 0.040, -0.171, 0.959 |
| thigh_R | hips | -0.091, 0.861, 0.006 | -0.091, -0.006, 0.861 | 0.420 to shin_R | -0.007, 0.074, 0.995, 0.069 |
| shin_R | thigh_R | -0.149, 0.445, -0.006 | -0.149, 0.006, 0.445 | 0.361 to foot_R | -0.048, 0.002, -0.030, 0.998 |
| foot_R | shin_R | -0.221, 0.094, -0.052 | -0.221, 0.052, 0.094 | 0.147 to toe_R | 0.554, 0.201, 0.004, 0.808 |
| toe_R | foot_R | -0.266, 0.029, 0.071 | -0.266, -0.071, 0.029 | (end; see note) | 0.224, -0.040, 0.171, 0.959 |

| Socket | Parent bone | Position, glTF x, y, z (m) |
|---|---|---|
| socket_hand_R | hand_R | -0.666, 1.321, 0.011 |
| socket_hand_L | hand_L | 0.666, 1.320, 0.021 |
| socket_head | head | -0.006, 1.568, -0.006 |
| socket_back | chest | -0.000, 1.278, -0.142 |
| socket_hips | hips | 0.000, 0.900, -0.000 |

Spans: body mesh height 1.663 m; shoulder joints (upperarm L to R) 0.2858 m apart; hip joints (thigh L to R) 0.1818 m apart; upperarm to hand joint 0.45 m; thigh to foot (ankle) joint 0.7749 m.

## Weapon, shield and other attachment points

Sockets are non-deforming bones made by `import_body.py` (step 5). At runtime, `kit/body.js` puts a named frame on each one, so items made for `kit/figure.js` fit unchanged.

| Socket | Bone | Where | Runtime frame (`kit/body.js`) |
|---|---|---|---|
| `socket_hand_R` | hand_R | 52% along the hand from the wrist (about 0.075 m out) | **Grip R**: origin at the grip; +Y up the forearm (from the hand toward the elbow); +Z the character's forward in the rest pose. This is `core/wield.js`'s fist frame. Main-hand items attach here. |
| `socket_hand_L` | hand_L | the same on the left | **Grip L**: the same convention. Off-hand items and shields attach here. |
| `socket_head` | head | 45% of the way from the head joint to the top of the mesh | **Socket head**: +Y up, +Z forward. Hair, hoods and helmets. |
| `socket_back` | chest | 0.06 m above the chest joint, 2 cm behind the back surface | **Socket back**: +Y up, +Z forward. Slung tools and quivers. |
| `socket_hips` | hips | at the hips joint | **Socket hips**: +Y up, +Z forward. Belt pouches and sheaths. |

`kit/body.js` also adds a **Head** helper on the head bone, at the head joint (the top of the neck), with +Y up and +Z forward. The dialogue box frames the speaker's face from it, the same way as the figure's Head group.

While an item is held, the `grip_R` pose (finger joints only) is laid over every clip, closing the right hand into a fist.

## Deformation and animation assumptions

- **Skinning:** one skinned body mesh with up to 4 bone influences per vertex (JOINTS_0 and WEIGHTS_0) and standard three.js linear blend skinning. No corrective shapes, no dual-quaternion skinning, no morph targets. Skinned meshes are not frustum-culled. The tint mask is the vertex colour (COLOR_0, RGBA = skin, top, legs, feet).
- **Fitted parts** (hair styles, hood, cape, jerkin) are separate meshes on the same skeleton. They copy the body's weights or weight to one socket's bone, and are shown or hidden per look.
- **Clips in the shipped bodies:** idle, walk, run, chop, hit, fall and grip_R. They were taken from the Tripo source animations and re-keyed onto each body's own rest pose at import. They key every bone.
  - walk and run carry `stride`, `speed` and `contactL`. The runtime advances each by speed Ã· stride, so the planted foot moves at ground speed. Male walk stride is 2.688 m and run 5.208 m; female 2.597 and 5.032.
  - chop carries `impact` (0.292 of the clip), the moment of the blow.
  - hit plays additively; fall plays once on defeat.
  - The attack is `kit/chars/clips/<body>_swing_1h.glb`, retargeted onto the body at load (`kit/body.js` retarget()).
- **Runtime retarget** (any clip added through `clips.json`): it copies each bone's world-space rotation relative to its rest. It turns the source to face the same way using the shoulder line, and scales hip translation by the ratio of hip heights. It does not solve IK and does not correct hand or foot contact.
- **Shared procedural clips** (`tools/char/clips.py`): these are used when a body has no source clips. They are authored in the bone frame convention. The legs are solved per body from its thigh, shin, ankle and foot lengths, with the feet planted. Walk is authored at 3 m/s and run at 5.5 m/s.
- **Body measures stored in the file** (`measure`, used by the shared clips):

| | stand (hip joint height) | thigh | shin | sole (ankle height) | ball | hip x |
|---|---|---|---|---|---|---|
| Male | 0.896 | 0.415 | 0.389 | 0.103 | 0.130 | 0.093 |
| Female | 0.861 | 0.419 | 0.357 | 0.094 | 0.125 | 0.091 |

## What 1.705 m means

**1.705 m is the height of the body mesh**: from its lowest vertex (the soles, at 0) to its highest (the top of the bald skull). It does not include hair or hood parts. The female is 1.663 m. `import_body.py` scales each body to exactly this.

The number comes from the procedural figure's crown height in `kit/figure.js`: body origin 0.882 + head 0.545 + skull top 0.278 = 1.705. The female is that times 0.975. It keeps GLB players the same size as everyone else, and as the doors, items and camera built around the figure.

It is **not the skeleton's extent**. The joints run from the toe joint at 0.03 m to the head joint at 1.535 m (the top of the neck). `socket_head` is at 1.612 m. The only node above the mesh is the source rig's `x_HeadTop_End` (1.773 m male, 1.754 m female).

## What can change without breaking the animation library

This is read from the code paths above. It is not tested on a new body.

**Safe to change** (the pipeline re-measures these per body):
- **Overall height:** import_body.py rescales to the target height. The stored strides and measures are recomputed from the new body.
- **Limb and segment lengths, and widths** (shoulder width, hip width, arm length, leg length, neck length, head size). Clips are stored as rotations. The shared procedural clips re-solve the legs for the new lengths. Retargeted clips copy rotations and scale the hips by hip height.
- **The bind pose of the arms and legs** (T-pose or A-pose). The clip angles are measured from the canonical standing frame, not the bind pose.
- **Mesh shape, triangle count, and how the mesh is split**, as long as every deforming vertex is weighted to the core bones by name.
- **Hand shape**, including mittens: the grip frame is derived from the hand and forearm, and `grip_R` closes whatever finger joints exist.

**Keep, or the existing clips and code stop matching:**
- **The 21 core bone names and their parent chain.** Clips, sockets, parts and the retarget all look bones up by name. Extra bones are allowed (as `x_` names).
- **The frame convention and the axes:** +Y up, facing +Z in the GLB, the left side at +X. Feet on the ground at 0, hips over the origin.
- **The rough segment proportions the clips were made on**, for the baked clips and the retargeted attack. These copy rotations without IK. So a much longer forearm or shorter leg moves the hands and feet away from where the motion expects them: feet can slide or sink, and two-handed or contact poses drift. The shared procedural legs adapt; the arms do not.
- **The socket rules** (where each socket sits, and the grip frame), or held items need re-fitting.

**Things to be aware of before re-using this skeleton for new bodies:**
- The baked clips in `male.glb` and `female.glb` came from the Tripo source files in `.work/char/src/`. That folder is ignored by git, so those sources exist only on this PC. The shipped GLBs, which are tracked, hold the baked results. A new body would need these sources to re-bake those clips, or it would use the shared procedural set plus retargeted clips.
- The male and female skeletons are separate auto-rigs with different joint positions, not one skeleton scaled. "Shared skeleton" holds today only at the level of bone names and conventions.
