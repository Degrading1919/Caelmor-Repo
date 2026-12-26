"""Hair and facial hair concepts, built from large tapered locks on the current heads.

Position on the head is (az, e, off): az 0 is the face, 90 the character's left, 180 the back. e 0 to 90 climbs from
9 cm below the crown to the crown; below 0 each unit drops 1.5 mm (nape about -45, chin about -75, shoulder about -110). off is mm off the skin.
"""
import sys, os, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bodies import *
import kit
from mathutils.bvhtree import BVHTree
kit.DAB = 1.
RAMPS.update({'hair_brown': ('#24130c', '#4a2a1a', '#74452b', '#b37a4e'), 'hair_auburn': ('#2e110a', '#64281a', '#954028', '#d0784a'), 'hair_dark': ('#0f0b0b', '#241b19', '#3d302c', '#75635a'),
 'hair_blond': ('#59401f', '#947038', '#c49c57', '#ecd193'), 'hair_grey': ('#3c3b3c', '#6c6a69', '#9b9895', '#d3d0ca'), 'hair_black': ('#0d0b0c', '#1b1718', '#302a2b', '#6d6362'),
 'skin': ('#6d3f2c', '#a56a4c', '#cf9370', '#eebd9a'), 'band': ('#1d120b', '#3f2819', '#6a4a30', '#a07a50')})
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(max(0., min(1., (x - a) / (b - a))))

