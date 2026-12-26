# Tests for the benchmark sets (Steel, Stillwater Serpent, Echohewn)

Experimental, 26 December 2026. Covers section 8 of `benchmarks/BRIEF.md`, the speed half of section 5 and the
matched views of section 9. Nothing here touches the live game. Fitting limits are in `BENCHMARK_LIMITS.md`.

## How to run (from the Lowmark folder; pictures and numbers go to `.work/char/suite/`, not committed)

| Command: `node tools/char/lab/lab_suite.mjs ...` | What it does | Time |
|---|---|---|
| `test --wear steel --from benchmarks --sheet --out steel_new` | 29 movements scanned every 0.08 s and 15 stress poses, both bodies; a picture of each at its worst moment, close-ups of the 12 worst findings | 1 min |
| `near --wear steel --from benchmarks --spots "STRESS crouch@0:shin_L:40"` | close view of any moment and bone | seconds |
| `mix --sets benchmarks:steel,models:boarhide,models:ridgewool` | nine outfits in which every neighbouring pair of pieces from three sets meets once | 2 min |
| `hair --heads benchmarks:steel_head` | every hairstyle and beard under a head piece, with the share that comes out through it | seconds |
| `board --sets models:steel,benchmarks:steel --concept research/.../sheet.png` | matched before-and-after sheet: concept, shape only, neutral light, game daylight and finish, game camera at true pixels, mesh, without head piece, poses, single pieces, pack icons, counts | 20 s |
| `cost --wear steel --gpu high-performance` or `low-power` | crowds of 1, 25, 50, 100 in shuffled order with the background load recorded | 2 to 4 min |

Give each run its own `--out` name: two threads use this folder. Each run writes `build_<mode>_<out>.json` with a hash and
save time per piece, and warns when a piece was saved again during the run.

## What the test looks for

- **skin**: visible skin that came out through the shell that covered it at rest.
- **layer**: one shell come out through another that covered it at rest. Some are out of sight, so look at the close-up.
- **stretched**: a metal shell whose edges change length by more than 5 percent.
- **item**: a held item cutting into a worn piece, away from the hands.
- **open**: places where skin was removed and nothing lies over it. Counts high at bent toes and knees without a visible
  hole, so it is only a hint. Hands are left out.

A flagged item is a place to look, not a verdict. Every problem is then labelled by eye:
**geometry** (shape or clearance), **weighting** (which bone, how much), **animation** (the pose itself drives it) or
**attachment** (socket, held-item position or head-piece mounting).

There is no clip for crouch, kneel, an overhead hold, lunge or head turns. Those are hand-set stills and every
picture says STRESS POSE. Hit reaction and defeat are real clips; the hit is laid over the idle, as in the game.

## Steel: overnight set against the revised, untextured set

Full run on commit efd7a9b (files saved 9:47 AM Eastern, 26 December; none changed during the run). The independent review
(`benchmarks/review/STEEL_GEOMETRY.md`) asks for shape changes, so the next build needs this run again.

| | Overnight, male / female | Revised, male / female |
|---|---|---|
| Metal plates that stretch | 10 on each body, down to about 35% of their size | none in any movement or pose |
| Movements with skin coming through | 19 / 4 of 44 | 2 / 0 of 44, at most 3 points |
| Triangles worn | 5,743 / 5,679 | 13,854 / 13,834 |
| GPU vertices worn | 5,870 / 5,986 | 13,769 / 13,777 |
| Meshes and materials | 5 and 5 | 5 and 5 |

Open, both bodies unless noted. Depths are the deepest point found.

| Problem | Where seen | Label |
|---|---|---|
| Sleeve and mail bulge through the chest plate at the armhole, 34 mm | cast, 26 movements (male), 14 (female) | geometry: see the trial below |
| Shoulder plate and chest plate cross with a ragged edge | cast 3.84 s | attachment: two rigid plates on different bones |
| Side hip rows cut the rear plate, about 30 mm, down from about 30 movements | 10 and 6 (male), 7 and 6 (female) | weighting: hips against thigh |
| Waist plate crosses the belt and hip layer, up to 35 mm | hit 1.04 s, chop 0.56 s, bends | geometry: clearance at the belt |
| Dark slits below the belt at the back | female crouch (stress) | geometry |
| Dark slit in the front hip plate beside the buckle | female chop 0.56 s | geometry |
| Knee front is bare mail at deep bend | crouch (stress) | weighting. An earlier version of this page called the knee good; the test cannot see bare mail and the reviewer is right |
| Helmet neck layer against the collar, 28 mm | 3 movements (male), 9 (female) | geometry: collar height |
| Toe plate and foot plates cross the sole, 35 mm | 10 movements with a bent toe | weighting: rigid plates over a soft sole |
| Lower shoulder plates flip up beside the helmet | overhead (stress) only | geometry, minor |
| Hammer passes through helmet and hips; shield edge cuts glove and breastplate | carry, run, block | animation: the overnight set has it too |

