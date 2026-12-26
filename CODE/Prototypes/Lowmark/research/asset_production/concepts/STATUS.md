# Concept status

Written by the item thread ("Design Caelmor's item model families"). Updated 26 December 2026.

> **26 December, 13:55 UTC: the armor sheets below are superseded as design targets.** Collin chose 28 new reference sheets.
> Follow `../benchmarks/BRIEF.md` and the build briefs in `../benchmarks/briefs/`. These older sheets stay as a record.
> Seven soft sets were never started and stay on hold until Collin has reviewed the three benchmarks. Weapons, tools and hair are not affected.

## How the sheets are made

No image generator was used. Each item is modeled and painted by the scripts in `tools/` in a separate
background Blender 5.3, then laid out with Pillow. The paint is a preview driven by the approved palette,
not a final texture. Concept meshes are dense where curves and wraps need it, so model from the shapes,
not from the triangle count.

- `sheets/` finished sheets, `silhouettes/` black side views at 1 mm a pixel with `scale.json`
  (grip origin in pixels), `blend/` source files, one collection per item.
- Rebuild: `blender -b --factory-startup -P tools/prototypes.py -- <out> <items> <pixels per metre> side,three <samples> [file.blend]`,
  then `py tools/make_prototype_sheets.py <out> <items>`.
- Axes: metres, origin at the centre of the main grip, +Z to the tip, edge or face -X, thickness Y.
- Wrapped grips stay within 0.021 m radius, as in `integration/CONVENTIONS.md`.

## Assets

