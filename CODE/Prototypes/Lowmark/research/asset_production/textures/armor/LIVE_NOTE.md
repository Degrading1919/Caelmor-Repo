# What the live game needs for metal armor textures

26 December 2026. A note for later. Nothing in the live game was changed.

**Problem.** Metal in these files has almost no color of its own under plain light; it shows what it reflects. The game gives equipment no reflection today, so the metal comes out nearly black.

**Option 1, the intended look.** Two small additions for equipment materials only:
1. One small reflection image per light preset, shared by all equipment, rebuilt when the preset changes. It holds sky, horizon and ground in the preset's colors, and **no sun**: the game's sun light already makes that highlight, and counting it twice burned plates white.
2. A material that uses the reflection for shine only (the game's sky light already gives soft light), with metal at about .75. Our packed map holds roughness and metal in the color map's alpha, so it needs a few lines in the shader. The standard two-map GLB works without those lines and costs one more texture. Working code: `../samples/view.html`, functions `reflection` and `mat`.

Earlier test-shape timing: 2.07 ms against 2.00 ms for plain color, one run on a shared PC. Not yet measured with a crowd.

**Option 2, the cheap fallback.** Use the color map alone, metal 0, roughness about .62, no reflection. No shader or renderer change. The painted borders, ridges and planes carry the look; it reads as painted, matte steel instead of polished steel. [Top row option 1, the two rows below option 2](../review/steel_r2_fallback.jpg). It also suits low-end machines and distant characters. The game must set metal to 0 itself, because the exported files say metal.

**Before going live:** choose per quality level, check every light preset, and time a crowd on both graphics cards.
