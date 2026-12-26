# Fitting limits for the three benchmark sets

Measured 26 December 2026 with `node tools/char/lab/lab_suite.mjs limits`, every 0.06 s of 29 movements on both
refined bodies, plus 15 hand-set stress poses for movements that have no clip (overhead, crouch, kneel, high
step, lunge, side step, bend, twist, head turns, arms crossed). Stress poses are stills, not animation.
Neither body is frozen. The advice under each table is a starting point; the set tests decide.

## How far the joints go

| Joint | Clips | Stress poses |
|---|---|---|
| Elbow bend | 143 degrees (rod cast, mining) | 116 |
| Arm lifted from hanging | 140 (fall), overhead tools close behind | 160 |
| Knee bend | 116 (run) | 109 (crouch) |
| Thigh lifted from straight | 110 (chop) | 107 (crouch) |
| Head and neck against the trunk | 87 (fall) | 64 (bend) |

## How far skin leaves a rigid plate on that zone's bone (mm)

"Out" is movement straight out through the plate: median, then the worst 5 percent. "Slide" is how far the
skin travels under the plate's edge, so it is the overlap needed to keep the joint covered.
Male / female.

| Zone and bone | Out, median | Out, worst 5% | Slide |
|---|---|---|---|
| Neck base, front (chest) | 24 / 31 | 70 / 64 | 146 / 142 |
| Neck base, sides (chest) | 35 / 29 | 65 / 59 | 135 / 126 |
| Neck base, back (chest) | 7 / 7 | 75 / 18 | 135 / 82 |
| Upper chest, front (chest) | 15 / 10 | 29 / 25 | 103 / 79 |
| Upper chest, back (chest) | 6 / 7 | 27 / 22 | 134 / 94 |
| Shoulder slope and armpit, front (chest) | 39 / 28 | 52 / 36 | 237 / 142 |
| Shoulder slope and armpit, back (chest) | 23 / 20 | 39 / 31 | 178 / 148 |
| Upper arm, top fifth (upper arm) | 4 to 11 / 4 to 12 | 25 / 37 | 107 / 144 |
| Forearm, below the top fifth (forearm) | 1 / 1 | 3 / 2 | 17 / 18 |
| Forearm, top fifth (forearm) | 2 / 2 | 4 / 3 | 51 / 39 |
| Waist and ribs, front (chest) | 15 / 6 | 77 / 64 | 149 / 103 |
| Hips, outer and back (hips) | 9 / 9 | 17 / 14 | 117 / 106 |
| Thigh, top fifth, front (thigh) | 6 / 6 | 17 / 14 | 141 / 88 |
| Thigh, top fifth, back (thigh) | 8 / 6 | 28 / 36 | 119 / 94 |
| Thigh, middle, inner (thigh) | 6 / 4 | 35 / 34 | 84 / 73 |
| Thigh, bottom fifth, front (thigh) | 2 / 2 | 4 / 3 | 46 / 34 |
| Shin, top fifth, front (shin) | 2 / 3 | 4 / 5 | 49 / 60 |
| Shin, middle (shin) | 0 / 0 | 1 / 2 | 8 / 5 |
| Ankle, front (shin) | 5 / 2 | 35 / 30 | 75 / 61 |

Limb plates may therefore sit close (4 to 5 mm of clearance is enough). The neck, armpit, front of the
waist and top of the thigh are where rigid plates fail, and clearance alone cannot solve them.

## Rules for rigid plates

1. **One plate, one bone, full weight, every vertex.** A blend squeezes a plate even when it is uniform:
   a 50/50 plate shrinks to 87% at 60 degrees, 71% at 90 and 50% at 120. A 90/10 plate stays at 95% at
   60 degrees and 91% at 90, so 10% is the most that passes unnoticed, and only where the joint stays small.
2. Let layered plates slide over each other instead of stretching. Mail, cloth or leather underneath
   bridges the joint and takes the body's own weights.
3. A plate that passes a joint stands off by about its length past the joint times the sine of the bend.
   Three centimetres past a knee stands off 3 cm. That was the Dawnmetal shin lip.
4. Inner and outer faces share weights and the same triangle split, or the inner face is left out.
5. Keep the edge loops of the flexible layer on the body's own loops, three or more across each joint.

## Suggested starting points

**Neck.** Collar and gorget on the chest bone, at least 3.5 cm clear of the skin at the front and sides, or a soft
inner neck (mail, cloth) that follows the body's weights and fills the ring. A tight rigid ring always
lets the neck through, most on the female's left side with that arm raised. A closed helmet needs its
lower rim clear of the collar through a 60 degree turn and a 40 degree nod. Hoods: weight the lower
drape to neck and chest rather than hanging the whole hood from the head, or it cuts the collar.

**Shoulders.** Where shoulder plates overlap, the cap and every plate under it follow the upper arm, each
overlapping the next by at least 4 cm. (Changed 26 December after testing Steel 079a7af: with the cap on the
shoulder bone, the second plate cuts up through it when the arm swings forward.) The cost is more bare mail at
the front of the shoulder, and the cap's inner edge lifts off the collar in walk and run, so finish that edge
and the mail beneath it. Nothing rigid on the upper arm may reach inward past the shoulder
joint by more than about 3 cm, or it drives into the neck overhead. Serpent's leaves: each leaf rigid and on
a single bone, inner row chest, middle row shoulder, outer row upper arm, on a flexible under-mantle.
Echohewn: horns rigid on the shoulder bones; mantle cloth needs loops every 3 cm from neck to hem over
the shoulder, and mostly shoulder weight (upper arm about a third at the hem) so that raised arms do not
pull it into a point, which is what happened to Ridge Wool.

**Armpit and chest.** Cut the breastplate's arm opening back to the crease and leave mail or cloth in the armpit.
The chest skin there moves 3 to 5 cm out.

**Waist.** Stop the breastplate at the belt and leave the belt on its own bone. The front of the waist bulges
up to 7 cm when bending, so a rigid breastplate must not run below the belt line.

**Hips.** Any front or side plate that hangs below the hip joint follows its own thigh. The upper row and belt
stay on the hips. The rear centre plate can stay on the hips. Overlap rear rows by 12 cm in total, since the
seat travels that far in a crouch. Split a front panel down the middle, each half following its own leg,
as the robes already do.

**Elbows and knees.** Forearm plate ends at least 3 cm short of the elbow crease on the inside; the point on the
outside may pass the joint by 3 cm. Knee cap on the thigh bone, at most 3.5 cm past the joint, and the
shin plate's top edge below the joint. If the shape needs more, send both versions and I will compare them.

**Ankles and hands.** Boot cuff over the shin plate or 3 cm of clearance at the front. Glove cuffs over or
under the forearm plate by 2 cm; the forearm itself hardly moves.
