# Foundational RPG milestone: research, reconciliation and plan

Director brief: playtest findings of 23 December 2026 (project chat), with the rule "Before implementing a system, concept, or anything, briefly research how runescape accomplished it." No new settlement is built until the Director has played and approved this foundation. Lighting ruling of the same day: a quest moment that needs a different light or atmosphere is shown through a cutscene; the open world keeps each location's light.

## 1. Research (sources read 23 December 2026; paraphrased, no content reproduced)

Sources: runescape.wiki Transcript:Tutorial_Island (rev. 37328871, read in full), Tutorial_Island, A_Shadow_over_Ashdale and its quick guide, Combat, Hit_chance, Evolution_of_Combat, Energy, Aggressiveness, Choose_Option, Interface; oldschool.runescape.wiki Combat, Energy, Aggressiveness, Choose_Option, Minimap as the closest record of pre-EoC behaviour.

**Tutorial Island (structure to learn from, not content to copy).**
- A linear chain of stations, each run by one instructor who teaches one cluster: orientation (click to move, default click, right-click menu, camera), then gathering and processing chains, the quest list, mining into smithing, melee on a weak enemy with no death risk, banking, prayer, magic, and a final hand-off to the mainland.
- Interface is revealed progressively. A tab appears only when it is taught, and the new element flashes. A titled instruction panel points at one element with Continue. A persistent activity tracker shows the current task with counters (n/2). Hint arrows lead to the next target.
- Activities interconnect: logs feed fire, fire feeds cooking, fishing feeds cooking; ore feeds bars, bars feed a weapon, the weapon feeds combat.
- Dialogue is conditional on progress, inventory and mistakes: an instructor re-states the current task on every talk, changes lines if the player already did a step, skipped one, or holds the wrong item.
- Failure is always recoverable: lost tools re-issued (only what is missing), burnt food is normal and repeatable, wrong actions explained in place ("you need X to do that"), full-backpack help.
- Every station can be skipped after a confirmation. The end is a point of no return with a warning, a short travel cutscene, and the player keeps items and skills.
- Lessons recorded by the wiki: keep the player learning (no idle resting), soft limits warn rather than block, quest items cannot be dropped or destroyed, and organic messaging is preferred over info boxes.

**A Shadow over Ashdale.** A novice quest, not the tutorial. The player is asked to travel there by night; the night arrival, a short cutscene and a "sunnier" Ashdale after the fight show the change of atmosphere. This supports the Director's ruling: quest-specific light belongs to a quest scene or cutscene, not to the open world.

**Pre-EoC conventions (OSRS as the closest record).**
- HUD: game view with chatbox below; minimap top right with compass and orbs (hitpoints, prayer, run energy) beside it; a tabbed side panel (combat styles, skills, quests, inventory, equipment, prayer, magic; then friends, settings, logout). No action bar before EoC.
- Hover and right-click: the default option shows as hover text ("Talk-to Name", "Attack Name (level-N)"); right-click lists options by priority, then Walk here, Examine, Cancel. Names coloured by kind (NPC yellow, scenery cyan, item orange); combat level coloured by difference from the player's.
- Combat: auto-attack at weapon speed in ticks; auto-retaliate; per-weapon attack styles; each attack rolls accuracy (attack level and gear) against the defender's defence roll, then damage up to a max hit from strength; hit splats and a health bar over the target; XP per damage dealt.
- Enemies: aggressive enemies attack players up to about twice their level within an aggression range measured from the spawn, hunt within a range, become tolerant after about ten minutes, and retreat to their spawn beyond a maximum range.
- Run energy: a toggle on the minimap orb with a percentage; drains only while running, faster with weight, slower with agility; regenerates while walking or standing; run switches off at 0 and walking is never blocked.

## 2. Reconciliation with rulings, canon and schemas

