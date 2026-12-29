# Weapon inventory against the 42 concept sheets

29 December 2026. Judged from front views of all 161 existing models beside their sheets; nothing is changed yet and work beyond the five samples waits for approval. Full rows with sizes and sheet positions: `INVENTORY.csv`.

- Every row has a model, UVs, a first-method 512 px painting and an export. None is marked "retain" because that painting falls short of the revised method (`textures/METHOD2.md`), so the least any row needs is a repaint.
- **Repaint:** shape stays. **Local mesh change:** keep grip, haft and sockets, change the named part. **Rebuild:** new head, blade or shield on the same grip and sockets.
- Old files stay where they are; new ones are made in `weapons/`.
- Greatswords and polearms need the most work: the sheets give both a much broader or different head.

| Family | Repaint | Local mesh change | Rebuild |
|---|---|---|---|
| Copper | 2 | 8 | 3 |
| Iron | 2 | 9 | 2 |
| Steel | 6 | 6 | 1 |
| Cinderbrand | 1 | 9 | 3 |
| Stillsilver | 1 | 10 | 2 |
| Skirl | 0 | 10 | 3 |
| Mirewrought | 1 | 7 | 5 |
| Ashsteel | 0 | 7 | 6 |
| Hollowglass | 1 | 10 | 2 |
| Deepwrought | 0 | 4 | 9 |
| Dawnmetal | 0 | 4 | 9 |
| Common timber | 1 | 1 | 0 |
| Goatwillow | 0 | 2 | 0 |
| Riverash | 0 | 2 | 0 |
| Stillwillow | 0 | 2 | 0 |
| Stormwood | 0 | 2 | 0 |
| Bog oak | 0 | 1 | 1 |
| Ventpine | 0 | 2 | 0 |
| Glasswood | 0 | 1 | 1 |
| Firstwood | 0 | 1 | 1 |
| **All** | **15** | **98** | **48** |

## Copper

| Item | Project id | Triangles | Decision | Reason |
|---|---|---|---|---|
| Dagger | `copper_dagger` | 380 | local mesh change | Blade needs the leaf outline; guard ends curl up |
| Sword | `copper_sword` | 392 | local mesh change | Leaf outline with waist; guard ends curl up |
| Curved sword | `copper_curved_sword` | 422 | local mesh change | Deeper, waisted curve; guard ends curl up |
| Greatsword | `copper_greatsword` | 440 | rebuild | Sheet has a broad leaf blade over a lozenge boss; the model reads as a longer sword |
| Mace | `copper_mace` | 482 | rebuild | Smooth ball becomes a ribbed head with a rolled collar |
| Warhammer | `copper_warhammer` | 506 | local mesh change | Flared striking face and waisted neck |
| Battleaxe | `copper_battleaxe` | 586 | local mesh change | Crescent edge and round rear knob; keep haft and grip |
| Spear | `copper_spear` | 400 | local mesh change | Broader leaf head and rolled collar |
| Polearm | `copper_polearm` | 442 | rebuild | One-sided glaive becomes axe blade with top spike |
| Crossbow | `copper_crossbow` | 524 | local mesh change | Add trigger guard and butt plate; keep prod, string, stock |
| Shield | `copper_shield` | 584 | local mesh change | Remove the four lashings, add a ring round the boss; bowl is right |
| Hatchet | `copper_hatchet` | 522 | repaint | Head and lashing already match |
| Pickaxe | `copper_pickaxe` | 442 | repaint | Head and lashing already match |

## Iron

| Item | Project id | Triangles | Decision | Reason |
|---|---|---|---|---|
| Dagger | `iron_dagger` | 384 | local mesh change | Keep blade; smaller riveted plate, square guard ends |
| Sword | `iron_sword` | 360 | local mesh change | Keep blade; smaller riveted plate, square guard ends |
| Curved sword | `iron_curved_sword` | 462 | local mesh change | Outline becomes a curved blade with a plate along the back |
| Greatsword | `iron_greatsword` | 444 | local mesh change | Stepped shoulder plates and broader blade |
| Mace | `iron_mace` | 374 | rebuild | Two flat plates become a six-block head |
| Warhammer | `iron_warhammer` | 438 | local mesh change | One large face and smaller counterweight |
| Battleaxe | `iron_battleaxe` | 462 | repaint | Bearded blade, plate and rear block already match |
| Spear | `iron_spear` | 458 | local mesh change | Longer four-sided head and socket band |
| Polearm | `iron_polearm` | 514 | rebuild | Notched glaive becomes cleaver, rear block and top spike |
| Crossbow | `iron_crossbow` | 482 | local mesh change | Angular limb ends and lock block; keep string and stock |
| Shield | `iron_shield` | 532 | local mesh change | Frame of flat bars round the boards; keep the off-center patch |
| Hatchet | `iron_hatchet` | 430 | repaint | Blade, plate and rivets already match |
| Pickaxe | `iron_pickaxe` | 314 | local mesh change | Separate points either side of a riveted center block |

