# A layered skirt as one stepped shell. Complete layers on top of each other tear through one another over a raised knee, because the cloth shears there more than any gap between them can hold.
# Here every place on the skirt belongs only to its topmost layer; layers meet in a small step, and nothing lies underneath that could come through.
import math
from collections import defaultdict
from mathutils import Vector, geometry
from plate import soft, clamp, mix

K = .0035          # metres per degree in the flat plan

def outline(a0, a1, top, hem, n=8, m=10, cols=None):
    """The edge of one layer in the flat plan: down one side, along the hem, up the other. a0, a1: angle by share of the height; hem: height by share round."""
    f = lambda a: a if callable(a) else (lambda t: a)
    a0, a1 = f(a0), f(a1); cs = cols or [i / m for i in range(1, m)]
    return [(a0(i / n), mix(top, hem(0.), i / n)) for i in range(n + 1)] + [(mix(a0(1.), a1(1.), s), hem(s)) for s in cs] + [(a1(i / n), mix(top, hem(1.), i / n)) for i in range(n, -1, -1)]

def ring(hem, top, n=48, pts=None):
    """The same for a layer that goes all the way round. hem: height by angle; pts: use these angles instead of n even ones."""
    q = sorted(pts) if pts else [-180 + 360 * i / n for i in range(n)]; e = [a - 360 for a in q if a > 140] + list(q) + [a + 360 for a in q if a < -140]
    return [(e[0], top)] + [(a, hem((a + 180) % 360 - 180)) for a in e] + [(e[-1], top)]

def inside(p, P):
    r = False
    for (x0, y0), (x1, y1) in zip(P, P[1:] + P[:1]):
        if (y0 > p[1]) != (y1 > p[1]) and p[0] < (x1 - x0) * (p[1] - y0) / (y1 - y0) + x0: r = not r
    return r

