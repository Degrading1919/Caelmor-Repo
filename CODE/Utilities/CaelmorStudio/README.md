# Caelmor Studio

Double-click **Launch Studio.cmd** on Windows. The launcher starts the local server and opens the default browser at http://127.0.0.1:4276. Keep the launcher window open while using Studio. Node.js 24 or later is required. First setup installs the locked npm dependencies and builds the app. Subsequent launches use the installed files and work offline, with the gameplay host stopped. After updating Studio, close the running launcher and run **Launch Studio.cmd --build**. If an update adds a dependency, run **npm.cmd ci** once before rebuilding.

Studio defaults to the checkout containing this folder. The server considers only loopback requests, indexes configured project sources in memory, and restricts media and source access to indexed repository files. Use **Refresh index** to read external repository edits. Placement uses the optional existing Lowmark world build snapshot. Studio can browse the other sources before that snapshot exists.

## Browse

- Start with **The True Line**, **The Bank Walk**, or **The Flood Kitchen**. **Timeline** groups interactions, instruction variants, cutscenes and responses by objective. **Transcript** foregrounds wording and speaker attribution. **Dialogue** retains the technical presentation. **Authored material** links the original narratives, including variants that may not have runtime equivalents. Use **View exact source** for the original Markdown.
- Press **Ctrl+K** to search by name, ID, asset type, or executable action text. Use simultaneous filters and adjust thumbnails in Assets. Numerical counts reflect available source records. **Unrecorded** identifies a missing classification. Select up to four records and open **Compare**. Each pane can show a model or its linked image independently. Model cameras synchronize relative to each asset's size. Images load at original resolution for pan and zoom.
- Select **Crew hatchet** in Items for the explicit runtime model binding. In Assets, open a weapon, armor component, body, or other GLB directly. Each export variant is labeled. Model controls support orbit, pan, zoom, camera presets, wireframe, lighting, and embedded clip playback where present. Concept sheets and review stills are available alongside the records that reference them.
- Pin tabs to keep them at the left. Studio restores the open workspace and reading preferences. The Inspector groups incoming and outgoing references with relation and text filters. Use the entity search for structured fields, matching references, and source-document lines. **Fields** shows the complete data, including defaults and empty values. Drag the panel dividers or focus one and press the arrow keys.
- **Source** shows indexed files and offers **Open in Notepad** for text as well as **Reveal file** and **Open folder** in Windows Explorer. The source location of a generated economy record also includes its authored interchange batch.

## Conversation preview

Choose a quest, starting stage and NPC under **Preview**. The isolated state models supported flag, inventory, exclusive-option and stage gates and shows the result of selected exchanges. A starting objective seeds prior mandatory flags and minimum counters. Set other branch conditions manually. Unsupported timing, movement, equipped tools, flock interactions, XP, reminders and cinematics remain outside this preview. It never reads or writes gameplay saves. The comparison of requirements and player-facing quest sequencing draws on the repository's RuneScape quest architecture study in **00_ADMIN/Reference/Caelmor_RuneScape_Quest_Architecture_Study.md**. Caelmor's own gameplay data supplies the displayed text and conditions.

## Editing and rehearsal

**Edit** supports existing item Examine descriptions and display names, quest presentation descriptions, and eligible dialogue or inspect lines and response labels. Production sources are read-only within Studio. Review the original and proposed value, run validation, and export a unified patch. **Create rehearsal copy** enables **Save rehearsal** and **Undo rehearsal save** in an isolated copy under **.work/editing**. It writes a recovery copy, checks revisions before applying, and rereads the result. It never updates the production index to present rehearsal content as live.

Validation uses the repository's real Python validator with a copied schema and disposable candidate file. Install Python 3 and its **jsonschema** dependency before first validation. Studio preserves the rest of the source bytes and rejects changes that alter dialogue speaker prefixes, whitespace boundaries, recognized markers or the client's speak-versus-act behavior. Content is picked up when the normal host loads the source again or a staged build is regenerated.

## Personal reviews

Use **Review** on any entity to record questions, requests for revision, proposed changes, or scoped approval. An approval requires a scope. The review area controls which content fingerprint is reviewed. Filter the queue by entity, category, asset family, status, date, and intended recipient. Markdown export supports selected, outstanding, or filtered notes. **Since last review** compares the current index with a baseline you explicitly set. Reviewed records flag changes within their review area independently of that baseline. Approvals remain local and do not update project approval metadata.

The default profile stores notes at **%LOCALAPPDATA%\Caelmor\Studio\review-notes.json**. This is Collin's local user data outside the checkout. The index can be completely rebuilt without touching notes. The server checks for stale note edits and replaces the note file only after the new file is written. Favorites, reading theme, panel widths, and tabs use browser storage. Back up the review file separately if moving to a new machine.

## Sources and future work

- Lowmark definitions, original narrative documents, and the optional generated world snapshot have distinct provenance. The catalogue links references through typed, namespaced IDs and links known runtime models explicitly.
- Weapon inventory rows and armor briefs exist independently of gameplay items. GLB variants, concept sheets, paint exports, modeling measurements, and fitting evidence retain their own source references. Director approval remains unrecorded where the index has no explicit approval record. A filename association is labeled as such.
- The generated economy SQLite is queried read-only. Studio does not run any generators, launch gameplay, write source content, or perform Git operations.
- Future adapters can supply records, sources, and references from a content compiler or a world-placement format. Authoring, graph editing, interactive branch simulation, and revision comparisons are later milestones.

## Verify

From this folder, run:

    npm.cmd run build
    npm.cmd test

The smoke test uses Microsoft Edge and a disposable profile under **.work**. It blocks non-Studio requests and verifies linked browsing, the three quest packs, transcript and stage preview, image/model comparison, missing assets, editing recovery, malformed and stale edit rejection, local review export, revision tracking, and persistence. The revision test uses disposable copies of real repository data. To also prove an edited Examine value reaches the normal Lowmark catalogue, set **CAELMOR_PROOF_RUNTIME=1** before running the test. This needs the existing built Lowmark host and layout, .NET 8 and ASP.NET Core 8. Set **CAELMOR_PROOF_DIALOGUE=1** to additionally compare the preview's first Hollis/Maelin stage transitions with the deterministic Lowmark host proof. All runtime proof files and saves stay inside the disposable Studio test profile.
