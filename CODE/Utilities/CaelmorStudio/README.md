# Caelmor Studio

Double-click **Launch Studio.cmd** on Windows. The launcher starts the local server and opens the default browser at http://127.0.0.1:4276. Keep the launcher window open while using Studio. Node.js 24 or later is required. First setup installs the locked npm dependencies and builds the app. Subsequent launches use the installed files and work offline, with the gameplay host stopped. After updating Studio, close the running launcher and run **Launch Studio.cmd --build**. If an update adds a dependency, run **npm.cmd ci** once before rebuilding.

Studio defaults to the checkout containing this folder. The server considers only loopback requests, indexes configured project sources in memory, and restricts media and source access to indexed repository files. Use **Refresh index** to read external repository edits. World Atlas reads current spatial sources and keeps the optional Lowmark build snapshot separate.

## World Atlas

Open **Workspace → World Atlas** for the Lowmark overview, or use **Locate in World Atlas** from a mapped catalogue entity. Choose a settlement, pan and zoom, or search for a particular location, character or placed object. **Layers** toggles planning, terrain, the 384 m sector and 192 m quadrant grid, placements, snapshot differences and navigation evidence. Selection opens the source, relationships and private review notes. Refresh the index after changes to external layout files.

Current settlement extraction uses Python 3 and the repository's layout builder. It reads the layout functions and controls locally without building or running the game. The optional **Landing 3D** tab uses the existing procedural panel and bend height payload. Capture a PNG or store the camera transform in a private review note. Paste a camera record into **Captured camera / restore** to reproduce the view. The 3D viewport inspects source geometry and placement markers independently of live gameplay state.

Run **npm.cmd run test:atlas** from the Studio directory after a build to verify source transforms, map navigation, offline rendering and camera capture using Edge. The test stores screenshots under the ignored **.work/atlas-screenshots** directory. See [the spatial audit](WORLD-ATLAS.md) for provenance, discrepancies and the proposed editing path.

## Browse

- Start with **The True Line**, **The Bank Walk**, or **The Flood Kitchen**. **Timeline** groups interactions, instruction variants, cutscenes and responses by objective. **Transcript** foregrounds wording and speaker attribution. **Dialogue** retains the technical presentation. **Authored material** links the original narratives, including variants that may not have runtime equivalents. Use **View exact source** for the original Markdown.
- Press **Ctrl+K** to search by name, ID, asset type, or executable action text. Use simultaneous filters and adjust thumbnails in Assets. Numerical counts reflect available source records. **Unrecorded** identifies a missing classification. Select up to four records and open **Compare**. Each pane can show a model or its linked image independently. Model cameras synchronize relative to each asset's size. Images load at original resolution for pan and zoom.
- Select **Crew hatchet** in Items for the explicit runtime model binding. In Assets, open a weapon, armor component, body, or other GLB directly. Each export variant is labeled. Model controls support orbit, pan, zoom, camera presets, wireframe, lighting, and embedded clip playback where present. Concept sheets and review stills are available alongside the records that reference them.
- Pin tabs to keep them at the left. Studio restores the open workspace and reading preferences. The Inspector groups incoming and outgoing references with relation and text filters. Use the entity search for structured fields, matching references, and source-document lines. **Fields** shows the complete data, including defaults and empty values. Drag the panel dividers or focus one and press the arrow keys.
- **Source** shows indexed files and offers **Open in Notepad** for text as well as **Reveal file** and **Open folder** in Windows Explorer. The source location of a generated economy record also includes its authored interchange batch.

## Conversation preview

Choose a quest, starting stage and NPC under **Preview**. **Player View** shows the current spoken line and available responses. **Technical view** retains condition controls and state changes. A starting objective seeds prior mandatory flags and minimum counters. Set other branch conditions manually. Unsupported timing, movement, equipped tools, flock interactions, XP, reminders and cinematics remain outside this preview. It never reads or writes gameplay saves. Lowmark normally renders conversational heads from the live scene. Studio shows a portrait only when the catalogue has a confirmed image for that speaker. The repository's RuneScape quest architecture study in **00_ADMIN/Reference/Caelmor_RuneScape_Quest_Architecture_Study.md** informs the presentation. Caelmor's own gameplay data supplies the displayed text and conditions.

## First intentional edit

1. Open **Items → Crew hatchet → Edit**. In the structured form, change **Examine description** and select **Save form to drafts**.
2. Open **Pending changes** and select **Review and validate**. Check the before/after comparison. Expand the technical diff if needed. For a same-field conflict, check the external value before choosing to use it as the new draft baseline.
3. Pause other writers to this file for the publish window. Confirm the comparison and select **Apply to authoritative file**. Studio rereads and reindexes the repository. Restart the Lowmark host or rebuild the staged client to load the updated source.
4. **Undo latest publication** restores the pre-publication source only if the live file still matches that publication. If source has moved on, the recovery copy remains available without overwriting the intervening changes.

The form covers existing item and equipment properties, quest descriptions and objectives, dialogue and options, tutorial steps and reminders. Form choices and numeric bounds come from the schema and existing references. Studio preserves unsupported fields. Controls for optional fields appear when the field already exists.