def gap(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]; q = dx * dx + dy * dy; t = clamp(((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / q) if q > 1e-12 else 0.
    return math.hypot(a[0] + dx * t - p[0], a[1] + dy * t - p[1])

def shell(it, C, w, top, layers, step=(7.5, .052), inner=None, inner_ramp=None, inner_to=.62, seg_=.05, smooth=40, under=None):
    """C(angle, height, offset): the bare surface. w(point): weights of a place on it. layers, from the inside out, are dicts:
    name, path (from `outline` or `ring`), off(height), ramp; optional rim (width), rim_side (its width along steep edges), rim_ramp, rise (of the rim), wall_ramp (color of the step at its edge), relief(angle, height), plain (flat planes: no points besides those of path and lines), lines (creases, lists of (angle, height)), smooth.
    inner(height): offset of the inside, which reaches up to inner_to. Over a raised knee the skirt folds and shows it, so it has the color of the cloth. under(angle, height): the same where it also depends on the angle."""
    lo = -180 * K; hi = 180 * K; L = []
    for l in layers:
        P = [(a * K, z) for a, z in l['path']]; cop = [d * 360 * K for d in (-1, 0, 1) if max(x for x, _ in P) + d * 360 * K > lo and min(x for x, _ in P) + d * 360 * K < hi]
        L.append(dict(l, P=P, D=cop, S=[[(a * K, z) for a, z in s] for s in l.get('lines', ())]))
    wide = lambda x, z: max(.0004, (C(x / K + .5, z, 0.) - C(x / K - .5, z, 0.)).length) / K          # metres round per metre in the plan
    seg = []
    def add(a, b, plain=False):
        if max(a[0], b[0]) < lo - .02 or min(a[0], b[0]) > hi + .02: return
        n = 1 if plain else max(1, math.ceil(math.hypot(b[0] - a[0], b[1] - a[1]) / seg_)); q = [(mix(a[0], b[0], i / n), mix(a[1], b[1], i / n)) for i in range(n + 1)]; seg.extend(zip(q, q[1:]))
    for l in L:
        P = l['P']; e = list(zip(P, P[1:])); rw = l.get('rim', 0.); l['edge'] = e
        if rw:          # the inner line of the rim: every edge moved inward by its width
            area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1])); sg = 1 if area > 0 else -1; N = []
            for a, b in e:
                k = wide(*a); d = Vector(((b[0] - a[0]) * k, b[1] - a[1])); N.append(Vector((-d.y, d.x)).normalized() * sg if d.length > 1e-9 else (N[-1] if N else Vector((0, 1))))
            I = []; l['ws'] = ws = [l.get('rim_side', rw) if abs(b[1] - a[1]) > 2 * abs(b[0] - a[0]) * wide(*a) else rw for a, b in e]
            for i, p in enumerate(P):
                i0, i1 = max(0, i - 1), min(i, len(N) - 1); n0, n1 = N[i0], N[i1]; x = n0.x * n1.y - n0.y * n1.x
                if abs(x) < .15: m = n0 + n1; m = m / max(.18, m.length_squared) * (ws[i0] + ws[i1])
                else: m = Vector((ws[i0] * n1.y - ws[i1] * n0.y, ws[i1] * n0.x - ws[i0] * n1.x)) / x; m = m * min(1., 3 * max(ws[i0], ws[i1]) / m.length)
                I.append((p[0] + m.x / wide(*p), p[1] + m.y))
            l['I'] = [(I[0][0], top)] + [q for q in I if q[1] < top - .004] + [(I[-1][0], top)]
        for d in l['D']:
            for a, b in e: add((a[0] + d, a[1]), (b[0] + d, b[1]), l.get('plain'))
            if rw:
                for a, b in zip(l['I'], l['I'][1:]): add((a[0] + d, a[1]), (b[0] + d, b[1]))
            for s in l['S']:
                for a, b in zip(s, s[1:]): add((a[0] + d, a[1]), (b[0] + d, b[1]), l.get('plain'))
    zm = min(z for l in L for _, z in l['P']) - .02; da, dz = step[0] * K, step[1]; nx, nz = round(360 * K / da), math.ceil((top - zm) / dz)
    fr = [((lo, zm), (lo, top)), ((hi, zm), (hi, top)), ((lo, top), (hi, top))]
    for a, b in fr: add(a, b)
    V, E, idx = [], [], {}
    def vid(p):
        k = (round(p[0] / .0012), round(p[1] / .0012))
        if k not in idx: idx[k] = len(V); V.append(Vector(p))
        return idx[k]
    for a, b in seg:
        i, j = vid(a), vid(b)
        if i != j: E.append((i, j))
    for j in range(1, nz):
        for i in range(nx + 1):
            p = (lo + (i + .5 * (j % 2)) * da, top - j * dz)
            if any(l.get('plain') and any(inside((p[0] - d, p[1]), l['P']) for d in l['D']) for l in L): continue
            if lo + .01 < p[0] < hi - .01 and p[1] > zm and all(gap(p, a, b) > .30 * dz for a, b in seg if abs(a[0] - p[0]) < .06 and abs(a[1] - p[1]) < .06): vid(p)
    v, _, F, *_ = geometry.delaunay_2d_cdt(V, E, [], 0, 1e-5); G = []
    for t in F:
        c = sum((v[i] for i in t), Vector((0, 0))) / 3; g = None
        if lo < c.x < hi and c.y < top and abs((v[t[1]] - v[t[0]]).cross(v[t[2]] - v[t[0]])) > 1e-8:
            for n in range(len(L) - 1, -1, -1):
                l = L[n]; q = next(((c.x - d, c.y) for d in l['D'] if inside((c.x - d, c.y), l['P'])), None)
                if q:
                    k = wide(*q); g = (n, bool(l.get('rim')) and any(gap((q[0] * k, q[1]), (a[0] * k, a[1]), (b[0] * k, b[1])) < w_ for (a, b), w_ in zip(l['edge'], l['ws']))); break
        G.append(g)
    def off(g, p):
        l = L[g[0]]; a = (p.x / K + 180) % 360 - 180; return l['off'](p.y) + (l['relief'](a, p.y) if l.get('relief') else 0.) + (l.get('rise', .002) if g[1] else 0.)
    W = {}; memo = {}
    def bone(p):
        k = (round(p.x, 6), round(p.y, 6))
        if k not in memo: memo[k] = dict(sorted(w(C(p.x / K, p.y, 0.)).items(), key=lambda e: -e[1])[:4])
        return memo[k]
    def at(p, o): q = C(p.x / K, p.y, o); W[tuple(round(x, 5) for x in q)] = bone(p); return q
    def bind(p): return W.get(tuple(round(x, 5) for x in p)) or min(W.items(), key=lambda e: (Vector(e[0]) - p).length_squared)[1]
    axis = lambda p: Vector((p.x, p.y - .01, 0)); col = lambda g: L[g[0]].get('rim_ramp', L[g[0]]['ramp']) if g[1] else L[g[0]]['ramp']; edge = lambda g: L[g[0]].get('wall_ramp', col(g)); by = defaultdict(list)
    for t, g in zip(F, G):
        if g: by[g].append(t)
    for g, T in sorted(by.items()):
        ids = {i: k for k, i in enumerate(dict.fromkeys(i for t in T for i in t))}
        it.put([at(v[i], off(g, v[i])) for i in ids], [[ids[i] for i in (t if (v[t[1]] - v[t[0]]).cross(v[t[2]] - v[t[0]]) > 0 else t[::-1])] for t in T], 'wrap', bind, None, False, ramp=col(g), name=L[g[0]]['name'] + ('_rim' if g[1] else ''), smooth=L[g[0]].get('smooth', smooth), closed=False, tone=L[g[0]].get('tone', 0.))
    side = defaultdict(list)
    for t, g in zip(F, G):
        if g:
            for a, b in zip(t, (*t[1:], t[0])): side[(min(a, b), max(a, b))].append((g, sum((v[i] for i in t), Vector((0, 0))) / 3))
    walls = defaultdict(lambda: ([], [])); low = inner or (lambda z: min(l['off'](z) for l in L) - .006); lp = (lambda p: under((p.x / K + 180) % 360 - 180, p.y)) if under else (lambda p: low(p.y))
    def wall(r, P, d):
        vv, ff = walls[r]; n = len(vv); q = [n, n + 1, n + 2, n + 3]; e = [P[1] - P[0], P[2] - P[0], P[3] - P[0]]; m = e[0].cross(e[1]) + e[1].cross(e[2]); vv.extend(P); ff.append(q if m.dot(d) > 0 else q[::-1])
    for (i, j), T in side.items():
        p, q = v[i], v[j]
        if len(T) == 2:
            (g, a), (h, b) = T
            if g == h: continue
            A, B = [off(g, x) for x in (p, q)], [off(h, x) for x in (p, q)]; s = sum(A) - sum(B)
            if max(abs(x - y) for x, y in zip(A, B)) < .0004: continue
            if s < 0: g, h, a, b, A, B = h, g, b, a, B, A
            d = C(b.x / K, b.y, 0.) - C(a.x / K, a.y, 0.); wall(edge(g), [at(p, A[0]), at(q, A[1]), at(q, B[1]), at(p, B[0])], d)
        elif len(T) == 1 and (p + q).y / 2 < top - .003 and not (abs(p.x - q.x) < 1e-4 and min(abs(p.x - lo), abs(p.x - hi)) < 2e-3):
            g = T[0][0]; wall(edge(g), [at(p, off(g, p)), at(q, off(g, q)), at(q, lp(q)), at(p, lp(p))], Vector((0, 0, -1)))
    for r, (vv, ff) in walls.items(): it.put(vv, ff, 'wrap', bind, None, False, ramp=r, name='step', smooth=10, closed=False, tone=.05)
    T = [t for t, g in zip(F, G) if g and sum(v[i].y for i in t) / 3 < inner_to]
    if T:
        ids = {i: k for k, i in enumerate(dict.fromkeys(i for t in T for i in t))}
        it.put([at(v[i], lp(v[i])) for i in ids], [[ids[i] for i in (t[::-1] if (v[t[1]] - v[t[0]]).cross(v[t[2]] - v[t[0]]) > 0 else t)] for t in T], 'wrap', bind, None, False, ramp=inner_ramp or L[0]['ramp'], name='inside', smooth=60, closed=False, tone=.10)['ao'] = .15          # it shows when the cloth folds over a raised knee, so it must not carry the baked shade of a hidden side
    return bind

