# Firstlight vestments: geometry

29 December 2026, version 2. Collin approved the gray model for fitting; it is now fitted to both bodies. The independent review passed it for painting at 8990b889 once one fault in the chop was fixed, which is done here; the movement check is open. Not in the game. Version 1 passed both on 27 December; its build is in the history at 657208ed.

Brief: `../briefs/mage/08_FIRSTLIGHT_VESTMENTS.md`. Build: `firstlight.py`. Pictures: `firstlight_geometry.jpg`.

## What makes it its own
One pale figure with one unbroken line of light. The outer robe parts at the collar in a long almond and shows a golden-ivory inner robe. No waist, no fastening, no border; the skirt is plain, as Collin asked.

## Counts, male / female
| Piece | Triangles |
|---|---|
| head | 1,190 / 1,189 |
| torso | 5,996 / 6,014 |
| hands | 3,304 / 3,304 |
| legs | 3,252 / 3,252 |
| feet | 2,174 / 2,174 |
| **Set** | 15,916 / 15,933 |

## How it is built
- Body and skirt are two pieces, as the game needs, cut from one surface with the same folds and one set of weights. They meet flush.
- Folds hang on shares of the robe's width, so they run from the ribs to the hem and spread as the opening narrows.
- Mantle in two layers: two lower halves, and a closed upper fold with a point in front and behind. The line of light runs over both, divides at the throat and goes over the hood.
- Forearms wound in one long strip, darker soft brown, to the palm. The fingers are bare on purpose. Boots in the same brown family.
- The inner robe ends at the side of the skirt; behind there is only the outer one.
- Room for the staff: below the hip the robe stands up to 4 cm closer to the body at the front quarters, on both sides alike.

## Movement test
`lab_suite.mjs test`, 45 movements and poses on each body, 90 results, with the bare-finger rule. Nearly all skin is the bare hand against the edge of the wraps (up to 18 mm). Besides that: the head against the collar (up to 12 mm, man, head turned) and the woman's left thigh (up to 7 mm: run with a staff, high step, kneel).

Looked at on both bodies: standing, walk at 0.3, 0.5 and 0.8 s, run at 0.1 to 0.65 s from several sides, casting at 1.2, 2.4, 2.6 and 2.8 s, chop, bow, being hit. Not looked at: kneeling, crouching, arms overhead.

## Staff
Measured with the Firstwood staff, `draft/staff_clearance.mjs`: clear of the robe in stance, casting and walk at every time read, together with the movement thread's turned staff. Run at 0 s on the woman: 13 mm.

## Changed while fitting
- The calves came through the back of the robe in the run. The cloth behind now follows its own shin fully.
- The woman's mantle tore in front when an arm crossed the chest; the cloth passes over to the shoulder more slowly.
- Body and skirt carry the same shading at the join. Inside of the robe in a paler tone, so a turned hem is quiet.
- After the review: the inner robe came through under the raised arm in the chop. It now ends beside the opening on the body, stray shirt cloth below the armpit is gone, and the underside of the sleeve is lighter.

## Known faults
- Chop at 0.6 to 0.8 s: small folded scraps in the robe's own color under the raised arm. In paint, keep the armpit and the underside of the sleeve as light as the robe; deep shade there shows as a black scrap.
- Casting: a hand passes into the mantle or the robe (at 1.2 and 2.4 s).
- Run at 0.45 to 0.55 s: a small pale patch behind the raised knee; at 0.2 s small patches of lining beside the opening.
- Casting at 1.2 s on the man: the mantle's inside shows behind the left shoulder.
- Colors are placeholders.