class Head:
    def __init__(s, sex, tone='hair_brown'):
        s.b = Body(sex); s.sex = sex; s.T = BVHTree.FromPolygons(s.b.V, s.b.F); s.C = Vector((0, .0 if sex == 'male' else -.015, s.b.H - .09)); s.m = tone; s.R = random.Random(4); s.memo = {}
    def P(s, az, e):
        """Skin point and outward normal."""
        key = (round(az % 360, 1), round(e, 1))
        if key in s.memo: return s.memo[key]
        a = math.radians(az); h = Vector((math.sin(a), -math.cos(a), 0))
        if e >= 0: d = h * math.cos(math.radians(e)) + Vector((0, 0, math.sin(math.radians(e)))); o = s.C
        else: d = h; o = s.C + Vector((0, 0, e * .0015))
        far = .20 if e > -80 or abs((az + 180) % 360 - 180) < 50 or abs((az + 180) % 360 - 180) > 130 else .13
        q = s.T.ray_cast(o + d * far, -d); r = (q[0] - o).dot(d) if q[0] else .06
        if e < -70 and q[0] is None: r = .06
        if e < -95: r = max(r, .085)      # hair falls over the shoulders, never into the neck
        s.memo[key] = (o + d * r, d); return s.memo[key]
    def at(s, c):
        p, n = s.P(c[0], c[1]); 
        if len(c) > 3: n = (n + Vector((0, 0, 0))).normalized()
        return p + n * c[2] / 1000, n
    def skin(s): s.b.skin('head', 'skin', lambda v, g: g in ('Head', 'Neck') and v.z > s.b.H - .262)
    # --- parts ---
    def strand(s, C, w, t, seg=16, root=.55, tip=2.2, m=None, sway=0., world=False, crown=False):
        """One sculpted lock through control points. w and t are half width and height in cm. world=True takes metre points."""
        U = []; k = len(C) - 1; n = seg
        for i in range(n):
            u = i / (n - 1) * k; j = min(int(u), k - 1); f = u - j; g = lambda q: C[max(0, min(k, q))]
            U.append(tuple(.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3) for a, b, c, d in zip(g(j - 1), g(j), g(j + 1), g(j + 2))))
        if world: Q = [Vector(u) for u in U]; Nn = [(q - (s.C if crown else Vector((0, s.C.y, q.z)))).normalized() for q in Q]
        else:
            A = [s.at(u) for u in U]; Q = [a[0] for a in A]; Nn = [a[1] for a in A]
            for _ in range(2): Q = [Q[0]] + [Q[i - 1] * .25 + Q[i] * .5 + Q[i + 1] * .25 for i in range(1, n - 1)] + [Q[-1]]
        bm = bmesh.new(); L = bm.verts.layers.float.new('tone'); R = []; base = s.R.uniform(-.05, .05)
        S = ((-1, 0), (-.62, .66), (0, 1), (.62, .66), (1, 0), (.5, -.42), (-.5, -.42))
        for i, q in enumerate(Q):
            u = i / (n - 1); T_ = (Q[min(n - 1, i + 1)] - Q[max(0, i - 1)]).normalized(); Nx = (Nn[i] - T_ * Nn[i].dot(T_)); Nx = Nx.normalized() if Nx.length > .05 else T_.orthogonal().normalized(); B = T_.cross(Nx)
            k_ = (root + (1 - root) * sm(0, .38, u)) * max(.02, 1 - u ** tip); a = sway * math.sin(u * 3.1); B, Nx = B * math.cos(a) + Nx * math.sin(a), Nx * math.cos(a) - B * math.sin(a)
            r = []
            for x, y in S: v = bm.verts.new(q + B * (x * w * k_ / 100) + Nx * (y * t * k_ / 100)); v[L] = base - .16 * (1 - sm(0, .3, u)) + .10 * math.exp(-((u - .45) / .16) ** 2) * (y > .5) - .07 * (abs(x) == 1); r.append(v)
            R.append(r)
        for a, b in zip(R, R[1:]):
            for i in range(7): bm.faces.new((a[i], a[(i + 1) % 7], b[(i + 1) % 7], b[i]))
        bm.faces.new(R[0][::-1]); bm.faces.new(R[-1]); return finish(bm, 'lock', m or s.m, 62)
    def fan(s, A, B, n, w, t, jit=(3, 3, 2), vary=None, **k):
        """n locks morphing from control list A to control list B."""
        for i in range(n):
            f = i / max(1, n - 1); j = [s.R.uniform(-1, 1) for _ in range(3)]; q = s.R.uniform(.88, 1.12) * (vary[i % len(vary)] if vary else 1)
            s.strand([tuple(a + (b - a) * f + jj * d * (c / max(1, len(A) - 1)) for a, b, jj, d in zip(p, p2, j, jit)) for c, (p, p2) in enumerate(zip(A, B))], w * q, t * q, **k)
    def both(s, A, B, n, w, t, **k):
        s.fan(A, B, n, w, t, **k); s.fan([(-a[0], *a[1:]) for a in A], [(-a[0], *a[1:]) for a in B], n, w, t, **k)
    LINE = ((0, 40), (28, 38), (48, 27), (60, 16), (72, 10), (80, 13), (100, 10), (116, -12), (135, -34), (160, -44), (180, -46))
    def line(s, az, L=None):
        a = abs((az + 180) % 360 - 180); L = L or s.LINE
        for (x0, y0), (x1, y1) in zip(L, L[1:]):
            if a <= x1: return y0 + (y1 - y0) * sm(x0, x1, a) if x1 > x0 else y1
        return L[-1][1]
    def cap(s, th=6, L=None, top=0, side=None, m=None, cut=None, rows=16, cols=72, edge=.14, dark=0.):
        """Close-fitting hair mass inside the hairline, sinking into the skin at its edge."""
        bm = bmesh.new(); Q = bm.verts.layers.float.new('tone'); R = []
        for i in range(rows):
            u = i / (rows - 1); r = []
            for j in range(cols):
                az = j * 360 / cols; e0 = s.line(az, L); e1 = 89 if cut is None else cut(az); e = e0 + (e1 - e0) * u; h = -1.5 + (th + top * sm(30, 80, e) + (side(az, e) if side else 0)) * sm(0, edge, u) * (1 if cut is None else sm(0, edge, 1 - u))
                p, _ = s.at((az, e, h)); v = bm.verts.new(p); v[Q] = -.10 + dark + .05 * math.sin(az * .5); r.append(v)
            R.append(r)
        for a, b in zip(R, R[1:]):
            for i in range(cols): bm.faces.new((a[i], a[(i + 1) % cols], b[(i + 1) % cols], b[i]))
        if cut is None: bm.faces.new(R[-1])
        return finish(bm, 'cap', m or s.m, 60)
    def ball(s, c, r, m=None, sq=(1, 1, 1), tone=0., seg=10):
        bm = bmesh.new(); L = bm.verts.layers.float.new('tone'); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=7, radius=r)
        for v in bm.verts: v.co = Vector(c) + Vector((v.co.x * sq[0], v.co.y * sq[1], v.co.z * sq[2])); v[L] = tone
        return finish(bm, 'knot', m or s.m, 60)
    def curls(s, n, w, r, lo=None, hi=89, off=8, spread=1.):
        """Short hooked curls spread evenly inside the hairline."""
        for i in range(n):
            z = (i + .5) / n; az = (i * 137.508) % 360; e0 = s.line(az, lo) + 5; e = min(hi, e0 + (hi - e0) * (1 - math.sqrt(1 - z)) * 1.0 if False else e0 + (hi - e0) * (2 * math.asin(math.sqrt(z)) / math.pi)); q = s.R.uniform(0, TAU); g = s.R.uniform(.85, 1.15) * r; cx = 1 / max(.25, math.cos(math.radians(max(0, e))))
            s.strand([(az + g * math.cos(q + a) * cx * .55, e + g * math.sin(q + a) * .55, off + k) for a, k in ((0, 0), (1.3, 7), (2.7, 10), (4.0, 7), (5.0, 1))], w, w * .95, seg=9, root=.7, tip=3.)
    def coils(s, n, r, lo=None, off=8, hi=89):
        for i in range(n):
            z = (i + .5) / n; az = (i * 137.508) % 360; e0 = s.line(az, lo) + 2; e = e0 + (hi - e0) * (2 * math.asin(math.sqrt(z)) / math.pi); p, d = s.at((az, e, off * (.45 + .55 * sm(0, 18, e - e0)))); s.ball(p, r * s.R.uniform(.85, 1.15), tone=s.R.uniform(-.10, .06), seg=8)
    def braid(s, P, w, k, end=.5, tie=True, m=None):
        """Three-strand braid as alternating slanted lobes along metre points P."""
        P = [Vector(p) for p in P]; seg = [(b - a).length for a, b in zip(P, P[1:])]; tot = sum(seg)
        def pt(u):
            d = u * tot
            for a, b, l in zip(P, P[1:], seg):
                if d <= l or b is P[-1]: return a.lerp(b, min(1, d / l))
                d -= l
        for i in range(k):
            u = (i + .3) / (k + .4); c = pt(u); T_ = (pt(min(1, u + .02)) - pt(max(0, u - .02))).normalized(); Nn = Vector((c.x, c.y - s.C.y, 0)); Nn = (Nn - T_ * Nn.dot(T_)).normalized() if Nn.length > .01 else Vector((0, 1, 0)); B = T_.cross(Nn); q = 1 if i % 2 else -1; g = w / 100 * (1 - (1 - end) * u); st = tot / k
            a = c + B * (q * g * 1.0) - T_ * st * .75; b = c + B * (q * g * .55) + Nn * g * .55; d = c - B * (q * g * .35) + T_ * st * .8 + Nn * g * .1
            s.strand([a, b, d, d + T_ * st * .25 - B * (q * g * .3)], w * .78 * (1 - (1 - end) * u), w * .72 * (1 - (1 - end) * u), seg=8, root=.5, tip=3.5, world=True, m=m)
        e = P[-1]; T_ = (P[-1] - P[-2]).normalized()
        if tie: s.ball(e, w / 100 * end * .95, 'band', (1, 1, .7)); [s.strand([e + Vector((x * .004, y * .004, 0)), e + T_ * .020 + Vector((x * .006, y * .005, 0)), e + T_ * .046 + Vector((x * .001, 0, 0))], w * .42 * end + .12, w * .36 * end + .1, seg=8, world=True, m=m) for x, y in ((-1, 0), (1, 0), (0, 1), (0, -1))]
    def bun(s, c, r, n=7, ax=(0, 1, .2)):
        """Coiled knot: a ball wrapped by curved locks."""
        c = Vector(c); A = Vector(ax).normalized(); X = A.orthogonal().normalized(); Y = A.cross(X); s.ball(c, r * .88, tone=-.12, seg=14)
        for i in range(n):
            q = i * TAU / n; s.strand([c + (X * math.cos(q + a) + Y * math.sin(q + a)) * r * f + A * r * h for a, f, h in ((0, .75, -.62), (.35, 1.02, -.12), (.9, .86, .52), (1.6, .34, .93), (2.3, .05, .96))], r * 42, r * 26, seg=12, root=.7, tip=4, world=True) if False else s._wrap(c, A, X, Y, r, q, n)
    def _wrap(s, c, A, X, Y, r, q, n):
        pts = [c + (X * math.cos(q + a) + Y * math.sin(q + a)) * r * f + A * r * h for a, f, h in ((0, .75, -.62), (.35, 1.02, -.12), (.9, .86, .52), (1.6, .34, .93), (2.3, .05, .96))]; C0 = s.C; s.C = c; Q = s.strand(pts, r * 46, r * 24, seg=12, root=.75, tip=4, world=True); s.C = C0; return Q
    def w(s, x, y, d): return Vector((x / 100, s.C.y + y / 100, s.b.H - d / 100))     # cm from the head axis and below the crown

