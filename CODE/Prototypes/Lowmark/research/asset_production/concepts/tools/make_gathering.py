"""Everyday gathering tools sheet: py make_gathering.py <render dir> [rev]"""
import sys, os, textwrap
from sheets import *
src = sys.argv[1]; rev = int(sys.argv[2]) if len(sys.argv) > 2 else 1; base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
I = [('knife', 'Hunting knife', 'Hunting', 'Single ground edge, riveted collar, leather grip'), ('sickle', 'Sickle', 'Foraging', 'One curved blade with a pale ground edge, cord grip'), ('hammer', 'Sounding hammer', 'Mining', 'Square face and flat rear pick, wedged on the haft'), ('prybar', 'Pry bar', 'Scavenging', 'One square bar, curled claw, chisel foot'), ('net', 'Hand net', 'Angling', 'Bent willow hoop tied to a plain handle, deep bag'), ('rod', 'Fishing rod', 'Angling', 'Slim Riverash pole, line spool, iron eyes, rust-red float')]
meta = json.load(open(f'{src}/meta.json')); s = Sheet(5760, 3560, 'Gathering Tools', 'Ordinary band', 'Everyday versions; hatchets and pickaxes are on the metal family sheets', rev, src)
wd = [.34, .46, .42, .42, .62, .62]; T = sum(wd); x = 130; W = s.W - 260
for (k, n, sk, note), w in zip(I, wd):
    cw = W * w / T; cx = x + cw / 2; s.t(cx, 312, n, 'ma', 38, INK, SER); m = meta[f'{k}_gather_side']; L = m['size'][2]; s.t(cx, 362, f'{sk}, {L:.2f} m', 'ma', 28)
    for v, y0, hh in (('side', 430, 1180), ('three', 1690, 760)):
        m = meta[f'{k}_gather_{v}']; h = m['h'] / m['ppm']; q = min(hh / h, (cw - 50) / (m['w'] / m['ppm'])); im, _ = s.load(f'{k}_gather_{v}'); im = im.resize((round(im.width * q / m['ppm']), round(im.height * q / m['ppm'])), Image.LANCZOS); s.im.paste(im, (round(cx - im.width / 2), round(y0 + (hh - im.height) / 2)), im)
    s.t(cx, 2490, note.split(',')[0] if 0 else '', 'ma')
    for j, l in enumerate(textwrap.wrap(note, int(cw / 15))): s.t(cx, 2480 + j * 36, l, 'ma', 27)
    x += cw
s.t(130, 430, 'Side view', c=INK); s.t(130, 1690, 'Three-quarter view', c=INK); y = 2630; s.line(130, y, s.W - 130, y); s.t(130, y + 18, 'One scale beside the 1.705 m male', c=INK); s.t(2700, y + 18, 'Silhouettes', c=INK); s.t(4560, y + 18, 'Gameplay size: 48 px, enlarged three times', c=INK)
f = Image.open(FIG).convert('L'); fh = 760; f = f.resize((round(f.width * fh / f.height), fh), Image.LANCZOS); s.im.paste(Image.new('RGB', f.size, '#d3d7dd'), (130, y + 90), f); k_ = fh / 1.705; x = 130 + f.width + 60; X = 2700; xs = 4560; ys = y + 80
for i, (k, *_ ) in enumerate(I):
    m = meta[f'{k}_gather_side']; w = m['w'] / m['ppm']; h = m['h'] / m['ppm']; a, b, c_, d = s.put(f'{k}_gather_side', x + m['ox'] / m['ppm'] * k_, y + 90 + fh - (h - m['oy'] / m['ppm']) * k_, k_); x += w * k_ + 110
    q = min(600 / h, 270 / w); s.put(f'{k}_gather_side', X + m['ox'] / m['ppm'] * q, y + 110 + m['oy'] / m['ppm'] * q, q, True); X += w * q + 60
    if i == 3: xs, ys = 4560, y + 300
    xs += s.small(f'{k}_gather_side', xs, ys, 48, '#6f7a52' if i % 2 else '#b9a88a', 3) + 24
yy = y + 540; s.t(4560, yy, 'Palette', c=INK); xx = 4560
for n, c in (('Iron', '#55524e'), ('Ground edge', '#a09b94'), ('Timber', '#956a42'), ('Riverash', '#b3874f'), ('Leather', '#70482f'), ('Cord', '#d9bf8c')): s.d.rounded_rectangle((xx, yy + 50, xx + 150, yy + 120), 8, fill=c); s.t(xx, yy + 128, n, z=24, c=INK); xx += 176
s.save(f'{base}/sheets/gathering_tools.png')
