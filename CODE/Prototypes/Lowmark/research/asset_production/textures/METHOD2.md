# Revised painting method, 26 December 2026

For the three benchmark sets (`benchmarks/BRIEF.md`, sections 6 and 10). Proposal: the Creative Director approves the texture standard. Nothing here is in the live game. Sheet: `review/material_samples.jpg`. The forms on it are test shapes, not armor models.

## What the references do

Looked at in the browser, not copied or stored: Dragonwilds item renders of Steel, Rune, Green Dragonhide, Leather and Mystic pieces ([wiki](https://dragonwilds.runescape.wiki/w/Armour)), Jagex's in-game pictures of the refreshed RS3 Iron, Steel and Rune sets ([news post](https://rs.runescape.com/news/19703-remastered-journey-preview-round-up)), and the Steel, Stillwater Serpent and Echohewn concept sheets. I found no professional portfolio showing the Dragonwilds armor textures themselves.

- **Each plate is painted as one shape.** Light at the top, darker where it tucks under its neighbor. The middle stays quiet.
- **Metal shines from live light.** RS3 Steel is a fairly dark, plain surface with real highlights. Little of the shine is in the paint.
- **Borders do the drawing.** A thin pale rim with a dark line inside it separates plates, scales and cloth panels.
- **Second materials carry the fine texture:** mail, stitching, weave, lacing.
- **Shadows turn cool** instead of only getting darker.

## What changes

| | First method (weapons, Iron armor) | Revised |
|---|---|---|
| Unit of painting | The whole item, by position in space | Each named plate, in its own across and down directions |
| Metal shine | Painted bands on a matte surface | Roughness, plus one small reflection shared by all equipment |
| Edges | Wear on every hard edge | Border from the plate's outline only; folds and creases are shaded, not outlined |
| Item-specific work | A few marks | An art file for every asset, then a hand-paint layer (below) |

## Which maps earn their cost

Measured on the samples at 512 px in Landing light. Difference is the mean change on the item, out of 255, against the recommended version.

| Version | Extra texture memory | Steel | Mail | Leather | Scale | Cloth |
|---|---|---|---|---|---|---|
| Color only, matte | none | 17.5 | 6.4 | 5.3 | 6.0 | 3.5 |
| **Color, with roughness and metal in its alpha channel, and a shared reflection** | **none per item** | | | | | |
| The same as a separate map | doubles it | 2.9 | 1.8 | 0.1 | 0.0 | 0.0 |
| Plus a normal map | doubles it | 4.8 | 12.6 | 1.3 | 1.4 | 0.7 |

- **Recommended: the bold row.** It is the largest visible gain, most of all on metal and in storm light. The alpha channel is already paid for, because the graphics card stores four channels either way.
- **Normal map: no**, except possibly for mail, where it changes the look most. I would not call that change better.
- **GPU time:** 2.00 ms color only, 2.07 ms recommended, 2.24 ms with a normal map, for 21 samples filling the view at 1920 x 1080. One run each on a shared PC, so read it as "small", not as a precise figure. Crowds still need testing.
- **Needs a renderer change before live use:** a small shader addition for equipment and one reflection per light preset. The matte color still looks finished without it.

## Texture density

Compared at about 9, 4.6 and 2.3 px per cm on the Steel sample. At 2.3 stitching blurs and borders go soft. At 4.6 both hold up close. **Target about 5 px per cm on every piece.** The present Iron torso has 2.5.

Reach it with a 1024 px map on torso and legs, 512 px on the rest: about 14.7 MB per full set uncompressed, against 6.7 MB with 512 px everywhere. Sharing one half of the map between left and right plates could save much of that, where a set is symmetric.

## Deliberate painting, asset by asset

This is the plan for the benchmark sets. The samples tried steps 1 and 2 in a simple form. Step 3 is untested.

1. **Foundation.** Shared recipes: steel, mail, leather, scale, wool, linen, brass.
2. **Art file.** One per asset. It names every plate, gives it a recipe and direction, and places what belongs only there: the Steel chevron and guild stamp, Echohewn's three resonance lines, stitch paths, the scales that turn pale at the belly, where a strap has rubbed.
3. **Hand-paint layer.** A separate transparent layer on top, painted on the model in Blender. It survives a repaint of the foundation as long as the UVs are frozen.
4. **Look, correct, repeat.** Every piece is looked at from front, side, three-quarter and back, unlit, in neutral light and in game light. Corrections go into steps 2 and 3, piece by piece. Independent review follows.

Colors follow the material standard where a sheet differs: Steel is cool light gray, Echohewn is violet-gray.

**Needed from the geometry:** each plate a separate connected part, borders with real thickness, cloth panels as their own parts, final shape before UVs are frozen.

## Where the current weapon and Iron textures fall short

Documented for review. Nothing is being rebuilt.

- **Painted shine on a matte surface.** Metals read as painted wood or stone when the item turns. It is the main reason Iron, Cinderbrand and Hollowglass merge in storm light.
- **Space, not form, drives the paint.** Gradients run through the whole item, so neighboring plates do not separate and broad faces look flat.
- **The same treatment everywhere.** Edge wear and tonal variation follow one rule per metal. Two swords of one metal differ by shape only.
- **Little deliberate work.** Only the first items have placed marks. The rest are fully automatic, which the brief rules out as the whole process.
- **Uneven density.** Roughly 6 px per cm on weapons, 2.5 on the Iron torso.
- **Still good:** wood, grips, bindings, the metal palettes, UVs and export.

Proposed correction, later and only if approved: keep UVs and palettes, move metals to the revised recipes with roughness in alpha, then give each family an art pass.

## Weak points in the samples

- Leather is too orange, and its creases are faint.
- Scale rims are too even in width and brightness, and in storm light the highlight makes scale look metallic. It needs a rougher, cooler sheen.
- Mail still looks like punched sheet when close.
- Nothing has been tried on real armor, on a moving body or in the live game.

## Run it

`forms.py` (Blender) builds the test forms, `paint2.py` paints them, `view.mjs` renders them, all in `samples/`. Working buffers are about 240 MB a form; delete the `.npz` files afterwards.
