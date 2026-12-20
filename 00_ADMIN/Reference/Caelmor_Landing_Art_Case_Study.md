# Case study · Caelmor · Does a second authoring environment buy better assets?

19 December 2026 · Codex · Evidence level B pending Creative Director review

[Decision and images](Caelmor_Landing_Art_Trial.md) · [Reproduce](../../CODE/Prototypes/LandingArt/README.md) · [Trial output](../../CODE/Prototypes/LandingArt/Trials.txt) · [Starting revision](https://github.com/Degrading1919/Caelmor-Repo/tree/b7411e03fc7fb7fa96bbe70ea06baa228dbae900)

## Brief and prior evidence

The Director asked for two finished versions of one outstanding Landing building, an equivalent revision, then a smaller repeat if feasible. Preserve existing work and licensing limits. The [previous art case](Caelmor_Asset_Audit_Case_Study.md) showed the gap between valid geometry and a useful building. The [engine case](Caelmor_Engine_Case_Study.md) showed how quickly a browser could expose an editable assembly. Neither established accepted art per hour. I chose the area D crew shelter and separate cold hearth to test shelter, occupation and access in one place.

## Execution

Codex in a local Windows PowerShell checkout. No reliable detailed serving revision, reasoning configuration, per-stage token accounting or comparative model telemetry was available. No claim about Astra or any other model's relative effectiveness. AMD Ryzen 9 270 with Radeon 780M, Blender 5.3.0 build 02f0899d78e3, Node 24.19.0, Edge 159.0.4402.72, Unity Editor 6000.5.5f1. Python and Pillow for labeling, Blender NumPy for maps, Cycles for matched visual inspection, Three and Playwright for local WebGL verification.

One agent applied the same brief and finishing code to Blender Python first and a separately programmed Three scene second. The Director supplied the assignment and source assets. No intervening manual art correction. The run resumed after an interruption. Local records span first map work near 16:17 and an earlier export check at 16:31, then resumed work around 20:00 through the license retry at 20:08 and subsequent documentation, Eastern time. Do not count the intervening gap as production effort. No complete labor timer or all-attempt log. Timed stages used three matched rounds with the middle order reversed. No post hoc removal of slower samples.

## Result and corrections

* Both GLB pairs read as a crew shelter. The roof step and dyed sail survive the wide view. The broken oar is hard to identify and the grain shed communicates its use faster. B gave a better folded cover and smoother approach. A used about 9.7% fewer building triangles relative to B. The smaller B hearth was cheaper than A, reversing the order. [Close views](../../CODE/Prototypes/LandingArt/Views/Work.jpg).
* Check the shipped file. Early previews concealed lost tint multipliers and image substitution. Corrected the packaging, selected bevels, tangent export and metric map sizes. A second renderer read both sets of embedded maps. Shared image hashes still produced separate runtime handles.
* Check the adjacent destination. The opening passed while a 5 mm collider joint disconnected the workbench in a sampled flood. Reproduced on A, corrected the common apron, tested both builds. This is a grid result. No equivalent Unity player defect has been established.
* An edit limited to six access objects plus a translated hoist preserved 88 and 93 unrelated objects on all three replays. The edit was deliberately scoped to existing groups. A surprise request cutting through joined frame geometry would be a stronger challenge. [Before and after](../../CODE/Prototypes/LandingArt/Views/Revision.jpg).
* Median run totals for source, prop and edit were 6.153 and 6.904 seconds. Both browser medians were 6.1 ms per paced frame. This does not measure human correction time or GPU headroom. Unity failed at entitlement before any import. The licensing failure is not evidence against either asset.

## Decision and transfer

Keep Blender as the editable authority for this class of work. Use an independent browser to inspect either export. Give Three a specific task when it adds a useful manipulation. Reverse order next time, give an artist a blind approach view, ask what happened here and where they would walk. Time through accepted import and actual traversal. A second permanent toolchain would need to lower that total cost on more than one site. Director acceptance, production promotion and any change of runtime remain separate decisions.

## Source custody

All new art and scripts are Caelmor experimental work. The map inputs enumerated by [surfaces.py](../../CODE/Prototypes/LandingArt/surfaces.py) are tracked project materials under `MEDIA/Materials/procedurally_generated` and `MEDIA/Materials/masters/hemp_plain_canvas.png` at the starting revision. Regional context uses `MEDIA/Maps/Lowmark_Terrain/Local_Refinement/composite_regional_height.npy`. No new external art was imported. Reuse inside this project retains its existing rights and review constraints.

Local Director references from `MEDIA/Maps/Lowmark_Blockout` remain in place. SHA-256 for `covered_grain_holding_shed_joined.blend` was `b46af3b873d872131cdf6afd1a6fad2703a6d3df16251d80fd6e644856654c11` and `carters_rest_hut.blend` was `1d7ab8a7400b8c7d35e8934cc1f031614941e1356fbede63091a662bcddbe681`. The same folder's `Whisperflow_Landing_Proposed_Blockout_Coordinates.csv` supplied proposed D. The plates contain diagnostic renders. The original models were never changed or bundled.

The [dependency lock](../../CODE/Prototypes/LandingArt/package-lock.json) records registry sources and integrity hashes. Three 0.187.0 is MIT, Playwright Core 1.66.1 and glTF Validator 2.0.0-dev.3.10 are Apache-2.0. Dependencies and installed editors are not redistributed. This record is stored with the Caelmor work for review, without writing to the separate lessons repository.
