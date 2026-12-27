# Shaped armor plates for the benchmark sets. A plate is an outline drawn on a surface (a hull round the body part),
# with a raised rim, relief such as a center ridge, real thickness, and one bone at full weight.
# Angles are in degrees: 0 front, 90 the character's left, 180 back. Heights and lengths are in metres.
import math, bisect
from mathutils import Vector
import wear
mix = lambda a, b, t: a + (b - a) * t
clamp = lambda t, a=0., b=1.: max(a, min(b, t))
soft = lambda t: (lambda q: q * q * (3 - 2 * q))(clamp(t))

def curve(*k):
    """Smooth function through (x, y) points that never overshoots them."""
    k = sorted(k); X, Y = zip(*k); n = len(X)
    if n == 1: return lambda x: Y[0]
    d = [(Y[i + 1] - Y[i]) / (X[i + 1] - X[i]) for i in range(n - 1)]
    m = [d[0]] + [0 if a * b <= 0 else 2 * a * b / (a + b) for a, b in zip(d, d[1:])] + [d[-1]]
    def f(x):
        x = clamp(x, X[0], X[-1]); i = min(max(bisect.bisect_right(X, x) - 1, 0), n - 2); h = X[i + 1] - X[i]; t = (x - X[i]) / h
        return (2 * t ** 3 - 3 * t * t + 1) * Y[i] + (t ** 3 - 2 * t * t + t) * h * m[i] + (3 * t * t - 2 * t ** 3) * Y[i + 1] + (t ** 3 - t * t) * h * m[i + 1]
    return f
def line(*k):
    """Straight segments through (x, y) points, for pointed outlines."""
    k = sorted(k); X, Y = zip(*k)
    def f(x):
        x = clamp(x, X[0], X[-1]); i = min(max(bisect.bisect_right(X, x) - 1, 0), len(X) - 2); return mix(Y[i], Y[i + 1], (x - X[i]) / (X[i + 1] - X[i]))
    return f

class Hull:
    """A surface round an axis from rows (h, half width, front depth, back depth, squareness). frame turns (side, front, height) into a point."""
    def __init__(s, rows, frame=None):
        s.w, s.f, s.b, s.q = (curve(*[(r[0], r[i]) for r in rows]) for i in range(1, 5)); s.frame = frame or (lambda x, y, h: Vector((x, -y, h))); s.keel = lambda a, h: 0.
    def __call__(s, a, h, o=0.):
        r = math.radians(a); x, y = math.sin(r), math.cos(r); q = 2 / s.q(h); d = (s.f(h) if y >= 0 else s.b(h)) + o + s.keel(a, h)
        return s.frame((s.w(h) + o) * math.copysign(abs(x) ** q, x), d * math.copysign(abs(y) ** q, y), h)

