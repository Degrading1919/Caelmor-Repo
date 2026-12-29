# Weapon review: checks for the first five samples

29 December 2026, by the independent reviewer, written before any sample existed. Source: Collin's weapon brief and references of the same day.
The concept sheets are not in the repository. Collin decides; work stops for their approval after the five samples.

Each sample is reviewed twice: **gray** (shape, before any paint) and **painted**. I render and test them myself before reading the producer's notes.

## Where a flaw counts

At the default game camera (7.5 m) and the closest player zoom (3.3 m), at normal speed. Closer only: noted as polish. Emission is off for every judgment.

## Gray stage

| Sample | The sheet's idea, must show in black and gray | Fails when |
|---|---|---|
| Dawnmetal greatsword | A real open eye at the base of the blade, flanks that sweep in like leaves, a guard rising in two long arcs, a grip with one swelling at mid-length | The eye closes up at 7.5 m, or it is only painted; the blade is a plain leaf; it looks like the one-handed sword enlarged |
| Dawnmetal shield | A deep oval with a second oval inside, nested leaves along the lower sides and a small crown of leaves above | It is an egg with a line; the leaves become an even border or a wreath |
| Deepwrought greatsword | A broad pale blade, a dark tenon rising inside it, one brass key at the guard, a heavy guard falling at the ends | Stair steps or boxes; the tenon is a flat color patch with no depth; more than one key |
| Deepwrought shield | Four dished pieces, strong taper to a point, dark deep joints, one key where they meet | It reads as a window or a grid; it is flat from the side |
| Firstwood staff | A tall empty almond grown from two twisting stems, fine metal line inside, three leaves on top | The opening closes at 7.5 m; it looks like a bent wire or a wand; the head is out of scale beside the other staves |

For all five:
1. **Size:** greatsword 1.55 m, staff 1.70 m, shield 0.60 to 1.00 m. Grips fit the existing hands. The greatsword needs room for two hands and must read as two-handed at once.
2. **Worked on every side.** The back of the blade and guard, the shield's strap and grip, the butt. Seen from the side, blades have a wedge section and shields a real curve.
3. **One signature join per item.** It holds the thing together; it is not stamped on grip, head and butt alike.
4. **Kin to its armor in shape,** not only in color: leaves and pale line for Dawnmetal; dark block through pale stone and one key for Deepwrought; the long opening for Firstwood and Firstlight.
5. **Not copied from the sheet blindly.** Its studio light, texture and guessed backs are illustration.

## Painted stage

1. Broad value groups, shaded overlaps, selective edges. Metal, wood, hide and brass can be told apart in gray.
2. Dawnmetal runs from near-ivory to bronze and is neither tan nor yellow. Deepwrought is a grayed purple with dark joints and worn pale edges, not one flat purple. Firstwood is not the same cream as Firstlight's cloth.
3. No light direction painted in, no even outline round every edge, no projected concept art.
4. Readable in daylight, shade and low light, over grass, stone and dirt.

## In the hand, both bodies

Hand and wrist on the grip; second hand on the greatsword; shield clear of forearm, hip and chest; swap between items; idle, walk, run, attacks, block; casting with the staff. With the matching armor and with the green tunic. Attack timing unchanged.

## Side by side

Each late weapon beside Stillsilver, Skirl and Hollowglass at equal camera scale, with the questions in [LATE_SETS.md](LATE_SETS.md). It must win or tie. More size, trim or glow does not count as winning.

## Gray stage, first look (88ea1878)

![The five samples beside the existing Stillsilver, Skirl and Hollowglass weapons](weapons_gray.jpg)

Swords and shields: Stillsilver, Skirl, Hollowglass, Deepwrought, Dawnmetal. Staves: Stormwood, Glasswood, Firstwood. The older ones are the models from before this brief.
Rendered by me from the committed files; in the hand on both bodies at 7.5 m and 3.3 m, single moments of standing, walking, running, attack, block and casting. Full clips are still untested.

