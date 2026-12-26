"""Lay out concept sheets from kit renders (Pillow). Every sheet follows the standard's fixed checklist."""
import json, math, os, re, sys
from PIL import Image, ImageDraw, ImageFont
F = 'C:/Windows/Fonts/'; INK = '#2b3140'; SOFT = '#7b8290'; RULE = '#d9dce1'; BAND = '#eceef1'; DATE = '26 December 2026'
def ft(n, s): return ImageFont.truetype(F + n, s)
R, B, MONO, SER = 'segoeui.ttf', 'segoeuib.ttf', 'consola.ttf', 'constanb.ttf'

FAM = {  # title, band line, swatches, kit shapes, construction, supporting materials
 'copper': ('Copper', 'Ordinary band', 'Rounded, hammered, tied on', [('Rounded wedge', 'M 80,20 L 80,50 C 60,60 40,85 15,80 C 0,60 0,10 15,-10 C 40,-15 60,10 80,20'), ('Flat disc', 'M 80,35 C 80,95 0,95 0,35 C 0,-25 80,-25 80,35'), ('Teardrop', 'M 40,85 C 55,55 80,45 72,15 C 65,-15 15,-15 8,15 C 0,45 25,55 40,85')], 'One cast piece, hammered cold, lashed in an X with rawhide'),
 'boarhide': ('Boarhide', 'Hide set, ordinary band', 'Thick slabs, big stitches', [('Rounded slab', 'M 5,14 L 5,66 L 14,75 L 66,75 L 75,66 L 75,14 L 66,5 L 14,5'), ('Bristle wedge', 'M 5,10 L 24,62 L 34,14 L 50,68 L 58,14 L 74,58 L 78,10')], 'Few large slabs joined with wide cross stitches'),
 'homespun': ('Homespun', 'Cloth set, ordinary band', 'Loose, patched, simple', [('Rectangle', 'M 12,2 L 12,78 L 68,78 L 68,2'), ('Square patch', 'M 18,18 L 16,64 L 64,66 L 66,16')], 'Two flat panels tied with a rope belt'),
 'goatleather': ('Goat Leather', 'Hide set, ordinary band', 'Padded, warm, fleece at the rim', [('Soft lozenge', 'M 40,2 Q 60,28 72,40 Q 60,52 40,78 Q 20,52 8,40 Q 20,28 40,2'), ('Rolled tube', 'M 14,24 Q 2,40 14,56 L 66,56 Q 78,40 66,24')], 'Broad quilted panels over wool, tied with horn toggles'),
 'serpent': ('Stillwater Serpent', 'Hide set, resonant band', 'Smooth scales in one diagonal sweep', [('Teardrop scale', 'M 28.0,76 L 52.0,76 L 66.0,30 L 65.3,24 L 63.4,18.3 L 60.3,13.2 L 56.2,8.9 L 51.3,5.7 L 45.8,3.7 L 40.0,3 L 34.2,3.7 L 28.7,5.7 L 23.8,8.9 L 19.7,13.2 L 16.6,18.3 L 14.7,24 L 14.0,30'), ('S-shaped panel', 'M 8.0,20.0 L 11.4,24.3 L 14.8,28.2 L 18.2,31.3 L 21.6,33.3 L 25.0,34.0 L 28.4,33.3 L 31.8,31.3 L 35.2,28.2 L 38.6,24.3 L 42.0,20.0 L 45.4,15.7 L 48.8,11.8 L 52.2,8.7 L 55.6,6.7 L 59.0,6.0 L 62.4,6.7 L 65.8,8.7 L 69.2,11.8 L 72.6,15.7 L 76.0,20.0 L 76.0,48.0 L 72.6,43.7 L 69.2,39.8 L 65.8,36.7 L 62.4,34.7 L 59.0,34.0 L 55.6,34.7 L 52.2,36.7 L 48.8,39.8 L 45.4,43.7 L 42.0,48.0 L 38.6,52.3 L 35.2,56.2 L 31.8,59.3 L 28.4,61.3 L 25.0,62.0 L 21.6,61.3 L 18.2,59.3 L 14.8,56.2 L 11.4,52.3 L 8.0,48.0')], 'Large graded scales wrapped over close-fitting leather'),
 'echohewn': ('Echohewn', 'Cloth set, resonant band', 'Stiff, tall and crisp', [('Tall triangle', 'M 28,2 L 52,2 L 42,78 L 38,78'), ('Slot', 'M 34,8 L 46,8 L 46,72 L 34,72')], 'A stiff mantle over a light robe, with horn stays'),
 'fellstag': ('Fell Stag', 'Hide set, resonant band', 'Long, clean cuts that lift in the wind', [('Long triangle', 'M 22,76 L 58,76 L 46,4 L 40,2'), ('Split tail', 'M 10,78 L 70,78 L 70,40 L 58,2 L 40,58 L 22,2 L 10,40')], 'Narrow panels laced with pale wool cord'),
 'memorywarden': ('Memorywarden', 'Cloth set, resonant band', 'Heavy, still and stepped', [('Trapezoid', 'M 24,68 L 56,68 L 74,12 L 6,12'), ('Stepped band', 'M 26,74 L 54,74 L 54,54 L 64,54 L 64,32 L 74,32 L 74,8 L 6,8 L 6,32 L 16,32 L 16,54 L 26,54')], 'Layered wraps held by a wide belt'),
 'ashhound': ('Ash Hound Pelt', 'Hide set, touched band', 'Ragged fur, pale at the tips', [('Ragged clump', 'M 10,74 L 70,76 Q 62,40 44,2 Q 40,24 30,32 Q 28,22 20,16 Q 16,46 10,74'), ('Narrow strap', 'M 4,32 L 76,32 L 76,48 L 4,48')], 'One whole pelt strapped over plain dark leather'),
 'riverwarden': ('Riverwarden Linen', 'Cloth set, touched band', 'Long, smooth layers like moving water', [('S-curve', 'M 34.6,4.0 L 41.6,8.5 L 47.4,13.0 L 51.1,17.5 L 52.1,22.0 L 50.1,26.5 L 45.4,31.0 L 38.7,35.5 L 31.0,40.0 L 23.4,44.5 L 17.1,49.0 L 13.1,53.5 L 12.1,58.0 L 14.1,62.5 L 19.1,67.0 L 26.2,71.5 L 34.6,76.0 L 45.4,76.0 L 38.4,71.5 L 32.6,67.0 L 28.9,62.5 L 27.9,58.0 L 29.9,53.5 L 34.6,49.0 L 41.3,44.5 L 49.0,40.0 L 56.6,35.5 L 62.9,31.0 L 66.9,26.5 L 67.9,22.0 L 65.9,17.5 L 60.9,13.0 L 53.8,8.5 L 45.4,4.0'), ('Long teardrop', 'M 40.0,77.0 L 40.0,76.1 L 40.3,73.3 L 40.9,68.9 L 42.1,63.1 L 43.8,56.1 L 45.9,48.2 L 47.9,40.0 L 49.6,31.8 L 50.6,23.9 L 50.6,16.9 L 49.3,11.1 L 47.0,6.7 L 43.7,3.9 L 40.0,3.0 L 36.3,3.9 L 33.0,6.7 L 30.7,11.1 L 29.4,16.9 L 29.4,23.9 L 30.4,31.8 L 32.1,40.0 L 34.1,48.2 L 36.2,56.1 L 37.9,63.1 L 39.1,68.9 L 39.7,73.3 L 40.0,76.1')], 'Two offset layers tied with a woven reed sash'),
 'ridgewool': ('Ridge Wool', 'Cloth set, ordinary band', 'A heavy bell with one stripe', [('Bell', 'M 28,76 Q 40,82 52,76 Q 56,30 76,4 L 4,4 Q 24,30 28,76'), ('Thick roll', 'M 14,28 Q 2,40 14,52 L 66,52 Q 78,40 66,28')], 'Thick felted panels closed with one large horn pin'),
 'iron': ('Iron', 'Ordinary band', 'Square, riveted, mended', [('Rectangle', 'M 5,5 L 5,75 L 75,75 L 75,5'), ('Square block', 'M 18,15 L 18,65 L 68,65 L 68,15'), ('L bracket', 'M 5,0 L 5,80 L 32,80 L 32,28 L 80,28 L 80,0')], 'Bars and plates folded, overlapped and riveted; every joint shows'),
 'steel': ('Steel', 'Ordinary band', 'Straight, beveled, exact', [('Narrow taper', 'M 28,-10 L 40,90 L 52,-10'), ('Diamond section', 'M 0,40 L 40,62 L 80,40 L 40,18'), ('Slim chevron', 'M 5,15 L 40,60 L 75,15 L 75,35 L 40,80 L 5,35')], 'Fitted socket, two side straps and flush pins'),
 'cinderbrand': ('Cinderbrand', 'Touched band', 'Hooked backward, branded, soot-black', [('Back hook', 'M 0,70 C 40,85 80,60 78,0 C 60,35 40,45 0,40'), ('Narrow spike', 'M 30,-10 L 40,90 L 50,-10'), ('Sunken brand', 'M 10,10 L 10,70 L 70,70 L 70,10')], 'Heavy one-piece forging; collars clamp shut like shackles'),
 'stillsilver': ('Stillsilver', 'Resonant band, water tradition', 'One flowing S-curve, no corners', [('S-curve', 'M 0,70 C 40,100 30,10 80,20 C 45,-5 10,20 0,70'), ('Off-centre crescent', 'M 60,90 C 0,80 -10,10 50,-10 C 25,25 30,55 60,90'), ('Water drop', 'M 40,90 C 50,55 78,45 72,12 C 62,-15 18,-15 8,12 C 2,45 30,55 40,90')], 'Parts poured together; the collar wraps like water round a stone'),
 'skirl': ('Skirl', 'Resonant band, air tradition', 'Long, pierced, swept back', [('Long triangle', 'M 0,10 L 0,65 L 95,45'), ('Paired slots', None), ('Swept fin', 'M 0,-10 C 15,30 45,65 95,90 C 60,50 45,20 35,-10'), ('Split tail', 'M 0,75 C 40,72 70,80 95,95 C 75,60 50,52 35,48 C 55,40 70,42 85,45 C 60,18 30,15 0,18'), ('Three flutes', None)], 'Split collar laced with wool; ribs and fins on a narrow spine'),
 'mirewrought': ('Mirewrought', 'Resonant band, earth tradition', 'Broad-based, stepped, heavy', [('Trapezoid', 'M 0,0 L 22,75 L 62,75 L 84,0'), ('Stepped terrace', 'M 0,0 L 0,24 L 14,24 L 14,48 L 28,48 L 28,72 L 58,72 L 58,48 L 72,48 L 72,24 L 86,24 L 86,0'), ('Rounded stone', 'M 5,20 C 5,60 25,70 45,68 C 75,65 82,45 78,22 C 70,0 15,0 5,20')], 'Thick stacked layers like cut peat; broad bands hold a set stone'),
 'ashsteel': ('Ashsteel', 'Resonant band, fire tradition', 'Leaning forward, split like basalt', [('Forward wedge', 'M 0,80 L 80,60 L 80,10 L 30,0'), ('Six-sided column', 'M 20,0 L 20,75 L 40,88 L 60,75 L 60,0 L 40,-10'), ('Split facet', 'M 5,5 L 0,70 L 38,85 L 46,40 L 34,0')], 'Solid mass split by one controlled seam; tall six-sided collar'),
 'hollowglass': ('Hollowglass', 'Warforged band', 'Black core, red glass shards', [('Irregular shard', 'M 10,0 L 0,50 L 28,95 L 45,60 L 70,40 L 52,5'), ('Melted drip', 'M 0,80 L 80,80 C 78,55 64,60 60,35 C 56,10 44,10 42,40 C 38,62 20,45 18,55 C 14,66 4,60 0,80'), ('Broken triangle', 'M 5,0 L 40,85 L 52,55 L 62,58 L 85,5')], 'A plain blackened spine with glass fused on; metal sags at the join'),
 'deepwrought': ('Deepwrought', 'Ancient band', 'Interlocked stone-like blocks', [('Interlocking block', 'M 0,0 L 0,75 L 50,75 L 50,50 L 80,50 L 80,25 L 50,25 L 50,0'), ('Key notch', 'M 0,5 L 0,75 L 80,75 L 80,5 L 55,5 L 55,30 L 62,30 L 62,50 L 20,50 L 20,30 L 27,30 L 27,5'), ('Squared column', 'M 22,-8 L 22,88 L 60,88 L 60,-8')], 'Blocks locked like a puzzle; no rivets, straps or lashings'),
 'dawnmetal': ('Dawnmetal', 'Mythic band', 'One seamless arc, almost no detail', [('Continuous arc', 'M 0,0 C 5,60 40,90 95,90 C 50,75 22,45 0,0'), ('Slender ellipse', 'M 40,95 C 58,70 58,10 40,-15 C 22,10 22,70 40,95')], 'One piece with no joints; the head grows out of the haft'),
}
def pal(fam):
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kit.py'), encoding='utf-8').read(); ns = {}
    a = src.index('METALS = {'); exec(src[a:src.index('WOODS = {')], ns); return ns
