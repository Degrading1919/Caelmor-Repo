I saved the zip in the Caelmor/designs/items directory

# Caelmor Equipment Production — Art Direction Correction

I have reviewed the overnight equipment production alongside Sol and identified a significant discrepancy between our intended artistic direction and the armor models currently being produced.

Attached is Caelmor_Armor_Concepts.zip, containing 28 newly generated armor reference sheets based on our material family definitions and established character art direction.

These references are now the primary conceptual design targets for armor production.

## 1. Interpretation of Visual References

The attached images are concept art and should be treated as artistic direction, not exact production specifications.

They establish the intended level of craftsmanship, silhouette complexity, proportions, fantasy styling, material identity and cohesion between equipment pieces. They do not necessarily represent the exact geometry, texture treatment, shading, surface detail or final in-game appearance we want.

Do not blindly reproduce imperfections, inconsistencies, excessive detailing or lighting baked into the generated concept art. Exercise artistic judgment when translating these references into game-ready assets.

Before beginning revisions, independently research and visually examine the armor sets from RuneScape: Dragonwilds, including its melee, ranged and magic equipment, as well as the RuneScape 3 armor refresh.

Review actual in-game models, renders, character turnarounds and professional artist portfolios where available. Do not rely exclusively on promotional artwork or written descriptions.

Pay particular attention to:

- How relatively simple geometry achieves sophisticated silhouettes.
- How individual equipment pieces form a cohesive outfit.
- How materials remain distinguishable through surface treatment.
- How edges, bevels and highlights communicate construction.
- How leather, metal, cloth and mail complement one another.
- How equipment progression maintains recognizable visual relationships.
- How stylized textures retain depth without excessive surface noise.
- How equipment remains visually appealing at gameplay distances.
- How front, side and rear designs receive comparable artistic attention.

Use these games as external quality benchmarks while developing original Caelmor designs.

Our established green-tunic male and female character references remain the foundation of Caelmor's overall artistic style.

The reference hierarchy is:

1. Caelmor's established character art direction — overall artistic style.
2. Caelmor's material identity standard — material identity and construction rules.
3. Attached armor concepts — silhouette, design language and craftsmanship.
4. RuneScape: Dragonwilds and RS3 armor refresh — production quality, texture execution and visual cohesion.
5. Runtime benchmarks — technical optimization and scalability.

Where these references conflict, identify the discrepancy and make a reasoned artistic recommendation.

The objective is to achieve the quality and cohesion demonstrated by these references while ensuring the equipment feels unmistakably Caelmor.

## 2. Existing Work

Preserve all existing assets, tooling, rigging, animation work, benchmarks and production pipelines. The overnight work established a valuable technical foundation.

However, the existing armor models are not approved as final visual designs. Treat them as functional prototypes.

Reuse existing components where they meet the revised artistic standard. Rebuild components where their underlying construction prevents achieving the desired result.

Do not allow previous implementation decisions to unnecessarily constrain the revised designs.

## 3. Artistic Direction

Study all 28 reference sheets before beginning revisions. Pay particular attention to the relationship between individual pieces and the complete outfit.

The current armor suffers from several recurring problems:

- Excessively primitive geometric construction.
- Repetitive horizontal bands and cylindrical components.
- Helmets lacking distinctive fantasy silhouettes.
- Insufficient integration between adjoining armor pieces.
- Exposed areas that make equipment appear unfinished.
- Flat material coloration and insufficient surface definition.
- Decorative motifs applied superficially instead of influencing construction.
- Inadequate rear armor design.
- An overall appearance that occasionally resembles robotic or toy armor.

The new references demonstrate the intended standard of craftsmanship, proportion, material identity and grounded fantasy styling.

Every equipment set should feel deliberately designed by a craftsman belonging to its respective culture, region or material tradition.

Ordinary materials should demonstrate competent craftsmanship. Their position in the progression ladder does not justify poor visual quality.

Higher-tier materials should express increasing sophistication, rarity and identity without relying exclusively on additional ornamentation, oversized geometry or magical effects.

## 4. Modeling Requirements

Rework the armor to capture the strongest characteristics of the references as faithfully as reasonably possible within our runtime constraints.

### Plate Armor

Prioritize:

- Distinctive helmet construction and recognizable silhouettes.
- Purposefully designed visors, brows, cheek protection and neck coverage.
- Sculpted breastplates with intentional contours and fitted waists.
- Properly constructed backplates.
- Layered, articulated pauldrons.
- Integrated upper-arm and elbow protection.
- Properly constructed faulds, tassets and rear hip protection.
- Anatomically appropriate thigh and knee protection.
- Fitted greaves and articulated armored footwear.
- Integrated gauntlets and wrist protection.
- Believable underlying mail, padding, leather and fastening systems.

