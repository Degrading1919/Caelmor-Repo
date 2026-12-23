# WS2 escalations and notes

1. **Solid tree trunks: RESOLVED** (client export `layout/verge_trunks.json`, host collision; see FRAMEWORK.md). Remaining: the exporter `.work/ws2/ui/trunks.mjs` should move to `tools/` before it is committed. Original note: The host now treats the land beside the far-bank roads as
   walkable except water, steep ground and the Landing river reach. Trees and hedges are drawn by
   `core/verge.js` from a per-tile JS random generator, so the host cannot know where trunks stand and
   players can walk through them. Fix options: (a) the client derives trunk positions from a host-published
   list (e.g. `world.json` `open.trunks`, generated in `layout/`), or (b) port the verge generator to
   `layout/` so both sides read the same placements. Needs the client engineer (core/ is theirs).
2. **Enemy roles are a host table, not content.** `LowmarkGameplay.json` and its schema are strict, so
   the role (Passive/Aggressive/Defensive), threat radius, maximum range and roam box live in
   `Host/Encounters.cs`, keyed by family name from the encounter requirements. A schema proposal
   (additive `role`, `threat`, `maxRange`, `roam` on enemies) belongs to the Schema & Content Engineer.
3. **Armour.** Mitigation is wired (`Encounters.Mitigate`) but armour is 0 for everyone: there is no
   equipment system (WS1 escalated the same gap). Material armour needs the equipment work.
4. **Weapon speed and damage** come from `tuning.attackTicks`/`tuning.damage` (one weapon). Per-weapon
   speed needs weapon items (content).
5. **Water-bound vermin.** The requirements say shallows vermin are hard-leashed to their water volume.
   The host uses a radius from spawn instead (no per-enemy water volume exists in data).
6. **Telegraph kept.** Enemy strikes keep the authored windup (Phase 1.3 "readable telegraphs"); a
   running player can still leave reach during a windup. Walking does not escape (chase is faster than walk).
7. **`.work/ws2/bin` was locked** by a host process I did not start (`dotnet .work/ws2/bin/LowmarkHost.dll`,
   pid 38960, started 13:41). It holds my first build (no WS2 proof checks, no path-retry fix). The final
   build is `.work/ws2/binb`; copy it over `bin` once that host stops, or point `LOWMARK_BIN` at `binb`.
