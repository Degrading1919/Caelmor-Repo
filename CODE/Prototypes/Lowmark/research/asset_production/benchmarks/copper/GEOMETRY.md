# Copper: geometry

29 December 2026. Fifth version: the upper hip petals no longer come through the rear plate or the belt when standing. Untextured, both bodies. Not in the game.

Brief: `../briefs/plate/01_COPPER.md`. Build: `copper.py`, with the round helpers in `../tools/dish.py`. Pictures: `copper_geometry.jpg`.

## What makes it its own
A few plump, hammered domes tied over a leather jerkin. Every outline bulges, nothing ends in a point, most of the chest is leather round one disc, and rawhide lacing holds it together instead of rivets.

## Counts, male / female
| Piece | Triangles | GPU vertices |
|---|---|---|
| head | 1,514 / 1,514 | 1,188 / 1,200 |
| torso | 6,158 / 6,156 | 4,270 / 4,237 |
| hands | 2,948 / 2,946 | 2,284 / 2,315 |
| legs | 5,912 / 5,912 | 4,313 / 4,311 |
| feet | 1,830 / 1,830 | 1,514 / 1,492 |
| **Set** | 18,362 / 18,358 | 13,569 / 13,555 |

## Changed after round 1
- Shoulder caps: one egg-shaped dome cut by a single smooth edge with a full roll, over two separate rolled rings.
- Helmet: the dome and brim come down at the back, the brim slopes, the face guard narrows to the chin, and the dark leather now follows the head and neck.
- Full round rolls on caps, rings, petals, tail plate, forearms, shins and back plate.
- The straps of the disc are gone, as on the sheet. The shin lacing sits in front.

## Changed after round 2
- Shoulder caps: a flatter, broader dome that reaches further down the arm. The rim flares out and is its widest point.
- The shirt stays inside the collar and the jerkin closes over the shoulder, so no dark pieces show between collar and cap.

## Changed after round 3
- A leather yoke runs from inside the collar down under the jerkin all the way round, so nothing is open beside the collar.
- The shirt no longer stands up at the woman's nape, and the helmet's leather lies further out behind, so no shirt comes through.
- The lower edge of the helmet's leather ends inside the collar, out of sight.

## Movement test
`lab_suite.mjs test`, 45 movements and poses on each body, 90 results.
- Skin: 10 results at the neck. Eight are 1 point of 2 to 4 mm. The other two are in casting at 3.84 s, 4 points up to 13 mm under the collar; from behind at close range no skin shows there.
- Shape change in plates: only the upper hip petals, in 26 results, because they follow the thigh and the hips together. They shorten to 0.86 in the run and to about 0.76 in the crouch and high step.

Looked at on both bodies: standing, walk, run, bow, overhead, casting, block, chop, one- and two-handed swing, kneel, crouch, head down.

## Raised arms
- 27 December: a panel behind each armhole now stays with the chest, and the shirt's own side there is gone. Before, chopping opened a hole into the armor. Looked at on both bodies at 0.6 to 0.9 s of the chop and standing; suite run again, no new skin or stretch in the chest.
- Second version, same day: in casting (0.8 to 2.4 s) the first panel came through the shirt on the man as a dark patch. Its upper front now lies deeper, so it stays behind the shirt when the arm comes forward and still closes the opening when the arm goes up. Looked at on both bodies with bare skin marked: casting 0.8, 1.2 and 2.4 s, chop 0.8 s, bow 1 s, run 0.2 s, standing. No skin and no patch. A thin dark crease in the shirt near the front edge is older than the panel and stays.
- Movement test repeated on the second version: skin in 10 of 90 results, 13 mm at most, at the head: as before.

## Known faults
- Casting, arm pulled across the chest: the shirt and the edge of the jerkin show in the armhole, as on Steel and Iron.
- Overhead: the shoulder caps turn up beside the helmet and stay clear of the brim.
- Crouch: the petals leave the front of the thigh bare.
- Colors are placeholders.
