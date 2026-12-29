"""Armor textures, step 2 (plain Python): paint one reviewed piece in layers and write its maps.
py paint_armor.py <work folder> <size> <piece> [piece ...]        e.g. ../../../.work/tex/st 0 steel_legs_male   (size 0 = the art file's own size)

Layers, bottom to top:  1 foundation (recipes.py, one recipe per named plate)   2 placed marks (the art file, steel.py: every mark is put where it is by hand)
3 detail, optional: <layers>/<piece>_detail.png, grey, .5 = no change (room for generated surface detail later)   4 hand paint, optional: <layers>/<piece>_hand.png, RGBA over everything."""
import sys, os, json, time, io, importlib
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from recipes import *; import finish
HERE = os.path.dirname(os.path.abspath(__file__)); GLB = os.environ.get('GLB') or os.path.join(HERE, '..', '..', 'benchmarks', 'glb')      # GLB=<folder>: paint an approved copy while the working files are being edited


def chains(E, lim):
    """Group hard outer edges that touch, per part. Returns the row numbers, the group of each, and each end point's key."""
    ix = np.nonzero((E[:, 6] > lim) & (E[:, 8] > 0))[0]; key = lambda r, a: (int(r[7]), *np.round(r[a:a + 3], 4)); par = {}
    def f(a):
        while par.setdefault(a, a) != a: par[a] = par[par[a]]; a = par[a]
        return a
    ends = [(key(E[i], 0), key(E[i], 3)) for i in ix]
    for a, b in ends: par[f(a)] = f(b)
    return ix, [f(a) for a, _ in ends], ends
def tidy(E, lim, shortest=.045):
    """Drop stray hard edges: a lone crease shorter than this on a larger part would be painted as a blot."""
    ix, g, _ = chains(E, lim); L = np.linalg.norm(E[ix, :3] - E[ix, 3:6], axis=1); tot = {}
    for k, l in zip(g, L): tot[k] = tot.get(k, 0) + l
    big = {}
    for i, l in zip(ix, L): big[E[i, 7]] = big.get(E[i, 7], 0) + l
    keep = np.ones(len(E), bool); keep[[i for i, k in zip(ix, g) if tot[k] < shortest and big[E[i, 7]] > .25]] = False; return E[keep]
def loose(P, C, E):
    """Distance to the nearest open end of a hard edge, where a crease melts into the plate and its paint must melt too."""
    _, _, ends = chains(E, 14); n = {}
    for a, b in ends: n[a] = n.get(a, 0) + 1; n[b] = n.get(b, 0) + 1
    D = np.full(len(P), 1., F)
    for c in np.unique(C):
        v = np.array([k[1:] for k, m in n.items() if m == 1 and k[0] == c], F).reshape(-1, 3); ix = np.nonzero(C == c)[0]
        for q in v: D[ix] = np.minimum(D[ix], np.sqrt(((P[ix] - q) ** 2).sum(1)))
    return D


class Piece:
    def __init__(s, W, name):
        z = np.load(f'{W}/{name}.npz'); s.name = name; s.set, s.slot, s.body = name.split('_'); s.parts = json.loads(str(z['parts'])); s.mask = z['mask']; s.P, s.N, s.K = z['P'], z['N'], z['K']; s.C = z['C'].astype(int); w = getattr(importlib.import_module(s.set), 'WOMAN', {}).get(s.slot) if s.body == 'female' else None; edges = z['edges'].copy(); s.C = np.vectorize(w)(s.C) if w else s.C; edges[:, 7] = np.vectorize(w)(edges[:, 7].astype(int)) if w and len(edges) else edges[:, 7]; s.ao, s.al = z['ao_s'].clip(0, 1), z['ao_l'].clip(0, 1); s.E = E = tidy(edges, 14); s.free = loose(s.P, s.C, E); s.n = len(s.P); s.d, _, _, s.along = edge_distance(s.P, s.C, E[E[:, 6] > 14]); s.dc = edge_distance(s.P, s.C, E[E[:, 6] < -9], False)[0]
        s.navy = s.K[:, 2] / s.K[:, 0].clip(1e-4) > 1.72
class Line:
    """A limb's centre line: straight, fitted through one or more closed parts."""
    def __init__(s, P, axis=None):
        m = P.mean(0); a = axis if axis is not None else np.linalg.eigh(np.cov((P - m).T))[1][:, 2]; a = a / np.linalg.norm(a); s.a = a if a[2] < 0 else -a; s.m = m
def limb(P):      # centre by height, so a bulge at the back does not tilt it
    z = P[:, 2]; b = np.linspace(z.min(), z.max(), 9); c = [(P[(z >= lo) & (z <= hi)].min(0) + P[(z >= lo) & (z <= hi)].max(0)) / 2 for lo, hi in zip(b, b[1:]) if ((z >= lo) & (z <= hi)).any()]; c = np.array(c); d = np.polyfit(c[:, 2], c[:, :2], 1); l = Line(P, np.array([-d[0, 0], -d[0, 1], -1.])); l.m = np.array([*(d[0] * z.mean() + d[1]), z.mean()]); return l