| Asset | State | Sheet | Notes |
|---|---|---|---|
| Skirl Warhammer, combined | Approved by the coordinator, revision 3 | `sheets/skirl_warhammer.png` | Head 49% of length, haft 5%, narrow under both hands (`grip_L` at 0.18 m). Flutes are painted |
| Iron sword | Ready to model | `sheets/iron_sword.png` | Edge strip and core can be one mesh |
| Steel greatsword | Ready to model | `sheets/steel_greatsword.png` | Revision 2: blade wider at the base, ring at -0.075 m, `grip_L` at -0.15 m |
| Common timber bow | Ready to model | `sheets/timber_bow.png` | 1.33 m with horn tips. Wraps can be painted bands |
| Iron shield | Ready to model | `sheets/iron_shield.png` | Front faces -Y, fist at the origin |
| Eleven battleaxes | Approved for experimental production, revision 3 | `sheets/battleaxes.png` | `tools/families.py`: class per metal, method `battleaxe`. Origin and grips match the warhammer |
| Weapon family sheets, 11 metals | Steel, Cinderbrand, Stillsilver, Ashsteel and Dawnmetal approved for experimental production. Revision 2 of Copper, Iron, Skirl, Mirewrought, Hollowglass and Deepwrought answers the review | `sheets/<metal>_weapons.png` | `tools/weapons.py`: `ALL[metal]().<category>()`; categories in `CATS`. Source `blend/<metal>_weapons.blend`. Rebuild with `tools/make_family.py` |
| Iron armor set | Revision 2 answers the review; checked in the A-pose only | `sheets/iron_armor.png` | `tools/armour.py` class `Iron`, five pieces on both fitting bodies. Reads the local fitting bodies, which are never committed |
| Copper, Steel and Skirl armor sets | Revision 3. Approved by the coordinator for experimental modeling. Checked in the A-pose only | `sheets/copper_armor.png`, `steel_armor.png`, `skirl_armor.png` | `tools/armour_sets.py`. Shoulder caps, lames and hip plates are separate rigid parts. Revision 3: Skirl keeps only the crest, one fin per shoulder and small cuff fins; sleeves can no longer pass for skin; female helmet sides are shorter; `shoulder_strip` covers the shoulder slope |
| Boarhide (ranged, revision 2) and Homespun (magic, revision 3) sets | Direction approved by the coordinator, revised as asked, ready for modeling; checked in the A-pose only | `sheets/boarhide_armor.png`, `homespun_armor.png` | `tools/soft_sets.py`. The robe skirt is separate front and back panels, open at both sides, and has not been tested walking |
| Cinderbrand (revision 1), Stillsilver and Mirewrought (revision 2) armor | Approved by the coordinator for experimental modeling, with the requested fixes made; checked in the A-pose only | `sheets/cinderbrand_armor.png`, `stillsilver_armor.png`, `mirewrought_armor.png` | `tools/armour_sets2.py`. This leaves out the knee hooks and rear cuff hook that the standard lists for Cinderbrand, and the stepped brow and stepped cuff it lists for Mirewrought (for Collin). Shoulder hooks and the left wave are untested with arms raised |
| Ashsteel and Dawnmetal (revision 2), Hollowglass and Deepwrought (revision 4) armor | Cleared by the coordinator for experimental modeling; revision 4 adds the neck cloth asked for in review; checked in the A-pose only | `sheets/ashsteel_armor.png`, `dawnmetal_armor.png`, `hollowglass_armor.png`, `deepwrought_armor.png` | `tools/armour_top.py` (revision 1 stays in `armour_sets3.py`). Departures from the standard for Collin: Hollowglass has far less than 40% glass and none on cuffs or knees; the Deepwrought brass keystone sits on the chest, not the cuff, and the ember core is left out. Shoulder pieces are untested with arms raised |
| Goat leather (ranged) and Ridge wool (magic) sets, revision 2 | Revision 1 cleared by the coordinator for experimental modeling; revision 2 only adds a neck cloth; checked in the A-pose only | `sheets/goatleather_armor.png`, `ridgewool_armor.png` | `tools/soft_sets2.py`. Signatures: full fleece collar over a quilted coat; bell-shaped mantle with one horn pin. The Ridge wool mantle is untested with arms raised |
| Riverwarden linen (magic) set, revision 2 | Revision 1 cleared by the coordinator for experimental modeling; revision 2 only adds a neck cloth; checked in the A-pose only | `sheets/riverwarden_armor.png` | `tools/soft_sets3.py`. Skirt, shawl and head wrap tail are untested in motion |
| Ash hound pelt (ranged) set, revision 2 | Mantle rebuilt as one matted hide after review, second review open; checked in the A-pose only | `sheets/ashhound_armor.png` | `tools/soft_sets3.py` |
| Stillwater serpent (ranged) and Echohewn (magic) sets, revision 1 | Drawn, coordinator review open; checked in the A-pose only | `sheets/serpent_armor.png`, `echohewn_armor.png` | `tools/soft_sets4.py`. The female Echohewn mantle has faint ripples on the shoulders |
| Fell stag (ranged) and Memorywarden wrap (magic) sets, revision 1 | Drawn, coordinator review open; checked in the A-pose only | `sheets/fellstag_armor.png`, `memorywarden_armor.png` | `tools/soft_sets5.py`. Departures from the standard for Collin: Fell stag has three swirls instead of one on every panel; the Memorywarden light under the wrap edge is left out of the sheet |
| Hair, 16 male, 16 female | Revision 2, shape direction approved by the coordinator; crown gaps closed, back locks uneven with three broad leads | `sheets/male_hair.png`, `sheets/female_hair.png` | `tools/hair.py`: lists `MALE`, `FEMALE`, one function per style on a `Head`. Source `blend/<set>_hair.blend`, no head mesh inside |
| Facial hair, 12 | Ready to model, coordinator review open | `sheets/facial_hair.png` | List `FACIAL`. Sideburns are not yet joined to hairstyles, and beard and hair pairs are untested |
| Gathering tools, 6 everyday items | Ready to model, coordinator review open | `sheets/gathering_tools.png` | `tools/gathering.py`, `tools/make_gathering.py`. Knife, sickle, sounding hammer, pry bar, hand net, fishing rod |
| Bows and staves, 9 woods each | Approved by the coordinator for experimental production; bows at revision 2 (shorter Stillwillow curl) | `sheets/bows.png`, `sheets/staves.png` | `tools/ranged.py` classes `Bow`, `Staff`. String at x = +0.15 m, slim straight grip at the origin. Not tested in a hand or a draw |
| Shields and crossbows, 11 metals each | Approved by the coordinator for experimental production; crossbows at revision 2 (varied butts and collars, coarser Deepwrought prod, red tip on Hollowglass) | `sheets/shields.png`, `sheets/crossbows.png` | Classes `Shield`, `Crossbow`. Shield back clears the fist by the `CONVENTIONS.md` distance. Crossbow bolt toward -X, limbs along Y. Not tested in a pose |

