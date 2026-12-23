# WS2 RuneScape research notes (pre-EoC; OSRS wiki as the closest record)

Sources: the milestone research in `research/Foundational_Milestone_Plan.md` (runescape.wiki Combat,
Hit_chance, Energy, Aggressiveness; oldschool.runescape.wiki Combat, Energy, Aggressiveness), which
was read for this workstream. No pages were re-fetched in this session.

- **Hit chance** (OSRS wiki "Combat", "Hit chance"): attacker's accuracy roll and defender's defence
  roll are each uniform from 0 to a maximum built from level and gear; the hit lands if the attack roll
  is higher. Closed form: A > D gives 1 - (D+2)/(2(A+1)), otherwise A/(2(D+1)). Caelmor keeps the roll
  structure only. Its ratings are its own (Melee level, authored enemy damage), with no RuneScape
  constants, and Phase 1.3 base weapon damage and armour mitigation follow the roll.
- **Auto-attack and auto-retaliate**: attacks repeat at weapon speed; an attacked player who is idle
  fights back when auto-retaliate is on (a setting in the combat tab). Caelmor: same, op `retaliate`.
- **Aggression and leash** (OSRS wiki "Aggressiveness"): aggressive NPCs attack players inside an
  aggression range measured from their spawn, hunt within a range, and retreat to their spawn beyond a
  maximum range. Out of combat they wander inside a small area round the spawn. Caelmor: the same
  pattern with Passive/Aggressive/Defensive roles (Phase 1.3 §2). Defensive enemies leash short and
  nothing flees. Tolerance after about 10 minutes is not adopted.
- **Movement and pursuit**: NPCs follow their target at walking pace and attack whenever in range,
  so walking away does not stop the attacks, and running does. Caelmor chase 3.2 m/s against walk
  3 and run 5.5 m/s.
- **Run energy** (OSRS wiki "Energy"): a 0-100% orb toggle; drains only while running, faster with
  weight (slower with Agility); restores while walking or standing; run switches off at 0 and walking
  is never blocked. Caelmor: same rules, generous values (90 s of running, 60 s to refill), no weight
  system (carried load counts instead), no Agility.
- **Click on blocked ground**: the client walks to the reachable tile nearest the click and does not
  refuse it. Caelmor: nearest walkable point, then points along the click line.