| Sample | Verdict |
|---|---|
| Dawnmetal greatsword | **Pass, ready for paint.** The eye is open, the flanks flow, the guard and grip belong to it. The best of the row |
| Deepwrought greatsword | **Small changes first** |
| Deepwrought shield | **Small changes first** |
| Firstwood staff | **Small changes first.** The outline wins its row |
| Dawnmetal shield | **Back.** The weakest of the five |

**Deepwrought greatsword.** (1) The blade is a plank with almost parallel sides and a blunt cap. Let it taper clearly, with a longer point, and keep the sheet's stepped shoulders at the base. (2) The tenon hardly shows in gray. Deepen it or raise the pale shoulders round it so that it casts a shadow. (3) A pinhole goes right through the blade at the tip of the tenon.

**Deepwrought shield.** It is a real shield now with a good taper. But four near-equal panes with an even cross still suggest a window at 7.5 m. Lower the cross joint, make the upper stones larger, let the rim run unbroken over the joints, and make the key larger. From the side the upper half bulges and the lower half folds back; one continuous curve is better.

**Dawnmetal shield.** In black it is a plain oval, and the leaves are thin ribs that read as a second rim. The inner oval has a flat facet in the middle and looks like a dish. Give it a center ridge as on the sheet, make the side leaves broad enough to overlap each other, and let the crown leaf break the outline at the top, and perhaps two leaf tips lower down.

**Firstwood staff.** The almond stays open at 7.5 m from in front and behind. (1) Both stems have the same thickness all along and look like bent tube: swell them at the widest point and thin them toward the leaves. (2) The winding strand sinks in and out of the shaft in patches; let it wind visibly or leave it out. (3) The leaves are too small to read; about half as large again.

**The three questions.** Broader greatswords: agreed, the provisional range made them look one-handed, and the wide base is right for a two-handed weapon. The Dawnmetal shield's leaves: too quiet, see above. The staff head turned 55 degrees: agreed; from the side it closes to a line at some moments of the walk, which is acceptable.

## Second gray round (e2015f4f)

All five may be painted. The Dawnmetal shield is still the weakest of the five; its bands should stay clearly darker than the inner oval.

## Painted (2b795d2b, files as of 13eb101e)

![The five painted samples from the front, then in hand on the woman: swings, run, shields, staff casting](weapons_painted.jpg)

Seen front and back; in hand on both bodies as still moments of swing, block, run and staff casting; and the weapon thread's pictures from the development build in daylight and low light, including the row with Stillsilver, Skirl and Hollowglass. Nothing is emissive, so they read without glow. A pass is advice; Collin approves.

| Sample | Verdict |
|---|---|
| Deepwrought greatsword | **Pass.** Cut faces with one tone each, dark tongue, brass key. Reads as Deepwrought at 7.5 m |
| Dawnmetal greatsword | **Pass.** The open eye and pale ridge read at 3.3 m. Polish: at 7.5 m the blade is one even gold; darker outer leaves would let the inner leaf show from afar |
| Dawnmetal shield | **Pass.** From weakest to one of the best: the pale oval in dark bands reads at once, the leaf tips break the outline and the crown leaf grows from its neighbors |
| Deepwrought shield | **Pass.** Polish: faint diagonal creases in the plum panels look like modeling triangles, not cut stone |
| Firstwood staff | **One small correction.** The golden line inside the opening is not visible in any of my pictures, front, back or in hand at 3.3 m. Without it this is a well-made plain wooden staff, below its rank. Make the line wide and pale enough to see at 3.3 m, still without glow |

**Beside the earlier families:** the broad blades of both greatswords hold their own next to Stillsilver and Hollowglass, and better than Skirl's thin one.

**Pose, not model:** straight from the front the greatswords stand almost edge-on in the ready stance, and in the run the guard lies against or in the body. The existing steel greatsword does the same. A small turn of the wrist in the stance would show the blade that these two are made for.

**Not covered:** the film at full speed (I saw stills only), equipment swaps, and shade seen by me. INVENTORY.md was not checked row by row.

