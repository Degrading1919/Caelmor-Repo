# Game meshes from the hair concepts. The concept's own style functions (concepts/tools/hair.py) run against this small
# recorder instead of the dense concept kit. It keeps the big locks, merges neighbours until the style fits its budget,
# and lays them on one closed scalp cap that is raised to fill the space under every lock, so no hollow can show.
import math, os, random
from mathutils import Vector, geometry
from mathutils.bvhtree import BVHTree
from wear import Worn
TIE = ('#1d130c', '#3a2618', '#553a26', '#86603f')
TAU = math.tau
RAMP = dict(hair_brown=('#24130c', '#4a2a1a', '#74452b', '#b37a4e'), hair_auburn=('#2e110a', '#64281a', '#954028', '#d0784a'), hair_dark=('#0f0b0b', '#241b19', '#3d302c', '#75635a'), hair_blond=('#59401f', '#947038', '#c49c57', '#ecd193'), hair_grey=('#3c3b3c', '#6c6a69', '#9b9895', '#d3d0ca'), hair_black=('#0d0b0c', '#1b1718', '#302a2b', '#6d6362'))
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(max(0., min(1., (x - a) / (b - a))))
# columns of the cap: closer together where the hairline turns round the ear
COLS = [0, 16, 31, 45, 57, 66, 75, 85, 98, 112, 127, 144, 162, 180]; COLS += [360 - a for a in COLS[-2:0:-1]]



class Hair(Worn):
    def __init__(s, body, name, budget, slot): super().__init__(body, 'x', name, 'head', 'iron', budget); s.family = 'hair'; s.slot = slot


