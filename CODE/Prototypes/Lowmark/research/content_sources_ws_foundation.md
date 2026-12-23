# Content sources: combat and progression foundation data (23 December 2026)

**Author:** Schema & Content Engineer. **Covers:** every value added to `04_CONTENT_PRODUCTION/Quests/LowmarkGameplay.json` for the foundation milestone. **Authority:** the Director's rulings in `00_ADMIN/Reference/Caelmor_Combat_and_Progression_Foundation_Proposal.md` §10 (L445–L456). All combat constants, enemy numbers, item bonuses and individual rewards are **provisional**. The Director ruled that they calibrate by playtest (§10 L447).

Abbreviations: **CPF** is the proposal above. **MMF** is `DESIGNS/Economy Design/Caelmor_Lowmark_Money_and_Market_Foundation.md`. **ENC** is `04_CONTENT_PRODUCTION/Enemies/Caelmor_Lowmark_Encounter_and_Enemy_Requirements.md`. **PROV** is `CODE/Prototypes/Lowmark/PROVISIONAL.md`. **TL** is `04_CONTENT_PRODUCTION/Quests/Caelmor_Lowmark_Quest_The_True_Line.md`. **PRES** is `CODE/Prototypes/Lowmark/Host/presentation.json` (WS1 text, whose own sources are in `.work/ws1/content-sources.md`).

**RuneScape research (pre-EoC, consulted through CPF §1.2 L30, §4.3 L255, §6.1 L339 and §7.1 L372).** Caelmor takes these structures: style chooses the XP; a health skill grows by fighting; worn-item bonuses go into attack and defence rolls; the bank stacks everything; quest points come with fixed quest XP; on death you keep three items and the rest go to a grave. No RuneScape constant, name or item is used.

## Skills (D1, D14)

| Value | Source |
|---|---|
| New skills `ranged`, `magic`, `defence`, `vitality`; names "Ranged", "Magic", "Defence", "Vitality" | CPF §1.3 L39 (option B); D1 approved, §10 L447; D14 "Vitality", L441, L447 |
| `combatRole` and `style` on `melee` and the new skills | CPF §1.3 L39 (each style skill sets accuracy and power; Defence is shared; Vitality is health) |
| Thresholds equal to the existing skills' table | `04_CONTENT_PRODUCTION/Economy/CREATIVE_DIRECTOR_BALANCE_DECISIONS.md` (cited at CPF L20: one 99-level table for every skill) |

## Combat block (D2, D4, D5)

| Field | Value | Source |
|---|---|---|
| `healthBase`, `healthPerVitalityLevel` | 40, 4 | CPF §1.4 L48 |
| `levelOffset`, `bonusOffset` | 9, 40 | CPF §1.4 L49–L50, L52 |
| `maxHitDivisor`, `minimumHit` | 100, 1 | CPF §1.4 L52–L53 |
| `xpPerDamage`, `vitalityXpPerDamage` | 5, 2.5 | CPF §1.4 L58; D5 architecture approved, §10 L449 |
| `questVitalityShare` | 0.5 | CPF §6.2 L346 |
| `combatLevel` divisors 4 and 2, cap 99 | | CPF §1.4 L57; D4, L431 |
| Stances Focused (1 / 0) and Guarded (0.5 / 0.5, +4 defence) | | CPF §1.4 L56 |
| `magicCastXp` | not set | CPF L58 gives no value. It waits for Magic M1 (D10) |

## Items

