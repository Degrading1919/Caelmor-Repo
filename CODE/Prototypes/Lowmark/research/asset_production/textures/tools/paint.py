"""Step 3 (plain Python): paint one asset three ways from its geometry buffers.

py paint.py <work folder> <asset id> <A,B,C> [out folder]
A projects the concept, B paints procedurally, C layers both. Every variant is a finished base colour in the authored UVs.
B paints one height field per material (dents, rings, cord, flutes) and lets that height shade the tone, so all detail agrees with itself.
Light in the paint is symmetric (sky above, soft ground bounce), so nothing looks wrong when the item turns.
"""
import sys, os, json, time
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from brush import *
HERE = os.path.dirname(os.path.abspath(__file__)); LIB = json.load(open(HERE + '/../materials/library.json')); ASSETS = json.load(open(HERE + '/../materials/assets.json')); MARKS = json.load(open(HERE + '/../materials/marks.json')) if os.path.exists(HERE + '/../materials/marks.json') else {}
MM = .001


class Asset:
    def __init__(s, W, id):
        z = np.load(f'{W}/{id}.npz'); s.id = id; s.info = json.loads(str(z['info'])); s.shape = z['tri'].shape; s.S = max(s.shape); s.mask = z['tri'] >= 0; s.cfg = {**auto(id), **({'marks': MARKS[id]} if id in MARKS else {}), **ASSETS.get(id, {})}
        s.P2, s.N2, s.C2 = z['P'], z['N'], z['C'].astype(int); m = s.mask; s.P, s.N, s.G, s.C, s.Z = z['P'][m], z['N'][m], z['G'][m], s.C2[m], z['Z'][m]; s.aos, s.aol = z['ao_s'][m].clip(0, 1), z['ao_l'][m].clip(0, 1); s.worn = 'ao_x' in z.files; s.aox = z['ao_x'][m].clip(0, 1) if s.worn else np.ones(int(m.sum()), F); q = np.zeros(s.shape, F); q[m] = (s.aos <= .004) & (s.aol <= .004); w = 9; c = np.pad(np.pad(q, w // 2).cumsum(0).cumsum(1), ((1, 0), (1, 0))); d = np.pad(np.pad(m.astype(F), w // 2).cumsum(0).cumsum(1), ((1, 0), (1, 0))); box = lambda c: c[w:, w:] - c[:-w, w:] - c[w:, :-w] + c[:-w, :-w]; k = (box(c) > .8 * box(d))[m]      # pressed flat against another surface: not a shadow
        s.aos[k] = s.aol[k] = .75; s.aox[k] = 1; s.E = z['edges']; s.n = len(s.P); s.seed = s.cfg.get('seed', 1)
        s.parts = {p['id']: dict(p, lo=np.array(p['lo']), hi=np.array(p['hi'])) for p in s.info['parts']}; s.lo = np.min([p['lo'] for p in s.parts.values()], 0); s.hi = np.max([p['hi'] for p in s.parts.values()], 0)
        for p in s.parts.values(): d = p['hi'] - p['lo']; p['size'] = d; p['mid'] = (p['hi'] + p['lo']) / 2; p['rivet'] = p['zone'] == 0 and p['n'] <= 6 and d.max() < .04; s.rivet_frame(p) if p['rivet'] else None
        for c, p in s.parts.items():
            p['spine'] = None; m = s.mat(c); k = s.C == c; ax = int(np.argmax(p['size'])); o = [j for j in range(3) if j != ax]
            if not m or LIB[m]['kind'] != 'wood' or k.sum() < 400 or p['size'][ax] < 2.5 * p['size'][o].max(): continue
            t = (s.P[k][:, ax] - p['mid'][ax]) / p['size'][ax]; q = [np.polyfit(t, s.P[k][:, j], 4) for j in o]; e = [np.ptp(s.P[k][:, j] - np.polyval(w, t)) for j, w in zip(o, q)]
            if max(e) < .62 * p['size'][o].max(): p['spine'] = q; p['size'] = p['size'].copy(); p['size'][o] = e; s.tubes = getattr(s, 'tubes', []) + [c]
        s.R = s.N.copy(); tw = [p for c, p in s.parts.items() if s.mat(c) and LIB[s.mat(c)].get('twist')]; s.haft = max(tw, key=lambda p: p['size'][2]) if tw else None      # a haft built from several pieces is one length of wood
        for p in s.parts.values():
            z = p['size']; k = s.C == p['id']
            if s.mat(p['id']) and LIB[s.mat(p['id'])]['kind'] in ('wood', 'cord', 'leather') and z[2] > 5 * max(z[0], z[1]) and max(z[0], z[1]) < 2 * min(z[0], z[1]):
                q = s.P[k] - p['mid']
                if p['spine']: q[:, 0] = s.P[k][:, 0] - np.polyval(p['spine'][0], q[:, 2] / z[2]); q[:, 1] = s.P[k][:, 1] - np.polyval(p['spine'][1], q[:, 2] / z[2])
                q[:, 2] = 0; q /= np.linalg.norm(q, axis=1, keepdims=True).clip(1e-6); side = np.abs(s.G[k][:, 2]) < .8; n = np.where(side[:, None], q + np.array([0, 0, 1.]) * s.N[k][:, 2:3], s.N[k]); s.R[k] = n / np.linalg.norm(n, axis=1, keepdims=True)
        s.N2 = np.zeros_like(s.N2); s.N2[s.mask] = s.R; s.Nflat = s.N; s.N = s.R
        s.H = np.zeros(s.n, F); s.tone = np.zeros(s.n, F); s.lab = np.zeros((s.n, 3), F); s.rough = np.full(s.n, .7, F); s.metal = np.zeros(s.n, F)
        s.dx, s.sx, s.ux, s.tx = edge_distance(s.P, s.C, s.E, True); s.dc, s.sc, _, _ = edge_distance(s.P, s.C, s.E, False); s.corner, s.keen = corners(s.P, s.C, s.E)
    def rivet_frame(s, p):
        k = s.C == p['id']; q = s.G[k].mean(0); p['ax'] = q / np.linalg.norm(q); h = s.P[k] @ p['ax']; low = s.P[k][h < h.min() + .0012]; p['base'] = float(h.min()); p['c'] = low.mean(0); p['r'] = float(np.linalg.norm(s.P[k] - p['mid'] - ((s.P[k] - p['mid']) @ p['ax'])[:, None] * p['ax'], axis=1).max())
    def mat(s, c):
        p = s.parts[c]; z = str(p['zone']); q = s.cfg.get('parts', {}).get(str(c))
        c = s.cfg.get('pick', {}).get(z)
        if not q and c and z == '2' and 'browncloth' in c and p['size'][2] < .15 or 'hands' in s.id or 'feet' in s.id: q = 'brownleather' if z == '2' else None      # straps and belts
        if not q and c and len(c) > 1 and p.get('col'): w = oklab(to_srgb(np.array(p['col'], F))); far = lambda m: min(np.hypot(*(w[1:] - x[1:])) + .30 * abs(w[0] - x[0]) for x in (oklab(hexc(h)) for h in LIB[m]['ramp'][1:3])); q = min(c, key=far)
        return q or s.cfg['zones'].get(z)
    def img(s, a): o = np.zeros(s.shape + a.shape[1:], F); o[s.mask] = a; return o


def exposure(a, i, c, s, m):
    """Where a hand or a blow would rub the metal bright: corners, ground edges, the striking end, and a few chance stretches. 0..1"""
    p = a.parts[c]; t = np.stack([a.tx[i] * .33, a.tx[i] * 0 + c * 1.7, a.tx[i] * 0], 1); n = noise(t, s + 11) + .35 * noise(t * 4.1, s + 12); q = np.exp(-(a.corner[i] / .011) ** 2) * (.70 + .30 * step(-.5, .3, n)); keen = step(75, 105, a.keen[i]) * (.62 + .38 * step(-.55, .25, n)); hit = 0
    if a.cfg.get('strike'): lo, hi = a.cfg['strike']; x = a.P[i][:, 0] * 100; hit = step(hi, lo, x) * step(-.35, .30, n) * .85
    return np.clip(np.maximum.reduce([q, keen, hit * np.ones(len(i), F), m.get('stray', .40) * step(.22, .55, n)]), 0, 1)


FAMILY = {      # wood, grip, and the accent materials a part may turn out to be
    'copper': ('timber', 'rawhide', ['verdigris']), 'iron': ('timber', 'brownleather', ['brass']), 'steel': ('riverash', 'navyleather', ['enamel', 'brass']), 'cinderbrand': ('charwood', 'bonehide', ['brand']),
    'stillsilver': ('stillwillow', 'reed', ['riverglass']), 'skirl': ('stormwood', 'wool', ['horn']), 'mirewrought': ('bogoak', 'peathide', ['bogrust', 'mudstone']), 'ashsteel': ('ventpine', 'umberleather', ['ember']),
    'hollowglass': ('glasswood', 'charwire', ['glass']), 'deepwrought': ('charwood', 'greyhide', ['brass', 'ember']), 'dawnmetal': ('stillwillow', 'ivory', ['innerlight'])}
GRIPS = ['rawhide', 'brownleather', 'navyleather', 'bonehide', 'reed', 'wool', 'peathide', 'umberleather', 'charwire', 'greyhide', 'ivory', 'twine']; ACCENTS = ['ember', 'bogrust', 'mudstone', 'horn', 'riverglass', 'brass', 'enamel', 'verdigris', 'amber', 'leaf', 'bark', 'glass', 'brand', 'innerlight']
STAVES = {'timber': 'timber', 'goatwillow': 'goatwillow', 'riverash': 'staveash', 'stillwillow': 'stillwillow', 'stormwood': 'stormwood', 'bogoak': 'bogoak', 'ventpine': 'staveventpine', 'glasswood': 'staveglass', 'firstwood': 'firstwood'}
CLOTH = {'iron': ['bluecloth', 'browncloth', 'brownleather']}
def auto(id):
    """Family items: metal from the name, wood, grip and accents from the family table. Bows, staves and tools: the wood from the name, the rest by matching each part's own colour. Entries in assets.json only add to this."""
    f, k = id.split('_')[0], id.split('_', 1)[1]; seed = sum(map(ord, id)) % 97
    if k == 'tool': return dict(zones={'0': 'iron', '1': 'timber', '2': 'brownleather', '3': 'horn', '4': 'iron'}, pick={'1': ['timber', 'riverash'], '2': GRIPS, '3': ACCENTS}, seed=seed)
    if f in STAVES: metal = {'ventpine': 'ashsteel', 'glasswood': 'hollowglass', 'firstwood': 'dawnmetal'}.get(f, 'iron'); return dict(zones={'0': metal, '1': STAVES[f], '2': 'rawhide', '3': 'horn', '4': metal}, pick={'2': GRIPS, '3': [x for x in ACCENTS if x != 'brass'] + ['twine'], **({'1': ['staveventpine', 'charwood']} if f == 'ventpine' else {})}, seed=seed)
    g = FAMILY[f]; c = dict(zones={'0': f, '1': g[0], '2': g[1], '3': g[2][0], '4': f}, pick={'3': g[2] + (['horn'] if k in ('crossbow', 'shield') else [])}, seed=seed)
    if k.endswith('male'): c.update(reflect=.45, zones={**c['zones'], '1': 'brownleather', '2': 'brownleather'}, pick={'2': CLOTH.get(f, ['brownleather'])})      # worn sets: cloth and leather told apart by the model's own colour
    if k == 'shield': c['reflect'] = .45      # broad reflections turn into stripes on a large flat face
    elif f == 'deepwrought' and k != 'battleaxe': c['reflect'] = .6
    if f == 'iron' and k not in ('shield', 'battleaxe') and not k.endswith('male'): c['edge_tone'] = .24 if k == 'hatchet' else .42      # iron blades carry a ground edge as a part of its own
    if k in ('crossbow', 'shield'): c['pick']['2'] = list({g[1]: 0, 'brownleather': 0}) if k == 'shield' else [g[1]]
    return c


# ---------------------------------------------------------------- height: what the hand would carve
def height_metal(a, i, m, p):
    P = a.P[i]; h = np.zeros(len(i), F); s = a.seed * 31 + p['id']
    if p['rivet']: return h
    if m['hammer']:                                   # broad forge dents, never the same size twice
        q = P / (m['hammer_mm'] * MM); q = q + .35 * np.stack([noise(q * .7, s + k) for k in (1, 2, 3)], 1); d, _, r, _ = cells(q, s); h -= m['hammer'] * (.45 + .55 * r) * .00055 * (1 - np.clip(d / .72, 0, 1) ** 2)
        h += m['hammer'] * .00007 * noise(P * 150, s + 9)
    if m['nicks']:                                    # a few worn bites out of the edges
        d, _, r, _ = cells(np.stack([a.tx[i] * .42, a.C[i] * 1., np.zeros(len(i))], 1), s + 5); bite = (r > 1 - .30 * m['nicks']) * step(.34, .10, d); h -= bite * np.exp(-(a.dx[i] / .0018) ** 2) * .0004 * a.sx[i] * step(.0, .012, a.corner[i])
    return h
def flutes(a):
    """Long carved grooves with a crisp floor, from curves in the asset file (centimetres, side view). Returns groove depth 0..1."""
    out = np.zeros(a.n, F); lip = np.zeros(a.n, F)
    for f in a.cfg.get('flutes', []):
        B = [np.array(q, F) / 100 for q in f['curve']]; bz = lambda t: (1 - t) ** 3 * B[0] + 3 * (1 - t) ** 2 * t * B[1] + 3 * (1 - t) * t * t * B[2] + t ** 3 * B[3]; box = np.array(f['curve']) / 100; near = (a.Z == 0) & (a.P[:, 0] > box[:, 0].min()) & (np.abs(a.G[:, 1]) > .15) & (a.P[:, 2] > box[:, 1].min() - .03) & (a.P[:, 2] < box[:, 1].max() + .02)
        pc = {c for c in np.unique(a.C[near]) if a.parts[c]['size'][0] > .12 and a.parts[c]['lo'][0] > 0}; ix = np.nonzero(near & np.isin(a.C, list(pc)))[0]; X = a.P[ix][:, [0, 2]]
        for off, t0, t1 in zip(f['offsets'], f['from'], f['to']):
            T = np.linspace(t0, t1, 60); L = []
            for t in T: d = bz(t + .01) - bz(t - .01); d /= np.linalg.norm(d); L.append(bz(t) + np.array([-d[1], d[0]]) * off / 100 * (1 - t))
            L = np.array(L, F); a0, ab = L[:-1], L[1:] - L[:-1]; tt = np.clip(((X[:, None] - a0[None]) * ab[None]).sum(2) / (ab * ab).sum(1), 0, 1); D = np.sqrt(((X[:, None] - a0[None] - tt[..., None] * ab[None]) ** 2).sum(2)); k = D.argmin(1); rw = np.arange(len(ix)); u = (k + tt[rw, k]) / 59; w = f['width_cm'] / 200 * (np.sin(np.pi * np.clip(u * .93 + .05, 0, 1)) ** .55) * (1 - .45 * u); r = D[rw, k] / np.maximum(w, 1e-5); out[ix] = np.maximum(out[ix], 1 - step(.15, 1.05, r)); lip[ix] = np.maximum(lip[ix], np.exp(-((r - 1.25) / .28) ** 2) * (w > .0006))
    return out, lip


def smooth(points, n=40):
    q = np.array(points, F) / 100
    if len(q) < 3: return q[0] + (q[-1] - q[0]) * np.linspace(0, 1, n)[:, None]
    q = np.vstack([2 * q[0] - q[1], q, 2 * q[-1] - q[-2]]); out = []
    for k in range(1, len(q) - 2): t = np.linspace(0, 1, n // (len(q) - 3), endpoint=k == len(q) - 3)[:, None]; a, b, c, d = q[k - 1:k + 3]; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.vstack(out)
def marks(a):
    """Hand-placed strokes, dimples and patches from the asset file, in centimetres, seen from the side and laid on both faces.
    groove: carved line. light or dark: brushed line. dimple: round dent. patch: soft-edged stain of another material. Returns tone, height and colour layers."""
    dv = np.zeros(a.n, F); dh = np.zeros(a.n, F); over = {}
    for n, k in enumerate(a.cfg.get('marks', [])):
        ix = np.nonzero((a.Z == k.get('zone', 0)) & (np.abs(a.G[:, 1]) > .30))[0] if 'on' not in k else np.nonzero(np.isin(a.C, k['on']) & (np.abs(a.G[:, 1]) > .30))[0]; X = a.P[ix][:, [0, 2]]; s = a.seed * 17 + n
        if k['type'] in ('dimple', 'patch'):
            c = np.array(k['at'], F) / 100; r = np.array(k['r'] if isinstance(k['r'], list) else [k['r']] * 2, F) / 100; q = (X - c) / r; d = np.hypot(*q.T)
            if k['type'] == 'dimple': d = d * (1 + .07 * noise(np.stack([X[:, 0] * 90, X[:, 1] * 90, X[:, 0] * 0], 1), s)); dh[ix] -= .0011 * np.clip(1 - d * d, 0, 1) ** 1.3; b = step(1.06, .86, d); dv[ix] += b * (-.15 * q[:, 1] - .035) + .13 * np.exp(-((d - 1.06) / .10) ** 2) * step(.35, -.75, q[:, 1]) - .08 * np.exp(-((d - .93) / .10) ** 2) * step(-.2, .8, q[:, 1])
            else: w = step(1.15, .55, d + .55 * fbm(a.P[ix] * 105, s, 3)) * k.get('strength', .8); over.setdefault(k['mat'], np.zeros(a.n, F))[ix] = np.maximum(over.get(k['mat'], np.zeros(a.n, F))[ix], w)
            continue
        if 'outline' in k:      # a mark read off the concept: how far inside its outline each texel lies
            Q = np.array(k['outline'], F) / 100; Q2 = np.roll(Q, -1, 0); near = np.nonzero(((X > Q.min(0) - .004) & (X < Q.max(0) + .004)).all(1))[0]; ix, X = ix[near], X[near]
            if not len(ix): continue
            e = Q2 - Q; q = X[:, None] - Q[None]; t = np.clip((q * e[None]).sum(2) / (e * e).sum(1).clip(1e-12), 0, 1); D = np.sqrt(((q - t[..., None] * e[None]) ** 2).sum(2)).min(1); up = (Q[None, :, 1] > X[:, None, 1]) != (Q2[None, :, 1] > X[:, None, 1]); inside = (up & (X[:, None, 0] < e[None, :, 0] * (X[:, None, 1] - Q[None, :, 1]) / np.where(np.abs(e[:, 1]) < 1e-9, 1e-9, e[:, 1])[None] + Q[None, :, 0])).sum(1) % 2 == 1
            sd = np.where(inside, D, -D); half = max(float(sd.max()), 4e-4); soft = min(half, .0012 if k['type'] != 'dark' else .004); b = step(-soft * .6, soft * .7, sd + .0003 * noise(a.P[ix] * 160, s))
            if k['type'] == 'groove': dv[ix] = np.minimum(dv[ix], -k.get('depth', .32) * b) + .15 * np.exp(-((sd + .0011) / .0006) ** 2); dh[ix] -= .0005 * b
            else: dv[ix] += (1 if k['type'] == 'light' else -1) * k.get('strength', .3) * b * (.88 + .12 * noise(a.P[ix] * 90, s))
            continue
        L = smooth(k['points']); a0, ab = L[:-1], L[1:] - L[:-1]; near = np.nonzero(((X > L.min(0) - .02) & (X < L.max(0) + .02)).all(1))[0]; ix, X = ix[near], X[near]
        if not len(ix): continue
        t = np.clip(((X[:, None] - a0[None]) * ab[None]).sum(2) / (ab * ab).sum(1).clip(1e-12), 0, 1); D = np.sqrt(((X[:, None] - a0[None] - t[..., None] * ab[None]) ** 2).sum(2)); j = D.argmin(1); rw = np.arange(len(ix)); u = (j + t[rw, j]) / len(ab)
        w = k['width_cm'] / 200 * (np.sin(np.pi * np.clip(u * .94 + .03, 0, 1)) ** .5) * (1 + .18 * noise(np.stack([u * 9, u * 0 + s, u * 0], 1), s)); r = D[rw, j] / np.maximum(w, 1e-5); b = step(1.05, .55, r) * (w > .0002)
        if k['type'] == 'groove': dv[ix] = np.minimum(dv[ix], -k.get('depth', .34) * b) + .16 * np.exp(-((r - 1.35) / .32) ** 2) * (w > .0004); dh[ix] -= .0005 * b
        else: dv[ix] += (1 if k['type'] == 'light' else -1) * k.get('strength', .3) * b * (.88 + .12 * noise(a.P[ix] * 90, s))
    return dv, dh, over


def wood_coords(a, i, m, p):
    """Board space: grain along the longest side, or spiralling round a twisted haft."""
    P = a.P[i]; p = a.haft if m['twist'] else p; ax = int(np.argmax(p['size'])); o = [k for k in range(3) if k != ax]; x, y, z = P[:, o[0]] - p['mid'][o[0]], P[:, o[1]] - p['mid'][o[1]], P[:, ax] - p['mid'][ax]; th = None
    if p['spine']: x = P[:, o[0]] - np.polyval(p['spine'][0], z / p['size'][ax]); y = P[:, o[1]] - np.polyval(p['spine'][1], z / p['size'][ax])
    if m['twist']:
        fr = np.clip((P[:, ax] * 100 - a.cfg.get('twist_from_cm', 0)) / 6, 0, 1); an = m['twist'] * fr * (P[:, ax] * 100 - a.cfg.get('twist_from_cm', 0)); c, s = np.cos(an), np.sin(an); x, y = c * x - s * y, s * x + c * y; th = np.arctan2(y, x)
    return x, y, z, th
def height_wood(a, i, m, p, keep):
    s = a.seed * 53 + (a.haft['id'] if m['twist'] else p['id']) * 7; R = rng(s, 1); x, y, z, th = wood_coords(a, i, m, p); h = np.zeros(len(i), F); L = p['size'].max(); wide = np.sort(p['size'])[1]
    if th is None:      # solid flat-sawn timber: rings round a distant heart, so faces, sides and end grain agree
        flat = int(np.argmin(np.delete(p['size'], np.argmax(p['size'])))); u, v = (x, y) if flat == 1 else (y, x); board = wide > .05
        cx = R.uniform(-.35, .35) * wide; cy = (R.choice([-1, 1]) * R.uniform(.035, .075)) if board else R.uniform(-.01, .01); q = np.stack([u * 9, v * 9, z * 2.1], 1); wob = noise(q, s) * .010 + noise(q * 2.3, s + 1) * .0032; r = np.hypot(u - cx + wob, v - cy + wob * .4) + z * R.uniform(-.05, .05) + .05 * z * z / max(L, .1)
        ph = r / (m['ring_mm'] * MM); kn = np.zeros(len(i), F); kc = kn.copy(); amount = m['knots'] * (L / .6) if board else 0
        for k in range(int(amount + R.random())):
            kx, kz, kr = R.uniform(-.30, .30) * wide, R.uniform(-.42, .42) * L, R.uniform(.0050, .0085); dk = np.hypot((u - kx) / kr, (z - kz) / (kr * 1.55)); dk = dk * (1 + .16 * noise(np.stack([u * 160, v * 60, z * 110], 1), s + k)); ph += 1.9 * np.exp(-(np.hypot((u - kx) / (kr * 2.6), (z - kz) / (kr * 6.5))) ** 2); kn = np.maximum(kn, step(1.45, .8, dk)); kc = np.maximum(kc, step(1.45, .8, dk) * (.45 + .55 * step(.75, .15, dk) + .35 * np.exp(-((dk - 1.05) / .16) ** 2)))
        ph += .22 * noise(np.stack([u * 60, v * 60, z * 5], 1), s + 3); f = ph - np.floor(ph); ring = step(.0, .80, f) ** 1.5 * (1 - step(.90, 1.0, f)); rr = rng_field(np.floor(ph), s); ring = ring * (.45 + .55 * rr)
        # drying splits run in from the board ends
        cr = np.zeros(len(i), F)
        if m['cracks'] and board:
            for k in range(int(R.choice([0, 1, 1, 2, 3]))):
                e = R.choice([-1, 1]); u0 = R.uniform(-.36, .36) * wide; ln = R.choice([R.uniform(.012, .035), R.uniform(.05, .13)]) * m['cracks']; t = (L / 2 - e * z) / ln; line = u0 + .0022 * noise(np.stack([z * 45, z * 0 + k, z * 0], 1), s + 20 + k); w = .00105 * np.clip(1 - t, 0, 1) ** .7 + 1e-6; cr = np.maximum(cr, step(1.3, .55, np.abs(u - line) / w) * (t < 1))
        h -= ring * .00028 + cr * .0011 + kc * .0003; keep[p['id']] = dict(ring=ring, knot=kc, crack=cr, end=np.abs(a.G[i][:, int(np.argmax(p['size']))]) > .7)
    else:               # wind-twisted wood: ropey ridges and dark creases that spiral with the grain
        ring3 = lambda k, f: np.stack([np.cos(th) * k, np.sin(th) * k, z * f], 1); w = noise(ring3(1.1, 2.2), s); lobe = np.sin(3 * th + w * .75); crease = np.exp(-((lobe + .84) / .17) ** 2) * step(-.30, .30, noise(ring3(.8, 5), s + 4)); rid = np.exp(-((lobe - .90) / .18) ** 2)
        g = noise(ring3(4.6, 2.6), s + 7) + .55 * noise(ring3(10.5, 3.6), s + 8); ring = step(.12, .62, g); h += .0007 * lobe - .0010 * crease - .00022 * ring; keep[p["id"]] = dict(ring=ring, knot=crease * 0, crack=crease * .50, ridge=rid, end=np.abs(a.G[i][:, 2]) > .8)
    return h
def rng_field(k, s): q = (k.astype(np.int64) * 7919 + s * 104729) % 9973; return ((q * q * 31 + q * 17) % 9973 / 9973).astype(F)


def height_cord(a, i, m, p, keep):
    """Laid cord: a spiral of plump turns, each twisted from plies. Short lacing pieces use the same cord laid straight."""
    P = a.P[i]; s = a.seed * 71 + p['id']; sz = p['size']; coil = m['coil_mm'] * MM
    if p['n'] > 8 and sz[2] > .02:
        x, y, z = P[:, 0] - p['mid'][0], P[:, 1] - p['mid'][1], P[:, 2]; th = np.arctan2(y, x); R0 = np.hypot(sz[0], sz[1]) / 2.83; wob = .05 * noise(np.stack([np.cos(th), np.sin(th), z * 30], 1), s); f = z / coil - th / (2 * np.pi) + wob; k = np.floor(f); c = 2 * (f - k) - 1; al = (th / (2 * np.pi) + k) * 2 * np.pi * R0; up = c
    else:
        C = P - P.mean(0); w, V = np.linalg.eigh(C.T @ C); ax = V[:, 2]; al = C @ ax; sd = np.cross(ax, np.array([0, 1., 0])); sd /= np.linalg.norm(sd); c = np.clip(C @ sd / max(np.abs(C @ sd).max(), 1e-5), -1, 1) * .9; k = np.zeros(len(i)); up = c * np.sign(sd[2] or 1)
    sf = m.get('soft', 0); body = (1 - sf) * np.sqrt(np.clip(1 - c * c, 0, 1)) + sf * (.5 + .5 * np.cos(np.pi * c)); ply = al / (coil * .62) + c * .62 + k * .37; g = np.abs(np.sin(np.pi * ply)); gap = np.exp(-(g / .22) ** 2) * body; fib = noise(np.stack([(al + c * coil * .5) / .0011, c * coil / .0045 * 1., k * 3.1], 1) * np.array([.55, 1, 1]), s + 2)
    keep[p['id']] = dict(body=body, gap=gap, fib=fib, up=up); return body * coil * .30 - gap * coil * .045 * (m['ply'] > .1) + fib * .00006


def height_leather(a, i, m, p, keep):
    P = a.P[i]; s = a.seed * 83 + p['id']; sz = p['size']; h = np.zeros(len(i), F); lap = np.zeros(len(i), F); band = np.zeros(len(i), F)
    wrapped = sz[2] > 2.4 * sz[0] and sz[0] < .037 and p['n'] > 12
    if wrapped:          # one strap wound round, each turn lapping the last
        x, y, z = P[:, 0], P[:, 1], P[:, 2]; b = m['band_mm'] * MM; th = np.arctan2(y, x) if np.abs(P[:, 1]).max() < .03 else np.arctan2(a.N[i][:, 1], a.N[i][:, 0]); f = z / b - th / (2 * np.pi) + .035 * noise(P * 60, s); k = np.floor(f); f = f - k; h += .0011 * (1 - f) ** .8 * step(0, .07, f); lap = np.exp(-(f / .075) ** 2); band = np.exp(-((f - .13) / .07) ** 2); keep['tint'] = None; var = rng_field(k, s)
    else: var = np.full(len(i), .5, F)
    d, b2, _, _ = cells(P / .0034, s + 1); cre = fbm(P * np.array([95, 95, 95]), s + 2, 2); crease = np.exp(-(cre / .055) ** 2) * step(-.1, .5, noise(P * 32, s + 3)); h -= (1 - step(0, .16, b2)) * .00007 + crease * .00025; keep[p['id']] = dict(lap=lap, lip=band, crease=crease, pore=1 - step(0, .16, b2), var=var); return h


# ---------------------------------------------------------------- tone and colour: what the brush would lay on top
def sky(z):
    """Painted reflection of a bright sky, a dark tree line and a dim warm ground: gives metal its light and dark bands."""
    return .55 * np.tanh(z * 2.1) + .16 * np.exp(-((z - .30) / .17) ** 2) - .30 * np.exp(-((z + .10) / .13) ** 2) + .10 * step(-.25, -.9, z)


def paint_b(a, extra=None):
    """Procedural layers. `extra` (Approach C) supplies tone from the concept and how much to trust it."""
    keep = {}; ids = {c: np.nonzero(a.C == c)[0] for c in a.parts}; fl, lip = flutes(a); H = np.zeros(a.n, F)
    if a.haft:
        k = np.isin(a.C, [c for c in a.parts if LIB[a.mat(c)].get('twist')]) & (a.G[:, 2] < .8); a.aos[k], a.aol[k] = (broad(a, x, k, .014, True)[k].clip(0, 1) for x in (a.aos, a.aol))
    for c, i in ids.items():
        if not len(i): continue
        m = LIB[a.mat(c)]; p = a.parts[c]; H[i] = {'metal': lambda: height_metal(a, i, m, p), 'wood': lambda: height_wood(a, i, m, p, keep), 'cord': lambda: height_cord(a, i, m, p, keep), 'leather': lambda: height_leather(a, i, m, p, keep), 'smooth': lambda: np.zeros(len(i), F), 'cloth': lambda: np.zeros(len(i), F)}[m['kind']]()
    mv, mh, mo = marks(a); H += mh; H -= fl * .0012; a.H = H; n2, a.tb = slope(a.img(H), a.P2, a.N2, np.where(a.mask, a.C2, -1)); Nh = n2[a.mask]; a.Nh = Nh; tone = np.zeros(a.n, F); lab = np.zeros((a.n, 3), F); span = (a.hi - a.lo)
    reach = np.abs(a.P[:, 0]) / max(abs(a.lo[0]), a.hi[0]); rel = (a.P[:, 2] - a.lo[2]) / span[2]; riv = [p for p in a.parts.values() if p['rivet']]
    for c, i in ids.items():
        if not len(i): continue
        name = a.mat(c); m = LIB[name]; p = a.parts[c]; P, N, G, n = a.P[i], a.N[i], a.G[i], Nh[i]; s = a.seed * 131 + c; occ_s, occ_l = a.aos[i], a.aol[i]; bend = 1 - np.abs(G).max(1); v = np.full(len(i), m.get('base', .50) + a.cfg.get('tone', {}).get(str(c), a.cfg.get('edge_tone', 0) if m['kind'] == 'metal' and p['size'].max() > .09 and p.get('col') and max(p['col']) > .2 else 0), F); acc = np.zeros(len(i), F); open_ = step(.35, .95, occ_l)
        v += m['gradient'] * (.95 * N[:, 2] + .55 * (np.abs(N[:, 1]) - .55)) + .10 * m['gradient'] / .13 * ((reach[i] - .45) * .40 + (rel[i] - .6) * .35)      # sky above, and lighter toward the working end
        relief = (n[:, 2] - N[:, 2]) * 1.0 + (np.abs(n[:, 1]) - np.abs(N[:, 1])) * .35
        if m['kind'] == 'metal':
            sw = np.array(m['sweep'], F); sw /= np.linalg.norm(sw); al = P @ sw; ac = P - al[:, None] * sw; fr = m['sweep_scale']; q = ac * fr[1] + (al * fr[0])[:, None] * sw + c * 3.7; big = noise(q, s) + .22 * noise(q * 2.4, s + 1); end = step(.70, .92, np.abs(G @ sw))
            if end.any(): e2 = np.array([0, .82, .57], F); a2 = P @ e2; q2 = (P - a2[:, None] * e2) * fr[1] * .8 + (a2 * fr[0])[:, None] * e2 + c * 3.7; big = big * (1 - end) + .7 * noise(q2, s) * end
            tilt = n[:, 2] + .62 * big + .10; v += m['reflect'] * a.cfg.get('reflect', 1) * (sky(tilt) - .10) * (.45 + .55 * open_); v += .45 * relief * (.8 if m['hammer'] > .3 else 1)
            st = noise(ac * 420 + (al * 14)[:, None] * sw, s + 3) + .6 * noise(ac * 190 + (al * 8)[:, None] * sw, s + 4); v += m['streak'] * st * step(-.4, .5, big + .2); v += m['grain'] * noise(P * 520, s + 5)
            if m.get('mottle'): v += m['mottle'] * step(-.5, .5, fbm(P * m.get('mottle_scale', 60), s + 15, 3)) - m['mottle'] * .5
            if m.get('pits'): d, _, rr, _ = cells(P / .0052, s + 16); pit = step(.34, .16, d) * (rr > 1 - m['pits']); v -= .20 * pit; v += .10 * step(.50, .36, d) * step(.30, .36, d) * (rr > 1 - m['pits'])
            if m.get('facet'): v += m['facet'] * (rng_field((np.round(G * 4) @ np.array([1, 11, 121.])), s + 18) - .5) * 2      # each cut face takes the light differently
            if m.get('glow'): v += m['glow'] * (step(-.4, .5, noise(P * 26, s + 17)) - .5)
            if not a.worn: v += .10 * step(.06, .26, bend) * (.6 + .4 * np.sign(N[:, 2]))      # bevel planes catch light
            if m['accent_wear'] and not p['rivet']:      # rust only creeps in where water sits
                wet = (1 - occ_s) * .9 + np.exp(-a.dc[i] / .004) * .35 + .35 * (1 - occ_l); acc = m['accent_wear'] * step(.42, .86, wet + .42 * fbm(P * 75, s + 8, 3)) * (1 - step(.9, 1, 1 - occ_l))
            f = fl[i]; v += -.40 * f + .20 * lip[i] * (.35 + .65 * step(-.2, .3, -relief + .1))
        elif m['kind'] == 'wood':
            k = keep[c]; x, y, z, th = wood_coords(a, i, m, p); s = a.seed * 131 + a.haft['id'] if m['twist'] else s; R = rng(s, 5); q = np.stack([x * 150, y * 150, z * 4.2], 1) if th is None else np.stack([np.cos(th) * 3.6, np.sin(th) * 3.6, z * 2.2], 1); st = fbm(q, s + 1, 2); soft = step(-.42, .42, st) * 2 - 1
            v += (R.random() - .5) * 2 * m['variation'] - m['ring'] * (k['ring'] - .32) + m['streak'] * soft * .62; v += m['fibre'] * noise(np.stack([x * 900, y * 900, z * 16], 1) if th is None else np.stack([np.cos(th) * 22, np.sin(th) * 22, z * 6], 1), s + 2)
            v += .10 * noise(np.stack([x * 14, y * 14, z * 5], 1), s + 6); v -= .34 * k['knot'] + .46 * k['crack']; v += .30 * relief
            if 'ridge' in k: v += .15 * k['ridge']
            v -= .10 * k['end']
            if a.cfg.get('stains'):                       # iron weeps a little down the boards
                for b in a.parts.values():
                    if b['zone'] or b['rivet'] or b['size'][0] < .1: continue
                    dz = b['lo'][2] - P[:, 2]; w = (dz > -.004) & (P[:, 0] > b['lo'][0]) & (P[:, 0] < b['hi'][0]) & (P[:, 1] < p['mid'][1]); acc = np.maximum(acc, w * step(-.004, .010, dz) * step(0, .012, np.minimum(P[:, 0] - b['lo'][0], b['hi'][0] - P[:, 0])) * .55 * np.exp(-np.clip(dz, 0, 1) / .030) * step(-.25, .55, noise(np.stack([P[:, 0] * 130, P[:, 0] * 0, dz * 7], 1), s + 9)))
        elif m['kind'] == 'cord':
            k = keep[c]; v += m['round'] * (k['body'] ** .8 - .72 + .14 * m.get('soft', 0)) + .13 * k['up'] * k['body'] - m['ply'] * k['gap'] + m['fibre'] * k['fib'] + .05 * noise(P * 45, s + 1)
        elif m['kind'] == 'leather':
            k = keep[c]; v += .20 * k['lip'] - .42 * k['lap'] - m['crease'] * k['crease'] - m['grain'] * k['pore'] + .09 * (k['var'] - .5) + .10 * fbm(P * 38, s + 1, 2) + .35 * relief
        elif m['kind'] == 'cloth':      # soft hanging folds, a loose weave and a few slubbed threads
            w1 = P + .012 * np.stack([noise(P * 14, s + 5), noise(P * 14, s + 6), noise(P * 14, s + 7)], 1); f = noise(w1 * np.array([26, 26, 11]), s + 1) + .4 * noise(w1 * np.array([60, 60, 22]), s + 4); v += m['fold'] * np.tanh(f * 1.6) + m['weave'] * (noise(P * np.array([300, 300, 60]), s + 2) + noise(P * np.array([60, 60, 420]), s + 8)) + m['streak'] * noise(P * np.array([30, 30, 260]), s + 3)
        else: v += m['streak'] * fbm(P * np.array([160, 160, 9]), s + 1, 2)
        # edges: a crisp worn line inside a soft halo, broken up by hand
        e = m['edge']; w = m['edge_mm'] * MM; along = np.stack([a.tx[i] * .9, a.tx[i] * 0 + c, a.tx[i] * 0], 1); br = m.get('edge_break', .4); live = 1 - br * step(.10, -.45, noise(along * .55, s + 11) + .35 * noise(along * 2.1, s + 12)); ww = w * (.72 + .55 * step(-.5, .6, noise(along * 1.3, s + 13)))
        if m['kind'] in ('metal', 'wood') and not m.get('twist'): ex = exposure(a, i, c, s, m); live = m.get('edge_floor', .06) + (1 - m.get('edge_floor', .06)) * ex; ww = ww * (.75 + .75 * ex)
        d = a.dx[i]; lit = (.62 + .38 * a.ux[i]) * a.sx[i] * step(.25, .75, occ_s) * (.35 + .65 * open_)
        if not p['rivet']: v += e * lit * (live * np.exp(-(d / ww) ** 2) + .24 * (.30 + .70 * live) * np.exp(-d / (w * 3.2)))
        dc = a.dc[i] if not m.get('twist') else np.ones(len(i), F)
        if m.get('twist'): occ_s = np.maximum(occ_s, .55 + .45 * occ_l)      # a twisted low-poly haft pinches between rings; do not paint that
        v -= .30 * m['recess'] * a.sc[i] * np.exp(-(dc / .0016) ** 2) + .12 * m['recess'] * a.sc[i] * np.exp(-dc / .007)
        # contact shadow: tight where parts meet, soft around them
        v -= m['recess'] * (.52 * (1 - occ_s) ** 1.25 + .34 * (1 - occ_l) ** 1.15)
        if a.worn: v -= .60 * step(.80, .30, a.aox[i]); acc *= step(.2, .6, a.aox[i])      # the inside of a worn piece falls into shadow
        over = None
        for b in riv:
            if p['rivet'] and b is not p or p['zone'] == 2: continue
            q = P - b['c']; hgt = q @ b['ax']; q = q - hgt[:, None] * b['ax']; r = np.sqrt((q * q).sum(1)) / b['r']; j = np.nonzero((r < 1.9) & (True if p['rivet'] else (np.abs(hgt) < .006) & (G @ b['ax'] > .75)))[0]
            if not len(j): continue
            r = r[j]; up = q[j, 2] / b['r'] if abs(b['ax'][2]) < .7 else q[j, 1] / b['r']; dome = .67 + .20 * up * np.sqrt(np.clip(r, 0, 1)) - .30 * r ** 4 + .22 * np.exp(-((up - .34) ** 2 + (r * r - up * up).clip(0)) / .05) + .05 * noise(P[j] * 300, s + 40)
            ring = 1 - step(.93, 1.0, r); low = np.sqrt((r * r - up * up).clip(0) + (up + .14) ** 2); shade = .34 * step(1.42, .98, low) * (1 - ring) if not p['rivet'] else 0; hal = .05 * np.exp(-((r - 1.42) / .10) ** 2); v[j] = (v[j] - shade + hal) * (1 - ring) + dome * ring; acc[j] *= 1 - ring
            if m['kind'] != 'metal': over = np.zeros(len(i), F) if over is None else over; over[j] = np.maximum(over[j], ring)
        if extra is not None: v = v + extra['weight'].get(m['kind'], .3) * extra['tone'][i]
        v = v + mv[i]
        tone[i] = v; v = np.where(v > .9, .9 + .1 * np.tanh((v - .9) / .1 * .7), v); v = np.where(v < .1, .1 * np.exp((v - .1) / .1 * .8), v); L = ramp(v, m['ramp'], m['pos'])
        L += mix_accent(L, m['accent'], acc) if acc.any() else 0
        if over is not None: rm = LIB[a.cfg['zones']['0']]; L = L + (ramp(v, rm['ramp'], rm['pos']) - L) * over[:, None]
        for q, w in mo.items(): w = w[i]; q = LIB[q]; L = L + (ramp(v + .06 * noise(P * 330, s + 60), q['ramp'], q['pos']) - L) * w[:, None] if w.any() else L
        warm = fbm(P * (16 if m['kind'] != 'wood' else 22) + (a.haft['id'] if m.get('twist') else c) * 2.3, s + 21, 2); L[:, 1] += m['temperature'] * warm * .55; L[:, 2] += m['temperature'] * (warm + .35 * (v - .5))
        if m.get('board_hue') and not m['twist']: R = rng(s, 77); h = R.uniform(-1, 1); L[:, 1] += h * .45 * m['board_hue']; L[:, 2] += (h * .55 + R.uniform(-.5, .5)) * m['board_hue']      # each board came from a different tree
        lab[i] = L
        a.rough[i] = np.clip(m['rough'] - .22 * (v - .5) * (m['kind'] == 'metal') + .25 * acc, .2, 1); a.metal[i] = m['kind'] == 'metal'
    a.tone = tone; a.lab = lab; return lab
def mix_accent(L, h, t): return (oklab(hexc(h)) * np.array([.92, 1, 1]) + (L[:, :1] - .45) * np.array([[.75, 0, 0]]) - L) * t[:, None]


# ---------------------------------------------------------------- concept projection
def sample(im, x, y):
    h, w = im.shape[:2]; x = np.clip(x - .5, 0, w - 1.001); y = np.clip(y - .5, 0, h - 1.001); i, j = x.astype(int), y.astype(int); fx, fy = (x - i)[:, None], (y - j)[:, None]; return (im[j, i] * (1 - fx) + im[j, i + 1] * fx) * (1 - fy) + (im[j + 1, i] * (1 - fx) + im[j + 1, i + 1] * fx) * fy
def project(a, W):
    """Six straight views, each trusted by facing angle, matching zone and matching depth. Returns colour, confidence and the share seen."""
    z = np.load(f'{W}/{a.id}_concept.npz'); meta = json.loads(str(z['meta'])); acc = np.zeros((a.n, 3), F); wt = np.zeros(a.n, F); ppm = meta['ppm']; zone = np.where(a.Z == 4, 0, a.Z)
    for v, q in meta['views'].items():
        D = np.array(q['D'], F); f = a.G @ D; ix = np.nonzero(f > .12)[0]
        if not len(ix): continue
        col, pos, zn = z[f'{v}_col'], z[f'{v}_pos'], z[f'{v}_zone']; zn = np.where(zn == 4, 0, zn); best = None
        x = (a.P[ix] @ np.array(q['R'], F) - q['x0']) * ppm; y = (a.P[ix] @ np.array(q['U'], F) - q['y0']) * ppm; dp = a.P[ix] @ D; got = np.zeros(len(ix), bool); X, Y = x.copy(), y.copy()
        for r in (0, 2, 4, 7, 11):                       # small controlled warp: slide to the nearest pixel of the same part
            for dx, dy in [(0, 0)] if r == 0 else [(r, 0), (-r, 0), (0, r), (0, -r), (r, r), (-r, r), (r, -r), (-r, -r)]:
                j = np.nonzero(~got)[0]
                if not len(j): break
                xi = np.clip((x[j] + dx).astype(int), 0, q['w'] - 1); yi = np.clip((y[j] + dy).astype(int), 0, q['h'] - 1); ok = (zn[yi, xi] == zone[ix][j]) & (np.abs(pos[yi, xi] @ D - dp[j]) < .009 + .0006 * r); g = j[ok]; X[g] = x[g] + dx; Y[g] = y[g] + dy; got[g] = True
        j = np.nonzero(got)[0]; c = sample(col, X[j], Y[j]); al = c[:, 3]; k = al > .6; j = j[k]; c = c[k, :3] / c[k, 3:]; w = step(.12, .95, f[ix[j]]) ** 2 * (1 if v in ('front', 'back') else .85); acc[ix[j]] += to_srgb(c) * w[:, None]; wt[ix[j]] += w
    seen = wt > .02; out = np.zeros((a.n, 3), F); out[seen] = acc[seen] / wt[seen][:, None]; return out, seen
def paint_a(a, W):
    col, seen = project(a, W); a.seen = float(seen.mean()); lab = np.zeros((a.n, 3), F); lab[seen] = oklab(col[seen])
    # the sheet's key light sits front, left and above: bring the far side back to the near side's level, part by part
    for z in np.unique(a.Z):
        k = (a.Z == z) & seen; f = k & (a.G[:, 1] < -.4); b = k & (a.G[:, 1] > .4)
        if f.sum() > 50 and b.sum() > 50: lab[b, 0] += np.median(lab[f, 0]) - np.median(lab[b, 0])
    # unseen texels borrow from the closest seen texels of the same part, then of the same zone
    for c in a.parts:
        i = np.nonzero(a.C == c)[0]; s = i[seen[i]]; u = i[~seen[i]]
        if not len(u): continue
        if len(s) < 30: s = np.nonzero((a.Z == a.parts[c]['zone']) & seen)[0]
        if not len(s): m = LIB[a.mat(c)]; lab[u] = ramp(np.full(len(u), .5, F), m['ramp'], m['pos']); continue      # the sheet never shows this material: plain palette colour
        s = s[:: max(1, len(s) // 1200)]
        for q in range(0, len(u), 20000): j = u[q:q + 20000]; d = ((a.P[j][:, None] - a.P[s][None]) ** 2).sum(2); near = np.argpartition(d, 6, 1)[:, :6]; lab[j] = lab[s][near].mean(1)
    return lab, seen
def broad(a, t, seen, cell=.009, merge=False):
    """Average the projected tone in 9 mm blocks of each part: keeps the sheet's large light and dark, drops its pixels, silhouettes and gaps."""
    q = a.P / cell; i = np.floor(q).astype(np.int64); f = q - i; top = 0; w = np.zeros(a.n, F); K = []
    for c in range(8): o = np.array([c & 1, c >> 1 & 1, c >> 2 & 1]); g = i + o + 512; K.append(((((a.C * (not merge)).astype(np.int64) << 10 | g[:, 0]) << 10 | g[:, 1]) << 10 | g[:, 2], np.prod(np.where(o, f, 1 - f), axis=1)))
    u, inv = np.unique(np.concatenate([k for k, _ in K]), return_inverse=True); wt = np.concatenate([x for _, x in K]); inv = inv.reshape(8, -1); S = np.bincount(inv.ravel(), wt * np.tile(t * seen, 8), len(u)); D = np.bincount(inv.ravel(), wt * np.tile(seen.astype(F), 8), len(u)); A = np.bincount(inv.ravel(), wt, len(u)); m = S / np.maximum(D, 1e-3); conf = np.clip(D / np.maximum(A, 1e-6) * 1.6, 0, 1)
    return sum(x * (m * conf)[inv[k]] for k, (_, x) in enumerate(K)).astype(F)
def paint_c(a, W):
    """Procedural paint carries the surface; the concept steers broad tone, and its colour is matched zone by zone."""
    A, seen = paint_a(a, W); t = np.zeros(a.n, F)
    for c in a.parts:
        i = np.nonzero(a.C == c)[0]
        if len(i): r = LIB[a.mat(c)]; Ls = [oklab(hexc(h))[0] for h in r['ramp']]; v = np.interp(A[i, 0], Ls, r['pos']); t[i] = np.clip(v - np.median(v), -.35, .35) * seen[i]
    # only what the sheet drew by hand: remove the part of its light that a straight key light explains
    key = np.array([-.45, 0, .68], F); f = np.maximum(a.N @ key, -1); X = np.stack([f, a.aol, np.ones(a.n)], 1)
    for z in np.unique(a.Z): k = (a.Z == z) & seen; w, *_ = np.linalg.lstsq(X[k], t[k], rcond=None); t[k] -= X[k] @ w
    t = broad(a, t, seen)
    lab = paint_b(a, dict(tone=t, weight=dict(metal=.45, wood=.55, cord=.10, leather=.15, smooth=.3)))
    for z in np.unique(a.Z):
        k = a.Z == z; kk = k & seen
        if kk.sum() > 200: lab[k, 1:] += .35 * (np.median(A[kk, 1:], 0) - np.median(lab[k, 1:], 0))
    return lab


def finish(a, lab, fp):
    img, m = grow(a.img(unoklab(lab)), a.mask, 6); img = pad(img, m)
    if a.info.get('swatch'): x, y, n = a.info['swatch']; g = n // 4; img[y - g:y + n + g, x - g:x + n + g] = hexc(a.cfg.get('string', '#d9cba6'))
    Image.fromarray((np.clip(img, 0, 1)[::-1] * 255 + .5).astype(np.uint8)).save(fp, optimize=False)
def maps(a, fp):
    """Tangent normal, roughness, metal and occlusion from the same height field, for testing whether they earn their memory."""
    t, b = (x[a.mask] for x in a.tb); n = a.Nh; N = a.N; t = t - (t * N).sum(1, keepdims=True) * N; t /= np.linalg.norm(t, axis=1, keepdims=True).clip(1e-5); q = np.cross(N, t); q *= np.sign((q * b).sum(1, keepdims=True)) + (np.abs((q * b).sum(1, keepdims=True)) < 1e-9); v = np.stack([(n * t).sum(1), (n * q).sum(1), (n * N).sum(1)], 1); v /= np.linalg.norm(v, axis=1, keepdims=True).clip(1e-5)
    for nm, x, bg in (('normal', v * .5 + .5, None), ('orm', np.stack([.35 + .65 * a.aol, a.rough, a.metal], 1), None)): img, m = grow(a.img(x.astype(F)), a.mask, 6); img = pad(img, m); Image.fromarray((np.clip(img, 0, 1)[::-1] * 255 + .5).astype(np.uint8)).save(f'{fp}_{nm}.png')


if __name__ == '__main__':
    W, id, which = sys.argv[1], sys.argv[2], sys.argv[3].split(','); out = sys.argv[4] if len(sys.argv) > 4 else W; t0 = time.time(); a = Asset(W, id); T = dict(load=round(time.time() - t0, 1), size=a.S, texels=a.n)
    for v in which:
        t = time.time(); lab = paint_a(a, W)[0] if v == 'A' else paint_b(a) if v == 'B' else paint_c(a, W); finish(a, lab, f'{out}/{id}_{v}.png'); T[v] = round(time.time() - t, 1)
        if v == 'A': T['seen'] = round(a.seen, 3)
        if v in 'BC': maps(a, f'{out}/{id}_{v}')
    json.dump(T, open(f'{W}/{id}_time.json', 'w')); print(id, T)
