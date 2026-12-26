# Review criteria for the Steel, Stillwater Serpent and Echohewn benchmark sets

Written 26 December 2026 by the independent reviewer, before any revised model existed. The brief is
[../BRIEF.md](../BRIEF.md). These reviews are advice. Only Collin gives artistic approval.

## How a review works

Each set is reviewed three times: untextured geometry (G), textured model (T), and the fitted, animated set (F).
I open the GLBs myself and render them on both fitting bodies with [tools/view.py](tools/view.py): plain clay,
flat black, and colour, from the front, three-quarter, side, back and game camera, plus close views. The producing
threads' sheets are read afterwards, to see what they left out.

Every judgment below is scored on its own. There is no total score, because a good outline must not hide poor construction.

| Verdict | Meaning |
|---|---|
| Pass | Fit to show Collin. Remaining notes are optional |
| Revise | At least one must-fix. It goes back before Collin sees it as finished |
| Rebuild | The construction itself prevents the result; polishing will not fix it |
| Not judged | I could not check it. The reason is stated |

Each finding names the piece, body and view, says what is wrong, says what must change, and is marked **must-fix** or
**optional**. Where the cause looks like convenience, it says which shortcut.

## The eleven judgments

### 1. Silhouette fidelity (G, F)
Question: in flat black, does the outline say which set this is?
- Each of the set's outline features listed below shows in black from the front, side and back, and from the game camera.
- Must-fix: a listed feature is missing, exists only as a painted line, or shows from the front only.
- An overlap percentage may support this judgment. It never decides it.

### 2. Proportions (G)
Question: do the pieces sit on the body at the sizes the sheet shows?
- Compare head against shoulders, waist against hips, where each skirt or plate row ends, and foot size.
- Must-fix: bulk that hides the waist, a helmet or hood that reads as a bucket or a skullcap, clown or slipper feet,
  or a female fit that is only a scaled male fit.

### 3. Construction quality (G)
Question: could a smith, leatherworker or tailor have made it, and could someone put it on?
- Every plate has a visible thickness, a turned or bevelled edge, something beneath it and something holding it.
- Curved plates curve in two directions. A breastplate has a chest, a waist and a side, not a tube with lines on it.
- Must-fix: floating or paper-thin plates, plates cutting through each other, stacked hoops standing in for shaped
  parts, bare gaps at the neck, armpit, back of the thigh or ankle, or shading faults visible in clay.

### 4. Material identity (G, T)
Question: with colour removed, is it still this material? With colour added, is it still this material and no other?
- G: the shapes come from the family's kit in the material standard, on all five pieces.
- T: metal, mail, leather, cloth, scale and horn can be told apart in a greyscale picture.
- Must-fix: a motif stuck on as a badge while the shapes underneath are generic, or a set that is another set recoloured.

### 5. Texture quality (T)
Question: does the painting describe form and material without studio light?
- Broad value changes across each plate, light on worked edges, dark in overlaps, and quiet surfaces between.
- Viewed three ways: unlit base colour, neutral light, and the game's own light.
- Must-fix: flat fill, even noise, scratches spread uniformly, one edge highlight of the same width on every edge,
  a light direction painted in, visible seams, stretched or mixed texel density, or plastic-looking metal.

### 6. Visual cohesion (G, T)
Question: do five pieces look like one maker's work, and does each piece still look finished when worn alone?
- Edges, spacing, closures and trim repeat with purpose from head to foot.
- Must-fix: boots, gloves or headwear at a visibly lower standard than the torso, or a piece that leaves a raw end
  when its neighbour is not worn.

### 7. Front-to-back consistency (G, T)
Question: if only the back were shown, would it pass on its own? In this game the player mostly sees their own back.
- The back has its own designed shapes, equal layering and equal painting effort.
- Must-fix: bare base layer where the front has plate, straps standing in for the back of a plate, or detail that stops
  at the side seam.

### 8. Alignment with the character art direction (G, T, F)
Question: does it belong on the character on Collin's sheets?
- Rounded, confident, slightly enlarged shapes; clear planes; painted warmth; adult heroic build; grounded, not toy-like,
  not science fiction, not photographic.
- Checked with the approved head and hair in view, not on a headless body.
- Compared side by side with the green-tunic pictures (`references/Character/`, on the design PC only). What they set:
  matte cloth with broad, soft value changes; a few large folds, bunched at the knee and above the boot; thick rolled
  collar and cuffs; plain surfaces, with trim only at the sleeve and hem; warm brown leather with almost no wear.
- Her front lock hangs below the jaw and her bun sits low, so helmets and hoods must deal with both.

