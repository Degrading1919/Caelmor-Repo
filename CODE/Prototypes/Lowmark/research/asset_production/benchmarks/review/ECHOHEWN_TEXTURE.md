# Echohewn Mantle: texture review

## Round 1, early sample: hood and torso (83794cb)

26 December 2026. Both bodies. Advice only. Collin alone approves art.

**Verdict: the right direction. Carry on, with two fixes.**

![Sample](echohewn_texture_review.jpg)

**Works**
- The marks are clear, plain and in the right places. The three flutes give the back of the mantle a focus.
- The sleeves have broad, soft folds that start at the elbow and cuff.
- The horns look like real horn: brown at the thick end, pale at the point.
- The set reads as violet and cream at gameplay size, and holds up in storm light.

**Must fix**
1. **Mantle and hood too close to the robe.** In the paint-only view the front and shoulders of the mantle measure about #766590, lighter than the standard's #6b5e85, against #9381ae on the robe. In light the two nearly merge, most of all on the man's chest. The sheet's mantle is clearly the darker cloth, and telling the two cloths apart is one of the six features that must survive. Bring the whole mantle, hood, collar and sleeve flap to the standard's color or a little darker, with less lightening on the shoulders.
2. **Cream front panel looks like wooden planks.** The narrow, even, full-height streaks with gray-brown gaps read as boards. The brief asks that folds start somewhere and are not spread evenly. Keep the center line, and replace the streaks with two or three soft folds that rise from the belt and fade by mid chest. Treat the pleated panel below the belt the same way: soft pleats, no grain.

**Optional**
- The long pale streaks on the robe body are close to the same effect. Make them fewer and softer.

**Not checked:** the final belt, skirt, hands and boots, movement and shimmer.

## Round 2, full set, worn and moving (c3b5edd)

**Verdict: the paint passes on both bodies. Two small weight fixes in the model are left before the set goes to Collin.**

![Round 2](echohewn_texture_round2.jpg)

**The two paint fixes pass**
- Mantle, hood, collar, flaps and apron are now clearly the darker cloth, on the man's chest too. Most of the dark violet measures at the standard's lightness or slightly below it.
- The cream panel reads as cloth, with soft folds and no planks.

**Also good:** the wrapped hands, the plain brown boots, the gathers below the belt that fade out, the pale lining in the run, and the dark trouser tops that hide the brown spots. The set reads clearly at a distance and in storm light.

**Must fix, in the model (weights)**
1. **Woman, front of the mantle in the walk.** The cloth crumples beside the horns. The slots turn into zigzags, one nearly disappears under the horn tip, and the hem kinks near its points. The unpainted model hid this, and I missed it. The walk is common, and this is the most visible spot on the chest. The man's slots only bend a little, which is fine. Moving the slots slightly toward the center may help too, but the crumpling should go first.
2. **Both bodies, back tail while casting.** From about 0.8 to 1.12 s the underskirt comes through the tail and breaks its cream edge, the strongest line on the back. This is the mage's main action and lasts a third of a second.

**Accepted**
- Slots and flutes stretch for a moment in casting and in the run.
- The robe covers small parts of the belt at the back in casting.
- In the deep crouch, darker patches show on the front of the skirt.
- Shimmer: the texture thread measured 0.99 to 1.18 against 0.92 to 1.26 for the unpainted model. That is higher than Steel, but it comes from the shape's many edges, not from the paint.

**Differences from the sheet for Collin to judge**
- The violet is bluer and lighter than the sheet's muted plum, and the cream less pink. Both follow the approved standard.
- The outer sweep curves out less, so less of the pale lining shows from the front.
- The hood is a little rounder from the side, and each horn is held by two leather loops.

**Not tested:** live game lighting, and speed with paint.

## Weight fixes, first try (a77bf30, checked unpainted)

- **Back tail while casting: passes on both bodies.** The cream edge stays whole on the man, and only a tiny nick is left on the woman. The run and walk from behind are as good as before.
- **Woman's mantle in the walk: passes.** The front is smooth and the hem no longer kinks.
- **Woman's horns: not yet.** To keep the tips off the slots, the horns now follow the shoulder less. As a result, the lower third of her left horn sinks into the mantle from about 0.15 to 0.6 s of the cast, and the horns shrink by up to 15% in some movements. Horn is hard and should not change size, and this is the start of the mage's main action.

**Recommendation:** keep the smoothed mantle, put the horns back fully on the shoulder, and solve the overlap in paint by moving the woman's slots slightly toward the center.

## Last look (8054980)

**The finished Echohewn set passes on both bodies and is ready for Collin.** I looked at 16 painted views per body in idle, walk, run and casting.

- The woman's horns are whole at the start of the cast and lie on the mantle. Her slots stay straight and clear of the horn tips in the walk. They sit a little higher than the man's, which is not noticeable.
- The back tail keeps its edge while casting.
- Accepted: a small notch in the tail edge and a brown trouser tip at the woman's hem at 0.96 s of the cast, slightly bent slots on the man in the walk, and slots that stretch at 2.4 s of the cast.

For Collin to judge: the differences from the sheet listed under round 2. Still not tested: live game lighting.
