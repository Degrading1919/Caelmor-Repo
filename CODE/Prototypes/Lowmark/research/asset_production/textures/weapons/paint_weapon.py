"""Weapon textures (plain Python): paint one reviewed weapon in its own space and write its maps.
py paint_weapon.py <work folder> <glb folder> <id> [id ...]        after armor/prep_armor.py has written <id>.npz and <id>_uv.npy to the work folder
x is across, z runs along the item, a shield or blade faces -y. Every coat returns tone, palette, roughness, metal, like the armor recipes.
Rules: broad value groups that read at 7.5 m, overlaps shaded, bright edges only where an edge is outermost, nothing emissive, backs and grips painted."""
import sys, os, json, io, time
import numpy as np
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', 'armor')); from recipes import *; import finish; from paint_armor import tidy
DAWN = ('#3f2a14', '#a87f40', '#e8ce88', '#f8eabf', '#fffcf3'); BRONZE = ('#24160b', '#6a4a1c', '#a87d38', '#d2ab5e', '#f3e0a6'); IVORY = ('#8f7a56', '#c9b388', '#efe3c6', '#fbf4e4', '#fffdf6'); GRIP = ('#170d07', '#352114', '#5c3f28', '#8d6846', '#c39c70')
PALE = ('#2a2030', '#5d526c', '#968ba2', '#c2b9cc', '#eee8f0'); PLUM = ('#1d0f1b', '#452840', '#744a64', '#9e7790', '#cfb2c3'); DEEP = ('#120911', '#28142a', '#432640', '#694561', '#9f8299'); BRASS = ('#2b1a09', '#69481c', '#ae8743', '#dcbd78', '#fff0c8'); GRAYHIDE = ('#23211f', '#504c48', '#7e7974', '#a8a29d', '#d2cdc8')
WOOD = ('#3a2816', '#7a5830', '#bf9c66', '#e2c998', '#fbf0d6'); LEAF = ('#1f2a10', '#4c5f26', '#879b47', '#bccb78', '#eef0b8')
SIZE = 1024
near = lambda K, hx: ((np.asarray(K) - to_lin(hexc(hx))) ** 2).sum(-1)
def marks(K, *cols): return np.argmin(np.stack([near(K, c) for c in cols]), 0)      # which of the modeler's plain colors a texel carries


class Item:
    def __init__(s, W, name):
        z = np.load(f'{W}/{name}.npz'); s.name = name; s.mask = z['mask']; s.P, s.N, s.G, s.K = z['P'], z['N'], z['G'], z['K']; parts = json.loads(str(z['parts'])); s.C = z['C'].astype(int); s.Z = np.array([p['zone'] for p in parts])[s.C]; s.ao, s.al = z['ao_s'].clip(0, 1), z['ao_l'].clip(0, 1); E = tidy(z['edges'], 14); s.n = len(s.P)
        s.d, _, _, s.along = edge_distance(s.P, s.C, E[E[:, 6] > 14]); s.dc = edge_distance(s.P, s.C, E[E[:, 6] < -9], False)[0]; s.E = E
class Part:
    def __init__(p, s, *zones):
        p.i = np.nonzero(np.isin(s.Z, zones))[0]; p.k = zones[0]
        for a in ('P', 'N', 'G', 'K', 'd', 'dc', 'along', 'ao', 'al'): setattr(p, a, getattr(s, a)[p.i])
        p.x, p.y, p.z = p.P.T; p.t = (p.z - p.z.min()) / np.ptp(p.z); p.front = -p.N[:, 1]
        p.half = -np.sign(p.G[:, 0] * 1.) * step(.02, .10, np.abs(p.G[:, 0]))      # the face turned to the viewer's left is the lit one, on both sides of the blade
def spine(P, bins=26, smooth=1):
    """Centre line of a winding stem that always climbs, and each point's angle round it."""
    b = np.linspace(P[:, 2].min(), P[:, 2].max(), bins + 1); m = (b[1:] + b[:-1]) / 2; c = np.array([[(P[k, a].min() + P[k, a].max()) / 2 for a in (0, 1)] if (k := (P[:, 2] >= lo) & (P[:, 2] <= hi)).any() else [np.nan] * 2 for lo, hi in zip(b, b[1:])]); ok = ~np.isnan(c[:, 0]); cx, cy = (np.interp(P[:, 2], m[ok], c[ok, a]) for a in (0, 1)); return np.arctan2(P[:, 0] - cx, -(P[:, 1] - cy)), np.hypot(P[:, 0] - cx, P[:, 1] - cy)
