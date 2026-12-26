"""Step 5 (plain Python): lay out the comparison from the renders. py study.py <render folder> <work folder> <asset id> <title> <out folder>"""
import sys, os, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
R, W, id, title, out = sys.argv[1:6]; F = 'C:/Windows/Fonts/'; ft = lambda s, b=0: ImageFont.truetype(F + ('segoeuib.ttf' if b else 'segoeui.ttf'), s); INK, SOFT = '#2b3140', '#6d7480'
VAR = [('O', 'Concept'), ('M', 'Model today'), ('A', 'A  Projection'), ('B', 'B  Procedural'), ('C', 'C  Hybrid')]; GRASS, ROAD = '#747a37', '#9a8166'     # the live terrain's grass and dirt colours


def pic(v, w, mode, bg=None):
    im = Image.open(f'{R}/{id}_{v}_{w}_{"unlit" if v == "O" else mode}.png').convert('RGBA')
    if bg: b = Image.new('RGBA', im.size, bg); b.alpha_composite(im); im = b
    return im
def sheet(name, sub, rows, colw, labels=True):
    """rows: (label, height, [images]) laid on a common grid."""
    L = 200; top = 150; Wd = L + colw * len(rows[0][2]) + 40; H = top + sum(r[1] + 44 for r in rows) + 30; S = Image.new('RGB', (Wd, H), '#ffffff'); d = ImageDraw.Draw(S); d.text((40, 24), title, font=ft(44, 1), fill=INK); d.text((40, 84), sub, font=ft(24), fill=SOFT)
    y = top
    for lab, h, ims in rows:
        for k, l in enumerate(lab.split('\n')): d.text((40, y + 10 + 28 * k), l, font=ft(22), fill=SOFT)
        for j, (cap, im) in enumerate(ims):
            x = L + colw * j; d.text((x + colw / 2, y - 6), cap, font=ft(22, 1), fill=INK, anchor='ma')
            if im is None: continue
            k = min((colw - 24) / im.width, h / im.height); k = min(k, 4); q = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS if k < 1.5 else Image.NEAREST); S.paste(q, (round(x + (colw - q.width) / 2), round(y + 28 + (h - q.height) / 2)), q if q.mode == 'RGBA' else None)
        y += h + 44
    fp = f'{out}/{id}_{name}.jpg'; S.save(fp, quality=90, optimize=True); print('STUDY', fp, S.size)
def crop(im, box): w, h = im.size; return im.crop([round(b * s) for b, s in zip(box, (w, h, w, h))])


CLOSE = {'skirl_warhammer': [('side', (.0, .0, .62, .34)), ('three', (.0, .02, 1, .34)), ('side', (.30, .33, .62, .62))], 'iron_shield': [('side', (.0, .0, .55, .45)), ('side', (.30, .30, .98, .74)), ('rear', (.1, .2, .95, .75))]}.get(id, [('side', (0, 0, 1, .4)), ('three', (0, 0, 1, .4)), ('side', (0, .55, 1, 1))])
tall = 'shield' not in id; h = 900 if tall else 560; cw = 520
if __name__ == '__main__':
    os.makedirs(out, exist_ok=True)
    sheet('views', 'Same camera, scale and background. Texture alone, no scene light. 2048 px working maps.', [(f'{n}', h, [(c, pic(v, w, 'unlit')) for v, c in VAR]) for n, w in (('Side', 'side'), ('Three-quarter', 'three'), ('Rear\nthree-quarter', 'rear'), ('Back', 'back'))], cw)
    sheet('lit', 'Same light on every model: one warm sun, a cool fill and sky light. The concept is a painted picture, so it is not relit.', [(n, h, [(c, pic(v, w, 'lit')) for v, c in VAR]) for n, w in (('Three-quarter', 'three'), ('Rear\nthree-quarter', 'rear'))], cw)
    sheet('close', 'Close-ups of the texture alone, 2048 px working maps.', [(f'Detail {k + 1}', 470, [(c, crop(pic(v, w, 'unlit'), b)) for v, c in VAR]) for k, (w, b) in enumerate(CLOSE)], cw)
    rows = []
    for n, bg in (('Game camera\n7.5 m, 32 degrees\nenlarged 3x\non grass', GRASS), ('Same, on road', ROAD)): rows.append((n, 420, [(c, None if v == 'O' else (lambda q: q.resize((q.width * 3, q.height * 3), Image.NEAREST))(crop(pic(v, 'play', 'lit', bg), (.18, .18, .82, .82)))) for v, c in VAR]))
    for n, bg in (('64 px icon\nenlarged 4x\non grass', GRASS), ('On road', ROAD), ('On white', '#ffffff')):
        r = []
        for v, c in VAR: q = pic(v, 'side', 'unlit'); q = q.crop(q.getbbox()); s = 64 / max(q.size); q = q.resize((max(1, round(q.width * s)), max(1, round(q.height * s))), Image.LANCZOS); b = Image.new('RGB', (80, 80), bg); b.paste(q, ((80 - q.width) // 2, (80 - q.height) // 2), q); r.append((c, b.resize((320, 320), Image.NEAREST)))
        rows.append((n, 330, r))
    sheet('gameplay', 'At play distance on the live terrain colours (1080-line screen, 58 degree lens), and as a 64 px icon.', rows, cw)
    sheet('uv', 'The painted sheets in the authored UV layout, 2048 px.', [('UV sheet', 760, [(c, Image.open(f'{W}/{id}_{v}_1024.png')) for v, c in VAR[2:]])], 790)
