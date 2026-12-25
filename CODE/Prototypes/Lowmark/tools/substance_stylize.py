# Turn rendered Substance texture sets into small, painted-looking, near-neutral
# tiles for the Three.js kit. Runs in Blender's own Python (numpy, image IO), so
# start a separate background Blender; it never touches an open session:
#
#   & "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup `
#     --python tools/substance_stylize.py -- <source dir> <out dir> [size]
#
# <source dir> holds <stem>_basecolor.tga and <stem>_normal.png pairs exported from
# Substance (Painter, Sampler or the Blender add-on). Output: <out dir>/<key>.png and
# manifest.json. The kit multiplies these maps by vertex colour, so each tile is
# pulled towards a light neutral, contrast is gathered into broad shapes, and the
# normal map is baked in as top-left light (the RS-style painted look has no
# normal maps at runtime).
#
# Licence: Adobe Substance 3D Assets terms (22 April 2025) bar distributing an
# asset except inside a modified or larger work, and bar any use that lets a third
# party separately download or extract it. The repository is public, so the
# sources and these outputs stay out of git (kit/substance/ is ignored).
import sys, os, json, glob
import numpy as np
import bpy

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
src, out = argv[0], argv[1]
size = int(argv[2]) if len(argv) > 2 else 256
os.makedirs(out, exist_ok=True)

# kit finish key -> (source stem prefix, mean colour (the canvas finish's ground, so
# the vertex colours tuned against it still read), kept chroma, baked light, blur radius[, contrast])
PLAN = {
    'fieldstone': ('medieval_castle_wall', '9d968a', .30, .55, 1),
    'lime':       ('wattle_and_daub',      'ece6da', .20, .25, 3, .07),   # daub stains read as dirt: keep it faint
    'oak':        ('medieval_timber_beam', 'c8b398', .30, .40, 2),
    'tar':        ('worn_wood_planks',     '8a7a68', .30, .45, 1),
    'thatch':     ('medieval_thatch_roof', 'b29a6c', .35, .45, 2),
    'straw':      ('hay',                  'c2a96e', .35, .35, 2),
    'shingle':    ('medieval_wood_shingle_roof', 'a8a29a', .35, .50, 1),
    'grass':      ('grass_countryside',    'b8b8b0', .45, .30, 2),
    'iron':       ('iron_forged',          '8c8c8c', .20, .40, 1),
}
CONTRAST = .19
srgb = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)

def load(path):
    im = bpy.data.images.load(path, check_existing=False)
    w, h = im.size
    a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    return a.reshape(h, w, 4)[::-1, :, :3]          # top row first

def shrink(a, n):
    h, w, c = a.shape; f = h // n                  # block mean keeps the tile seamless
    return a[:n * f, :n * f].reshape(n, f, n, f, c).mean(axis=(1, 3))

def blur(a, r=1):
    o = a.copy()
    for ax in (0, 1):
        o = sum(np.roll(o, d, axis=ax) for d in range(-r, r + 1)) / (2 * r + 1)   # wraps: seamless
    return o

def save(a, path):
    n = a.shape[0]
    im = bpy.data.images.new('out', n, n, alpha=False)
    rgba = np.concatenate([np.clip(a, 0, 1), np.ones((n, n, 1), np.float32)], axis=2)[::-1]
    im.pixels.foreach_set(rgba.ravel()); im.filepath_raw = path; im.file_format = 'PNG'; im.save()
    bpy.data.images.remove(im)

manifest = {}
for key, (stem, mean, chroma, light, rad, *more) in PLAN.items():
    contrast = more[0] if more else CONTRAST
    base = glob.glob(os.path.join(src, '**', stem + '_*basecolor.tga'), recursive=True)
    if not base: print('skip', key, '(no', stem, ')'); continue
    col = load(base[0])
    nrm_path = base[0].replace('basecolor.tga', 'normal.png')
    col = shrink(col, size)
    lum = col @ np.array([.299, .587, .114], np.float32)
    # Broad shapes over grain: soften the fine noise, keep mid-scale structure.
    lum_s = blur(lum[..., None], rad)[..., 0]
    lum = .6 * lum_s + .4 * lum
    if os.path.exists(nrm_path):
        nrm = shrink(load(nrm_path), size) * 2 - 1
        L = np.array([-.45, .55, .70], np.float32); L /= np.linalg.norm(L)   # top-left light, +Y normal
        shade = np.clip(nrm @ L, 0, 1)
        shade = blur(shade[..., None], 1)[..., 0]
        lum = lum * (1 - light + light * 1.35 * shade)
    # Gather contrast and lift to the kit's light neutral.
    lum = 1 + (lum - lum.mean()) / (lum.std() + 1e-5) * contrast
    tint = col / (col @ np.array([.299, .587, .114], np.float32) + 1e-4)[..., None]
    tint = 1 + (tint - 1) * chroma
    tint /= tint.reshape(-1, 3).mean(axis=0)               # local hue only; the mean is set below
    save(lum[..., None] * tint * srgb(mean), os.path.join(out, key + '.png'))
    manifest[key] = {'source': os.path.basename(base[0]), 'size': size}
    print('wrote', key, 'from', stem)

json.dump(manifest, open(os.path.join(out, 'manifest.json'), 'w'), indent=1)
