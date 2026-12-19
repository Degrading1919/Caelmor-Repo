# Case study · Caelmor · A valid building can block its own entrance

- **Date** — 2026-12-19
- **Project and artifact** — Degrading1919/Caelmor-Repo, [asset production audit](Caelmor_Asset_Production_Pipeline_Audit.md) and [paired opening evidence](Caelmor_Asset_Audit_Collision.jpg). Source [aba8515](https://github.com/Degrading1919/Caelmor-Repo/tree/aba8515b3ddc81b1534f2e0fdca39369e03cf328).
- **Model and effort** — Codex, GPT-6 family as identified in the session. Exact variant, effort and service tier unknown. One bounded Systems Engineer subagent for the Unity import and performance investigation. No controlled model comparison.
- **Categories** — technical art, procedural geometry, pipeline review, 3D validation, game performance, agent orchestration.
- **Evidence** — Level B per [methodology](https://github.com/Degrading1919/lessons-learned/blob/e4f4044d3071924c1c0f38db9ae4e536d71af8f6/METHODOLOGY.md). Verified artifacts and execution, awaiting direct owner response and downstream use.

## Objective and prompt pattern

The Director asked for an independent decision on how a solo creator could produce a convincing RPG world with existing investments. Broad authority to test actual assets, research alternatives and run isolated experiments. Explicit protection for production sources, user work, canon, schemas, milestones and external publication. Required evidence across artistic, technical and operational outcomes. Limited delegation by distinct workstream. No prompt revisions or acceptance feedback during this run.

## Starting context

One designated Windows checkout, main synchronized before work. Existing untracked Landing and material sources plus a modified paint master. Blender 5.3.0 local profile had architecture 0.22 while Git supplied 0.23. Python 3.13, GitHub connector and CLI, Material Maker 1.8 with offline MaterialPilot, Unity 6000.5.5f1, older standalone players and project-specific tests. Links, hashes and exact scopes are in the [verification record](Caelmor_Asset_Production_Pipeline_Audit.md#verification-record).

Baseline reading at lessons-learned [e4f4044](https://github.com/Degrading1919/lessons-learned/tree/e4f4044d3071924c1c0f38db9ae4e536d71af8f6) included the November architecture and Brookoak cases, procedural asset and construction-first PBR notes, [12 December Astra release baseline](https://github.com/Degrading1919/lessons-learned/blob/e4f4044d3071924c1c0f38db9ae4e536d71af8f6/research/models/2026-12-12-gpt-6-3-astra-release-baseline.md) and [19 December field guide](https://github.com/Degrading1919/lessons-learned/blob/e4f4044d3071924c1c0f38db9ae4e536d71af8f6/research/models/2026-12-19-gpt-6-3-astra-first-week-field-guide.md). The model research was a prior about task shape and review discipline. It cannot identify the executing variant or supply missing usage data.

## Output and verification

1. Installed both tracked Blender extensions in isolated preferences, ran operator tests, generated 80 default combinations plus 27 variation/replay runs and 20 controlled household trials. Only two of nine three-seed comparisons changed the measured massing. Render and occupancy tests answered different questions.
2. Compared original visual and collision exports of two buildings through 18 matched rays. Every visual ray cleared the open approach and every collision ray hit a wall. The source validator had passed. A separate apparent glazing failure reversed when moving the glass probe off the iron crossbar. Five historical gatehouse hashes still differed.
3. Examined the Director's local models. A four-guide bearing produced a 1,240-triangle roof where direct inference failed. The joined shed reopened in Blender but failed the project importer entry check. A local-only kit dependency made one green suite nonportable.
4. Exported the original graph in native Material Maker. New default output failed the registered albedo guard. Repeated a reduced-detail 512 px geometry bake, matched four channels and compared common-light renders. The geometry study informs physical plausibility. Final art remains the Director's decision.
5. Regenerated terrain, compared numeric arrays, verified four terrain meshes and ran the existing inspector smoke. Projection revealed a conditional conflict between the proposed arrival and the technical scene's fog.
6. Source-check compilation passed against an existing DLL. Two isolated Editor launches stopped at licensing. The Unity probe ran older players. At 1080p the settlement's full vs merged visible foliage cases had identical captured JPEGs and medians of 26.09 vs 13.30 ms. Distant LOD alone returned 26.81 ms. [Measured cases](Caelmor_Asset_Audit_Unity.csv). Hardware, images, sampling and limits appear in the audit.

The 21-case Blender roof-clearance suite passed in 1,249.974 s. A separate glass-versus-timber regression failed all four fixtures in 182.911 s. A current-generation retest found intentional sash contact in two building types and empty timber comparison groups in two. Test the ownership and depth of contact before treating a triangle-intersection count as a construction defect.

## Failures, corrections and human signal

The first scratch copy of the baker could not resolve its repository-relative course source. Matching depth fixed it. Native Material Maker needed absolute input and output paths here. Two Blender-dependent tests were initially invoked from ordinary Python and required the Blender interpreter. The staging failure isolated to an existing working paint edit, with both HEAD-only cases passing. No user file was restored or changed. A previous case's preference for a modeled shingle bake is historical evidence only. No direct human reaction to this audit or changed production workflow is known.

## Supported lesson

At a semantic boundary, test the same thing in both representations. A structural opening, a visual void, a traversable collider and a valid host destination are four different claims. Use one route to connect them. When interpreting a failure, check where the instrument samples before changing geometry. When interpreting an optimization, compare the same image and view before choosing a cost lever.

## Limits and consequence

This case supports a verification strategy. It establishes neither a preferred model nor solved world production. No new Unity player, fresh Editor import, finished Landing, player recognition study, measured artist time savings or owner acceptance. Token usage, quota, billed cost, active labor and exact reasoning configuration unknown. Prepared for transfer using the [existing template](https://github.com/Degrading1919/lessons-learned/blob/e4f4044d3071924c1c0f38db9ae4e536d71af8f6/templates/CASE_STUDY_TEMPLATE.md). No external dataset or repository was changed.

## Dataset tags

```yaml
task_types: [technical-art, procedural-assets, workflow-audit, runtime-validation]
model_family: GPT-6
model_label: null
effort: null
tooling: [Codex, GitHub, Python, Blender, Material-Maker, MaterialPilot, Unity]
artifact_type: audit-with-matched-evidence
verification: [source, native-operators, geometry, render, bake, export, player-rerun]
human_signal: null
outcome: audit-delivered-editor-import-unverified
evidence_level: B
```