def plate(it, S, a0, a1, top, bot, cols=(.25, .5, .75), rows=(.33, .67), off=0., rim='tblr', rw=.009, rise=.0028, bev=.0024, th=.0055, lip=.018, relief=None,
          bind=None, role='metal', fill=None, center=False, both=True, bevel='', taper=None, fade=None, inside=False, keep=False, name='plate', smooth=38, tone=0., rim_tone=.10, edges='tblr', back=None, dip=0., hollow=0., bw=.0042, bd=.0026, paired=False, in_tone=None, **k):
    """Outline: a runs a0(t)..a1(t), height runs top(s)..bot(s). center: draw the left half from a = a0 and mirror it into one piece.
    rim: sides with a raised border. edges: sides that get thickness (leave out sides hidden under another plate). fill: (role, options) for the field inside the rim.
    bevel: sides with a small plain chamfer, bw wide and bd deep. taper(u): rim width along an edge as a share of rw. fade(s, t): rim height as a share of rise. inside: also close the hidden side (2: with the rim's inner line, for plates that bend). back: (role, options) for the strip behind the edges. hollow: leave the hidden side open above this share of the height. dip: how much deeper that strip goes behind the lower edge, to close a gap to the piece below. paired: each point of the hidden side bends exactly like the point in front of it, so thin cloth cannot come through itself (not with center or both). in_tone: how much darker the hidden side is."""
    c = lambda q: q if callable(q) else (lambda _: q); a0, a1, top, bot, off = c(a0), c(a1), c(top), c(bot), off if callable(off) else (lambda s, t, o=off: o)
    if center: rim, edges, bevel = rim.replace('l', ''), edges.replace('l', ''), bevel.replace('l', '')
    P = lambda s, t: S(mix(a0(t), a1(t), s), mix(top(s), bot(s), t), off(s, t))
    def length(f): q = [f(i / 8) for i in range(9)]; return sum((x - y).length for x, y in zip(q, q[1:]))
    LS = [length(lambda s: P(s, i / 6)) for i in range(7)]; LT = [length(lambda t: P(i / 6, t)) for i in range(7)]; ls, lt = line(*[(i / 6, q) for i, q in enumerate(LS)]), line(*[(i / 6, q) for i, q in enumerate(LT)])
    def loops(inner, a, b):      # each loop: (distance from start or None, share, distance from end, on the rim)
        one = lambda e: [(e, 0., 1), (e, rw, 1), (e, rw + bev, 0)] if (a if e == 'a' else b) in rim else [(e, 0., -1), (e, bw, 0)] if (a if e == 'a' else b) in bevel else [(e, 0., 0)]
        return one('a') + [('m', q, 0) for q in inner] + one('b')[::-1]
    C, R = loops(cols, 'l', 'r'), loops(rows, 't', 'b'); tp = taper or (lambda u: 1.); at = lambda l, L, u=.5: l[1] * tp(u) / L if l[0] == 'a' else 1 - l[1] * tp(u) / L if l[0] == 'b' else l[1]; fd = fade or (lambda s, t: 1.)
    V = []; H = []
    for r in R:
        row, hh = [], []
        for q in C:
            u = at(q, ls(.5)); t = at(r, lt(u), u); s = at(q, ls(t), t); row.append(P(s, t)); hh.append((relief(s, t) if relief else 0.) * (not (r[2] > 0 or q[2] > 0) or bool(relief and keep)) + (rise * fd(s, t) if r[2] > 0 or q[2] > 0 else -bd if r[2] < 0 or q[2] < 0 else 0))
        V.append(row); H.append(hh)
    n, m = len(R), len(C); N = [[None] * m for _ in R]; mid = sum((p for r in V for p in r), Vector()) / (n * m)
    for i in range(n):
        for j in range(m):
            u = V[i][min(j + 1, m - 1)] - V[i][max(j - 1, 0)]; w = V[min(i + 1, n - 1)][j] - V[max(i - 1, 0)][j]; x = w.cross(u)
            if center and abs(V[i][j].x) < 1e-5: x.x = 0
            N[i][j] = x.normalized()
    SS = [min(1, max(0, at(C[j], ls(.5)))) for j in range(m)]; TT = [min(1, max(0, at(R[i], lt(.5)))) for i in range(n)]; Q = lambda s, t, o: S(mix(a0(t), a1(t), s), mix(top(s), bot(s), t), off(s, t) + o); e = sum(N[i][j].dot(Q(SS[j], TT[i], .02) - Q(SS[j], TT[i], 0)) for i in range(n) for j in range(m)); sg = 1 if e > 0 else -1
    v = [V[i][j] + N[i][j] * sg * H[i][j] for i in range(n) for j in range(m)]; nr = [N[i][j] * sg for i in range(n) for j in range(m)]; I = lambda i, j: i * m + j; F = []; Ff = []; T = []; Tf = []
    for i in range(n - 1):
        for j in range(m - 1):
            f = [I(i, j), I(i + 1, j), I(i + 1, j + 1), I(i, j + 1)]; f = f if sg > 0 else f[::-1]; a = (R[i][2] > 0 and R[i + 1][2] > 0) or (C[j][2] > 0 and C[j + 1][2] > 0); steep = not a and any(R[x][2] > 0 or C[y][2] > 0 for x in (i, i + 1) for y in (j, j + 1))
            if fill and not a and not steep: Ff.append(f); Tf.append(tone)
            else: F.append(f); T.append(tone + (rim_tone if a else -.05 if steep else 0))
    Fb = []; Tb = []; B = []                     # thickness: the border folds in, then a strip of the inner side
    if 't' in edges: B.append([(0, j) for j in range(m)])
    if 'b' in edges: B.append([(n - 1, j) for j in range(m)][::-1])
    if 'l' in edges: B.append([(i, 0) for i in range(n)][::-1])
    if 'r' in edges: B.append([(i, m - 1) for i in range(n)])
    inn, dep = {}, {}
    def inner(q):
        if q not in inn: inn[q] = len(v); v.append(v[I(*q)] - nr[I(*q)] * (th + H[q[0]][q[1]] * .5))
        return inn[q]
    def deep(q):
        if q not in dep:
            i, j = q; s = at(C[j], ls(.5)); t = at(R[i], lt(s), s); s = at(C[j], ls(t), t); ds = lip / ls(t) * (('l' in edges and j == 0) - ('r' in edges and j == m - 1)); dt = lip / lt(s) * (('t' in edges and i == 0) - ('b' in edges and i == n - 1)); dep[q] = len(v); p = P(clamp(s + ds), clamp(t + dt)); v.append(p - nr[I(i, j)] * (th + .001 + dip * (i == n - 1)))
        return dep[q]
    for L in B:
        for a, b in zip(L, L[1:]):
            q = [I(*a), I(*b), inner(b), inner(a)]; F.append(q if sg > 0 else q[::-1]); T.append(.16)
            if lip and not inside: q = [inner(a), inner(b), deep(b), deep(a)]; (Fb if back else F).append(q if sg > 0 else q[::-1]); (Tb if back else T).append(-.08 if back else -.35)
    if inside:
        A = [i for i, r in enumerate(R) if r[0] == 'm' or r[1] == 0 or inside == 2 and r[2] == 0]; D = [j for j, q in enumerate(C) if q[0] == 'm' or q[1] == 0 or inside == 2 and q[2] == 0]
        for i, i2 in zip(A, A[1:]):
            if TT[i] < hollow: continue
            for j, j2 in zip(D, D[1:]): q = [inner((i, j)), inner((i, j2)), inner((i2, j2)), inner((i2, j))]; (Fb if back else F).append(q if sg > 0 else q[::-1]); (Tb if back else T).append(in_tone if in_tone is not None else -.08 if back else -.4)
    sheets = [(F, T, role, k)] + ([(Ff, Tf, fill[0], {**k, **fill[1]})] if fill else []) + ([(Fb, Tb, back[0], {**k, **back[1]})] if back else []); r = []
    for f, t, ro, kk in sheets:
        if not f: continue
        if center: v2, f2 = wear.whole(v, f); t2 = t * 2; bo = False
        else: v2, f2, t2, bo = v, f, t, both
        ix = {}; f2 = [[ix.setdefault(x, len(ix)) for x in q] for q in f2]; v3 = [v2[x] for x in ix]
        r.append(it.put(v3, f2, ro, bind, None, bo, tone=t2, closed=False, name=name, smooth=smooth, **kk))
        if paired and bind: r[-1].setdefault('over', {}).update({ix[y]: (lambda _, w=v[I(*q)]: bind(w)) for q, y in (*inn.items(), *dep.items()) if y in ix})
    return r