# --- shared builders -------------------------------------------------------
UNEVEN = (.8, 1.25, .7, 1.4, .95, 1.15, .75)
def crown_over(h, off=8, n=5, w=2.3, t=1.0, front=62, low=22, spread=58):
    """Broad locks from under the front sweep, over the crown and down the back, so no gap shows from behind."""
    for i in range(n):
        x = .8 * (-1 + 2 * i / (n - 1)) + h.R.uniform(-.06, .06); a = 180 - x * spread; P = [h.at((x * 80, front, -4))[0]]
        for y, z in ((-.40, 1.), (.05, 1.), (.55, 1.)): d = Vector((x * .62, y, z)).normalized(); q = h.T.ray_cast(h.C + d * .22, -d)[0]; P.append(q + d * (off + 3) / 1000)
        P += [h.at((a, 34, off + 1))[0], h.at((a - 7 * (1 if i % 2 else -1), low + h.R.uniform(-8, 8), off - 1))[0]]; h.strand(P, w * h.R.uniform(.85, 1.2), t, seg=18, root=.6, tip=3.5, world=True, crown=True)
def back_leads(h, end, off=15, w=3.0, t=1.15, L=((148, 164, 0), (216, 202, -8), (180, 186, 10))):
    """Three broad locks lying over the back, each leaning and ending differently."""
    for i, (a, b, d) in enumerate(L):
        o = off + 3 * (i == 2); h.strand([(a, 84, 4), (a, 64, 6 + o * .45), ((a * 2 + b) / 3, 40, o), (a + (b - a) * .3, 4, o + 4), (b, end * .45, o + 5), (b + (a - b) * .35, end * .78 + d * .4, o + 4), (b, end + d, off - 3)], w, t, seg=26, root=.5, tip=3.2)
def back_short(h, w=1.7, t=.9, off=6, n=11, low=-50):
    """Layered back and sides that stop at the nape."""
    h.fan([(70, 34, off + 2), (92, 20, off + 4), (108, 8, off)], [(290, 34, off + 2), (268, 20, off + 4), (252, 8, off)], 2, w, t)
    for r, (e0, e1, e2, e3, k) in enumerate(((80, 52, 14, -14, 2), (56, 24, -12, low, 0))):   # two long overlapping layers, tips turned alternately
        for i in range(n - k):
            f = (i + .5) / (n - k); a = 92 + 176 * f; c = 1 if (i + r) % 3 else -1; q = h.R.uniform(-6, 6); far = 116 + 128 * f; j = h.R.uniform(.9, 1.15)
            h.strand([(180 + (a - 180) * (.75 if r == 0 else .95), e0, off - 1), (a, e1 + q, off + 3), ((a + far) / 2 + 3 * c, e2 + q, off + 4), (far + 9 * c, max(low - 4, e3 + q), off - 1)], w * 1.12 * j, t * .95, seg=16, root=.6, tip=3.)
    crown_over(h, off + 8, low=2)
    return
    for e, k in ((62, 0), (36, 1), (8, 2)): h.fan([(84 if e > 10 else 116, e, off), (96 if e > 10 else 122, e - 22, off + 3), (104 if e > 10 else 128, max(low, e - 44), off - 2)], [(276 if e > 10 else 244, e, off), (264 if e > 10 else 238, e - 22, off + 3), (256 if e > 10 else 232, max(low, e - 44), off - 2)], n - k, w, t)
def long_back(h, end, n=11, w=1.9, t=1.0, off=8, spread=78, wave=0., rows=2):
    """Long mass falling behind the shoulders. end is an e value."""
    for r in range(rows):
        a = 180 - spread + r * 9; o = off + 7 * r
        P = lambda q: [(180 + (q - 180) * .8, 58, o), (q, 16, o + 4), (180 + (q - 180) * (.98 + wave * .05), -34, o + 5), (180 + (q - 180) * (.90 - wave * .06), end * .55 - 20, o + 6), (180 + (q - 180) * (.80 + wave * .05), end + 12 * r, o)]
        h.fan(P(a), P(360 - a), n - r, w, t, seg=20, tip=4., jit=(4, 5, 3), vary=UNEVEN[r:] + UNEVEN[:r])
    back_leads(h, end + 4, off + 7 * rows, w * 1.5, t * 1.05)
def side_front(h, end, az=62, w=1.7, t=1.0, off=10, n=3, part=0, wave=0):
    """Locks framing the face from a parting."""
    A = [(part + 3, 42, 0), (part + 12, 58, off + 1), (az - 14, 44, off + 5), (az + 4, 14, off + 6), (az + 6 + wave, end * .5, off + 5), (az + 8, end, off)]; B = [(part + 8, 80, off - 2), (part + 40, 74, off + 2), (az + 14, 48, off + 4), (az + 30, 12, off + 9), (az + 28 + wave, end * .5, off + 8), (az + 18, end - 4, off)]
    h.fan(A, B, n, w, t, seg=20, tip=4.5); m = lambda L: [(2 * part * (i < 2) - a[0], *a[1:]) for i, a in enumerate(L)]; h.fan(m(A), m(B), n, w, t, seg=20, tip=4.5)
