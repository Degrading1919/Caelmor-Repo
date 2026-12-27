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
