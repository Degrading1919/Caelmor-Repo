# Round, hammered shapes: discs, domes and rolled edges, for sets without a straight line in them. Works together with plate.py.
import math
from mathutils import Vector
from plate import plate, soft, clamp, mix, curve, line

def spot(S, x0, z0, flat=0., side=1):
    """A patch of a hull seen straight from the front: at(u, v, o) is the point u to the left and v above (x0, z0), o outside the hull. flat: how far the patch stays a plane instead of following the hull."""
    def ang(x, z):
        lo, hi = -100., 100.
        for _ in range(26):
            m = (lo + hi) / 2
            if S(m, z).x < x: lo = m
            else: hi = m
        return (lo + hi) / 2
    yc = S(ang(x0, z0), z0).y
    def at(u, v, o=0.): a = ang(x0 + u, z0 + v); p = S(a, z0 + v); return Vector((p.x, mix(p.y, yc, flat) - o, p.z))
    return at
def round_(S, a0, h0, scale):
    """The same on a limb surface, where angles run round and heights along it. scale is the radius that turns an angle into a length."""
    return lambda u, v, o=0.: S(a0 + math.degrees(u / scale), h0 - v, o)

def dish(it, at, rx, ry, prof, bind, n=22, seat=-.004, both=True, name='dish', role='metal', out=None, wob=0., tone=0., smooth=48, **k):
    """A round plate on the patch at(u, v, o). prof: (share of the radius, height) from the middle outward; the last ring drops to seat. wob: small uneven steps of the edge, as from a hammer."""
    v = [at(0, 0, prof[0][1])]; w = lambda t: 1 + wob * (math.sin(2 * t + .7) + .6 * math.sin(5 * t + 2.1)); R = list(prof[1:]) + [(prof[-1][0], seat)]
    for r, h in R: v += [at(rx * r * w(q) * math.cos(q), ry * r * w(q) * math.sin(q), h) for i in range(n) for q in [math.tau * (i + .5) / n]]
    f = [[0, 1 + i, 1 + (i + 1) % n] for i in range(n)]; t = [tone + .04] * n
    for j in range(len(R) - 1): f += [[1 + j * n + i, 1 + j * n + (i + 1) % n, 1 + (j + 1) * n + (i + 1) % n, 1 + (j + 1) * n + i] for i in range(n)]; t += [tone + max(-.12, min(.2, (R[j][1] - R[j + 1][1]) * 14 * (j < len(R) - 2)))] * n
    c = at(0, 0, prof[0][1] - .06); return it.put(v, f, role, bind, out or (lambda p: p - c), both, tone=t, closed=False, name=name, smooth=smooth, **k)

class Dome:
    """A soft cap over a limb. P: outer line as (x, z) points, D: half depth, R: how far the sides reach down, all at the shares T. a runs -1 (front) to 1 (back)."""
    def __init__(s, P, D, R, T, y, arc=100): s.x, s.z = (curve(*[(t, p[i]) for t, p in zip(T, P)]) for i in (0, 1)); s.D, s.R = curve(*zip(T, D)), curve(*zip(T, R)); s.y, s.arc = y, math.radians(arc)
    def __call__(s, a, h, o=0.):
        q = clamp(h); e = .02; d = Vector((s.x(min(1, q + e)) - s.x(max(0, q - e)), 0, s.z(min(1, q + e)) - s.z(max(0, q - e)))).normalized(); m = Vector((-d.z, 0, d.x)); m = m if m.x + m.z > 0 else -m
        p = Vector((s.x(q), s.y, s.z(q))) + d * (h - q) * .2; r, w = s.R(q), s.D(q); t = a * s.arc; return p - m * r + m * (r + o) * math.cos(t) + Vector((0, 1, 0)) * (w + o) * math.sin(t)

def cross(it, S, a, h, bind, w=.017, l=.021, lift=.004, ramp=None, both=True, name='lace', r=.0032, bend=0.):
    """An X of rawhide lying on a surface at (angle, height). bend: how fast the surface falls away to the sides, 1 / (2 * radius)."""
    from slab import normal, slat
    n = normal(S, a, h); p = S(a, h) + n * lift; u = (S(a, h + .01) - S(a, h - .01)).normalized(); x = u.cross(n).normalized()
    for k in (1, -1):
        d = x * w * k + u * l; P = [p + d * t + n * (.0025 * (1 - t * t) * (1 + .9 * (k > 0)) - .004 * (abs(t) > .95) - bend * (w * t) ** 2) for t in (-1, -.5, 0, .5, 1)]; slat(it, P, [n] * 5, r, .0042, bind, name, role='wrap', ramp=ramp, both=both, smooth=60, tone=.05)