def swept_top(h, a0, a1, lift=12, w=1.9, t=1.1, n=7, fall=26, turn=40, rows=2):
    """Top locks brushed across from one side to the other."""
    for r in range(rows): h.fan([(a0, 60 + r * 14, 5), (a0 + turn * .4, 66 + r * 8, lift + 4 * r), (a0 + turn, 44, lift), (a0 + turn * 1.15, fall, lift * .5)], [(a1, 60 + r * 14, 5), (a1 + turn * .4, 66 + r * 8, lift + 4 * r), (a1 + turn, 44, lift), (a1 + turn * 1.15, fall, lift * .5)], n - r, w, t, seg=16)
def gathered(h, to, n=22, off=2, w=1.7, t=.42, L=None, skip=0):
    """Hair combed tightly from the whole hairline to a gathering point (az, e)."""
    h.cap(6, L); c, _ = h.at((*to, 6)); n = int(n * 1.35)
    for i in range(n):
        az = (i + .5) * 360 / n; e = h.line(az, L) + 3; p0, n0 = h.at((az, e, -3)); C = h.C; pts = [p0]
        for f in (.33, .66, .92):
            d = ((p0 - C).normalized() * (1 - f) + (c - C).normalized() * f); 
            if d.length < .12: d = d + Vector((0, 0, .5))
            d.normalize(); q = h.T.ray_cast(C + d * .22, -d); pts.append((q[0] if q[0] else c) + d * (off + 2) / 1000)
        h.strand(pts, w, t, seg=14, root=.3, tip=5, world=True, crown=True)

# --- styles ----------------------------------------------------------------
def bald(h): pass
def cropped(h): h.cap(5, top=2, edge=.08); [h.fan([(a, e, 5), (a + 4, e - 9, 6), (a + 6, e - 17, 3)], [(a + 360 - 18, e, 5), (a + 346, e - 9, 6), (a + 348, e - 17, 3)], n, 1.0, .35, seg=8) for a, e, n in ((0, 80, 7), (9, 62, 15), (0, 46, 20))]
def short_swept(h): h.cap(5); back_short(h, 1.5, .7, 4, low=-46); swept_top(h, -46, 34, 13, 1.8, 1.0, 7, 36, 34)
def tousled(h):
    h.cap(8, top=4); back_short(h, 2.0, 1.15, 9, 10, -54); swept_top(h, -80, 24, 20, 2.1, 1.3, 7, 22, 48, 3)
    for a, e, d in ((-20, 74, 34), (25, 80, 40), (80, 70, 34), (140, 72, 30), (200, 74, -30), (-70, 66, -26)): h.strand([(a, e, 10), (a + d * .5, e - 16, 21), (a + d * .9, e - 32, 22), (a + d * 1.2, e - 48, 16)], 1.8, 1.0)
    h.both([(58, 34, 9), (72, 12, 14), (76, -12, 8)], [(80, 32, 9), (92, 10, 18), (100, -14, 16)], 3, 1.5, .9)
def side_part(h): h.cap(6); back_short(h, 1.6, .75, 5, low=-46); h.fan([(38, 58, 6), (10, 62, 16), (-26, 46, 15), (-54, 24, 6)], [(60, 74, 6), (-60, 80, 14), (-78, 44, 13), (-92, 16, 6)], 8, 1.9, .95, seg=16); h.fan([(38, 58, 6), (52, 42, 11), (66, 20, 6)], [(66, 76, 6), (84, 46, 12), (98, 16, 7)], 5, 1.7, .8)
def swept_back(h, end=-52, w=1.8): h.cap(6, top=2); crown_over(h, 16, 5, 2.4, 1., 62, 8, 44); h.fan([(100, 62, 6), (122, 20, 9), (148, end, 4)], [(260, 62, 6), (238, 20, 9), (212, end, 4)], 9, 1.8, .9, seg=16, tip=3.); h.fan([(-58, 26, 2), (-66, 44, 13), (-100, 48, 13), (-140, 10, 9), (-152, end, 4)], [(58, 26, 2), (66, 44, 13), (100, 48, 13), (140, 10, 9), (152, end, 4)], 2, w, .9); [h.fan([(-a, e, 1), (-a * 1.1, 66, o), (-180 + b, 60, o), (-180 + b * .8, 10, 9), (-180 + b * .7, end, 4)], [(a, e, 1), (a * 1.1, 66, o), (180 - b, 60, o), (180 - b * .8, 10, 9), (180 - b * .7, end, 4)], n, w, 1., seg=20, tip=3) if False else [h.strand([(x, h.line(x) + 1, 1), (x * 1.25, 62, o), (x * 1.9 if abs(x) < 60 else x * 1.5, 56 if abs(x) > 20 else 84, o), ((180 - abs(x) * .9) * (1 if x >= 0 else -1), 14, 9), ((180 - abs(x) * .75) * (1 if x >= 0 else -1), end, 4)], w, 1., seg=20, tip=3) for x in [(-a + 2 * a * i / (n - 1)) for i in range(n)] if abs(x) > 3] for a, e, b, o, n in ((52, 30, 40, 15, 8),)]; h.both([(74, 14, 2), (96, 18, 9), (124, 0, 9), (140, end + 4, 4)], [(66, 22, 2), (92, 34, 11), (128, 16, 10), (152, end, 4)], 4, 1.6, .8)
def bowl(h): h.cap(9, top=3); h.fan([(0, 88, 6), (-75, 60, 15), (-76, 30, 16), (-76, 8, 11)], [(0, 88, 6), (75, 60, 15), (76, 30, 16), (76, 8, 11)], 12, 1.75, .8, tip=6); h.fan([(90, 80, 6), (86, 54, 15), (86, 20, 17), (88, 0, 12)], [(270, 80, 6), (274, 54, 15), (274, 20, 17), (272, 0, 12)], 14, 1.9, .8, tip=6); h.fan([(112, 34, 5), (118, 4, 9), (122, -20, 8), (126, -46, 3)], [(248, 34, 5), (242, 4, 9), (238, -20, 8), (234, -46, 3)], 10, 1.6, .7, seg=14, tip=3.)
def curly(h): h.cap(9, top=5); h.curls(74, .95, 15, off=11)
def coiled(h): h.cap(9, top=3); h.coils(170, .0125, off=6)
REC = ((0, 62), (18, 60), (34, 66), (46, 58), (58, 28), (72, 10), (80, 13), (100, 10), (116, -12), (135, -34), (160, -44), (180, -46))
def receding(h): h.cap(5, REC); back_short(h, 1.5, .7, 4, low=-46); h.fan([(-24, 60, 2), (-60, 74, 11), (-140, 74, 10), (-150, 46, 6)], [(24, 60, 2), (60, 74, 11), (140, 74, 10), (150, 46, 6)], 6, 1.6, .8)
def crown_ring(h): h.cap(7, side=lambda a, e: -14 * (1 - sm(58, 74, abs((a + 180) % 360 - 180))), cut=lambda az: 40 if abs((az + 180) % 360 - 180) > 62 else h.line(az) + 8, L=((0, 40), (50, 34), (62, 22), (72, 10), (80, 13), (100, 10), (116, -12), (135, -34), (160, -44), (180, -46))); [h.fan([(72 + k, e, 2), (80 + k, e - 18, 10), (88 + k, e - 40, 10), (96 + k, max(-52, e - 68), 4)], [(288 - k, e, 2), (280 - k, e - 18, 10), (272 - k, e - 40, 10), (264 - k, max(-52, e - 68), 4)], n, 1.7, .8, seg=16, root=.4, tip=3.) for k, e, n in ((20, 24, 10), (0, 40, 12))]
def medium(h): h.cap(8, top=3); long_back(h, -62, 11, 1.9, 1.05, 8, 86); side_front(h, -40, 66, 1.8, 1.0, 11, 4, 12); h.both([(4, 80, 8), (16, 62, 17), (34, 44, 18), (52, 24, 12)], [(10, 84, 8), (36, 62, 17), (56, 40, 18), (70, 12, 14)], 3, 1.7, .9)
def shoulder(h, end=-92, wave=0): h.cap(8, top=3); long_back(h, end, 12, 2.0, 1.1, 9, 88, wave, 3); side_front(h, end + 18, 70, 1.9, 1.05, 12, 5, 8, wave * 10)
def tied_back(h):
    gathered(h, (180, 2)); c, _ = h.at((180, 0, 12)); h.ball(c + Vector((0, .006, 0)), .017, 'band', (1.1, 1, .7)); q = h.C.y
    for x, y in ((-1.4, 0), (-.7, 1), (0, 1.3), (.7, 1), (1.4, 0), (-.7, -1), (.7, -1)): h.strand([c + Vector((x * .004, .004, .004)), c + Vector((x * .012, .034 + y * .008, -.018)), c + Vector((x * .014, .038 + y * .012, -.075)), c + Vector((x * .006, .034 + y * .005, -.140 + abs(x) * .012))], 1.5, 1.2, seg=16, world=True, tip=3)
