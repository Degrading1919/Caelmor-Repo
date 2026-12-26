# Player character integration status

Only tests that were actually run are listed. "Both" means the refined 5k male and the reworked 5k female copy. Neither body is frozen and the live game is unchanged.

## Foundations

| Item | State | Tested | Result | Issues |
|---|---|---|---|---|
| Male foundation | ready for experimental fitting | rig, 14 poses, grip, fist, clips | 81% of a 20 mm radius haft enclosed | none blocking |
| Female foundation (reworked copy) | ready for experimental fitting | rig, 14 poses, grip, fist, clips | 75% enclosed, was 67%; one closed piece | thumb lies along the haft rather than wrapping it |
| Conventions | published | handle radius at 15, 20, 25 mm | see CONVENTIONS.md | 25 mm is too thick |

## Weapons and shield (rough geometry, close-ups in four views plus overlap checks)

| Item | Bodies | Poses tested | Result |
|---|---|---|---|
| iron_sword | both | ready, slash at three moments, block | passes; the same 4 to 7 points overlap in every pose, so the pommel end appears to graze the wrist. A 1 to 2 cm shorter grip would clear it |
| skirl_warhammer | both | ready, two-handed chop, walk (female) | passes |
| steel_greatsword | both | ready, two-handed slash through to the return, run (female) | passes |
| timber_bow | both | full draw | hand fits; **string bending not tested** |
| iron_shield | both | ready, block | passes after the inner face was deepened; the male forearm still grazes the boards in the block |
| iron_battleaxe, skirl_battleaxe | both | ready, two-handed chop | pass |
| the other nine battleaxes | none | not tested | same grip and butt dimensions as the two above |

## Movement families (`tools/char/lab/lab_moves.py`)

| Family | Clip | State |
|---|---|---|
| one-handed slash | slash_1h | baked and viewed; the free left wrist bends a lot |
| one-handed impact, hatchet | impact_1h | baked and viewed with a stand-in axe |
| two-handed slash | slash_2h | baked and viewed with the greatsword |
| two-handed impact | impact_2h | baked and viewed with the warhammer and battleaxes |
| thrust | thrust | baked and viewed with a stand-in spear |
| close combat | stab | baked and viewed with a stand-in dagger; right wrist bends a lot |
| archery | bow (existing) | viewed with the timber bow |
| crossbow | none | not started |
| spellcasting | cast_staff | baked and viewed with a stand-in staff |
| shield | block | baked and viewed with the iron shield |
| gathering | mine | baked and viewed with a stand-in pickaxe |
| ready stances | seven ready_* | baked; 1h, 2h, great and shield viewed up close |
| carrying while moving | five carry_* over walk and run | 2h, great, spear viewed on the female; staff and shield not yet viewed with moving legs |

Weapon class coverage was checked against pre-Evolution of Combat RuneScape's stab, slash and crush split by weapon type (oldschool.runescape.wiki, Attack types and Weapons/Categories). No timings or animations were taken from it.

## Lessons

- Pictures from behind are needed. Counting overlap between item and body missed an arm passing through the character's own back. The bake now reports arm against trunk.
- An axe lands edge-first only if the forearm comes down on to the haft. A straight arm in line with the haft lands it flat. The bake now reports how far the edge is off at the hit.
- 0.27 m below the origin is the practical limit for a two-handed butt.
