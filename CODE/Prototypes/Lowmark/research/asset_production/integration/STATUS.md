# Player character integration status

Only tests that were actually run are listed. "Both" means the refined 5k male and the reworked 5k female copy. Neither body is frozen and the live game is unchanged.

## Foundations

| Item | State | Tested | Result | Issues |
|---|---|---|---|---|
| Male foundation | ready for experimental fitting | rig, 14 poses, grip, fist, clips | 81% of a 20 mm radius haft enclosed | none blocking |
| Female foundation (reworked copy) | ready for experimental fitting | rig, 14 poses, grip, fist, clips | 75% enclosed, was 67%; one closed piece | thumb lies along the haft rather than wrapping it |
| Conventions | published | handle radius at 15, 20, 25 mm | see CONVENTIONS.md | 25 mm is too thick |

## Weapons and shield

Every file ran in its own ready stance and strikes on both bodies (`lab_run.mjs batch`), with overlap checks. Close-up pictures were viewed for the male battleaxes, warhammers, greatswords, polearms, shield and bow, and the female maces and pickaxes. The other groups were judged by the overlap check only.

| Type | Files | Result |
|---|---|---|
| battleaxe, warhammer, greatsword, polearm, spear, hatchet, dagger, mace | 11 each | pass; at most 4 stray points |
| sword, curved sword | 11 each | pass; up to 3 points touch the wrist on some |
| pickaxe | 11 | pass, after its own ready and carry poses (the back point touched her cheek in the axe stance) |
| iron_shield | 1 | pass in ready, block, walk and run |
| timber_bow | 1 | pass; the string follows the hand and the limbs bend (male 48 cm draw, female 36 cm). The loosed string still grazes the male wrist |
| crossbow | 0 | aim, ready and run tested with a stand-in only |
| staff | 0 | walk tested with a stand-in only |

Several blades and heads were rebuilt in 25551be after this run. Their grips are unchanged, but the new shapes have not been rerun.

## Worn pieces (both bodies)

| Piece | Poses tested | Result |
|---|---|---|
| base shirt and trousers | rest, chop, slash, run | pass; at most 10 visible skin points |
| iron set, revision 2 (head, torso, legs, feet, hands), 5,258 triangles | rest, chop wind-up and hit, thrust, block, run, with weapons in hand | works as a set. Left to fix: dark slits in the shoulder cap at the top of the chop, and in the hip plate at the hit; a sliver of skin at the male front armpit in the thrust |
| iron set, revision 1 | also walk and bow draw | not repeated on revision 2 |
| hair_tousled, hair_low_bun, short beard | rest, run (bow draw and chop before the socket correction) | fit at hairline, ears and nape. The long bun touches nothing in these poses |
| helmet over hair | rest, run | beard works; tall hair and the bun break through, so closed helmets must hide hair |

Pictures: `iron_set_both_bodies.jpg`, `weapon_fit_both_bodies.jpg`.

## Movement families (`tools/char/lab/lab_moves.py`)

| Family | Clip | State |
|---|---|---|
| one-handed slash | slash_1h | works; free wrist now straight |
| one-handed impact, hatchet, mace | impact_1h | works |
| two-handed slash | slash_2h | works; male wrists still bend about 100 degrees for a moment |
| two-handed impact | impact_2h | works; shoulder corner at the wind-up removed |
| thrust | thrust | works with spears and polearms |
| close combat | stab | works; wrist now straight |
| archery | bow | works with a bending string |
| crossbow | crossbow | aim and shoot, tested with a stand-in |
| spellcasting | cast_staff | works with a stand-in staff |
| shield | block | works; lowered so the eyes stay clear |
| gathering | mine, impact_1h | works |
| ready stances | nine ready_* | done |
| carrying over walk and run | carry_1h, 2h, pick, great, spear, staff, xbow, shield | viewed on both bodies. Carry clips move the arms only |

Weapon class coverage was checked against pre-Evolution of Combat RuneScape's stab, slash and crush split by weapon type (oldschool.runescape.wiki, Attack types and Weapons/Categories). No timings or animations were taken from it. A search for how its helmets treat hair and beards found no source, so the helmet rule here is our own.

## Crowd cost (1600 x 900, shadows on, median frame in ms, male body)

| Characters | RTX 5070: bare / armour in pieces / merged | Radeon 780M: bare / pieces / merged |
|---|---|---|
| 25 | 3.0 / 6.2 / 5.7 | 6.0 / 11.2 / 6.1 |
| 50 | 5.3 / 11.1 / 8.8 | 10.6 / 19.8 / 11.9 |
| 100 | 10.6 / 21.8 / 15.8 | 19.3 / 29.2 / 23.6 |

- Triangles go down with armour on (18,982 against 21,346 per character, shadow pass included) because covered skin is dropped. The cost is draw calls: 2 per bare character, 14 in armour and a sword, 6 when the five pieces are merged into one mesh.
- Priorities: merge worn pieces when equipment changes, hide covered skin, then fewer shadow casters at a distance.
- Measured in the lab with other programs running, one run per case. It is not the live game.

## Lessons

- Pictures from behind are needed. Counting overlap between item and body missed an arm passing through the character's own back. The bake now reports arm against trunk.
- An axe lands edge-first only if the forearm comes down on to the haft. A straight arm in line with the haft lands it flat. The bake now reports how far the edge is off at the hit.
- 0.27 m below the origin is the practical limit for a two-handed butt.
- The fitting files sit about 2 cm behind the runtime rig. Skinned pieces line up by the hip joint; head pieces need the fitting-file socket.
- Two plates that cross a joint need one shared blend, or 1.5 cm of clearance at full bend.
- Gloves hide the whole hand, not only the skin directly under them.

## For review

- Closed helmets hide hair and keep beards.
- Both bodies, in particular whether her face still looks right.