broken = lambda p, a=.6: a + (1 - a) * step(-.5, .5, noise(P3(p.along * .5, p.along * 0, p.k), 8))
lit = lambda p, k=.10: k * (p.G @ np.array([-.42, -.30, .60], F))


def dawn(p, base=0., rim=1., pal=DAWN, sweep=None, flow=.10, m=.60, r0=.38):
    """Pale gold that grew: long soft strokes along the form, an ivory lip, honey in the hollows. No scratches and no hammer marks."""
    q = sweep if sweep is not None else p.x; w = noise(P3(p.x / .10, p.z / .16, p.k), 14); st = noise(P3(q / .034 + .8 * w, p.z / .42, p.k), 15); fine = noise(p.P / .012, 16)
    v = .53 + base + lit(p) + flow * .40 * st + .007 * fine + .035 * w + rim * broken(p) * (.24 * gauss(p.d, .0022) + .06 * step(.0085, .003, p.d)) - .16 * gauss(p.dc, .0035) - shade(p, .40, .26)
    return v, pal, np.maximum(r0 + .04 * st - .06 * gauss(p.d, .004) + .2 * (1 - p.al), .38 + .16 * step(.3, .9, p.N[:, 2])), np.full(len(v), m, F)
def facet(p):      # one quiet tone per flat face
    q = np.round(p.G * 5) @ np.array([12.9, 78.2, 37.7], F); return np.sin(q * 43.7) 
def stone(p, base=0., pal=PALE, rim=1., m=.55, wear=1.):
    """Deepwrought: dense polished stone metal. Each cut face holds one tone, the cut edges are worn pale, faint settling bands lie across it."""
    a = noise(p.P / .045, 21); b = noise(P3(p.x / .09 + .5 * a, p.z / .012 + 1.2 * a, p.k), 22); pit = noise(p.P / .007, 23); chip = noise(p.P / .011, 24)
    v = .53 + base + 1.35 * lit(p) + .035 * facet(p) + .045 * a + .028 * b + .012 * pit; e = gauss(p.d + .0011 * chip, .0026); v += rim * broken(p, .45) * (.27 * e + .055 * step(.012, .003, p.d)) - .17 * gauss(p.dc, .0035)
    c = wear * step(.55, .8, chip + .5 * a) * step(.012, .003, p.d); v += .05 * c - shade(p, .42, .26); return v, pal, .52 + .05 * a - .08 * e + .05 * c + .15 * (1 - p.al), np.full(len(v), m, F)
def wrap(p, pal, pitch, lean, turns=1, r=.80, gap=.13, cross=0., bump=.17):
    """A strip wound round a grip. lean: how far the strip climbs in one turn, in pitches, so that the winding closes."""
    th = np.arctan2(p.x - p.x.mean(), -(p.y - p.y.mean())) / (2 * np.pi); f = (p.z / pitch + turns * th + .06 * noise(P3(np.cos(th * 6.283), np.sin(th * 6.283), p.z / .03), 31)); n0 = np.floor(f); f = f - n0; own = np.sin(n0 * 91.7 + 2.); lip = step(gap, gap * .3, f) + step(1 - gap * .5, 1, f); fib = noise(P3(th * 6.283 * .018 / .02 - p.z / .05, f / .16, n0), 32)
    v = .50 + bump * np.sin(np.pi * f.clip(0, 1) ** .8) - .06 - .26 * lip + .07 * gauss(f - .82, .07) + .035 * own + .045 * fib + .10 * p.N[:, 2] + .05 * noise(p.P / .03, 33) - shade(p, .30, .22)
    return v, pal, np.full(len(v), r, F) - .08 * step(.5, .7, v), np.zeros(len(v), F)
def mix(a, b, k): k = k.clip(0, 1); return a + (b - a) * k


