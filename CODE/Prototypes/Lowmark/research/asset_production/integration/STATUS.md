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
| shield | 11 | pass in ready and block; iron also walk and run. Mirewrought, Steel and Stillsilver count 12 to 50 skin points in the ready stance. Close views at the hip show no visible contact, so these look like false counts from open backs |
| bow | 9 | pass; the string follows the hand and the limbs bend (male 48 cm draw, female 36 cm). The loosed string still grazes the male wrist on all nine |
| crossbow | 11 | pass in ready and aim, at most 3 stray points; iron also in walk and run. The Skirl stock fin clears the cheek |
| staff | 9 | pass in ready and cast, no overlap; Stormwood also in walk and run |
| gathering tools | 6 | knife, prybar and hammer sit right in the hand; rod and sickle pass in their own moves; the net passes with its bag moved to the other side |

The 24 weapons whose files changed in 25551be were rerun on both bodies, overlap check and pictures: all pass.

## Worn pieces (both bodies)

| Piece | Poses tested | Result |
|---|---|---|
| base shirt and trousers | rest, chop, slash, run | pass; at most 10 visible skin points |
| iron set, fourth build (ed1345f) | chop wind-up and hit, two-handed slash, run; viewed on both bodies | works as a set. The dark slits on the shoulder caps and hip plates are gone. Thrust and block were viewed on the third fit |
| Steel, Copper, Skirl (28bee86) | chop wind-up and hit, two-handed slash, block, bow draw, run; close views of chest and hips | work as sets. Steel was tested before its helmet changed in 288a3b8. Copper was retested in the chop and slash after its strap fix |
| Boarhide (9d1445b) | chop wind-up and hit, slash, bow draw, run | passes; bristles clear the head and arms |
| Homespun robe | walk, run, chop, bow draw, staff cast | works without extra bones. Walk is clean. After the panel fix the run shows only small slits. Hood and cowl clear the shoulders. The nod is not tested |
| Cinderbrand, Mirewrought (288a3b8), Stillsilver (ed32286 torso, 288a3b8 rest) | chop wind-up and hit, slash, bow draw, run; close views of chest and hips | work as sets. Hooks, wave and terraced shoulders clear the head and arms. Block is not tested. The new Stillsilver torso was rerun in the chop and run only |
| Ashsteel, Deepwrought, Hollowglass (b41c109) | chop wind-up and hit, block, bow draw, run, walk; close views of chest and hips | pass as sets. Hollowglass shoulder glass comes close to the helmet in the run without visible contact |
| Dawnmetal (b41c109) | same | works, two flaws listed below |
| Goat Leather, Ridge Wool (b41c109) | same | work, flaws listed below. Ridge Wool walks cleanly without extra bones |
| Iron and the eight sets above, after the collar and hip plate fix (b41c109) | chop wind-up and hit, run | hip plates are clean on every set. Collar result below |
| iron set, first version | also walk and bow draw | not repeated on later fits |
| 30 hairstyles, 10 beards (ed1345f) | rest, run, bow draw, chop; all viewed (`hair_on_male.jpg`, `hair_on_female.jpg`, `beards_on_male.jpg`); each beard with hair_short_swept | hairline, ears and nape fit. None slides on the head |
| 12 long styles and 2 long beards | head turned 55, nod 30 down, 25 back; bare and over the iron collar | see Long hair below |
| iron helmet over 14 hairstyles, 2 beards | rest, run, bow draw, chop | all 14 hairstyles show through or stick out, so closed helmets must hide hair. Both beards look right and stay visible |

The second hair pass (ed32286) was rerun: 16 hairstyles and all 10 beards at rest, run, bow draw and chop, all viewed. The fit is unchanged. The head turns and nods below were run on the first pass.

Open armour defects, none blocking:

- Collar, left side, left arm raised (chop wind-up). Fixed on Steel, Skirl, Stillsilver and Cinderbrand. Copper still shows a patch of skin on the female and Mirewrought a dark wedge of undershirt on the female. Iron shows blue undershirt on both bodies.
- Goat Leather: dark brown patches come through the coat over the seat in the run, largest on the female, and small ones through the boots.
- Dawnmetal: the top of the shin plate stands well clear of a bent knee, like a lip. The pale chest piece folds up in the run.
- Ridge Wool: the mantle stands up in stiff points in the bow draw, with ragged undershirt under the arm. A small dark patch shows on the male's back in the chop. The skirt has small slits in the run, like Homespun.
- Under the armpit in the bow draw the undershirt edge looks jagged on every plate set.
- Skirl shoulder fins swing widely with the arm. They touch nothing; this is a look question.