UND = ((0, 40), (22, 40), (36, 56), (60, 58), (90, 56), (130, 50), (155, 34), (180, 26))
def topknot(h):
    h.cap(3, dark=-.05, edge=.06); gathered(h, (180, 72), 18, 6, 1.5, .8, L=UND); c, n_ = h.at((180, 74, 8)); h.ball(c, .015, 'band', (1.1, 1.1, .8)); h.bun(c + n_ * .024, .025, 7, n_)
def crest_braid(h):
    h.cap(3, dark=-.05, edge=.06); L = ((0, 40), (14, 40), (22, 72), (90, 74), (150, 66), (168, 10), (180, -20)); P = [h.at(q)[0] for q in ((0, 46, 8), (0, 66, 13), (0, 86, 15), (180, 66, 15), (180, 40, 15), (180, 12, 13), (180, -20, 13))]; z = P[-1]; P += [z + Vector((0, .006, -.05)), z + Vector((0, .008, -.10))]
    h.braid(P, 2.7, 17, .5); h.both([(8, 42, 2), (18, 58, 8), (14, 72, 8)], [(20, 44, 2), (40, 62, 8), (30, 78, 8)], 3, 1.2, .6); h.both([(50, 58, 2), (56, 70, 7), (40, 82, 8)], [(140, 50, 2), (158, 54, 7), (172, 48, 8)], 6, 1.4, .6)
def pixie(h): h.cap(6, top=2); back_short(h, 1.6, .8, 5, low=-44); h.fan([(40, 70, 6), (8, 66, 18), (-26, 42, 18), (-50, 14, 10), (-56, -4, 6)], [(100, 84, 6), (-90, 76, 14), (-84, 40, 14), (-88, 8, 9), (-86, -10, 6)], 8, 1.7, .9, seg=18); h.fan([(44, 66, 6), (58, 42, 12), (70, 8, 6)], [(74, 74, 6), (86, 42, 12), (96, 4, 8)], 4, 1.5, .8)
def low_bun(h):
    h.cap(6, top=3); c, _ = h.at((180, -30, 26)); h.bun(c, .034, 8, (0, 1, .15))
    for x in range(-5, 6): a = x * 15; h.strand([(20 + (a - 20) * .9, h.line(a) + (3 if abs(a) > 30 else 6), 2), (a * 1.2 + 10, 64, 11), ((180 - abs(a) * .8) * (1 if a >= 0 else -1), 56, 14), (180 - a * .28, 6, 9), (180 - a * .10, -26, 8)], 1.9, .95, seg=20, tip=5) if abs(a) > 7 else None
    h.both([(76, 14, 2), (100, 16, 11), (138, -4, 12), (170, -26, 9)], [(66, 24, 2), (96, 38, 13), (140, 18, 13), (172, -20, 9)], 4, 1.7, .9, tip=5)
    h.fan([(24, 72, 6), (-2, 62, 20), (-34, 42, 20), (-56, 12, 13), (-54, -18, 15), (-60, -44, 10)], [(20, 66, 6), (-12, 56, 20), (-46, 34, 18), (-70, 10, 13), (-88, 0, 12), (-120, -8, 9)], 4, 1.6, .9, seg=22, tip=3.4); h.strand([(-50, 14, 14), (-50, -16, 20), (-58, -44, 13), (-50, -64, 18), (-56, -78, 14)], .8, .6, seg=18)
