# Steel texture review, round 2

26 December 2026. Independent review of all five painted pieces on both bodies (commit ea7f15a, torso geometry 079a7af). This is advice; Collin approves the final standard.

**Verdict: a large improvement. Helmet and boots pass. Torso, legs and hands each need small paint fixes, and the hands matter most: the brown gloves look like bare hands.**

![Evidence](steel_texture_round2.jpg)

Judged as in round 1, with my own renders before the painter's notes: paint only, neutral, Landing and storm light, front and back, close and at 3.3 m. I also posed the painted set in casting, the two-handed swing, running and idle.

| Piece | Verdict | Must fix | Optional |
|---|---|---|---|
| Helmet | **Pass** | None | None |
| Torso | Pass after two small fixes | Dark ticks along the seam under the collar plate, clearest on the man. The long pairs of cuts on chest and back (below) | Paint the lining tip at the arm opening dark like the mail (below) |
| Hands | One fix | Gloves read as bare hands (below) | None |
| Legs | Pass after two small fixes | A level line crosses each knee plate, with everything below it darker. It looks like a see-through overlay. Paired cuts on the knee, shin and hip plate (item 4) | None |
| Boots | **Pass** | None | None |

## Must fix

1. **Gloves.** The warm mid-brown, with fingers and creases, looks like skin, both close up and at game distance. The sheet has dark gray gloves. Use a dark charcoal leather with only a hint of warmth, clearly darker than any skin tone, and keep the new knuckle light, creases and seam. My round 1 note asked for more leather character without naming a color, so this is partly on me.
2. **Knee plates.** Let the planes run from the center point out to the plate's corners, as on the sheet, instead of a level line from side to side.
3. **Collar seam.** Clean the small torn dark ticks, the same fault that was fixed on the helmet.
4. **Paired cuts.** Two parallel slanted cuts appear on the chest, back, hip plate, knee and shin, so they read as a stamp. Section 6 of the brief warns against scratches applied uniformly. Keep one or two in places that would really be hit, and make each one different. The chest pair is also too long and dark beside the guild mark.

## Round 1 points

| Point | Now |
|---|---|
| Mail | **Fixed.** It reads as mail. I accept links at 65% of the old size instead of half; smaller ones would turn to noise |
| Navy | **Fixed in Landing and neutral light.** In storm light the side facing the orange sun is still dark and warm. I accept that: it is the light, and more blue would look wrong by day. Cloth and belt now read as two materials |
| Shins | **Fixed.** Knees need item 2 |
| White glare | **Fixed.** Pure white is about 0.3 to 0.4% of the figure in my count, down from about 2% from behind. The painter counted 0.2% or less; the methods differ, and either is fine |
| Arm opening in casting | **Fixed.** At cast@2.4 and cast@3.84 it reads as a mail sleeve in an arm opening, on both bodies |

## The dark points at the woman's arm opening

The painter is right that this is modeled. It is a small pointed corner of the shoulder cap's inner lining, and the man has a thinner sliver in the same place. It shows because it is painted brown against gray mail. Painting it dark like the mail hides it without touching the geometry.

## Still open

The live game needs the shared reflection or the matte fallback (`textures/armor/LIVE_NOTE.md`). The full set of movements belongs to the fitted review.

## Final check of the four points (commit 3eeeae9)

**Steel's painting passes on all five pieces and both bodies. It is ready to show Collin, who decides.**

![Final check](steel_texture_round3.jpg)

- Gloves: charcoal leather. They read as gloves in Landing light, storm light and casting.
- Knees: the level line is gone and the planes run to the corners. They are quiet, which suits the set.
- Collar seam: clean, front and back.
- Cuts: single and light, no longer a stamp. Helmet, hands and boots still pass after their extra cuts were removed.
- Optional lining tip: now dark. A tiny point remains on the woman's back, visible only close up. Accepted.

Left for the fitted review: on the man in casting, mail links stretch at the front of the armpit and one or two tiny light specks show close up. I saw the specks on the unpainted model too, so they come from the geometry, not the paint.

**Correction, later the same day:** one paint fix was left that I missed. The mail on top of the shoulder is plain brown and can pass for bare skin in the two-handed swing. See [STEEL_FITTED.md](STEEL_FITTED.md).
