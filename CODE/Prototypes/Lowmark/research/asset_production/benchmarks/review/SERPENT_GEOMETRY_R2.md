# Stillwater Serpent: untextured geometry, round 2

26 December 2026. Commit bc90068, both bodies. Advice only. Collin alone approves art.

**Verdict: Revise, but close. The hood and boots pass. Seven fixes remain, and only the first changes the design.**

![Evidence](serpent_geometry_round2.jpg)

| Piece | Verdict |
|---|---|
| Head | Pass |
| Torso | Revise: points 1, 2, 5, 6 and 7 |
| Hands | Revise: point 3 |
| Legs | Pass after point 4 |
| Feet | Pass |

## The 13 points from round 1
- **Fixed:** front scales sweep outward (1), armholes at the back (3), hand guard (6), skirt under the belt (7), skirt layers in the run (9), trouser folds (10), sole (11), ankle rim (12), vamp (13). The woman's nape is covered too.
- **Better, not finished:** chest panels (2), bracer straps and wrist rim (4, 5), back left strap (8).

## Must fix
1. **Chest wrap.** The padding is gone, but the pale panel now covers most of the chest and belly, so it reads as a bib. My round 1 note asked for broad panels and did not give a limit. On the sheet the pale panel is about a third of the front, between teal panels, and tapers at both ends. Narrow it, and bring back one teal panel above and one below. It must also continue round the back as a tapering pale band. Now only a thin edge line is left there.
2. **Man's front armhole.** The chest panel ends in a stepped edge and black sleeve corners stick out beside it. The woman's is clean, so match it.
3. **Bracer near the wrist.** Dark scraps show between the last strap and the pale rim, clearest on the woman. Thin dark spikes also stand out behind the straps on both bodies. Remove them and lay the straps down where they stand off at the back of the arm.
4. **Man's back left strap.** It is torn just above the hem, then goes under the rim and comes out again. Keep it on top to its end, as on the woman.
5. **Beside the brooch.** Thin pale and teal slivers from the scales' undersides show on both sides, and the neck folds end in a square cut beside the brooch on the man. This is right under the face. Hide the undersides and tuck the folds behind the brooch.

Added after the movement test (`integration/BENCHMARK_TESTS.md`, 6ba8de2), to do while the torso is open:

6. **Man's armhole in the run, 0.88 s, from behind.** The sleeve pushes a jagged point into the mantle. I first listed this as optional. It is only plain close up, but players see the run from behind most and it is best fixed before painting.
7. **Front mantle scale in casting, 2.4 and 3.84 s.** The cloth over it cuts it off in a straight line, clearest on the man. It is visible in my own pictures and I should have listed it.

## Optional
- Corners of the side scales poke out beside the straps just under the belt.
- The ankle rim is broken by the shoe at the front. Raise it a few millimetres.
- Thigh strap edge at 0.1 s of the run: accepted.

## For the worn and moving review
In casting, the bracer cuts into the vest and leaves a pale fringe above the belt. It shows at middle distance on both bodies. The arm passes through the body there, so the movement may be the cause.

## Size
19,760 and 19,586 triangles. This is slightly over the suggested 19,000, and I would not cut detail for it. The speed test in `integration/BENCHMARK_TESTS.md` covers this version, but its author marks the run as possibly disturbed by other work on the computer.

## Method
view.py in color, gray and black, close views of each area, and 18 different moments or views per body in the movement lab. I looked at stills, not at every frame, and did not repeat the 96 px check or the crouch.
