# World placement editor

## First relocation

Open **World Atlas → Edit Landing**. The outlined object is the camp's spare timber stack. Use **Move** or **Yaw**, drag its handle, and compare the result with the cyan original-position ghost and 2D map. **Immersive view** hides the catalogue chrome. **Focus**, **Undo**, **Redo**, **Cancel** and **Restore original placement** have toolbar controls. G, R, F and Esc operate in the viewport. Shift-click adds or removes an instance from the selection. Numeric inputs are in Landing X/Z metres, height above terrain and degrees about Y.

Browse the placeable kit on the left. The thumbnails and dimensions come from the actual shared geometry. Click a tile, move over the ground, rotate the preview with Q/E, and click to place. Repeat placement, duplication, deletion and locking work on local drafts. Enable **Deck surfaces** to pick the small set of declared scene floors. Ground snap follows the runtime height function. Approximate warnings never substitute for a production nav or collision rebuild.

Save the draft, review the batch, confirm the isolated operation, and choose **Apply & rebuild fixture**. The supplied fixture is in the user profile under `world-placement`. It has separate draft, fixture and recovery files. After Apply, the inspector opens a newly assembled scene from the isolated source. **Return to draft → Review isolated apply → Restore fixture baseline** rebuilds at the original transform. These operations are independent of the content pack’s Pending Changes and have no production destination.

## Authority and identifiers

| Record | Stable identity and position |
| --- | --- |
| Placed NPC, enemy origin or interaction | Atlas key uses the existing location and gameplay target ID. The pack's original X/Z remain observable. The location definition provides authored local coordinates, the builder provides world X/Z, and the executable host resolves nav-snapped anchors. Quest conditions remain on the record. Temporary NPC position, path traversal and player saves are outside the export. |
| Bank interaction | Existing bank ID and declared location. The host export calls the installed host's own BankPoint implementation. The result reflects the built layout and bank configuration. |
| Decorative camp timber | Explicit instance ID `decor:whisperflow:camp-spare-timber` and kit asset `camp-timber`. The source binding points to the named visual draw call in Landing props. The call is deliberately isolated only in Studio's fixture module. The visual placement has no gameplay target or host collision record. |
| New decoration | UUID allocated at placement and retained across transforms, reorder and reload. The asset key is separate from the instance key. Shared source geometry is cached once per asset in the scene and cloned by reference. Production asset and instance allocation remain a schema decision. |
| Procedural building | Existing plot/seed descriptors are useful provenance and may survive ordinary property edits. Generated parcel order and renderer mesh names are insufficient for production instance identity. Give each accepted placement an explicit ID before enabling overrides. |

From the Studio directory you can also run `pwsh -NoProfile -File server/host-placement.ps1 -HostDll ../../Prototypes/Lowmark/.work/bin/LowmarkHost.dll -WorldRoot ../../Prototypes/Lowmark -Content ../../../04_CONTENT_PRODUCTION/Quests/LowmarkGameplay.json` to print the report.

**Export host placements** uses PowerShell 7 to load types from the installed Lowmark binary and invoke the existing static content/navigation resolution and bank lookup offline. It never calls the host's Main method. Its report names the host module ID, file time, snapshot/content hashes, nav rules and authored/built/resolved differences. The default binary can lag working C# sources. Snapshot-versus-layout deltas remain visible and host export is unavailable if the local binary, snapshot, terrain or nav payload is incompatible. Match the build provenance before relying on a result for release validation.

The installed snapshot resolved **106 anchors**. Largest builder-to-host shifts in this sample were Landing grain **1.34 m**, Landing trunk **1.10 m**, Greyharrow upper-bank target **0.71 m**, camp Nan **0.70 m**, and the old tree **0.64 m**. These are observed navigation corrections, with interaction-clearance review warranted where it matters. The Landing's **38.7 m** planning offset remains a documented provisional prototype decision. Greyharrow's **7.5 m / 14.4 m** gatehouse widths come from the authored layout and the explicit renderer expansion. As neither discrepancy alone demonstrates a gameplay failure, both remain intact. [Spatial audit](WORLD-ATLAS.md)

