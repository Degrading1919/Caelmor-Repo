"""Weapon family sheet: py make_family.py <side render dir> <large three-quarter render dir> <family> [rev]"""
import sys, os
from sheets import *
CATS = [('hatchet', 'Hatchet', .60), ('dagger', 'Dagger', .45), ('sword', 'Sword', .95), ('curved_sword', 'Curved sword', .95), ('mace', 'Mace', .85), ('warhammer', 'Warhammer', 1.0), ('battleaxe', 'Battleaxe', 1.1), ('pickaxe', 'Pickaxe', .8), ('greatsword', 'Greatsword', 1.55), ('spear', 'Spear', 2.0), ('polearm', 'Polearm', 2.1)]
PAINTED = {'copper': 'Dimples and verdigris', 'iron': 'Rust patches', 'steel': 'Chevrons and guild stamp', 'cinderbrand': 'Edge light and brand color', 'stillsilver': 'Ripple lines', 'skirl': 'Flutes on the axe', 'mirewrought': 'Cut marks and rust lines', 'ashsteel': 'Charcoal and orange seam', 'hollowglass': 'Glass glints', 'deepwrought': 'Block joints and ground edge', 'dawnmetal': 'Inlaid light line'}
WOOD = {'timber': 'Common timber', 'riverash': 'Riverash', 'charwood': 'Charred timber', 'stillwillow': 'Stillwillow', 'stormwood': 'Stormwood', 'bogoak': 'Bog oak', 'ventpine': 'Ventpine', 'glasswood': 'Glasswood', 'deepwrought': 'Deepwrought', 'dawnmetal': 'Dawnmetal'}
WRAP = {'rawhide': 'Rawhide', 'brownleather': 'Brown leather', 'navyleather': 'Navy leather', 'bonehide': 'Bone hide', 'reed': 'Reed cord', 'wool': 'Wool cord', 'peathide': 'Peat hide', 'umberleather': 'Umber leather', 'charwire': 'Black wire', 'greyhide': 'Grey hide', 'ivory': 'Ivory'}
src, big, f = sys.argv[1:4]; rev = int(sys.argv[4]) if len(sys.argv) > 4 else 1; base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
meta = json.load(open(f'{src}/meta.json')); M = {c: meta[f'{f}_{c}_side'] for c, _, _ in CATS}
s = Sheet(5760, 4090, f'{FAM[f][0]} Weapon Family', FAM[f][1], 'Eleven weapons, one scale, main grips on one line', rev, src)
wm = {c: m['w'] / m['ppm'] for c, m in M.items()}; gap = 74; figw = 1.24
ppm = min((s.W - 260 - gap * 12) / (sum(wm.values()) + figw), 2130 / (max(m['oy'] / m['ppm'] for m in M.values()) + max((m['h'] - m['oy']) / m['ppm'] for m in M.values())))
free = s.W - 260 - (sum(wm.values()) + figw) * ppm; gap = free / 11.5; up = max(m['oy'] / m['ppm'] for m in M.values()); gy = 450 + up * ppm; bot = gy + max((m['h'] - m['oy']) / m['ppm'] for m in M.values()) * ppm
for a, b in ((.09, -.09), (.44, .26), (-.10, -.226)): s.d.rectangle((130 + figw * ppm + 30, gy - a * ppm, s.W - 130, gy - b * ppm), fill=BAND)
s.t(130 + figw * ppm + 40, gy - .09 * ppm + 6, 'Main grip', z=24); s.t(130 + figw * ppm + 40, gy - .44 * ppm + 6, 'Upper grip, pole', z=24); s.t(130 + figw * ppm + 40, gy + .10 * ppm + 6, 'Lower grip', z=24)
# scale figures, feet on one line
for g, H, x, c in (('male', 1.705, 130, '#d3d7dd'), ('female', 1.663, 130 + .45 * ppm, '#bcc2cb')):
    q = Image.open(os.path.join(base, 'tools', f'figure_{g}.png')).convert('L'); h = round(H * ppm); q = q.resize((round(q.width * h / q.height), h), Image.LANCZOS)
    k = 1; s.im.paste(Image.new('RGB', q.size, c), (round(x), round(bot - h)), q)
s.t(130, bot + 14, 'Male 1.705 m, female 1.663 m', z=26)
x = 130 + figw * ppm + gap * .8; sil = bot + 90; pk = 300
s.line(130, sil - 14, s.W - 130, sil - 14); s.t(130, sil, 'Silhouettes', c=INK)
sup = up * pk
for c, n, L in CATS:
    m = M[c]; w = wm[c] * ppm; cx = x + w / 2; s.t(cx, 322, n, 'ma', 34, INK, SER); s.t(cx, 368, f'{L:.2f} m', 'ma', 26)
    s.put(f'{f}_{c}_side', x + m['ox'] * ppm / m['ppm'], gy, ppm); s.put(f'{f}_{c}_side', cx - (m['w'] / 2 - m['ox']) * pk / m['ppm'], sil + 20 + sup, pk, True); x += w + gap
y = sil + 20 + (up + .92) * pk + 40; s.line(130, y - 18, s.W - 130, y - 18)
# details from the large three-quarter renders
s.t(130, y, 'Details: head and joint, blade and guard, grip wrap', c=INK); X = 130
for n, (cx, cz, r) in (('battleaxe', (0, .64, .22)), ('sword', (0, .10, .15)), ('battleaxe', (0, .02, .13))):
    im, m = s.load(f'{f}_{n}_three', big); p = m['ppm']; ox, oy = m['ox'], m['oy'] - cz * .947 * p; box = (round(ox - r * p - (.05 * p if cz > .5 else 0)), round(oy - r * p), round(ox + r * p - (.05 * p if cz > .5 else 0)), round(oy + r * p))
    q = im.crop(box).resize((560, 560), Image.LANCZOS); t = Image.new('RGB', q.size, '#f5f6f7'); t.paste(q, (0, 0), q); s.im.paste(t, (X, round(y + 54))); X += 590
X = 1960; s.t(X, y, 'Gameplay size: 64 px, and enlarged three times', c=INK); xx = X
for n in ('battleaxe', 'sword'):
    for bg in ('#ffffff', '#6f7a52', '#b9a88a'): xx += s.small(f'{f}_{n}_side', xx, y + 60, 64, bg) + 24
xx = X
for n in ('battleaxe', 'sword'):
    for bg in ('#ffffff', '#6f7a52'): xx += s.small(f'{f}_{n}_side', xx, y + 190, 64, bg, 3) + 24
X = 2960; s.t(X, y, 'Palette', c=INK); g, w = K['METALS'][f][5:7]; ex = [(WRAP[g], K['RAMPS'][g][2])]
if w in K['RAMPS']: ex.append((WOOD[w], K['RAMPS'][w][2]))
s.swatches(f, X, y + 54, ex, 212, 84); s.t(X, y + 240, 'Shape kit', c=INK); s.shapes(f, X - 10, y + 280, 190, 246)
X = 4700; s.t(X, y, 'Construction', c=INK)
import textwrap
L = [FAM[f][2]] + textwrap.wrap(FAM[f][4], 52) + ['Painted, not modeled:'] + textwrap.wrap(PAINTED[f], 52) + ['Wrapped grips: 2.0 cm radius or less']
for i, l in enumerate(L): s.t(X, y + 54 + i * 44, l, z=30, c=INK if i == 0 else SOFT)
s.save(f'{base}/sheets/{f}_weapons.png')
