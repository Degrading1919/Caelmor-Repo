"""Brushwork for hide, fleece, fur, cloth, horn: the ways of painting them. Colors, wear and every placed mark stay in each set's art file, so no two sets share a look."""
from kit import *
full = lambda p, x: np.full(len(p.i), x, F)


def hide(p, pal, base=0., grain=1., crease=1., rub=1., stitch=False, r=.72, grad=.12):
    """Worked hide: broad cloudy tone, soft creases across the pull, rubbed pale at the edges, dark in the folds."""
    big = p.brush(.060, .050, 3); w = noise(P3(p.u / .05, p.v / .05, p.k), 6); cr = np.abs(noise(P3(p.u / .080 + .25 * w, p.v / .022 + .35 * w, p.k), 7)); pores = noise(p.P / .0032, 9)
    v = .52 + base + grad * (.45 - p.t) + .08 * p.N[:, 2] + .045 * big - crease * .055 * step(.10, .0, cr) * step(-.2, .6, w) + crease * .030 * gauss(cr - .16, .05) * step(-.2, .6, w) + grain * .014 * pores
    v += rub * p.fade * (.13 * gauss(p.d, .0022) * (.55 + .45 * step(-.6, .4, big)) + .035 * step(.012, .004, p.d)) - .11 * gauss(p.dc, .0026)
    if stitch: a = p.along / .0105; a = a - np.floor(a); v += p.fade * (-.10 * gauss(p.d - .0088, .0012) + .20 * gauss(p.d - .0088, .0013) * step(.12, .22, a) * step(.72, .62, a))
    return v - shade(p, .36, .26), pal, np.maximum(full(p, r) + .05 * big, .55), full(p, 0)
def quilted(s, p, pal, base=0., stitch=.10, r=.80):
    """The puffed panels the model builds: light on each cushion, a stitched dark valley, puckers pulled into it. The valley is read from the model's own darker color."""
    K = s.K[p.i]; l = np.sqrt(K.max(1).clip(0)); q = np.zeros(len(l), F)
    for i in np.unique(s.C[p.i]): e = s.C[p.i] == i; q[e] = l[e] / max(np.percentile(l[e], 85), 1e-4)
    low = step(.96, .66, q); big = p.brush(.05, .05, 3); pk = noise(P3(p.u / .006, p.v / .006, p.k), 12); fold = noise(P3(p.u / .018, p.v / .012, p.k), 13); core = step(.66, 1., low); dash = step(-.05, .25, noise(P3((p.u + p.v) / .0060, (p.u - p.v) / .0060, p.k), 14))
    v = .56 + base + .08 * p.N[:, 2] + .035 * big - .20 * low + .06 * low * (1 - core) * step(-.2, .7, fold) - .05 * core + stitch * .5 * core * dash * step(.80, .95, low) + .012 * pk + .05 * p.fade * gauss(p.d, .003) - shade(p, .26, .22)
    return v, pal, full(p, r) + .06 * low, full(p, 0)
def fleece(p, pal, base=0., curl=.0085):
    """Tight curls: small rounded tufts, each lit from above and dark beneath, grouped in uneven clumps."""
    j = P3(noise(p.P / .014, 21), noise(p.P / .014, 22), noise(p.P / .014, 23)) * .0030; d, b, rnd, vec = cells((p.P + j) / curl, 24); clump = noise(p.P / .022, 25); up = vec[:, 2] / np.linalg.norm(vec, axis=1).clip(1e-5) * -1 if np.ndim(vec) == 2 and vec.shape[1] == 3 else 0 * d
    v = .58 + base + .13 * p.N[:, 2] + .07 * clump + .055 * (rnd - .5) - .23 * step(.22, .0, b) + .05 * step(.55, .15, d) + .035 * up + .015 * noise(p.P / .0022, 26); return v - shade(p, .30, .24), pal, full(p, .97), full(p, 0)