class LowHead:
    """The concept Head interface, recording parts at game density."""
    def __init__(s, body, item, tone, target):
        s.b = body; s.it = item; s.sex = body.g; s.b.H = max(v.z for v in body.V); s.T = body.tree; s.C = Vector((0, 0. if body.g == 'male' else -.015, s.b.H - .09)); s.m = tone; s.R = random.Random(4); s.memo = {}; s.L = []; s.caps = []; s.solid = []; s.target = target; s.tag = 'hair'; s.fixed = False; s.fine = 1.; s.tuck = False
    LINE = ((0, 40), (28, 38), (48, 27), (60, 16), (72, 10), (80, 13), (100, 10), (116, -12), (135, -34), (160, -44), (180, -46))
    def line(s, az, L=None):
        a = abs((az + 180) % 360 - 180); L = L or s.LINE
        for (x0, y0), (x1, y1) in zip(L, L[1:]):
            if a <= x1: return y0 + (y1 - y0) * sm(x0, x1, a) if x1 > x0 else y1
        return L[-1][1]
    def P(s, az, e):
        key = (round(az % 360, 1), round(e, 1))
        if key in s.memo: return s.memo[key]
        a = math.radians(az); h = Vector((math.sin(a), -math.cos(a), 0)); d, o = (h * math.cos(math.radians(e)) + Vector((0, 0, math.sin(math.radians(e)))), s.C) if e >= 0 else (h, s.C + Vector((0, 0, e * .0015)))
        side = abs((az + 180) % 360 - 180); far = .20 if e > -80 or side < 50 or side > 130 else .13; q = s.T.ray_cast(o + d * far, -d); r = (q[0] - o).dot(d) if q[0] else .06
        if s.tuck and 82 < side < 126 and -75 < e < 30: g = 1 if az % 360 < 180 else -1; r = min(r, (lambda a, b: a + (b - a) * (side - 80) / 48)(*[(s.P(g * a, e)[0] - o).length for a in (80, 128)]) + .0015)      # hair goes behind the ear, not over it
        if e < -70 and q[0] is None: r = .06
        if e < -95: r = max(r, .085)
        s.memo[key] = (o + d * r, d); return s.memo[key]
    def at(s, c): p, n = s.P(c[0], c[1]); return p + n * c[2] / 1000, n
    # --- recorded locks ---
    def strand(s, C, w, t, seg=16, root=.55, tip=2.2, m=None, sway=0., world=False, crown=False):
        U = []; k = len(C) - 1; n = 17
        for i in range(n):
            u = i / (n - 1) * k; j = min(int(u), k - 1); f = u - j; g = lambda q: C[max(0, min(k, q))]
            U.append(tuple(.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3) for a, b, c, d in zip(g(j - 1), g(j), g(j + 1), g(j + 2))))
        if world: Q = [Vector(u) for u in U]
        else:
            Q = [s.at(u)[0] for u in U]
            for _ in range(2): Q = [Q[0]] + [Q[i - 1] * .25 + Q[i] * .5 + Q[i + 1] * .25 for i in range(1, n - 1)] + [Q[-1]]
        s.L.append(dict(Q=Q, w=w, t=t, root=root, tip=tip, world=world, crown=crown, c=s.C.copy(), keep=s.fixed, tag=s.tag, open=(not world or crown) and min(q.z for q in Q) > s.C.z - .115)); return s.L[-1]
    def fan(s, A, B, n, w, t, jit=(3, 3, 2), vary=None, **k):
        for i in range(n):
            f = i / max(1, n - 1); j = [s.R.uniform(-1, 1) for _ in range(3)]; q = s.R.uniform(.9, 1.1) * vary[i % len(vary)] if vary else s.R.uniform(.68, 1.36)
            s.strand([tuple(a + (b - a) * f + jj * d * (c / max(1, len(A) - 1)) for a, b, jj, d in zip(p, p2, j, jit)) for c, (p, p2) in enumerate(zip(A, B))], w * q, t * q, **k)
    def both(s, A, B, n, w, t, **k): s.fan(A, B, n, w, t, **k); s.fan([(-a[0], *a[1:]) for a in A], [(-a[0], *a[1:]) for a in B], n, w, t, **k)
    def cap(s, th=6, L=None, top=0, side=None, m=None, cut=None, rows=16, cols=72, edge=.14, dark=0.): s.caps.append(dict(th=max(6, th), L=L, top=top, side=side, cut=cut, edge=max(edge, .10), dark=dark))
    def ball(s, c, r, m=None, sq=(1, 1, 1), tone=0., seg=10): s.solid.append(dict(c=Vector(c), r=r, sq=sq, tone=tone, tie=m == 'band'))
    def bun(s, c, r, n=7, ax=(0, 1, .2)):
        c = Vector(c); A = Vector(ax).normalized(); X = A.orthogonal().normalized(); Y = A.cross(X); s.ball(c, r * .90, tone=-.12); s.solid[-1]['fine'] = True; C0, s.C = s.C, c; f0, s.fixed = s.fixed, True
        for i in range(max(5, n - 2)):
            q = i * TAU / max(5, n - 2); s.strand([c + (X * math.cos(q + a) + Y * math.sin(q + a)) * r * f + A * r * h for a, f, h in ((0, .75, -.62), (.35, 1.02, -.12), (.9, .86, .52), (1.6, .34, .93), (2.3, .05, .96))], r * 52, r * 24, root=.75, tip=4, world=True); s.L[-1].update(segs=4, open=True)
        s.C, s.fixed = C0, f0
    def curls(s, n, w, r, lo=None, hi=89, off=8, spread=1.):
        """Short hooked curls, fewer and thicker than in the concept."""
        n = int(n * .62); w *= 1.38; r *= 1.12; f0, s.fixed = s.fixed, True
        for i in range(n):
            z = (i + .5) / n; az = (i * 137.508) % 360; e0 = s.line(az, lo) + 5; e = e0 + (hi - e0) * (2 * math.asin(math.sqrt(z)) / math.pi); q = s.R.uniform(0, TAU); g = s.R.uniform(.85, 1.15) * r; cx = 1 / max(.25, math.cos(math.radians(max(0, e))))
            s.strand([(az + g * math.cos(q + a) * cx * .55, e + g * math.sin(q + a) * .55, off + k) for a, k in ((0, -4), (1.3, 7), (2.7, 10), (4.0, 6), (5.0, -3))], w, w * .95, root=.7, tip=3.); s.L[-1]['segs'] = 5
        s.fixed = f0
    def coils(s, n, r, lo=None, off=8, hi=89): s.cells = dict(n=100 if s.sex == 'male' else 165, r=r, lo=lo, off=off, hi=hi)
    def braid(s, P, w, k, end=.5, tie=True, m=None):
        """Three-strand braid as alternating slanted lobes."""
        P = [Vector(p) for p in P]; seg = [(b - a).length for a, b in zip(P, P[1:])]; tot = sum(seg); f0, s.fixed = s.fixed, True
        def pt(u):
            d = u * tot
            for a, b, l in zip(P, P[1:], seg):
                if d <= l or b is P[-1]: return a.lerp(b, min(1, d / l))
                d -= l
        for i in range(k):
            u = (i + .3) / (k + .4); c = pt(u); T_ = (pt(min(1, u + .02)) - pt(max(0, u - .02))).normalized(); N = Vector((c.x, c.y - s.C.y, 0)); N = (N - T_ * N.dot(T_)).normalized() if N.length > .01 else Vector((0, 1, 0)); B = T_.cross(N); q = 1 if i % 2 else -1; j = 1 - (1 - end) * u; g = w / 100 * j; st = tot / k
            a = c + B * (q * g) - T_ * st * .75; b = c + B * (q * g * .55) + N * g * .55; d = c - B * (q * g * .35) + T_ * st * .8 + N * g * .1; s.strand([a, b, d, d + T_ * st * .25 - B * (q * g * .3)], w * .84 * j, w * .76 * j, root=.5, tip=3.5, world=True); s.L[-1]['segs'] = 3
        e = P[-1]; T_ = (P[-1] - P[-2]).normalized()
        if tie:
            s.ball(e, w / 100 * end * .95, 'band', (1, 1, .7)); s.strand([e - T_ * .004, e + T_ * .020, e + T_ * .048], w * .85 * end + .15, w * .75 * end + .15, world=True, tip=2.4); s.L[-1].update(segs=3, round=True)
        s.fixed = f0
    def w(s, x, y, d): return Vector((x / 100, s.C.y + y / 100, s.b.H - d / 100))
    # --- finishing ---
    def segs(s, l):
        if 'segs' in l: return l['segs']
        Q = l['Q']; T = [(b - a) for a, b in zip(Q, Q[1:])]; ln = sum(t.length for t in T); bend = sum(a.angle(b, 0) for a, b in zip(T, T[1:])); return max(3, min(9, round((ln / .075 + math.degrees(bend) / 55) * s.fine + .6)))
    def tris(s, l): n = s.segs(l); return (n - 1) * (6 if l['open'] else 8) + (5 if l['open'] else 6)
    def merge(s, spare):
        """Join the two most similar neighbours until the locks fit."""
        L = s.L
        for q in (1.7, 1.5, 1.35, 1.2, 1.1, 1.):                 # spare triangles go into smoother locks first
            s.fine = q
            if sum(map(s.tris, L)) <= spare: return
        while sum(map(s.tris, L)) > spare:
            F = [l for l in L if not l['keep']]; best = None
            for i, a in enumerate(F):
                for b in F[i + 1:]:
                    if a['tag'] != b['tag'] or a['w'] + b['w'] > 7.0: continue
                    d = sum((p - q).length for p, q in zip(a['Q'], b['Q'])) / 17; k = d * 100 * (1 + .35 * (a['w'] + b['w']) / 2) + 1.2 * abs((a['Q'][0] - a['Q'][-1]).length - (b['Q'][0] - b['Q'][-1]).length) * 100 * .3
                    if d < .050 and (best is None or k < best[0]): best = (k, a, b, d)
            if not best: break
            _, a, b, d = best; f = b['w'] / (a['w'] + b['w']); wn = min(3.1, a['w'] + b['w'], (a['w'] + b['w']) / 2 + d * 50); a.update(Q=[p.lerp(q, f) for p, q in zip(a['Q'], b['Q'])], t=max(a['t'], b['t']) * 1.04, w=wn); L[:] = [l for l in L if l is not b]
    def lock(s, l):
        n = s.segs(l); Q = l['Q']; c = [0.]                                  # rings sit closer where the lock bends
        for i in range(1, 17): c.append(c[-1] + (Q[i] - Q[i - 1]).length / .075 + (math.degrees((Q[i] - Q[i - 1]).angle(Q[i + 1] - Q[i], 0)) / 45 if i < 16 else 0))
        U = []; j = 0
        for i in range(n + 1):
            x = c[-1] * i / n
            while j < 15 and c[j + 1] < x: j += 1
            U.append(j + max(0, min(1, (x - c[j]) / max(1e-6, c[j + 1] - c[j]))))
        at = lambda u: Q[min(15, int(u))].lerp(Q[min(15, int(u)) + 1], u - min(15, int(u))); w, t = l['w'] / 100, l['t'] / 100; v, vt = [], []; S = ((-1, -.30), (-.50, .80), (.50, .80), (1, -.30)); base = s.R.uniform(-.075, .075); C = l['c']; m = 5 if l.get('round') else 4
        if m == 5: S = [(math.cos(a), math.sin(a)) for a in [i / 5 * TAU for i in range(5)]]
        for i, x in enumerate(U):
            u = x / 16; q = at(x); q = q - (q - s.C).normalized() * (min(.009, .06 * sum((b - a).length for a, b in zip(Q, Q[1:]))) if i == 0 and l['tag'] == 'hair' and not l['keep'] else 0);      # the root sinks into the cap
            T_ = (at(min(16, x + 1)) - at(max(0, x - 1))).normalized(); N = (q - (C if (l['crown'] or not l['world'] and q.z > C.z) else Vector((0, C.y, q.z)))) if not l['keep'] or not l['world'] else q - C if (q - C).length < .06 else Vector((q.x, q.y - C.y, max(0, q.z - C.z))); N = N - T_ * N.dot(T_); N = N.normalized() if N.length > .004 else T_.orthogonal().normalized(); B = T_.cross(N)
            if i == n: v.append(q); vt.append(base + .02); break
            k = (l['root'] + (1 - l['root']) * sm(0, .38, u)) * max(.02, 1 - u ** l['tip']); hang = q.z < C.z - .10
            for a, b in S: v.append(q + B * (a * w * k) + N * ((b if not (l['open'] and b < 0 and not hang) else -.55) * t * k)); vt.append(base - .16 * (1 - sm(0, .3, u)) + (.04 if abs(a) < .9 else -.17))
        f = [[m * i + j, m * i + (j + 1) % m, m * i + m + (j + 1) % m, m * i + m + j] for i in range(n - 1) for j in range(3 if l['open'] else m)] + [[m * (n - 1) + j, m * (n - 1) + (j + 1) % m, m * n] for j in range(3 if l['open'] else m)]
        f.append(list(range(m))[::-1])
        if l['open']:
            # top faces must look away from the head: check the first one against its own normal
            q = f[1]; nn = (v[q[1]] - v[q[0]]).cross(v[q[2]] - v[q[0]]); mid = sum((v[i] for i in q), Vector()) / 4; low = (v[0] + v[3]) / 2; f = f if nn.dot((v[1] + v[2]) / 2 - low) > 0 else [x[::-1] for x in f]
        l['v'], l['f'], l['vt'] = v, f, vt
    def shell(s, c, tree):
        """The scalp cap: closed, sunk into the skin at the hairline, and raised under the locks."""
        rows = 8 if c['cut'] is None else 4; R = []; T = []; n = len(COLS)
        for i in range(rows):
            u = (0, .10, .25, .41, .57, .73, .88, 1.)[i] if rows == 8 else i / 3; r = []
            for az in COLS:
                e0 = s.line(az, c['L']); e1 = 88 if c['cut'] is None else c['cut'](az); e = e0 + (e1 - e0) * u * (1 if rows == 4 else .97); h = -1.5 + (c['th'] + c['top'] * sm(30, 80, e) + (c['side'](az, e) if c['side'] else 0)) * sm(0, max(.14, c['edge']), u + (.02 if i else 0)) * (1 if c['cut'] is None else sm(0, .3, 1 - u)); p, d = s.at((az, e, h + (1.6 if 0 < i else 0)))
                if tree and i and (c['cut'] is None or i < rows - 1):
                    q = tree.ray_cast(p, d, .028)
                    if q[0] is not None and q[3] > .003: p = p + d * (q[3] - .0025) * (.75 if i == 1 else 1)
                r.append(p); T.append(-.13 + c['dark'] + (.04 if len(r) % 2 else -.04))
            R.append(r)
        v = [p for r in R for p in r]; f = [[i * n + j, i * n + (j + 1) % n, i * n + n + (j + 1) % n, i * n + n + j] for i in range(rows - 1) for j in range(n)]
        if c['cut'] is None: p, d = s.at((0, 89.9, c['th'] + c['top'])); q = tree.ray_cast(p, d, .03) if tree else (None,); v.append(p + d * (q[3] - .0025 if q[0] is not None and q[3] > .003 else 0)); T.append(-.1); f += [[(rows - 1) * n + j, (rows - 1) * n + (j + 1) % n, len(v) - 1] for j in range(n)]
        return v, f, T
    def cell_cap(s, c, q):
        """Tight coils as one closed surface of domes: a raised centre and a valley ring for every clump."""
        th = c['th'] + c['top'] * .6; pr = lambda az, e: Vector(((90 - e) * math.sin(math.radians(az)), -(90 - e) * math.cos(math.radians(az)))); P = []; n = q['n']; top = min(q['off'], 14 if s.sex == 'male' else 30) + q['r'] * 1000 * .75
        for i in range(n):
            z = (i + .5) / n; az = (i * 137.508) % 360; e0 = s.line(az, q['lo']) + 4; e = e0 + (q['hi'] - e0) * (2 * math.asin(math.sqrt(z)) / math.pi); P.append((az, e, top * (.55 + .45 * sm(0, 16, e - e0)) * s.R.uniform(.93, 1.07), 0))
        for a in range(0, 360, 10): P.append((a, s.line(a, q['lo']) - 1, -1.5, 1))
        co, _, tr, *_ = geometry.delaunay_2d_cdt([pr(a, e) for a, e, *_ in P], [], [], 0, 1e-6); v = [s.at(p[:3])[0] for p in P]; vt = [s.R.uniform(-.02, .08) if not p[3] else -.2 for p in P]; E = {}; f = []
        for t in tr:
            m = sum((co[i] for i in t), Vector((0, 0))) / 3; e = 90 - m.length; az = math.degrees(math.atan2(m.x, -m.y))
            if e < s.line(az, q['lo']) - 2.5: continue
            b = sum(P[i][3] for i in t); h = sum(P[i][2] for i in t) / 3; x = len(v); v.append(s.at((az, e, max(3.2, h - q['r'] * 1000 * (.62 if not b else .35))))[0]); vt.append(-.24)
            for i, j in ((0, 1), (1, 2), (2, 0)): E.setdefault(tuple(sorted((t[i], t[j]))), []).append(x)
        ring = {}
        def mid(i, x):
            """A shoulder point between a centre and a valley makes the clump round instead of pointed."""
            if P[i][3]: return i
            if (i, x) not in ring: a, b = v[i], v[x]; d = (a - s.C).normalized(); g = a.lerp(b, .58); g = g + d * ((a - b).dot(d) * .34); ring[i, x] = len(v); v.append(g); vt.append(.0)
            return ring[i, x]
        for (i, j), X in E.items():
            if len(X) == 2:
                for c_ in (i, j):
                    a, b = mid(c_, X[0]), mid(c_, X[1])
                    if a == b: f.append([c_, X[0], X[1]])
                    else: f += [[c_, a, b], [a, X[0], X[1], b]]
            else:
                a, b = mid(i, X[0]), mid(j, X[0]); f += [[i, a, X[0]] if a != i else [i, X[0], j]] + ([[j, X[0], b]] if b != j else [])
        f = [g for g in f if len(set(g)) == len(g)]; return v, f, vt
    def finish(s):
        it = s.it; ramp = RAMP[s.m]; out = lambda q: q - s.C if q.z > s.C.z else Vector((q.x, q.y - s.C.y, 0)); kw = dict(ramp=ramp, smooth=75); capt = 0 if s.tag == 'beard' else 400 * len(s.caps); solid = sum(2 * (8 * 3 if q.get('fine') else 6 * 2) for q in s.solid)
        if hasattr(s, 'cells'): s.caps = s.caps[:1]; v, f, vt = s.cell_cap(s.caps.pop(), s.cells); it.put(v, f, 'metal', {'Head': 1}, out, False, vtone=vt, name='cap', closed=False, **kw); capt = 0
        s.merge(s.target - capt - solid); [s.lock(l) for l in s.L]; v, f = [], []
        for l in s.L:
            if not (l['keep'] and l['world']): n = len(v); v += l['v']; f += [[n + i for i in q] for q in l['f']]
        tree = BVHTree.FromPolygons(v, [t for q in f for t in ([q] if len(q) == 3 else [[q[0], q[1], q[2]], [q[0], q[2], q[3]]] if len(q) == 4 else [])]) if f else None
        for c in s.caps: v, f, vt = s.shell(c, tree); it.put(v, f, 'metal', {'Head': 1}, out, False, vtone=vt, name='cap', closed=False, **kw)
        for l in s.L: it.put(l['v'], l['f'], 'metal', {'Head': 1}, None, False, vtone=l['vt'], name={'beard': 'jaw', 'lip': 'moustache'}.get(l['tag'], 'lock'), closed=not l['open'], **kw)
        for q in s.solid:
            n, r = (8, 5) if q.get('fine') else (6, 3); v = [q['c'] + Vector((0, 0, q['r'] * q['sq'][2]))]; vt = [q['tone'] + .05]
            for i in range(1, r):
                a = math.pi * i / r
                for j in range(n): b = (j + i * .5) / n * TAU; v.append(q['c'] + Vector((q['r'] * q['sq'][0] * math.sin(a) * math.cos(b), q['r'] * q['sq'][1] * math.sin(a) * math.sin(b), q['r'] * q['sq'][2] * math.cos(a)))); vt.append(q['tone'])
            v.append(q['c'] - Vector((0, 0, q['r'] * q['sq'][2]))); vt.append(q['tone'] - .08); f = [[0, 1 + j, 1 + (j + 1) % n] for j in range(n)] + [[1 + i * n + j, 1 + i * n + n + j, 1 + i * n + n + (j + 1) % n, 1 + i * n + (j + 1) % n] for i in range(r - 2) for j in range(n)] + [[len(v) - 1, 1 + (r - 2) * n + (j + 1) % n, 1 + (r - 2) * n + j] for j in range(n)]
            it.put(v, f, 'wood' if q['tie'] else 'metal', {'Head': 1}, (lambda c: lambda p: p - c)(q['c']), False, ramp=TIE if q['tie'] else ramp, vtone=vt, smooth=75, name='tie' if q['tie'] else 'jaw' if s.tag == 'beard' else 'bun')
        return it