### 9. Animation compatibility (F)
Question: does it hold together in every clip and stress pose, on both bodies?
- Poses: idle, walk, run, one-handed, two-handed, bow, cast, overhead, crouch, gathering, hit and death.
- Rigid plates keep their shape. Cloth bends without points or pinches.
- Must-fix: skin or base layer breaking through at game distance, stretched plate, a collar or shoulder entering the
  neck or face, a skirt with legs through it in walk or run, or a grip blocked by a glove or cuff.
- Each fault is labelled geometry, weighting, animation or attachment.

### 10. Gameplay readability (T, F)
Question: at the normal camera (7.5 m, 32 degrees down) and at 20 m, can the set and its armor type be named?
- Tested at real screen size, on grass, stone and dark ground, and in a group with other sets.
- Must-fix: detail that turns to flicker, or a set mistaken for another family.

### 11. Technical performance (G, T, F)
Question: is the cost known, and was it spent where it shows?
- Triangles, GPU vertices, materials, draw calls, joints and texture size per piece, measured from the file by me.
- Frame cost compared with the overnight set, with background load recorded. A contaminated run is not evidence.
- Going over an old budget is not a fault. Unseen geometry, density on flat areas and an unmeasured claim are.
- Low geometry is a fault when it shows: visible facets on a round outline at the normal camera are a must-fix.

## What each set must show

Heights are shares of figure height from the top, read off Collin's sheets by eye. They are guides, not tolerances.

### Steel
1. Helmet: pointed crown on a full-length center ridge, angled brow over a narrow V-shaped eye slot, a pointed face plate, flared neck guard.
2. Standing collar that opens around the neck, over a V-shaped collar plate.
3. Breastplate with a real center ridge, a deep chevron step at the ribs with a navy band under it, and side panels that narrow to a fitted waist.
4. Three shoulder plates that fan outward and end in points, with mail showing below them.
5. Forearm plate that flares to a peak at the elbow, a wrist ring, and a separate hand plate.
6. Hip plates in overlapping rows that sweep outward, long navy panels with steel borders down to about 63%, mail between.
7. Pointed knee plates, ridged shin plates that rise in the center, and closed steel shoes in overlapping plates.
8. Back: ridge and chevron repeated, full rows of hip plates, a pointed tail plate, shaped calves.

### Stillwater Serpent
1. Peaked hood that is wide at the jaw, with a thick pale rim and a spiral overlap wrapping round the back.
2. Leaf-shaped scales in rows over both shoulders, longest at the center back.
3. Smooth panels wrapping the chest on one diagonal, with a pale belly panel that continues round the back.
4. Skirt of large curved scales, lower at the sides than the front, ending at about 62%, with woven reed strips.
5. Bracers and boots built from the same wrapped scales, bound by crossing reed ties.
6. Real folds in the sleeves and trousers.
7. Must not become plate: scales overlap and follow the body, with no hard ridges and no metal shine.

### Echohewn Mantle
1. Tall collar, open at the front and standing away from the neck.
2. Stiff mantle ending in two points in front and one deep point behind, at about 25% in front.
3. Two curved horn stays that sit on the shoulders and hold the mantle.
4. Full sleeves with a pointed over-sleeve, gathered into a turned pale cuff, over wrapped hands.
5. Fitted waist, then long overlapping tails that open over a cream pleated underskirt, ending at about 91%, with a visible lining.
6. Narrow front panel ending in a point. Center split behind.
7. Peaked hood that works with the collar.
8. Must not become a cone: the hem has points, depth and different lengths, and the folds are not evenly spaced copies.

## Where the sheets are wrong or disagree

My recommendations, so that no thread is marked down for following them. Collin may rule otherwise.

| Point | Recommendation |
|---|---|
| Steel's chest mark is a garbled letter | Replace it with the small guild stamp and slim chevron named in the standard. No letters |
| Steel is warm, dark grey on the sheet; the standard says cool light grey #929ca5 | Follow the standard's color. It also keeps Steel apart from Iron and Ashsteel |
| The standard gives Steel gauntlets three neat bands; the sheet shows one long flared plate | Follow the sheet. Stacked bands are one of the faults Collin named |
| Echohewn is a strong mid purple on the sheet; the standard says pale violet #9788b0 and "avoid strong purple" | Paler outer cloth. Keep the darker violet for mantle and front panel |
| The sheet's Echohewn slots are partly pale paint and partly cut openings | Real depth on the sleeves only if it survives at game size. Otherwise painted recesses |
| Echohewn's hood and tall collar occupy the same space | Hood drops inside the collar. Test a 60 degree head turn before texturing |
| The same bright border runs round almost every plate and hem | Keep borders on leading edges and outline edges. Vary the width. The standard asks for two thirds quiet surface |
| Boots have modern lugged rubber soles | Plain stacked leather soles |
| The female is only shown bare-headed and from one side | Her helmet and hood must be designed and shown, with her low bun |
| Dark mail on a dark background hides the inner arm and thigh | Threads must decide those areas, not leave them empty |

