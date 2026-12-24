# Caelmor: Combat and Progression Foundation Proposal

**Date:** 23 December 2026 · **Author:** Gameplay Designer (proposal only) · **For:** Collin, Creative Director
**Status:** a decision proposal. Nothing here is canon or approved balance until you rule. No code, schema, production JSON or other document was changed.
**Responds to:** your rulings of 23 December (bring forward the combat stat model, early XP, level-up feedback, regeneration, equipment and banking; the full Melee/Ranged/Magic triangle; quest points and quest XP; recoverable death) and the gap audit (`CODE/Prototypes/Lowmark/.work/design/gap_audit.md`, items A1–A3, A7, A8, B1, B4, B6, B7).

Each section is split into **Existing and approved** (what the repository already holds), **Proposed** and **Needs your approval**. All numbers are Caelmor's own. The RuneScape references set the structure only; no RuneScape constant, name or content is copied.

---

## 1. Combat stat model

### 1.1 Existing and approved

| Source | What it fixes |
|---|---|
| Phase 1.3 §2 | Tick-based auto-attack at weapon speed; server-authoritative; hit chance, then base weapon damage, then material-driven armour mitigation, then XP "based on skill and enemy attributes". Passive/Aggressive/Defensive roles; no fleeing. Special attacks on cooldowns. Ranged accuracy is stat-driven, not aimed. |
| Phase 1.3 §3, §5 | Stats are HP, Armour Rating, Weapon Damage and skill levels. Two combat skills: **Melee** and **Ranged** (9 v1 skills in total). |
| CDR-1, CDR-2, CDR-6 | Fight to 0 HP; Ranged is core but never mandatory; every quest and boss is solo-completable. |
| Balance decisions (`04_CONTENT_PRODUCTION/Economy/CREATIVE_DIRECTOR_BALANCE_DECISIONS.md`) | Skill cap 99; threshold table (level 2 = 2,224 XP, 99 = 5,000,000); Novice 1–30 … Masterful 71–98. The fixed-base-XP rule covers non-combat skills only; **combat XP is explicitly left open** (Progression Formula Proposal, "Out of scope"). |
| Lowmark encounter requirements §2 | Fights of 20–60 s per group; 50–85% HP left after a first-attempt standard fight; the largest non-boss hit at most 30% of a band-appropriate player's HP. |
| Equipment milestones (`DESIGNS/Economy Design/Caelmor_Major_Equipment_Milestone_Proposal.md`) | Four structural paths (Keeper's Blade, Crestbridge Guard, Bridgewarden Harness, Riverpath Leathers). Slots and stats are left open. |

**Current playable (prototype, not approved):** health is a fixed 100 (`LowmarkGameplay.json` `tuning.health`), the player always hits for 6 every 2.0 s, and the workstream 2 hit roll uses `20 + 4 × Melee` against `8 + 2 × authored damage` (`Host/Encounters.cs`; `PROVISIONAL.md`). Armour is always 0. Melee XP is 1 per damage point.

**Existing C# (what it really does).** `CODE/Systems/CombatIntentQueueSystem`, `CombatStateAuthoritySystem`, `CombatResolutionEngine`, `CombatOutcomeApplicationSystem` and `CombatReplicationSystem` (about 5,000 lines) form a deterministic intent → gate → resolve → apply → replicate pipeline. The resolver only emits `AttackProposed`. `CombatOutcomeApplicationSystem` already has slots for `DamageOutcome` and `MitigationOutcome` and states that no upstream system computes them. `GameplayCombatAdapter` uses the pipeline for legality only, and `GameplaySession.Combat()` subtracts the fixed damage. **There are no stats, accuracy, damage formula or equipment anywhere in production code.**

### 1.2 RuneScape research (pre-EoC, OSRS wiki)

RuneScape combat level adds Defence, Hitpoints and Prayer to the best style ([Combat level](https://oldschool.runescape.wiki/w/Combat_level)). Hitpoints starts at 10 and grows from a share of all combat XP ([Hitpoints](https://oldschool.runescape.wiki/w/Hitpoints)). Hit chance is an attack roll against a defence roll, both built from level × gear, and the max hit comes from the strength level and the gear's strength bonus ([Combat](https://oldschool.runescape.wiki/w/Combat), [Maximum melee hit](https://oldschool.runescape.wiki/w/Maximum_melee_hit)). Weapons have fixed intervals ([Attack speed](https://oldschool.runescape.wiki/w/Attack_speed)). The attack style chooses which skill gets the XP ([Combat Options](https://oldschool.runescape.wiki/w/Combat_Options)). The triangle comes from armour profiles, not hard counters ([Combat triangle](https://oldschool.runescape.wiki/w/Combat_triangle)).

**What Caelmor takes:** the roll-against-roll structure, level × gear scaling, style choosing the XP, a health skill that grows by fighting, and a triangle built from armour profiles. **What Caelmor leaves:** separate Attack and Strength skills, Prayer, RuneScape's constants, the 126 combat cap, hidden style bonuses and its 0.6 s tick (Caelmor's host tick is 0.1 s).

### 1.3 Proposed: skills (three options considered)

| Option | Skills | For | Against |
|---|---|---|---|
| A. RuneScape split | Attack, Strength, Defence, Health, Ranged, Magic | Familiar | Replaces approved Phase 1.3 Melee; six skills to balance; Tenet 27 |
| **B. Compact (recommended)** | **Melee, Ranged, Magic** (each sets accuracy *and* power for its style) + **Defence** (shared) + **Vitality** (health) | Keeps approved Melee and Ranged; one clear triangle; 5 combat skills; readable | Less build granularity than A |
| C. Minimal | Melee, Ranged, Magic; HP derived from them | Fewest skills | No defensive identity; "HP grows by fighting" is lost |

Option B raises the skill count from 9 to 12. "Vitality" is a working name; you may rename it.

### 1.4 Proposed: formulas

| Element | Proposed rule |
|---|---|
| **Max health** | `40 + 4 × (Vitality − 1)`: 40 at level 1, 76 at 10, 116 at 20, 236 at 50, 432 at 99 (about ×11, like RuneScape's spread). Vitality starts at level 1, like every other skill. |
| **Attack rating** | `(style level + 9) × (style accuracy bonus + 40)` |
| **Defence rating** | `(Defence level + 9) × (defence bonus against the incoming style + 40)` |
| **Hit** | Roll 0…attack rating against 0…defence rating; the attack lands if its roll is higher. This keeps workstream 2's tested roll code. |
| **Max hit** | `floor((style level + 9) × (power bonus + 40) / 100)`, at least 1 |
| **Damage on a hit** | Uniform from **1** to max hit. A miss is always shown as a miss, never as a hit for 0 (Tenet 22). |
| **Attack interval** | Set per weapon in 0.1 s ticks: quick 18, standard 22–24, heavy 30; bows 24, crossbows 32, casts 26. The current 2.0 s melee rhythm sits inside this range. |
| **Armour** | Armour adds **defence bonuses per style** in the defence roll. That replaces Phase 1.3's separate mitigation step for ordinary combat. Flat mitigation is kept for guards, blocks and boss mechanics. |
| **Stance** (combat tab) | *Focused*: all style XP goes to the style skill. *Guarded*: half to the style skill and half to Defence, with a visible +4 defence bonus. No hidden bonuses. |
| **Combat level** | `floor((Defence + Vitality) / 4 + highest of Melee, Ranged, Magic / 2)`, at least 1. All skills at 1 gives 1, all at 20 gives 20, all at 99 gives 99, so the combat level reads like a skill level. The right-click label compares it: "Attack Silt Swimmer (level 2)". |
| **Combat XP** | Per damage point dealt: **5 XP** to the stance's skill or skills, plus **2.5 XP** to Vitality, for all three styles. This meets Phase 1.3 step 6, because enemy health is the enemy attribute. Magic also gives a small fixed XP per cast so that misses still teach. |

**Calibration check.** Fighting enemies of your own level with gear for your band, at 60% engaged time, these values reach level 30 in a combat style in **about 10.6 hours**. That sits inside the closed non-combat envelope for level 30 (10–12 h), so combat and skilling progress at the same pace. A Vitality share of half gives Vitality 20 when the style reaches 30, and 81 when the style reaches 99. Vitality reaches 99 only if you train several styles, which rewards breadth.

**Triangle (grounded in materials):**

| Armour family | vs Melee | vs Ranged | vs Magic | Lore reason (proposed) |
|---|---|---|---|---|
| Heavy (metal: Bridgewarden Harness path) | High | High | **Low**, and a Magic accuracy penalty | Heat runs through metal |
| Light (hide and leather: `hide_jerkin`, `weatherproof_leathers`, `emberplate_leathers`) | Low | Medium | **High** | Hide and wool shed heat; Emberplate is already tagged heat-resistant |
| Practitioner's cloth (future Tailoring, Phase 1.3 §C) | Low | **Very low** | Medium, plus Magic bonuses | Arrows go through cloth |

The result: Melee beats Ranged, Ranged beats Magic, and Magic beats Melee. Each is an edge, never a hard lock.

### 1.5 Proposed: Lowmark enemies re-expressed as stat blocks

An enemy is authored as **level, health, max hit, interval, style and defence bonuses per style**. Its attack and defence levels default to its level, which keeps authoring light for a solo developer. Today's `windup` stays as the readable attack animation. Ordinary enemies get no extra dodge mechanics. Telegraphs that must be dodged are kept for elites, minibosses and bosses (see §1.7).

| Enemy (all instances in the three towns) | Count | Level | Health (now → proposed) | Max hit (now → proposed) | Interval | Defence bonus |
|---|---:|---:|---|---|---|---|
| Silt Swimmer (shallows, wreck) | 5 | 2 | 24 → 8 | 3 → 2 | 5.0 s | 0 |
| River Leech (shallows, wreck, kitchen) | 3 | 1 | 18 → 6 | 2 → 2 | 4.2 s | 0 |
| Bank Walk skitter | 5 | 1 | 12 → 4 | 1 → 1 | 3.8 s | 0 |
| Marsh Fen Goose | 4 | 3 | 30 → 12 | 2 → 2 | 4.0 s | +4 |
| Furrow Boar (quest; repeatable wild boar) | 1 + 1 | 5 | 150 → 20 | 6 → 4 | 4.5 s | +8 |

Health shrinks because the player now misses and starts with less health. The aim is to keep today's fight *lengths* while letting levels and gear change them.

### 1.6 Worked examples (one-on-one, Melee)

Gear: level 1 has the crew hatchet (accuracy +5, power +10, 2.2 s) and no armour. Level 5 has an iron axe (+6, +14, 2.4 s). Level 10 adds a hide jerkin (+8 defence). Level 20 uses a steel axe (+12, +24) and the jerkin. Defence equals the Melee level; Vitality follows the half share. Each cell shows **player hit chance · time to kill · HP lost**.

| Player | HP | Max hit | Silt Swimmer | River Leech | Skitter | Fen Goose | Furrow Boar |
|---|---:|---:|---|---|---|---|---|
| Level 1 | 40 | 5 | 51% · 11.5 s · −1.9 | 55% · 7.9 s · −1.4 | 55% · 5.3 s · −0.7 | 43% · 20.7 s · −4.5 | 33% · 43.9 s · −15.6 |
| Level 5 | 48 | 7 | 66% · 7.3 s · −0.9 | 69% · 5.2 s · −0.7 | 69% · 3.5 s · −0.3 | 59% · 12.2 s · −2.0 | 48% · 25.1 s · −7.0 |
| Level 10 | 60 | 10 | 75% · 4.7 s · −0.3 | 77% · 3.4 s · −0.3 | 77% · 2.3 s · −0.1 | 70% · 7.5 s · −0.7 | 61% · 14.2 s · −2.4 |
| Level 20 | 88 | 18 | 85% · 2.4 s · −0.1 | 87% · 1.7 s · −0.1 | 87% · 1.2 s · 0 | 82% · 3.7 s · −0.2 | 78% · 6.5 s · −0.7 |

The enemies' hit chance on the player falls from 50–64% at level 1 to 14–20% at level 20.

- **The True Line's first group (3 Silt Swimmers and a Leech, all engaged):** at level 1 it lasts 42 s and costs 19 of 40 HP (53% left). At level 2 it costs 16 HP. Both fall inside the 20–60 s and 50–85% targets.
- **Boar at level 1:** 44 s and 61% HP left from full health. That makes it the tutorial's "eat food" lesson.
- **Other styles:** at level 10 a hunting bow with iron arrows kills a goose in 8.0 s (72% hit). At level 5 a basic cast kills a goose in 12.2 s.
- **Scaling:** by level 20 the starter areas are trivial, as in RuneScape, which is the feeling of growth you asked for.

### 1.7 Enemy behaviour under the model

Ordinary enemies are decided by stats, aggression, pursuit and leashing. Workstream 2's chase and leash code stays; its roles come from Phase 1.3. The four regions' dodge grammar (sidestep charges, clouds, safe footing, tells of at least 1.5 s) is **kept for elites, minibosses and bosses**, where it adds meaning, and becomes animation flavour on ordinary families. Lowmark's "stepping onto dry ground ends contact" rule (§4) is retired in favour of a leash measured from the spawn point.

### 1.8 C# systems that implement it

| System | Change |
|---|---|
| `CombatResolutionEngine` / `CombatOutcomeApplicationSystem` | Add a deterministic **stat resolver stage** that fills the existing `DamageOutcome` and `MitigationOutcome` slots (roll, max hit, damage). This is where the pipeline already expects them. |
| `GameplayCombatAdapter`, `GameplaySession.Combat()` | Replace the fixed damage with resolver output; award the XP split; handle stance and interval. |
| `Host/Encounters.cs` (prototype) | Keep pursuit, leash and roaming. Delete its local stat formulas and call the production resolver. Update the `Proof.cs` hit-roll checks. |
| `GameplayContent` / `LowmarkGameplay.json` | New skills; an enemy stat block; item equip data (Schema & Content Engineer). |

### 1.9 Needs your approval

1. Skill model B (Melee, Ranged, Magic, Defence, Vitality). This is a Phase 1.3 §3/§5 change.
2. Armour as defence-roll bonuses, replacing ordinary mitigation (Phase 1.3 §2).
3. Rewording Pillar B and Tenet 8: "Ordinary difficulty is stat-driven and readable; distinctive behaviour is reserved for encounters where it adds meaning."
4. The combat level concept (cap 99).

Exact constants, enemy numbers and weapon values are delegated tuning.

---

## 2. Early XP and level-up feedback

### 2.1 Existing and approved

The threshold table and pacing envelopes are closed. Action XP values are **open calibration**. The Woodcutting calibration already proposes **80–700 XP per authored action and about 18–23k XP per hour** for novice methods (`DESIGNS/Economy Design/Caelmor_Woodcutting_Representative_Methods_and_Calibration.md` §3, §5). The playable still uses old values: 22 (Woodcutting) and 28 (Hunting and Cooking) per action, and 1 Melee XP per damage. The True Line and the side quests say "No lump quest XP" (TL §10, BW.7, FK.8, WC.8). There is no level-up feedback anywhere.

### 2.2 The finding

On the approved curve, early levels cost relatively more than in RuneScape: level 2 is 0.044% of the level-99 total, against roughly 0.0006% in RuneScape. Even with combat XP set to meet the envelope, level 2 in a combat style takes about 21 minutes of pure fighting. **Every enemy in the three towns now totals 146 health, which is 730 Melee XP.** No combination of action XP can produce a level-up inside a 20–40 minute tutorial without fixed quest XP. Your quest-XP ruling (section 6) solves this without touching the curve.

### 2.3 Proposed action XP (playable values brought in line with the calibration vocabulary)

| Action | Now | Proposed | Rate check |
|---|---:|---:|---|
| `stem` (TL quest cut; a household-cut class action) | 22 | 260 | One-time |
| `timber_cut` (repeatable, 12 s cycle) | 22 | 65 | ≈ 19.5k XP/h |
| Bank Walk cuts ×4 (bank-intervention class) | 22 | 300 each | One-time |
| `boar_harvest`, `wild_boar_harvest`, `FK_recover*` | 28 | 450 | Fight + respawn + harvest ≈ 75 s, so ≈ 21.6k XP/h |
| `cook_meat` / `FK_cook_repeat` | 28 | 90 | Limited by meat supply |
| `FK_cook_batch` | 28 | 300 | One-time |
| Combat | 1 per damage | 5 per damage + 2.5 to Vitality | §1.4 |

### 2.4 Tutorial ledger (with the quest XP from section 6)

| Skill | After The True Line | After all three quests (no grinding) | With 15–20 min of optional practice |
|---|---|---|---|
| Melee | **Level 2 at the first fight** (beat award); **level 3** at completion (≈5,000) | 3 (≈6,250) | 4 |
| Vitality | Level 2 (≈2,500), HP 44 | 2 | 3 |
| Woodcutting | Level 2 (2,260) | 3 (≈5,460) | 4 |
| Hunting | 1 (optional: 450 a harvest) | 2 (≈2,900) | 3 |
| Cooking | 1 (optional) | 2 (≈2,800) | 3 |

That gives **four level-up moments inside the Landing** (Melee 2; then Melee 3, Woodcutting 2 and Vitality 2 at completion), and a total of 5–8 levels across the three towns. Tutorial Island ends with a similar spread.

### 2.5 Proposed level-up feedback

On the authoritative level change, the client shows:

1. a centred banner, "Woodcutting level 2", with the skill icon and a short original chime;
2. a chat line;
3. a pulse on the skill in the Skills tab;
4. **"Now available:"**, listing the unlocks read from economy data at that `required_level` (for example "Cooking 3: Cooked fish"), or "Progress: 2/99" when the level unlocks nothing (the balance decisions' level-density rule);
5. a separate notice when the combat level changes.

Band transitions at 30, 50, 70 and 80 get a larger banner naming the identity (Novice complete, and so on).

### 2.6 Needs your approval

- Fixed quest XP, including **step awards inside the tutorial quest only** (section 6). This reverses "No lump quest XP" in four quest documents.
- Combat XP of 5 + 2.5 per damage as the combat XP model. The Progression Formula Proposal left this open.

The action XP values are delegated calibration.

---

## 3. Health regeneration and food

### 3.1 Existing and approved

Healing comes only from food (`GameplaySession.Consume`): `dried_game_strips` heals 25 and `fowl_stew` 20, out of 100. Phase 1.3 §8 has Cooking provide "food for HP restoration". RuneScape regenerates 1 hitpoint a minute and treats food as the main healing ([Hitpoints](https://oldschool.runescape.wiki/w/Hitpoints)).

### 3.2 Proposed

| Rule | Value |
|---|---|
| Natural regeneration | Starts **out of combat** (no damage dealt or taken for 8 s). From empty to full takes about **4 minutes** whatever your HP: 1 HP per 6 s at 40 HP, about 1.8 HP/s at 432. None in combat. |
| Resting | Standing near a lit fire, crew fire or inn hearth triples regeneration. This is a reason to return to settlements, never a requirement. |
| Eating | One food item per 1.8 s; eating delays your next attack by 1.2 s, so food is a decision in combat. |
| Food healing (new scale) | `seared_game_meat` (Cooking 1) 6 · `cooked_fish` (3) 7 · `dried_game_strips` (11) 10 · `hunter_roast` (21) 16 · higher-tier meals scale with recipe level. `fowl_stew` (playable only, not in the economy database) needs an item decision. |
| Herbal recovery | `softmoss_poultice` and similar Alchemy items are kept for later (Alchemy is an extension skill). |

**Integration defect to fix:** the playable's `cook_meat` turns 1 `game_meat` into `dried_game_strips` at Cooking 1. The approved recipe gives `seared_game_meat` at level 1; `dry_game_strips` needs level 11 and 2 meat.

### 3.3 Needs your approval

None. This is delegated game feel. It is listed so you can overrule it.

---

## 4. Basic equipment and banking

### 4.1 Existing and approved

**Approved combat-relevant items in the economy database:**

- **Tools that can serve as weapons:** `starter_hatchet`, `iron_axe` and `iron_knife` (Smithing 4 and 2), and their steel and ashsteel versions.
- **Ranged:** `hunting_bow` (Fletching 3), `light_crossbow` (15), `storm_bow` (25), `storm_crossbow` (34); arrows and bolts made 12 at a time.
- **Light armour:** `hide_jerkin` (Leatherworking 11), `weatherproof_leathers` (31), `emberplate_leathers` (51).
- **Ranged equipment:** `field_quiver` (16), `fletchers_bracer` (27).

**Missing from the database:** dedicated melee weapons and heavy armour. Phase 1.3 §3/§8 promise both, and they exist only as the Keeper's Blade and Bridgewarden Harness structural paths.

**Code:** there is no equipment code. `GameplaySave.items` and `SimplePlayerInventoryStore` are item-to-count maps, so stacking is a rule question, not a data-model problem. `InventoryRuntimeSystem` supports item instances and owner-to-owner transfer.

**Banking:** banking is assumed throughout the economy designs; `Money_and_Market_Foundation` §8 rules out rent and nuisance fees. There is no bank in code. (The prototype's `greyharrow/bank.js` is the Bank Walk *riverbank*.)

### 4.2 Proposed: equipment

| Slot | Phase 1 items that fit now |
|---|---|
| Main hand | Hatchets, axes and knives as tool-weapons (Woodcutting and Melee share the item); bows and crossbows; a Magic focus |
| Off hand | Guard (Crestbridge path, later); a focus with one-handed weapons |
| Head, Legs, Hands, Feet | Hands: `fletchers_bracer`. The others wait for the Leathers and Harness piece breakdown. |
| Body | `hide_jerkin`, `weatherproof_leathers`, `emberplate_leathers` |
| Ammunition | Arrows and bolts (a stack); `field_quiver` raises the ammunition carried |

**Starting bonuses (tuning).** Each equippable item carries accuracy and power per style, defence per style, an interval, and a wield requirement in the combat skill.

| Item | Bonuses |
|---|---|
| Crew hatchet | +5 accuracy / +10 power, 2.2 s |
| Iron knife | +8 / +6, 1.8 s |
| Iron axe | +6 / +14, 2.4 s |
| Steel axe | +12 / +24, Melee 10 to wield |
| Hunting bow | Ranged accuracy +10, 2.4 s, 7 m reach; power comes from the arrow (iron +10, steel +18) |
| Hide jerkin | Defence +8 melee / +10 ranged / +12 magic |

The Equipment tab shows the totals and the combat level. Equipping happens on the server: the item moves from the bag into the slot, and the stats update immediately.

**Stacking:** currency, ammunition, the Magic medium and small materials stack in the bag. Equipment, tools and food do not.

### 4.3 Proposed: banking

| Aspect | Proposal |
|---|---|
| Where | **Brookhollow** (the first town after the Landing; a river-crew store) and **Greyharrow** (a quay counting-house). The Landing has none during the tutorial; a deposit chest appears there once The True Line is complete. In-world names and NPCs are delegated. |
| How | One personal vault, the same at every bank. **Every item stacks inside the bank.** No rent and no fees (per the market foundation). Large capacity (400 slots to start). Not shared in co-op (Pillar D). |
| Interface | Grid with search; Deposit inventory; Deposit worn items; withdraw 1 / 5 / X / All; tabs added later ([Bank](https://oldschool.runescape.wiki/w/Bank)). |
| Teaching | Brookhollow's banker gives one short talk the first time; no quest step is added. |

### 4.4 Needs your approval

1. Phase 1.3 §4 "every item occupies exactly one slot" becomes "most items take one slot; currency, ammunition and casting media stack".
2. Tool-weapons stand in for melee weapons until the Keeper's Blade items are authored. This needs the Schema & Content Engineer to author weapon and heavy-armour items.
3. The bank locations.

---

## 5. Magic

### 5.1 Existing and approved canon (preserved)

| Source | Statement |
|---|---|
| World Truth H05, H20 | Four rediscovered elemental traditions: Riverwardens (water, Lowmark), Echohewn (air and resonance, Thornfell), Memorywardens (earth-memory, Mire), Emberholt fire. After the war each region restricts weaponisation, amplification, uncontrolled ritual and dangerous research in its own way; **there was no universal ban**. |
| Emberholt bible §§3, 7, 9 | Schools teach every child "safe embercraft"; citizens say *craft*, never *magic* (outsiders say "magic", which is faintly rude). Asera "teaches the player no spellcasting". |
| Lowmark bible, Factions C.4 | Lowmark refused large-scale water warcraft. Household water practice is a live tension (commons roll versus household practice). Bryn "fears being called a mage". Sedge refuses to train anyone and shows that **force spreads heavy water**. Riverwardens: "any future player water practice (unapproved system) would be framed through this condition" (Braid tending taught to many hands after Act III). |
| Thornfell bible §7 | "No one calls anything magic"; forced resonance is denied. **"Magic stays dormant … no player spellcasting."** |
| Mire bible §8 | Memorywardens are history. **"No Mire NPC practises or recognises magic … no player spellcasting."** The Mire remembers fire devastation. |
| Phase 1.1 and 1.3 | Exclude player spellcasting (exact lines in §5.4) |

RuneScape reference: spells consume runes made by Runecraft, bought in shops or dropped by monsters, and elemental staves stand in for one rune type ([Runes](https://oldschool.runescape.wiki/w/Runes)).

### 5.2 Proposed lore: bounded practice

Player Magic is **small-scale, personal practice drawn through a focus and paid for with a consumed medium**. It is exactly the scale every region tolerates. War-scale amplification and ritual stay forbidden everywhere, and remain the antagonists' ground. The Remnant and the precursor are what the player's practice is *not*.

**First school: embercraft (fire).** It is the only tradition taught openly anywhere in canon. Lowmark depends on Emberholt trade (Factions C.2), so a teacher in Lowmark is plausible:

- **Teacher [PROPOSAL]:** a licensed, Emberholt-schooled lamp-warden kept by Greyharrow's river trade. She teaches the "first lantern" lessons any Emberholt child learns. Under Lowmark custom she is registered with the Crestbridge Keepers and practises outside the town. She calls it craft and dislikes the word magic. Her name and lines are delegated.
- **Medium:** **`emberstone_shard` (Ember Shard)**, an existing item tagged conductive. Lowmark gets it by import, sold by the trade-house (a shop source). Later it can be mined in Emberholt through the existing `mine_ember_shards` action (Mining 31). One shard per basic cast. Shards stack. Buying them makes Magic a currency sink in Lowmark, as runes are in RuneScape.
- **Focus [PROPOSAL item]:** a practice lens of emberglass (an existing Emberholt material; the bible's academy lenses). Without a focus you cannot cast. A later idea: honest "seeing" lenses against the Council's "pushing" lenses, for the Emberholt narrative owner to consider.
- **Interaction with existing lore:** **Water Wraiths resist heat.** Fire on heavy water makes drift spread, as Sedge teaches, so Magic does reduced damage to them but never zero, and solo completion with Magic stays possible.

**Regional attitudes (reactions only; they never gate):**

| Region | Attitude to a practising player |
|---|---|
| Emberholt | Ordinary, "a craft-hand". Using it in the streets draws warden barks. |
| Lowmark | Uneasy tolerance. Small-scale use is legal; people dislike "mage" talk (Act II fear preserved). Sedge, warm or cool, comments once. |
| Thornfell | Suspicion of "Emberholt's craft" (Blood-Oath tension); nobody names it magic. |
| Mire | The deepest distrust, rooted in the memory of fire devastation; quiet, pointed lines. |

**Binding rule:** no quest requires or forbids a discipline, no service is refused, and every combat step accepts Melee, Ranged or Magic. The True Line's "Melee (required)" becomes "combat (any discipline)". Only Melee is available at the Landing.

### 5.3 Proposed progression and staging

| Stage | Content | When |
|---|---|---|
| M1 | Magic skill. A basic attack cast (level 1), a stronger bolt (about 10), a utility cast that lights a fire without tinder (synergy with Cooking), and a self-steadying cast (5) built on Asera-style breath control, *not* taught by Asera. The Greyharrow teacher; shards and lens. | After equipment and Ranged |
| M2 | Emberholt deepens embercraft: higher casts, heat-resistant practitioner gear, shard self-supply. | With Emberholt |
| M3 | **Water practice as support** (slow, cleanse, steady footing; never force) under the Riverwarden public-tending condition after Lowmark Act III. | After Lowmark Act III |
| M4 | Thornfell resonance (stagger, interrupt) through Echohewn rediscovery. Earth-memory stays a non-player tradition. | With Thornfell |

Few spells, each deeply tuned (Tenet 9). XP follows §1.4.

### 5.4 Lines that would change (every one needs your approval)

| File | Line now | Proposed |
|---|---|---|
| Phase 1.1 §8 L90 | "No ranged combat or spell systems" | Delete (G-1 already removes ranged) |
| Phase 1.2 Pillar B | "Grounded, Deliberate Melee Combat … never inflated stats" | "Grounded, Deliberate Combat"; stat wording as in §1.9 |
| Phase 1.2 Tenet 8 | "Enemy difficulty comes from behavior, not inflated stats." | As in §1.9 |
| Phase 1.3 §5 | Two combat skills | Melee, Ranged, Magic, Defence, Vitality |
| Phase 1.3 §7 Act III | "V1 has no player spellcasting system." | "Player practice is bounded; the Field-Mage's combat-scale knowledge is never taught." |
| Phase 1.3 §B | Water magic "unapproved future scope" | Water support practice, stage M3 |
| Phase 1.3 §C | "Full elemental magic schools" (future) | Staged schools per §5.3 |
| Thornfell bible §7 (L480) | "…no player spellcasting." | "No Thornfell NPC casts; an outsider's craft is distrusted." |
| Mire bible §8 (L512) | "No Mire NPC practises or recognises magic … no player spellcasting." | "No Mire NPC practises magic; they recognise and distrust fire practice." |
| Factions C.4 Riverwardens row (L185) | "(unapproved system)" | Points to M3 |
| Equipment milestones, "Progression constraints" | "V1 has no player spellcasting equipment"; "S01 deferred" | Remove (stale since CDR-2) |
| True Line §1 and the skill row | "Melee (required)" | "Combat (any discipline)" |

Kept unchanged: Emberholt "craft, never magic"; Asera teaches no spells; Sedge refuses to train; all three-cause rules; the Lowmark, Thornfell and Mire "learned knowledge, never a spell" region mechanics.

---

## 6. Quest points and quest XP

### 6.1 Existing and approved

There are no quest points. Quest documents list flags as outputs; the TL, BW, FK and WC documents say "No lump quest XP". RuneScape gives 1–6 quest points per quest, fixed XP rewards, and quest-point gates on some later content ([Quest points](https://oldschool.runescape.wiki/w/Quest_points), [Quest experience rewards](https://oldschool.runescape.wiki/w/Quest_experience_rewards)).

### 6.2 Proposed framework

| Rule | Proposal |
|---|---|
| Quest points | Short or side quest **1**; standard main quest **2**; act finale **3**; region finale **4**. Shown in the quest list and on a quest-complete scroll. |
| Which skills get quest XP | **Only skills the quest requires.** Optional steps earn action XP only, so no skill is forced. Combat quest XP goes to a combat skill of the player's choice (Melee, Ranged, Magic or Defence), with Vitality getting half on top, as with damage. |
| Amount | `round to 100 (m × XP from the band's start level to the next)`, with m = 1 (short), 1.5 (standard), 2.5 (finale). At the Novice start that gives 2,200 / 3,300 / 5,500; at level 20, 9,500 / 14,300 / 23,800. Quest XP follows the curve automatically. |
| Step awards | **Tutorial quest only:** part of its XP is paid at teaching beats, so the level-up happens while the player is learning. |
| Gating | **No quest-point gates in Lowmark.** Later, quest points gate only optional prestige content, and each gate comes to you. Skill requirements appear only where the fiction needs them. |
| Payoff | A completion scroll listing quest points, XP, items, access and knowledge; the journal keeps it. |

### 6.3 Proposed values for the three quests

| Quest | QP | Quest XP | Note |
|---|---:|---|---|
| **The True Line** (tutorial main) | 1 | Combat 4,500 (2,000 at the first fight + 2,500 at completion) · Woodcutting 2,000 at completion | Tutorial multiplier (m ≈ 2); the existing access, knowledge and hatchet rewards are kept |
| **The Bank Walk** | 1 | Woodcutting 2,200 · Combat 1,000 | Combat is a minor required element, so half |
| **The Flood Kitchen** | 1 | Cooking 2,200 · Hunting 2,200 | Its geese fight is optional for XP purposes |

That gives **3 quest points** after Lowmark's three playable quests.

### 6.4 Needs your approval

The framework, reversing "No lump quest XP" in TL §10, BW.7, FK.8 and WC.8, and the tutorial step-award exception.

---

## 7. Death and recovery

### 7.1 Existing and approved

You keep everything and respawn at a named safe point with flags, quest items and segments intact (encounter requirements §2; `GameplaySession` L131–140). Quests cannot fail (CDR-1a). RuneScape: keep your 3 most valuable items, and the rest go to a grave reclaimable for 15 minutes; the timer pauses while logged out; unclaimed items go to a paid recovery service ([Items Kept on Death](https://oldschool.runescape.wiki/w/Items_Kept_on_Death), [Grave](https://oldschool.runescape.wiki/w/Grave)).

### 7.2 Proposed rules

| Rule | Proposal |
|---|---|
| Always kept | **All quest items**, quest progress, flags, skills and XP, plus your **3 most valuable items** (by economy value units). |
| The rest | Dropped as a **pack** where you fell, visible and usable **only to you** (Pillar D, co-op fairness). Free to reclaim for **15 minutes of play time**; the timer pauses while you are logged out. |
| Unclaimed | Moved to a **recovery keeper** at your respawn point, held indefinitely. Free below a small total value; above it, a percentage fee (a worker-performed service, allowed by the market foundation). Nothing is ever deleted in PvE. |
| Bosses and dangerous pockets | The pack is placed at the encounter entrance, so recovery never means re-fighting. |
| Lost quest item (e.g. dropped by the player) | Re-issued by its quest NPC (audit C1 depth rule). |
| **Whisperflow Landing tutorial** | **No consequences.** While The True Line is Active, or anywhere in the Landing before it is completed, you keep everything (today's behaviour) and recover at the crew fire. |
| Respawn | The nearest named safe point already authored (`respawnRegions`), otherwise the region default. |

### 7.3 Needs your approval

The keep-3, pack and recovery model; the fee principle; the tutorial exemption.

---

## 8. Integration plan

### 8.1 Reuse map (nothing is rebuilt in Unity)

- **`GameplaySession`** (plus the prototype Host partials) stays the single authority the Three.js client talks to.
- **The combat pipeline** gains the stat resolver stage (§1.8).
- **`SimplePlayerInventoryStore`** and the crafting and gathering systems in `DESIGNS/Networking & Persistence/` are already compiled in and already called by `GameplayEconomyAdapter`. They become the count-based bag, equipment and bank containers. `InventoryRuntimeSystem` is kept for items that later need identity, such as durability.
- **The economy interchange JSON** supplies item stats, heal values, unlock lists and shop stock through an export. The keys already match (`common_timber`, `game_meat`, `dried_game_strips`).
- **`QuestRuntimeSystem`**: completing a quest pays its quest points and quest XP.
- **The workstream 1 HUD** gains the Equipment tab, bank window, combat-style tab, level-up banner and a scaling HP orb.

### 8.2 Dependency order and effort (agent-assisted solo development)

| # | Work | Owner | Effort | Depends on |
|---|---|---|---|---|
| 0 | Your rulings on section 9 | Director | — | — |
| 1 | Content schema: new skills, enemy stat block, item equip/stack/value/heal; economy-to-gameplay export | Schema & Content | 2–3 days | 0 |
| 2 | Save version 2 (equipment, bank, quest points, skills) **and** the content-identity fix (E1/C4), done together | Systems | 1–2 days | 1 |
| 3 | Stat resolver, XP split, stance, combat level; port the prototype roll; tests | Systems | 2–3 days | 1 |
| 4 | Level-up events and client feedback; regeneration; food rescale | Systems + client | 2 days | 3 |
| 5 | Equipment server and tab; tool-weapons; the light armour from the database | Systems + client | 2–3 days | 2, 3 |
| 6 | Banking (Brookhollow, Greyharrow) | Systems + client | 3 days | 2, 5 |
| 7 | Quest points and quest XP; completion scroll; quest-document reward blocks | Systems + Narrative | 1–2 days | 2 |
| 8 | Death packs and the recovery keeper | Systems | 2 days | 5, 6 |
| 9 | Enemy retune to §1.5; blind playtest | Content + Design | 1–2 days, then ongoing | 3, 4 |
| 10 | Ranged (bow, ammunition stack, reach) | Systems + Content | 2–3 days | 5 |
| 11 | Magic M1 (teacher, lens, shards, four casts) | All | 4–6 days | 10, lore approval |

Steps 1–9 deliver the tutorial-critical foundation in **about 3–4 weeks**; Ranged and Magic M1 add 1.5–2 weeks. Stages 2 and 5 are breaking save and schema changes and are flagged under the protocol.

---

## 9. Decisions for you

| # | Decision | Recommendation |
|---|---|---|
| D1 | Combat skill model | **Approve option B**: Melee, Ranged, Magic, Defence, Vitality (12 skills in total) |
| D2 | Formula structure (roll against roll, level × gear, minimum hit 1, armour as defence bonuses, scaling health 40→432) | **Approve the structure**; delegate the constants to tuning |
| D3 | Pillar B and Tenet 8 rewording to stat-driven ordinary combat, with telegraphs for elites and bosses | **Approve** |
| D4 | Combat level, capped at 99 | **Approve** |
| D5 | Combat XP: 5 per damage + 2.5 to Vitality; stance split | **Approve** (meets the level-30 envelope) |
| D6 | Fixed quest XP and quest points (§6), with step awards for the tutorial only, and no quest-point gates in Lowmark | **Approve**; this reverses "No lump quest XP" in four documents |
| D7 | Stacking for currency, ammunition and casting media (Phase 1.3 §4) | **Approve** |
| D8 | Banks at Brookhollow and Greyharrow, plus a Landing deposit chest after the tutorial | **Approve** |
| D9 | Magic lore: bounded practice; embercraft first, taught in Greyharrow by a licensed Emberholt lamp-warden [NEW NPC]; Ember Shard medium; emberglass focus; Wraiths resist heat; reactions only, never gates | **Approve the direction** and send the NPC to the Lowmark narrative owner |
| D10 | Magic staging M1–M4, with water as support only and earth-memory never a player school | **Approve** |
| D11 | The canon and Phase 1 line changes in §5.4 | **Approve as a batch**; the narrative leads apply them |
| D12 | Death: keep quest items and 3 valuables; an owner-only pack for 15 minutes of play time; a paid recovery keeper; tutorial exemption | **Approve** |
| D13 | Save version 2 with the content-identity fix (a breaking save change) | **Approve**; there are no external players yet |
| D14 | The name "Vitality" | Your choice; "Vitality" is recommended |

*RuneScape sources consulted on 23 December 2026: oldschool.runescape.wiki pages Combat_level, Hitpoints, Combat_triangle, Combat_Options, Maximum_melee_hit, Attack_speed, Runes, Grave, Bank; plus the audit's sources (Items_Kept_on_Death, Quest_points, Quest_experience_rewards) and the workstream 2 research (`CODE/Prototypes/Lowmark/Evidence/ws2/research.md`). The worked-example numbers were computed from the formulas in §1.4.*

## 10. Director rulings (23 December 2026, 20:16 UTC)

Approved as proposed: **D1–D4, D6–D8 and D14** ("Vitality"). Combat formula constants and individual rewards remain subject to playtesting and calibration.

- **D5** — combat XP and stance architecture approved. Validate progression under realistic training choices: Defence will not necessarily equal the offensive skill, and Vitality must remain fully trainable by a player specialising in one discipline. Correct the tutorial XP ledger, particularly the first-fight level-up calculation.
- **D9** — bounded player magic and the introductory Emberholt-trained practitioner approved in principle. Casting materials must be reasonably accessible and Magic economically viable alongside Melee and Ranged.
- **D10** — staged Magic implementation approved. Water is **not** permanently restricted to support and earth magic is **not** excluded; those need a dedicated elemental magic design review.
- **D11** — amend canon only to reflect the decisions approved here; preserve established regional histories, cultural attitudes and restrictions.
- **D12** — recoverable item loss, private recovery packs, retention of three valuable items and tutorial protection approved. Repeated deaths, disconnections, equipment, stacked items and recovery transactions must not cause duplication or permanent loss.
- **D13** — the necessary save-schema changes approved. Back up existing saves before incompatible changes, and resolve the content-identity problem so ordinary content and dialogue edits no longer invalidate saves.

General: preserve legitimate environmental leashes without letting players exploit unreachable enemies; combat stays solo-completable; the triangle gives soft advantages, not hard counters; schema-first development, reuse established systems, and validate balance through actual gameplay, not only worked examples.

## 11. Later Director rulings (24 December 2026)

- **Quest XP (amends D6's player-chosen combat destination):** each quest defines its rewards; there is no manual "Quest XP to" selection. A quest's general combat XP is distributed by the disciplines actually used in its qualifying encounters, so no quest requires a particular discipline (12/24 playthrough notes, confirmed 14:43 UTC).
- **Landing deposit chest (amends D8 and section 4's "none during the tutorial"):** the tutorial teaches the deposit chest. It returns items only during the tutorial; afterwards it is deposit-only (14:43 UTC).
- **Training boars:** kept as naturally situated wildlife away from the Brookhollow road (14:43 UTC).
- **The Landing after The True Line:** the post-tutorial Whisperflow content (ME01, ME08, Act I and MQ2 lines) stays at the Landing rather than waiting for MQ12; the tutorial itself remains non-repeatable (14:43 UTC).