**Corrected (a47b19c5): the Firstwood staff passes, so all five samples pass.** The pale gold line is clear in the item views and shows as a light inner rim in hand at 3.3 m. It stays quiet there, because it is close to the wood in value; one step paler would be welcome polish. The Dawnmetal greatsword's outer leaves are darker and the inner leaf now shows. Picture: `paint_corrections_3.jpg`.

# Production, family by family

## Dawnmetal, eleven gray shapes (d3f3311c)

![All Dawnmetal weapons in hand, gray, woman at 3.3 m; below, six on the man at 7.5 m](weapons_dawnmetal_gray.jpg)

Seen in hand on both bodies at 7.5 m and 3.3 m in stance and swings, in the producer's item views, and beside the concept sheets. Film, painted state and neighboring tiers not seen yet.

**Eight may be painted:** dagger, sword, curved sword, spear, polearm, hatchet, pickaxe, crossbow. They are clearly one family with the approved greatsword, and each works as its own tool. The differences from the sheet are well reasoned.

**Three small changes first:**
1. **Warhammer.** The head reads as a megaphone with a ball stuck on. On the sheet it is one grown shape: it swells to the striking face, narrows over the neck and runs out into the rounded rear. Let the body flow into the rear knob, and give it two or three raised folds that sweep back from the face.
2. **Battleaxe.** The same ball on a stalk. Blend it into the head as one rounded end. The blade itself is good.
3. **Mace.** Four hard faces make it a flower bud. Give it six to eight soft lobes and make it a little broader; in hand at 7.5 m the head is small for a mace.

The rest is polish: the block on top of the crossbow is a plain cube.

**The open eye:** it sits in the neck of all five hafted weapons, as on the sheets, so it stays. Do not add it anywhere else in the family.

## Dawnmetal, the three corrections (3813ccc6): pass

Warhammer and battleaxe heads are each one grown shape now, and the mace is a lobed head that reads at 7.5 m. With these, all eleven Dawnmetal shapes may be painted.

## Skirl, thirteen gray shapes (3813ccc6)

![Skirl weapons in hand: gray on the woman at 3.3 m, then six on the man at 7.5 m; bottom row, the three corrected Dawnmetal weapons](weapons_skirl_gray.jpg)

Seen on both bodies in one stance or working pose per weapon, at 7.5 m and 3.3 m, in the item views and beside the concept sheets. The comparison with Stillsilver and Hollowglass is the producer's picture, with those two families' old greatswords. Swings, film and paint not seen.

**All but the greatsword may be painted.** Pale edges, swept points and paired slots make a family that is built differently from Dawnmetal, and it belongs with the armor's crest.

**Greatsword, one change first.** The size is right: about the sheet's proportions, solid below, slots visible at 7.5 m, and it holds its own beside the other two. But the blade is a flat sheet. The concept has raised ribs that run from the guard up to the slots, and flutes are Skirl's mark on the armor too. Add two or three low ribs with real depth.

For the paint: carry the same ribs onto sword, dagger and curved sword as light and shadow. Separate the weapon's blue from the armor's; at 7.5 m the mace, sword and dagger sink into the skirt in the ready stance, and only their pale edges save them.

Polish: the pommels of the blades are small knobs; the sheet has the split point that the two tools have.

## Deepwrought, eleven gray shapes (eddb7d8f): all may be painted

![Deepwrought weapons in hand: gray on the woman at 3.3 m, six on the man at 7.5 m; bottom row, the Skirl greatsword with its ribs and five Deepwrought swings](weapons_deepwrought_gray.jpg)

Seen on both bodies in one stance or working pose per weapon at 7.5 m and 3.3 m, five of them also at one moment of a swing, in the item views and beside the concept sheets. Film and paint not seen.

Heavy pale heads let onto dark stone and locked by one brass key: this is a construction of its own, neither Dawnmetal's grown shapes nor Skirl's swept points. Warhammer, battleaxe and hatchet are the strongest; the key still shows on them at 7.5 m. It belongs with the refined armor and the approved greatsword and shield.