def bob(h): h.cap(9, top=3); h.strand([(180, 84, 7), (180, 52, 13), (180, 14, 15), (180, -20, 15), (180, -46, 9)], 2.3, 1., seg=18, tip=5); h.both([(8, 82, 7), (52, 56, 17), (70, 20, 19), (74, -20, 17), (62, -52, 13)], [(170, 82, 7), (158, 52, 15), (156, 14, 17), (154, -20, 17), (152, -48, 10)], 9, 2.0, 1.0, seg=18, tip=4, vary=UNEVEN); back_leads(h, -50, 18, 2.9, 1.05); h.fan([(8, 78, 8), (-24, 58, 18), (-46, 32, 16), (-60, 6, 12)], [(4, 72, 8), (-14, 50, 16), (-32, 34, 14), (-50, 14, 10)], 3, 1.6, .8)
def fringe_bob(h): bob_sides(h); h.fan([(-6, 84, 7), (-40, 58, 18), (-42, 36, 16), (-44, 16, 9)], [(6, 84, 7), (40, 58, 18), (42, 36, 16), (44, 16, 9)], 8, 1.5, .75, tip=6)
def bob_sides(h): h.cap(9, top=3); h.strand([(180, 84, 7), (180, 52, 13), (180, 14, 15), (180, -24, 15), (180, -58, 9)], 2.3, .9, seg=18, tip=6); h.both([(12, 84, 7), (60, 56, 17), (68, 20, 18), (70, -24, 15), (64, -62, 10)], [(172, 84, 7), (160, 52, 15), (156, 14, 17), (154, -24, 17), (152, -60, 10)], 10, 1.9, .9, seg=18, tip=4, vary=UNEVEN); back_leads(h, -62, 18, 2.8, 1., ((144, 160, -4), (216, 204, 0), (182, 178, 5)))
def f_medium(h): h.cap(8, top=3); long_back(h, -76, 11, 1.9, 1.05, 8, 86, 1); side_front(h, -58, 64, 1.8, 1.0, 12, 4, -14, 6)
def waves(h):
    shoulder(h, -118, 1)
    h.both([(30, 60, 12), (62, 26, 20), (74, -10, 13), (62, -46, 20), (72, -84, 12), (56, -112, 14)], [(60, 60, 12), (92, 26, 20), (104, -10, 14), (92, -46, 22), (112, -78, 13), (124, -98, 14)], 3, 1.9, 1.1, seg=24, tip=3.4)
def straight(h): h.cap(7, top=2); long_back(h, -150, 13, 1.9, .8, 7, 84, 0, 2); side_front(h, -92, 70, 1.8, .8, 10, 4, 0)
def high_tail(h):
    gathered(h, (180, 46), 24, 5); c, n_ = h.at((180, 48, 12)); h.ball(c, .018, 'band', (1.1, 1, 1.1))
    for x, y in ((-1.7, 0), (-.9, 1), (0, 1.3), (.9, 1), (1.7, 0), (-.9, -1), (.9, -1)): h.strand([c, c + Vector((x * .010, .045 + y * .006, .022 + y * .007)), c + Vector((x * .017, .072 + y * .013, -.03)), c + Vector((x * .016, .066 + y * .013, -.11)), c + Vector((x * .007, .052 + y * .005, -.190 + abs(x) * .012))], 1.7, 1.4, seg=20, world=True, tip=3)
def low_tail(h): tied_back(h); h.both([(16, 70, 6), (44, 46, 16), (62, 14, 13), (60, -22, 14), (70, -40, 9)], [(20, 74, 6), (56, 46, 16), (74, 14, 14), (84, -4, 14), (100, -12, 10)], 2, 1.3, .8, seg=18)
def side_braid(h):
    h.cap(7, top=3); h.fan([(-10, 78, 8), (40, 62, 17), (70, 24, 16), (96, -16, 14), (100, -40, 12)], [(-160, 80, 8), (170, 50, 14), (156, 10, 14), (124, -26, 14), (106, -42, 12)], 9, 1.9, 1.0, seg=18, tip=5); h.fan([(-16, 78, 8), (-60, 54, 16), (-90, 16, 13), (-140, -14, 11), (-190, -34, 10)], [(-24, 82, 8), (-120, 60, 15), (-140, 22, 13), (-168, -8, 11), (-210, -36, 10)], 6, 1.8, .9, seg=18, tip=5)
    h.braid([h.w(6.6, 1, 14.5), h.w(7.6, -2, 18), h.w(8.0, -6, 23), h.w(7.0, -9.5, 29), h.w(6.2, -11, 35)], 2.3, 11, .55)
def twin_braids(h):
    h.cap(6, top=2); h.both([(3, 44, 2), (22, 66, 12), (64, 44, 13), (92, 8, 12), (104, -18, 11)], [(178, 78, 6), (166, 44, 11), (150, 8, 12), (124, -14, 12), (108, -22, 11)], 9, 1.8, .85, seg=18, tip=5)
    for q in (-1, 1): h.ball(h.w(q * 6.6, 3.2, 13.4), .012, 'band'); h.braid([h.w(q * 6.6, 3.2, 13), h.w(q * 7.6, 1.5, 17), h.w(q * 8.2, -3, 22), h.w(q * 7.6, -8, 28), h.w(q * 6.8, -10, 35)], 1.75, 12, .6)
def crown_braid(h):
    gathered(h, (180, -20), 22, 5); P = [h.at((a, 44 - 34 * sm(20, 170, abs(a)), 11))[0] for a in range(0, 361, 18) for a in [(a + 180) % 360 - 180]]; h.braid(P, 2.0, 30, 1., tie=False); c, _ = h.at((180, -26, 16)); h.bun(c, .022, 6, (0, 1, .1))
def f_curly(h):
    h.cap(12, top=6); h.curls(84, 1.15, 17, off=15)
    for i in range(20): a = 66 + i * 12; k = i % 2; h.strand([(a - 4, 30, 8), (a, -4 - 14 * k, 17), (a + 8, -24 - 14 * k, 27), (a - 5, -40 - 14 * k, 17), (a + 5, -56 - 12 * k, 25), (a - 3, -68 - 12 * k, 17)], 1.25, 1.1, seg=16, tip=4)
