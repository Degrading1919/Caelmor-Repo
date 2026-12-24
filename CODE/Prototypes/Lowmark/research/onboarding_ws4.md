# Workstream 4: Whisperflow Landing and The True Line as onboarding

23 December 2026. Director brief: the Landing teaches at Tutorial Island depth through its own people, then ends with Maelin's crossing. The Landing closes behind the player and reopens only where content needs it. This note records the research, canon checks and narrative proposals behind the build. Framework description: `FRAMEWORK.md`, "Instructions, cutscenes and crossings (WS4)". Provisional values: `PROVISIONAL.md`, "WS4 onboarding, cutscenes and the crossing".

## 1. RuneScape research (structure, not content)

Sources: runescape.wiki *Transcript:Tutorial_Island* (rev. 37328871) and *Tutorial_Island*, already summarised in `research/Foundational_Milestone_Plan.md` §1; oldschool.runescape.wiki *Tutorial Island* for the pre-EoC order and interface reveal. The local copy `00_ADMIN/Reference/runescape_tutorial_island_transcript.txt` is Jagex copyright. It was used as a reference only and should not be committed or published.

What we kept, in Caelmor's terms:

| RuneScape convention | Caelmor build |
| --- | --- |
| A titled instruction panel above the chatbox, with one instruction at a time | Lesson panel: "Whisperflow Landing · Step n of 28", a title and one or two plain sentences |
| Tabs appear when taught, and the new tab flashes | The interface starts with Settings and the health orb only. Quests, Inventory, Combat, Skills, Equipment and the run orb appear at their lessons and flash |
| A yellow hint arrow over the next person, object or tab, and on the minimap | Bobbing arrow over the quest target, the ferry, the chest, a tab or an orb, and a minimap arrow held to the rim when the target is off the map |
| Activity counter (n/2) | Tracker bar with a label ("Signs read 2 / 3", "Sacks carried 1 / 3") |
| Instructors repeat the current task when spoken to | Reminders: a person with no topic says a step-specific line |
| Recoverable failure, nothing lost in the tutorial | Protected fall: the player gets up at the Landing, keeps everything and sees a recovery note |
| Skip with confirmation | "Skip lessons" opens a confirmation; skipping opens every tab and keeps the journal |
| A warned point of no return, then a short travel scene | "Cross with Maelin?" warning, then the crossing cutscene. No walking on the barge |

What we did not take: Tutorial Island's stations, instructors, dialogue, the island itself, magic, prayer or a guide character. Each lesson is taught by a beat that The True Line already contains.

## 2. Teaching sequence (lesson → TL beat)

1. Camera (right-drag) and zoom, on arrival after the opening cutscene (Beat 0).
2. Walk: down the road into the stalled crossing (Beat 0).
3. Talk to Maelin and Hollis (Beat 1). 4. Quest journal (Beat 1 close).
5. Examine the false post (right-click, Examine) (Beat 2). 6. Inspect three signs, tracker 3/3 (Beat 2).
7. Follow the old line to the true post (hint arrow, minimap) (Beat 3).
8. Inventory (the stone). 9. Combat options and stances. 10. Fight the silt crawlers and the leech (Beat 4). 11. Clear the footing.
12. Skills tab and the first level-up. 13. Equip the crew hatchet (Beat 5). 14. Woodcutting: cut the stem.
15. Seat the post (a quiet discovery with no lesson text) (Beat 6). 16. Prove the line to Hollis (Beat 7).
17. Run orb and run energy. 18. Boar on the trail (combat with a roaming enemy) and 19. carry the sacks, tracker 3/3 (Beat 8). 20. Uphill.
21–24. Optional chain (Beat 9): harvest the boar, firewood, cook, eat.
25. Choose what to tell and what to keep (Beat 10). 26. The night camp, shown by cutscene, then feeding the camp.
27. Deposit chest: only if `banks[landing_deposit_chest].availability` allows (it does in the current data), optional.
28. Cross with Maelin: warning, crossing cutscene, far bank.

The order follows the RuneScape principle that each tool is taught where it is first needed, while keeping TL's beats in their written order. The only content reorder was to put the trail boar before the third sack (so the boar lesson comes before the carry ends).

## 3. Canon checks and access conditions