def rolled(it, S, a0, a1, t0, t1, roll='b', r=.0085, m=(14, 7), sit=.35, off=0., rn=6, loop=False, **k):
    """A plate whose edges are bent over a wire: a full round roll along the sides named in roll ('l', 'r', 't', 'b', joined where they meet). m: points along a horizontal and an upright side. sit: how far the roll stands out of the plate, as a share of r."""
    from hide import cord
    c = lambda q: q if callable(q) else (lambda _: q); A0, A1, T0, T1, O = c(a0), c(a1), c(t0), c(t1), off if callable(off) else (lambda s, t: off)
    plate(it, S, a0, a1, t0, t1, off=off, rim='', **k); P = lambda s, t: S(mix(A0(t), A1(t), s), mix(T0(s), T1(s), t), O(s, t) + r * sit); mh, mv = m; E = {'l': [(0, i / mv) for i in range(mv + 1)], 'b': [(i / mh, 1) for i in range(mh + 1)], 'r': [(1, 1 - i / mv) for i in range(mv + 1)], 't': [(1 - i / mh, 0) for i in range(mh + 1)]}; paths = []
    for e in 'lbrt':
        if e not in roll: continue
        if paths and paths[-1][-1] == E[e][0]: paths[-1] += E[e][1:]
        else: paths.append(list(E[e]))
    if len(paths) > 1 and paths[-1][-1] == paths[0][0]: paths[0] = paths.pop() + paths[0][1:]
    for p in paths:
        q = [P(*x) for x in p]; closed = loop or (q[0] - q[-1]).length < 1e-4
        for _ in range(2): q = [q[0]] + [(q[i - 1] + q[i] * 4 + q[i + 1]) / 6 for i in range(1, len(q) - 1)] + [q[-1]]
        if closed: q = q[:-1]
        cord(it, q, r, k.get('ramp'), k.get('bind', 'skin'), k.get('name', 'plate'), n=rn, loop=closed, both=k.get('both', True) , role=k.get('role', 'metal'), tone=.10)

class Cap:
    """A round shoulder cap: part of an egg shape, cut by one smooth round edge. c: middle, pole: where it bulges out, size: (along the pole, outward, front to back), reach: how far it comes down (degrees) toward (outside, front and back, neck). flare: how far the edge turns out."""
    def __init__(s, c, pole, size, reach, flare=0.): s.flare = flare; s.c, s.p, s.z, s.g = c, pole.normalized(), size, reach; s.o = Vector((s.p.z, 0, -s.p.x))
    def edge(s, q): c = math.cos(q); o, f, n = s.g; return f + (o - f) * max(0, c) ** 2 + (n - f) * max(0, -c) ** 2
    def __call__(s, q, k, o=0.):
        t = math.radians(s.edge(q)) * k; a, b, y = s.z; o += s.flare * max(0, (k - .7) / .3) ** 2; return s.c + s.p * (a + o) * math.cos(t) + (s.o * (b + o) * math.cos(q) + Vector((0, 1, 0)) * (y + o) * math.sin(q)) * math.sin(t)
    def build(s, it, bind, r=.0095, n=22, rows=(.22, .44, .64, .82, 1.), name='cap', th=.006, ramp=None):
        from hide import cord
        out = lambda p: p - s.c; at = lambda i: math.tau * i / n; v = [s(0, 0)] + [s(at(i), k) for k in rows for i in range(n)]; f = [[0, 1 + i, 1 + (i + 1) % n] for i in range(n)]; ring = lambda j, i: 1 + j * n + i % n
        for j in range(len(rows) - 1): f += [[ring(j, i), ring(j, i + 1), ring(j + 1, i + 1), ring(j + 1, i)] for i in range(n)]
        it.put(v, f, 'metal', bind, out, True, ramp=ramp, closed=False, name=name, smooth=60); w = [s(at(i), k, -th) for k in (1., .72) for i in range(n)]; it.put(w, [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], 'metal', bind, lambda p: s.c - p, True, ramp=ramp, closed=False, name=name, smooth=60, tone=-.2)
        cord(it, [s(at(i), 1., -th * .3) for i in range(n)], r, ramp, bind, name, n=6, loop=True, both=True, role='metal', tone=.10)