K = pal('')
def lin_path(s, n=16):
    out = []
    for c, a in re.findall(r'([MLC])([^MLC]*)', s):
        P = [(float(x), float(y)) for x, y in re.findall(r'(-?[\d.]+),(-?[\d.]+)', a)]
        if c != 'C': out += P
        else:
            for i in range(0, len(P), 3):
                p0, (p1, p2, p3) = out[-1], P[i:i + 3]
                out += [tuple((1 - t) ** 3 * p0[k] + 3 * (1 - t) ** 2 * t * p1[k] + 3 * (1 - t) * t * t * p2[k] + t ** 3 * p3[k] for k in (0, 1)) for t in [j / n for j in range(1, n + 1)]]
    return out

class Sheet:
    def __init__(s, W, H, title, sub, note='', rev=1, src=None, small='CAELMOR'):
        s.im = Image.new('RGB', (W, H), '#ffffff'); s.d = ImageDraw.Draw(s.im); s.W, s.H, s.src = W, H, src
        x = 130
        for c in small: s.d.text((x, 92), c, font=ft('constan.ttf', 38), fill='#6580a8'); x += s.d.textlength(c, font=ft('constan.ttf', 38)) + 15
        s.d.text((128, 140), title, font=ft(SER, 92), fill=INK)
        s.t(W - 130, 112, sub, 'ra', 34, INK); s.t(W - 130, 160, note, 'ra', 30); s.t(W - 130, 204, f'Revision {rev}, {DATE}', 'ra', 30); s.line(130, 284, W - 130, 284)
    def t(s, x, y, t, a='la', z=30, c=SOFT, f=R): s.d.text((x, y), t, font=ft(f, z), fill=c, anchor=a)
    def line(s, *p): s.d.line(p, fill=RULE, width=2)
    def load(s, n, src=None):
        src = src or s.src; return Image.open(f'{src}/{n}.png').convert('RGBA'), json.load(open(f'{src}/meta.json'))[n]
    def put(s, n, x, gy, ppm, black=False, src=None, anchor='origin'):
        """Place a render with its grip origin at x, gy, at ppm pixels a metre."""
        im, m = s.load(n, src); k = ppm / m['ppm']; im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
        if black: q = Image.new('RGBA', im.size, (0, 0, 0, 0)); q.paste((14, 16, 20, 255), (0, 0), im.split()[3]); im = q
        X = round(x - (m['ox'] * k if anchor == 'origin' else im.width / 2)); Y = round(gy - m['oy'] * k); s.im.paste(im, (X, Y), im); return X, Y, im.width, im.height
    def small(s, n, x, y, h, bg='#ffffff', zoom=1, src=None):
        im, _ = s.load(n, src); im = im.crop(im.getbbox()); im = im.resize((max(1, round(im.width * h / im.height)), h), Image.LANCZOS)
        t = Image.new('RGB', (im.width + 16, h + 16), bg); t.paste(im, (8, 8), im); t = t.resize((t.width * zoom, t.height * zoom), Image.NEAREST); s.im.paste(t, (round(x), round(y))); return t.width
    def swatches(s, fam, x, y, extra, w=230, h=72, names=None):
        sh, dk, bd, hi, ac = K['METALS'][fam][:5] if fam in K['METALS'] else (*K['RAMPS'][fam], None)
        if fam == 'cinderbrand': dk, bd = '#3b3842', '#25232a'
        if fam == 'hollowglass': rows = [('Fracture', '#ee5a4e'), ('Glass', '#8e1c29'), ('Black steel', '#2c2628'), ('Shadow', '#0b090a'), ('Glass shade', '#5c101c')]
        else: rows = [('Highlight', hi), ('Primary', bd), ('Secondary', dk), ('Shadow', sh)] + ([('Accent', ac)] if ac else [])
        for j, group in enumerate((rows, extra)):
            for n, c in group:
                s.d.rounded_rectangle((x, y, x + w - 26, y + h), 9, fill=c, outline=RULE if c.lower() in ('#ffffff', '#fffdf2', '#fffaf0', '#fffdf5') else None, width=2)
                s.t(x, y + h + 8, n, z=26, c=INK); s.t(x, y + h + 45, c, z=24, f=MONO); x += w
            x += 40
        return x
    def shapes(s, fam, x, y, size=190, gap=235):
        G_ = K['METALS'].get(fam) or K['RAMPS'][fam]; bd, ln = G_[2], G_[0]
        if fam == 'hollowglass': bd = '#8e1c29'
        if fam == 'cinderbrand': bd = '#3b3842'
        for n, o in FAM[fam][3]:
            q = Image.new('RGB', (480, 480), '#ffffff'); d = ImageDraw.Draw(q); f = lambda P: [(40 + (a + 4) * 4, 400 - b * 3.6) for a, b in P]
            def poly(P, c): P = f(P); d.polygon(P, fill=c); d.line(P + P[:2], fill=ln, width=8, joint='curve')
            if n == 'Paired slots': poly([(0, 5), (0, 78), (92, 66), (92, 17)], bd); poly([(10, 60), (82, 55), (82, 51), (10, 47)], '#ffffff'); poly([(10, 36), (82, 32), (82, 28), (10, 23)], '#ffffff')
            elif n == 'Three flutes':
                poly(lin_path('M 0,75 C 40,80 70,65 95,40 C 70,18 40,5 0,8'), bd)
                for z, e in ((56, 60), (42, 74), (28, 60)): poly([(10, z + 2.5), (e, 42 + (z - 42) * .5), (10, z - 2.5)], ln)
            else: poly(lin_path(o), bd)
            if n == 'Sunken brand': poly([(24, 24), (24, 56), (56, 56), (56, 24)], '#7d3a2c')
            q = q.resize((size, size), Image.LANCZOS); s.im.paste(q, (round(x), round(y))); s.t(x + size / 2, y + size + 2, n, 'ma', 26); x += gap
        return x
    def save(s, p): os.makedirs(os.path.dirname(p) or '.', exist_ok=True); s.im.save(p, optimize=True); print('SHEET', p)