| Item | Field | Value | Source |
|---|---|---|---|
| `common_timber` | value | 3 | MMF §2 L24 (ordinary-wood unit, trade reference) |
| `game_meat`, `dried_game_strips`, `raw_fowl`, `fowl_stew` | value | 3 | MMF §2 L23 (edible unit) |
| `tannin_rich_bark` | value | 7 | MMF §2 L25 |
| `payment` | value | 1 | MMF L8: neutral value units. One payment unit is one value unit |
| `crew_hatchet` | value | 33 | Material reference: one plain carbon steel stock (MMF §2 L33, trade reference 30) plus one ordinary-wood unit for the haft (MMF §2 L24, 3). Equipment sells at or below 60–75% of this (MMF L100), so it is not a money route. Added 23 Dec (Systems Engineer, for the lead) so the D12 keep-3 rule ranks the player's only weapon above timber and bark. `iron_axe`, `steel_axe` and the other gear still have no value and rank last |
| `payment`, `iron_arrows`, `emberstone_shard` | stackable | true | D7, CPF L434 (currency, ammunition, casting media); §4.2 L247 |
| All other items | stackable | false | Same. Small materials stay unstacked until D7 is widened |
| `crew_hatchet` | main hand, Melee, 22 ticks, accuracy +5, power +10 | | CPF §4.2 L238; tool-weapon interim, §4.4 L261 |
| `iron_knife` (new in content) | main hand, Melee, 18 ticks, +8 / +6 | | CPF L239. Approved economy item: `interchange/mining_smithing.json` L197 |
| `iron_axe` (new) | main hand, Melee, 24 ticks, +6 / +14 | | CPF L240; `mining_smithing.json` L231 |
| `steel_axe` (new) | main hand, Melee, 24 ticks, +12 / +24, Melee 10 to wield | | CPF L241; `mining_smithing.json` L347. The interval is not given at CPF L241, so it copies the iron axe's 24 ticks (CPF L54: "standard 22–24") |
| `hunting_bow` (new) | main hand, Ranged, 24 ticks, 7 m reach, Ranged accuracy +10, fires `arrow` | | CPF L242; `woodcutting_fletching.json` L190 |
| `iron_arrows` (new) | ammunition, family `arrow`, Ranged power +10 | | CPF L242; `woodcutting_fletching.json` L307 |
| `hide_jerkin` (new) | body, defence +8 Melee / +10 Ranged / +12 Magic | | CPF L243; `hunting_cooking_leatherworking.json` L514 |
| `emberstone_shard` (new) | stackable casting medium; no equip data | | D9 approved in principle, §10 L450; CPF §5.2 L288; `mining_smithing.json` L118 |
| Names of new items | | | `display_name` in each interchange entry above |
| `examine` on the original 11 items | | | PRES L14–L24, verbatim |
| `examine` on new items | | | The interchange `description` of each item (lines above) |

No item was invented. `heal` values are unchanged; see the gaps below.

## Targets

`examine` on all 99 targets comes verbatim from PRES L43–L141. The host keeps its fallback by kind (PRES `kinds`, L26–L41) for future targets; that stays host data.

## Enemies

`stats` (CPF §1.5 L76–L82; interpretation at L74: attack and defence levels default to level; style Melee for every Lowmark family today):

| Family (target name) | Instances | level | vitality | maxHit | attackTicks | defence (all styles) |
|---|---|---:|---:|---:|---:|---:|
| Silt Swimmer | silt1–3, wreck1–2 | 2 | 8 | 2 | 50 | 0 |
| River Leech | leech, wreck3, FK_leech | 1 | 6 | 2 | 42 | 0 |
| River Skitter | BW_skitter1–5 | 1 | 4 | 1 | 38 | 0 |
| Marsh Fen Goose | goose1–2, FK_goose1–2 | 3 | 12 | 2 | 40 | 4 |
| Furrow Boar | boar, wild_boar | 5 | 20 | 4 | 45 | 8 |

The legacy `health` and `damage` fields are **unchanged**. The current host still fights with them, and the brief says combat behaviour must not change yet. The stat resolver reads `stats`.

`behaviour` (roles from ENC; ranges from PROV L48–L51, the values the WS2 host already uses in `Host/Encounters.cs` L55–L57):

| Family | role | Source | threatRadius | maxRange | roamHalfSize |
|---|---|---|---|---|---|
| Shallows vermin (swimmer, leech, skitter) | aggressive | ENC L95, L137 | authored leash | leash + 8 | 2.5 |
| Marsh Fen Goose | defensive | ENC L273 | range + 0.5 | leash + 1 | 1.5 |
| Furrow Boar | passive | ENC L272 | 0 | leash + 10 | 4 |

