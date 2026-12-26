"""Worn set sheet: py make_armour.py <render dir> <family> [rev]"""
import sys, os
from sheets import *
import textwrap
src, f = sys.argv[1:3]; rev = int(sys.argv[3]) if len(sys.argv) > 3 else 1; base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = [('helmet', 'Helmet'), ('torso', 'Body armor'), ('gloves', 'Gauntlets'), ('legs', 'Leg armor'), ('boots', 'Boots')]
NOTE = {'iron': [('Helmet', 'Flat crown, two crossed straps, brow band, nose bar, open face with square cheeks.'), ('Body armor', 'Boxy breast and back, one riveted front plate with a mended patch, two waist bands, box shoulders.'), ('Gauntlets', 'Square flared cuff, one strap, one flat plate on the back of the hand. Fingers stay plain leather.'), ('Leg armor', 'Hip band with a front and back tab, square hip and thigh plates, box knees on straps.'), ('Boots', 'Flat shin plate, overlapped foot plate, square toe cap, thick sole.')],
 'copper': [('Helmet', 'Round cap, rolled brim and small knob over a leather flap held by two studs.'), ('Body armor', 'One dished chest disc strapped over a leather jerkin. Round shoulder cups are separate and overlap the sleeve.'), ('Gauntlets', 'Curved cuff with a rolled rim, cord ties, one small disc on the hand.'), ('Leg armor', 'Leather skirt with a disc on each hip, cord ties, deep round knee cups.'), ('Boots', 'Plain leather, folded top, cord ties, one copper toe cup.')],
 'steel': [('Helmet', 'Fitted skull with a center ridge, hinged visor and one straight eye slit.'), ('Body armor', 'Tapered breastplate, three even waist bands. A shoulder cap and two lames, each separate and overlapping.'), ('Gauntlets', 'Three neat bands at the cuff, two pointed plates on the hand.'), ('Leg armor', 'Two overlapping hip plates per side, one pointed front plate, slim ridged thighs and knees.'), ('Boots', 'Ridged shin, plain calf plate, three foot bands and a tapered toe.')],
 'skirl': [('Helmet', 'Tall crest sweeping back in two points, cheek plates pierced by paired slots, open face.'), ('Body armor', 'Slim breastplate with fins rising to the shoulders, laced in wool. Three narrow fins sweep off each separate cap.'), ('Gauntlets', 'Long cuff with one tapering fin and wool ties.'), ('Leg armor', 'Split hip plates: three pointed blades a side with gaps between. Long pointed knees with a rear fin.'), ('Boots', 'Narrow shin plate, one thin swept fin, pointed toe.')]}
CLOTH = {'iron': [('Strap leather', '#5f3f29'), ('Dark leather', '#43301f'), ('Woad shirt', '#48627a')], 'copper': [('Tan leather', '#855c3a'), ('Rawhide', '#d9bf8c'), ('Wool shirt', '#b0a07c')], 'steel': [('Navy cloth', '#33415a'), ('Navy leather', '#34425a'), ('Brass', '#b08a45')], 'skirl': [('Wool lacing', '#e6dcc2'), ('Wool shirt', '#b0a07c'), ('Slate cloth', '#434d5a')]}
s = Sheet(5760, 4000, f'{FAM[f][0]} Armor Set', FAM[f][1], 'One design on both bodies; only the fit changes', rev, src); meta = json.load(open(f'{src}/meta.json'))
V = [('male', 'wfront', 'Front'), ('male', 'wthree', 'Three-quarter'), ('male', 'wback', 'Back'), ('male', 'wgame', 'Game camera, 32°'), ('female', 'wfront', 'Front'), ('female', 'wthree', 'Three-quarter'), ('female', 'wback', 'Back'), ('female', 'wgame', 'Game camera, 32°')]
W = [meta[f'{f}_set_{g}_{v}'] for g, v, _ in V]; k = min(900, (s.W - 260 - 30 * 7) / sum(m['w'] / m['ppm'] for m in W)); gap = (s.W - 260 - sum(m['w'] / m['ppm'] for m in W) * k) / 7
top = 470; x = 130; hh = max(m['h'] / m['ppm'] for m in W) * k
s.t(130, 306, 'Male, 1.705 m', c=INK, z=36, f=SER); mid = None
for (g, v, n), m in zip(V, W):
    w = m['w'] / m['ppm'] * k; h = m['h'] / m['ppm'] * k
    if g == 'female' and mid is None: mid = x; s.t(x, 306, 'Female, 1.663 m', c=INK, z=36, f=SER)
    s.t(x + w / 2, 372, n, 'ma', 28); s.put(f'{f}_set_{g}_{v}', x + m['ox'] * k / m['ppm'], top + hh - h + m['oy'] * k / m['ppm'], k); x += w + gap
