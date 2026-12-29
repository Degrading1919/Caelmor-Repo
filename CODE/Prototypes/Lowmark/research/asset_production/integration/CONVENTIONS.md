# Attachment conventions for equipment and hair

Experimental, for the overnight asset production run (26 December 2026). Neither body is frozen,
so treat measurements as current values. Measured on the refined male (1.705 m) and the reworked
female (1.663 m).

RuneScape reference: worn items occupy fixed slots (head, cape, neck, ammunition, weapon, shield,
body, legs, hands, feet, ring) and each shows on the character
(oldschool.runescape.wiki/w/Worn_Equipment). We keep the idea of one visible piece per slot, with
Caelmor's own cut lines, shapes and names.

## Fitting bodies (working copies; backup in `research/character_rig_refinement/working_files/fit`)

- `CODE/Prototypes/Lowmark/.work/char/fit/male_fit.blend`
- `CODE/Prototypes/Lowmark/.work/char/fit/female_fit.blend`

Object `body` is the closed quad master in an A-pose, with bones and weights. Blender Z up, facing
-Y, the character's left is +X, metres. Copy from it; do not save over it. The `cut_<name>` point
attributes mark the cut lines below.

## Held items

| Rule | Value |
|---|---|
| glTF axes | origin at the centre of the main grip, +Y along haft or blade to the tip, striking edge -X, thickness Z |
| Same in Blender | +Z to the tip, edge -X, thickness Y |
| Handle radius in the grip zone | 0.016 to 0.020 m. 0.022 is the limit |
| Grip zone | straight and round, 6 cm clear each side of the origin and of `grip_L` |
| Scale | true size, applied, one unit is one metre |
| Empties | `grip_L` on two-handed items, `tip`; bows also `string_top`, `string_bot`, `nock` |

Tested handle radii (share of the haft enclosed by the hand, and mean gap):

| Radius | Male | Female |
|---|---|---|
| 0.015 | 83%, 6.6 mm | 75%, 7.7 mm |
| 0.020 | 81%, 7.6 mm | 75%, 8.8 mm |
| 0.025 | 35%, 20.4 mm | 67%, 10.9 mm |

A warhammer haft at 4.5 to 5% of a 1 m weapon is 0.0225 to 0.025 m in radius. Keep that thickness
above and below, and let the wrapped grip narrow to 0.020.

### Two hands

The right hand is always at the origin. Centre to centre, hands need at least 0.11 m.

| Family | `grip_L` | State |
|---|---|---|
| Hafted (warhammer, battleaxe) | 0.18 m above the origin | ready and wind-up use 0.18, the strike closes to 0.16; keep the butt within 0.27 m below the origin |
| Greatsword | 0.18 m below the origin | own lab poses: `ready_great`, `carry_great`, `slash_2h`; no two-handed block |
| Spear, polearm | 0.35 m above the origin | own lab poses: `ready_spear`, `thrust` |
| Staff | none, one hand | cast clip exists |

### Left-hand items

- Bow: left hand, origin at the grip, limbs along Y, the arrow leaves toward -X, string on +X as
  its own node `string`.
- Shield: left hand, origin at the fist, +Y up, knuckles -X, elbow +X, face toward +Z. Forearm
  strap about 0.20 m along +X. Inner face at z 0.085 at the fist and 0.095 or more behind the forearm (x 0.10 to 0.33); the fist itself reaches z 0.074.
- Crossbow: right hand on an upright trigger grip (origin, grip along Y, trigger side -X). The bolt leaves toward -X with the
  stock at y about +0.06, limbs across along Z, and the stock ends within 0.10 m behind the grip (+X). `grip_L` at (-0.27, 0.055, 0)
  under the fore-end. The earlier "+Y" wording was wrong for a human wrist.
- Bow string: the lab bends the limbs so the string keeps its length, driven by `string_top`, `string_bot` and the `string` node. Male
  draw 48 cm, limb bend 33 degrees; female 36 cm, 21 degrees. Keep limbs to at least five segments each side. Rest string 0.15 m from the grip.

The live game holds bows in the right hand (`core/wield.js`), so adopting this needs a change there.

## Worn pieces: cut lines

Centre heights in the A-pose, in metres. Each skin zone hides as a whole when a piece covers it.

| Cut | Male | Female | Between |
|---|---|---|---|
| neck | 1.521 | 1.439 | head and torso |
| waist | 1.014 | 1.061 | torso and legs |
| sleeve | 1.251 | 1.154 | upper arm, short sleeve end |
| forearm | 1.061 | 1.040 | rolled sleeve or long glove end |
| wrist | 0.951 | 0.983 | sleeve and glove |
| thigh | 0.695 | 0.684 | shorts or tasset end |
| shin | 0.276 | 0.248 | tall boot top |
| ankle | 0.179 | 0.178 | trousers and boot |

### Skin coverage

1. A piece runs at least 1.5 cm past its cut line, then hides the skin zone beneath it.
2. Torso over legs at the waist; gloves over sleeves; boots over trousers.
3. Cloth sits 6 to 10 mm off the skin, plate 12 to 20 mm. Leave more at the armpit and groin.
4. Plate over a joint is a separate rigid piece on one bone; cloth or leather bridges the joint.
5. Give cloth at least three edge loops across the shoulder, elbow, hip and knee, close to the
   body's own loops, so weights transfer cleanly.
6. Model on the male, then fit to the female. Do not just scale: her waist is higher and narrower.

7. Gloves hide the whole hand. Hair and beards hide no skin; a helmet hides only skin that moves with the head.
8. Two plates that cross a joint share one weight blend, or keep 1.5 cm clearance at full bend.
9. A plate that bends gets the same weights and the same triangle split on its inner and outer face, or no inner face.

9a. Pieces of different sets (test room only so far, `tuck` in `lab_suite.js`): a tall boot hides the shin plates of other legs below its top; a sleeve wider than the bracer hides the bracer further up the arm.
## Head pieces

| | Male | Female |
|---|---|---|
| Head socket, in the fitting files | 0, -0.004, 1.612 | 0, -0.027, 1.568 |
| Head socket, in the runtime rig | 0, -0.027, 1.612 | 0, -0.045, 1.568 |
| Crown height | 1.705 | 1.663 |
| Front to back | 0.198 m | 0.201 m |
| Width with ears | 0.161 m | 0.173 m |

- Hair, beards and helmets are modelled in place on the fitting body, origin at the head socket
  (use the fitting-file row: those files sit 23 mm (male) and 18 mm (female) further back than the runtime rig).
- Hair stays 2 to 4 mm outside the scalp and sinks slightly in at the hairline.
- Facial hair: split what sits on the jaw from what sits on the upper lip (vertex group `jaw`), so a
  dialogue head can move the jaw later.
- Hair visibility under a helmet: `full` (circlets, open hoods), `compressed` (a low version for open
  helmets), `hidden` (closed helmets). Name the low version `<id>_low`. Beards stay visible in every case.

## Colour

One material per item, colour in COLOR_0, zone in vertex attribute `_PART`
(0 metal, 1 wood, 2 wrap, 3 accent, 4 dark). Hair: 0 hair, 1 tie or band.