def ridge(at=0., w=.12, h=.008):
    """A crease along the plate at share `at`: highest on the line, gone after a share w to each side."""
    return lambda s, t: h * max(0., 1 - abs(s - at) / w)

class Sweep:
    """A shell swept over a shoulder: a profile line in the x-z plane (inner end first) with an arc from front to back.
    Angle 0 is on the profile, minus is to the front; h is the share along the profile."""
    def __init__(s, pts, depth, drop, y):
        n = len(pts); L = [0.]
        for a, b in zip(pts, pts[1:]): L.append(L[-1] + math.dist(a, b))
        s.len = L[-1]; T = [q / L[-1] for q in L]; s.x, s.z = curve(*zip(T, [p[0] for p in pts])), curve(*zip(T, [p[1] for p in pts])); s.d, s.r, s.y = curve(*depth), curve(*drop), curve(*y)
    def __call__(s, a, h, o=0.):
        e = .02; x = Vector((s.x(h + e) - s.x(h - e), 0, s.z(h + e) - s.z(h - e))).normalized(); n = Vector((-x.z, 0, x.x)); r = math.radians(a); c = Vector((s.x(h), s.y(h), s.z(h)))
        return c + Vector((0, 1, 0)) * (s.d(h) + o) * math.sin(r) - n * (s.r(h) * (1 - math.cos(r))) + n * o * math.cos(r)