def dawnmetal_greatsword(s):
    p = Part(s, 0); c = marks(p.K, '#d3b46c', '#8c7040', '#efd896', '#fffaf0'); mid = c == 2; low = c == 1; line = c == 3; ax = np.abs(p.x)
    # the leaves sweep out from the ridge as they climb, and the strokes follow them
    sweep = ax - .035 * np.sin(np.pi * p.t) - .10 * (p.t - .25) ** 2; v, _, r, m = dawn(p, 0., 1., sweep=sweep)
    v += .115 * p.half * step(.0, .012, ax) + mid * .08 + .07 * gauss(p.t - .66, .16) * (p.half > 0) * mid - (c == 0) * .105 + .10 * (p.t - .42) * mid; tip = step(.80, 1., p.t); v += .07 * tip
    hollow = step(.0, .05, ax - .012) * mid * step(.75, .25, p.t); v -= .06 * hollow; edge = s_edge(p, .13); v += .05 * edge
    v = mix(v, .34 + .05 * p.half - .5 * shade(p), low * .85); base = step(.14, .0, p.t); v -= .13 * base * ~line; ridge = gauss(p.x, .0013) * step(.30, .34, p.t) * (np.abs(p.G[:, 0]) < .6); v += .16 * ridge * ~line
    yield p, [(None, (v, DAWN, r, m)), (line, (.74 + .10 * p.N[:, 2] - .7 * shade(p), IVORY, np.full(len(v), .42, F), np.full(len(v), .55, F)))]
    for k in (1, 2): p = Part(s, k); f = np.abs(p.x) / .245; v, a, r, m = dawn(p, .02 + .12 * f ** 2 - .10 * step(.35, .05, f), sweep=p.z); yield p, [(None, (v + .10 * p.N[:, 2], a, r, m))]
    p = Part(s, 3); yield p, [(None, dawn(p, -.13, .6, BRONZE))]
    p = Part(s, 4, 5); yield p, [(None, (.68 + .08 * p.half + .2 * gauss(p.d, .0015) - .30 * gauss(p.x, .0016) * step(.018, .008, np.abs(p.z - .095)) - .5 * shade(p), IVORY, np.full(len(p.i), .40, F), np.full(len(p.i), .5, F)))]
    p = Part(s, 6); yield p, [(None, wrap(p, GRIP, .030, 1, 1, .74, .15))]
    p = Part(s, 7); yield p, [(None, wrap(p, GRIP, .030, 1, 1, .74, .15))]
    for k in (8, 9): p = Part(s, k); th = np.arctan2(p.x, -p.y); lobe = np.cos(th * 4); yield p, [(None, (lambda q: (q[0] + .05 * lobe + .10 * p.N[:, 2] - .12 * step(.28, .0, np.minimum(p.t, 1 - p.t)), *q[1:]))(dawn(p, .06, .8)))]
def s_edge(p, w): return step(.007, .0, p.d) * step(.2, .3, p.t)


