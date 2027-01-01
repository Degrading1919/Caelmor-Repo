# Caelmor Studio

Double-click **Launch Studio.cmd** on Windows. The launcher starts the local server and opens the default browser at http://127.0.0.1:4276. Keep the launcher window open while using Studio. Node.js 24 or later is required. First setup installs the locked npm dependencies and builds the app. Subsequent launches use the installed files and work offline, with the gameplay host stopped. Run the launcher with --build to rebuild after changing Studio source.

Studio defaults to the checkout containing this folder. The server considers only loopback requests, indexes configured project sources in memory, and restricts media and source access to indexed repository files. Use **Refresh index** to read external repository edits. Placement uses the optional existing Lowmark world build snapshot. Studio can browse the other sources before that snapshot exists.

## Browse

- Start with **The True Line**, **The Bank Walk**, or **The Flood Kitchen**. **Dialogue** shows executable options, action replies, conditions, instructions, and cutscenes. **Authored material** links the quest and dialogue packages as written. Use **View exact source** for the original Markdown.
- Press **Ctrl+K** to search by name, ID, asset type, or executable action text. Use the sidebar and type/source filters to narrow a catalogue. Assets and materials open as galleries, with a table view available.
- Select **Crew hatchet** in Items for the explicit runtime model binding. In Assets, open a weapon, armor component, body, or other GLB directly. Each export variant is labeled. Model controls support orbit, pan, zoom, camera presets, wireframe, lighting, and embedded clip playback where present. Concept sheets and review stills are available alongside the records that reference them.
- Entity tabs stay open as you follow references. The right panel previews incoming and outgoing references. Drag the panel dividers or focus one and press the arrow keys. Use the header controls to toggle panels or change reading theme.
- **Source** shows indexed files and offers **Reveal file** and **Open folder** in Windows Explorer. The source location of a generated economy record also includes its authored interchange batch.

## Personal reviews

Use **Review** on any entity to record bookmarks, proposed corrections, questions, review flags, and scoped decisions. The **Review queue** shows outstanding and resolved notes. Select entries for a Markdown export, or export all outstanding notes. A scoped decision is a personal review entry and does not update approval metadata or game content.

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

The smoke test uses the installed Microsoft Edge browser and a disposable Studio profile inside the ignored .work directory. It blocks requests outside Studio's loopback origin and checks the three quest packs, authored source, item/model relations, a standalone asset, model failure handling, indexing, personal review export, and notes across server restart. It does not use the gameplay host or Collin's profile. Test captures are written to the printed disposable profile directory.