For the paint: in the ready stance the sword, curved sword and mace lie over the mauve skirt in nearly the same value. Keep the blade edges and the mace ribs the palest stone.

Polish: the mace's ribs stand so far apart that it looks a little like a lantern; the sheet's are thicker and close up. The end caps of the hafted weapons are smaller than drawn and could carry more weight.

**Skirl greatsword (c90fbadd):** the raised ribs are there and catch the light at 3.3 m. May be painted.

## Stillsilver, thirteen gray shapes (2f652111)

![Stillsilver weapons in hand: gray on the woman at 3.3 m; shield close and five on the man at 7.5 m; bottom row, the corrected Deepwrought mace and five Stillsilver swings](weapons_stillsilver_gray.jpg)

Seen on both bodies in one stance or working pose per weapon at 7.5 m and 3.3 m, five of them also at one moment of a swing, in the item views and beside the concept sheets. Film and paint not seen.

**Nine may be painted:** dagger, sword, curved sword, battleaxe, spear, polearm, crossbow, hatchet, pickaxe. The S line is a construction of its own, and the blades are the most elegant outlines so far. The two counts over budget are no reason to simplify.

**Four need one change first:**
1. **Shield.** In gray it is a smooth egg with a hook; the flow is only a change of color. On the sheet three raised ridges run in one sweep from the upper curl to the lower one. Model them. It is the largest surface of the family.
2. **Mace.** The even diagonal bands make a striped ball. On the sheet a few thick ridges twist round the head, rise into blunt knobs and part unevenly. Fewer, thicker ridges that break the round outline.
3. **Warhammer.** The ridges lie on the head like thin cords. Let two or three broad folds grow out of the striking face and run into the tail.
4. **Greatsword guard.** At 3.3 m it is a flat board cut like a bird's head, with the gem as its eye. Thin the arms toward the curls, give the plate a raised middle, and let it flow into the root of the blade.

