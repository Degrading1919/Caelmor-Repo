# Construction lab and proposed placement contract

## Build a first shed

1. Run **Launch Studio.cmd --build**, then open **World Atlas → Build shed**. Use **Immersive view** if you want more room.
2. Keep the default rectangular footprint or set the bay count, bay width, depth, eaves height and roof style. Click **Generate shed**. Use Assembly mode to move or turn the whole shed. With Terrain checked, the assembly follows the Landing surface at its origin.
3. Switch to **Components** and select a part in the viewport or hierarchy. A swept knee brace can be replaced with the double knee brace using **Replace selected**. Select a brace you want to keep and click **Lock**. Increase the bay count and click **Resize shed**. Unaffected slots keep their identities. An edit that would move or delete an affected locked or manually changed slot is listed as a conflict.
4. For a manual build, choose **New empty**, pick an upright from the construction kit and click the ground. Select the upright, choose Timber beam in the manual component menu, choose its left socket and the upright head, then **Preview attachment → Attach component**. Socket dots help you find attachment points. Transform fields also support manual placement. Switch **Settlement context** off for a clear view of several assemblies or use **Isolate assembly** for one.
5. Under **Reusable assemblies**, enter a name and choose **Save as template**, then **Place copy**. The copy gets an independent instance and component identities. Its transforms, replacements and removals stay local to that copy.

The ordinary Atlas and Landing inspection still use the repository scene. Construction drafts and templates live in Studio browser storage. **Export proposal** downloads a development-only JSON document. There is no production application route or automatic scene commit.

## Placement contract proposed for review

The [proposed schema](server/world-placement-proposal.schema.json) covers the isolated export. The earlier decorative fixture schema remains independent. Production adoption requires the content, art, runtime and navigation owners to approve a shared install and compilation contract.

| Field | Proposed authority |
| --- | --- |
| Instance, asset and parent | Assign each accepted placement an immutable instance key. Reference a separately versioned asset definition. Parent is an assembly instance key or null at a root. Semantic recipe slots are stable within their owning assembly. Clone a template with fresh instance IDs and remap its socket references. Never use names, array positions or coordinates as identities. |
| Transform and frame | Store metre translation and a declared axis convention. Assembly members carry local transforms. A terrain-attached root holds Landing X/Z and a Y offset. The compiler resolves absolute Y, composes parent transforms and emits world bounds and matrices. Prototype yaw is about +Y. The production schema should specify rotation order or a normalized quaternion before adding pitch and roll. Scale defaults to unit scale. Prefer compatible authored dimensions/variants to arbitrary nonuniform scaling. |
| Attachment | Distinguish terrain, named surface, parent-local and socket attachment. A production socket definition needs a persistent key, local position and orientation, type compatibility and usable span. The lab demonstrates coincident socket points with explicit yaw. Slope-fit and complete frame matching remain production design work. |
| Variants and collision | Reference approved material variants independently of mesh IDs. Choose decoration-only or a separately installed collision proxy. A visual mesh, bounds display and navigation ownership are separate records. This fixture emits preview proxy intent for posts/walls and no production collision. |
| Interactions and nav | Bind existing gameplay interaction IDs and approach sockets explicitly. Export final nav/interaction anchors separately from authored transforms. Keep transient NPC, state and quest poses out of authoring inputs. Validate entrances and route connectivity against the static compiled world and supported state variants. |
| Overrides and provenance | Keep edits, replacement asset, omitted slot IDs and lock state explicit. Record source identity, location, provider, revision and recipe/slot. Preserve the previous assembly when a resize conflicts. Report retired sockets/slots for reconciliation. |
| Compiled outputs | Use shared mesh/material IDs and per-instance matrices partitioned by resident world chunk. Retain slot/instance-to-draw mappings for inspection and picking. Emit static render, collision and authoritative nav/interaction tables from the same validated input. Group repeated compatible instances and reserve static batching for surfaces where it improves measured workloads. |

## Host-aware validation

**Compare host navigation** reads the installed Lowmark build's actual Nav.Legal function without a listener or saves. It samples a 32 m local square every 0.4 m. Proposed post and wall proxies are overlaid in memory with 0.18 m clearance. Studio reports changes in four-neighbour connectivity, access to the sampled boundary, nearby interaction/spawn/resource/quest anchors, front-bay approach pairs and blocked road-corridor samples. The diagram highlights newly obstructed cells. Existing unwalkable samples, terrain penetration and panel water intersections remain review evidence. Visual overlap is compatible with handcrafted assembly joins.

The representative relocated three-bay copy removed 38 of 5,640 baseline walkable cells. The sample remained connected and the Wynn anchor retained a route. Front bay 1 lacked a connected approach in the installed baseline. The other two approaches remained connected. A deterministic barrier fixture proves that the comparison detects a split, a lost entrance approach and an intersected road sample.

The after-pass is a bounded overlay against real host occupancy. Route availability outside the sample, narrower passages between samples, dynamic quest state, step-up/walkable floors and actual host collision rebuilding need production integration. This lab does not write the Landing mask, world layout or colliders.

## Runtime measurements

The measured shed uses the existing Lowmark materials and roof functions. The two views share the same geometry and material objects. The instanced preview groups compatible meshes by geometry and material and carries component IDs in instance order. Selection uses the editable view. Counts exclude environment, ghosts, selection outlines, shadow/reflection passes and culling. CPU rebuild timing measures scene preparation in the local browser, separate from cold asset creation and GPU frame time.

| Selected assembly | Unique geometry | Submitted triangles | Draw submissions, editable → instanced | Materials / textures | Placement JSON |
| --- | ---: | ---: | ---: | ---: | ---: |
| Two bays | 12 | 1,808 | 34 → 12 | 5 / 3 | 3,579 B |
| Three bays | 12 | 2,670 | 48 → 12 | 5 / 3 | 5,031 B |

Warm rebuilds were roughly 1–4 ms in the deterministic local browser runs. The output is an in-memory instanced preview plus a source proposal export. An installed compiler should persist the verified chunk descriptor, compact transform rows, dependency keys and picking map, with collision/navigation artifacts compiled and checked by the owning runtime. This follows the existing Lowmark installed-catalogue experiments without replacing the renderer. [Runtime architecture research](../../Prototypes/Lowmark/research/Runtime_Unified.md)

The isolated shed is a proof of editing and asset reuse. The next art milestone is an approved wall/door bay and roof edge kit built against Collin's original shed, then an artist-checked test of weather detail and protected manual replacements. [Environment inventory and benchmark](ENVIRONMENT-INVENTORY.md)

The interface retains the separate build mode and ghost-placement affordances previously researched for Studio. [Construction viewer and hotspots](https://oldschool.runescape.wiki/w/Player-owned_house)