## Where the work starts from

Overnight Steel, rendered with my own tool in [baseline/steel_overnight.jpg](baseline/steel_overnight.jpg): 5,743 triangles
male, 5,679 female, five materials. Against the criteria above it fails judgments 1 to 4 and 6 to 8:
- The helmet is a dome with a ring round it. The waist, forearms and upper arms are stacked hoops.
- The chevrons are small stickers. The chest has no chevron step and little ridge.
- The back of the hips and legs is bare base layer with strap lines, and the heels are uncovered.
- The feet read as sandals, and the female helmet leaves her chin and neck exposed.
- What is worth keeping: the fitting to two bodies, the skeleton, weights and slots. The helmet, torso, arm, hip and foot shapes need rebuilding.

**Serpent and Echohewn have no overnight game models.** Only concept meshes exist (`../../concepts/sheets/serpent_armor.png`,
`echohewn_armor.png`). "Before" pictures must say so. Both share a cap in place of the hood, tube-like limbs and slipper
boots, and Echohewn's robe is close to a plain cone. They are not a base to refine.

## What I took from the outside references

Looked at on 26 December 2026. No RuneScape shape, name or motif may be used.
- **Dragonwilds, in-game player pictures** (Bronze, Iron, Leather, Hard Leather, Studded, Green Dragonhide, Wizard, Dark
  Wizard; White Knight on a mannequin). Each plate is one calm plane with a brighter worked edge, and mail or cloth
  carries the fine texture. Even Bronze and Iron, the first metals, have fitted shapes and a second material.
- **Dragonwilds, studio pictures** (Mithril, Blue Dragonhide, Infinity). The back gets its own layered design. Leather straps
  explain how the hip and shoulder plates hang. These pictures use studio light, so they do not show in-game texture.
- **Dragonwilds robes.** A few broad panels with a deep split, a short shoulder cape and uneven hems do the work, not many folds.
- **RuneScape 3 equipped pictures** (Steel, Rune, Elder Rune, Green Dragonhide). Heavy steel gets its richness
  from ridges that follow the body and from shaped, overlapping hip plates, and stays readable in one grey.
- **RuneScape 3 avatar refresh** (body comparisons and the smithing outfit sculpts). Thick, rounded, clearly
  layered garment edges with large stitches.

Sources: [Dragonwilds worn equipment pictures](https://dragonwilds.runescape.wiki/w/Category:Worn_equipment_images),
[Dragonwilds armour](https://dragonwilds.runescape.wiki/w/Armour),
[RS3 Player Avatar Refresh](https://runescape.wiki/w/Player_Avatar_Refresh), and the equipped pictures on the RuneScape Wiki.

Limits: one search for the artists' own portfolios found nothing for Dragonwilds, so no wireframes or turnarounds by its
artists were seen. I did not find in-game pictures of armor redrawn for the RS3 refresh itself.

## Shortcuts I will look for

- One shape repeated on arm, waist and leg because it was easy to generate.
- A mirrored front used as the back.
- Folds, scales or plates copied at equal spacing.
- A female fit made by scaling.
- Detail pushed into the texture that changes the outline on the sheet.
- Good-looking pictures from one angle, one light or one body.
- "Within budget" offered as the reason for a missing shape.
- Problems listed as known and then left in.

## Added after reading the Steel brief, before any revised model

These are open questions about `../briefs/01_STEEL.md`. I will settle them on the models.

| Change in the brief | First view | What would make me reject it |
|---|---|---|
| Painted chevron in a diamond replaces the chest spiral | Sound. Both shapes belong to Steel, and the sheet's mark is a drawing error | It reads as a rank badge or an app icon, or it competes with the large chest V |
| Shoulder cap's inner peak lowered 3 cm | Reasonable for movement, but the raised peak gives the sheet its shoulder line | In black, front or back, the peak no longer breaks the line from neck to shoulder |
| Rear center plate shortened 8 cm, mail flap behind | The least certain. The long tail plate is the strongest shape on the back | The tail looks stubby or the mail flap reads as a gap. I want the full-length version rendered beside it, standing and crouched |
| "A pale raised rim on every plate" as a must-survive point | I disagree with "every". The green-tunic pictures and the standard's two-thirds-quiet rule both call for restraint | Equal-width bright borders on every plate. Vary the width, and let small plates end in a plain bevel |
