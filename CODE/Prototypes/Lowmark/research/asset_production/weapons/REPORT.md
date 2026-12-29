# Five painted weapon samples

29 December 2026. For the Creative Director's approval. Nothing here is in the live game, and the other 156 weapons are untouched.

Painted files: `../textures/weapons/out/<id>.glb`. Shapes: `glb/`, built by `tools/build.py`. Choices, part lists and RuneScape sources: [NOTES.md](NOTES.md). Decision for each of the 161 references: [INVENTORY.md](INVENTORY.md).

| Sample | Size | Triangles | Vertices drawn | File with maps | Texture |
|---|---|---|---|---|---|
| Dawnmetal greatsword | 1.55 m | 960 | 1138 | 514 KB | one 1024 px map, 490 KB |
| Dawnmetal shield | 0.93 m | 996 | 1380 | 734 KB | one 1024 px map, 708 KB |
| Deepwrought greatsword | 1.55 m | 678 | 1018 | 702 KB | one 1024 px map, 710 KB |
| Deepwrought shield | 0.74 m | 704 | 1262 | 775 KB | one 1024 px map, 758 KB |
| Firstwood staff | 1.70 m | 916 | 1213 | 595 KB | one 1024 px map, 566 KB |

The budget is 1,000 triangles for each weapon. Nothing is emissive, so every picture is also the picture with emission off.

## Different from the sheets

- **Greatswords:** broader than the project's provisional range (guard about a third of the length, against 20 to 26%), because the narrow version looked one-handed at 7.5 m. This is nearer to the sheets.
- **Dawnmetal shield:** fewer and broader leaves, a darker field and tips that break the outline. The sheet's fine relief vanishes at 7.5 m.
- **Deepwrought shield:** the cross joint sits lower and the brass wedge is larger, so that it does not look like a window.
- **Deepwrought stone:** grayer than the sheet's plum, to match the new armor.
- **Firstwood staff:** the wood is darker than on the sheet, to stand apart from Firstlight's cream robe. The head is turned 55 degrees, so the opening shows from in front. The golden line runs only inside the opening.
- Fine scratches and small wood figure are left out.

## Checked

- Both bodies, game cameras (7.5 m and 3.3 m) and inspection view, front, three-quarter and rear: [daylight on grass](review/painted_daylight_male.jpg), [shade on stone](review/painted_shade_female.jpg), [low light on stone](review/painted_low_light_male.jpg), [dirt, in homespun clothes](review/painted_homespun_dirt.jpg).
- [Beside Stillsilver, Skirl and Hollowglass](review/painted_plate_greatswords.jpg) at the same camera. Those three weapons are the older models with the first paint.
- [Film at full speed](review/painted_motion.mp4): run, swing, block and cast; man at 7.5 m above, woman at 3.3 m below. The run clip is played on the spot.
- Movement measured every 0.06 s on both bodies by the character work, `../benchmarks/`: hands stay on the grips (left palm within 8 mm, 20 mm at most on the woman's Dawnmetal carry). Timing of attacks is unchanged.
- Weapon swaps in the test room, both bodies: 48 changes each, in stance and in mid-swing, by the character work. Every item sits on its hand and nothing stays behind. The game's own equipment code was not tested.
- Independent review: all five pass as painted, the staff after its golden line was widened. The reviewer worked from still pictures, not the film. The golden line was then made one step paler, as the reviewer suggested; the still pictures show that version, the film the one before.

## Open

1. **Greatsword pose.** The guard reached into the breastplate. The stance, carry and swing were turned to clear it, and a jump after the strike was repaired. These changes are in the test build only and need approval with the samples. Deepwrought's guard still touches the right sleeve for a moment in the swing.
2. **Staff and robe.** The lower end of any staff goes into Firstlight's wide robe in stance and casting. Firstlight is being rebuilt, and the point is passed on.
3. **Shield straps** run into thick bracers. It shows only from the inside. Following shields get a wider strap.
4. **Green tunic.** It exists only on the old character body, which cannot hold the new test poses. Homespun clothes on the new body stand in for it in the pictures.
5. **Armor in the pictures** of Dawnmetal, Deepwrought, Skirl and Firstlight is not painted yet. The one-handed swords beside the shields are the older models.
6. Flicker of thin edges in motion was not measured for the weapons.