y = top + hh + 60; s.line(130, y, s.W - 130, y); s.t(130, y + 18, 'Separate pieces, male fit, one scale', c=INK)
Q = [meta[f'{f}_{p}_male_{v}'] for p, _ in P for v in ('wfront', 'wthree')]; pk = min(900, 1080 / max(m['h'] / m['ppm'] for m in Q), (s.W - 260 - 60 * 9) / sum(m['w'] / m['ppm'] for m in Q)); g2 = (s.W - 260 - sum(m['w'] / m['ppm'] for m in Q) * pk) / 9; ph = max(m['h'] / m['ppm'] for m in Q) * pk; x = 130
for i, (p, n) in enumerate(P):
    x0 = x
    for v in ('wfront', 'wthree'):
        m = meta[f'{f}_{p}_male_{v}']; w, h = m['w'] / m['ppm'] * pk, m['h'] / m['ppm'] * pk; s.put(f'{f}_{p}_male_{v}', x + m['ox'] * pk / m['ppm'], y + 150 + (ph - h) / 2 + m['oy'] * pk / m['ppm'], pk); x += w + g2
    s.t((x0 + x - g2) / 2, y + 66, n, 'ma', 36, INK, SER)
y = y + 150 + ph + 50; s.line(130, y, s.W - 130, y); y += 18
s.t(130, y, 'Silhouettes', c=INK); X = 130
for g in ('male', 'female'):
    for v in ('wfront', 'wgame'): m = meta[f'{f}_set_{g}_{v}']; q = 560 / (m['h'] / m['ppm']); s.put(f'{f}_set_{g}_{v}', X + m['ox'] * q / m['ppm'], y + 60 + m['oy'] * q / m['ppm'], q, True); X += m['w'] * q / m['ppm'] + 40
X += 60; s.t(X, y, 'Gameplay size: 96 px', c=INK); xx = X
for g in ('male', 'female'):
    for bg in ('#ffffff', '#6f7a52', '#b9a88a'): xx += s.small(f'{f}_set_{g}_wgame', xx, y + 60, 96, bg) + 16
xx = X
for g in ('male', 'female'):
    for bg in ('#6f7a52', '#b9a88a'): xx += s.small(f'{f}_set_{g}_wgame', xx, y + 200, 96, bg, 2) + 16
X = 2720; s.t(X, y, 'Palette', c=INK); s.swatches(f, X, y + 54, CLOTH[f], 196, 84); s.t(X, y + 240, 'Shape kit', c=INK); s.shapes(f, X - 10, y + 280, 190, 246)
X = 4480; s.t(X, y, 'Construction', c=INK); yy = y + 54
for a, b in NOTE[f]:
    s.d.text((X, yy), a, font=ft(B, 27), fill=INK)
    for l in textwrap.wrap(b, 66): yy += 36; s.t(X, yy, l, z=27)
    yy += 48
print('used', y + 620, 'of', s.H); s.im = s.im.crop((0, 0, s.W, int(min(s.H, y + 690)))); s.save(f'{base}/sheets/{f}_armor.png')