def silhouettes(src, names, out, ppm=1000):
    """Black on white orthographic side views for measuring models: ppm pixels a metre, origin (grip centre) listed in scale.json."""
    os.makedirs(out, exist_ok=True); fp = f'{out}/scale.json'; info = json.load(open(fp)) if os.path.exists(fp) else {}
    meta = json.load(open(f'{src}/meta.json'))
    for n in names:
        im = Image.open(f'{src}/{n}_side.png').convert('RGBA'); m = meta[n + '_side']; k = ppm / m['ppm']; a = im.split()[3].resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
        q = Image.new('L', a.size, 255); q.paste(0, (0, 0), a); q.save(f'{out}/{n}.png', optimize=True); info[n] = dict(metres_per_pixel=1 / ppm, origin_px=[round(m['ox'] * k, 1), round(m['oy'] * k, 1)], size_m=m['size'])
    json.dump(info, open(fp, 'w'), indent=1)

FIG = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'figure_male.png')
def item_sheet(src, name, fam, title, sub, out, rev, extra, lines, L, gripz=None, foot=()):
    """One item: side and three-quarter view, silhouette, scale figure, 64 px preview, swatches, shape kit, construction notes."""
    s = Sheet(3840, 2160, title, sub, f'Length {L:.2f} m', rev, src); m = json.load(open(f'{src}/meta.json')); a, b = m[name + '_side'], m[name + '_three']
    H = a['h'] / a['ppm']; top = a['oy'] / a['ppm']; ppm = min(1540 / H, 1000 / (a['w'] / a['ppm']), 1050 / (b['w'] / b['ppm'])); gy = 348 + top * ppm + (1540 - H * ppm) / 2
    if gripz: s.d.rectangle((130, gy - gripz[1] * ppm, 2350, gy - gripz[0] * ppm), fill=BAND); s.t(146, gy - gripz[1] * ppm + 8, 'Grip', z=26)
    ca = (a['ox'] - a['w'] / 2) / a['ppm'] * ppm; cb = (b['ox'] - b['w'] / 2) / b['ppm'] * ppm
    s.put(name + '_side', 720 + ca, gy, ppm); s.put(name + '_three', 1790 + cb, gy, ppm); s.t(130, 306, 'Front view' if 'shield' in name else 'Side view', c=INK); s.t(1300, 306, 'Three-quarter view', c=INK)
    s.swatches(fam, 130, 1930, extra); X = 2480; s.line(2415, 330, 2415, 2090)
    s.t(X, 306, 'Silhouette', c=INK); q = min(740 / H, 500 / (a['w'] / a['ppm'])); s.put(name + '_side', X + 240 + (a['ox'] - a['w'] / 2) / a['ppm'] * q, 370 + top * q, q, True)
    s.t(3060, 306, 'Scale beside the 1.705 m male', c=INK); f = Image.open(FIG); fh = 700; f = f.resize((round(f.width * fh / f.height), fh), Image.LANCZOS); s.im.paste(Image.new('RGB', f.size, '#d3d7dd'), (3040, 370), f)
    k = fh / 1.705; s.put(name + '_side', 3040 + f.width + 25 + a['ox'] / a['ppm'] * k, 370 + fh - (H - top) * k, k)
    y = 1180; s.line(X, y - 22, s.W - 130, y - 22); s.t(X, y, 'Gameplay size: 64 px, and enlarged three times', c=INK); x = X
    for bg in ('#ffffff', '#6f7a52', '#b9a88a'): x += s.small(name + '_side', x, y + 120, 64, bg) + 40
    x = max(x, X + 520)
    for bg in ('#ffffff', '#6f7a52'): x += s.small(name + '_side', x, y + 52, 64, bg, 3) + 30
    y = 1570; s.line(X, y - 22, s.W - 130, y - 22)
    if fam in FAM: s.t(X, y, 'Shape kit', c=INK); s.shapes(fam, X - 10, y + 40, 190, 246)
    y = 1850
    for l in lines: s.t(X, y, l, z=28); y += 40
    s.save(out)
