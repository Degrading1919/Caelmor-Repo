"""Hair overview sheet: py make_hair.py <set: male|female|facial> <render dirs...>   Every style in four views, one scale."""
import sys, os
from sheets import *
kind, dirs = sys.argv[1], sys.argv[2:]; base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(base, 'tools', 'hair.py'), encoding='utf-8').read(); blk = re.search(kind.upper() + r' = \[(.*?)\]\n', src, re.S).group(1); L = re.findall(r"\('(\w+)', '([^']+)', \w+, '(\w+)'\)", blk)
at = {}
for d in dirs:
    for k in json.load(open(f'{d}/meta.json')): at[k] = d
V = [('front', 'Front'), ('side', 'Side'), ('three', 'Three-quarter'), ('rear', 'Rear')]
LONG = {'medium', 'shoulder', 'tied_back', 'topknot', 'crest_braid', 'low_bun', 'f_medium', 'waves', 'straight', 'high_tail', 'low_tail', 'side_braid', 'twin_braids', 'crown_braid', 'f_curly', 'f_coiled'}
T = {'male': ('Male Hair', 'Sixteen styles on the male head'), 'female': ('Female Hair', 'Sixteen styles on the female head'), 'facial': ('Facial Hair', 'Twelve styles on the male head')}[kind]
s = Sheet(5760, 6000, T[0], T[1], 'Four views each, one scale; hair color is a palette swap', 1 if kind == 'facial' else 2)
load = lambda i, v: (at[f'{kind}_{i}_{v}'], f'{kind}_{i}_{v}')
def met(i, v): d, n = load(i, v); return json.load(open(f'{d}/meta.json'))[n]
# the head axis sits at the same place in every cell
p = 1100; cw = (s.W - 260) / 4; y = 330; sx = .245 * p
for r in range(0, len(L), 4):
    row = L[r:r + 4]; ms = [[met(i, v) for v, _ in V] for i, _, _ in row]; up = max(m['oy'] / m['ppm'] for q in ms for m in q); dn = max((m['h'] - m['oy']) / m['ppm'] for q in ms for m in q)
    for c, (i, n, tone) in enumerate(row):
        X = 130 + c * cw; s.t(X, y, n, c=INK, z=40, f=SER); s.t(X, y + 52, 'Long, up to 3,500 triangles' if i in LONG else 'Scalp only' if i == 'bald' else 'No mesh' if i == 'clean' else 'Painted on the skin' if i == 'stubble' else 'Up to 1,500 triangles' if kind == 'facial' else 'Short, up to 2,000 triangles', z=26)
        k = (cw - 50) / 4 / sx
        for j, (v, vn) in enumerate(V):
            m = ms[c][j]; w = m['w'] / m['ppm']; off = {'side': .015, 'three': .01}.get(v, 0); s.put(load(i, v)[1], X + (j + .5) * sx * k + 0, y + 100 + up * p * k, p * k, src=load(i, v)[0], anchor='origin')
        if c: s.line(X - 28, y, X - 28, y + 100 + (up + dn) * p * k)
    y += 100 + (up + dn) * p * k + 40; s.line(130, y - 20, s.W - 130, y - 20)
s.t(130, y, 'Silhouettes, front and side', c=INK); x = 130; w = (s.W - 260) / len(L); q = min(520, w / 2 / .235); top = max(met(i, v)['oy'] / met(i, v)['ppm'] for i, _, _ in L for v in ('front', 'side')); bot = max((met(i, v)['h'] - met(i, v)['oy']) / met(i, v)['ppm'] for i, _, _ in L for v in ('front', 'side'))
for i, n, _ in L:
    for j, v in enumerate(('front', 'side')): s.put(load(i, v)[1], x + (j + .5) * w / 2.05, y + 50 + top * q, q, True, src=load(i, v)[0])
    x += w
y += 60 + (top + bot) * q + 20; s.line(130, y, s.W - 130, y); y += 20
s.t(130, y, 'Head at game size, 48 px, and enlarged twice', c=INK); x = 130
for i, n, _ in L: x += s.small(load(i, 'three')[1], x, y + 50, 48, '#6f7a52', src=load(i, 'three')[0]) + 6
x = 130
for i, n, _ in L: x += s.small(load(i, 'three')[1], x, y + 130, 48, '#b9a88a', 2, src=load(i, 'three')[0]) + 6
X = 3300; s.t(X, y, 'Hair colors shown', c=INK); ns = {}; exec('R=dict()\n' + 'R.update({' + src[src.index("RAMPS.update({") + 14:src.index("})\nsm =")] + '})', ns); xx = X
for a, b in (('Brown', 'hair_brown'), ('Auburn', 'hair_auburn'), ('Dark', 'hair_dark'), ('Blond', 'hair_blond'), ('Gray', 'hair_grey'), ('Black', 'hair_black')):
    for h, c in enumerate(ns['R'][b]): s.d.rectangle((xx, y + 54 + h * 34, xx + 120, y + 88 + h * 34), fill=c)
    s.t(xx, y + 200, a, z=26, c=INK); xx += 150
N = ['Large tapered locks over one close scalp cap. No loose strands, no transparency.', 'Locks sink into the cap at the root.', 'Origin at the head socket. Same styles can be refitted to the other head.'] if kind != 'facial' else ['Jaw part and upper-lip part stay separate, so the jaw can move.', 'Moustaches follow the lip; full beards wrap under the jaw.', 'Shown without hair. Sideburns are still to be joined to each hairstyle.']
X = 4330; s.t(X, y, 'Construction', c=INK)
for i, l in enumerate(N): s.t(X, y + 54 + i * 42, l, z=27)
s.im = s.im.crop((0, 0, s.W, int(y + 320))); s.save(f'{base}/sheets/{kind}_hair.png')