def dawnmetal_shield(s):
    cx = .09; p = Part(s, 0); c = marks(p.K, '#d3b46c', '#8c7040'); field = c == 1; x = p.x - cx; e = np.hypot(x / .252, p.z / .45); back = p.N[:, 1] > .1; a = np.arctan2(p.z / .45, x / .252)
    v, pal, r, m = dawn(p, -.045, .9, sweep=p.x); v += .06 * p.N[:, 2] - .04 * (p.z < 0)
    vf, _, rf, mf = dawn(p, -.055, .3, BRONZE); vf += .05 * (p.z / .45) - .06 * gauss(p.dc, .012)
    vb = .45 + .02 * noise(p.P / .035, 41) + .035 * noise(p.P / .10, 42) + .13 * gauss(e - .985, .016) + .05 * (p.z / .45) - .14 * gauss(x + .09, .03) * step(.13, .08, np.abs(p.z)) - .10 * gauss(x - .11, .035) * step(.11, .06, np.abs(p.z)) - .6 * shade(p)
    yield p, [(None, (v, pal, r, m)), (field & ~back, (vf, BRONZE, rf + .06, mf)), (back, (vb, BRONZE, np.full(len(v), .58, F), np.full(len(v), .7, F)))]
    p = Part(s, 1); x = p.x - cx; line = marks(p.K, '#efd896', '#fffaf0') == 1; e = np.hypot(x / .144, p.z / .318); v, pal, r, m = dawn(p, .13, .5, flow=.05); left = -np.sign(x) * step(0, .012, np.abs(x)); v += .085 * left + .12 * gauss(x + .040, .045) * gauss(p.z - .11, .15) - .07 * gauss(x - .06, .05) * gauss(p.z + .10, .2) + .06 * (p.z / .318) - .07 * step(.70, .93, e) + .14 * gauss(x, .0016) * step(.97, .85, e)
    yield p, [(None, (v, pal, r - .02, m)), (line, (.80 - .5 * shade(p) + .08 * p.N[:, 2], IVORY, np.full(len(v), .42, F), np.full(len(v), .5, F)))]
    for k in range(2, 9):
        p = Part(s, k); x = p.x - cx; root = .372 if k in (4, 7, 8) else -.39; f = np.hypot(x, p.z - root); f = (f - f.min()) / np.ptp(f); v, pal, r, m = dawn(p, .02, 1.1, sweep=p.d); v += .15 * (f - .45) - .16 * step(.24, .0, f) + (.05 if x.mean() < 0 else -.03) * (k != 8); yield p, [(None, (v, pal, r, m))]
    p = Part(s, 9); yield p, [(None, wrap_y(p))]
    p = Part(s, 10); yield p, [(None, strap(p, GRIP))]
def wrap_y(p, pal=GRIP): v = .50 + .13 * np.sin(p.z / .013 * 2 * np.pi + np.arctan2(p.x, -p.y)) + .10 * p.N[:, 2] + .04 * noise(p.P / .01, 51) - shade(p, .3, .2); return v, pal, np.full(len(v), .76, F), np.zeros(len(v), F)
def strap(p, pal):
    v = .50 + .10 * p.N[:, 2] + .06 * noise(p.P / .02, 52) + .02 * noise(p.P / .004, 53) + .17 * gauss(p.d, .0016) - .10 * gauss(p.d - .006, .0022) - shade(p, .3, .2); return v, pal, np.full(len(v), .74, F), np.zeros(len(v), F)


def deepwrought_greatsword(s):
    p = Part(s, 0); plum = marks(p.K, '#7a5069', '#a093a4') == 0; ax = np.abs(p.x); q = stone(p, .0); v = q[0] + .09 * p.half * step(0, .01, ax) + .10 * (p.t - .4) + .07 * step(.86, .97, p.t); v -= .05 * step(.22, .02, p.t)
    # the shadow the pale faces throw on their own inner step
    u = stone(p, -.03, PLUM, .6); yield p, [(None, (v, *q[1:])), (plum, (u[0] - .03, *u[1:]))]
    p = Part(s, 1); q = stone(p, .04, DEEP, .55, .45); v = q[0] - .22 * (1 - p.ao) - .09 * step(.35, .0, p.t) + .11 * gauss(p.x, .0014) * step(.30, .36, p.t) + .05 * p.half; yield p, [(None, (v, *q[1:]))]
    p = Part(s, 2); q = stone(p, .0); yield p, [(None, (q[0] + .09 * p.N[:, 2] + .06 * step(.55, 1., np.abs(p.x) / .255) - .10 * step(.30, .10, np.abs(p.x) / .255), *q[1:]))]
    p = Part(s, 3, 7); yield p, [(None, stone(p, .02, DEEP, .7, .45))]
    p = Part(s, 4, 5); yield p, [(None, brass(p))]
    p = Part(s, 6); yield p, [(None, wrap(p, GRAYHIDE, .024, 1, 1, .88, .16, bump=.15))]
    p = Part(s, 8); q = stone(p, .0); yield p, [(None, (q[0] + .07 * p.N[:, 2], *q[1:]))]
def brass(p):
    a = noise(p.P / .02, 61); v = .55 + 1.7 * lit(p) + .06 * p.half + .05 * a + .24 * broken(p, .5) * gauss(p.d, .0018) + .06 * step(.008, .002, p.d) - .16 * step(.6, 1., noise(p.P / .008, 62)) * (1 - p.al) - shade(p, .42, .26); return v, BRASS, .46 + .06 * a, np.full(len(v), .8, F)
