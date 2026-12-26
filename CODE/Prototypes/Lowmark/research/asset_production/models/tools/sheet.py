# Contact sheets (Pillow).  py -3 sheet.py compare <model shots> <concept shots|-> <out.jpg> id,id,...
#                           py -3 sheet.py grid <model shots> <out.jpg> id,id,... [columns]
import sys, os, json
from PIL import Image, ImageDraw, ImageFont, ImageChops
HERE = os.path.dirname(os.path.abspath(__file__)); AUD = json.load(open(os.path.join(HERE, '..', 'audit.json')))
F = lambda n, b=False: ImageFont.truetype('seguisb.ttf' if b else 'segoeui.ttf', n); BG, INK, SOFT = (242, 240, 236), (34, 36, 42), (120, 122, 128); GRASS, ROAD = (110, 124, 82), (186, 170, 138)
def pic(d, id, v): p = os.path.join(d, f'{id}_{v}.png'); return Image.open(p).convert('RGBA') if os.path.exists(p) else None
def fit(im, w, h):
    k = min(w / im.width, h / im.height); return im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
def paste(S, im, box):
    if im: x, y, w, h = box; im = fit(im, w, h); S.paste(im, (x + (w - im.width) // 2, y + (h - im.height) // 2), im)
def match(dm, dc, id, ppm=600):
    """Overlay of both outlines at one scale, grips aligned, and their overlap (intersection over union)."""
    A, B = pic(dm, id, 'side'), pic(dc, id, 'side')
    if not (A and B): return None, None
    ma, mb = (json.load(open(os.path.join(d, 'meta.json')))[f'{id}_side'] for d in (dm, dc)); L = []
    if AUD[id]['category'] == 'shield':          # arms-length offset differs on purpose, so centre both
        for m in (ma, mb): m['ox'], m['oy'] = m['w'] / 2, m['h'] / 2
    e = [max(m['ox'] / m['ppm'] for m in (ma, mb)), max((m['w'] - m['ox']) / m['ppm'] for m in (ma, mb)), max(m['oy'] / m['ppm'] for m in (ma, mb)), max((m['h'] - m['oy']) / m['ppm'] for m in (ma, mb))]
    W, H = round((e[0] + e[1]) * ppm) + 2, round((e[2] + e[3]) * ppm) + 2
    for im, m in ((A, ma), (B, mb)):
        k = ppm / m['ppm']; a = im.getchannel('A').resize((round(m['w'] * k), round(m['h'] * k)), Image.BOX); c = Image.new('L', (W, H)); c.paste(a, (round(e[0] * ppm - m['ox'] * k), round(e[2] * ppm - m['oy'] * k))); L.append(c.point(lambda v: 255 if v > 127 else 0))
    n = lambda i: i.histogram()[255]; i, u = n(ImageChops.multiply(*L)), n(ImageChops.lighter(*L)); out = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    out.paste((60, 66, 78, 255), mask=ImageChops.multiply(*L)); out.paste((214, 62, 52, 255), mask=ImageChops.subtract(L[0], L[1])); out.paste((40, 130, 220, 255), mask=ImageChops.subtract(L[1], L[0])); return out, i / u
def game(dm, id, ppm=105, k=4):
    """Pixels as in play: the 7.5 m camera at 1080p shows about 130 px per metre; 105 is a cautious value."""
    im = pic(dm, id, 'game')
    if not im: return None
    m = json.load(open(os.path.join(dm, 'meta.json')))[f'{id}_game']; q = im.resize((max(1, round(im.width * ppm / m['ppm'])), max(1, round(im.height * ppm / m['ppm']))), Image.BOX); W, H = q.width + 14, q.height + 14; S = Image.new('RGB', (W * 2, H), GRASS); S.paste(ROAD, (W, 0, W * 2, H)); S.paste(q, (7, 7), q); S.paste(q, (W + 7, 7), q); return S.resize((S.width * k, S.height * k), Image.NEAREST).convert('RGBA')
def label(g, x, y, id, iou=None):
    a = AUD[id]; g.text((x, y), a['name'], font=F(26, 1), fill=INK); g.text((x, y + 34), f"{a['tris']} triangles, {a['gpu_verts']} GPU vertices" + (f", outline match {iou * 100:.0f}%" if iou else ''), font=F(19), fill=SOFT)
def compare(dm, dc, out, ids):
    cols = ['Concept', 'Model', 'Three-quarter', 'Wireframe', 'Outline: red = extra, blue = missing', 'In-game size, enlarged 4x']; w, h, top = 380, 620, 62; S = Image.new('RGB', (30 + w * 6, top + (h + 92) * len(ids)), BG); g = ImageDraw.Draw(S); res = {}
    for i, c in enumerate(cols): g.text((40 + w * i, 18), c, font=F(20), fill=SOFT)
    for r, id in enumerate(ids):
        y = top + r * (h + 92); ov, iou = match(dm, dc, id); res[id] = iou; label(g, 40, y, id, iou)
        for i, im in enumerate([pic(dc, id, 'side'), pic(dm, id, 'side'), pic(dm, id, 'three'), pic(dm, id, 'wire'), ov, game(dm, id)]): paste(S, im, (40 + w * i, y + 72, w - 26, h))
    fp = os.path.join(HERE, '..', 'review.json'); V = json.load(open(fp)) if os.path.exists(fp) else {}
    for k, v in res.items():
        if v: V.setdefault(k, {})['match'] = f'{v * 100:.0f}%'
    json.dump(V, open(fp, 'w'), indent=1); S.save(out, quality=88); print(out, S.size, {k: v and round(v, 3) for k, v in res.items()})
def grid(dm, out, ids, n=6, view='side', h=430):
    w = 330; rows = -(-len(ids) // n); S = Image.new('RGB', (20 + w * n, 20 + (h + 90) * rows), BG); g = ImageDraw.Draw(S)
    for i, id in enumerate(ids): x, y = 20 + w * (i % n), 20 + (h + 90) * (i // n); paste(S, pic(dm, id, view), (x, y, w - 24, h)); a = AUD[id]; g.text((x, y + h + 6), a['name'], font=F(20, 1), fill=INK); g.text((x, y + h + 34), f"{a['tris']} triangles", font=F(17), fill=SOFT)
    S.save(out, quality=88); print(out, S.size)
def family(dm, dc, out, ids):
    """All metals of one weapon side by side: concept, model, three-quarter, wire, silhouette, in-game size."""
    w = 300; rows = [('Concept', 520), ('Model', 520), ('Three-quarter', 520), ('Wireframe', 520), ('Silhouette', 260), ('In-game size, enlarged 3x', 330)]; S = Image.new('RGB', (150 + w * len(ids), 90 + sum(h + 14 for _, h in rows)), BG); g = ImageDraw.Draw(S); fp = os.path.join(HERE, '..', 'review.json'); V = json.load(open(fp)) if os.path.exists(fp) else {}
    mt = json.load(open(os.path.join(dm, 'meta.json'))); hs = max(mt[f'{i}_side']['h'] for i in ids if f'{i}_side' in mt); ws = max(mt[f'{i}_side']['w'] for i in ids if f'{i}_side' in mt); y = 84
    for nm, h in rows: g.multiline_text((14, y + h // 2 - 20), nm.replace(' ', '\n', 1).replace(', ', ',\n'), font=F(19), fill=SOFT); y += h + 14
    for c, id in enumerate(ids):
        x = 150 + w * c; a = AUD.get(id); _, iou = match(dm, dc, id) if a else (None, None); g.text((x + 6, 14), a['name'] if a else id, font=F(23, 1), fill=INK)
        if iou: V.setdefault(id, {})['match'] = f'{iou * 100:.0f}%'
        if a: g.text((x + 6, 46), f"{a['tris']} triangles" + (f', match {iou * 100:.0f}%' if iou else ''), font=F(17), fill=SOFT)
        side = pic(dm, id, 'side'); sil = None
        if side: sil = Image.new('RGBA', side.size, (0, 0, 0, 0)); sil.paste((16, 17, 20, 255), mask=side.getchannel('A'))
        gm = game(dm, id, k=3); y = 84
        for (nm, h), im in zip(rows, [pic(dc, id, 'side'), side, pic(dm, id, 'three'), pic(dm, id, 'wire'), sil, gm]):
            if im:
                if nm.startswith('In-game'): im = im.crop((0, 0, im.width // 2, im.height))
                else:
                    k = min((w - 16) / max(ws, im.width), h / max(hs, im.height)) if nm != 'Concept' else min((w - 16) / (ws * im.width / side.width) if side else 1, h / (hs * im.height / side.height) if side else 1); im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
                im = im if im.width <= w and im.height <= h else fit(im, w, h); S.paste(im, (x + (w - im.width) // 2, y + (h - im.height) // 2), im)
            y += h + 14
    json.dump(V, open(fp, 'w'), indent=1); S.save(out, quality=86); print(out, S.size, {i: V.get(i, {}).get('match') for i in ids})
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'compare': compare(a[1], a[2], a[3], a[4].split(','))
    elif a[0] == 'family': family(a[1], a[2], a[3], a[4].split(','))
    else: grid(a[1], a[2], a[3].split(','), int(a[4]) if len(a) > 4 else 6, a[5] if len(a) > 5 else 'side')