`unreachableTicks` 30 is the WS2 rule "target out of reach 3 s also leashes" (PROV L50; `Host/Encounters.cs` L48 `LostLimit=30`). It is the anti-safe-spot rule the Director asked for (§10 L456).

## Quests (D6)

| Quest | questPoints | xpRewards | Source |
|---|---:|---|---|
| The True Line | 1 | combat 2,250 after `S04_clear_footing`; combat 2,550 on completion; woodcutting 2,250 on completion | CPF §6.3 L356 as **corrected below** |
| The Bank Walk | 1 | woodcutting 2,200; combat 1,000 | CPF L357 |
| The Flood Kitchen | 1 | cooking 2,200; hunting 2,200 | CPF L358 |

`presentation` (description, startHint, rewards, source) for each quest is verbatim from PRES L144–L161.

**Ledger correction (D5 asks for it, §10 L449).** CPF §2.4 L154 claims "Melee level 2 at the first fight" from a 2,000 beat award. Level 2 needs 2,224 XP. The first group (three Silt Swimmers and a Leech) has 3 × 8 + 6 = 30 health. Under the Focused stance that is 150 Melee XP, and under Guarded only 75. So 2,000 + 150 = 2,150 is short, and the claim was wrong. Level 3 needs 4,779. CPF's 4,500 total, plus 250 XP from the first group and the boar, comes to 4,750, which is also short. Woodcutting's 2,000 plus the current stem XP of 22 is 2,022, short of 2,224. The corrected values do not depend on damage dealt, stance or action-XP calibration:

| Moment | XP | Level |
|---|---|---|
| First fight (step award) | 2,250 to the chosen combat skill, plus 1,125 to Vitality | Combat skill 2 even with zero damage dealt |
| True Line complete | Combat total 4,800 (≥ 4,779); Vitality 2,400 plus 2.5 per damage | Combat skill 3, Vitality 2 (HP 44) |
| True Line complete | Woodcutting 2,250, plus 22 for the stem (260 once §2.3 lands) | Woodcutting 2 |

The True Line total rises from 6,500 to 7,050 XP. Individual rewards remain calibration (§10 L447).

## Banks, tutorial and death

| Field | Value | Source |
|---|---|---|
| `tutorial` | quest `lowmark.main.01_true_line`, location `whisperflow`, complete flag `quest_done` | TL `S10_night` needs `quest_done` (content); the Landing is the tutorial, CPF §7.2 L383 |
| `banks` | Brookhollow river-crew store and Greyharrow quay counting-house (`availability: always`); Landing deposit chest (`availability: afterTutorial`) | CPF §4.3 L253; D8, L435. The names are CPF's own descriptions. Final in-world names are delegated (L253) |
| Landing chest switch | `banks[landing_deposit_chest].availability` is the single switch: `afterTutorial` now, or `duringAndAfterTutorial` / `always` if the Director changes it | Coordinator instruction, 23 Dec |
| `bankRules` | capacity 400, every item stacks, not shared in co-op, no fees, withdraw 1 / 5 (X and All are interface) | CPF §4.3 L254–L255; MMF §8 (no rent or fees, cited at CPF L222) |
| `death.keepMostValuable` 3, `questItemsAlwaysKept` true | | CPF §7.2 L378; D12, §10 L453 |
| `packOwnerOnly` true, `packPlayTicks` 9000 (15 min of play at 0.1 s), timer paused offline | | CPF L379 |
| `packAtEncounterEntrance` true | | CPF L381 |
| `unclaimed: recovery_keeper` | | CPF L380 |
| `keepEquipped` true (worn items compete for the three kept slots) | | RuneScape's Items Kept on Death (CPF L372) counts worn items. Delegated detail; D12 requires that equipment can never be lost permanently |
| `protections`: Landing before completion, and The True Line in progress; recover at `fire` | | CPF §7.2 L383 ("recover at the crew fire"); D12 tutorial protection |
| Recovery fee amounts | not set | CPF L380 gives the principle only; see the gaps below |
