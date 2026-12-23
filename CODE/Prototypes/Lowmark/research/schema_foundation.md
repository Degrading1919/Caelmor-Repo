# Schema foundation: fields for the combat and progression milestone (23 December 2026)

**For:** the agents who build the stat resolver, equipment, banking, quest rewards, death packs and the client panels. **Schema:** `DESIGNS/Templates & Schemas/GameplayContent.schema.json`. Every addition is an **optional** field or definition, so every existing document still validates. **Data:** `04_CONTENT_PRODUCTION/Quests/LowmarkGameplay.json`; per-value sources are in `content_sources_ws_foundation.md`. **Check:** `py tools/validate.py` runs the schema and then new cross-reference rules (one skill per style, a single defence skill and a single vitality skill, stance shares summing to 1, equip-slot consistency, ammunition families, `afterStage` ids, step awards only on the tutorial quest, bank and death references).

The existing GameplayContent schema was extended because every consumer (`validate.py`, `CODE/Build-And-Validate.ps1`, the host, the Unity fixture) already loads that one file. A separate schema would split one document across two contracts. `System.Text.Json` and Unity's `JsonUtility` ignore unknown members, so no C# DTO had to change for the data to load. Add DTO fields (`CODE/Systems/Gameplay/GameplayContent.cs`) when a system starts reading them.

## Where each field lives

