# Slag beetle plate: geometry

29 December 2026. **Rebuilt from the version 2 brief** after Collin's review ("Needs stronger carapace identity, especially from the front."). Untextured, both bodies. Changed after the first focused review; waiting for the second look. Not in the game. The earlier version is in the history at 657208ed.

Brief: `../briefs/ranged/08_SLAG_BEETLE_PLATE.md`. Build: `slagbeetle.py`. Pictures: `slagbeetle_geometry.jpg`.

## What makes it its own
A closed carapace. Swollen shells part along a middle line on chest, shoulders, hips, knees, shins and back; bands lap beneath the chest; a collar shield lies over it; low ridges fan over hood, chest and back.

## Counts, male / female
| Piece | Triangles |
|---|---|
| head | 1,370 / 1,369 |
| torso | 8,989 / 8,994 |
| hands | 2,604 / 2,602 |
| legs | 4,914 / 4,914 |
| feet | 4,086 / 4,086 |
| **Set** | 21,963 / 21,965 |

## How it is built
- Chest: two shell halves that meet in a split down the front, wrap under the arms and run to a point above the belt, with a dark rolled lip and two ridges a side. Three belly bands beneath, each tucked under the one above.
- Collar: a narrow shell over the top of the chest, split in the middle, with a point that runs into the split of the chest.
- Back: the wing cases, wider toward the shoulder blades and long enough to lap over the belt. Closed and close; over the belt their face stands about 3.5 cm off the body, because the belt lies beneath. They never open.
- Shoulders: three shells lapped down the arm, each flaring at its lip. The top one is split along the middle, with a notch in the lip. All follow the upper arm.
- Hips: the upper of the two shells has the split. In front one long shell scale with a split and a shallow point instead of the hide tab. Both have a thinner, harder lip (`HARD`).
- Knees and shins: the same split, worked into the shell.
- Hood: the shell stands 1 cm forward over the brow; three broader, lower ridges.
- A hidden ball of cloth fills the armhole.
- `Lie` reads a point on the finished face of a shell, for ridges (`vein`) and lips (`lip`). `cleft` is the split.
- Forearms, wires, belt, boots and trousers are unchanged.

## Choices against the brief
- No legs, jaws, horns or eyes; the ridges stay low.
- The gloss is left to the paint.

## Movement test
`lab_suite.mjs test`, 45 movements and poses on each body, 90 results.
- Skin in 10 results, 1 point each, all at the head, 2 to 7 mm, inside the hood.

Looked at with bare skin marked, both bodies: standing, walk, run at 0.2 and 0.5 s, casting at 1.2, 2.8 and 3.2 s, chopping at 0.7 s, bow, being hit. Not looked at: kneeling, crouching and overhead strikes.

## Known faults
- Running: the raised thigh still covers up to half of the front shell. It hangs from both legs, so it stays whole and flat but cannot rise as far as one thigh.
- Casting at 1.2 s: the hand goes into the hip shell. The hand's path is the same for every set; the hips here are wide.
- Colors are placeholders. The placeholder violet is lighter than the near-black of the brief.