**Weighting trial for the armhole.** In memory only, the under-layer points covered by a chest or hip plate were tied to that
plate's bone. Tying trunk points only (99 on the male) changed none of the crossings. Tying sleeve points as well lowered the count by 8%
but raised movements with skin showing from 2 to 9 and tore the sleeve on the female. So weights alone do not cure it. Remove the
covered part of the sleeve and mail under the plate, keeping a margin at the armhole, or cut the armhole wider.
The female's trunk-only trial is void, because her files were saved again before it ran.

**Hair.** Most hairstyles come out through the closed helmet (male tousled 21%, shoulder 35%; female coiled 79%, twin braids 36%), so it
must hide hair. Beards come out too: goatee 38%, braided 30%, long 25%, full 23%, circle 18%, short 11%. Moustaches fit.

**Mixed outfits** with the overnight Boarhide and Ridge Wool, worst first: the Ridge Wool hood against Steel's collar (33 mm, visible
standing and walking), the Steel helmet's neck layer against other collars (up to 34 mm), Steel's waist plate over other sets' legs
(up to 35 mm in a run), Steel's hips through the Boarhide coat (up to 24 mm), and Steel forearms against other torsos in casting (24 mm).
Collar height and waist need one shared limit across sets.

Not tested yet: anything textured, Serpent and Echohewn.

## Speed (provisional)

**Every run below is flagged.** A hidden browser left running by earlier work used about 25% of the main card and 7% of the
integrated one throughout, and all other programs together took 14 to 33% of the processor (up to 44% in the revised Steel run).
Repeated runs of the overnight set mostly agree within a few percent, so comparisons between rows hold better than the absolute times. Repeat when the PC is quiet.
A run is flagged when other programs average over 15% processor or 8% of the card under test, or when it is 25% slower
than the median of its own kind. Power plan: Silent. Male body, sword, shadows, 1600 by 900, median frame in ms.

Overnight Steel:

| Build | Draws per character | Triangles worn | RTX 5070: 25 / 50 / 100 | Radeon 780M: 25 / 50 / 100 |
|---|---|---|---|---|
| No armour | 2 | 0 | 3.3 / 6.2 / 12.7 | 5.1 / 8.4 / 16.2 |
| Five separate pieces and sword | 14 | 5,743 | 6.8 / 12.2 / 23.0 | 8.4 / 14.4 / 26.6 |
| Pieces merged into one mesh | 6 | 5,743 | 4.4 / 8.6 / 17.0 | 6.3 / 11.3 / 20.5 |
| Merged, twice the triangles | 6 | 11,486 | 4.4 / 9.0 / 17.3 | 6.6 / 11.9 / 22.5 |
| Merged, four times the triangles | 6 | 22,972 | 4.5 / 8.7 / 17.9 | 7.5 / 13.5 / 25.5 |
| Merged, no shadows | 4 | 5,743 | 3.5 / 6.8 / 14.3 | 5.2 / 8.7 / 17.2 |

Revised Steel (13,490 triangles, an earlier build), Radeon 780M only: separate pieces 8.8 / 14.8 / 28.7, merged 6.5 / 13.2 / 24.4.
This run was the least steady, with up to 20% between repeats.

What this shows so far:
- The number of separate meshes costs more than triangles. At 50 characters, separate pieces add 3 to 4 ms over
  merged ones (one mesh for all five pieces). Four times the triangles adds 0.1 ms on the RTX 5070 and 2.2 ms on the Radeon.
- Most of a frame is processor work, preparing draws and skeletons, not the graphics card.
- So 11,000 to 14,000 triangles a set looks affordable on this evidence if pieces are merged when worn. Textured pieces can
  only be merged when they share one texture sheet or array, so decide the texture layout with that in mind.
- For distance, a merged low version without its own shadow should save more than thinning triangles alone. Untested.

Baseline figures still missing: textures, and low versions for distance.