| Topic | Governing source | Brief | Resolution |
| --- | --- | --- | --- |
| Run energy | Phase 1.3 §1 and §2 (L29, L44, L85, L134): sprint uses no stamina, no stamina bar. Phase 1.2: stamina only "to encourage thoughtful pacing, never to punish" | Selectable run toggle that shows stamina | **Approved by the Director 23 Dec 2026 16:34Z ("I approve your phase 1.3 concept"); Phase 1.3 amended.** Rule: run energy that drains only while running, regenerates while walking or standing, never blocks walking, generous values; this stays inside the Phase 1.2 pillar. |
| Combat | Phase 1.3 §2: tick loop, auto-attack at weapon speed, server checks hit chance, armour mitigation, aggressive enemies engage in a threat radius, defensive enemies do not pursue indefinitely, enemies never flee | RuneScape-like combat; enemies chase, roam and lock on | **Compatible.** Add an accuracy-versus-defence hit roll with Caelmor values, pursuit within a leash, roaming, return to spawn. Keep material armour mitigation (Caelmor) rather than defence-only accuracy |
| Ferry and the Landing | The True Line: ends with Maelin taking the player across first. MQ12 Beat 4 "Whisperflow at Dusk" returns the player, ends Maelin's night refusal here only, puts the player's mark on the stone (RR_MARK). Side quest *Night Ferry*. Crossing at the far bank is provisional (TC-13) | Ferryman cutscene ends the tutorial; Landing not revisitable unless canon needs it | **Reconciled, then revised by the Director (2026-12-24 14:43Z).** The tutorial ends with Maelin's crossing cutscene and is not repeatable. The Landing is not closed: after The True Line, Maelin's ferry runs both ways, so the post-tutorial Whisperflow content (ME01, ME08, the MQ2 Beat 0 crew bark, the Act I post-quest barks) stays where its documents place it. It is not delayed to MQ12. MQ12's dusk scene is a cutscene under the lighting ruling |
| Opening | The True Line: the player comes down the Brookhollow road to the Landing | Game starts at the Landing as the tutorial area | **Compatible.** Open with a short arrival on the near-bank road stretch into the stalled crossing. Which bank Brookhollow sits on stays provisional (TC-13) |
| Interface | AGENTS.md and Protocol 5.4, amended 23 Dec 2026 | Pre-EoC style HUD, hover text, right-click, quest list with requirements and rewards, dialogue with head | **Allowed** by the amended rule, in Caelmor's own art and words |
| Quest participation | CDR-6 §3.7 and 2a | — | Unchanged; tutorial steps remain independently completable |

## 3. Workstreams (dependency order)

1. Login, character creation, loading screens, HUD with minimap and tabs, inventory, equipment, skills, quest list (requirements, items, rewards for unstarted quests), dialogue box with speaker head, hover text and right-click menus. Remove floating labels and journal click-to-travel.
2. Movement and navigation (a click on blocked ground goes to the nearest walkable point; open the forest beside the post-ferry road), run toggle and energy, combat with pursuit, roaming and leash, hit chance, feedback.
3. Characters (cloth cape, better grain sacks, NPC models), animation (gait matched to speed, no teleporting or sticking), NPC roaming boxes, refinement of interactive props, Brookhollow brightness, audio (sparser footsteps, less repetition).
4. Whisperflow Landing and The True Line as onboarding at Tutorial Island depth through the Landing's own people: a reusable instruction system (titled hint panel, tracker, hint arrow, progressive tab reveal, conditional dialogue, failure recovery, skip with confirmation), ending in Maelin's crossing cutscene.
5. Fresh blind playtests by reviewers who have not seen the implementation, with iterative fixes.

## 4. Checks before building the Landing closure (from the RuneScape gap audit, 23 Dec 2026; not ruled)

The project's RuneScape gap audit (`reports/Caelmor_RuneScape_Gap_Audit.md` in project files) reports two discovery moments and some Act I and MQ2 scenes set at Whisperflow Landing after The True Line. The closure in workstream 4 must reopen the Landing for each of them, not only for MQ12, or bring the conflict to the Director. *Resolved 2026-12-24:* the Director ruled that this content stays at the Landing, which is open after the tutorial; see `research/onboarding_ws4.md` §7. It also notes fixed 100 health, flat player damage of 6, level 2 at 2,224 XP against 654 XP available in the three towns, regional enemy documents that let stepping away end contact, and 19 quest triggers that need dusk, dawn or night. None is ruled; prototype values that depend on them stay provisional and easy to change.
