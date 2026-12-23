# Foundation host contract: stats, progression, gear, bank, death (additive to WS1 v1 and WS2)

Owner: Systems Engineer (foundation). Reader: client engineer. Status: **being implemented** (this file is
updated as pieces land; the bottom section lists what is verified). Every field and op below is additive:
WS1/WS2 fields keep their meaning. Input shape unchanged: `{n, op, key, x, z, a}`; unknown fields still rejected.
Values come from `04_CONTENT_PRODUCTION/Quests/LowmarkGameplay.json` (combat, items[].equipment, enemies[].stats,
quests[].xpRewards, banks, death). Approved model: CPF §10 (D1-D8, D12, D14).

## 1. Ops (client to host)

| op | key | x / z | Effect |
|---|---|---|---|
| `equip` | item id | - | Wield/wear from the bag (RS "Wield"/"Wear"). Refused with a notice when a requirement is unmet ("You need Melee level 10 to wield the Steel Axe."). The item in that slot goes back to the bag. Ammunition moves the whole stack. A bow needs matching ammunition to fire, not to wield. |
| `unequip` | slot name (`main_hand` `off_hand` `head` `body` `legs` `hands` `feet` `ammunition`) or item id | - | Back to the bag ("Remove"). |
| `stance` | `focused` / `guarded` | - | Combat tab stance (`cat.combat.stances`). Persists. |
| `questskill` | skill id with `role` `style` or `defence` | - | Which skill receives "combat" quest XP. Default: the wielded weapon's style skill (Melee unarmed). Persists. |
| `bank` | bank id (`cat.banks[].id`) | - | Walk to the bank point and open it (like Talk-to). `v.bank` appears while open and in reach. Refused when the bank is not available (Landing chest before The True Line). |
| `deposit` | item id, or `*bag`, or `*worn` | `x` = count (0 = all) | Bag (or worn items) into the bank. Every item stacks in the bank. Works at a deposit chest. |
| `withdraw` | item id | `x` = count (0 = all) | Bank into the bag. Refused at a deposit chest (deposit only, as RS deposit boxes). |
| `closebank` | - | - | Closes the bank view. Moving away also closes it. |
| `pack` | pack id (`v.packs[].id`) | - | Walk to your own recovery pack and take everything back. |
| `reclaim` | keeper id (`keeper:<id>` in `near`) | - | Walk to a recovery keeper and take back everything it holds for you (no fee yet; content leaves the fee unset). |
| `eat` | item id | - | Unchanged, plus: one food per 1.8 s and eating delays your next attack by 1.2 s. |

## 2. Frame fields (top level)

| field | type | sent | meaning |
|---|---|---|---|
| `hp` | [cur, max] | change, refresh | **max now scales with Vitality**: `combat.healthBase + healthPerVitalityLevel x (Vitality - 1)` (40 at level 1). |
| `lv` | [[skillId, level], ...] | the tick it happens | Level-ups this tick. Show the banner/chime/chat line (CPF §2.5). |
| `cl` | int | change, refresh | Your combat level (floor((Defence+Vitality)/4 + best style/2), cap 99). A change is the separate "combat level" notice. |
| `xp` | [[skillId, amount], ...] | the tick it happens | XP gained this tick (XP drops). |
| `qc` | {id, name, qp, xp:[[skillId, amount]], rewards:[text]} | the tick a quest completes | Quest-complete scroll. |
| `hits` | unchanged | | Combat now uses the stat model: a miss is `[...,0,"miss"]`, a hit is always at least 1. |
| `en` | unchanged | | `max` is the enemy's `stats.vitality`. |

## 3. View additions (`v`)

- `me` gains `cb` (combat level, formula above; was the Melee level), `stance`, `qskill`, `qp` (quest points),
  `style` (`melee`/`ranged`/`magic`), `reach` (m), `speed` (attack interval in 0.1 s ticks), `food` (ticks until you can eat again).
