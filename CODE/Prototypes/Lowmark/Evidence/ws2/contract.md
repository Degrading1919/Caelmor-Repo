# WS2 host contract: movement, run energy, combat (additive to WS1 v1)

Owner: Systems Engineer (WS2). Reader: client engineer. Status: **implemented** in `Host/` (final build
`.work/ws2/binb`; see section 6). Everything is additive. WS1 fields and ops keep their meaning.
Unknown input fields are still rejected, so the client sends only `n op key x z a`.

## 1. Input (client to host)

| op | key | x / z | Effect |
|---|---|---|---|
| `move` | – | world x, z | Unchanged shape. A click on blocked ground walks to the **nearest walkable point** (within about 16 m). If that point cannot be reached (for example across water), the host tries a few points back along the click line towards the player. Notices only when nothing works: `Nothing walkable there` / `Cannot reach there`. The old `Blocked · choose open ground` notice is gone. |
| `sprint` | – | `x` = 1 on, 0 off | **The run toggle** (no longer a held key). Turning it on at 0 energy is refused (`d` counts it). Persists in the save. |
| `run` | – | `x` = 1 / 0 | Alias of `sprint`. |
| `retaliate` | – | `x` = 1 on, 0 off | Auto-retaliate setting (default on). Persists. |
| `attack` | enemy id | – | Same shape. The player now **locks on**: walks to the enemy, follows it as it moves (re-plans when it moves more than 1 m) and auto-attacks at weapon speed until the enemy is defeated, the player gives any other order (`move`, `act`, `talk`, `cancel`...), or the player respawns. The 24 m in-view rule still applies. |
| `cancel` | – | – | Also stops fighting. |

## 2. Frame fields (top level)

| field | type | sent | meaning |
|---|---|---|---|
| `e` | int 0–100 | on change, full refresh | Run energy (floor of the exact value). Client reads `f.e` into `me.energy`. |
| `rn` | 0/1 | on change, full refresh | Run toggle as the host holds it. Drops to 0 by itself when energy reaches 0; only the player turns it back on. |
| `hp` | [cur, max] | on change, full refresh | The player's own health. |
| `dst` | [x, z] or [] | on change, full refresh while set | The host's move destination in centimetres after snapping (end of the planned path; for an approach or attack, the point being walked to). `[]` when cleared (arrived, in reach, cancelled, refused). Draw the destination marker here. |
| `hits` | array | the tick it happens | Hits resolved this tick within 24 m of you: `[[src, dst, amount, kind], ...]`. `src`/`dst`: enemy id string (e.g. `"silt1"`) or player entity key number (same as `me` and the keys in `p`). `amount`: damage (0 on a miss). `kind`: `"hit"` or `"miss"`. |
| `en` | array | on any change, full refresh | Live enemies within 24 m that are active for you: `[[id, x, z, hp, max, state, tgt], ...]`; x, z in centimetres. `state`: 0 idle/roaming, 1 chasing/fighting, 2 walking home (leash). `tgt`: entity key of the player it is fighting, 0 for none. Rows are only sent for enemies whose values changed. |
| `eg` | string[] | when it happens | Enemy ids that left your `en` set (out of range, defeated, or no longer active for you). |

In `v` (the view JSON):
- `near[]` enemy entries keep `x z hp wind lvl opts` (x, z now the live position) and gain `max`.
  `wind` > 0 while the enemy winds up a strike on you (its telegraph).
- `v.me` gains `run` (bool), `energy` (0–100), `retaliate` (bool), `fighting` (enemy id or `""`).

## 3. Run energy (values provisional, PROVISIONAL.md WS2)

- 0–100. Drains only on ticks the player actually moves while running: 100 over 90 s of running
  (x1.5 while carrying a load; the gameplay has no item weights, so weight is otherwise ignored).
- Refills while walking or standing: 100 over 60 s.
- At 0, run switches off (`rn` 0) and the player keeps walking. Walking is never blocked.
- Walk 3 m/s, run 5.5 m/s (unchanged production speeds).
- Saves carry optional `energy`, `run`, `retaliate`; older saves load with 100, off, on.

## 4. Combat (host authoritative, 10 Hz ticks)

- Every attack rolls accuracy (uniform 0..A) against the defender's defence roll (uniform 0..D);
  hit if the accuracy roll is higher. On a hit, base weapon damage, then armour mitigation
  (no armour can be worn yet, so mitigation is currently 0). Ratings: player A = 20 + 4 x Melee level,
  player D = 16 + 4 x Melee level; enemy A = D = 8 + 2 x its authored damage.
- Player weapon speed: content `tuning.attackTicks` (2.0 s), damage `tuning.damage`.
- Enemy strikes keep the authored telegraph (`windup`), then resolve against the locked target if it is
  still within reach (+0.8 m); then the authored `cooldown`.
- Enemies roam in a box round their spawn. Aggressive (shallows vermin) engage eligible players within
  the authored leash radius of the spawn; Defensive (geese) only inside their territory; Passive (boar)
  only once attacked. They pursue at 3.2 m/s (faster than walking, slower than running). Beyond the
  maximum range from spawn, or with the target out of reach for 3 s, they walk home and recover.
  Enemies never flee. Authored boundaries (`boundaryTarget`) still limit where a fight can happen.
- Auto-retaliate: an attacked idle player (not moving, no order, not channelling, not talking) starts
  fighting the attacker, on a hit or a miss, while `retaliate` is on.

## 5. Notes for the client

- Health bars: use `en` (hp/max) for enemies near you; `hp` for yourself. Peers' health is not sent.
- Hit splats: `hits` gives both your swings and strikes on you, and fights of other players within 24 m.
- Enemy movement: interpolate `en` positions like `p`.
- The land beside the far-bank roads is now walkable (fields and woods), except water, steep ground and
  the Landing's river reach. Tree trunks drawn by `core/verge.js` are random per tile and are not solid
  on the host (see escalations).

## 6. Verification

`./tools/host.ps1 -Run bench proof` (now includes 23 WS2 checks), `cdr6` 25/25, `coop 4`, `spread 60`,
all 0 deadlines. Socket check `.work/ws2/ws2test.mjs` 13/13 against a host on 4321.
