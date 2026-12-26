# Status, 26 December 2026

**For review: Skirl Warhammer and Iron Shield, three approaches each.** Sheets are in `review/`. Expansion to other items waits for that review.

## Recommendation

Use **B (procedural)** as the standard and keep C as an option for single items. The directive expected C to win. After its artefacts were fixed, C looks nearly the same as B, needs a finished concept source lined up with the model, and takes longer.

| | A projection | B procedural | C hybrid |
|---|---|---|---|
| Match to the concept | Closest from the front | Same design, richer surface | As B, slightly closer tone |
| Hand-painted quality | Soft and flat up close | Strong | Strong |
| Same quality from all sides | No: back is dull, seam down the grip | Yes | Yes |
| Coverage | 75% seen, the rest filled | 100% | 100% |
| Visible faults | Stray marks near lacing and hammer face, ghost of the concept's strap, plain straps | Faint line where the haft meets the head | As B |
| Read at play distance | Good; strongest wood contrast on the shield | Good | Good |
| Needs a concept source | Yes | No | Yes |
| Hand work per item | Aligning the source | Zone map, seed, optional marks | Both |
| Suits a batch | No | Yes | Partly |

The quality rows are my judgement from the sheets. The numbers below are measured.

## Measured

| | Skirl Warhammer | Iron Shield |
|---|---|---|
| Triangles, unchanged | 670 | 532 |
| Vertices in the GLB, before and after UVs | 1004, 1086 | 810, 986 |
| UV coverage, overlapping texels | 66.6%, 0 | 69.3%, 0 |
| Detail at 2048 px | 24.5 px per cm | 15.4 px per cm |
| UVs, buffers and contact shadow | 16 s | 13 s |
| Concept views (A and C) | 32 s | 51 s |
| Painting A, B, C, first run | 30, 56, 85 s | 22, 69, 86 s |
| Painting A, B, C, final run | 70, 151, 106 s | 63, 162, 108 s |
| GLB with a 512 px map | 365 KB | 332 KB |

The PC was shared with other jobs. The final run was on a busier machine, so its times do not compare with the first run or with each other.

Runtime size, approach B, difference from 2048 px (mean per pixel, out of 255):

| Size | PNG, hammer and shield | Close | Play distance | Graphics memory, estimated |
|---|---|---|---|---|
| 1024 | 986, 915 KB | 0.8, 0.9 | 0.6, 0.6 | 5.3 MB |
| 512 | 313, 285 KB | 2.0, 2.2 | 1.1, 1.1 | 1.3 MB |
| 256 | 96, 88 KB | 4.1, 4.3 | 1.9, 2.2 | 0.3 MB |

Memory is calculated for uncompressed colour with mipmaps, not measured in the game. **512 px is enough for both.** 256 px holds at play distance but blurs up close.

Normal and roughness maps make little visible difference at play distance and would triple the texture memory. Recommendation: base colour only.

## Known limits

- Not tested in the live game or in Three.js. All pictures are Blender renders.
- `_PART` is kept for recolouring, but the maps carry colour. A recolour mask or grey-value version is still to be tested. So is a shared atlas.
- Exported GLBs drop the provisional vertex colour.
- Bows have a separate string that the export does not texture yet.
- Steel, river ash, navy leather, rawhide, horn and enamel are written in the library but not yet reviewed on a model.

## Textured so far

| Item | Approach | Files |
|---|---|---|
| Skirl Warhammer | B | `glb/`, `maps/`, `blend/skirl_warhammer` |
| Iron Shield | B | `glb/`, `maps/`, `blend/iron_shield` |

Next after review: Iron Sword, Steel Greatsword, Timber Bow, then the same iron on a helmet.