def fur(p, pal, base=0., long=.030, down=(0., 0., -1.), ends=.6, seed=31):
    """Combed fur: locks lying along one direction, dark roots and pale tips, never single hairs."""
    a = np.array(down, F); a = a - p.N * (p.N @ a)[:, None]; a /= np.linalg.norm(a, axis=1)[:, None].clip(1e-4); g = np.cross(p.N, a); x, y = (p.P * g).sum(1), (p.P * a).sum(1); w = noise(p.P / .030, seed); lock = noise(P3(x / .0075 + .6 * w, y / long, p.k + w * .2), seed + 1); fine = noise(P3(x / .0028, y / (long * .6), p.k), seed + 2); tip = noise(P3(x / .010, y / (long * .7) + .7 * lock, p.k), seed + 3)
    v = .52 + base + .10 * p.N[:, 2] + .085 * lock + .040 * fine + .06 * w + ends * .10 * step(.15, .9, tip) - .09 * step(-.25, -.9, tip); return v - shade(p, .32, .24), pal, full(p, .93), full(p, 0)
def cloth(p, pal, base=0., weave=.0024, folds=.6, across=.050, seed=41, r=.93, slub=1.):
    """Plain cloth: long soft folds that open downward, a quiet weave, darker at the hem."""
    w = noise(P3(p.u / .11, p.v / .22, p.k), seed); f = np.sin(2 * np.pi * (p.u / across + .55 * w)) * (.45 + .55 * step(-.4, .5, noise(P3(p.u / .10, p.v / .16, p.k), seed + 1))); thread = noise(P3(p.u / weave, p.v / (weave * 4), p.k), seed + 2) + noise(P3(p.u / (weave * 4), p.v / weave, p.k), seed + 3)
    v = .52 + base + .09 * p.N[:, 2] + .070 * folds * f + .035 * p.brush(.06, .07, seed + 4) + slub * .015 * thread + .06 * p.fade * gauss(p.d, .0022) - .05 * p.fade * gauss(p.d - .009, .0016); return v - shade(p, .36, .26), pal, full(p, r), full(p, 0)
def horn(p, pal, base=0.):
    """Horn or bone: long bands, polished where fingers go, darker at the ends."""
    b = noise(P3(p.u / .010, p.v / .006, p.k), 51); return .56 + base + .16 * p.N[:, 2] + .07 * b + .10 * gauss(p.d, .0016) * p.fade - shade(p, .26, .18), pal, full(p, .50), full(p, 0)
def metal(p, pal, base=0., r=.52, m=.7):
    b = p.brush(.02, .02, 3); base = base - .24 * (p.back if p.name != 'round' else 0); m = m * (1 - .7 * p.back) if p.name != 'round' else m; return .52 + base + .14 * p.N[:, 2] + .05 * b + p.fade * .16 * gauss(p.d, .0014) - shade(p, .3, .2), pal, full(p, r) + .04 * b, full(p, 1.) * m
def wear(mask, pal, v=.6, r=.9):
    """A second color laid over by a mask(s, p): dust, soot, bleaching, a lining."""
    return lambda s, p, c: [(mask(s, p).clip(0, 1), (v + .7 * (c[0] - .5), pal, full(p, r), full(p, 0)), [])]
def tips(s, p, amt=.30):
    """0..1 from root to tip of each clump, read from the model's own lighter tips."""
    K = s.K[p.i]; l = np.sqrt(K.max(1).clip(0)); lo, hi = np.percentile(l, 8), np.percentile(l, 97); return amt * (((l - lo) / max(hi - lo, 1e-4)).clip(0, 1) - .45)
