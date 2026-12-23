# Critic 3: Brookhollow and Greyharrow against the Whisperflow Landing bar

Frames reviewed: Landing before/after; BH r0, r4, r5 sheets plus r5 g_shelter, g_margin, g_slip, street, r4 g_quay and plan3; GH r0, r4, r4late sheets plus r4 g_jam, g_square, g_quay, g_gate, g_holder and ghaerial.

**Scores:** Brookhollow plates 6.0, gameplay camera 5.5. Greyharrow plates 5.5, gameplay camera 4.5. Landing is about 8.

## Brookhollow (plates 6.0 / camera 5.5)

**What is now good**
- The shelter is the best frame in either town. The chalk ladder (SPRING / WINTER / THAW / TONIGHT) is legible from the gameplay camera, and the open barn doors, cauldron, bowls, bunting and queue tell the Flood Kitchen story.
- The black crush is gone. The cobbles in the lit streets carry warm and cool values, and the street frame (lanterns, braziers, awnings, produce) has real depth.
- The crowd is no longer cloned: costumes, hats and silhouettes now vary.

**Atmosphere**
- It is distinct, a storm-dusk with lamps lit early, and nothing else in the region looks like it.
- It is not yet natural. The hard-edged sun shadows contradict the low storm cloud.

**Authored or procedural**
- It is about halfway authored. plan3 still shows two parallel building rows along one lane and a third row across the water, so the grid is softened by rotation rather than replaced.

**Defects, by impact**
1. **Hard sun shadows under storm cloud.** g_slip has a crisp right-angled building shadow across the square, and g_shelter has long pole shadows.
   - Correction: for Brookhollow's atmosphere, cut directional intensity to about 25%, raise hemisphere fill, and set shadow radius and blur high (or disable directional shadows). Let lamp pools carry the contrast.
2. **The lamp reflections are blown-out spotlight cones** (r4 g_quay, bhlamb). They read as stage beams lying on the water.
   - Correction: replace them with thin vertical streaks broken by the wave normal. Clamp the reflection additive to about 0.35, and fade it with distance from the lamp foot.
3. **The flooded margin is a dead, matte slab** (g_margin). A floating flat rectangle (the plank), and a cart sitting on the water with no wake, ripple or submerged wheel.
   - Correction: sink the cart axle-deep with a foam ring. Add floating debris clusters (straw, a basket, barrel staves) caught against fences. Add a wet-darkened band 30 to 60 cm up every wall that meets the water.
4. **The streets are dry on a flood night.** The cobbles are uniform, clean and evenly tiled at a large scale.
   - Correction: add puddle decals and a roughness drop (wet sheen) in low spots, mud and silt fans where lanes slope to the water, and sandbag lines at thresholds. Halve the cobble texel size in the main lanes.
5. **The layout is still banded, and there is no hero silhouette** (bhaerial, plan3).
   - Correction: break the north row with one alley kinked at 20 to 30 degrees and one building set forward into the lane. Give the grain warehouse a taller hoist gable or loft lantern so it reads from the aerial and the approach.

**Gameplay camera**
- Values are now readable in the streets.
- g_slip and g_margin frames are 60% empty floor or water. Pull the camera target 1.5 m toward points of interest in open plazas, or add incident there.

## Greyharrow (plates 5.5 / camera 4.5)

**What is now good**
- The gatehouse-on-bridge plate (`gate`) is strong.
- Crenellated stone revetments now line the river face.
- The stone-plinth timber houses differ in material from Brookhollow, and the square has three striped stalls and a well.
- Daylight is cooler and clearer than r0.
- The leaning-tree "fell line" dashes (g_leaner) are a readable telegraph.

**Atmosphere**
- The colour is distinct from Brookhollow.
- It is not yet "clear cool plateau". The aerial and the distance are a flat grey-green haze, and the grass is olive-yellow.

**Authored or procedural**
- It reads as procedural. ghaerial shows about 25 near-identical steep gable-front houses scattered at random angles in a ring around an empty cobble disc.

**Defects, by impact**
1. **It is not a plateau, and not fortified as a whole** (ghaerial). The ground is flat, the palisade runs on two sides and stops, and houses sit outside it.
   - Correction: raise the town pad 4 to 6 m above the river terrace, with a visible scarp or retaining face on the river and approach sides.
   - Close the circuit: palisade or stone curtain fully enclosing it, tied into the gate and tower. Pull the outlying houses inside it, or turn them into a deliberate extramural strip along the approach road.
2. **The foam reads as white paper or ice floes** (g_quay, ghbank, g_holder). Flat white polygons float on the water.
   - Correction: replace the foam quads with a shader foam mask (soft noise, alpha 0.3 to 0.5) that is limited to contact edges: pilings, the jam and the bank toe. Delete the free-floating sheets.
3. **The square is still dead** (g_square). About 70% of the frame is bare cobble cut by a hard gable shadow, and the stalls are pushed to the far edge.
   - Correction: shrink the paved disc by about 30%, or plant a market cross, trough or cart rank and two stalls in the middle third. Add worn-path tone variation along the desire lines from the gate to the well to the stalls.
4. **The bank objects are still ambiguous.**
   - The grey cloth screens on poles (g_holder) read as laundry or sails.
   - The jam (g_jam) reads as a spiky hedgehog of radial sticks.
   - r4late removes the jam entirely, which leaves the stage blank.
   - Corrections:
     - Make the jam a tangle of 4 to 6 long logs with root plates, piled against a snag, with foam on its upstream face, and lose the radial spikes.
     - Make the screens painted measuring boards or survey stakes with bands.
     - After clearing, leave cut log ends and a sawdust patch.
5. **The houses are one generic module, and windows glow in daylight** (g_gate, ghaerial).
   - Correction: build three or four types with an articulated roofline: jettied merchant, low stone store, long hall, gatekeeper's house. Vary the ridge height by 2 m or more.
   - Set daytime windows to dark glass with only the occasional hearth glow.

**Gameplay camera**
- g_jam: the bank crest fills 60% of the frame.
- g_gate: the camera is clipped against a wall and frames grass.
- The `bank` plate is pure white sky in both r0 and r4, so it is a broken shot.
- Corrections:
  - Grade the bank so its crest sits below the camera's line to the water.
  - Add camera-occluder fading for walls within 2 m.
  - Re-aim or remove the `bank` shot.

## Cross-location fixes (highest leverage)

1. **A shared water and foam module.** It should cover contact-only shader foam, clamped and distance-faded light streaks, wet bands where walls meet water, and floating debris prefabs. This fixes the worst defect in both towns and protects the Landing.
2. **A per-location sky and shadow profile in kit/lights.js.** Brookhollow gets soft, low-key shadows. Greyharrow gets crisp light with a blue sky gradient and clearer distance, plus a rule that windows are dark glass by day. Enforce the profile through the plate pipeline.
3. **A building-type library with authored placement.** Replace the single gable module with three to five types per town. Place them through hand-authored lot lists (hero buildings first, then infill), not scatter. Add a camera-composition check so no gameplay plate is more than 50% empty ground or water, or occluded.