**Beside Skirl, Deepwrought and Dawnmetal** (the producer's picture, greatswords): each has its own outline at 7.5 m and none looks poorer than Stillsilver. Deepwrought's is the plainest, so its paint has the most to carry.

For the paint: in gray at 3.3 m the hollows of sword and greatsword hardly show; they need clear light and dark along the ridge.

**Deepwrought mace (c3624a07):** the ribs close up now and it no longer looks like a lantern.

## Stillsilver, the four corrections (a1fee603): pass

The shield's folds sweep from curl to curl and read at 7.5 m, the mace is a twisted head and no striped ball, the warhammer's folds grow out of the face, and the greatsword's guard flows into the blade. All thirteen Stillsilver shapes may be painted.

## Hollowglass, thirteen gray shapes (07e55b7c)

![Hollowglass weapons in hand: gray on the woman at 3.3 m; then swings on the man; bottom row, the corrected Stillsilver pieces](weapons_hollowglass_gray.jpg)

Seen on both bodies in one stance or working pose per weapon at 7.5 m and 3.3 m, five of them also at one moment of a swing. Film and paint not seen.

**Eleven may be painted.** Iron on one side and glass carrying the edge on the other is a construction of its own, uneven like the armor, and it reads at 7.5 m in every piece. Battleaxe, polearm and crossbow are the strongest.

**Two need one change first:**
1. **Greatsword.** In gray it is one flat sheet with a straight board as guard. Let the glass stand proud of the iron in two or three large facets, and give the guard a ridge and arms that thin toward the ends, as on the sheet.
2. **Shield.** The glass is one nearly smooth sheet. Break it into a few large facets with chipped steps along one side, as drawn.

**The mace** reads well in the swing. In the ready stance its dark red sits before the armor's glass. That is for the paint: a paler iron edge on the flanges, and brighter glass between them.

## Ashsteel, thirteen gray shapes (405a8773)

![Ashsteel weapons in hand: gray on the woman at 3.3 m; swings on the man; bottom row, greatsword from two sides and both shields close](weapons_ashsteel_gray.jpg)

Seen as above. Long stepped facets and one ember seam: again a construction of its own, and the seam ties it to the armor.

**Ten may be painted.**

**Three need one change first:**
1. **Mace.** It narrows at both ends like a lemon. On the sheet broad wedges flare outward to the top round a pointed crown: fewer, thicker wedges, widest near the top.
2. **Shield.** The arrow-shaped step across the middle is only a change of tone. On the sheet it is an upper plate lying over a lower one. Give it a real edge.
3. **Battleaxe.** The rear is a faceted ball on a stalk, like the first Dawnmetal one. Set it close to the head as a short block.

For the paint: in the ready stance half the greatsword's blade has the same tone as the ground and vanishes at 7.5 m, and so does the polearm's. The wide facet needs a lighter value and a pale edge. Collin has also asked for the ember accents to show more in shade.

## Ashsteel, the three corrections (ea6fb022): pass

The mace flares to the top round its crown, the shield has a real upper plate, and the battleaxe's rear is a short block. All thirteen Ashsteel shapes may be painted.

## Mirewrought, thirteen gray shapes (809d2225): all may be painted

![Mirewrought weapons in hand: gray on the woman at 3.3 m; swings on the man, with the three corrected Ashsteel pieces; six at 7.5 m](weapons_mirewrought_gray.jpg)

Seen on both bodies in one stance or working pose per weapon at 7.5 m and 3.3 m, four of them also at one moment of a swing. Film and paint not seen.

Stepped slabs held in dark iron, slots in threes, a wide foot: a construction of its own again. The shield is the best so far; its bands, belt and stone are real pieces and it is unmistakable at 7.5 m. Warhammer and crossbow are close behind.

For the paint: the greatsword's blade is nearly one dark green in the ready stance. Part the raised middle from the side steps by value. The slots are flat dark marks; give them a light lower edge so they read as cut.

## Cinderbrand, thirteen gray shapes (ab020c73)

![Cinderbrand weapons in hand: gray on the woman at 3.3 m; swings on the man; six at 7.5 m](weapons_cinderbrand_gray.jpg)

Seen as above. Hooked dark iron with sunk panels and one square brand: grim, plain and clearly its own. The sunk panels show even in gray.

**Twelve may be painted.** **The mace needs one change first:** the head is small and its claws hang down like a squid's arms. Make the head about a quarter larger and let the claws swing outward before they turn down, as on the sheet.

For the paint: this is the darkest family on the darkest armor. At 7.5 m sword, dagger and mace are lost against the skirt. They need a pale worn edge, and the brand must stay the one warm point, also in shade. The plate at the top of the shield is so pale that it looks like a brick; bring it down to the iron.

## Hollowglass greatsword and shield (4ec35568), Cinderbrand mace: pass

The greatsword's glass stands on the iron in large cuts and its guard has a ridge and thinning arms. The shield's glass breaks into big facets with a chipped step, visible at 7.5 m. The Cinderbrand mace is large enough now and its claws swing outward. All thirteen shapes of both families may be painted.

## Steel, thirteen gray shapes (797db407): all may be painted

![Steel weapons in hand: gray on the woman at 3.3 m; swings on the man; the corrected Cinderbrand and Hollowglass pieces; six Steel weapons at 7.5 m](weapons_steel_gray.jpg)

Seen on both bodies in one stance or working pose per weapon at 7.5 m and 3.3 m, four of them also at one moment of a swing. Film and paint not seen.

Straight guards, clean center ridges and one blue chevron: plain, orderly soldier's equipment. It is less showy than the families above it, which is right for its tier, and it matches the armor's chevron. The shield is the strongest piece.

For the paint: sword, dagger and curved sword have the armor's own gray and depend on their edge at 7.5 m. Make the blades a step brighter than the plates, with one dark side of the ridge. The sheet's small square maker's mark is not modeled; paint it.
