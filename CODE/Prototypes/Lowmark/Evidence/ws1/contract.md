# WS1 host contract: additive WebSocket protocol (v1)

Owner: Systems Engineer (WS1). Reader: client engineer. Status: implemented in `Host/` (see the bottom for verification).
Everything here is **additive**: every existing frame field (`t a d me x z m w r f p g v`) and every existing op keeps its meaning, except `visit`, which is removed (item 6).

## 0. RuneScape research (brief, pre-EoC / OSRS as the record)

- **Character creation** (Tutorial Island "character design"): shown once before entering; body type, then per-part style arrows (head/hair, jaw, torso, arms, hands, legs, feet) and colour swatches (hair, torso, legs, feet, skin). Name is chosen first and is the only identity shown to others. Returning players never see it again (a makeover is a later in-world service). Caelmor takes: once-only, small enumerated sets, name + look visible to peers. It does not copy RS part lists or colour palettes.
- **Skills tab**: a grid of skills, each with current level; hover shows current XP, XP for next level, remaining. Caelmor: 4 approved skills from content, levels from the content's own 99-threshold table.
- **Inventory**: fixed grid of slots, items keep the slot they were put in, dragging swaps; stackables show a count; left-click is the first option, right-click lists options then Examine. **Equipment**: a worn-items panel by body slot; Wield/Wear from the bag, Remove from the panel.
- **Quest list**: colour by state (not started / in progress / complete); the journal for a quest shows where to start, requirements (skills, quests), items needed, and on completion the rewards. Caelmor: same structure, content and approved docs as source.
- **Hover / right-click**: hover text is the default option ("Talk-to Name", "Attack Name (level-N)"); right-click lists options in priority order, then Walk here, Examine, Cancel. Walk here / Cancel are client-side.
- **Dialogue**: chatbox-head dialogue: the speaker's head and name above each line; "Click here to continue"; options appear as a numbered list.

## 1. Input (client to host)

Unchanged shape `{n, op, key, x, z}` plus one optional field `a` (int array). Unknown fields are still rejected.

| op | key | x / z / a | Effect |
|---|---|---|---|
| `profile` | display name | `a` = look array (section 2) | Only while `me.create` is true. Sets name and look, saves, `create` becomes false. Rejected otherwise (counts in `d`). |
| `talk` | target id (npc) | – | Walks to the NPC (stops at reach). On arrival `view.talk` lists the topics. Exactly one topic: it is chosen automatically. |
| `act` | action id | – | Unchanged: walk to the action's target and do it. Used for topics (`talk.topics[].key`) and prop options. Target must now be within **24 m** (in view): no travel to far quest targets. |
| `attack` | enemy id | – | Unchanged; same 24 m rule. |
| `examine` | target id or item id | – | Puts the examine text in `view.journal.notice`. No movement. |
| `eat` | item id | – | Unchanged. |
| `slot` | – | `x` = from slot, `z` = to slot | Swaps two bag slots (empty slots allowed). Persists. |
| `equip` `unequip` `drop` | item id / slot | – | **No backing system** (no equipment system, no ground items in the reused code). Always rejected with a notice; listed so the client can grey them out. Escalated. |
| `move` `sprint` `cancel` `save` | | | Unchanged. |
| `visit` | | | **Removed** (journal click-to-travel). |
| `use` | action id | | Unchanged legacy (action in place, no approach). Not item-on-object. |

## 2. Appearance (enumerated; indices)

`look = [body, skin, hair, hairColour, top, legs, feet]`, each an index into the catalogue lists `cat.look.*`:

- `body`: 0 `a`, 1 `b` (two body frames; no gendered naming)
- `skin`: 0..5 (six tones, `cat.look.skin` gives hex)
- `hair`: 0..5 (`cropped`, `tied`, `long`, `braided`, `shaved`, `hooded`)
- `hairColour`: 0..5 (hex list)
- `top`, `legs`, `feet`: 0..7 each, colour index into `cat.look.cloth` (eight undyed/plant-dyed cloth colours, hex)

Display name: 1–12 characters, letters, digits, space, `'` and `-`, starting with a letter; trimmed; collapsed spaces. No uniqueness (local profiles only, no accounts, no passwords).

## 3. One-shot catalogue frame

Sent once, as the **first frame** after join: `{"cat": {...}}` (no `t`). Static, so the view stays small.