class Plate:
    """One plate's own space. u across and v down in metres, b -1..1 across, t 0..1 down, d to a hard edge, dc to an inner step, dr to the centre ridge, reach 0..1 toward the plate's far point."""
    def __init__(p, s, ids, line, face=None, name='plate', mid=False):
        p.i = i = np.nonzero(np.isin(s.C, ids))[0]; p.k = ids[0]; p.name = name; p.P, p.N, p.d, p.dc, p.along, p.ao, p.al, p.navy = s.P[i], s.N[i], s.d[i], s.dc[i], s.along[i], s.ao[i], s.al[i], s.navy[i]
        f = np.array([0, -1., 0]) if face is None else np.array(face, float); a = line.a; f = f - a * (f @ a); f /= np.linalg.norm(f); r = np.cross(a, f)
        def uv(q): w = q - line.m; h = w @ a; w = w - h[:, None] * a; return np.arctan2(w @ r, w @ f), h, np.hypot(w @ r, w @ f)
        th, h, R = uv(p.P); p.R = np.median(R); mid = np.angle(np.exp(1j * th).mean()) if face is None and name != 'round' else 0.; p.mid = mid; th = np.angle(np.exp(1j * (th - mid))); p.u = th * p.R; p.v = h - h.min(); p.h = np.ptp(h); p.t = p.v / p.h; p.w = np.percentile(np.abs(p.u), 99.5); p.b = p.u / p.w; p.reach = p.t; p.dr = np.full(len(i), 1., F); p.fade = step(0., .05, s.free[i]); p.back = p.N @ f < 0
        E = s.E[np.isin(s.E[:, 7].astype(int), ids) & (s.E[:, 6] > 14) & (s.E[:, 8] > 0)]
        if len(E): ta, ha, _ = uv(E[:, :3]); tb, hb, _ = uv(E[:, 3:6]); ta, tb = (np.angle(np.exp(1j * (x - mid))) * p.R / p.w for x in (ta, tb)); gm = (np.abs(ta) < .16) & (np.abs(tb) < .16) & (np.abs(ha - hb) > 2.0 * np.abs(ta - tb) * p.w); gm = (np.abs(E[:, 0]) < .004) & (np.abs(E[:, 3]) < .004) if mid else gm; g = E[gm]; X = s.E[np.isin(s.E[:, 7].astype(int), ids) & (s.E[:, 6] > 0) & (s.E[:, 8] > 0) & (np.abs(s.E[:, 0]) < .004) & (np.abs(s.E[:, 3]) < .004)] if mid else g; g = X; p.dr = edge_distance(p.P, np.zeros(len(i), int), np.concatenate([g[:, :7], g[:, 7:8] * 0, g[:, 8:]], 1))[0] if len(g) else p.dr; p.fade = step(0., .05, s.free[i])
        if len(E) and len(g) and len(g) < len(E): p.d = edge_distance(p.P, np.zeros(len(i), int), np.concatenate([E[~gm][:, :7], E[~gm][:, 7:8] * 0, E[~gm][:, 8:]], 1))[0]
    def brush(p, across, down, seed): return noise(P3(p.u / across, p.v / down, p.k * 3.7), seed) + .4 * noise(P3(p.u / across * 2.3, p.v / down * 2.3, p.k * 5.1), seed + 1)


def stroke(p, m, pts, w, wob=1.):
    """0..1 mask of a tapering brush stroke through points given as (across -1..1, down 0..1), width in mm."""
    q = np.array(pts, F) * (p.w, p.h); best = np.zeros(len(p.i), F); ln = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; wx = p.u + wob * .0012 * noise(P3(p.u / .02, p.v / .02, m), 31); wy = p.v + wob * .0012 * noise(P3(p.u / .02, p.v / .02, m), 32)
    for a, b, l0, l1 in zip(q, q[1:], ln, ln[1:]): e = b - a; t = (((wx - a[0]) * e[0] + (wy - a[1]) * e[1]) / max(e @ e, 1e-12)).clip(0, 1); d = np.hypot(wx - a[0] - t * e[0], wy - a[1] - t * e[1]); s = (l0 + t * (l1 - l0)) / ln[-1]; hw = w / 2000 * 1.35 * np.sin(np.pi * (s * .9 + .05)) ** .6; best = np.maximum(best, step(1.5, .25, d / np.maximum(hw, 1e-6)))
    return best * ~p.back if p.name != 'round' else best
