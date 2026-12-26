# Steel texture review, round 1

26 December 2026. Independent review of the painted helmet, hands, legs and boots (commit 6f17ec1, woman's helmet 0bc1305) on both bodies. The torso is not painted yet. This is advice; Collin approves the final standard.

**Verdict: the method is right and the paint is clean, but the set is not ready yet.** Helmet and boots pass after small fixes. Hands need one fix. Legs are held for three: mail, navy and the plain shins and knees.

![Evidence](steel_texture_review.jpg)

## How it was judged

Rendered with my own tool, `tools/lit.mjs`, before reading the painter's notes: paint only, neutral, Landing daylight, storm light and night camp; front and back; close, at the closest game zoom (3.3 m) and at the default zoom (7.5 m). Reflections follow the shader planned in `textures/METHOD2.md`. The pose is the rest pose; movement comes in the fitted review.

## Verdict for each piece

| Piece | Verdict | Must fix | Optional |
|---|---|---|---|
| Helmet | Pass after fixes | Remove the dark ticks above the brow band. Tame the white glare on the dome (item 4) | Slightly darker paint under the brow band and around the side pivot |
| Hands | One fix, then pass | Glove leather is a flat dark shape with no sign of leather. Add broad light on the knuckles and thumb, creases at the finger joints and a palm seam | Make the painted finger plates a little lighter than the glove in shade, so they still read in storm light |
| Legs | Hold | Mail (item 1), navy (item 2), shins and knees (item 3), glare on the hip rows (item 4) | Vary the border brightness: worn at the lowest corners, quieter near the belt. Clean the dark ticks where shin and calf join |
| Boots | Pass after fixes | New mail at the ankle (item 1) | A little more dark where the plates overlap; a lighter worn edge on the sole at the toe |

## Must fix

1. **Mail reads as knitting.** The marks form slanted pairs in columns, like a wool sweater, and they are large. The sheet has small, even rings. Draw round links in offset rows at roughly half the present size, let them fade to a quiet dark tone away from the light, and keep a soft shadow under the plates. Settle this before the torso, because the sleeves and the arm opening depend on it.
2. **Navy is lost in game light.** It is navy in the paint, but turns charcoal in Landing light and brown in storm light. Navy is Steel's only accent color, so it has to survive. Use a clearly bluer navy, a little lighter, and check it in both lights. The belt and the cloth also look like one material: give the leather belt a soft sheen and worn edges, and leave the cloth matte with broad folds of light and dark.
3. **Shins and knees look plain.** From the front they are the flattest part of the set, a smooth gray tube below a plain shield. The sheet has a bright center ridge, darker side planes, and a shaped upper section on each shin. Paint those planes with broad value changes, with no added scratches.
4. **Glare goes pure white.** In Landing light, patches on the hip rows, the back of the helmet and the forearms lose all paint and even the plate borders. It covers about 2% of the figure from behind, all in the places the player sees most. The sun is counted twice: once as the game's light and again in the reflection. Removing it from the reflection cuts the white area by about a third (2.0% to 1.3%). Raise the lowest roughness on broad upward plates as well, until borders stay visible.

## Before live use

The game has no reflection for equipment today. Drawn that way, these files come out nearly black. The shared reflection, or a non-metal version of the material, must be in place before Steel enters the game.

## The three questions

- **Painted or automatic?** Mostly painted. Plates have their own gradients, marks differ from left to right, wear is restrained and there is no noise. The mail and the glove leather are the exceptions: they look like fills.
- **Do materials stay distinct in dark light?** Steel does. Mail does close up. Navy cloth, belt and glove leather merge into one dark brown mass, so no, not yet.
- **Is it sharp enough? Yes; do not double the maps.** At the closest zoom, a 1080-pixel-high screen shows about 3 pixels per cm of body and a 1440-pixel-high one about 4. The maps hold 3.4 to 3.9 on the body and about 6 on the helmet. The softness I see comes from the design of the paint. Only a 4K screen at closest zoom, or a close portrait view, would show the difference.

## The painter's own list

| Painter's point | My view |
|---|---|
| Body detail is below 5 px per cm | True, but it does not matter at game distance |
| Small dark ticks on the skull and the shin join | Agree. Must fix on the helmet, optional on the shin |
| Navy leans gray in Landing light | Agree, and it is worse than stated: it also turns brown in storm light. Must fix |
| Not seen moving, with the approved head, or in the live game | Agree. Left for the fitted review |

Not on the painter's list: the knitted look of the mail, the plain shins, the flat gloves and the white glare.

## Steel color

The approved material standard gives Steel as #929ca5. The painter's notes and recipe aim at #9aa5ae, which is slightly lighter and does not appear in the Steel entry. The difference is small, but it adds to the glare, so please correct the target. The cool hue is right.

The standard's navy, #2f3a4a, is itself quite gray. My advice is to paint bluer than that so the armor *looks* like it in game light. Changing the standard would be Collin's decision.

The hard light and dark split down the center of the back is the modeled ridge, not paint. It is acceptable, and I will look at it again in motion.