def bristles(s, ids, pal, center, out=.8, base=0., seed=61):
    """Stiff single tufts, each its own part: dark at the root, pale and split at the tip. Yields one plate for all of them."""
    p = Plate(s, list(ids), BODY, None, 'round'); c = s.C[p.i]; v = np.zeros(len(c), F); q0 = np.array(center, F)
    for i in np.unique(c):
        e = c == i; P = p.P[e]; d = P.mean(0) - q0; d[2] = -abs(np.hypot(d[0], d[1])) * out; d /= np.linalg.norm(d); f = P @ d; f = (f - f.min()) / max(np.ptp(f), 1e-5); g = np.cross(d, p.N[e].mean(0)); g /= max(np.linalg.norm(g), 1e-5); x = P @ g; v[e] = .28 + .42 * step(0, .9, f) + .12 * (((i * .618) % 1) - .5) + .10 * np.sin(x / .0024 + i) * (.4 + .6 * f) + .05 * noise(P / .006, seed)
    return p, [(None, (v + base + .07 * p.N[:, 2] - shade(p, .22, .14), pal, full(p, .88), full(p, 0)), [])]
def cut_edge(pal, w=.0055, v=.56):
    """The pale core of thick hide where it was cut."""
    return wear(lambda s, p: .85 * p.fade * step(w, w * .55, p.d + .0012 * noise(p.P / .010, 66)), pal, v, .86)
def line_at(s, p, pts, w, sy, col, v=.60, r=.86, m=0., amt=.9):
    """A brushed line laid on the cloth, seen from the front (sy -1) or behind (sy 1). pts: (x, z, width 0..1) in the armor's own space, already sampled closely."""
    q = np.array(pts, F); P = p.P; near_ = (P[:, 0] > q[:, 0].min() - .02) & (P[:, 0] < q[:, 0].max() + .02) & (P[:, 2] > q[:, 1].min() - .02) & (P[:, 2] < q[:, 1].max() + .02) & (p.N[:, 1] * sy > .12); k = np.zeros(len(P), F); i = np.nonzero(near_)[0]
    for a in np.array_split(i, max(1, len(i) // 40000)):
        if not len(a): continue
        A, B = q[:-1], q[1:]; e = B[:, :2] - A[:, :2]; x = P[a][:, None, [0, 2]] - A[None, :, :2]; t = ((x * e).sum(2) / (e * e).sum(1).clip(1e-9)).clip(0, 1); d = np.sqrt(((x - t[..., None] * e) ** 2).sum(2)); ww = w * (A[:, 2] + t * (B[:, 2] - A[:, 2])); k[a] = step(.0007, -.0007, (d - ww).min(1))
    n = noise(P / .012, 71) + .5 * noise(P / .004, 72); return [(k * amt * step(-1.25, -.75, n), (v + .05 * n + .07 * p.N[:, 2] - shade(p, .30, .20), col, full(p, r), full(p, m)), [])]
def swirl(c, h, flip=1, turns=1.2):
    """The stag's breath: a long rising stem that curls over into a hook, with one short branch. c: center (x, z), h: height."""
    t = np.linspace(0, 1, 26); a, b, d = np.array([-.12, -.60]), np.array([.34, -.34]), np.array([.17, .20]); stem = [(1 - u) ** 2 * a + 2 * u * (1 - u) * b + u * u * d for u in t]; ang = np.linspace(0, 2 * np.pi * turns * .62, 30); rad = np.linspace(.17, .055, 30); curl = [np.array([rad[i] * np.cos(ang[i]), .20 + rad[i] * np.sin(ang[i])]) for i in range(30)]
    main = [(*q, .25 + .75 * np.sin(np.pi * min(1, (k + 2) / 46)) ** .8) for k, q in enumerate(stem + curl[1:])]; a, b, d = np.array([.10, -.33]), np.array([.02, -.06]), np.array([-.17, -.04]); br = [(*((1 - u) ** 2 * a + 2 * u * (1 - u) * b + u * u * d), .75 * (1 - u) + .08) for u in np.linspace(0, 1, 16)]
    f = lambda L: [(c[0] + flip * h * x, c[1] + h * z, ww) for x, z, ww in L]; return f(main), f(br)