class Limb:
    """A surface round a limb that follows the body's real cross-section (its convex outline plus a clearance).
    Angle 0 points along `ref`, 90 along `second`. h runs in metres along d from origin; rows are (h, clearance) and the body is measured at each."""
    def __init__(s, b, bones, origin, d, ref, rows, second=(0, -1, 0), half=.016, pick=None):
        s.o, s.d = Vector(origin), Vector(d).normalized(); x = Vector(ref); s.x = (x - s.d * x.dot(s.d)).normalized(); y = s.d.cross(s.x); s.y = y if y.dot(Vector(second)) > 0 else -y; s.keel = lambda a, h: 0.; n = s.n = 48; A = [2 * math.pi * i / n for i in range(n)]; T = []; cx = []; cy = []
        for h, off, *_ in rows:
            q = [v - s.o for v, k in zip(b.V, b.dom) if k in bones and abs((v - s.o).dot(s.d) - h) < half and (not pick or pick(v))]; q = [(p.dot(s.x), p.dot(s.y)) for p in q]; c = [(max(p[i] for p in q) + min(p[i] for p in q)) / 2 for i in (0, 1)]
            U = [max((p[0] - c[0]) * math.cos(a) + (p[1] - c[1]) * math.sin(a) for p in q) + off for a in A]; r = [min(U[j] / math.cos(A[j] - a) for j in range(n) if math.cos(A[j] - a) > .25) for a in A]
            for _ in range(2): r = [(r[i - 1] + 2 * r[i] + r[(i + 1) % n]) / 4 for i in range(n)]
            T.append(r); cx.append((h, c[0])); cy.append((h, c[1]))
        s.r = [curve(*[(rows[k][0], T[k][i]) for k in range(len(rows))]) for i in range(n)]; s.cx, s.cy = curve(*cx), curve(*cy)
    def rad(s, a, h): q = (a % 360) / 360 * s.n; i = int(q) % s.n; return mix(s.r[i](h), s.r[(i + 1) % s.n](h), q - int(q))
    def __call__(s, a, h, o=0.): r = math.radians(a); k = s.rad(a, h) + o + s.keel(a, h); return s.o + s.d * h + s.x * (s.cx(h) + k * math.cos(r)) + s.y * (s.cy(h) + k * math.sin(r))
    def tuck(s, it, name, h0, h1, inset=.004, pick=None):
        """Draw the cloth layer `name` in behind this surface between two stations; both sides of the body."""
        for p in it.parts:
            if p['name'] != name: continue
            for i, v in enumerate(p['v']):
                sg = 1 if v.x >= 0 else -1; q = Vector((abs(v.x), v.y, v.z)); 
                if pick and not pick(q): continue
                q = q - s.o; h = q.dot(s.d)
                if not h0 < h < h1: continue
                x, y = q.dot(s.x) - s.cx(h), q.dot(s.y) - s.cy(h); r = math.hypot(x, y); m = s.rad(math.degrees(math.atan2(y, x)), h) - inset
                if m < r < m + .05: w = s.o + s.d * h + s.x * (s.cx(h) + x * m / r) + s.y * (s.cy(h) + y * m / r); p['v'][i] = Vector((w.x * sg, w.y, w.z))

def crease(w=12, k=.008, at=0.):
    """Keel for a hull or limb: a sharp center ridge k high that fades over w degrees."""
    return lambda a, h: k * max(0., 1 - abs((a - at + 180) % 360 - 180) / w)

def close_crown(it, name, c, r, dz=.012, k=.02, ridge=False):
    """Draw the small open ring where a skull or hood plate ends at the top together over the point c, so nothing shows through. Only points move; faces, their order and any texture layout stay. ridge: the two sides meet along a line instead of in a point."""
    n = 0
    for p in it.parts:
        if p['name'] != name: continue
        for i, v in enumerate(p['v']):
            if math.hypot(v.x - c.x, v.y - c.y) < r and abs(v.z - c.z) < dz: p['v'][i] = Vector((v.x * k, v.y, v.z)) if ridge else c + (v - c) * k; n += 1
    print('crown', name, n); assert n

