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

Early check only. The revised set was still being changed (builds saved between 9:26 and 9:36 AM Eastern), so the finished set
needs the full run again.

| | Overnight, male / female | Revised, male / female |
|---|---|---|
| Metal plates that stretch | 10 on each body, down to about 35% of their size | none in any movement or pose |
| Movements with skin coming through | 19 / 4 of 44 | 2 / 0 of 44 |
| Triangles worn | 5,743 / 5,679 | 13,786 / 13,736 |
| GPU vertices worn | 5,870 / 5,986 | 13,713 / 13,703 |
| Meshes and materials | 5 and 5 | 5 and 5 |

Open on the revised set, both bodies unless noted:

| Problem | Where seen | Label |
|---|---|---|
| Rear hip plate and the side plates cut through each other, up to 35 mm | almost every movement | weighting: hips against thigh, needs clearance or a different split |
| Dark slits in the rear hip plate below the belt | female crouch (stress); gone on the male in the later build | geometry |
| Chin of the helmet sinks into the collar, up to 28 mm | hit reaction, head down (stress), run | attachment and geometry: collar height |
| Lower shoulder plates flip up beside the helmet and their front corners cross | overhead (stress) only | geometry, minor |
| Hammer head passes through the helmet, haft through the hip plates | two-handed carry, walk and run | animation: carry pose, also true of the overnight set |
| Shield edge cuts the glove and breastplate | block, shield carry | animation: also true of the overnight set |
| Long beards come out through the chin plate (goatee 38%, braided 30%) | at rest | attachment: a closed helmet should hide beards too |

Good: knee cap in crouch, kneel, run and high step; armpit; elbow; collar in head turns; chop, bow and slash at the shoulder.
Not tested yet: anything textured, and Serpent and Echohewn, which do not exist yet.
In mixed outfits the weak place is a soft hood over Steel's collar, which cuts through by up to 34 mm.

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