def tight(it, b, make, zones, covers, slim=None):
    """Trousers in several colors by height. make(name, ramp) adds a complete pair; of each only the faces between the two heights stay. zones: (ramp, from, to)."""
    for ramp, z0, z1 in zones:
        n = len(it.parts); make('trousers', ramp)
        for p in it.parts[n:]:
            keep = [i for i, q in enumerate(p['f']) if z0 <= sum(p['v'][k].z for k in q) / len(q) < z1 and max(p['v'][k].z for k in q) < zones[-1][2]]; p['tone'] = [p['tone'][i] for i in keep]; p['f'] = [p['f'][i] for i in keep]; p['ao'] = .2; p['tone'] = [x + .08 for x in p['tone']]
    it.clear(covers, only=('trousers',))
    if slim: thin(it, b, slim)

def thin(it, b, d):
    """Pull the trouser legs in by d(height) under a long skirt, so a raised thigh does not come through the cloth. They may go inside the body: the skin under a leg piece is taken away in the game. The middle seam stays where it is."""
    hj, kn, an = b.J['LeftUpLeg'], b.J['LeftLeg'], b.J['LeftFoot']
    for p in it.parts:
        if p['name'] != 'trousers' or p.get('thin'): continue
        p['thin'] = True
        for i, v in enumerate(p['v']):
            k = soft((hj.z + .10 - v.z) / .08) * soft((abs(v.x) - .012) / .045)
            if k <= 0: continue
            u, w = (hj, kn) if v.z > kn.z else (kn, an); t = max(0., min(1., (u.z - v.z) / (u.z - w.z))); c = Vector((mix(u.x, w.x, t) * (1 if v.x > 0 else -1), mix(u.y, w.y, t), v.z)); q = c - v
            p['v'][i] = v + q * min(.5, d(v.z) * k / max(q.length, 1e-4))