def f_coiled(h): h.cap(24, top=14, edge=.3, side=lambda az, e: 6); h.coils(230, .0170, off=30)

MALE = [('bald', 'Bald', bald, 'hair_brown'), ('cropped', 'Cropped', cropped, 'hair_dark'), ('short_swept', 'Short swept', short_swept, 'hair_brown'), ('tousled', 'Tousled layers', tousled, 'hair_brown'), ('side_part', 'Side part', side_part, 'hair_blond'), ('swept_back', 'Swept back', swept_back, 'hair_dark'), ('bowl', 'Bowl cut', bowl, 'hair_blond'), ('curly', 'Curly', curly, 'hair_auburn'),
 ('coiled', 'Tight coils', coiled, 'hair_black'), ('receding', 'Receding', receding, 'hair_grey'), ('crown_ring', 'Bald crown', crown_ring, 'hair_grey'), ('medium', 'Medium layers', medium, 'hair_auburn'), ('shoulder', 'Shoulder length', shoulder, 'hair_dark'), ('tied_back', 'Low ponytail', tied_back, 'hair_brown'), ('topknot', 'Shaved sides, topknot', topknot, 'hair_black'), ('crest_braid', 'Crest braid', crest_braid, 'hair_blond')]
FEMALE = [('bald', 'Bald', bald, 'hair_brown'), ('cropped', 'Cropped', cropped, 'hair_dark'), ('pixie', 'Short side sweep', pixie, 'hair_blond'), ('low_bun', 'Swept low bun', low_bun, 'hair_auburn'), ('bob', 'Side-parted bob', bob, 'hair_dark'), ('fringe_bob', 'Bob with fringe', fringe_bob, 'hair_brown'), ('f_medium', 'Medium layers', f_medium, 'hair_auburn'), ('waves', 'Long waves', waves, 'hair_brown'),
 ('straight', 'Long and straight', straight, 'hair_black'), ('high_tail', 'High ponytail', high_tail, 'hair_blond'), ('low_tail', 'Low ponytail', low_tail, 'hair_brown'), ('side_braid', 'Side braid', side_braid, 'hair_auburn'), ('twin_braids', 'Twin braids', twin_braids, 'hair_blond'), ('crown_braid', 'Braided crown', crown_braid, 'hair_grey'), ('f_curly', 'Curly', f_curly, 'hair_auburn'), ('f_coiled', 'Tight coils', f_coiled, 'hair_black')]

# --- facial hair: az across the jaw, d is cm below the crown (mouth 16, chin 20.5) ---
E = lambda d: -(d - 9) / .15
def beard_cap(h, top, bot, th, a=84, rows=10, cols=40, m=None, name='beard', hang=0.):
    """Beard mass between a top line and a bottom line (functions of az, giving cm below the crown)."""
    bm = bmesh.new(); Q = bm.verts.layers.float.new('tone'); R = []
    for i in range(rows):
        u = i / (rows - 1); r = []
        for j in range(cols):
            az = -a + 2 * a * j / (cols - 1); d = top(az) + (bot(az) - top(az)) * u; dd = min(d, 19.6); p, n = h.at((az, E(dd), 0)); k = sm(0, .22, u) * sm(0, .10, 1 - abs(az) / a + .001); p = p + n * ((-1.5 + (th(az) + 1.5) * k) / 1000) + Vector((0, 0, -(d - dd) / 100)); p = p - n * (max(0, d - 19.6) * (.35 - hang) / 100); v = bm.verts.new(p); v[Q] = -.08 + .04 * math.sin(az * .7); r.append(v)
        R.append(r)
    for x, y in zip(R, R[1:]):
        for i in range(cols - 1): bm.faces.new((x[i], x[i + 1], y[i + 1], y[i]))
    o = finish(bm, name, m or h.m, 60); return o
JT = lambda az: 17.6 - .2 * (abs(az) < 16) - 1.0 * sm(16, 34, abs(az)) - 1.6 * sm(38, 62, abs(az)) - 4.2 * sm(62, 82, abs(az))      # cheek line
JB = lambda az: 20.6 - 1.2 * sm(30, 62, abs(az)) - 4.2 * sm(62, 84, abs(az))                                               # jaw line
def tache(h, w=.75, t=.5, drop=16.9, reach=30, curl=0.):
    for q in (-1, 1):
        for k in (0, 1): h.strand([(q * 1.5, E(14.75 + .25 * k), 1), (q * 10, E(15.05 + .3 * k), 6 - k), (q * (reach * .72), E(15.7 + (drop - 15.7) * .35 + .2 * k), 5), (q * reach, E(drop - .3 * k), 3 + 9 * curl), (q * (reach + 5 * curl), E(drop - 1.0 * curl - .2 * k), 1 + 22 * curl)], w * (1 - .15 * k), t, seg=14, root=.7, tip=3)
def chin_locks(h, n, end, a=26, w=1.1, t=.8, top=18.2, y=0.):
    for i in range(n):
        x = -a + 2 * a * i / max(1, n - 1); p, nn = h.at((x, E(min(top + abs(x) * .012, 19.5)), 1)); q, _ = h.at((x * .8, E(19.7), 7)); L = (end - 20) / 100 * (1 - .28 * (abs(x) / a) ** 2) + h.R.uniform(-.004, .004); h.strand([p, q, q + Vector((-q.x * .12, .002 + y, -L * .55)), q + Vector((-q.x * .45, .010 + y, -L))], w, t, seg=14, root=.7, tip=2.6, world=True)
def jaw_locks(h, n, ln, w=1.2, t=.6, a0=24, a1=74, off=5):
    h.both([(a0, E(18.2), 2), (a0 - 2, E(19.3), off + 2), (a0 - 5, E(19.4 + ln), off)], [(a1, E(12.8), 1), (a1 - 3, E(15.2), off), (a1 - 10, E(16.2 + ln), off - 1)], n, w, t, jit=(2, 1.5, 1))