## Steel

| Item | Project id | Triangles | Decision | Reason |
|---|---|---|---|---|
| Dagger | `steel_dagger` | 234 | repaint | Outline matches; add chevron in paint |
| Sword | `steel_sword` | 234 | repaint | Outline matches; add chevron and one stamp in paint |
| Curved sword | `steel_curved_sword` | 274 | local mesh change | Stronger, narrower curve |
| Greatsword | `steel_greatsword` | 338 | local mesh change | Broader lower third with stepped shoulders and longer guard |
| Mace | `steel_mace` | 476 | local mesh change | Pointed flanges and finial |
| Warhammer | `steel_warhammer` | 412 | local mesh change | Larger face, short rear spike |
| Battleaxe | `steel_battleaxe` | 402 | local mesh change | Curved edge in place of the straight fan |
| Spear | `steel_spear` | 282 | repaint | Head and socket already match |
| Polearm | `steel_polearm` | 522 | rebuild | Halberd becomes a single-edged glaive with a small hook |
| Crossbow | `steel_crossbow` | 508 | repaint | Prod, stock and fittings already match |
| Shield | `steel_shield` | 343 | repaint | Best match in the set; chevron as painted band |
| Hatchet | `steel_hatchet` | 370 | local mesh change | Narrower wedge blade |
| Pickaxe | `steel_pickaxe` | 328 | repaint | Points and langets already match |

## Cinderbrand

| Item | Project id | Triangles | Decision | Reason |
|---|---|---|---|---|
| Dagger | `cinderbrand_dagger` | 432 | local mesh change | Symmetrical blade; hooks stay on guard and butt |
| Sword | `cinderbrand_sword` | 438 | local mesh change | Symmetrical blade with a fuller; hooks stay on guard and butt |
| Curved sword | `cinderbrand_curved_sword` | 462 | local mesh change | Slim crescent curve with one heel hook |
| Greatsword | `cinderbrand_greatsword` | 554 | rebuild | Needs the broad flared base with hooks at the shoulders |
| Mace | `cinderbrand_mace` | 726 | local mesh change | Hooked flanges close to the head and a top spike |
| Warhammer | `cinderbrand_warhammer` | 620 | repaint | Square face, brand and rear hook already match |
| Battleaxe | `cinderbrand_battleaxe` | 694 | local mesh change | Lower the beard, shorten the rear hook, add top spike |
| Spear | `cinderbrand_spear` | 436 | local mesh change | Longer barbed head |
| Polearm | `cinderbrand_polearm` | 470 | rebuild | Hooked glaive becomes crescent axe, rear hook and spike |
| Crossbow | `cinderbrand_crossbow` | 810 | local mesh change | Shorter hooks at the limb ends; keep string and stock |
| Shield | `cinderbrand_shield` | 734 | rebuild | Horned slab becomes a narrow ribbed shield with shoulder hooks and hanging ring |
| Hatchet | `cinderbrand_hatchet` | 620 | local mesh change | Rear hook and deeper beard |
| Pickaxe | `cinderbrand_pickaxe` | 598 | local mesh change | Center block with brand, faceted points |

## Stillsilver

| Item | Project id | Triangles | Decision | Reason |
|---|---|---|---|---|
| Dagger | `stillsilver_dagger` | 412 | local mesh change | Stronger S in the blade, curled guard end |
| Sword | `stillsilver_sword` | 452 | local mesh change | Stronger S in the blade, curled guard end |
| Curved sword | `stillsilver_curved_sword` | 440 | repaint | Flowing curve already matches |
| Greatsword | `stillsilver_greatsword` | 548 | rebuild | Broad S blade with twisting ridges and a wide unequal guard |
| Mace | `stillsilver_mace` | 432 | local mesh change | Raised swirls on the head |
| Warhammer | `stillsilver_warhammer` | 710 | local mesh change | Shorter, thicker rear curl |
| Battleaxe | `stillsilver_battleaxe` | 648 | local mesh change | Longer lower horn, smaller rear curl |
| Spear | `stillsilver_spear` | 526 | local mesh change | Symmetrical flame head with collar |
| Polearm | `stillsilver_polearm` | 538 | rebuild | Leaf glaive becomes crescent axe with spike and rear hook |
| Crossbow | `stillsilver_crossbow` | 606 | local mesh change | Curled limb ends and butt |
| Shield | `stillsilver_shield` | 484 | local mesh change | Raise the flowing ridges; outline already matches |
| Hatchet | `stillsilver_hatchet` | 554 | local mesh change | Fuller wedge blade |
| Pickaxe | `stillsilver_pickaxe` | 590 | local mesh change | One broad adze end, one long point |