def deepwrought_shield(s):
    p = Part(s, 0, 1, 2, 3); x = p.x - .09; plum = marks(p.K, '#7a5069', '#a093a4') == 0; back = p.N[:, 1] > .1; j = np.minimum(np.abs(x), np.abs(p.z + .03)); q = stone(p); v = q[0] + .10 * p.N[:, 2] - .05 * (x > 0) + .05 * (p.z / .37)
    E = s.E; flat = Part(s, 0, 1, 2, 3); flat.d, _, _, flat.along = edge_distance(p.P, s.C[p.i], E[E[:, 6] > 40]); flat.dc = edge_distance(p.P, s.C[p.i], E[E[:, 6] < -40], False)[0]      # inside a panel only true cuts count, not the bends of the model
    face = stone(flat, .0, PLUM, .35, .45); g = np.hypot(x / .23, (p.z - .02) / .33); vf = face[0] - 1.35 * lit(p) - .035 * facet(p) + 1.35 * .10 * (p.N @ np.array([-.42, -.30, .60], F)) - .05 * (x > 0) + .10 * (p.z / .37) - .11 * step(.30, .06, g) - .11 * gauss(flat.dc, .009) - .05 * step(.030, .006, j)
    vb = .37 + .06 * noise(p.P / .05, 63) + .03 * noise(P3(p.x / .02, p.z / .006), 64) - .10 * gauss(x + .09, .03) * step(.13, .08, np.abs(p.z)) - .08 * gauss(x - .11, .035) * step(.11, .06, np.abs(p.z)) + .12 * gauss(p.d, .003) - .5 * shade(p)
    yield p, [(None, (v, *q[1:])), (plum & ~back, (vf, *face[1:])), (plum & back, (vb, PLUM, np.full(len(v), .66, F), np.full(len(v), .4, F)))]
    p = Part(s, 4); q = stone(p, -.10, DEEP, .3, .4); yield p, [(None, (q[0] - .15 * (1 - p.ao), *q[1:]))]
    p = Part(s, 5); yield p, [(None, brass(p))]
    p = Part(s, 6); yield p, [(None, wrap_y(p, GRAYHIDE))]
    p = Part(s, 7); yield p, [(None, strap(p, GRAYHIDE))]


def wood(p, seed, base=0., twist=0., round_=None, deep=1.):
    """Old pale heartwood: grain that runs with the stem, honey in the grain and the laps, lighter where hands and air have worn it. Matte."""
    th, R = round_ or spine(p.P); R0 = np.median(R); th = th + twist * p.z; c, d = np.cos(th) * R0, np.sin(th) * R0; w = noise(P3(c / .02, d / .02, p.z / .10 + seed), 71); g = noise(P3(c / .0065 + .7 * w, d / .0065, p.z / .24 + seed), 72); f = noise(P3(c / .0028, d / .0028, p.z / .13 + seed), 73)
    v = .55 + base + lit(p, .13) + .075 * deep * g + .028 * f + .05 * w - .11 * step(.45, .85, g + .35 * w) * -1 * .3 - .13 * deep * step(-.35, -.90, g + .3 * w) + .11 * gauss(p.d, .0022) - .12 * gauss(p.dc, .004) - shade(p, .50, .30); return v, WOOD, .72 - .05 * g + .08 * (1 - p.al), np.zeros(len(v), F)
def inner(p, o, bins=26):
    """How far a point of stem p lies toward the other stem o, across the opening: 1 on the inmost line, 0 in the middle, -1 outside."""
    b = np.linspace(p.z.min(), p.z.max(), bins + 1); m = (b[1:] + b[:-1]) / 2
    def mid(q): return np.array([[(q.P[k, a].min() + q.P[k, a].max()) / 2 for a in (0, 1)] if (k := (q.z >= u) & (q.z <= v)).any() else [np.nan] * 2 for u, v in zip(b, b[1:])])
    c, e = mid(p), mid(o); w = np.nanmean(e - c, 0); w /= np.hypot(*w); at = np.stack([np.interp(p.z, m, c[:, a]) for a in (0, 1)], 1); s = (p.P[:, :2] - at) @ w; h = np.array([np.abs(s[(p.z >= u) & (p.z <= v)]).max() for u, v in zip(b, b[1:])]); return s / np.interp(p.z, m, h)