| Path | Meaning | Reader (next) |
|---|---|---|
| `skills[].combatRole` = `style` / `defence` / `vitality`; `skills[].style` = `melee` / `ranged` / `magic` | Option B (D1). Find skills by role, never by id | Stat resolver, combat level, Skills tab |
| `combat.healthBase`, `healthPerVitalityLevel` | Max HP = base + per-level × (Vitality − 1) | Resolver, HP orb. Replaces `tuning.health` once the resolver lands |
| `combat.levelOffset`, `bonusOffset`, `maxHitDivisor`, `minimumHit` | Attack rating = (level + levelOffset) × (bonus + bonusOffset); defence rating likewise; max hit = floor(that product / divisor), at least minimumHit; damage is uniform 1..max | Resolver |
| `combat.xpPerDamage`, `vitalityXpPerDamage`, `stances[]` (`styleShare`, `defenceShare`, `defenceBonus`) | XP split per damage point (D5) | Resolver. Replaces `HostMeleeXp`'s 1 per damage |
| `combat.combatLevel` | floor((Defence + Vitality) / 4 + best style / 2), capped at 99 | Replaces `Presentation.CombatLevel` and `EnemyLevel` |
| `combat.questVitalityShare` | Vitality gets this share of `combat` quest XP on top | Quest rewards |
| `items[].equipment` | `slot` (`main_hand`, `off_hand`, `head`, `body`, `legs`, `hands`, `feet`, `ammunition`), `style`, `attackTicks` (0.1 s ticks), `reach` (m), `accuracy` / `power` / `defence` (per-style bonus objects; an absent style is 0; negative values allowed), `ammunition` (the family a weapon fires) and `ammunitionFamily` (an ammunition item's family), `requirements[]` (skill and level to wield) | Equipment server and tab |
| `items[].stackable` | D7. Absent means false. Every item stacks in the bank regardless | Bag slots (`Resident.SyncSlots`), bank |
| `items[].value` | Value units (Money and Market Foundation §2). Absent means not valued yet | Death keep-3 ranking. Unvalued items rank last; see the gaps |
| `items[].examine`, `targets[].examine` | Examine text (E1) | Host `Presentation`, replacing `presentation.json` items and targets |
| `enemies[].stats` | `level`, `vitality` (health under the model), `maxHit`, `attackTicks`, `style`, optional `attackLevel` / `defenceLevel` (default `level`), `accuracy` / `defence` per style | Resolver. **Legacy `health`, `damage`, `windup`, `cooldown` are unchanged and still drive the current host.** When the resolver switches, use `stats.vitality` as health and `stats.attackTicks` as the interval; keep `windup` as the readable tell |
| `enemies[].behaviour` | `role` (`passive` / `aggressive` / `defensive`), `roamHalfSize`, `threatRadius`, `maxRange` (from spawn), `unreachableTicks` (anti-safe-spot leash) | `Host/Encounters.cs`. Replaces `RoleOf` (keyed on target names) and the constants at L55–L57 |
| `quests[].questPoints`, `quests[].xpRewards[]` (`skill`, `amount`, optional `afterStage`) | D6. `skill: "combat"` means the player's chosen combat skill (Melee, Ranged, Magic or Defence) plus the Vitality share. `afterStage` pays when that stage completes (tutorial only); otherwise payment is on completion | Quest completion in `GameplaySession`; completion scroll |
| `quests[].presentation` | `description`, `startHint`, `rewards[]`, `source` (E1) | Quest list. Replaces `presentation.json` quests |
| `tutorial` | `quest`, `location`, `completeFlag` | Bank availability, death protection |
| `banks[]` | `id`, `location` (world location id), `kind` (`bank` / `deposit_chest`), `name`, optional `target`, `availability` (`always` / `afterTutorial` / `duringAndAfterTutorial`), optional `all` / `none` flags | Banking. **The Landing chest's timing is the single switch `banks[landing_deposit_chest].availability`.** No target exists yet; place one per location when the bank NPC or object is authored |
| `bankRules` | `capacity`, `allItemsStack`, `sharedInCoop`, `fees`, `withdrawAmounts` | Banking |
| `death` | `keepMostValuable`, `questItemsAlwaysKept`, `keepEquipped`, `stackCountsAsOne` (unset; decide when packs are built), `packOwnerOnly`, `packPlayTicks`, `packAtEncounterEntrance`, `unclaimed`, `recoveryFeeFreeBelowValue` and `recoveryFeePercent` (unset), `protections[]` (`when`: `tutorialIncompleteInLocation` / `tutorialActive`; `recoverAt` target) | Death packs. D12: no duplication or permanent loss across repeated deaths, disconnections, equipment, stacks or recovery transactions |

Action XP stays in the existing `actions[].xp`. The calibrated values in CPF §2.3 were **not** applied, because `CODE/Validation/GameplayIntegrationFixture.cs` asserts 22 Woodcutting and 28 Cooking/Hunting (L54, L88, L213). The Systems Engineer should update the fixture and the values together. The corrected quest-XP ledger does not depend on them.

## Save version 2 (D13)

`Host/SaveV2.cs`, `Host/Resident.cs` (Checkpoint `v`, `content`, `stageIds`), `Host/Content.cs`:

- **Identity** is `content id @ schema version` (`lowmark_playable@1`), not a SHA-256 of the raw file. **Layout** hashes placement only (target and respawn positions), so a text edit does not relocate anyone.
- **On load** (`SaveV2.Migrate`, before `GameplaySession.ValidateSave`), progress is re-keyed by id. Skills, quests, enemies, actions, hazards, flocks, presentations and counters are matched by id. New entries start fresh. Removed transient state is dropped, and values are clamped to the current limits. Flags no content reads are dropped. The quest stage is stored as the current stage **id** (`stageIds`, with `#complete` for done) and mapped back to an index. v1 saves keep their index, and the session's history check confirms it.
- **Refused cleanly** (the join fails with `save refused: <reason>`; the file is not touched): a different content id or schema version; a newer save format; a held item that no longer exists; a skill with XP that no longer exists; a quest in progress that was removed; a current stage id that is gone; anything `ValidateSave` rejects afterwards.
- **Backup:** `Host.Main` calls `SaveV2.Backup(root)` before anything else. It copies every pre-v2 `*.save` (and its `.previous`) to `.work/save-backups/<UTC stamp>/<run>/` and verifies the copy byte for byte. A marker file (`.save-v1-backup.json`) prevents copying the same set again.
- **Kept fields:** quest flags and stages, bag, XP, health, profile, slots, energy, run, retaliate, position. Profile and the WS fields ride on the record (`with`).
- **Adding equipment, bank, quest points or death packs to the save:** add optional fields to `Checkpoint` (or to `GameplaySave` through the Systems Engineer), keyed by item id, never by position. Default them in `Migrate`. Keep `Format = 2` while every change stays additive; bump it only for a change that older hosts must refuse.

Proof: `py tools/saveproof.py` (headless, `TRIAL_RUN=test`, one host process per content variant). Results are in the hand-off report.

## Open gaps (not invented)

1. **Missing items:** dedicated melee weapons and heavy armour (Keeper's Blade and Bridgewarden Harness paths, CPF §4.1 L218); an emberglass practice focus for Magic (CPF §5.2 L289, a [PROPOSAL] item); practitioner's cloth (future Tailoring); off-hand, head, legs, hands and feet pieces beyond `fletchers_bracer`. `fletchers_bracer`, `field_quiver`, `light_crossbow`, the bolts and the steel knife exist in the economy, but CPF gives no bonuses for them, so they were not added.
2. **Values:** no reference value for `crew_hatchet` or any equipment or ammunition. The money foundation prices materials only. The keep-3 rule needs equipment values from economy tuning.
3. **Food:** the CPF §3.2 heal rescale and the `cook_meat` recipe defect (L199) are not applied, because they change gameplay now. `fowl_stew` is still not an economy item.
4. **Recovery fee** threshold and percentage, and `stackCountsAsOne`: CPF states principles only.
5. **Silt Swimmer interval:** CPF §1.5 gives 5.0 s, but today's windup plus cooldown is 3.8 s (as it is for the skitter). The data uses CPF's 50 ticks; confirm in playtest.
6. **Enemy accuracy bonuses:** none are given in CPF, so they are absent (0).
7. **Unity copy** `UNITY/Assets/_Project/Content/Resources/LowmarkGameplay.json` was not updated (no Unity duplication).
8. **Presentation transition:** the host still reads `Host/presentation.json`. The note in that file tells the Systems Engineer to read the content fields first, then delete the duplicated blocks.