Pictures: `armour_sets_chop.jpg` (eight sets, both bodies, chop wind-up), `armour_sets_chop_2.jpg` (the six newer sets), `iron_set_game_camera.jpg` (game's default camera and closer), `iron_set_both_bodies.jpg`, `weapon_fit_both_bodies.jpg`.

### Long hair

Share of hair points inside the bare body, at rest and at the worst head pose. Some is always sunk at the roots, so read the change.

| Style | Rest | Worst | What shows |
|---|---|---|---|
| hair_straight | 7% | 17%, head back | ends sink into the shoulders; stands off the back on a nod; the iron collar cuts it in the bow draw |
| hair_twin_braids | 11% | 23%, nod | braids pass into the chest; float forward with the head back |
| hair_side_braid | 8% | 16%, nod | same as the twin braids |
| hair_shoulder | 8% | 16%, head back | ends sink into the neck and the iron collar |
| hair_waves | 5% | 10%, head back | slight |
| beard_long_beard, beard_braided_beard | 19%, 16% | 20%, 19% | bare is fine; both sink into the iron collar on a nod |
| hair_crest_braid | 8% | 13%, head back | slight |
| hair_medium, hair_curly, hair_high_tail, hair_low_tail, hair_tied_back | | within 4 points | fine |

Recommended, not done: let the lower part of straight, shoulder and waves follow the existing neck and upper spine bones. Give the two braid styles one swing bone per braid. Beards can stay rigid. The other styles need nothing.

## Movement families (`tools/char/lab/lab_moves.py`)

| Family | Clip | State |
|---|---|---|
| one-handed slash | slash_1h | works; free wrist now straight |
| one-handed impact, hatchet, mace | impact_1h | works |
| two-handed slash | slash_2h | works; male wrists now peak at 68 degrees, was 105 |
| two-handed impact | impact_2h | works; shoulder corner at the wind-up removed |
| thrust | thrust | works with spears and polearms |
| close combat | stab | works; wrist now straight |
| archery | bow | works with a bending string on all nine bows |
| crossbow | crossbow | works with all 11 models |
| spellcasting | cast_staff | works with all nine staves; stands more upright so the foot clears the thigh |
| shield | block | works; lowered so the eyes stay clear |
| gathering | mine, impact_1h, rod_cast, rod_wait, net_scoop, reap | works on both bodies; wrists peak at 61 degrees or less in the four new moves. Prybar and hammer use impact_1h, the knife has only a stance |
| ready stances | nine ready_* | done |
| carrying over walk and run | carry_1h, 2h, pick, great, spear, staff, xbow, shield | viewed on both bodies. Carry clips move the arms only |

Weapon class coverage was checked against pre-Evolution of Combat RuneScape's stab, slash and crush split by weapon type (oldschool.runescape.wiki, Attack types and Weapons/Categories). No timings or animations were taken from it. Its fishing wiki page lists separate net, rod and harpoon animations (runescape.wiki/w/Fishing), which is the grouping used here; nothing was found for sickles. A search for how its helmets treat hair and beards found no source, so the helmet rule here is our own.

## Crowd cost (1600 x 900, shadows on, male body)

Middle of four runs, with the lowest and highest run in brackets. Milliseconds per frame.

| Characters | Card | Bare | Armour in five pieces | Armour merged into one mesh |
|---|---|---|---|---|
| 25 | RTX 5070 | 3.6 (3.0-5.4) | 7.8 (6.5-10.0) | 5.2 (3.9-5.8) |
| 50 | RTX 5070 | 6.7 (5.8-9.2) | 13.6 (10.8-17.4) | 9.3 (7.0-10.4) |
| 100 | RTX 5070 | 14.0 (11.1-17.1) | 25.6 (19.6-31.3) | 16.7 (13.8-20.4) |
| 25 | Radeon 780M | 5.3 (4.5-6.7) | 8.8 (7.6-9.8) | 6.3 (5.7-8.9) |
| 50 | Radeon 780M | 8.6 (7.6-11.0) | 13.9 (13.1-15.6) | 11.1 (9.8-14.4) |
| 100 | Radeon 780M | 15.3 (14.6-16.9) | 27.9 (22.3-30.5) | 22.4 (18.6-23.1) |

- Merging saves about a third on the RTX 5070 and about a fifth to a quarter on the Radeon. At 25 and 50 characters the Radeon ranges overlap.
- Triangles go down with armour on (18,982 against 21,346 per character, shadow pass included) because covered skin is dropped. The cost is draw calls: 2 per bare character, 14 in armour and a sword, 6 when the five pieces are merged into one mesh.
- Priorities: merge worn pieces when equipment changes, hide covered skin, then fewer shadow casters at a distance.
- Measured in the lab with the browser and Blender running (processor 23 to 53% busy), always in the order bare, pieces, merged. It is not the live game, and a quiet PC would give tighter numbers.

## Lessons

- Pictures from behind are needed. Counting overlap between item and body missed an arm passing through the character's own back. The bake now reports arm against trunk.
- An axe lands edge-first only if the forearm comes down on to the haft. A straight arm in line with the haft lands it flat. The bake now reports how far the edge is off at the hit.
- 0.27 m below the origin is the practical limit for a two-handed butt.
- The fitting files sit about 2 cm behind the runtime rig. Skinned pieces line up by the hip joint; head pieces need the fitting-file socket.
- Two plates that cross a joint need one shared blend, or 1.5 cm of clearance at full bend.
- A bending plate with an inner face needs the same weights and the same triangle split on both faces, or no inner face.
- Skin mostly ringed by covered skin should be hidden too. This removed the sliver at the male armpit.
- Gloves hide the whole hand, not only the skin directly under them.

## For review

- Closed helmets hide hair and keep beards.
- Bones for long hair, as recommended above.
- Skirl fins: keep the wide swing, or make them follow the arm less.
- Hair and beards never hide skin. A helmet hides only skin that moves with the head. My first version broke this and opened holes in the neck on a nod.
- Both bodies, in particular whether her face still looks right.
