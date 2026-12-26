"""Bow, staff, shield and crossbow sheets: py make_ranged.py <kind> <render dir> [rev]"""
import sys, os, textwrap
from sheets import *
kind, src = sys.argv[1:3]; rev = int(sys.argv[3]) if len(sys.argv) > 3 else 1; base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = [('timber', 'Common timber', '#8a6440 #6b4b2e #3f2b1a #b99a6b', 'Plain, thick stick', 'Notched ends, twine', 'Carved knob, no focus'),
     ('goatwillow', 'Goatwillow', '#cdb282 #a58a5c #6a5434 #6e5a44', 'Whippy limbs with knots', 'Bark left on, hide strip', 'Burl with one stub, no focus'),
     ('riverash', 'Riverash', '#b3874f #8d6536 #55391b #e4d8bb', 'Even, flat limbs', 'Horn caps, two scribed rings', 'Swept horn cap, no focus'),
     ('stillwillow', 'Stillwillow', '#83957c #5f7462 #34463c #5fb0a0', 'Double curve, longer lower tip', 'Curled tips, Riverglass beads', 'Riverglass drop in one curl'),
     ('stormwood', 'Stormwood', '#a3abb0 #757f88 #353d47 #e6dcc2', 'Swept back, spiral ridge', 'Split tips, cream wool', 'New horn disc in a split fork'),
     ('bogoak', 'Bog oak', '#2f2723 #46392f #14100e #b85c34', 'Thick limbs in three steps', 'Blunt tips, rust bands', 'Mudstone token in a stepped head'),
     ('ventpine', 'Ventpine', '#84351f #5c2416 #28100b #e0641e', 'One clear elbow in each limb', 'Charred points, heartwood line', 'Ember Shard in a six-sided collar'),
     ('glasswood', 'Glasswood', '#e58a24 #4a2d1c #6b3110 #ffd9a0', 'One wood limb, one glass limb', 'Broken glass tips, black wire', 'Emberglass fused off center'),
     ('firstwood', 'Firstwood', '#ece3cb #c9b98f #857450 #a9bf7a', 'One unbroken arc', 'Living leaves, no wrap', 'Dawnmetal line inlaid in the curl')]
SH = {'copper': 'Round and dished with a rolled rim', 'iron': 'Square planks under riveted bands', 'steel': 'Tall and even with a center ridge', 'cinderbrand': 'Narrow with inward hooks and one brand', 'stillsilver': 'Lopsided teardrop with one ripple', 'skirl': 'Tall swept fin with two slots', 'mirewrought': 'Broad base, three terraces, stone center', 'ashsteel': 'Leaning six-sided plates, one seam', 'hollowglass': 'Broken black frame, one large pane', 'deepwrought': 'Square slab of locked blocks', 'dawnmetal': 'One smooth oval with a single line'}
CB = {'copper': 'Prod lashed on, hammered butt patch', 'iron': 'Riveted bracket, square stock cap', 'steel': 'Slim side plates, chevron cap', 'cinderbrand': 'Prod tips hook back, shackle collar', 'stillsilver': 'One flowing prod, curled stock end', 'skirl': 'Long thin prod, slotted stock', 'mirewrought': 'Short, thick, stepped prod and cap', 'ashsteel': 'Prod angles forward, six-sided cap', 'hollowglass': 'One glass limb, one black limb', 'deepwrought': 'Squared, stepped prod and locked stock', 'dawnmetal': 'One arc forms the prod, plain stock'}
if kind in ('bow', 'staff'): items = [(k, n, c.split(), [a, b] if kind == 'bow' else [a, f]) for k, n, c, a, b, f in W]
else: items = [(k, FAM[k][0], [K['METALS'][k][i] for i in (2, 1, 0, 4)] if k != 'hollowglass' else ['#8e1c29', '#2c2628', '#0b090a', '#ee5a4e'], [(SH if kind == 'shield' else CB)[k]]) for k in FAM]
if kind == 'staff': items = [(k, n, c, [x[1]]) for k, n, c, x in items]
T = dict(bow=('Bow Family', 'Nine woods, one length and grip', 'Bows stay the same frame; limbs, tips and wrap change'), staff=('Staff Family', 'Nine woods, seven traditions', 'Plain main grip; the focus sits in the top fifth'), shield=('Shield Family', 'Eleven metals', 'Outline, rim and center change; hand grip and strap stay'), crossbow=('Crossbow Family', 'Eleven metals', 'Same stock and grip points; prod, collar and cap change'))[kind]
V = dict(bow=[('side', 'Side view'), ('bow3', 'Three-quarter view from the front')], staff=[('side', 'Side view'), ('three', 'Three-quarter view')], shield=[('side', 'Front'), ('three', 'Three-quarter view'), ('rear', 'Back: hand grip and forearm strap')], crossbow=[('side', 'Side view'), ('top', 'Top view'), ('three', 'Three-quarter view')])[kind]
meta = json.load(open(f'{src}/meta.json')); n = len(items); WW = 5760; col = (WW - 260 - 760) / n; x0 = WW - 130 - col * n
G = {k: {v: meta[f'{k}_{kind}_{v}'] for v, _ in V} for k, *_ in items}; wmax = max(g['w'] / g['ppm'] for d in G.values() for g in d.values()); ppm = min((col - 46) / wmax, 1500 if kind == 'staff' else 1280, 820 if kind in ('bow', 'staff') else 9999)
SV = 'top' if kind == 'crossbow' else 'side'   # view that carries the outline
def ext(v): return max(G[k][v]['oy'] / G[k][v]['ppm'] for k in G), max((G[k][v]['h'] - G[k][v]['oy']) / G[k][v]['ppm'] for k in G)
def extr(v):
    a, b = ext(v); return (b, a) if v == 'top' else (a, b)
