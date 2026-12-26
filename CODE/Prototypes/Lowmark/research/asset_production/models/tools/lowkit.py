# Low-poly twin of concepts/tools/kit.py. A concept script that says `from kit import *` is run against
# this module instead, so the game mesh is built from the same authored numbers as the sheet, with far
# fewer triangles: curves keep only the points that change the outline, round shapes lose hidden sides,
# painted-only marks are recorded instead of modelled. TUNE (items/tune.py) adjusts single items by hand.
import math, re, sys, os
from mathutils import Vector, Matrix
import amk
TAU = 2 * math.pi; CUR = None; ITEMS = []; TUNE = {}; SRC = None      # SRC: the concept kit module, for its colours
GRIP = .0208      # largest wrapped radius the hands close round
PAINTED = {'flute', 'rust', 'scratch', 'grain', 'dimple', 'verdigris', 'ripple', 'rune', 'mark', 'marks', 'speck', 'fleck', 'glint'}


# Pale metals keep their bevels readable: how far the highlight may go toward white, and a light shift for the flats.
PALE = {'stillsilver': (.60, -.08), 'dawnmetal': (.45, -.10)}
def blend(a, b, t): return '#%02x%02x%02x' % tuple(round(int(a[i:i + 2], 16) * (1 - t) + int(b[i:i + 2], 16) * t) for i in (1, 3, 5))
def T(k, d): return CUR.tune.get(k, d)
def start(name):
    global CUR
    CUR = amk.Item(name, name.replace('_', ' ').capitalize(), '', 'iron'); CUR.tune = {**TUNE.get('*', {}), **TUNE.get(name, {})}; CUR.ops, CUR.painted, CUR.seen, CUR.proxies = [], [], [], {}; CUR.name_ = name; ITEMS.append(CUR); return CUR
def reset(): pass
def path(s, n=7, tol=None):
    """Concept path text (cm) to points (m); curves become as few points as the tolerance allows."""
    out = []; tol = tol or T('tol', .0022)
    for c, a in re.findall(r'([MLCQ])([^MLCQ]*)', s):
        P = [Vector((float(x) / 100, float(y) / 100)) for x, y in re.findall(r'(-?[\d.]+),(-?[\d.]+)', a)]
        if c in 'ML': out += P
        else:
            k = 3 if c == 'C' else 2
            for i in range(0, len(P), k): q = [out[-1]] + P[i:i + k]; out += rdp([bez(q, j / 24) for j in range(25)], tol)[1:]
    if (out[0] - out[-1]).length < 1e-5: out.pop()
    return out
def bez(P, t):
    P = [Vector(p) for p in P]
    while len(P) > 1: P = [a.lerp(b, t) for a, b in zip(P, P[1:])]
    return P[0]
def keep(rows, tol):
    """Indices of the rows (tuples of numbers or vectors) that linear interpolation cannot replace."""
    def dev(a, b, i): f = (i - a) / (b - a); return max((Vector(p).lerp(Vector(q), f) - Vector(x)).length for p, q, x in zip(rows[a], rows[b], rows[i]))
    def go(a, b):
        if b - a < 2: return []
        # position along the row spacing is not uniform, so test the closest point on the chord instead of equal fractions
        best = max(range(a + 1, b), key=lambda i: near(a, b, i)); return go(a, best) + [best] + go(best, b) if near(a, b, best) > tol else []
    def near(a, b, i):
        def d(p, q, x): p, q, x = Vector(p), Vector(q), Vector(x); L = q - p; f = max(0, min(1, (x - p).dot(L) / L.length_squared)) if L.length_squared > 1e-12 else 0; return (p + L * f - x).length
        return max(d(p, q, x) for p, q, x in zip(rows[a], rows[b], rows[i]))
    return [0] + go(0, len(rows) - 1) + [len(rows) - 1]
def rdp(P, tol): return [P[i] for i in keep([(p,) for p in P], tol)]
def close_rdp(P, tol):
    """Closed outline, starting from its two farthest points."""
    if len(P) < 5: return P
    a = max(range(len(P)), key=lambda i: (P[i] - P[0]).length); return rdp(P[:a + 1], tol)[:-1] + rdp(P[a:] + P[:1], tol)[:-1]