| Question | Source | Finding | Build |
| --- | --- | --- | --- |
| Does TL end with Maelin taking the player across? | `04_CONTENT_PRODUCTION/Quests/Caelmor_Lowmark_Quest_The_True_Line.md`; cast doc `Caelmor_Lowmark_The_True_Line_Cast_and_Dialogue.md` L580 ("Crossing open (default)") | Yes | Outbound crossing opens when the quest is complete |
| Where does the far bank land? | `04_CONTENT_PRODUCTION/Zones/Caelmor_Lowmark_Terrain_Narrative_Conflict_Register.md` TC-13 (L152, L285) | Not map-verified | Provisional: route far end, the start of the Brookhollow road |
| Does *Night Ferry* need the Landing? | `Caelmor_Lowmark_Side_Quests_Settlements_and_Combat.md` L18, L729-761 | No. It is set at Greyharrow Reach (P19) after MQ2 | No access entry |
| Does MQ12 need the Landing? | `Caelmor_Lowmark_Main_Act_III.md` L790-798, L831, L840 (Beat 4 "Whisperflow at Dusk" and after) | Yes, from Beat 4, and the Landing stays reachable after MQ12 | Access entry `mq12_whisperflow_at_dusk`: live once `lowmark.main.12_river_remains` exists in content |
| ME01 and ME08 | `Caelmor_Lowmark_Side_Quests_Discovery_and_Memory.md` L1505-1516, L1590-1600 | Set at the Landing, unlocked "after MQ1" | Reserved entries (`requiresContent`), closed. **Director ruling needed**: as written they reopen the Landing right after the tutorial |
| MQ2 barks at Whisperflow | `Caelmor_Lowmark_Main_Act_I.md` L162, L339 | Barks at the Landing after MQ1 | Reserved entry, closed. Same ruling needed |
| Lighting | Director ruling 23 Dec 2026 (`research/Foundational_Milestone_Plan.md`) | Quest atmosphere only in cutscenes | `nightcamp` and `firstlight` presets used only during scenes |

`tools/validate.py` prints each access entry and its state. Today all four are "reserved (content not built, stays closed)", so after The True Line the Landing is closed.

## 4. Narrative proposals (not canon)

All new player-facing words are proposals for the Director and the narrative owner. None is promoted to canon.

* **Lesson texts** (28 steps, skip prompt, recovery note): instruction voice, plain and short, in second person. They name Caelmor things (the false post, the true line, Maelin, Hollis) and never RuneScape terms.
* **Reminders** (8): conditional lines for Maelin, Hollis, Wynn and Maelin at the camp. Three reuse cast-doc lines (D1.43, D5.06, D5.08, D8 and "Reads open today. Get in." from L580). The others are new and in the speakers' established voice.
* **Cutscene captions**: the arrival scene uses the Beat 0 argument lines (D0) from the cast doc; the nightfall scene uses Ansel's lines; first light and the crossings use short new captions.
* **Crossing texts**: "Cross with Maelin?" warning, "Maelin takes people across from the ferry steps.", "Maelin is not taking anyone back across today.", and the landing notices.
* **Player-facing replacements** for developer strings (`Host/Presentation.cs Friendly`, client chat and skills panel).

## 5. Removed developer-facing shortcuts

Walking the ferry lane is refused (it was a free walk to the far bank). The onboarding uses no timers: every step, reminder and scene opens on a quest stage, a flag or something the player did, and the night and first light are shown only in scenes triggered by quest flags. Host feedback such as "Cannot do that here yet" now reads as player text. Debug lists stay behind `?debug` only.

## 6. WS5 playtest fixes: reference notes (24 December 2026)

Checked against the same sources (runescape.wiki *Tutorial_Island*, oldschool.runescape.wiki *Tutorial Island*, *Quest journal*, *Chatbox*, *Run energy*) for structure only:

* **Hint arrow from object to object.** Tutorial Island moves its arrow to each object in turn and then to where the item is used. The carry step now points at the next load, then at a marked drop zone.
* **Journal.** The pre-EoC quest journal lists what is done struck through and the current task in plain text. The Caelmor journal does the same from the stage objectives.
* **Chatbox echo.** Spoken lines also appear in the chatbox. Caelmor writes each line once there.
* **First fight.** Tutorial Island's first melee fight is one rat at a time in a pen. The footing creatures now come one after another and do not engage on their own during the tutorial.
* **Run.** Running is taught early, next to walking. Caelmor keeps its own 60 s refill.
* **Menus and hover.** Top-left hover text and the right-click menu follow whatever is under the cursor. Caelmor uses generous pick volumes per kind.

Every word, value and place stays Caelmor's.
