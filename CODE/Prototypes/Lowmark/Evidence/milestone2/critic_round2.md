# Critic 4: Brookhollow and Greyharrow against the Whisperflow Landing bar

**Frames reviewed**
- Landing before/after.
- Brookhollow: the r5, r9 and r10 sheets; the r9 frames g_shelter, g_market, g_margin, g_slip and g_wall; plan4.
- Greyharrow: the r4, r8 and r9 sheets; the r9 frames ghaerial, ghscarp, g_jam, g_jam_late, g_square, g_gate, g_holder, g_quay and ghnorth.

**Scores:** Brookhollow plates 6.0, gameplay camera 5.5. Greyharrow plates 6.0, gameplay camera 5.0. Landing is about 8.

## Brookhollow (plates 6.0 / camera 5.5)

**Fixed since critic 3**
- Shadows are now soft under the storm sky (g_shelter, g_market).
- The margin cart now sits axle-deep with a contact ring, and debris and fences catch in the water.
- In r10 the lamp reflections are thinner than the r4 cones.

**Not fixed**
- The streets are still dry.
- The layout is still banded. plan4 shows a north row, a lane double-row and a south grid in the water.
- There is still no hero silhouette in bhaerial.

**What is genuinely good**
- The shelter and Flood Kitchen frame is still the best in either town. The chalk ladder ending at TONIGHT, the cauldron, the bowls, the queue and the varied costumes all read from the gameplay camera.
- The flooded lanes with rope lines and lamp posts standing in the water (r10 lanes, g_lane) are a distinctive, authored idea.
- The warm-window-against-cold-water palette is coherent.

**Atmosphere**
- It is distinct and now mostly natural.
- It is let down by orange discs under every NPC (g_market, g_shelter). They read as UI selection rings, not lamplight.

**Authored or procedural**
- Vignettes are authored. Urban form is procedural.

**Defects, by impact**
1. **The flood edge and embankment are crude** (g_wall). The coping is a row of flat untextured grey boxes, the lawn behind it is a featureless olive plane, and the barrel and fence panels are dropped on it.
   - Correction: apply the masonry and coping material with per-block tint jitter and a wet-dark lower band.
   - Turn the grass behind into a trodden mud and silt bank with sandbag lines.
   - Add a second step or mooring rings to the wall face.
2. **Plazas are 50 to 65% empty cobble** (g_market, g_slip). The cobble is uniform, clean and over-scaled.
   - Correction: halve the cobble texel size.
   - Add puddle decals with a roughness drop, and mud and silt fans toward the water.
   - Move the queue or tables 3 to 4 m into the open space, and add a drying line and salvaged furniture piles in the middle third.
3. **The lamp reflections are still rigid straight beams** (r10 g_quay, bhlamb). They run from the lamp to the frame edge.
   - Correction: break them with the wave normal and cap their length at about 4 m.
   - Fade them by distance and clamp the intensity to about 0.3.
4. **Blob discs under the NPCs.**
   - Correction: remove the per-NPC orange discs. Use one shared contact-shadow blob, with no emissive tint. Let real lamp pools exist only at the lamp feet.
5. **The block layout is banded and has no landmark** (plan4, bhaerial).
   - Correction: kink one north-row alley 20 to 30 degrees, and push two buildings into the lane line.
   - Give the grain warehouse a hoist gable and loft lantern taller than its neighbours by at least 3 m.
   - Break the regular south grid into an irregular, half-drowned cluster.

**Gameplay camera**
- Readable, but too much frame goes to empty ground or water.

## Greyharrow (plates 6.0 / camera 5.0)

**Fixed since critic 3**
- **The plateau now exists.** ghscarp shows the scarp, the stone curtain, the stair and the gatehouse arch.
- Windows are dark by day.
- The house kit now varies: dormers, jetties, the long hall and the tower.
- The jam is now a pile of long logs with root plates.
- After clearing (g_jam_late) the stage keeps cut logs and chips.
- The paper ice-floe foam is mostly gone from the quay.

