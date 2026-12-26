# Steel benchmark: independent geometry review, round 1

26 December 2026. Reviewed build: commit efd7a9b, `../glb/steel_*`, both bodies, untextured. Advice only; Collin alone approves art.

**Verdict: pass with fixes. The feet need rebuilding. Do not start texturing until the must-fix items below are rechecked.**
In the terms of [CRITERIA.md](CRITERIA.md) this is Revise. The design is right and the construction can carry it, so the set does not need starting over.

Evidence: [steel_geometry_review.jpg](steel_geometry_review.jpg). Top and middle rows are close views in clay; the last middle picture is
the female feet worn alone on the bare body. The bottom row uses the placeholder colors, with the game camera third and fifth.
I judged my own renders first and read the modeler's notes and the motion results afterwards.

## What works, keep it
- From the front, back and game camera this is clearly Collin's Steel. It is far ahead of the overnight set.
- The large chevron steps in real depth on chest and back. The rear hips, tail plate and calves are designed, not left as bare base layer.
- The forearm plate with its elbow peak, the neck guard, and the long bordered navy panels follow the sheet.
- The same design reads on both bodies, and the woman's fit is not just the man's scaled.

## Must fix before texturing

**Head**
1. Crown, both bodies: it rises in a concave, onion-shaped cone. The sheet has a round dome with a short point on the ridge. Round the dome and keep the point small.
2. Face plate, both, front: one broad flat block. The sheet's narrows toward the chin, with angled cheek planes on either side of a strong ridge. Add those planes.

**Torso**
1. Shoulder cap, both, front and back: the inner end is cut off short of the collar. The man shows background through the gap, and both bodies show jagged corners there. Run the cap in to the collar plate and close it underneath. The raised inner peak must still show in the black outline.
2. Below the chevron, both, front: a plain barrel, worst on the man. The sheet has curved side panels that lead the eye in to a narrow waist. Model those panels as steps and take in the waist as far as the body allows.
3. Waist plate, both, crouch: it comes down through the belt and hides the buckle.

**Legs**
1. Hip rows two and three, both, front: they end in blunt tabs with their flat top edges exposed, so they look stuck on. Each row must start under the row above and sweep down from the edge of the navy panel, as on the sheet.
2. Third hip row, both, back: a small dark triangle shows in the plate, where something comes through or a face is wrong. Remove it.
3. Knee, both, front and three-quarter: a small faceted barrel, with open space between it and the shin. The sheet has a large pointed shield whose tip overlaps the shin top. Enlarge it, give it four clear planes and close the gap.
4. Knee, both, crouch: the plate rides up onto the thigh and leaves the front of the knee as bare mail. Move or reweight it so that it still covers the joint.
5. Buckle, both, front: the frame and prong read as a letter F. Make a plain, symmetrical frame with a centered prong.

**Hands**
1. Hand plate, both, side and front: a small slab on an otherwise plain glove, below the standard of the forearm. Widen it over the back of the hand, shape it to the knuckles and let it meet the wrist ring.

**Feet: rebuild behind the instep**
1. Heel and ankle, both, side and back: the foot plates stop short of the heel cup, leaving an open slot down the side and a hollow above the heel. Build one closed shoe with the plates laid over it.
2. Worn alone, both: skin shows in those openings, and the mail at the ankle ends in a torn, saw-toothed edge above and below the collar. Give it a clean finished edge.
3. Toe, both, front: hard flat facets and a cut-off tip. Round it, and carry the center ridge through the plates.

## Optional
- Head: a slightly deeper eye slot. It reads well with the dark placeholder color but weakly in clay.
- Torso: carry the center ridge more sharply through the upper chest. Thicken the outer points of the shoulder plates.
- Legs: a stronger calf curve, and the small flared wings the sheet has beside the shin top.
- Legs: bring the lower end of the tail plate closer to the body when standing. From the side it hangs off like a separate flap.
- All: remove faces that can never be seen, after the shape is final.

## Rear center plate: full length was right
Keep it. The tip sits where the sheet has it, and it is the strongest shape on the back. I found no leg through it standing or in my crouch.
In a crouch it hangs stiffly behind, which is acceptable for a rigid plate. My earlier doubt about shortening it is settled in favor of the modeler.

## The eleven judgments
| Judgment | Result | Reason |
|---|---|---|
| Silhouette fidelity | Revise | Recognizable from every side; crown, knee and shoulder gap are off |
| Proportions | Revise | Man's waist too straight, knees too small, crown too tall |
| Construction quality | Revise | Open heels, exposed hip row tops, gap at the shoulder |
| Material identity | Pass, shape only | Reads as formed plate over mail without color |
| Texture quality | Not judged | Not textured |
| Visual cohesion | Revise | Feet and hand plates are below the standard of the torso |
| Front-to-back consistency | Revise | Torso and hips pass; heels fail |
| Character art direction | Revise | Bold and grounded, but faceted knees and toes look harder than the character. Not yet seen with the approved hair |
| Animation compatibility | Not judged in full | Two poses of my own only. Final verdict comes with the fitted set |
| Gameplay readability | Provisional pass | Clear at 7.5 m on plain grey. Not tested at 20 m, on terrain or in a group |
| Technical performance | Provisional | Counts confirmed, speed evidence is provisional |

## Where I agree and disagree with the notes
- **Agree:** all counts in `../steel/GEOMETRY.md` that I measured on the man, the waist plate fault, the shoulder gap and the overhead shoulder flip. I also saw no plate visibly stretch.
- **Disagree on weight:** the shoulder gap is listed as a small known fault. It breaks the outline from the front, so it is a must-fix.
- **Disagree:** `BENCHMARK_TESTS.md` lists the knee cap in a crouch as good. In mine, with the knee bent 105 degrees, the front of the knee is uncovered. A test for skin and cutting cannot see that.
- **Missing from the notes:** the open heels, the torn mail edge, the exposed hip row tops, the crown shape and the small knees.
- **Not checked by me:** the side hip plates cutting the rear plate in motion, the chin against the collar, the sleeve through the chest in casting, beards, carry poses and speed. The hip cutting is reported in ordinary movements, so I will check it at the fitted review.

## Counts
Man 13,854 triangles and 13,769 GPU vertices; woman 13,834 triangles. One mesh and one material per piece, no texture coordinates yet.
About 30% of the triangles were hidden from all of my sample directions with the full set worn at rest (feet 46%, torso 34 to 36%).
That is an estimate from each triangle's center. Some of those faces appear in motion or when a piece is worn alone, so do not delete by this number.

## For the recheck
Send the new GLBs for both bodies. I will repeat the same views, both poses, and each piece alone.