def beard_cap(h, top, bot, th, a=84, rows=10, cols=40, m=None, name='beard', hang=0.):
    """Beard mass between a cheek line and a jaw line, given in cm below the crown."""
    rows, cols = 5, max(7, round(a / 6) | 1); v, vt = [], []; it = h.it
    for i in range(rows):
        u = (0, .16, .5, .8, 1)[i]
        for j in range(cols):
            az = -a + 2 * a * j / (cols - 1); d = top(az) + (bot(az) - top(az)) * u; dd = min(d, 19.6); p, n = h.at((az, -(dd - 9) / .15, 0)); k = sm(0, .20, u) * sm(0, .10, 1 - abs(az) / a + .001); p = p + n * ((-1.5 + (th(az) + 1.5) * k) / 1000) + Vector((0, 0, -(d - dd) / 100)); v.append(p - n * (max(0, d - 19.6) * (.35 - hang) / 100)); vt.append(-.08 + (.04 if j % 2 else -.05) - (.1 if i in (0, rows - 1) else 0))
    f = [[i * cols + j, i * cols + j + 1, i * cols + cols + j + 1, i * cols + cols + j] for i in range(rows - 1) for j in range(cols - 1)]
    it.put(v, f, 'metal', {'Head': 1}, lambda q: Vector((q.x, q.y - h.C.y - .01, 0)), False, ramp=RAMP[h.m], vtone=vt, smooth=75, name='jaw', closed=False); h.target -= (rows - 1) * (cols - 1) * 2


