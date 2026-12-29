# Checks for the production round

From Collin's message of 29 December 2026, 19:28 UTC. **Approved by Collin:** the five painted weapon samples with the wider greatswords and the turned stance; all 17 painted armor sets; the shapes of Dawnmetal, Flaremoth, Skirl, Tarnish Serpent, Slag beetle and Volkhari, for painting; Firstlight's gray model, for fitting. The live game stays unchanged until Collin separately allows it.

A pass here is a reviewer's advice. Lines in quotation marks are Collin's words; the rest is mine.

## Order of judging
1. Default game camera (7.5 m). 2. Closest player zoom (3.3 m). 3. Normal-speed movement and combat. 4. Equipment inspection. 5. Close-ups, only to find the cause of a fault.

Faults that show only at step 5 are written down as polish and hold nothing up. Every piece: both bodies, daylight, shade and low light, beside its neighbors in tier. I review stills; where step 3 needs film, the review says who watched it.

## The six redesigned sets, painted

| Set | Must be true at 7.5 m and 3.3 m |
|---|---|
| Dawnmetal | Outline unchanged. "Stronger contrast between plate and underlying garments": the cloth is clearly a different, darker or cooler value than the gold, also in shade |
| Flaremoth | "Cascading fabric layers": each length parts from the next by value. "Warm ember-colored edge transitions": the edge glows by color, not by light. Collin wants to see the painted result |
| Skirl | Crest, flutes and swept shape still lead; paint does not flatten the flutes |
| Tarnish Serpent | "Aged olive-bronze coloration, weathered copper edging and dark leather". Reads as metal, no yellow; chest plate still leads |
| Slag beetle | Split wing cases, "polished chitin and restrained orange flecking". Flecks gather at the lips, not everywhere. The wing cases part from the black shirt from behind |
| Volkhari | Diamond marks approved: "Treat them as embroidery." They follow the folds and look sewn, not printed. The band still reads as folded cloth; no sport stripes |

## Deepwrought, one targeted refinement
"Avoid a complete redesign." Compare with 1fa54307 and with the approved Deepwrought weapons.
1. Softer helmet crown. 2. Faceplate and jaw taper. 3. Shoulders slope more naturally. 4. Less rectangular upper arms.
5. Kept: heavy proportions, stepped construction, recessed shapes, dark stone through pale, brass key.
6. It no longer reads as a robot at 7.5 m, front and back. 7. The dark specks in the woman's front cloth in casting are gone.

## Firstlight, fitted
1. Skirt plain; two-layer mantle; the golden line unbroken from crown to hem, in movement too. 2. Folds stay controlled; sleeves no longer bulge; no tone step at the waist. 3. The staff clears the robe in stance and casting on both bodies. 4. No legs or skin through the opening in run, kneel and casting.
Painted later: warm ivory, subtle champagne variation, darker forearm wraps and boots, restrained light along the line that still reads with emission off.

## The 156 weapons, one family at a time
The checks in `WEAPONS.md` stay. In addition:
1. **No template.** Two families side by side in black must differ in construction, not only in color. Within a family the pieces must be related without repeating one ornament.
2. Beside its armor, and beside the tier below and above, at 7.5 m. A higher tier must look at least as desirable.
3. Functional proportions; a two-handed weapon reads as one.
4. **Skirl greatsword:** slightly more solid blade, openings kept, visible at 7.5 m beside Stillsilver's and Hollowglass's.
5. Shield straps clear thick bracers; staffs clear long robes.
6. Count against `INVENTORY.md`, so that none of the 156 is missed.

## Polish and open items for the approved sets
- Hollowglass keeps its present glass.
- Stillsilver's flicker does not block. Collin wants a normal-speed comparison with Steel at the default camera, both bodies.
- Cinderbrand and Ashsteel: accents a little more visible in shade, at final polish.

# Results

## Deepwrought's refinement (5b71b8e4, both bodies): pass

![Before (1fa54307) above, after below; right: with the approved greatsword and shield, at 7.5 m, casting and running](deepwrought_5.jpg)

Standing, running, casting, chopping, kneeling and arms overhead, as still moments; with the approved greatsword and shield on the man.

All four of Collin's points show at 7.5 m: the crown curves, face and jaw taper, the shoulders fall away from the neck, and the arm stones follow the arm. It reads as a knight in cut stone and no longer as a robot. The steps, the weight, the dark stone and the brass key are kept, and it belongs with its greatsword and shield. No redesign.

**Before paint, one old fault:** on the woman, dark specks still come through the front cloth at 1.2 s of casting, visible at 3.3 m.
For the paint: from behind, the dark spine and the sleeves run together; keep them a step apart.

**After the fix (805a1d5d):** the specks in the woman's front cloth are gone at 1.0, 1.2 and 1.4 s of casting, and in running and kneeling. May be painted.

One fault I missed before: on the man at 1.2 s of casting, the chest stones push through the brass key and split it into scraps, visible at 3.3 m. The key is the set's focal point, so it should ride on the chest as one rigid piece. This does not hold up the paint.

## Firstlight, fitted (8990b889, both bodies): one fix, then paint

![Man, then woman, at 7.5 m and close; with the staff in stance, casting and running; bottom row, the patch under the arm in the chop](firstlight_fitted.jpg)

Standing, running, casting, chopping, kneeling and arms overhead, and with the Firstwood staff in stance, casting and run, all as still moments.

**The design holds.** At 7.5 m mantle, hood and the one line read from in front and behind; the darker wraps and boots give the pale figure an end at hand and foot. The skirt is plain and falls in long folds. The staff clears the robe wherever I looked. No legs or skin through the opening in run, kneel and casting.

**Fix first:** in the chop from 0.6 to 0.8 s, the ochre inner robe comes through the outer one under the right arm, on both bodies, with a ragged dark scrap beside it on the man. It is plain at 3.3 m on a white robe. If the inner robe is never seen there, remove it there.

Polish: from behind in the run at about 0.55 s a leg shows through the hem in small patches. When the trunk twists in casting, the line of light is offset between hood, mantle and robe; that is how layered cloth behaves, and it stays readable.

## Deepwrought's brass key (8990b889)
Rigid now and whole when standing and at 2.4 s of casting. At 1.2 s, corners of the chest stones still cut through it on both bodies. Better than before; polish, holds nothing up.

**Firstlight after the fix (e71e70de): may be painted.** The ochre patch is gone on both bodies at 0.6 and 0.8 s of the chop. On the man a small folded scrap in the robe's color stays under the arm at 3.3 m; it does not show at 7.5 m and is polish. Run, casting, kneeling and arms overhead looked at again.

**Deepwrought's key, corrected cause:** I had blamed the chest stones. The modeling thread found that in the clear casting pose the left shoulder plate swings across the chest and through the key. That is a matter for the pose, not the model.