def under(it, name, H, z0, z1, gone, share=.94, bind=None, wide=1.22, reach=None):
    """Take a cloth layer in behind a plate hull between two heights, and drop the faces that `gone(angle, height)` says are never seen."""
    for p in [p for p in it.parts if p['name'] == name]:
        dead = set()
        for i, v in enumerate(p['v']):
            if not z0 < v.z < z1: continue
            q = H.q(v.z); w, d = H.w(v.z), (H.f if v.y < 0 else H.b)(v.z); e = (abs(v.x / w) ** q + abs(v.y / d) ** q) ** (1 / q)
            if e > wide or abs(v.x) > (w + .03 if reach is None else reach): continue      # past the hull at the side is an arm
            if e > share: p['v'][i] = Vector((v.x * share / e, v.y * share / e, v.z))
            if bind and e > .7: p.setdefault('over', {})[i] = bind
            if gone(math.degrees(math.atan2(abs(v.x), -v.y)), v.z): dead.add(i)
        keep = [i for i, q in enumerate(p['f']) if not all(x in dead for x in q)]; p['tone'] = [p['tone'][i] for i in keep]; p['f'] = [p['f'][i] for i in keep]

def seat(it, H, lo, hi, bind, share=.70, name='trousers', y0=.030):
    """The hidden seat of the trousers moves as the plates over it do, and lies deeper at the sides, so it cannot break through them when a thigh is raised. bind(v): the plates' weights."""
    for p in [p for p in it.parts if p['name'] == name]:
        for i, v in enumerate(p['v']):
            if not (lo < v.z < hi and v.y > y0): continue
            q = H.q(v.z); e = (abs(v.x / H.w(v.z)) ** q + abs(v.y / H.b(v.z)) ** q) ** (1 / q); m = mix(1., share, soft((v.z - lo) / .05) * soft((abs(v.x) - .035) / .04)); s = min(1., m / e) if e > m else 1.
            p['v'][i] = Vector((v.x * s, v.y * s, v.z)); p.setdefault('over', {})[i] = bind(v)

def gore(it, b, H, bind, ramp, low, top=None, off=-.022, a=(18, 156), name='gore', role='wrap', cut='shirt', covered=None, wide=1.03, much=1., keep_front=0, sink=0, **k):
    """The closed side of the chest behind an armhole. The shirt there goes with the arm; this layer stays with the chest, so a raised arm never opens the armor. At rest it lies hidden just inside the shirt.
    covered(angle, height): where another layer hides the shirt as well, so it can go there too. wide: how far out from the hull the cut reaches. much: the share of a face's corners that must lie in the cut; below 1 also the faces between chest and sleeve go, which can bare skin. keep_front: the shirt in front of this angle stays, to cover the skin that swings forward with the arm. sink: how much deeper the upper front lies, so the shirt does not fall behind it when the arm swings forward."""
    o = off if callable(off) else (lambda s, t, c=off: c); off = lambda s, t: o(s, t) - sink * soft((s - .1) / .15) * (1 - soft((s - .68) / .2)) * (1 - soft((t - .45) / .3))
    top = b.J['LeftArm'].z + .012 if top is None else top
    for p in [p for p in it.parts if p['name'] == cut]:      # the shirt's own side would tear across the panel, so only its sleeve and what lies outside the panel stay
        def dead(v):
            q = H.q(v.z); e = (abs(v.x / H.w(v.z)) ** q + abs(v.y / (H.f if v.y < 0 else H.b)(v.z)) ** q) ** (1 / q); g = math.degrees(math.atan2(abs(v.x), -v.y)); return e < wide and (low + .02 < v.z < top - .015 and max(a[0] + 4, keep_front) < g < a[1] - 4 or covered is not None and abs(v.x) < b.J['LeftArm'].x - .012 and covered(g, v.z))
        keep = [i for i, q in enumerate(p['f']) if sum(dead(p['v'][x]) for x in q) < much * len(q)]; p['tone'] = [p['tone'][i] for i in keep]; p['f'] = [p['f'][i] for i in keep]
    return plate(it, H, a[0], a[1], top, low, cols=(.1, .22, .35, .5, .65, .78, .9), rows=(.2, .4, .6, .8), off=off, rim='', edges='', bind=bind, role=role, ramp=ramp, name=name, smooth=70, **k)