The **Single field and patch** tab still offers validated patch export and disposable rehearsal for supported text fields. **Create item** duplicates an existing authoritative item into a local draft using an ID supplied by the Director. It checks the current catalogue and pending IDs, preserves required fields, and offers existing skill references when the template has a requirement. It does not add acquisition, model, recipe or quest links. No independent ID allocator was found for this Lowmark catalogue. Use the existing lowercase underscore convention and treat IDs as stable.

Validation uses the repository's Python validator with the copied schema and a disposable candidate. Install Python 3 and **jsonschema** before first validation. Drafts, publication state and recovery copies live in the local Studio profile. Windows publication moves the old file to a nearby location and promotes the validated file with a no-overwrite rename. There is a short interval when the source name is vacant. If another writer claims the name, Studio refuses to overwrite it and retains the displaced bytes. Studio does not use Git to publish authored content.

See [Windows file sharing](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-createfilew), [ReplaceFileW](https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-replacefilew), and [.NET File.Move](https://learn.microsoft.com/en-us/dotnet/api/system.io.file.move) for the distinction between open-handle sharing, replacement, and no-overwrite promotion.

## Character Lab

**Character Lab** embeds Opus's existing rendering, grip, pose, masking and fitting code. Refined fitting bodies use the local **Lowmark/.work/char/lab2** exports and the original A-pose adapter. If those inputs are missing, explicitly choose one of the shipped Lowmark bodies for embedded hairstyles, clips, and compatible held equipment. Studio never substitutes an incompatible rig. Select a set or mix slots, then choose a clip and scrub, pause, or change speed. The viewport exposes the original gameplay camera presets and Landing daylight as well as neutral and free views. PNG captures and outfit saves are local. **Save private review** records the active rig, pieces, clip, time, camera and lighting for Opus.

## Personal reviews

Use **Review** on any entity to record questions, requests for revision, proposed changes, or scoped approval. An approval requires a scope. The review area controls which content fingerprint is reviewed. Filter the queue by entity, category, asset family, status, date, and intended recipient. Markdown export supports selected, outstanding, or filtered notes. **Since last review** compares the current index with a baseline you explicitly set. Reviewed records flag changes within their review area independently of that baseline. Approvals remain local and do not update project approval metadata.

The default profile stores notes at **%LOCALAPPDATA%\Caelmor\Studio\review-notes.json**. This is Collin's local user data outside the checkout. The index can be completely rebuilt without touching notes. The server checks for stale note edits and replaces the note file only after the new file is written. Favorites, reading theme, panel widths, and tabs use browser storage. Back up the review file separately if moving to a new machine.

## Sources and future work

- Lowmark definitions, original narrative documents, and the optional generated world snapshot have distinct provenance. The catalogue links references through typed, namespaced IDs and links known runtime models explicitly.
- Weapon inventory rows and armor briefs exist independently of gameplay items. GLB variants, concept sheets, paint exports, modeling measurements, and fitting evidence retain their own source references. Director approval remains unrecorded where the index has no explicit approval record. A filename association is labeled as such.
- The generated economy SQLite and all content outside the supported Lowmark authoring fields are queried read-only. Studio changes the authoritative Lowmark file only after explicit publication. It does not run generators, launch gameplay, or perform Git operations.
- Future adapters can supply records, sources, and references from a content compiler or a world-placement format. Authoring, graph editing, interactive branch simulation, and revision comparisons are later milestones.

## Verify

From this folder, run:

    npm.cmd run build
    npm.cmd test

The browser tests use Microsoft Edge and disposable profiles under **.work**. They verify catalogue browsing, the three quest packs, transcript and stage preview, image/model comparison, missing assets, editing recovery, invalid and stale edit rejection, Player View, Character Lab, scoped reviews, and persistence. The publishing tests use disposable copies of actual content. To prove an edited Examine value reaches the normal Lowmark catalogue, set **CAELMOR_PROOF_RUNTIME=1** before running the test. This needs a built Lowmark host and layout, .NET 8 and ASP.NET Core 8. Set **CAELMOR_PROOF_HOST** to a freshly built DLL to avoid the stale default binary, and **CAELMOR_PROOF_DIALOGUE=1** to compare the preview's first Hollis/Maelin stage transitions with the deterministic host proof. Runtime proof files and saves stay inside the disposable Studio test profile.

## Placement rehearsal

In **World Atlas → Edit Landing**, move or rotate the outlined timber, or place a new kit prop. Save the local draft and choose **Review isolated apply** to compare and rebuild the disposable scene. The ordinary **Landing 3D** entry remains a read-only look at the repository's own scene. The host export is optional and uses the existing local build without a running host. See [placement workflow and proposed contract](WORLD-PLACEMENT.md).

Run **npm.cmd run test:placement** after building Studio. Set **CAELMOR_VERIFY_HOST_PLACEMENT=1** to include the optional installed-host export proof. Captures and the measured original/rebuilt/restored transforms are written under **.work/world-placement-screenshots**.

## Construction lab

Open **World Atlas → Build shed** to create a local covered shed, edit parts manually or place a saved assembly copy. The lab leaves the authoritative Landing scene untouched. **Compare host navigation** is optional and uses an installed Lowmark host build and PowerShell 7. See [construction controls, placement proposal and measurements](CONSTRUCTION-LAB.md).

After building Studio, run **npm.cmd run test:construction** for the deterministic browser workflow. Set **CAELMOR_VERIFY_HOST_PLACEMENT=1** to include the real host navigation sample and JSON Schema validation. Screenshots and measurements are generated in **.work/construction-screenshots**.