def mat(m):
    """Concept material name to (zone, ramp, light shift)."""
    base = m.split('.')[0]; sh = .30 if m.endswith('.edge') else 0; K = SRC
    if base in K.METALS:
        if not CUR.seen: CUR.family = base
        CUR.seen.append(base); r = K.METALS[base][:4]; pale = PALE.get(base)
        if pale: r = (*r[:3], blend(r[2], r[3], pale[0])); return ('dark', (r[0], r[0], r[1], r[2]), 0) if m.endswith('.dark') else ('metal', r, pale[1] + (.08 if sh else 0))
        return ('dark', (r[0], r[0], r[1], r[2]), 0) if m.endswith('.dark') else ('metal', (r[1], r[2], r[3], r[3]) if sh else r, .10 if sh else 0)
    r = K.RAMPS[base]
    z = 'wood' if base in K.WOODS else 'wrap' if base in ('rawhide', 'brownleather', 'navyleather', 'bonehide', 'reed', 'wool', 'peathide', 'umberleather', 'charwire', 'greyhide', 'ivory', 'string') else 'accent'
    return z, ((r[0], r[0], r[1], r[2]) if m.endswith('.dark') else (r[1], r[2], r[3], r[3]) if sh else r), (.1 if sh else 0) + {'glass': -.17, 'glassedge': -.14}.get(base, 0)
def skip(name): return name in T('drop', ())
def kw(m, name): z, r, sh = mat(m); return dict(role=z, ramp=r, shift=sh, name=name)


class Vert:
    def __init__(s, v): s.co = v
class Proxy:                                       # lets a concept script move what it has made so far
    def __init__(s, o): s.o, s.data = o, s
    name = property(lambda s: s.o.name if isinstance(s.o, Plate) else s.o['name'])
    vertices = property(lambda s: [Vert(v) for v in s.o['v']])
    def transform(s, M):
        if isinstance(s.o, Plate): s.o.M = M @ s.o.M if s.o.M else M
        else: s.o['v'] = [M @ v for v in s.o['v']]
amk.Item.objects = property(lambda s: [s.proxies.setdefault(id(o), Proxy(o)) for o in sorted(s.ops + s.parts, key=lambda o: o.n if isinstance(o, Plate) else o['n'])])
class Plate:
    M = None
    def __init__(s, **k): s.__dict__.update(k); s.holes = []; amk.STAMP += 1; s.n = amk.STAMP
def despike(P):
    """Remove points where an outline doubles back along itself."""
    i = 0
    while i < len(P) and len(P) > 4:
        a, p, b = P[i - 1], P[i], P[(i + 1) % len(P)]; u, v = p - a, b - p
        if u.length < 1e-6 or v.length > 1e-6 and u.normalized().dot(v.normalized()) < -.999: P = P[:i] + P[i + 1:]; i = 0
        else: i += 1
    return P
def plate(name, outline, m, th=.012, edge=.0015, bev=.012, y=0, r=.004, n=7, top=None, tone=None, sharp=26, **_):
    if skip(name): return Plate(P=[])
    P = path(outline) if isinstance(outline, str) else [Vector(p) for p in outline]; P = close_rdp(despike(P), T('tol', .0022)); big = T('round', .0075)
    if r >= big:                                   # large corner radii survive as one chamfer
        Q = []
        for i, p in enumerate(P):
            a, b = P[i - 1] - p, P[(i + 1) % len(P)] - p; ang = math.degrees(math.pi - a.angle(b, math.pi))
            if ang > 40: d = min(r * .75, a.length * .35, b.length * .35); Q += [p + a.normalized() * d, p + b.normalized() * d]
            else: Q.append(p)
        P = Q
    p = Plate(name=name, P=P, th=th, edge=edge, bev=bev, y=y, kw=kw(m, name)); CUR.ops.append(p); return p
def cut(o, outline, grow=.006, n=7, depth=.2, **_): o.holes.append(close_rdp(path(outline) if isinstance(outline, str) else [Vector(p) for p in outline], T('tol', .0022))); return o
def flush(it):
    global CUR
    CUR = it
    for p in it.ops:
        if not p.P: continue
        f = lambda v: v if callable(v) else (lambda q: v)
        th, eg, bv = f(p.th), f(p.edge), f(p.bev); lim = T('min_rim', .0021)
        q = [(a.x, a.y, bv(a), eg(a) if eg(a) > lim else 0.) for a in p.P]
        g = it.plate(q, (lambda x, z: th(Vector((x, z)))) if callable(p.th) else p.th, y=p.y, holes=[[tuple(v) for v in h] for h in p.holes], **p.kw)
        if p.M: g['v'] = [p.M @ v for v in g['v']]
    it.ops = []


