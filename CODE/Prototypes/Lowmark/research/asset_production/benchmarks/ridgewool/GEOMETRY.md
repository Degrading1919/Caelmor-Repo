# Ridge wool: geometry

29 December 2026. Fifth version: the cloth under a raised arm now goes with the arm, so nothing looks torn when chopping. Untextured, both bodies. Ran through the movement suite. Not in the game.

Brief: `../briefs/mage/02_RIDGE_WOOL.md`. Build: `ridgewool.py`. Pictures: `ridgewool_geometry.jpg`.

## What makes it its own
A great felt bell: skirt and sleeves widen steadily to heavy hems, every edge is a thick round roll, and there is one warm stripe.

## Counts, male / female
| Piece | Triangles | GPU vertices |
|---|---|---|
| head | 1,096 / 1,096 | 664 / 664 |
| torso | 4,898 / 4,908 | 3,084 / 3,105 |
| hands | 2,528 / 2,528 | 2,072 / 2,072 |
| legs | 5,324 / 5,324 | 3,433 / 3,437 |
| feet | 2,342 / 2,342 | 1,768 / 1,762 |
| **Set** | 16,188 / 16,198 | 11,021 / 11,040 |

Felt has few folds, so the set stays well below 20,000.

## Changed after round 1
- Bell: wider at the hem, and the cloth at the sides follows the legs a little less, so the bell stays when the legs are together.
- Collar: two thick, soft folds of felt close to the neck. They hide the ends of the hood rim.
- Edges: about twice as wide, flatter and closer to the color of the cloth.
- Front: the overlap runs down in a clear diagonal with corners. The edge on the chest is back. A turned-back corner flap was tried and left out, because it tore in the walk.
- Casting: the sleeve is slimmer under the cape.
- Belt end: wider.

## Changed after round 2
- The hem in front of each shin follows its own leg more, as on Homespun, so the boots stay behind it and the underskirt no longer shows through in the run.

## Changes from the sheet
- The curly surface is left out, as the brief rules.
- The skirt has a few broad, shallow folds only.
- The stripe is geometry in two values, so its edges stay sharp.
- Bare fingers: only the wraps are modeled. The game needs the same rule for hiding skin as for Echohewn and Homespun.

## Changed after the review of Riverwarden
- The armhole and the top of the sleeve now take the weights of the cape itself (`cape_sleeve` in `tools/drape.py`), so the sleeve no longer comes through the back of the cape in casting at 4.4 s.

## Movement test
`lab_suite.mjs test`, 45 movements and poses on each body, 90 results.
- Skin in 61 results, all but one at the edge of the wraps on the bare hands, up to 21 mm at the thumb. The other is one point at the neck, 5 mm, in the twist pose. The movement test was repeated after the sleeve change, with the same counts.
- No stretched parts.
- Each wide sleeve follows its own arm only, so it keeps its round opening beside the skirt.

Looked at on both bodies: standing, neck from front and back, walk and run without cast shadow and from the side, casting at 2.4 and 4.4 s from front and back, two-handed swing, mining, crouch, kneel, high step, arms overhead.

## Known faults
- Run: the front edge is a little ragged at .2 s and nicked at its upper corner at .5 s.
- Two-handed slash at 0.6 s, and sleeve seen from outside in the run: a short dark crease in the wide sleeve at the elbow.
- Casting: the hand resting at the waist comes through the hem of the cape.
- Colors are placeholders.

## Raised arms
- 27 December: with a raised arm the hidden shirt tore and its pieces came through the side of the tunic. A panel (`gore` in `../tools/plate.py`) now stays with the chest behind each armhole, and the shirt is gone where another layer hides it. Looked at on both bodies with bare skin marked: casting 0.8, 1.2 and 2.4 s, chop 0.8 s, bow 1 s, run 0.2 s, standing. No skin beyond face and hands. The panel shows as a slightly darker area under the raised arm, in the same cloth.
- Movement test repeated on the second version: skin in 61 of 90 results, nearly all at the wraps on the bare hands: as before.