## Skirl

| Item | Project id | Triangles | Decision | Reason |
|---|---|---|---|---|
| Dagger | `skirl_dagger` | 344 | local mesh change | Two short slots in place of one window; symmetrical outline |
| Sword | `skirl_sword` | 402 | local mesh change | Two slots high on the blade; symmetrical outline |
| Curved sword | `skirl_curved_sword` | 414 | local mesh change | Split tip stays; slots replace windows |
| Greatsword | `skirl_greatsword` | 494 | rebuild | Broad blade with fanned base ribs and horn guard |
| Mace | `skirl_mace` | 874 | local mesh change | Pointed flanges with horn edges |
| Warhammer | `skirl_warhammer` | 670 | local mesh change | Two rear fins are right; close the open neck into a cheek with three flutes |
| Battleaxe | `skirl_battleaxe` | 682 | local mesh change | Crescent blade with slots, one rear fin |
| Spear | `skirl_spear` | 500 | local mesh change | Longer slotted head, horn side barbs |
| Polearm | `skirl_polearm` | 478 | rebuild | High pierced sail with rear hook |
| Crossbow | `skirl_crossbow` | 530 | local mesh change | Horn limb tips and swept butt |
| Shield | `skirl_shield` | 403 | rebuild | One-sided leaf becomes a symmetrical shield with horn edges and split foot |
| Hatchet | `skirl_hatchet` | 502 | local mesh change | Full blade with two slots |
| Pickaxe | `skirl_pickaxe` | 430 | local mesh change | Points turn down, not up |

## Mirewrought

| Item | Project id | Triangles | Decision | Reason |
|---|---|---|---|---|
| Dagger | `mirewrought_dagger` | 492 | local mesh change | Tapering stepped blade with a ridge |
| Sword | `mirewrought_sword` | 516 | local mesh change | Tapering stepped blade with a ridge |
| Curved sword | `mirewrought_curved_sword` | 508 | rebuild | Straight slab becomes a curved, widening blade |
| Greatsword | `mirewrought_greatsword` | 576 | rebuild | Needs the broad stepped base and arched double guard |
| Mace | `mirewrought_mace` | 520 | local mesh change | Ribs on the terraced head; keep the low weight |
| Warhammer | `mirewrought_warhammer` | 768 | repaint | Two heavy faces already match; bronze moves to fittings |
| Battleaxe | `mirewrought_battleaxe` | 728 | rebuild | Shingled plates become one cutting wedge |
| Spear | `mirewrought_spear` | 536 | local mesh change | Long slim head with a collar |
| Polearm | `mirewrought_polearm` | 592 | rebuild | Slab becomes long spike with one side hook |
| Crossbow | `mirewrought_crossbow` | 680 | local mesh change | Shaped limb blocks; keep string and stock |
| Shield | `mirewrought_shield` | 403 | local mesh change | Outline matches; add strap band and framed stone, drop the red strips |
| Hatchet | `mirewrought_hatchet` | 652 | rebuild | Shingled plates become one curved wedge |
| Pickaxe | `mirewrought_pickaxe` | 624 | local mesh change | Two separate points in place of the bar |

## Ashsteel