```
cat = {
  look: {body:[..], skin:[hex], hair:[names], hairColour:[hex], cloth:[hex], sizes:[2,6,6,6,8,8,8], default:[...]},
  skills: [{id, name}],
  bagSize: 24,                       // provisional presentation size; inventory has no capacity rule
  gear: {provisional:true, slots:[...]} // provisional slot names; nothing can be worn yet
  items: {id: {name, ex, quest, heal, opts:[...]}},   // opts e.g. ["Eat","Examine"]
  targets: {id: {name, kind, ex, lvl?}},              // ex = examine text; lvl only for enemies
  quests: [{id, name, desc, start, reqs:{quests:[{id,name}], skills:[{id,name,level}], items:[]}, items:[names], rewards:[text], src, of}]
}
```

## 4. View additions (`v`, the JSON string; sent on change or every 10 s)

`v = {journal, near, me, skills, bag, gear, quests, talk?, say?}`:

- `me = {name, look, create, cb}`: `create` true means show character creation now (new character, or a save from before profiles). `cb` = the player's display combat level (= Melee level).
- `skills = [{id, level, xp, next}]` (`next` = XP at next level, `null` at 99). Order as `cat.skills`.
- `bag = [null | {id, count}]`, length `cat.bagSize` (longer if more distinct items than slots; never hides items). Slot order persists in the save.
- `gear = {}` (nothing worn: no system yet).
- `quests = [{id, status, stage, of, objective}]`; `status` is `not_started | in_progress | complete`. `stage`/`of` = stage index / stage count.
- `near[]` entries gain `opts: [{o, op, key}]`, **default first**, Examine always last (`op:"examine"`). Examples: npc `{o:"Talk-to", op:"talk", key:"hollis"}`; enemy `{o:"Attack", op:"attack", key:"silt1"}` (level in `cat.targets[id].lvl`); prop `{o:"Inspect the notch", op:"act", key:"notch"}`. Also `lvl` on enemy entries.
- `talk = {id, name, topics:[{key, label}]}`: present while the player stands at an NPC they asked to talk to and it has more than one topic.
- `say = {n, who, name, head, lines:[{who, name, head, text}]}`: the latest dialogue, split by speaker. `n` increases on each new dialogue (show again only when `n` changes). `who` = target id of the speaker (or `""` for narration), `head` = stable person id (first name, lower case) for the speaker's portrait, also shared by several targets of the same person (`maelin`, `maelin_footing`).
- `journal.menu` no longer contains `visit` entries. Other journal fields unchanged (kept for the current client; prefer `quests`, `bag`, `near.opts`).

## 5. Peers' appearance

New frame field `pl: [[key, name, look], ...]`, sent for a peer when it enters your interest range, on the 5 s full refresh (`f`), and when its profile changes. A peer still in creation has `name:""` and the default look. Keys match `p`/`g`.

## 6. Persistence (additive, backward compatible)

The checkpoint gains optional `profile: {name, look}` and `slots: [itemId|null]`. Old saves load unchanged (`create` = true, slots in content order). Gameplay state (`GameplaySave`) is untouched and content identity is unchanged.

## 7. Content source

`LowmarkGameplay.json` and its schema are strict (`additionalProperties: false` everywhere) and the content hash is the save's `contentId`, so a new field there would both fail validation and invalidate every save. Presentation text (examine lines, quest descriptions, start hints, rewards) therefore lives in `Host/presentation.json`, embedded in the host. Sources in `.work/ws1/content-sources.md`; schema proposal in `.work/ws1/escalations.md`.

## 8. Verification (host build `.work/ws1/bin2`)

- `.work/ws1/ws1test.mjs` (real sockets, `TRIAL_RUN=test LOWMARK_PORT=4311 node .work/ws1/ws1test.mjs` from the Lowmark folder, after `seed 000000000000000000000000000a5b01 grey`): 37/37.
- `bench proof`, `bench cdr6` (25/25), `coop 3`, `relayout`: pass. Content identity unchanged.

## 9. Notes for the client

- `status` `in_progress` for The True Line appears at once on a new character: the arrival enter action fires at spawn (content).
- Defeated enemies with loot (Furrow Boar harvest) are still not in `near` (unchanged behaviour); their loot action stays in `journal.menu`.
- Floating labels: the host sends names and options only; drawing them is the client's choice.