def firstwood_staff(s):
    p = Part(s, 0); q = wood(p, 1., -.075, 2.2, deep=1.6); hand = step(.11, .03, np.abs(p.z - .02)); foot = step(.10, .0, p.t); yield p, [(None, (q[0] - .05 * hand - .12 * foot, q[1], q[2] - .14 * hand, q[3]))]
    for k in (1, 2): p = Part(s, k); q = wood(p, 3. + k, .0, 5.); a = inner(p, Part(s, 3 - k)); seam = step(.42, .72, a) * step(.02, .10, p.t) * step(1., .95, p.t); yield p, [(None, (q[0] + .07 * step(.35, .8, p.t) - .07 * step(.25, .0, p.t) - .24 * seam, *q[1:]))]
    # the golden line that grew inside the opening: the palest thing on the staff
    p = Part(s, 3, 4) if (s.Z == 3).any() else Part(s, 4); yield p, [(None, (.82 + .08 * p.N[:, 2] + .03 * noise(P3(p.z / .05, p.z * 0, p.k), 83) + .10 * gauss(p.d, .0014) - .22 * step(.55, .2, p.al), DAWN, np.full(len(p.i), .42, F), np.full(len(p.i), .50, F)))]
    p = Part(s, 5); q = wood(p, 9., .035, 7.); yield p, [(None, q)]
    z = [k for k in (6, 7, 8) if (s.Z == k).any()]; p = Part(s, *z); f = noise(p.P / .02, 81); rib = gauss(p.d, .0016); v = .56 + lit(p, .16) + .16 * p.t + .05 * f + .20 * rib - .8 * shade(p, .30, .16); yield p, [(None, (v, LEAF, np.full(len(v), .68, F), np.zeros(len(v), F)))]


def run(W, GLB, name):
    t0 = time.time(); s = Item(W, name); lab = np.zeros((s.n, 3), F); R = np.full(s.n, .7, F); M = np.zeros(s.n, F); done = np.zeros(s.n, bool); soft = None
    for p, coats in globals()[name](s):
        for on, (v, pal, r, m) in coats:
            on = np.ones(len(p.i), F) if on is None else on.astype(F); q = p.i; lab[q] += on[:, None] * (tone(v, pal) - lab[q]); R[q] += on * (r - R[q]); M[q] += on * (m - M[q])
        done[p.i] = True
    assert done.all(), f'{name}: parts without paint {np.unique(s.Z[~done])}'
    S = SIZE; k = s.mask.shape[0] // S; o = np.zeros((*s.mask.shape, 5), F); o[s.mask] = np.concatenate([to_lin(unoklab(lab)), R[:, None].clip(.12, 1), M[:, None]], 1); q = shrink(pad(*grow(o, s.mask, 6)), k); I = lambda a: Image.fromarray((a[::-1].clip(0, 1) * 255 + .5).astype(np.uint8)); png = lambda im: (lambda b: (im.save(b, 'PNG', optimize=True), b.getvalue())[1])(io.BytesIO())
    c = to_srgb(q[..., :3]); ro, me = q[..., 3], q[..., 4]; a = np.where(me > .4, 1 - .5 * ro, .5 * ro); out = os.path.join(H, 'out'); os.makedirs(out, exist_ok=True); I(np.concatenate([c, a[..., None]], 2)).save(f'{out}/{name}_packed.png', optimize=True); orm = I(np.stack([me * 0 + 1, ro, me], 2)); n = finish.put(f'{GLB}/{name}.glb', f'{W}/{name}_uv.npy', f'{out}/{name}.glb', png(I(c)), png(orm.resize((q.shape[1] // 2, q.shape[0] // 2), 1))); print(name, q.shape[:2], round(time.time() - t0, 1), 's  GPU vertices', n, flush=True)
if __name__ == '__main__':
    for n in sys.argv[3:]: run(sys.argv[1], sys.argv[2], n)
