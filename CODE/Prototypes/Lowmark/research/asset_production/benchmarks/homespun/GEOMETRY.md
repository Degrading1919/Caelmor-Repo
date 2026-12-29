# Homespun: geometry

29 December 2026. Seventh version: the cloth under a raised arm now goes with the arm, so nothing looks torn when chopping. Untextured, both bodies. Ran through the movement suite. Not in the game.

Brief: `../briefs/mage/01_HOMESPUN.md`. Build: `homespun.py`, with the skirt surface, frayed hems and twisted rope in `../tools/robe.py`. Pictures: `homespun_geometry.jpg`.

## What makes it its own
A plump twisted rope with a full knot and two hanging ends, sleeves pushed up in two fat folds, torn hems at three heights, and one square, crooked patch.

## Counts, male / female
| Piece | Triangles | GPU vertices |
|---|---|---|
| head | 1,044 / 1,044 | 652 / 652 |
| torso | 4,502 / 4,502 | 3,056 / 3,062 |
| hands | 3,120 / 3,120 | 2,689 / 2,687 |
| legs | 8,171 / 7,938 | 6,258 / 6,071 |
| feet | 2,342 / 2,342 | 1,768 / 1,762 |
| **Set** | 19,179 / 18,946 | 14,423 / 14,234 |

## Changed after round 1
- Patch: moved outward. The change from one leg to the other now lies near the slit, so both front panels stay flat and the patch keeps its size when standing and walking.
- Dark pieces in the skirt: they were the inner lip of the outer cloth coming through its own front. The lip is now narrow.
- Cape: a clear point in front and behind. The tunic lies deeper under it, so nothing opens in casting.
- Rope: thicker, with round strands and shallow grooves. The knot is three tight turns with one strand drawn over them.
- Hems: torn nicks of mixed size at uneven distances.
- Sleeve folds lie at a slant and run into each other on one side.
- Hood: a seam over the crown, as on the sheet, closes the tip.
- Bare fingers: the glove is gone. The test page treats this set like Echohewn since 6123626. The game needs the same rule when the set is integrated.

## Changed after round 2 and the movement test
- Walk: the under-robe no longer breaks through beside the patch. The third version did not fix this; my check then used only front views with cast shadow, which hid it. Two causes: some points hung from five bones where the game keeps four, so neighbouring points moved differently, and the under-robe was offset sideways where the cloth slopes from leg to leg. Now no point needs a fifth bone, the change between the legs is wider, and the under-robe lies straight behind the outer cloth.
- Run: the trouser leg no longer comes through the back of the skirt. The trousers follow the cloth lower down.
- The tunic lies deeper under the cape, and the trousers end below the rope.
- Boots: they came out in front of the hem in the walk and run. The hem in front of each shin now goes fully with its own leg, while the change between the legs stays wide higher up, and the skirt is 2 to 3 cm deeper in front.

## Changes from the sheet
- Three hems instead of five, and no leather tabs on the cape, as the brief rules.
- A thin linen sleeve covers the elbow, because the chest piece hides the skin of the whole arm.

## Changed after the review of Riverwarden
- The armhole and the top of the sleeve now take the weights of the cape itself (`cape_sleeve` in `tools/drape.py`), so the sleeve no longer comes through the back of the cape in casting at 4.4 s.

## Movement test
`lab_suite.mjs test`, 45 movements and poses on each body, 90 results.
- Skin in 61 results. Nearly all are at the edge of the wraps on the bare hands. Three are at the head: 7 mm while chopping, 5 mm in the twist pose and 12 mm in the head turn pose. None at the legs. The movement test was repeated after the sleeve change, with the same counts.
- 72 results report small parts that change size, at the hanging rope and the patch with its stitches, which bend with the skirt.

Looked at on both bodies: standing, walk, run from four sides, casting. Walk, run and casting were looked at without cast shadow and from the side. Crouch, kneel and high step were looked at from the front.

## Known faults
- Kneel and high step: the patch turns out of sight as the cloth folds between the legs. The start of the hanging rope ends lifts off the hip.
- Colors are placeholders.

## Raised arms
- 27 December: with a raised arm the hidden shirt tore and its pieces came through the side of the tunic. A panel (`gore` in `../tools/plate.py`) now stays with the chest behind each armhole, and the shirt is gone where another layer hides it. Looked at on both bodies with bare skin marked: casting 0.8, 1.2 and 2.4 s, chop 0.8 s, bow 1 s, run 0.2 s, standing. No skin beyond face and hands. The panel shows as a slightly darker area under the raised arm, in the same cloth.
- Movement test repeated on the second version: skin in 61 of 90 results, nearly all at the wraps on the bare hands: as before.
- 27 December, third version: the loose sleeve now follows the arm bones only. Before, a few points on the inside of the arm picked up the chest beside them and drew out a flap below the raised arm. Looked at on both bodies in chopping, bow, mining and casting. Movement test repeated: same counts as before.
