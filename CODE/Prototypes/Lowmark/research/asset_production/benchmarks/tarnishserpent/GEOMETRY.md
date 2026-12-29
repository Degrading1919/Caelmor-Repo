# Tarnish serpent: geometry

29 December 2026. **Rebuilt from the version 2 brief** after Collin's review ("Looks somewhat padded. Emphasize overlapping metallic scales."). Untextured, both bodies. Changed after the first focused review; waiting for the second look. Not in the game. The earlier version is in the history at 657208ed.

Brief: `../briefs/ranged/06_TARNISH_SERPENT.md`. Build: `tarnishserpent.py`. Pictures: `tarnishserpent_geometry.jpg`.

## What makes it its own
Large, flat, keeled scales that end in a shallow point, with thin sharp lips, lapped in level rows. The widest belt of the ranged sets. Stillwater serpent has rows of small curved scales; this has few and big ones. The brief asked for square ends; after the focused review the ends follow the concept sheet instead, 1 to 3 cm deep in the middle.

## Counts, male / female
| Piece | Triangles |
|---|---|
| head | 1,502 / 1,502 |
| torso | 5,152 / 5,154 |
| hands | 2,540 / 2,538 |
| legs | 4,188 / 4,188 |
| feet | 3,086 / 3,086 |
| **Set** | 16,468 / 16,468 |

## How it is built
- `scale`: two flat faces that meet in a low keel, about 6 mm thick, tilted so that its lip stands clear of the scale below. Nothing swells any more.
- Chest and back: three rows of three. The top plate leads, with a point about 5 cm deep; the two belly rows below run nearly straight. A wide middle scale laps the two beside it, each row laps the next one down, and the seams are offset like brickwork.
- Shoulders: two broad scales a side.
- Hips: two rows round the hip, three scales over four, seams offset. Two wide scales down the middle in front, one behind.
- Forearms and shins: two wide scales, one over the other, and one over the calf.
- Hood: one slim sharp fold along the crown in place of the round cord.
- A hidden ball of cloth on the arm's axis fills the armhole. The first version let light through there. It bends with the sleeve.
- The rear corner of the upper shoulder scale stands 1 cm higher, so the sleeve does not come through in casting.
- The cloth in front has more room over the thighs.
- The hide vest, cloth, belt, trousers and their weights are unchanged. The strap on the shin and the stepped ankle plate are gone.

## Movement test
`lab_suite.mjs test`, 45 movements and poses on each body, 90 results. Skin in 10, 1 point each at the head against the cloth, 2 to 7 mm.
Looked at on both bodies with skin marked: standing, walk, run at 0.2 and 0.5 s, casting at 2.8 and 3.2 s, chopping, bow, being hit. On the woman a thin line of the forearm scale's edge shows at the elbow in casting at 3 s, from close by. Not looked at: kneeling and overhead strikes.

## Known polish
- Close up, the edge beside the hood's fold is slightly uneven.
- Colors are placeholders.
