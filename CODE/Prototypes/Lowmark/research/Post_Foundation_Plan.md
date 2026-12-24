# Caelmor plan after the foundational milestone

**Date:** 24 December 2026 · **For:** Collin (Creative Director) · **Status:** proposal. Nothing here changes canon or approved values.

This is the dependency-ordered plan the gap-audit ruling (23 Dec, 19:28Z) asked for once the foundational milestone was done. It covers what is still open in the RuneScape gap audit (project file `reports/Caelmor_RuneScape_Gap_Audit.md`). Each step is marked **Needs your decision** or **Autonomous** (delegated under AGENTS.md: routine technical choices, tuning, bounded content details).

## Where the milestone left things

These are built and verified on `main` (bb76693, 3cb3d48, ea8c445). Verification covers the automated checks plus two blind playtests: the first scored 5/10, the second 6.5/10, and both runs of the second reached Brookhollow.

**Done:**
- A1 stat model.
- A3 recoverable death.
- A7 quest points and fixed quest XP.
- A8 early XP: the first level-up comes in the first fight.
- B1 banking.
- B6 regeneration.
- B7 level-up feedback.
- C4 save identity.
- Basic equipment.
- Unreachable-enemy leash (part of A2).

**Partly done:**
- **A5 timed triggers:** the Landing and The True Line now use narrative triggers; the 19 timed triggers in other regions remain.
- **A6 map and icons:** quest flags are on the minimap, but there is no world map or service icons yet.
- **A4 Landing content:** ruled 24 Dec (14:43Z). The Landing is open by the ferry after The True Line, so ME01, ME08 and the Act I/MQ2 barks stay where their documents put them. Authoring those events is still to do.

**Provisional:**
- The training boars, now three, live as wildlife in a field margin off the Brookhollow road (spot ruled 24 Dec; coordinates provisional).
- The deposit chest is taught in the tutorial (ruled 24 Dec).

Both are listed in `PROVISIONAL.md`.

## Decisions waiting on you now

| # | Decision | Why it blocks | Recommendation |
|---|---|---|---|
| P1 | Approve the foundational experience (play the Landing to Brookhollow) | Your brief holds every new settlement until you do | Play it once with lessons and once skipped |
| P2 | Where ME01, ME08 and the Act I "after MQ1" barks live (A4) | **Ruled 24 Dec:** at the Landing, which stays reachable after the tutorial | Done: access entry `landing_after_true_line` |
| P3 | Teach the deposit chest in the tutorial, or open it only after | **Ruled 24 Dec:** teach it | Done: step 21 of 28 |
| P4 | Keep, move or remove the Brookhollow verge training spot | **Ruled 24 Dec:** keep, as wildlife away from the road | Done: three boars in a field margin near the west gate |

## Stage 1. Finish the core loop (next, about 1–2 weeks of agent time)

1. **Autonomous:** fix the remaining blind-playtest items:
   - "Cook" offered before it can be done.
   - The lessons-off task wording after Witness.
   - A visual check of the new camera cutaway at roofs.
2. **Autonomous:** world map panel and service and quest-start minimap icons (A6, already ruled), using pre-EoC RuneScape's map and icon conventions in Caelmor art.
3. **Autonomous:** a third blind playtest of the whole Landing-to-Brookhollow route. Target 7.5/10 or better before you play.
4. **Needs your decision:** P1–P4 above.

## Stage 2. Before the next settlement (after P1)

Order follows dependencies: currency feeds shops, which feed drops and stacking, and all of that feeds the economy bridge.

1. **Needs your decision:**
   - The currency's name and look, and whether coins stack (B2, B4).
   - Stack sizes and the ammo slot for Ranged (B4).
   - The bag size: 24 slots is provisional, RuneScape uses 28.
2. **Autonomous once ruled:** shop interface and buy/sell ops on the approved money and market foundation (B2); drop tables and ground items (B5, E3).
3. **Autonomous:** connect the playable to the approved economy data (102 items, 14 skills) and bring up the skills that are approved but not trainable yet (Mining, Smithing, Fletching, Leatherworking, Ranged) (B3).
4. **Autonomous:** give townsfolk names, examine lines and idle chat (B11).
5. **Needs your decision:** the quest depth template (C1). I'd propose it from The True Line's patterns: restating the current step, reacting to a wrong item, re-issuing lost items, first-person journal. You approve the template once, and the pass over each region is then autonomous.
6. **Needs your decision:** each of the 19 timed triggers becomes either a cutscene, a "wait until dusk" interaction or an untimed trigger (A5). I'd propose a per-trigger table for you to sign off in one go.

## Stage 3. Combat depth and magic

1. **Needs your decision:** the dedicated elemental magic review (D10): which elements, water beyond support, earth's place, and regional attitudes. Nothing about Magic is built until then.
2. **Autonomous after that review:** stage 1 of Magic, with accessible casting materials and an economic viability check against Melee and Ranged (D9).
3. **Needs your decision:** how the authored dodge-and-telegraph enemy families in Thornfell, Mire and Emberholt blend with stat combat (A2). I'd propose stat combat as the base, with telegraphs kept for named bosses.
4. **Needs your decision:** special attacks (B13). Phase 1.3 already allows them; the open question is whether to build them now.
5. **Autonomous:** values for the rest of the gear, plus arrow recovery and keeper-fee content.

## Stage 4. Before regions connect

1. **Needs your decision:** transport (B9), grounded travel such as ferries, carts and barges, and whether magic teleports exist at all.
2. **Autonomous:** floors and climbing navigation (B8), using the approved Emberholt rule of ladders before interactions before ramps.
3. **Needs your decision:** a music design and a music unlock list (B10).
4. **Needs your decision:**
   - Retiring Unity, or keeping it as the production baseline (C2).
   - Updating the roadmap to the runtime that is actually being built (C3).

   Both are foundational, so they are yours.
5. **Needs your decision before any outside playtest:** accounts and social features (B12) and paid hosting.

## Measures still owed

- Frame rate on the Radeon 780M with the new figures; Landing draw calls are about 950.
- Live socket tests of the bank, equipment and death operations from the browser. Proofs cover them on the host.
- The Animation and Audio paragraphs in FRAMEWORK.md.