### Ranged Armor

Prioritize:

- Flexible construction appropriate for archery and mobility.
- Distinctive hide, scale, fur and leather silhouettes.
- Layered protective panels.
- Purposeful shoulder protection.
- Functional belts, closures, stitching and bindings.
- Integrated bracers, gloves and boots.
- Material-specific construction reflecting the originating creature.

Avoid producing ranged armor that simply resembles recolored plate armor.

### Mage Equipment

Prioritize:

- Believable fabric weight and draping.
- Layered robes, mantles, wraps and hoods.
- Distinctive collars, sleeves and hem construction.
- Intentional folds and garment silhouettes.
- Regional tailoring and material-specific construction.
- Practical footwear and hand coverings.
- Sufficient visual differentiation between magical traditions.

Avoid rigid cylindrical robes, excessively symmetrical folds and generic fantasy wizard costumes.

### Universal Requirements

- Consistent construction across front, sides and back.
- Material-specific shapes carried throughout the entire set.
- Equivalent craftsmanship and protection on both character models.
- Appropriate proportions relative to the established character bodies.
- Believable attachment and fastening methods.
- Intentional negative space and articulation.
- Compatibility with modular equipment combinations.
- Consistent visual quality when individual pieces are equipped separately.

Maintain existing modular equipment functionality, shared animations and compatibility with the existing skeletons.

Where the generated references contain inconsistencies between views, resolve them using logical construction and the material identity standard.

Do not force every material family to inherit identical underlying geometry simply because it is easier to generate procedurally. Reuse construction methods and tooling where appropriate while preserving individually authored designs.

## 5. Triangle Budgets and Optimization

The existing triangle budgets are provisional.

Do not sacrifice recognizable silhouettes, construction quality or essential geometry simply to remain within previous targets.

Allocate geometry intelligently.

- Prioritize silhouettes and visible structural transitions.
- Use geometry where it meaningfully contributes to depth.
- Use textures for details that do not meaningfully affect the silhouette.
- Remove permanently concealed geometry where appropriate.
- Avoid excessive subdivision and unnecessary supporting geometry.
- Preserve modularity and animation requirements.
- Evaluate GPU vertices, materials, draw calls and skinning costs alongside triangle counts.

Where additional geometry is justified, document the increase and benchmark its actual performance impact before establishing revised budgets.

Do not assume triangle count is the primary performance bottleneck without supporting measurements.

Where practical, conduct performance testing under controlled conditions with minimal competing CPU and GPU workloads. Record background utilization and identify potentially contaminated benchmark results.

Consider appropriate distance-based LOD strategies if they allow higher-quality nearby equipment without compromising crowded scenes.

## 6. Texturing and Material Execution

The attached concepts provide general material direction. RuneScape: Dragonwilds should be studied as a benchmark for translating that direction into high-quality, stylized, game-ready textures.

The final texture standard remains subject to my approval.

We are pursuing a cohesive stylized medieval fantasy appearance that complements our established green-tunic character references.

Investigate how to achieve:

- Controlled metallic reflections.
- Broad, intentional surface gradients.
- Subtle surface variation.
- Deliberate edge highlights.
- Recess shading and contact shadows.
- Material-specific roughness.
- Leather grain, creasing and restrained wear.
- Fabric weight, weave and folds.
- Believable scale and hide surfaces.
- Distinct material separation.
- Restrained hand-painted stylization.
- Consistent texture density across equipment.

Avoid:

- Uniform flat colors.
- Excessive procedural noise.
- Photorealistic grunge.
- Exaggerated cartoon highlights.
- Plastic-looking metallic surfaces.
- Excessive edge wear.
- Random scratches applied uniformly.
- Excessive ambient occlusion.
- Strong directional lighting permanently baked into textures.
- Dependence on studio lighting to disguise insufficient texture quality.

A material should remain recognizable under different lighting conditions and at multiple viewing distances.

The texture pipeline should support reusable material foundations while allowing individual assets to receive deliberate artistic attention.

Do not rely on automatic procedural material assignment as the entirety of the texturing process.

Continue using the previously authorized local texturing approaches. No paid generation, external AI generation services or previously restricted Approach 3 without my supervision.

## 7. Production Sequence

Temporarily pause mass production of additional armor models using the existing design approach.

Begin with three benchmark sets.

1. Steel — conventional plate construction.
2. Stillwater Serpent — organic ranged armor construction.
3. Echohewn Mantle — layered mage clothing construction.