| Item | Project id | Triangles | Decision | Reason |
|---|---|---|---|---|
| Dagger | `ashsteel_dagger` | 260 | local mesh change | Long facets in place of steps; collar at the guard |
| Sword | `ashsteel_sword` | 268 | local mesh change | Long facets in place of steps; collar at the guard |
| Curved sword | `ashsteel_curved_sword` | 258 | local mesh change | Curved outline with long facets |
| Greatsword | `ashsteel_greatsword` | 328 | rebuild | Broad leaning blade with shoulder spurs and drooping guard |
| Mace | `ashsteel_mace` | 196 | rebuild | Lump becomes a six-sided flanged head |
| Warhammer | `ashsteel_warhammer` | 336 | rebuild | Stepped cleaver needs a real striking face |
| Battleaxe | `ashsteel_battleaxe` | 352 | rebuild | Stepped blade becomes a swept crescent wedge |
| Spear | `ashsteel_spear` | 312 | local mesh change | Straight faceted head with collar |
| Polearm | `ashsteel_polearm` | 334 | rebuild | Stepped blade becomes leaning spike with front hook |
| Crossbow | `ashsteel_crossbow` | 440 | local mesh change | Curved faceted limbs in place of the bent bars |
| Shield | `ashsteel_shield` | 344 | rebuild | Leaning slabs become a symmetrical shield with side plates and center seam |
| Hatchet | `ashsteel_hatchet` | 292 | local mesh change | Remove steps, swept lower point |
| Pickaxe | `ashsteel_pickaxe` | 276 | local mesh change | Points turn down, center block with seam |

## Hollowglass

| Item | Project id | Triangles | Decision | Reason |
|---|---|---|---|---|
| Dagger | `hollowglass_dagger` | 396 | local mesh change | Glass takes the main blade area, steel the spine; 40 to 55% glass |
| Sword | `hollowglass_sword` | 420 | local mesh change | Glass takes the main blade area, steel the spine; 40 to 55% glass |
| Curved sword | `hollowglass_curved_sword` | 434 | local mesh change | Glass on the outer curve, steel lower half |
| Greatsword | `hollowglass_greatsword` | 480 | rebuild | Broad blade with framed glass and a star-shaped guard |
| Mace | `hollowglass_mace` | 546 | local mesh change | Glass set in steel ribs |
| Warhammer | `hollowglass_warhammer` | 600 | local mesh change | Steel striking face; glass moves behind it |
| Battleaxe | `hollowglass_battleaxe` | 640 | local mesh change | Crescent outline; rear point is right |
| Spear | `hollowglass_spear` | 420 | local mesh change | Symmetrical glass head in a steel socket |
| Polearm | `hollowglass_polearm` | 454 | rebuild | Glass spike with steel spine and rear hook |
| Crossbow | `hollowglass_crossbow` | 482 | repaint | One glass and one steel limb already read well |
| Shield | `hollowglass_shield` | 392 | local mesh change | Frame closes round the glass, chips at the foot; keep the facets |
| Hatchet | `hollowglass_hatchet` | 486 | local mesh change | Steel cutting edge round the glass |
| Pickaxe | `hollowglass_pickaxe` | 492 | local mesh change | Two matching points, glass reaching the tips |

## Deepwrought

| Item | Project id | Triangles | Decision | Reason |
|---|---|---|---|---|
| Dagger | `deepwrought_dagger` | 348 | rebuild | Pale halves with dark tenon and one key; same build as the greatsword sample |
| Sword | `deepwrought_sword` | 352 | rebuild | Pale halves with dark tenon and one key; same build as the greatsword sample |
| Curved sword | `deepwrought_curved_sword` | 436 | rebuild | Stepped blade becomes a smooth curve with dark tenon |
| Greatsword | `deepwrought_greatsword` | 396 | rebuild | SAMPLE: new gray model in weapons/glb, in review |
| Mace | `deepwrought_mace` | 340 | rebuild | Block becomes a flanged head with recessed key |
| Warhammer | `deepwrought_warhammer` | 492 | local mesh change | Two blocks are right; recess the tenon and use the wedge key |
| Battleaxe | `deepwrought_battleaxe` | 500 | rebuild | Straight fan becomes a crescent with recessed tenon |
| Spear | `deepwrought_spear` | 444 | local mesh change | Tenon and key in the head, longer point |
| Polearm | `deepwrought_polearm` | 516 | rebuild | Stepped blade becomes spike with side hook and tenon |
| Crossbow | `deepwrought_crossbow` | 516 | local mesh change | Taper the limbs, add the wedge key; keep string and stock |
| Shield | `deepwrought_shield` | 352 | rebuild | SAMPLE: new gray model in weapons/glb, in review |
| Hatchet | `deepwrought_hatchet` | 440 | rebuild | Straight fan becomes a curved wedge with recessed tenon |
| Pickaxe | `deepwrought_pickaxe` | 372 | local mesh change | Curved tapering points, wedge key |

## Dawnmetal

