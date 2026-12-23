# WS1 content sources

All WS1 presentation data is in `Host/presentation.json` (embedded in the host). `LowmarkGameplay.json` was **not** edited; see `escalations.md` E1 for why.

## Taken from approved quest documents (paraphrased, short)

Docs under `04_CONTENT_PRODUCTION/Quests/`.

| Quest | Field | Source |
|---|---|---|
| The True Line | desc | `Caelmor_Lowmark_Quest_The_True_Line.md` L11 (quest in one paragraph) |
| The True Line | start | same doc L62 ("Prerequisite: None. Auto-offered on first approach to Whisperflow Landing") |
| The True Line | rewards | same doc L298–L307 (§10 table: crossing access, reading the river, crew hatchet, small payment, action XP only, no lump quest XP) |
| The Bank Walk | desc | `Caelmor_Lowmark_Side_Quests_Work_and_Skills.md` L329 (BW in one paragraph), L333 (place) |
| The Bank Walk | start | same doc L16 (overview table: Greyharrow side-branch bank), L323 ("Offered at the staked bank on approach") |
| The Bank Walk | rewards | same doc L396–L404 (BW.7) |
| The Flood Kitchen | desc | same doc L546 (FK in one paragraph) |
| The Flood Kitchen | start | same doc L17, L540 ("Offered on entering the Brookhollow shelter") |
| The Flood Kitchen | rewards | same doc L624–L632 (FK.8) |

No reward amounts were added: the docs leave payment amounts to economy tuning, so the list says "Small payment".

## Derived from LowmarkGameplay.json at load (not typed by hand)

- Requirements, prior quests: the quest whose action sets each flag in the quest's `all` (both side quests: `quest_done`, set by The True Line). Matches the docs (L16, L17: "lowmark.main.01_true_line Completed").
- Requirements, skills and items: none. Content has no skill-level or item gates on starting a quest; the docs list skills *used*, not levels required.
- Items needed: tools a quest's actions require that the quest itself never gives. Currently empty for all three (the crew hatchet is given inside The True Line).
- Status: `complete` when the stage index equals the stage count; `in_progress` when the prerequisites are met and stage > 0; otherwise `not_started`.
- Objective text, names, dialogue lines and speakers: content as authored.

## New presentation text for review (not from any approved document)

1. **Examine lines** for all 99 targets and 11 items (`targets`, `items` in `presentation.json`), plus a fallback line per target kind (`kinds`). Short, neutral, grounded; they restate only what the content and the quest docs already establish (names, roles, what the place is). For review by the narrative owner.
2. **Notices**: "Nothing can be worn yet." (equip/unequip), "You keep hold of it." (drop), "<Name> has nothing to say right now." (Talk-to with no current topic).
3. **Appearance sets**: body `a`/`b`, six skin tones, six hair styles (`cropped`, `tied`, `long`, `braided`, `shaved`, `hooded`), six hair colours, eight cloth colours (hex in `presentation.json`). Placeholder palette for the client; art direction owns the final values.
4. **Bag size 24** and **gear slot names** (head, neck, back, body, main hand, off hand, hands, legs, feet): provisional presentation only. Equipment slots are explicitly open in `DESIGNS/Economy Design/Caelmor_Equipment_Recipe_and_Component_Functions.md` L3 and `Caelmor_Aspirational_Equipment_Foundation.md` L115, so the catalogue marks them `provisional:true`; nothing can be worn.
5. **Enemy display level** = round(health / 10 + damage), minimum 1 (e.g. Silt Swimmer 5, River Skitter 2, Furrow Boar 21). Content has no combat level; this is a presentation formula for hover text only. Player display level `cb` = Melee level. Provisional, for the Director or the combat owner to replace.