def thin(rings, sides=None, tol=None, loop=False):
    """Drop rings and sides that do not shape the outline."""
    tol = tol or T('tol', .0022); R = [[Vector(p) for p in r] for r in rings]; m = len(R[0]); c = [sum(r, Vector()) / m for r in R]; rad = max((p - q).length for r, q in zip(R, c) for p in r)
    if m > 8 or sides:
        want = sides or (3 if rad < .0035 else 4 if rad < .008 else 6 if rad < .03 else 8)
        if want < m:
            ix = [round(j * m / want) % m for j in range(want)]; g = 1 + (1 / math.cos(math.pi / want) - 1) * T('grow', .22); R = [[q + (r[i] - q) * g for i in ix] for r, q in zip(R, c)]
    if loop and len(R) > 14: w_ = max((a - b).length for a in c for b in c); q = max(6 if w_ < .025 else 8, min(16, round(max((a - b).length for a in c for b in c) / .035))); R = [R[round(i * len(R) / q)] for i in range(q)]
    k = keep(R, tol); R = [R[i] for i in k]
    for e in (0, -1) if not loop else ():
        q = sum(R[e], Vector()) / len(R[e])
        if len(R) > 2 and max((p - q).length for p in R[e]) < .0028: R[e] = [q]
    return R
def loft(name, rings, m, sharp=32, closed=False, tone=None, sides=None, **_):
    if skip(name) or name in PAINTED: CUR.painted.append(name); return
    big = max((Vector(p) - Vector(rings[0][0])).length for r in rings for p in r)
    if name == 'rivet':
        a, b = (sum((Vector(p) for p in r), Vector()) / len(r) for r in (rings[0], rings[-1])); w = max((Vector(p) - a).length for p in rings[0]); dome(a + (b - a) * .25, b - a, w * 1.05, (b - a).length * .8, m); return
    R = thin(rings, sides or T('sides', {}).get(name), min(T('tol', .0022), big * .06) if name != 'ivory' else .0004, closed); vt = [tone(p) for r in R for p in r] if tone else None
    CUR.loft(R, vtone=vt, closed=closed, smooth=max(sharp, 24), node='string' if m == 'string' else '', **kw(m, name)); return CUR.parts[-1]


def fin(name, P, up, dn, th, m, k=.45, n=12, ridge=False, e=.0010, cm=True, **_):
    if skip(name) or name in PAINTED: CUR.painted.append(name); return
    g = lambda q: q if callable(q) else (lambda t: q); up, dn, th = g(up), g(dn), g(th); P = [Vector(p) / 100 for p in P] if cm else [Vector(p) for p in P]; row = []
    for i in range(33):
        t = i / 32; c = bez(P, t); d = (bez(P, min(1, t + .01)) - bez(P, max(0, t - .01))).normalized(); q = Vector((-d.y, d.x)); u, w, y = up(t), dn(t), th(t); row.append((c + q * u, c - q * w, Vector((c.x, c.y, y)), c, q, max(u, 0), max(w, 0), max(y, .0008)))
    ix = keep([(r[0], r[1]) for r in row], T('fin_tol', .0030)); rings = []; wide = max(r[5] + r[6] for r in row); dia = ridge or wide < T('fin_dia', .036)
    for i in ix:
        _, _, _, c, q, u, w, y = row[i]
        if i == 32 and u + w < .006: rings.append([(c.x, 0, c.y)]); continue
        S = [(u, 0), (0, -y), (-w, 0), (0, y)] if dia else [(u, 0), (u * k, -y), (-w * k, -y), (-w, 0), (-w * k, y), (u * k, y)]
        rings.append([(c.x + q.x * a, b, c.y + q.y * a) for a, b in S])
    ns = 4 if dia else 6; lit = [.16, -.02, -.02, .16] if dia else [.30, 0, .16, .16, 0, .30]; o = kw(m, name)
    f = [lit[j] for _ in rings[1:] for j in range(ns)] + [0] * ((len(rings[0]) > 2) + (len(rings[-1]) > 2)); CUR.loft(rings, tone=f, smooth=22, **o)