sp = .62; H = 430 + sum(sum(extr(v)) * ppm + 90 for v, _ in V) + sum(extr(SV)) * ppm * sp + 90 + 520
s = Sheet(WW, int(H), *T, rev, src); y = 330
for i, (k, name, c, x) in enumerate(items):
    s.t(x0 + col * (i + .5), 306, name, 'ma', 36, INK, SER)
y = 372
def place(nm, v, cx, gy, p, black=False):
    im, m = s.load(f'{nm}_{v}'); q = p / m['ppm']; im = im.resize((round(im.width * q), round(im.height * q)), Image.LANCZOS); oy = m['oy']
    if v == 'top': im = im.rotate(180); oy = m['h'] - m['oy']
    if black: t = Image.new('RGBA', im.size, (0, 0, 0, 0)); t.paste((14, 16, 20, 255), (0, 0), im.split()[3]); im = t
    s.im.paste(im, (round(cx - im.width / 2), round(gy - oy * q)), im)
for r, (v, lab) in enumerate(V):
    u, d = extr(v); gy = y + 40 + u * ppm
    if kind in ('bow', 'staff'): s.d.rectangle((x0, gy - .09 * ppm, WW - 130, gy + .09 * ppm), fill=BAND); s.t(x0 + 8, gy - .09 * ppm + 4, 'Main grip', z=24)
    if r == 0:   # both bodies at the same scale, feet on one line
        fy = max(gy + d * ppm, y + 130 + 1.705 * ppm)
        for g, h, fx, cc in (('male', 1.705, 130, '#d3d7dd'),):
            q = Image.open(os.path.join(base, 'tools', f'figure_{g}.png')).convert('L'); hh = round(h * ppm); q = q.resize((round(q.width * hh / q.height), hh), Image.LANCZOS); s.im.paste(Image.new('RGB', q.size, cc), (round(fx), round(fy - hh)), q)
        s.t(130, y + 80, 'Figure: male, 1.705 m', z=24)
    for j, l in enumerate(textwrap.wrap(lab, 24)): s.t(130, y + 40 + j * 38, l, c=INK)
    for i, (k, *_) in enumerate(items): place(f'{k}_{kind}', v, x0 + col * (i + .5), gy, ppm)
    y += sum(extr(v)) * ppm + 90
fl = 0
s.line(x0, y, WW - 130, y); s.t(130, y + 30, 'Silhouettes', c=INK); u, d = extr(SV); gy = y + 40 + u * ppm * sp
for i, (k, *_) in enumerate(items): place(f'{k}_{kind}', SV, x0 + col * (i + .5), gy, ppm * sp, True)
y += (u + d) * ppm * sp + 90; s.line(130, y, WW - 130, y); s.t(130, y + 24, 'Gameplay size', c=INK); s.t(130, y + 62, '64 px, enlarged three times', z=26); s.t(130, y + 290, 'Palette', c=INK); s.t(130, y + 400, 'Identity', c=INK)
sv = 'side' if kind != 'crossbow' else 'three'
for i, (k, name, c, x) in enumerate(items):
    X = x0 + col * i + 14; im, _ = s.load(f'{k}_{kind}_{sv}'); im = im.crop(im.getbbox()); z = 64 / max(im.size); im = im.resize((max(1, round(im.width * z)), max(1, round(im.height * z))), Image.LANCZOS); xx = X
    for bg in ('#ffffff', '#6f7a52'):
        t = Image.new('RGB', (min(76, im.width + 12), 72), bg); t.paste(im, ((t.width - im.width) // 2, (72 - im.height) // 2), im); t = t.resize((t.width * 3, 216), Image.NEAREST)
        if xx + t.width < X + col + 4: s.im.paste(t, (round(xx), round(y + 26))); xx += t.width + 12
    for j, h in enumerate(c): cw = (col - 40) / 4; s.d.rounded_rectangle((X + j * cw, y + 290, X + j * cw + cw - 10, y + 360), 8, fill=h, outline=RULE, width=2)
    yy = y + 396
    for l in x:
        for q in textwrap.wrap(l, int((col - 24) / 13.6)): s.t(X, yy, q, z=28); yy += 38
s.save(f'{base}/sheets/{dict(bow="bows", staff="staves", shield="shields", crossbow="crossbows")[kind]}.png')