| Item | Project id | Triangles | Decision | Reason |
|---|---|---|---|---|
| Dagger | `dawnmetal_dagger` | 206 | rebuild | Open eye, nested leaves, brown grip with one swelling; same build as the greatsword sample |
| Sword | `dawnmetal_sword` | 224 | rebuild | Open eye, nested leaves, brown grip with one swelling; same build as the greatsword sample |
| Curved sword | `dawnmetal_curved_sword` | 300 | rebuild | Same build; the plain curve has no eye or leaves |
| Greatsword | `dawnmetal_greatsword` | 324 | rebuild | SAMPLE: new gray model in weapons/glb, in review |
| Mace | `dawnmetal_mace` | 240 | rebuild | Plain bulb becomes a lobed head over an open neck |
| Warhammer | `dawnmetal_warhammer` | 254 | local mesh change | Shorter rounded rear, open neck |
| Battleaxe | `dawnmetal_battleaxe` | 548 | rebuild | Collar and eye at the join, single sweeping blade |
| Spear | `dawnmetal_spear` | 294 | local mesh change | Broader leaf head, eye in the neck |
| Polearm | `dawnmetal_polearm` | 442 | rebuild | Sickle becomes spike with rear crescent and eye |
| Crossbow | `dawnmetal_crossbow` | 470 | local mesh change | Brown wooden stock, eye at the prod; keep string |
| Shield | `dawnmetal_shield` | 342 | rebuild | SAMPLE: new gray model in weapons/glb, in review |
| Hatchet | `dawnmetal_hatchet` | 382 | rebuild | Crescent becomes a wedge blade with eye |
| Pickaxe | `dawnmetal_pickaxe` | 218 | local mesh change | Eye in the center block, brown haft |

## Common timber

| Item | Project id | Triangles | Decision | Reason |
|---|---|---|---|---|
| Bow | `timber_bow` | 456 | repaint | Arc and bindings already match |
| Staff | `timber_staff` | 252 | local mesh change | Faceted knob in place of the bulb, tie below it |

## Goatwillow

| Item | Project id | Triangles | Decision | Reason |
|---|---|---|---|---|
| Bow | `goatwillow_bow` | 556 | local mesh change | Thicker limbs with a deeper double bend |
| Staff | `goatwillow_staff` | 466 | local mesh change | Round knob in place of the claw, stronger bend |

## Riverash

| Item | Project id | Triangles | Decision | Reason |
|---|---|---|---|---|
| Bow | `riverash_bow` | 524 | local mesh change | Thicker flat limbs, fuller horn tips |
| Staff | `riverash_staff` | 340 | local mesh change | Curved head with horn return |

## Stillwillow

| Item | Project id | Triangles | Decision | Reason |
|---|---|---|---|---|
| Bow | `stillwillow_bow` | 600 | local mesh change | Thicker limbs, curled tips with a drop |
| Staff | `stillwillow_staff` | 476 | local mesh change | Thicker shaft, larger loop; drop is right |

## Stormwood

| Item | Project id | Triangles | Decision | Reason |
|---|---|---|---|---|
| Bow | `stormwood_bow` | 708 | local mesh change | Thicker twisted limbs, one grip wrap |
| Staff | `stormwood_staff` | 460 | local mesh change | Broader fork; captured disc is right |

## Bog oak

| Item | Project id | Triangles | Decision | Reason |
|---|---|---|---|---|
| Bow | `bogoak_bow` | 336 | local mesh change | Deep flat limbs with a corner, bands at the grip |
| Staff | `bogoak_staff` | 592 | rebuild | Block head becomes an open carved fork |

## Ventpine

| Item | Project id | Triangles | Decision | Reason |
|---|---|---|---|---|
| Bow | `ventpine_bow` | 492 | local mesh change | Elbows closer to the grip, thicker limbs |
| Staff | `ventpine_staff` | 298 | local mesh change | Angular shaft, split with a heartwood strip, dark point |

## Glasswood

| Item | Project id | Triangles | Decision | Reason |
|---|---|---|---|---|
| Bow | `glasswood_bow` | 390 | local mesh change | Glass on the upper limb and tips; wood carries the lower limb |
| Staff | `glasswood_staff` | 410 | rebuild | Small shard crown becomes one large leaning shard in a wooden claw |

## Firstwood

| Item | Project id | Triangles | Decision | Reason |
|---|---|---|---|---|
| Bow | `firstwood_bow` | 616 | local mesh change | Reflex tips, fuller twisted grip, gold grain |
| Staff | `firstwood_staff` | 538 | rebuild | SAMPLE: new gray model in weapons/glb, in review |
