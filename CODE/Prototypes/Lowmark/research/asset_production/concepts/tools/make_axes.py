import sys, os
from sheets import *
src, base = sys.argv[1], os.path.dirname(os.path.dirname(os.path.abspath(__file__))); F = list(FAM)
s = Sheet(5760, 3420, 'Eleven Battleaxes', 'Full metal progression, in band order', 'Every axe 1.10 m, one scale, grips on one line', 3, src)
step = (s.W - 260) / 11; k = 1010; gy = 1420
s.d.rectangle((130, gy - .24 * k, s.W - 130, gy + .135 * k), fill=BAND); s.t(140, gy + .135 * k + 8, 'Grip', z=26)
for i, f in enumerate(F):
    x = 130 + step * (i + .5); a, _ = s.load(f'{f}_battleaxe_side'); m = json.load(open(f'{src}/meta.json'))[f'{f}_battleaxe_side']; q = k / m['ppm'] * .95
    s.t(x, 330, FAM[f][0], 'ma', 44, INK, SER); s.t(x, 388, FAM[f][1].replace(' band', '').replace(' tradition', ''), 'ma', 26)
    s.put(f'{f}_battleaxe_side', x + (m['ox'] - m['w'] / 2) * k / m['ppm'], gy, k)
    b = json.load(open(f'{src}/meta.json'))[f'{f}_battleaxe_three']; s.put(f'{f}_battleaxe_three', x + (b['ox'] - b['w'] / 2) * 560 / b['ppm'], 2350, 560)
    s.put(f'{f}_battleaxe_side', x + (m['ox'] - m['w'] / 2) * 400 / m['ppm'], 2935, 400, True)
    w = [s.load(f'{f}_battleaxe_side')[0]]; W = round(m['w'] * 64 / m['h']) + 16
    s.small(f'{f}_battleaxe_side', x - W - 6, 3140, 64); s.small(f'{f}_battleaxe_side', x + 6, 3140, 64, '#6f7a52')
    cs = [K['METALS'][f][3], K['METALS'][f][2], K['METALS'][f][1], K['METALS'][f][0], K['METALS'][f][4]]
    if f == 'hollowglass': cs = ['#ee5a4e', '#8e1c29', '#2c2628', '#0b090a', '#5c101c']
    if f == 'cinderbrand': cs[1:3] = ['#25232a', '#3b3842']
    for j, c in enumerate(cs): s.d.rectangle((x - 200 + j * 80, 3262, x - 200 + j * 80 + 72, 3302), fill=c, outline=RULE)
    s.t(x, 3316, cs[1], 'ma', 24, f=MONO)
for y, t in ((1780, 'Three-quarter view'), (2540, 'Silhouettes, one scale'), (3084, 'Gameplay size, 64 px')): s.line(130, y - 10, s.W - 130, y - 10); s.t(130, y, t, c=INK)
s.save(f'{base}/sheets/battleaxes.png'); silhouettes(src, [f'{f}_battleaxe' for f in F], f'{base}/silhouettes')