def clean(h): pass
def stubble(h): h.m = 'hair_stub'; beard_cap(h, JT, JB, lambda a: .9, m='hair_stub'); beard_cap(h, lambda a: 14.7 + .4 * sm(4, 26, abs(a)), lambda a: 15.7 + 1.4 * sm(16, 30, abs(a)), lambda a: .9, 30, 5, 20, m='hair_stub')
def moustache(h): tache(h)
def long_moustache(h): tache(h, .8, .55, 19.6, 27); [h.strand([(q * 24, E(17), 5), (q * 27, E(18.6), 8), (q * 24, E(19.7), 9), (q * 22, E(21.6), 30)], .6, .5) if False else None for q in (-1, 1)]
def curled_moustache(h): tache(h, .75, .5, 16.4, 34, .55)
def goatee(h): beard_cap(h, lambda a: 17.7, lambda a: 20.7, lambda a: 6, 24, 8, 18); chin_locks(h, 5, 22.6, 17, 1.0, .75)
def circle(h): tache(h, .7, .5, 17.6, 27); goatee(h); h.both([(26, E(16.6), 3), (28, E(17.8), 5), (22, E(19.2), 5)], [(30, E(16.8), 3), (31, E(18), 5), (26, E(19.6), 4)], 2, .7, .45)
def chops(h): beard_cap(h, lambda a: JT(a) if abs(a) > 34 else 99, JB, lambda a: 6, 84) if False else [h.fan([(q * 80, E(12.6), 1), (q * 72, E(14.6), 8), (q * 58, E(16.4), 9), (q * 44, E(17.4), 5)], [(q * 82, E(14.6), 1), (q * 74, E(17), 9), (q * 60, E(18.8), 10), (q * 46, E(19.6), 5)], 5, 1.25, .7) for q in (-1, 1)]
def short_beard(h): beard_cap(h, JT, JB, lambda a: 5.5); tache(h, .75, .5, 17.4, 30); chin_locks(h, 5, 21.2, 20, 1.15, .6); jaw_locks(h, 6, .7, 1.15, .45, off=4); h.strand([(0, E(17.4), 1), (0, E(18), 6), (0, E(19), 5)], .8, .5, seg=8)
def full_beard(h): beard_cap(h, JT, lambda a: JB(a) + .9, lambda a: 10); tache(h, .9, .7, 17.9, 31); jaw_locks(h, 8, 2.6, 1.4, .85, off=10); chin_locks(h, 7, 24.0, 30, 1.45, 1.0); chin_locks(h, 4, 22.6, 15, 1.2, .8, 17.8, -.006)
def long_beard(h): beard_cap(h, JT, lambda a: JB(a) + 1.2, lambda a: 11); tache(h, .95, .75, 18.8, 30); jaw_locks(h, 8, 3.8, 1.5, .9, off=11); chin_locks(h, 8, 31.5, 34, 1.7, 1.2); chin_locks(h, 5, 27.5, 18, 1.4, .95, 17.8, -.009)
def braided_beard(h):
    beard_cap(h, JT, lambda a: JB(a) + .8, lambda a: 9); tache(h, .9, .7, 19.0, 28); jaw_locks(h, 8, 2.0, 1.35, .8, off=9); chin_locks(h, 6, 22.6, 26, 1.4, .95); q, _ = h.at((0, E(19.6), 6)); h.braid([q + Vector((0, 0, -.004)), q + Vector((0, .002, -.045)), q + Vector((0, .010, -.095))], 1.8, 7, .6)
FACIAL = [('clean', 'Clean-shaven', clean, 'hair_brown'), ('stubble', 'Stubble', stubble, 'hair_stub'), ('moustache', 'Moustache', moustache, 'hair_brown'), ('long_moustache', 'Drooping moustache', long_moustache, 'hair_blond'), ('curled_moustache', 'Curled moustache', curled_moustache, 'hair_dark'), ('goatee', 'Goatee', goatee, 'hair_black'),
 ('circle', 'Moustache and goatee', circle, 'hair_brown'), ('chops', 'Side whiskers', chops, 'hair_auburn'), ('short_beard', 'Trimmed beard', short_beard, 'hair_brown'), ('full_beard', 'Full beard', full_beard, 'hair_auburn'), ('long_beard', 'Long beard', long_beard, 'hair_grey'), ('braided_beard', 'Braided beard', braided_beard, 'hair_blond')]
RAMPS['hair_stub'] = ('#5a382b', '#7a5140', '#97694f', '#ad7d60')
SETS = dict(male=('male', MALE), female=('female', FEMALE), facial=('male', FACIAL)); ANG = dict(front=0, side=-90, three=-40, rear=180)

if __name__ == '__main__':   # -- out  set  ids|all|i/n  ppm  views  samples  [blend]
    import traceback
    A = sys.argv[sys.argv.index('--') + 1:]; reset(); sex, L = SETS[A[1]]
    if '/' in A[2]: i, n = map(int, A[2].split('/')); L = L[i::n]
    elif A[2] != 'all': L = [q for q in L if q[0] in A[2].split(',')]
    cols = []; H = Head(sex)
    for id_, title, fn, tone in L:
        H.m = tone; H.R = random.Random(len(id_) * 7 + 3); c = start(f'{A[1]}_{id_}')
        try: fn(H)
        except Exception: print('FAIL', id_, traceback.format_exc().replace('\n', ' | ')[-500:])
        c['tris'] = tri_count(c); H.skin(); cols.append(c); print('TRIS', id_, c['tris'])
    kit.VIEWS.update({v: (0, -1, .10) for v in ANG})
    for v in A[4].split(','):
        T = Matrix.Translation((0, H.C.y, 0)) @ Matrix.Rotation(math.radians(ANG[v]), 4, 'Z') @ Matrix.Translation((0, -H.C.y, 0))
        for c in cols:
            for o in c.objects: o.matrix_world = T
        bpy.context.view_layer.update(); render(cols, A[0], int(A[3]), [v], int(A[5]), pad=.006)
    if len(A) > 6:
        for o in [o for o in bpy.data.objects if o.name.startswith(('head', 'body', 'Armature'))]: bpy.data.objects.remove(o)
        for o in bpy.data.objects: o.matrix_world = Matrix.Identity(4)
        bpy.data.orphans_purge(do_recursive=True); save(os.path.abspath(A[6]))
