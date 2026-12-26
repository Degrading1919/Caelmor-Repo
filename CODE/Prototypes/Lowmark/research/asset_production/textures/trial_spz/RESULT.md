# StableProjectorz trial on the Steel body armor

26 December 2026, at Collin's request. A test on a throwaway copy (geometry from efd7a9b, temporary UVs). Not a final texture, not in the game, not independently reviewed.
Pictures: [all views](../review/spz_steel_trial.jpg), [close-up](../review/spz_steel_closeup.jpg).

## How it can be driven

- Installed: StableProjectorz 2.4.5 with its Forge backend (11 GB). One model: Realistic Vision 5.1 (Stable Diffusion 1.5, photographic style). **No ControlNet model**, the part that makes a picture follow the shape of the armor.
- Forge answers commands on this PC at 127.0.0.1:7860 while StableProjectorz is running. The trial used that. The StableProjectorz window and its project were not touched, so its own projection and brushes are untested.
- The project's GitHub source has a control socket ("agent bridge", off by default) and a separate MCP server. No such port was open here, and I did not find a packaged release with it; the website still offers 2.4.5.
- The linked TRELLIS add-on makes 3D models from pictures. It does not texture an existing model, so it is not needed for this. I did not find it in the usual folders.

## What was tried

**Correction, added later the same day:** in this trial METHOD2 was painted without its plate borders. The imported test copy had lost its hard-edge marks, so no rims or edge light were drawn, and this makes METHOD2 (versions 2, 3 and 4) look plainer and weaker at the ridges than it really is. The ranking against the plain-gray versions does not depend on this, but "a little plain" and "the center ridge weakens" should not be used to judge METHOD2 or the size of the generator's gain. Any repeat must use the armor pipeline in [../armor](../armor/README.md), which has the borders.

Eight matched views in two sheets, sent to img2img, projected back onto the UVs, blended by facing angle. One seed each. 26 to 55 seconds of generation per version.

| Version | Result |
|---|---|
| 1. From plain gray, strength .60 | Convincing polished steel, but highlights and shadows are painted in and fight the game light. Mail became banded plates, random rivets, a different collar, views that disagree, visible patches on the shoulders. Fails the brief. |
| From plain gray, strength .80 | Drew a different suit with legs, hands and a fake watermark. Unusable. |
| 2. METHOD2 alone | Cleanest shapes, mail and light response. Steel is a little plain. |
| 3. Generator over METHOD2, strength .40 | Livelier brushed steel, shapes mostly kept. Mail blurs, the raised center ridge weakens to a dotted line, stray rivets, smeared buckles. |
| 4. METHOD2 plus only the fine detail of 3 | Keeps color, mail and most shapes, adds a little brushed variation. The gain is small and the center ridge still weakens. |

Strength .55 over METHOD2 was generated but not rendered or judged.

- **Coverage:** the eight views reach 56% of the texture, 64% of its open areas. The rest (undersides, overlaps, inner faces) needs METHOD2 anyway.
- **Steel color** (OKLab lightness; the approved standard #929ca5 is .690): METHOD2 .603, version 3 .672, version 1 .631. All darker than the standard on average, with shading included; hue is close.

## Recommendation

Keep METHOD2 as the base and use the generator only as a helper for surface detail on broad steel, masked off mail, ridges, buckles and straps. Before deciding, repeat the test once with a depth ControlNet, which addresses the shape drift. It will not remove painted-in light by itself.

Needs a download, so Collin's yes: `control_v11f1p_sd15_depth`, fp16, 723 MB, from huggingface.co/lllyasviel/control_v11f1p_sd15_depth, license tag "openrail".

## Licenses, read at the source (not legal advice)

| Part | License | For the game |
|---|---|---|
| StableProjectorz (GitHub source), Forge | AGPL-3.0 | Covers the programs. We use them as tools and ship neither. |
| Realistic Vision 5.1 | CreativeML OpenRAIL-M on its Hugging Face page. Civitai's settings for the model allow selling generated images and **require crediting the author** (SG161222) | Usable, with a credit. The licensor claims no rights in the output (section 6). The installed file's hash matches none of the files Civitai lists for 5.1, so it is a re-saved copy from elsewhere, probably the one Forge fetches; its origin is not proven. |
| Depth ControlNet 1.1 | CreativeML OpenRAIL-M, named on its model page; the ControlNet code is Apache 2.0 | Same terms and same list of banned uses (harm, deception, discrimination and similar). Nothing in it bars game art. No non-commercial clause found. |
| TRELLIS add-on | Mostly MIT, some parts under own terms | Its README says work to remove non-commercial dependencies is in progress. Avoid for shipped assets until checked. |

Open points for Collin: whether AI-assisted textures are acceptable for the game at all, since some stores ask for disclosure and copyright in generated parts can be limited.

## Run it

StableProjectorz must be running. `prep_piece.py` (Blender) makes UVs and buffers, `trial.py paint` and `trial.py gen` paint and generate, `mix.py` makes version 4, `../samples/view.mjs` renders. Delete the 215 MB `.npz` afterwards.
