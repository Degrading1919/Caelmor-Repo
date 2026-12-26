"""Step 5b (plain Python): what each runtime size and the extra maps are worth, as pictures and numbers.

py sizes.py <work folder> <asset id> <title> <out folder>. Compares approach B at 2048, 1024, 512 and 256 px, and with normal and roughness maps.
Error is the mean absolute difference from the 2048 px render over the item's own pixels, on a 0-255 scale.
"""
import sys, os, json
import numpy as np
W, id, title, out = sys.argv[1:5]; sys.argv = [sys.argv[0], f'{W}/r', W, id, title, out]
import study as st
from PIL import Image
G = lambda d, v, w: Image.open(f'{W}/{d}/{id}_{v}_{w}_lit.png').convert('RGBA')
SET = [('2048', 'r', 'B'), ('1024', 'r1024', 'B'), ('512', 'r512', 'B'), ('256', 'r256', 'B'), ('2048 + normal, roughness', 'rN', 'N')]
def err(a, b): x, y = (np.asarray(q, float) for q in (a, b)); m = y[..., 3] > 250; return round(float(np.abs(x[m][:, :3] - y[m][:, :3]).mean()), 2)
box = (0, .02, 1, .36) if st.tall else (.0, .25, .75, .75); play = lambda q: st.crop(q, (.18, .18, .82, .82)); big = lambda q: q.resize((q.width * 3, q.height * 3), Image.NEAREST)
def on(q, bg): b = Image.new('RGBA', q.size, bg); b.alpha_composite(q); return b
st.sheet('sizes', 'Approach B, lit, at each texture size, then with the two extra maps.', [('Close', 470, [(n, st.crop(G(d, v, 'three'), box)) for n, d, v in SET]), ('Game camera\nenlarged 3x', 420, [(n, big(play(on(G(d, v, 'play'), st.GRASS)))) for n, d, v in SET])], 560)
R = {n: dict(close=err(G(d, v, 'three'), G('r', 'B', 'three')), play=err(G(d, v, 'play'), G('r', 'B', 'play'))) for n, d, v in SET[1:]}
for s in (2048, 1024, 512, 256): R.setdefault(str(s), {})['png_kb'] = round(os.path.getsize(f'{W}/{id}_B{"" if s == 2048 else f"_{s}"}.png') / 1024)
json.dump(R, open(f'{W}/{id}_sizes.json', 'w'), indent=1); print(id, json.dumps(R))
