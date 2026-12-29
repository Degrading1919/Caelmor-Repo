# Benchmark armor textures

METHOD2 painting for the benchmark sets. 26 December 2026. **Steel, all five pieces on both bodies, every paint point from the reviews answered; only the final body armor awaits its last check.** The body armor is built on the model of commit 4c12726, the other pieces on 079a7af. Not in the live game. The final texture standard is Collin's to approve.

Pictures: [man](../review/steel_r3_male.jpg) and [woman](../review/steel_r3_female.jpg) (paint only, Landing, storm, close views; made with the reviewer's `lit.mjs`, reflection without sun), [casting at 3.84 s and 2.4 s](../review/steel_r3_cast.jpg) (man above, woman below), [the final body armor in motion](../review/steel_r4_motion.jpg), [cheap fallback](../review/steel_r2_fallback.jpg).

## Stillwater Serpent: answers to the fitted review (1090727)

[Pictures](../review/serpent_r6_folds.jpg).

- **Dark cloth**: `folds()` paints a few broad folds measured from the model's own joints: elbow, armpit, behind the knee and where the trousers enter the boots. They start in the crook, cross each other unevenly and fade toward the outside. The cloth stays nearly black.
- **Dark smudges beside the hood**: baked shadow on the neck folds and scale roots, seen once the mantle moves. It is now nearly removed from the whole mantle; the painted darker root of each scale stays.
- **Model, not paint** (also on the unpainted model, run at .36 s): on the woman, corners of a lower layer come through the upper scale on her right shoulder, besides the known undershirt corner on the left; a much smaller sliver shows on the man's left shoulder.
- **Shimmer** repeated with this paint: .70 to .99 gray levels over the whole figure (Steel .74 to .88), reed straps 3.1 to 6.0; the same as on the drafts.
- **Woman's torso**: now on 033cd29, the final model (only weights changed); [final pictures](../review/serpent_final.jpg). The full movement test was repeated with the final paint on both bodies: no stretching, no skin through the woman's set, 12 points summed over 45 movements on the man.

## Stillwater Serpent: complete set, checked in movement

Pictures: [man](../review/serpent_r5_male.jpg), [woman](../review/serpent_r5_female.jpg), [in movement](../review/serpent_r5_motion.jpg) (man left, woman right). Torsos on 60c1d1c; all ten pieces match their approved models (`verify.py`).

- **Movement**: the whole test (`lab_suite.mjs test --from painted`) on both bodies, then close views of twelve moments. Found and fixed: the mantle's baked shadow showed as a dark swirl on the side of the body when the mantle lifts in the chop.
- **Model, not paint** (the same on the unpainted model): on the woman a small dark corner of the undershirt comes through her left front shoulder scale, in the run at .4 s and with the arms overhead.
- **Shimmer** was measured on the drafts (next section); the paint has changed since only by that shadow.
- **Not checked**: the live game.

## Stillwater Serpent: small refinements, shimmer and what is open

- **Gloves**: shorter, thinner stitches. **Boots**: the wrap's narrow end inside the leg is dark teal, no longer a pale line. Both match their reviewed models (`verify.py`).
- **Torsos**: not delivered. The shoulder scales get one more model fix. The recipe already handles the man (he has one more part than the woman) and was tried on 3c008c7 on both bodies.
- **Shimmer**: both bodies turned in half-degree steps at gameplay size, front and back, Landing and neutral, with the draft torsos. Mean change over the whole figure: .70 to .98 gray levels, against .74 to .88 for the approved Steel set. The man's skirt straps alone: 3.2 to 5.0 with the weave, 1.6 to 3.1 with flat color, on 80 to 120 pixels. So the weave adds a little; left as reviewed. If it shows in the game, lower its contrast in `reed()`.
- **Not checked**: movement, and shimmer in the live game.

## Stillwater Serpent: answers to the review of c1eafae

[Pictures](../review/serpent_r4.jpg). The legs passed.

- **Gloves**: cooler, darker brown, a sewn seam round thumb and little finger, creases at the wrist and thumb.
- **Boots**: moved to the approved model d74bd22.
- **Square patches on the woman's pale band**: her band tucks under the teal wrap, and the tucked triangles had almost no texture space, though a sliver of them shows. The band now keeps full density (`KEEP`) and its baked shadow is softer. Painted on bc22f58; it moves to her corrected model when that passes. The same settings will be used on the man.
- **Upper mantle scales**: deeper teal, weaker streak.

## Stillwater Serpent: hands, legs and the woman's body armor (awaiting review)

Built on commit bc22f58. [Pictures](../review/serpent_r3.jpg): woman above, man below, in neutral, Landing and storm light, then close up. **In the man's pictures the body armor is still the modeler's plain colors; its shape is not passed yet.** The boots are on the old model (bc90068).

- **Mantle and skirt**: no painted scales. Each modeled scale gets its own direction from its edge, darker at the root and lighter at the tip, one soft streak and faint growth lines (`panel()`).
- **Chest**: smooth teal wraps with one streak each and one faint patch of scales on the upper one. The pale band has long soft belly folds and is a step darker than the edges (`sash()`).
- **Bracers**: scales only on the big upper plate. **Straps**: the flat reed weave, on 1.6 times the texel density.
- **Cloth and leather**: charcoal shirt and trousers, dark brown gloves and belt, pale metal buckle and brooch, a green glass stone.
- **Moving parts**: the sleeves near the armpit and the cloth under the mantle keep full texel density (`KEEP`), because they show in motion.
- Hide averages OKLab lightness .41 (hands), .45 (legs and body armor); the standard is .451. `verify.py`: all pieces match their reviewed models.
- **Not checked yet**: motion and shimmer, planned for the whole set.

## Stillwater Serpent: hood and boots (paint passed by the reviewer)

Built on commit bc90068, both bodies. The boots move to the cleaned model when it is committed. Torso, hands and legs wait. [Pictures](../review/serpent_r2.jpg): paint close up, then neutral, Landing and storm light, man above and woman below. The last two columns are gameplay size. The unpainted pieces there show the modeler's plain colors. [First round](../review/serpent_r1.jpg).

| Point from [paint review 1](../../benchmarks/review/SERPENT_TEXTURE.md) | Change |
|---|---|
| Scales turn many ways and cover everything | Rows in one direction: down and back on the hood, along the diagonal wrap on the boots. They show behind the hood's opening and under the upper edge of the large boot panel (the lower wrap stays smooth, as asked in the pass), then fade to smooth hide |
| Scale size | About 36 mm falling to about 23 mm on the hood by design, about 30 mm on the boots |
| Ring and gray highlight on the back of the hood | Both folds run beside the S edge down to the hem. The highlight is one painted teal streak; the hide is rougher, so the light no longer grays it |
| Reed band looks like rope | Flat two-way diagonal weave between two thin edges. The band gets twice the texel density (`GROW`) |
| Dashed pale line on the lower wrap | Soft teal edge |

- **Colors** come from the approved standard: hide #2c5f60 and #1e4346, belly edges #b9c9a8, shadow #0d2225, highlight #7db0aa.
- **To adjust** in `stillwaterserpent.py`: `show` (where scales appear), `rows(...)` (direction and size), `lift` (strength), `streak`. Colors are `SERPENT`, `BELLY` and `REED` in `recipes.py`.
- **Limits**: single scales and the weave are not readable at gameplay size. In storm light the hide goes dark. Not checked in motion or for shimmer.
- `GLB=<folder> py paint_armor.py ...` paints an approved copy while the working files are being edited; `verify.py <folder> stillwaterserpent` checks one set. All 4 pieces match bc90068.

## Mail as rings

After the pass, the reviewer asked for mail that reads as linked rings instead of scales. Each link now has a dark center and a ring-shaped light, at the same size and darkness. Mail gets 1.5 times the texel density (`GROW` in `../tools/prep.py`), which leaves the plates on the legs about 13% less. Map sizes are unchanged. [Pictures](../review/steel_r5_mail.jpg) (man in the top two rows).

Shimmer: I turned the man in half-degree steps at gameplay size, in Landing and neutral light. The change between steps on the dark parts is the same as before (2.89 against 2.91, and 2.92 both times). It was not tested in the live game.

## Final body armor

- Mail on top of the shoulders now shows its links when the arms swing. Faces hidden in the rest pose used to get almost no texture space; `KEEP` in `../tools/prep.py` now exempts parts that show in motion. Knees, hips and elbows were checked in motion and needed no change.
- The navy back band is painted all the way down inside the waist plate and lifted, so it reads as navy from behind in the run.

## Answers to texture review 2

| Point | Change |
|---|---|
| Gloves look like bare hands | Dark charcoal leather with a hint of warmth. Knuckle light, creases and seam kept |
| Level line across the knee plates | Planes now fan from the center point to the plate's side corners |
| Dark ticks under the collar | The broken baked shadow is replaced by a painted one, front and back |
| Paired cuts | No pairs left on plates. Several plates have none, the rest one short cut, each with its own place and angle |
| Lining tip at the arm opening (optional) | Painted as dark mail. The small modeled points can still be seen on the woman's back, close up |

## Answers to texture review 1

| Point | Change |
|---|---|
| Mail read as knitting | Small round links in offset rows, 8.2 by 6.6 mm (12.5 by 10.5 before). A true half would be about 2 pixels per link on the legs and turn to noise. Links fade to a quiet dark tone away from the light |
| Navy lost in game light | Bluer and lighter, painted as matte cloth with broad folds. Reads navy in Landing light; in storm light it is dark blue on the sky side and still warm-dark where the orange sun hits it. The belt is now a separate blue-gray leather with sheen and worn edges |
| Shins and knees plain | Bright center ridge, darker side planes, a raised upper section on the shin, a cross ridge on the knee. No new scratches |
| White glare | Sun removed from our preview reflection; lowest roughness raised, most on upward plates. Pure white in Landing light is now 0.2% of the figure or less, front and back, by my own rough count |
| Helmet ticks | Gone. The broken baked shadow above the brow band is replaced by a painted one, also at the pivots |
| Gloves flat | Leather with light on knuckles and thumb, finger gaps, joint folds and a stitched seam |
| Steel target | #929ca5, checked in the approved material standard. The old value came from a superseded file |
| Arm opening black in casting | Mid-dark mail with visible links, soft shadow near the plate, worn light edge on the steel |

Optional points done: softer marks where shin and calf join, more dark in boot overlaps, lighter sole edge at the toe, borders brighter toward their points.

## Files

- `out/<piece>.glb`: a copy of the reviewed model with new UVs and two standard maps. `out/<piece>_packed.png`: the single map for our own shader, roughness and metal in alpha. The reviewed models in `../../benchmarks/glb` are not touched.
- `prep_armor.py` makes UVs and buffers in Blender, `steel.py` holds the plates and hand-placed marks, `recipes.py` the materials, `paint_armor.py` paints, `verify.py` checks the copies, `shots.py` renders. [LIVE_NOTE.md](LIVE_NOTE.md): what the live game needs.
- Optional `layers/<piece>_detail.png` (gray, .5 = no change) and `layers/<piece>_hand.png` (RGBA) are laid over the painting. None are used now. No AI-generated pixels are in these textures.

## Measured

| Piece | Map | Average detail, px per cm (male / female) | GPU vertices, before to after (male / female) |
|---|---|---|---|
| Helmet | 512 | 6.2 / 6.0 | 2,029 to 2,707 / 2,007 to 2,754 |
| Body armor | 1024 | 3.9 / 4.6 | 3,956 to 5,816 / 3,995 to 6,166 |
| Hands | 512 | 3.8 / 4.1 | 1,970 to 3,698 / 1,994 to 3,526 |
| Legs | 1024 | 3.6 | 4,741 to 6,227 / 4,707 to 6,235 |
| Boots | 512 | 3.5 / 3.7 | 2,457 to 4,200 / 2,432 to 4,126 |

- `verify.py`: positions, normals, joints, weights and skeleton data identical to the reviewed models at every triangle corner, 10 of 10.
- Open steel averages OKLab lightness .67 to .71; the standard is .690.
- UV overlap: only on the boots, about 115 texels at 2048 in the buffers. An earlier check of the same spots found them within 0.6 mm of each other; I did not repeat it for this layout.

## Known weak points

- In storm light, navy, belt and mail still sit close together on the sunlit side.
- On the woman, small dark points show at the top of the arm opening from behind. The reviewer confirmed they are modeled: a corner of the shoulder cap's lining.
- In casting the man's mail stretches at the front of the armpit, so its links look long there, and one or two tiny light specks show on it at 3.84 s. I have not found what causes the specks.
- Not yet judged in the live game or through every movement; I checked casting only.

## Run

```
blender -b --factory-startup -P prep_armor.py -- <work> 2048 <glb files>
py paint_armor.py <work> 0 steel_legs_male ...
py verify.py ../../benchmarks/glb
```
Delete the large `.npz` files in the work folder afterwards.

## Echohewn Mantle, round 2 (26 December 2026)

Recipe: [echohewn.py](echohewn.py). Shapes: a7c9a7f, woman's legs 9adab45. Not approved, and not in the game.

- Two cloths. Stiff (mantle, hood, collar, sleeve flaps, apron, belt): secondary violet #6b5e85, nearly no folds, a stitched line inside the cream border. Light (robe, sleeves, skirt): primary violet #9788b0, folds that start at the belt, elbow and cuff, a few long pale streaks.
- Marks are plain woven lines on the hood, mantle, apron and sleeve flaps only.
- After the first review: mantle and apron darker, the cream front panel has a closing line and three soft folds instead of narrow streaks, pleats without grain.
- Trousers are dark violet to mid thigh and fade to brown, so nothing brown shows beside the apron in the run.
- Baked shadow is lifted under the belt and hip layer, where it showed as smudges in the run.
- Checks: `verify.py` BAD 0 of 10. Shimmer .99 to 1.18 gray levels against .92 to 1.26 for the unpainted model, so it comes from the shapes and cream edges, not from the paint (Steel: .74 to .88).
- Round 3: paint moved to the final weights (legs a77bf30, woman's torso c8546de), `verify.py` BAD 0 of 10. The woman's mantle slots sit about 2.5 cm higher, nearer the center and a little shorter than the man's, so her horn tips stay clear of them in the walk. The tail no longer breaks in the cast; a small notch in its cream edge remains, and on the woman a brown trouser spike shows at the hem at 0.96 s. Pictures: `../review/echohewn_r3_motion.jpg`.

Pictures: `../review/echohewn_r2_{male,female,motion}.jpg`.

## Collin's corrections of 27 December (color samples, not final)

Collin's review replaces the material standard's color values for these three sets. Pictures: `../review/correction1_*.jpg`. In the Serpent and Echohewn pictures each body shows front, back, the Landing's light and paint only, with two close views below.

- **Serpent:** darker, grayer hide with a painted soft highlight per panel and lower roughness (.62 to .46). Olive abdominal panel, warm trim, green-black cloth and brown gloves, so scales, leather and cloth differ in the paint alone.
- **Echohewn:** dusty violet and warm ivory. Skirt folds are placed one by one from the belt, with gathers above it.
- **Steel:** the guild stamp is the same chevron in a diamond, now 4.7 cm tall, blackened, and laid on the plate's own surface inside one texture island so no seam cuts it. The metal color is unchanged. The sample was painted on a torso that was still being modeled, so the files in `out/` still hold the approved version.

The final paint waits for the corrected models: shapes that change need a new unwrap.

### Steel on the corrected models (84c7c7d)

Picture: `../review/correction2_steel.jpg`, man left, woman right; the bottom row is chop, cast, overhead and idle.

- All ten pieces were unwrapped and painted again. The finger, thumb, ankle and shoe plates each have their own entry; the old painted imitation of finger plates is gone. Painted valleys between the fingers sit on the modeled scallops, at quarters of each plate.
- Stamp after review: 4 cm, thin mid-gray lines, fine light lip below.
- Baked shadow on the waist and side plates is limited to .80, because it showed as a smudge when the chest lifts.
- Checks: `verify.py` BAD 0 of 10. The movement test ran on both bodies before the waist shadow and nothing but that paint changed after it. Flicker at the game's distance is .77 to .91 gray levels, against .74 to .88 before the corrections.
- Seen in the test and not paint: a small navy fleck on the man's chest plate beside the wearer's left arm opening, where the band comes through.

### Serpent and Echohewn, second samples

Pictures: `../review/correction2_serpent.jpg`, `../review/correction2_echohewn.jpg`, on the models before their corrections. Serpent: half the painted highlight, smoother skin, warm buckle and brooch rim, thin warm trim on the upper scales, belly panel darker at its edges, darker boots. Flicker went down, not up (.64 to .91, was .70 to .99). Echohewn: two long folds in five reach the hem, shade under the sweep and tails, ivory a little toward yellow.

### In the real game (old and corrected paint, three towns)

Seen with `devshots.mjs scenes` on the man. The corrected Echohewn is no longer the brightest thing in shade and low light, and its folds show at play distance. Sheen nearly vanishes in shade, so Serpent's scales now run darker at the root and lighter at the tip, and each chest wrap from dark to light. The belly panel's middle stays light. Legs and hands have this; the torso gets it on its final shape.

### Steel, final paint on round 2 of the shapes (d07bde8)

Picture: `../review/steel_final2.jpg`, man left, woman right; bottom row from behind: run, run, chop, cast. The torso has one more part, the steel strip under the backplate. The navy band and that strip keep their light, so they read blue and steel when the backplate lifts in the run. `verify.py` BAD 0 of 10; the movement test ran on both bodies with this paint; flicker .76 to .93 gray levels (.74 to .88 before the corrections). Open and not paint: the arm cuts through the chest plate in casting at 2.4 s.

### Stillwater Serpent, final paint on the corrected torso (1651bfb)

Picture: `../review/serpent_final.jpg`, man left, woman right. Four shoulder scales now have an inside sheet lying exactly on the outer one. `prep_armor.py` sets that sheet .2 mm back in its own baking copy, because welding would drop it; the delivered model keeps the reviewed shape. The insides are painted as scale, not black. `verify.py` BAD 0 of 10; the movement test ran on both bodies with this paint; flicker .64 to .88 gray levels (.70 to .99 before the corrections). The real game was checked on the man only, in three towns: in Greyharrow's shade the belly panel, rims and scale tips carry the shape, and the teal itself stays close to the cobbles. The torso now has about 14,400 vertices on the graphics card (the man had 11,600).

Small fix after review: the dark-to-light step on each chest wrap is now measured all the way round the body (`level()`), so it no longer jumps along a vertical line above the belt. Cloth buried under the wraps gets more room on the sheet (`prep.BURIED`), because its smallest faces had borrowed the cream of a neighbouring rim.

Pale slivers on the man's back in the bow: I first took them for the layer beneath and called them a matter of shape. That was wrong. A copy with one flat color per part showed they were the rolled underside of the upper wrap, painted as glossy as its face, so it mirrored the sky at a flat angle. The undersides of the wraps are now dark and matte, on the shape from 38e6f0f, which also tucks the lower wrap further up. The woman's torso never showed them and keeps the reviewed paint of 1a2e9f6; repainting it from this recipe would darken its wrap undersides too.

### Echohewn, final paint on the corrected robe and torso (1e5d245)

Picture: `../review/echohewn_final.jpg`, man left, woman right. The lower robe and the back tails are a step darker than the outer sweep, with a wider shade under the sweep's hem, so the layers part in shade and not only by their pale rims. Folds follow the wider skirt, two in five reach the hem. `verify.py` BAD 0 of 10; the movement test ran on both bodies with this paint; flicker 1.08 to 1.20 gray levels (.99 to 1.18 before the corrections). The real game was checked on the man only, in three towns.

### Steel torso on the closed armhole (80f4f70)

Picture: `../review/steel_armhole.jpg`, man in the top three rows, woman below: the chop at .7 to .9 s from behind on the right and from the other side, standing, run and casting. The model gained a mail panel behind each armhole (parts 28 and 29) and the shirt changed by a few side faces; the plates kept their shape. The panels carry the same mail as the shirt. The sides of the chest and back plates, which lie under the shoulders at rest, had almost no texture room and showed as a flat patch with a dark edge when an arm went up; they now have their own paint and a softer shadow. The back of the armpit (`armpit()` in `steel.py`) is small at rest and stretches wide in the chop, where it showed as a pale smear above the panel; it is now dark, matte mail with little contrast. The first version of the panel (4c33b13, painted in 284b99a) showed through the shirt in casting and is replaced. Standing views look the same as before. `verify.py` BAD 0 of 10; the movement test ran on both bodies. The flicker test was not repeated on this version. Open and not paint: a thin slit in the man's shirt beside the chest plate in casting, also there on the unpainted model and in fe01439.

### Closed crowns on Steel and Stillwater Serpent (f3b275c)

Picture: `../review/crowns_closed.jpg`, from above with a magenta ball inside the helmet: man before, man after, woman before, woman after. The hole at the top of the crown is closed on both bodies. The new shapes only moved points, so `move_shape.py` put the new positions and normals into the painted heads; texture layout and paint are unchanged, and the script stops if a change is more than that. On Serpent the pale seam now ends in a point at the crown. `verify.py` BAD 0 of 6 head pieces. The movement and flicker tests were not repeated. A ring about .6 mm wide remains at the very tip in the shape itself: 2 to 5 pixels when 20 cm fills 400 pixels.

## Eight more armor families, painted December 29

Iron, Cinderbrand, Mirewrought, Boarhide, Ash hound, Ember-hardened hide, Memorywarden and Cinderweave, all pieces, both bodies, on the shapes the modeling work declared final. Pictures: [Iron to Boarhide](../review/armor_eight_a.jpg), [Ash hound to Cinderweave](../review/armor_eight_b.jpg) (man three times, woman twice). Awaiting independent review; nothing is in the live game.

- **How they are made:** `kit.py` finds each plate's own space and pairs left with right, `softs.py` holds the brushwork for hide, fleece, fur, cloth and horn. Colors, surfaces, wear and every placed mark are in each set's own art file, so the sets share tools and not a look.
- **Hidden parts seen in motion:** `LATER` in `prep_armor.py` gives mail and the panels behind the armholes more texture room. The insides of both robes keep the middle tone of the outside.
- **Two women's torsos number their parts differently** from the men's; `WOMAN` in those art files translates.
- **Checked:** `verify.py` (all 80 pieces keep position, normals and weights), and casting, chopping and running from several sides on both bodies.
- **Flaws in the shapes, small, painted over or left:** Boarhide's shirt comes through the cape behind in casting (now in the cape's color); a sliver of trouser through Ember-hardened hide's lowest hip plate at 2.4 s of casting on the man; Cinderweave's shirt and seat come through the chest and the pleats in thin slivers (same tone, no edge).
- **To confirm by the Creative Director:** the three short cuts on Memorywarden's shoulders, hood band and one panel in front and behind.

## The last nine of the seventeen, painted December 29

Copper, Stillsilver, Ashsteel, Hollowglass, Goat leather, Fell Stag, Homespun, Ridge wool and Riverwarden, all pieces, both bodies. Pictures: [Copper to Goat leather](../review/armor_nine_a.jpg), [Fell Stag to Riverwarden](../review/armor_nine_b.jpg). Awaiting independent review; nothing is in the live game. With these, all seventeen sets cleared for painting are painted. The eight sets held for artistic review are untouched.

- **Hollowglass** keeps the approved amount and placing of the glass. The glass is a dark red heart with a thin pale rim, rougher on faces that look up so that it does not flare in the sun.
- **Stillsilver** has a mid-gray mail, so that the open armhole does not read as a hole in casting. **Copper** has verdigris only in laps and beside the rolls.
- **Placed marks:** Fell Stag's swirls (hood and coat fronts) and Riverwarden's wave lines are painted, not modeled.
- **Checked:** `verify.py` (all 90 pieces keep position, normals and weights), and casting, chopping and running from several sides on both bodies in the test lab. Not checked here: the development build's own camera and lights, and mixed outfits.
