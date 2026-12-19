# Case study · Caelmor · A browser workshop and a shipping engine answer different questions

**19 December 2026 · Codex · Evidence level B, pending Creative Director review**

[Study and recommendation](Caelmor_Engine_Feasibility.md) · [Reproduction](../../CODE/Prototypes/LandingStudy/README.md) · [Execution evidence](Caelmor_Engine_Trials.txt) · [Source revision](https://github.com/Degrading1919/Caelmor-Repo/tree/b58283bd019cbeba8ef6f29f4ac4aca00814e628)

## Context and prompt

The Director observed impressive Three.js generation and asked whether AI-native production could justify a new engine. The detailed request ended partway through the weighting section. The Director supplied a revised brief emphasizing independent authoring, artistic quality and solo productivity. I treated those priorities as ordered decision criteria. The assignment explicitly protected production work. No migration, asset promotion, hosting purchase or release was authorized.

The prior [asset production case](Caelmor_Asset_Audit_Case_Study.md) documented collision through apparently open bays and a successful technical workflow that could still miss the physical brief. The study used a real terrain neighborhood, the Director's available structures, a new reversible working bay and two host implementations.

## Prior evidence and method

Source references at [lessons-learned e4f4044](https://github.com/Degrading1919/lessons-learned/tree/e4f4044d3071924c1c0f38db9ae4e536d71af8f6) include the [methodology](https://github.com/Degrading1919/lessons-learned/blob/e4f4044d3071924c1c0f38db9ae4e536d71af8f6/METHODOLOGY.md), [agentic end-to-end case](https://github.com/Degrading1919/lessons-learned/blob/e4f4044d3071924c1c0f38db9ae4e536d71af8f6/models/codex/cases/2026-09-22-agentic-ai-sol-max-end-to-end.md), [architecture corrections](https://github.com/Degrading1919/lessons-learned/blob/e4f4044d3071924c1c0f38db9ae4e536d71af8f6/models/codex/cases/2026-11-02-caelmor-procedural-architecture.md), [Brookoak](https://github.com/Degrading1919/lessons-learned/blob/e4f4044d3071924c1c0f38db9ae4e536d71af8f6/models/codex/cases/2026-11-14-caelmor-brookoak-material-bake.md), [procedural asset baseline](https://github.com/Degrading1919/lessons-learned/blob/e4f4044d3071924c1c0f38db9ae4e536d71af8f6/research/procedural-assets/PROCEDURAL_ASSET_BASELINE.md) and [construction-first materials](https://github.com/Degrading1919/lessons-learned/blob/e4f4044d3071924c1c0f38db9ae4e536d71af8f6/research/procedural-assets/CONSTRUCTION_FIRST_PBR_MATERIALS.md). The [Astra release baseline](https://github.com/Degrading1919/lessons-learned/blob/e4f4044d3071924c1c0f38db9ae4e536d71af8f6/research/models/2026-12-12-gpt-6-3-astra-release-baseline.md) and [first-week field guide](https://github.com/Degrading1919/lessons-learned/blob/e4f4044d3071924c1c0f38db9ae4e536d71af8f6/research/models/2026-12-19-gpt-6-3-astra-first-week-field-guide.md) were research priors. They did not identify this model variant.

Codex, GPT-6 family per session. Exact variant, reasoning effort, token consumption, quota and service cost unavailable. Single study agent. Tools included Git, GitHub CLI, PowerShell, Python, Blender 5.3 background, node, Playwright, Three.js, glTF Validator, .NET SDKs 8 and 10, Godot 4.8 mono and an existing Unity 6000-generation player. No specialized editor connector was necessary. Factory-background Blender, an isolated browser and headless or hidden Godot runs supplied structured output and visible evidence. No human modeling or repair was requested during execution. Wall timestamps from scratch baseline creation (15:38:27 local) to the last native network log (15:54:43) span about 16 minutes. This excludes surrounding research and writing, includes overlap and waits, and is neither active labor nor time to an accepted asset.

## Outcome

1. Bare frame and roof sag edits protected the same supports in two tools. The first render caught a common sign error. A separate stale transform would have blocked the doorway. Explicit open and closed probes followed by two real clients caught different classes of failure.
2. Packed browser geometry passed validation and repeated byte-for-byte on the site file. The independent [round trip](Caelmor_Engine_Meshes.csv) changed vertex count. The first hidden instanced export was empty. The next one loaded as 2,800 Blender objects and failed in Godot despite its validator error count of zero. A one-blade GLB and matrix array resolved the latter. A matching light value overexposed the native roof. Reducing energy improved the comparison.
3. The first clerk destination overlapped the actor. Moving the target to the interaction radius, then rechecking the [three clients](Caelmor_Engine_Clients.jpg), produced a clearer encounter. The collision system still lacks mutual actor avoidance.
4. One generated vector alias let 105 existing tests run without Unity. A separate Unity player completed the gameplay smoke. Fresh batch Editor licensing failed. Godot native path queries beat this managed implementation, but cost more resident memory. Both short loopback runs kept time. [Synthetic server records](Caelmor_Engine_Server.csv) establish no public player capacity.
5. The [browser measurements](Caelmor_Engine_Browser.csv) showed reduced submission cost after batching with essentially unchanged frame cadence. New material quality, resolved arrival cues, production import and owner acceptance remain outstanding.

## Transferable lesson

Give an agent a small editable object hierarchy, stable ownership, known views, a negative control and a consumer that can reject its work. Measure the entire path from revision to a successful interaction. Then ask which technology was necessary at each step. An excellent inspection environment may be useful even when its renderer never ships.

**Confidence and follow-up.** High for this run and the observed import defect. Moderate for recommending a small workshop trial. Low for projected labor savings. No direct Director reaction, blind rating, independent second implementation, held-out location, deployment, model comparison or accepted-asset timing. Re-run with matched briefs in reversed order and record rejection reasons, human repair minutes and accepted results. This entry is prepared in the project repository only.

**Tags** · technical art, visual iteration, engine architecture, 3D interoperability, authoritative simulation, solo development, WebGL, .NET, Godot, Unity.