def ring(rx, ry, z, x=0, n=12, sq=2., tilt=0, ph=0): return SRC.ring(rx, ry, z, x, n, sq, tilt, ph)
def octa(hx, hy, z, x=0, c=.30, tilt=0): return SRC.octa(hx, hy, z, x, c, tilt)
def _stack(name, rings, m, sharp):
    if skip(name): return
    R = [[Vector(p) for p in r] for r in rings]; tol = T('block_tol', .0016); R = [R[i] for i in keep(R, tol)]
    if T('sides', {}).get(name) == 4: R = [[(r[i] + r[i + 1]) / 2 * 1 for i in (7, 1, 3, 5)] if False else [Vector(((r[6].x if s < 0 else r[2].x), (r[0].y if t < 0 else r[4].y), r[0].z)) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for r in R]
    CUR.loft(R, smooth=sharp, **kw(m, name))
def block(name, st, m, c=.30, x=0, tilt=0, sharp=24, **_): _stack(name, [octa(a / 100, b / 100, z / 100, x / 100 if not callable(x) else x(z) / 100, c, tilt) for z, a, b in st], m, sharp)
def slab_x(name, st, m, z=0, c=.30, sharp=24, lean=0, **_):
    rings = []
    for s in st: x, a, b = s[:3]; dz = s[3] if len(s) > 3 else 0; rings.append([(x / 100 + lean * u, v, (z + dz) / 100 + u) for u, v, _ in octa(a / 100, b / 100, 0, 0, c)])
    _stack(name, rings, m, sharp)
def haft(z0, z1, r, wood, bend=0., twist=0., knots=0, taper=.0, straight=(-14, 14), n=30, sides=14, gr=None, **_):
    s1 = straight[1]; cx = lambda z: bend * math.sin(max(0, min(1, (z - s1) / max(1, z1 - s1))) * math.pi) / 100; S = T('haft_sides', 6); rings = []; vt = []
    zs = [z0 + (z1 - z0) * i / 40 for i in range(41)]; zs = [zs[i] for i in keep([(Vector((cx(z) * 1.0, z / 100)),) for z in zs], .0025)]
    if twist and T('twist_rings', 2): zs = sorted(set(zs) | {s1 + (z1 - s1) * i / T('twist_rings', 2) for i in range(1, T('twist_rings', 2))} | {s1})
    if gr: zs = sorted(set(zs) | {straight[0] - 3.5, straight[0], s1, s1 + 3.5} & {z for z in (straight[0] - 3.5, straight[0], s1, s1 + 3.5) if z0 < z < z1})
    if knots: zs = sorted(set(zs) | {s1 + (z1 - s1) * f for f in (.3, .42, .54)})
    for z in zs:
        R = r / 100 * (1 - taper * (z - z0) / (z1 - z0)) * (1.10 if twist else 1.04); R = R if not gr else gr / 100 + (R - gr / 100) * min(1, max(straight[0] - z, z - s1, 0) / 3.5); k = 1 + (.12 if knots and abs((z - s1) / (z1 - s1) - .42) < .01 else 0); free = max(0, min(1, (z - s1) / 6))
        for j in range(S): a = (j + .5) / S * TAU + twist * free * (z - s1) * .30; rings.append((cx(z) + R * 1.08 * k * math.cos(a), R * .96 * k * math.sin(a), z / 100)); vt.append(.10 * math.sin(a * 2) if twist else 0)
    CUR.loft([rings[i:i + S] for i in range(0, len(rings), S)], smooth=50 if S < 8 else 40, vtone=vt, **kw(wood, 'haft')); return cx
def wrap(z0, z1, r, m, pitch=2.2, bulge=.28, style='strap', x=0, **_):
    q = kw(m, 'grip_wrap'); grip = z1 - z0 > 6; R = min((r + bulge * .9) / 100, GRIP / 1.05) if grip and abs(z0 + z1) < 60 and not x else (r + bulge) / 100 * 1.08; e = min(.6, (z1 - z0) * .2); q['name'] = 'grip_wrap' if grip else 'binding'
    zs = (z0, z0 + e, z1 - e, z1) if grip else (z0, z1); k = (.93, 1, 1, .93) if grip else (1, 1); S = 8 if grip and T('round_grip', False) else 6
    CUR.tube([(x / 100, z / 100) for z in zs], [(R * f * 1.05, R * f) for f in k], n=S, smooth=62, cap=(True, True) if not grip else (False, False), vtone=[(-.16 if i in (0, len(zs) - 1) else .03) for i in range(len(zs)) for _ in range(S)] if grip else None, **q)
def cord(A, B, m, r=.32, sag=0., **_):
    if skip('lacing'): return
    a, b = Vector(A) / 100, Vector(B) / 100; d = (b - a).normalized(); out = Vector((0, math.copysign(1, a.y + b.y), 0)); w = d.cross(out).normalized(); h = r / 100 * 1.25; e = (b - a) * .06
    # a lace is a three-sided ridge: two lit faces, the hidden underside left out
    v = [a + w * h, a - w * h, b - w * h, b + w * h, a + e + out * h, b - e + out * h]; f = [[1, 2, 5, 4], [3, 0, 4, 5], [0, 1, 4], [2, 3, 5]]
    if (v[2] - v[1]).cross(v[4] - v[1]).dot(out) < 0: f = [q[::-1] for q in f]
    CUR.add(v, f, closed=False, smooth=70, tone=.06, **kw(m, 'lacing'))
def cross_lace(x, z, w, h, y, m, r=.32, **_):
    for s in (-1, 1): cord((x - w, s * y, z - h), (x + w, s * y, z + h), m, r); cord((x - w, s * (y + r * .5), z + h), (x + w, s * (y + r * .5), z - h), m, r)
def dome(c, out, r, h, m, name='rivet'):
    """A five-sided rivet head standing on a surface."""
    out = Vector(out).normalized(); u = out.cross(Vector((0, 0, 1)) if abs(out.z) < .9 else Vector((1, 0, 0))).normalized(); w = out.cross(u); c = Vector(c); n = T('rivet_sides', 5)
    CUR.add([c + (u * math.cos(a) + w * math.sin(a)) * r for a in [j / n * TAU for j in range(n)]] + [c + out * h], [[j, (j + 1) % n, n] for j in range(n)], closed=False, smooth=80, tone=.12, **kw(m, name))
def rivet(x, z, y, m, r=.85, **_):
    if skip('rivet'): return
    for s in (-1, 1): dome((x / 100, s * (y - .05) / 100, z / 100), (0, s, 0), r * 1.1 / 100, r * .62 / 100, m)
def decal(name, outline, m, y, th=.0012, n=7, r=0, **_):
    """Painted marks are listed for the texture stage. Family accents stay as flat colour patches so the zone can be recoloured."""
    base = m.split('.')[0]
    if base not in T('patches', ('brand', 'seam', 'enamel', 'ember', 'innerlight', 'riverglass', 'bogrust', 'brass')) or skip(name): CUR.painted.append(name); return
    from mathutils.geometry import delaunay_2d_cdt
    P = close_rdp(path(outline, tol=.003) if isinstance(outline, str) else [Vector(p) for p in outline], .003); k = kw(m, name); a = sum(p.x * q.y - q.x * p.y for p, q in zip(P, P[1:] + P[:1]))
    if a < 0: P = P[::-1]
    R = delaunay_2d_cdt(P, [(i, (i + 1) % len(P)) for i in range(len(P))], [], 1, 1e-7); tri = [[R[3][i][0] for i in t] for t in R[2]]; yy = y if not callable(y) else y(0); d = yy + .0010
    for s in (-1, 1): CUR.add([(p.x, s * d, p.y) for p in P], [t if s < 0 else t[::-1] for t in tri], closed=False, ao=.3, tone=.08, **k)
def stroke(name, P, w, m, y, n=12, taper=True, **_):
    base = m.split('.')[0]
    if m.endswith('.dark') or base not in T('patches', ('seam', 'ember', 'innerlight', 'bogrust')) or skip(name): CUR.painted.append(name); return
    w *= T('stroke_w', 1.35); P = [Vector(p) / 100 for p in P]; rows = []; f = y if callable(y) else (lambda t: y)
    for i in range(25):
        t = i / 24; c = bez(P, t); d = (bez(P, min(1, t + .01)) - bez(P, max(0, t - .01))).normalized(); q = Vector((-d.y, d.x)) * w / 2 * (max(.05, math.sin(math.pi * t) ** .6) if taper else 1); rows.append((c + q, c - q, t))
    ix = keep([(r[0], r[1]) for r in rows], .0022); k = kw(m, name)
    for s in (-1, 1):
        v = [(p.x, s * (f(rows[i][2]) + .0010), p.y) for i in ix for p in rows[i][:2]]; F = [[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(len(ix) - 1)]
        CUR.add(v, F if s < 0 else [q[::-1] for q in F], closed=False, ao=.3, tone=.08, **k)
def ngon_rivets(name, rings): pass
def finish(*a, **k): raise NotImplementedError('concept calls finish() directly')
def tri_count(c): return 0
def render(*a, **k): pass
def save(*a, **k): pass
def fit_z(before, z, kx, kz):
    """Scale the parts added since `before` about the haft at height z (cm)."""
    X = Matrix.Translation((0, 0, z / 100)) @ Matrix.Diagonal((kx, kx, kz, 1)) @ Matrix.Translation((0, 0, -z / 100))
    for o in CUR.objects:
        if o not in before: o.data.transform(X)