**What is genuinely good**
- ghscarp is the strongest Greyharrow plate yet. It reads as a fortified river town.
- g_quay has a clear crane, landing stage, boats and boom, and it reads well at gameplay distance.

**Atmosphere**
- The light is crisper than in Brookhollow.
- It is still not "clear cool". The sky is white-grey, the aerial is a flat green-grey haze, and the grass is olive-yellow everywhere.

**Authored or procedural**
- The river face is authored. The interior (ghaerial) is still about 25 houses at random yaw scattered around a cobble disc, with large empty lawn inside the palisade.

**Defects, by impact**
1. **The interior plan is a scatter.**
   - Correction: set the houses on two or three named streets running from the gate to the square to the north gate. Use street-parallel frontages, with back plots and gardens behind.
   - Fill the empty enclosed lawn with yards, a tithe barn or a kitchen garden.
   - Pull the palisade in to fit the built area.
2. **The square is still about 70% bare cobble with one giant shadow** (g_square), and ghnorth is about 60% bare dirt.
   - Correction: shrink the paved area by about 30% and pull the stalls into the middle third.
   - Add a market cross or trough, and desire-line wear from the gate to the well.
   - Edge the dirt road with verges, a fence and props.
3. **The leaning tree and the quest-object staging do not read** (g_holder).
   - The trunk is vertical, so nothing "leans".
   - The rowboat sits on grass, and the woodpile wears a flat slab roof.
   - Correction: tilt the trunk 12 to 18 degrees toward the water, and show exposed roots and a crack on the bank side.
   - Seat the boat in the water at the landing stage.
   - Give the woodpile a proper lean-to roof.
4. **The jam still floats over the bank** (g_jam).
   - The logs lie on grass as well as water.
   - The foam is a camouflage-pattern white mask under the pile.
   - The cubic root plates bristle with stick spikes.
   - Correction: sink the logs a third of their diameter into the water and wedge them against one snag.
   - Use soft foam only on the upstream face.
   - Model the root plates as flattened discs, not cubes and spikes.
5. **The sky and the grade are flat.**
   - Correction: use a blue zenith-to-horizon gradient, and cut the haze density by about 40% for this location.
   - Shift the grass toward a cooler green, with dry patches only on the scarp.
   - Add cloud shadows for scale.

**Gameplay camera**
- g_gate is still crammed against walls at a skewed angle. The frame shows ground and wall faces, with no destination.
- g_jam and g_holder frame a single object at very close range.
- Correction: add occluder fading within 2 m of the camera, and author plate targets 4 to 6 m beyond the objective so the destination shows.

## Reaching 7 and 8

**To 7: three focused passes per town**
1. A ground and surface pass: texel scale, wetness and mud for Brookhollow, and wear and verge breakup for Greyharrow.
2. A layout pass that re-lots the houses onto authored streets. Use a landmark per town: the Brookhollow warehouse gable and the Greyharrow tower and hall.
3. A camera-composition pass that keeps empty ground under 50% of each gameplay plate, with occluder fade.

**To 8: two further passes**
1. Bespoke hero assets and set dressing at the density of the Landing: smoke, laundry, signage and lived-in clutter in clusters, not singletons.
2. A sky, grade and vegetation pass: tree massing that frames views, as the Landing does, and per-location atmospheric depth.
3. Then an independent re-critique.

## Highest-leverage cross-location fixes

1. **Lot-based placement in the location framework.** Use street splines with frontage lots and hero-first ordering in place of scatter and yaw jitter. This fixes the read as procedural in both towns.
2. **A shared ground-surface module.** It should cover cobble texel scale, decal sets (puddles, silt, wear paths) and roughness and wetness driven by the location profile. This removes the empty-floor problem in every plate.
3. **A water-contact module and a plate-composition check.** The module covers contact-only soft foam, wet bands, sunk props and broken reflections. The check runs in present.mjs and fails any gameplay plate that is more than 50% empty ground or water, or that has an occluder within 2 m.