- `gear = {slot: {id, count}}` (count > 1 only for ammunition). Was always `{}`.
- `bonus = {accuracy:{melee,ranged,magic}, power:{...}, defence:{...}}`: worn totals, the stance defence bonus included.
- `bank` (while open, within 2.3 m of its point): `{id, name, kind, items:[{id,count}], used, capacity, withdraw:bool}`.
- `packs = [{id, x, z, left, items:[{id,count}]}]`: your own recovery packs (`left` = play ticks before it moves to the keeper; the timer pauses while you are offline). Only you ever see them.
- `keeper = [{id,count}]`: items a recovery keeper holds for you (empty array when none).
- `near[]` gains pseudo-entities: banks `{id:"bank:<bankId>", kind:"bank", name, x, z, opts:[{o:"Bank",op:"bank",key:<bankId>}, Examine]}`,
  your packs `{id:"pack:<n>", kind:"pack", opts:[{o:"Take-all",op:"pack",key:"pack:<n>"}]}`,
  keepers `{id:"keeper:<regionId>", kind:"keeper", opts:[{o:"Reclaim",op:"reclaim",key:...}]}` (only while it holds something for you).
  Enemy `lvl` is now the enemy's `stats.level`.

## 4. Catalogue additions (`cat`)

- `skills[]` gains `role` (`style`/`defence`/`vitality` or absent) and `style`.
- `items[id]` gains `stack` (bool), `value` (or null), `eq` (null or `{slot, style, ticks, reach, acc, pow, def, ammo, family, req:[{skill,level}]}`);
  `opts` gains "Wield" (main/off hand) or "Wear" (other slots) before Examine.
- `gear = {provisional:false, slots:[...]}` (content slots).
- `combat = {stances:[{id,name,styleShare,defenceShare,defenceBonus}], cap, healthBase, healthPerVitalityLevel}`.
- `banks = [{id, name, kind, location}]`.
- `quests[]` gains `qp` and `xp:[{skill, amount, afterStage?}]`.

## 5. Rules the client can rely on

- Hit chance: attack roll 0..A against defence roll 0..D; hit if higher. A = (style level + 9) x (accuracy + 40);
  D = (Defence level + 9) x (defence vs that style + stance bonus + 40). Max hit = floor((style level + 9) x (power + 40) / 100), min 1.
  Damage uniform 1..max. Enemies: content `stats` (attack/defence level default to `level`).
- Combat XP per damage: 5 split by stance (Focused all to the style skill; Guarded half style, half Defence) plus 2.5 to Vitality.
- Regeneration: none in combat; after 8 s with no damage dealt or taken, full health in about 4 minutes.
- Death outside the tutorial: you keep quest items and your 3 most valuable items (worn items count); the rest go to a pack where you fell,
  yours alone, for 15 minutes of play time; then to a recovery keeper at the respawn point. Nothing is ever deleted.
  During The True Line, or in the Landing before it is complete, you keep everything.

## Status (host side, 23 Dec, end of session)
Implemented and built to .work/sys/bin. Every op above runs through Link.Receive in the bench proofs (bench foundation: 68/68 checks, including 3,000 random bank and equipment ops over 6 reconnects). Not socket-tested on a live port.
Death notice in the tutorial now reads: "You recovered at the crew fire. While you learn the Landing, you keep everything you carry."

## Additions (23 Dec, late)
- Wire fix: the catalogue, the view and frames are now serialised with `Content.Json` (IncludeFields). `cat.combat.stances`, `cat.items[id].eq.acc/pow/def/req` and the view's `bonus` were going out as `{}` and are now filled.
- Frame `dd` (sent once, on the first frame after a death; additive):
  `dd: {protected: bool, kept: [{id, count, worn}], pack: {id, x, z, expires} | null, wake: "<place text>"}`
  - `kept`: everything the player still holds after the death (bag items, including quest items, then worn items).
  - `pack`: the new recovery pack. `expires` is seconds of play time left (900 = 15 min). Null when protected or when nothing was lost.
  - `wake`: where you woke, e.g. "Nan Ferrin, Brookhollow". When protected, it names the recovery target, e.g. "<crew fire name>, Whisperflow Landing".
- View `skills[]` gains `prev`: total XP at the start of the current level (so the bar = (xp-prev)/(next-prev); `next` is null at the cap).