def place(p, v, r, marks):
    """The placed layer. kinds: light (rubbed bright), dark (settled grime), cut (thin score with a lit lower lip), dent (soft hollow), glow (large soft lift), dusk (large soft fall)."""
    for m, (kind, amt, w, *pts) in enumerate(marks):
        w = w * 1.7 if kind == 'cut' else w; k = stroke(p, m, pts, w) if kind in ('light', 'dark', 'cut') else None
        if kind == 'light': k = k * step(-.9, .7, noise(P3(p.u / .006, p.v / .012, m), 41) + .5 * noise(P3(p.u / .0025, p.v / .02, m), 42)); v = v + .10 * amt * k; r = r - .06 * amt * k
        elif kind == 'dark': v = v - .13 * amt * k; r = r + .10 * amt * k
        elif kind == 'cut': lo = stroke(p, m, [(x, y + .0011 / p.h) for x, y in pts], w); v = v - .17 * amt * k + .10 * amt * (lo * (1 - k)); r = r + .1 * k
        else:
            c = np.array(pts[0], F) * (p.w, p.h); g = np.exp(-(((p.u - c[0]) ** 2 + (p.v - c[1]) ** 2) / (w / 1000) ** 2)) * (~p.back if p.name != 'round' else 1)
            if kind == 'dent': g = np.exp(-(((p.u - c[0]) ** 2 + (p.v - c[1]) ** 2) / (w * 1.5 / 1000) ** 2)) * (~p.back); up = (p.v - c[1]) / (w / 1000); v = v - .022 * amt * g + .075 * amt * g * up
            else: v = v + (.10 if kind == 'glow' else -.10) * amt * g
    return v, r


def run(W, S, name):
    t0 = time.time(); s = Piece(W, name); art = importlib.import_module(s.set); S = S or art.SIZE[s.slot]; lab = np.zeros((s.n, 3), F); R = np.full(s.n, .7, F); M = np.zeros(s.n, F); base = np.zeros((s.n, 3), F); done = np.zeros(s.n, bool)
    det = lambda k, mode: (lambda f: np.asarray(Image.open(f).convert(mode).resize(s.mask.shape[::-1], 1), F)[::-1][s.mask] / 255 if os.path.exists(f) else None)(os.path.join(HERE, 'layers', f'{name}_{k}.png')); D, H = det('detail', 'L'), det('hand', 'RGBA')
    for p, coats in art.plates(s):
        # coats: [(which texels or None, tone, palette, roughness, metal, marks)]
        for on, (v, pal, r, m), marks in coats:
            on = np.ones(len(p.i), F) if on is None else on.astype(F); q_ = p.i; w_ = on[:, None]; v2, r2 = place(p, v, r, marks); base[q_] += w_ * (tone(v, pal) - base[q_])
            if D is not None: v2 = v2 + (D[p.i] - .5)
            lab[q_] += w_ * (tone(v2, pal) - lab[q_]); R[q_] += on * (r2 - R[q_]); M[q_] += on * (m - M[q_])
        done[p.i] = True
    assert done.all(), f'{name}: parts without a recipe {np.unique(s.C[~done])}'
    rgb = unoklab(lab)
    if H is not None: rgb = rgb + (H[:, :3] - rgb) * H[:, 3:]
    k = s.mask.shape[0] // S; bake = lambda a: (lambda o: (o.__setitem__(s.mask, a), grow(o, s.mask, 6))[1])(np.zeros((*s.mask.shape, a.shape[1]), F)); I = lambda a: Image.fromarray((a[::-1].clip(0, 1) * 255 + .5).astype(np.uint8)); small = lambda a: (lambda f: shrink(pad(*f), k))(bake(a))
    q = small(np.concatenate([to_lin(rgb), R[:, None].clip(.12, 1), M[:, None]], 1)); c = to_srgb(q[..., :3]); ro, me = q[..., 3], q[..., 4]; a = np.where(me > .4, 1 - .5 * ro, .5 * ro); out = os.path.join(HERE, 'out'); os.makedirs(out, exist_ok=True); png = lambda im: (lambda b: (im.save(b, 'PNG', optimize=True), b.getvalue())[1])(io.BytesIO())
    packed, col, orm = I(np.concatenate([c, a[..., None]], 2)), I(c), I(np.stack([me * 0 + 1, ro, me], 2)); packed.save(f'{out}/{name}_packed.png', optimize=True); I(to_srgb(small(to_lin(unoklab(base))))).save(f'{out}/{name}_foundation.png', optimize=True)
    n = finish.put(f'{GLB}/{name}.glb', f'{W}/{name}_uv.npy', f'{out}/{name}.glb', png(col), png(orm.resize((S // 2, S // 2), 1)))
    T = os.path.join(W, '..', 'smp'); finish.put(f'{GLB}/{name}.glb', f'{W}/{name}_uv.npy', f'{T}/{name}.glb', strip=True); col.save(f'{T}/{name}_c{S}.png'); packed.save(f'{T}/{name}_p{S}.png'); orm.save(f'{T}/{name}_r{S}.png')
    goal = getattr(art, 'TARGET', ('open steel', '#929ca5')); ids = art.HIDE_IDS if hasattr(art, 'HIDE_IDS') else art.STEEL_IDS; st = np.isin(s.C, ids[s.slot]) & (s.al > .6) & (~s.navy if ids is not getattr(art, 'HIDE_IDS', 0) else s.K[:, 0] < .1)
    print(name, round(time.time() - t0, 1), 's  GPU vertices', n, goal[0], 'mean Lab', oklab(rgb[st]).mean(0).round(3).tolist(), 'standard', oklab(hexc(goal[1])[None])[0].round(3).tolist(), flush=True)


if __name__ == '__main__':
    for n in sys.argv[3:]: run(sys.argv[1], int(sys.argv[2]), n)