def concept():
    """The style functions of the concept file, without its rendering kit."""
    here = os.path.dirname(os.path.abspath(__file__)); src = open(os.path.join(here, '..', '..', 'concepts', 'tools', 'hair.py'), encoding='utf8').read(); a = src.index('# --- shared builders'); b = src.index('SETS = dict('); ns = dict(Vector=Vector, math=math, random=random, sm=sm, TAU=TAU, RAMPS={}); exec(compile(src[a:b], 'concept_hair', 'exec'), ns); t0 = ns['tache']
    def tache(h, *a, **k): g, h.tag = h.tag, 'lip'; t0(h, *a, **k); h.tag = g
    ns.update(beard_cap=beard_cap, tache=tache); return ns
NS = concept(); SKIP = ('bald', 'clean', 'stubble')
SHORT = {'cropped', 'short_swept', 'tousled', 'side_part', 'swept_back', 'bowl', 'curly', 'coiled', 'receding', 'crown_ring', 'pixie', 'bob', 'fringe_bob'}
STYLES = {'male': [(i, n, f, m, 'hair') for i, n, f, m in NS['MALE'] if i not in SKIP] + [(i, n, f, m, 'beard') for i, n, f, m in NS['FACIAL'] if i not in SKIP], 'female': [(i, n, f, m, 'hair') for i, n, f, m in NS['FEMALE'] if i not in SKIP]}
TUCK = {'cropped', 'short_swept', 'tousled', 'side_part', 'swept_back', 'bowl', 'receding', 'crown_ring', 'pixie'}
def make(body, sid, name, fn, tone, slot):
    long = slot == 'hair' and sid not in SHORT; it = Hair(body, name, 1500 if slot == 'beard' else 3500 if long else 2000, slot); h = LowHead(body, it, tone, 1050 if slot == 'beard' else 2700 if long else 1750); h.R = random.Random(len(sid) * 7 + 3); it.C = h.C
    if slot == 'beard': h.tag = 'beard'
    h.tuck = sid in TUCK; fn(h)
    if sid in ('medium', 'shoulder', 'waves', 'straight'): h.fan([(-34, 50, 10), (-30, 68, 17), (-24, 87, 15)], [(34, 50, 10), (30, 68, 17), (24, 87, 15)], 3, 2.3, 1., crown=True)      # fills the dip between the fringe and the crown
    if sid == 'side_braid': h.fan([(52, 44, 6), (78, 22, 15), (98, -8, 17), (106, -36, 14)], [(80, 56, 8), (104, 26, 17), (112, -6, 18), (112, -36, 14)], 3, 2., 1.1, tip=5)      # hair runs from the crown into the braid
    if sid in ('short_beard', 'full_beard', 'long_beard', 'braided_beard'): h.both([(78, 3, -1.5), (78, -8, 3), (76, -20, 6), (71, -38, 5)], [(78, 3, -1.5), (78, -8, 3), (76, -20, 6), (71, -38, 5)], 1, .95, .5, root=.3, tip=5)      # sideburns fade out in front of the ear
    return h.finish()
