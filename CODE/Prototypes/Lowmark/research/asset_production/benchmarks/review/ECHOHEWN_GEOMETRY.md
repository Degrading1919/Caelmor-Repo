# Echohewn Mantle: untextured review, round 1

26 December 2026. Commit 3d4b738, both bodies. Advice only. Collin alone approves art.

**Verdict: a strong first version, not ready for paint. The design is right. The skirt fails in idle and in the run, and the sleeves, hood, collar and horns are simpler than the sheet.**

![The points below](echohewn_geometry_review.jpg)

## What works
- It is recognizable as Collin's sheet at once: pointed mantle, open collar, horns, cream column, apron, long split tails.
- Stiff mantle against softer robe reads clearly. The side view is not a cone: the front falls straight and the back swings out.
- The cream lines are used with purpose. The rear split is the strongest line on the back.
- The walk, two-handed swing, mining, head turn and arms overhead hold together well.

## Must fix
1. **Skirt in idle, both bodies.** When the legs come together, the apron pinches to a thin wedge and the cream panel almost disappears. The man is worse. Players see idle most, and the cream column is one of the six features that must survive. The apron should keep its width and point in idle and walk, with the panel visible below it. Carrying the middle of the apron and panel more on the hips and less on the legs may do it.
2. **Skirt in the run from behind, both bodies.** At 0.1, 0.3, 0.5 and 0.7 s the trailing leg breaks the lower skirt into torn, jagged pieces. The notes list only 0.5 s. This is the player's usual view. The tails may fold or lift, but their edges must stay whole.
3. **Mantle while casting.** The man has a long black slit down the back at 1.2 s, and the woman a dark nick below the collar at 0.6, 1.2 and 3 s. This is the mage's main action, so it matters more here than on the other sets.
4. **Sleeves.** The sheet has a long stiff flap that widens to a point near the elbow, with a soft gathered sleeve below it. Ours has a short flap high on the arm and a round ball above the cuff. Lengthen and widen the flap, and let the sleeve sag to the outside and underneath, with one or two modeled folds.
5. **Hood and collar.** From the side the hood is a round helmet, and from behind an egg on a plate. Give the crown its backward-leaning point, and let the lower back widen as on the sheet. The collar should rise and dip at the back, not end in one level line, and lean out less there.
6. **Horns.** The sheet's horns are smooth crescents that taper at both ends. Ours end in a blunt cut that looks like a broken bone from behind. Taper and round the upper end. Keep the strapped loops, which the brief asks for.

## Optional
- The outer sweep could curve out more at the side, so its pale lining shows from the front as on the sheet.
- The small button at the ankle strap looks stuck on.
- The woman's collar has a small pale sliver on each wing, just under the rim. Remove it before painting.
- Bow draw and deep crouch from behind: accept, as they are rare for this set.

## Answers to the modeling thread
- Skin at the hands: I noticed none in the views I took. Accept.
- Triangles: 15,500 is fine for the quality. Speed still has to be measured.
- Slots and flutes in paint: agreed.

## Method
view.py for both bodies: four sides, plus collar, sleeve, hand, horn, skirt and boot close up. Lab: 40 views per body. Paint, game lighting and speed were not tested.

## Serpent, last model change (033cd29)
The woman's right shoulder scales are whole at five moments of the run, and the rest is unchanged in walk, idle, bow, casting and arms overhead. It passes and replaces bc5abda as the final model.

# Round 2 (a7c9a7f)

**Verdict: the shapes pass on both bodies and paint can start, with one small fix on the woman's legs piece.**

![Round 2](echohewn_geometry_round2.jpg)

| Fix asked for | Result |
|---|---|
| 1. Skirt in idle | Passes. The apron keeps its width and point in idle and walk, and the cream column runs from throat to hem |
| 2. Skirt in the run | Passes. From behind at 11 moments of the run, the tails lift over the boot like cloth, with whole edges |
| 3. Mantle while casting | Passes. The man's slit is gone. A nick of a few millimetres is left on the woman |
| 4. Sleeves | Passes. The flap reaches the elbow and the sleeve sags above the cuff |
| 5. Hood and collar | Passes. The crown leans back and the collar dips behind. The hood is still a little rounder than the sheet from the side |
| 6. Horns | Passes. Both ends taper |

## One small fix
- **Woman, walk at 0.3 s, from the front:** a brown corner of the trousers shows through the skirt beside the apron. It is small, but the walk is common and brown stands out on violet. A weight change or lowering the trouser there should do.

## Accepted
- The small steps in the underskirt hem and the slits at the man's hip in the run at 0.5 s.
- The brown tip above the boot in the run at 0.19 and 0.85 s.
- The sleeve corner beside the mantle in casting at 1.8 s, and the flaps standing out at 2.4 s.
- A trouser leg beside the cream panel in a long step. It is a split robe, so this looks natural.

## For the paint
- Hood, mantle, apron and sleeve flap carry the slots and flutes. The large plain back of the mantle needs its three flutes most.
- Paint the trousers and the inside of the skirt with care: both show in the run.
- The pale lining of the tails is part of the look.

Not tested: speed of this version, paint, live game lighting.

## Woman's legs (9adab45)

**Passes. The shapes are final for paint on both bodies.** No brown shows beside the apron in the walk or idle, and the run from behind is unchanged.

In the run from the front, at 0.4 to 0.55 s, small brown spots still show beside the apron on both bodies, and a narrow brown gap above the man's belt. They cannot be seen at a normal distance. They stand out only because the trousers are brown, so paint can hide them: make the trousers dark violet from the waist to mid thigh, fading into brown below. No model change is needed.