These three sets should establish the revised production methodology for their respective equipment categories.

For each benchmark:

1. Review the supplied concept and relevant external references.
2. Identify the essential design characteristics.
3. Compare those characteristics against the existing model.
4. Determine which components can be retained, modified or require rebuilding.
5. Complete the revised geometry.
6. Review the untextured geometry independently.
7. Complete UVs and material preparation.
8. Apply the revised texture methodology.
9. Fit and test both character bodies.
10. Conduct animation and modular equipment testing.
11. Perform independent artistic and technical review.
12. Address identified deficiencies before presenting the results.

Assign the appropriate threads to research, modeling, texturing, character fitting and independent visual review.

Continue unrelated production work where dependencies permit.

## 8. Animation and Equipment Compatibility

Retain the existing character asset testing pipeline.

Test the revised equipment against all applicable existing animations and stress poses, including:

- Idle.
- Walking.
- Running.
- One-handed combat.
- Two-handed combat.
- Ranged combat.
- Magic casting.
- Weapon handling.
- Overhead movements.
- Crouching.
- Gathering and tool usage.
- Hit reactions and death animations.

Pay particular attention to:

- Shoulder and neck intersections.
- Armpit deformation.
- Elbow and knee articulation.
- Waist and groin deformation.
- Rear hip coverage.
- Robe and mantle clipping.
- Hair and helmet compatibility.
- Gloves and weapon grips.
- Boots and leg armor intersections.
- Mixed equipment combinations.

Rigid armor should retain its structural integrity during movement wherever practical. Avoid visibly stretching metal plates like fabric.

Document unresolved issues and distinguish between geometry, weighting, animation and attachment problems.

## 9. Visual Quality Assurance

For each benchmark set, produce a comprehensive comparison sheet containing:

- Supplied concept reference.
- Current overnight model.
- Revised untextured model.
- Revised textured model.
- Front, side, three-quarter and rear views.
- Male and female variants.
- Wireframe.
- Individual equipment pieces.
- Representative animation poses.
- Actual gameplay camera presentation.
- Inventory or equipment inspection presentation.
- Triangle count, GPU vertices, materials and performance impact.

Use equivalent camera positions, lighting and presentation conditions where comparisons are intended to demonstrate improvement.

Include neutral lighting and representative gameplay lighting.

Evaluate the following independently:

- Silhouette fidelity.
- Proportions.
- Construction quality.
- Material identity.
- Texture quality.
- Visual cohesion.
- Front-to-back consistency.
- Alignment with established character art direction.
- Animation compatibility.
- Gameplay readability.
- Technical performance.

A high silhouette-match percentage alone does not constitute visual approval.

Use an independent reviewing thread to identify discrepancies between the reference and finished model.

The reviewing thread should be explicitly instructed to challenge poor artistic decisions, identify shortcuts and flag areas where technical convenience has compromised visual quality.

The modeling and texturing threads should address those discrepancies before presenting their results.

Do not allow a thread to serve as the sole reviewer of its own work.

## 10. Broader Equipment Implications

The attached references should also inform future weapon, tool, shield, hair and accessory production so that all equipment appears to belong to the same world.

Review whether the existing weapon and equipment pipelines can achieve the revised artistic standard.

Identify any systemic limitations involving geometry generation, material construction, UV preparation, texture painting, shading or rendering.

Do not begin a wholesale rebuild of the existing weapon library at this stage. Document deficiencies and proposed corrections for subsequent review.

Preserve existing successful designs and technical work wherever possible.

## 11. Approval Checkpoint

Complete the three benchmark sets and present them for my review before propagating the revised approach across the remaining armor families.

Provide a consolidated report covering:

- External reference research and findings.
- Changes made to the production methodology.
- Before-and-after visual comparisons.
- Modeling and texturing improvements.
- Remaining artistic deficiencies.
- Technical limitations.
- Performance measurements.
- Recommended triangle and texture budgets.
- Estimated effort to revise the remaining armor sets.
- Recommendations for the broader equipment library.
- Decisions requiring my input.

Do not interpret completion of the benchmark models as automatic artistic approval.

Do not change established material lore, equipment progression, gameplay statistics or economic relationships as part of this correction.

Do not integrate replacement assets into the live game until approved.

Preserve all existing originals and maintain the established isolated development workflow.

Our objective is a cohesive, recognizable and professionally crafted Caelmor equipment library that players genuinely look forward to progressing through.

Production speed remains valuable, but visual quality takes precedence over asset quantity.

Coordinate the work accordingly.