Rebuild: `blender -b --factory-startup -P tools/ranged.py -- <out> bow|staff|shield|crossbow all <pixels per metre> <samples> [file.blend]`,
then `py tools/make_ranged.py <kind> <out>`. Shields are turned to show their backs only after the .blend is saved.
RuneScape reference for these four: one frame per type, varied by wood or metal
([crossbow types](https://runescape.wiki/w/Crossbow_(weapon_type))). Caelmor also changes the outline per material.

## Revision 2 changes, 26 December

- Hollowglass hatchet and battleaxe: one long faceted cutting edge, one rear shard.
- Deepwrought dagger, sword, greatsword: angled chisel point. Curved sword and polearm: steps follow one curve.
- Copper blades: tighter edges, smaller and fainter dimples. Copper and iron spears: clear points.
- Skirl mace: closed head of six pierced ribs. Mirewrought: paint only, soft shifts that lighten at the edges.
- Iron armor: waist closed, helmets and collars refitted, slimmer thigh plates, slimmer and shorter boots, blue shirt.
  The boot sole is now about 9 mm longer than the bare foot, so it cannot get shorter without reshaping the foot.

## Known flaws and limits of the armor sheets, 26 December

- This thread checked every armor concept in the A-pose only, which is what "checked in the A-pose only" and "untested" mean in the table above. Models built from Iron, Copper, Steel, Skirl, Cinderbrand, Stillsilver, Mirewrought, Boarhide and Homespun have been tested in several movements by the integration thread; results and gaps are in `../integration/STATUS.md`.
- No movement test is recorded for the other twelve: Ashsteel, Hollowglass, Deepwrought, Dawnmetal, Goat Leather, Ridge Wool, Ash Hound, Riverwarden, Stillwater Serpent, Echohewn, Fell Stag and Memorywarden. `HANDOFF_MODELING.md` lists the tests needed.
- Echohewn: faint ripples on the shoulders of the female mantle.
- Neck cloth on all soft sets from Goat Leather onward: ragged top edge, visible only in the separate-pieces row.
- Stillwater Serpent: small break in the pale hem edge at the right thigh on the male fit.
- Concept meshes are far over the triangle budgets. Use them for shape only.
- The seven remaining soft sets are on hold at the coordinator's request, and none has been started: Tarnish Serpent, Ember-hardened Hide, Slag Beetle Plate, Volkhari Flameward Leather, Cinderweave Silk, Flaremoth Silk, Firstlight Vestments.

## Decisions for Collin

- Fell Stag: the standard asks for one swirl on every panel. The sheet shows three in total, one on the chest and one on each tail.
- Memorywarden: the standard asks for a soft lantern-moss light under the wrap edge. The sheet leaves it out.
- The bow's horn tips add 3 cm to the standard's 1.30 m length.
- Tips make most bows 1.31 to 1.36 m tall. The Stillwillow bow is taller still because its lower tip hangs longer, as the standard asks.
- Cinderbrand and Skirl shields are narrow, so their forearm strap sits at 0.13 to 0.18 m instead of about 0.20 m.
- The pry bar (Scavenging), sickle (Foraging), hand net and fishing rod (Angling) are my picks for those skills. The knife is in the game and the sounding hammer is named in a Thornfell quest. No tool stats or requirements are implied.