Eligible assets in this pilot are the timber stack, barrel, crate, sack, bench and hurdle. The yard carts also assemble horses and blockers. Landing greenery is seeded and batched. Those assets need independent visual definitions and explicit collision ownership before they become placeable.

## Proposed fixture contract and diagnostics

The [fixture schema](server/placement-fixture.schema.json) describes the isolated versioned file. It uses a fixed Landing frame and terrain-relative Y offset. Studio additionally checks unique IDs, asset eligibility, lock state, source revision and fixture revision before applying. The fixture adapter requires a unique recognized timber draw call and assembly seam. It preserves the draw order and source inputs, extracting the selected draw's buffers while retaining the existing random stream. The read-only Atlas loads the original untouched module. There is no production loader for the proposed schema.

Coordinates outside the supported editing area, invalid or duplicate IDs, unsupported assets, and malformed transforms are hard errors. The viewport warns about raised/buried pivots, possible water intersections, approximate building overlap, nearby interactable approach points, and placement over the Landing's baked walk mask. These warnings use actual panel ground and bank functions, walk-mask samples and presentation footprints. They do not establish that an entrance is obstructed or a route is blocked. Decoration drafts never add host collision. A production placement validator must test authored entrances, approach and quest interaction reach, generated collision and path connectivity.

## Rebuild and restoration evidence

The offline browser proof dragged the move gizmo from X -25.600 m to X -24.728 m at Z -24.900 m, then dragged the yaw ring from 28.648 degrees to 88.648 degrees. It set 75 degrees numerically for a reproducible fixture comparison. The freshly assembled isolated mesh measured (-24.728, 0.6263, -24.900) m at 75 degrees. The restored mesh measured (-25.600, 0.6687, -24.900) m at 28.648 degrees. The test also placed a barrel, crate and sack, verified draft persistence and confirmed the repository renderer source hash before and after. The screenshots and machine-readable transform evidence are generated locally by the test.

## Bringing the other settlements into 3D

Brookhollow and Greyharrow already have reusable generator-style location modules. Both need their complete built location definition, a local `Frame`, the real regional terrain and river compositors, seeded assembly and a waters/time context. Greyharrow's shore adds meshes to the location root, and Brookhollow registers flood water with the shared atmosphere. The next adapter should take the built local chunk and use Lowmark's own `loadWorld` and location composition to supply these dependencies. Load one chunk at a time. Studio currently provides both settlements in 2D.

## Smallest useful modular construction prototype

Build **one Lowmark shed bay** from a hand-authored kit. Approve a wall bay, corner post, door bay, wall cap and gable roof kit first. Each component gets an immutable asset ID, metric origin, explicit connection socket frames, valid spans, role and separate collision proxy. A rectangular two- or three-bay footprint chooses the arrangement and roof span. The artist can swap one wall panel, lock the door and preserve an authored brace after resizing. Validate clear openings and joints and preview generated versus locked members before any source write.

Reuse the Blender generator's plan validation, wall/opening schedules, shape constraints, stable semantic component roles, roof planning and protected overrides as a planner and exporter. Extend its format-1 asset sidecar through an approved contract for socket IDs, compatible parts, per-part revisions and authored override ownership. Preserve approved meshes, materials and silhouettes. Manual attachments live beside the generated manifest and are reapplied by stable slot. Retired or incompatible slots need visible reconciliation. Start with collision proxies supplied by the kit, then compile static instances and spatial chunks using the same adapter and test nav in the owning runtime. [Generator engine contract](../../Scripts/architectural_generator/ENGINE_CONTRACT.md) · [Connected Lowmark location contract](../../Prototypes/Lowmark/FRAMEWORK.md)

Old School RuneScape's separate build state, placement viewer and ghosted construction affordances informed the inspection/editing split. Studio uses Caelmor's own geometry and source controls. [House viewer](https://oldschool.runescape.wiki/w/Player-owned_house) · [Construction hotspots](https://oldschool.runescape.wiki/w/Hotspot)
