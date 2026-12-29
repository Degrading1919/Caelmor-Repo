# Small helpers for drawing in sheet pixels and for the fixed measures every family keeps.
import math
from mathutils import Vector
from wkit import Item, interp, TAU
class Px:
    """Sheet pixels to metres: pixel (ox, oy) lies at (0, z)."""
    def __init__(s, ox, oy, z, k, kx=None, mirror=False): s.ox, s.oy, s.z, s.k, s.kx = ox, oy, z, k, (kx or k) * (-1 if mirror else 1)
    def __call__(s, x, y): return ((x - s.ox) * s.kx, s.z + (s.oy - y) * s.k)
    def pts(s, text, h=0):
        """'x,y x,y:h x,y:h:w ...': h in millimetres of half thickness, else the given one; w is the width of the edge band there."""
        out = []
        for t in text.split(): q = t.split(':'); x, y = q[0].split(','); out.append((*s(float(x), float(y)), float(q[1]) / 1000 if len(q) > 1 and q[1] else h, *([float(q[2]) / 1000] if len(q) > 2 else [])))
        return out
def mir(P): return [(-p[0], *p[1:]) for p in P]
def both(P): return [P, mir(P)]
def shift(P, d, h):
    """A line beside another, d metres to its left, at height h: a step between two levels."""
    out = []
    for i, p in enumerate(P):
        a, b = Vector(P[max(i - 1, 0)][:2]), Vector(P[min(i + 1, len(P) - 1)][:2]); t = (b - a).normalized(); out.append((p[0] - t.y * d, p[1] + t.x * d, h(i, p) if callable(h) else h))
    return out
def ball(it, name, mat, col, c, r, n=8, squash=(1, 1, 1), rows=4, **k):
    """Low round knob."""
    R = []
    for i in range(rows + 1): a = math.pi * i / rows; q = math.sin(a) * r; R.append([(c[0], c[1], c[2] - math.cos(a) * r * squash[2])] if i in (0, rows) else [(c[0] + q * math.cos(t) * squash[0], c[1] + q * math.sin(t) * squash[1], c[2] - math.cos(a) * r * squash[2]) for t in [(j + .5) / n * TAU for j in range(n)]])
    return it.loft(name, mat, col, R, smooth=70, **k)
def circle(n, r, ry=None, turn=.5): return [(r * math.cos(a), (ry or r) * math.sin(a)) for a in [(j + turn) / n * TAU for j in range(n)]]
def string(it, x, y, z, r=.0018, axis='y'):
    """Straight string in its own node. Bow: axis z; crossbow: axis y."""
    q = [(r * math.cos(a), r * math.sin(a)) for a in [j / 4 * TAU for j in range(4)]]
    R = [[(x + a, b, s * z) for a, b in q] for s in (-1, 1)] if axis == 'z' else [[(x + a, s * y, z + b) for a, b in q] for s in (-1, 1)]
    it.loft('string', 'waxed string', '#d1c5aa', R, smooth=70, node='string')
    it.empties.update(dict(string_top=(x, 0, z), string_bot=(x, 0, -z), nock=(x, 0, 0)) if axis == 'z' else dict(string_top=(x, -y, z), string_bot=(x, y, z), nock=(x, 0, z)))
def sym(P):
    """Right half, from the axis at the bottom to the axis at the top, made whole."""
    return P + [(-p[0], *p[1:]) for p in P[::-1] if abs(p[0]) > 1e-6]
def ax(P): return [(0, *P[0][1:])] + P[1:-1] + [(0, *P[-1][1:])]
def band(it, name, mat, col, z, h, r, n=8, bulge=1.16, oval=1., x=0): return it.turned(name, mat, col, [(z - h, r, x), (z, r * bulge, x), (z + h, r, x)], n=n, cap=(False, False), closed=False, oval=oval, smooth=30)
def tube(it, name, mat, col, secs, n=8, oval=1., **k): return it.turned(name, mat, col, secs, n=n, cap=(False, False), closed=False, oval=oval, **{'smooth': 60, **k})
def cross(it, name, mat, col, z0, z1, r, w=.0030, x=0):
    """One crossed lace on front and back."""
    for sy in (-1, 1):
        v, f = [], []
        for sx in (-1, 1):
            a, b = Vector((x - sx * r * .72, sy * r * .74, z0)), Vector((x + sx * r * .72, sy * r * .74, z1)); m = (a + b) / 2 + Vector((0, sy * r * .42, 0)); u = Vector((0, 0, w)); o = Vector((0, sy * w * .9, 0)); i = len(v)
            for p in (a, m, b): v += [p - u, p + o, p + u]
            for j in (0, 3): f += [(i + j, i + j + 3, i + j + 4, i + j + 1), (i + j + 1, i + j + 4, i + j + 5, i + j + 2)]
        p = it.part(f'{name}_{"fxb"[sy + 1]}', mat, col, v, f, smooth=40, closed=False)
def turnz(a): c, s = math.cos(a), math.sin(a); return lambda x, y, z: (x * c - y * s, x * s + y * c, z)
def horn(it, name, mat, col, P, w, t, up=(0, -1, 0), **k):
    """Tapering spike along P: w and t are half width and half thickness at the root, or lists."""
    n = len(P); f = lambda q, i: q[i] if isinstance(q, (list, tuple)) else q * (1 - i / (n - 1)) ** .8
    return it.rod(name, mat, col, P, lambda i, _: [(0, 0)] if i == n - 1 else [(f(w, i), 0), (0, f(t, i)), (-f(w, i), 0), (0, -f(t, i))], up=up, smooth=k.pop('smooth', 28), **k)
def box(it, name, mat, col, x0, x1, y, z0, z1, c=.004, **k):
    """Block along X with cut corners: half depth y."""
    R = lambda x, d: [(x, a, b) for a, b in ((-y + c + d, z0 + d), (y - c - d, z0 + d), (y - d, z0 + c + d), (y - d, z1 - c - d), (y - c - d, z1 - d), (-y + c + d, z1 - d), (-y + d, z1 - c - d), (-y + d, z0 + c + d))]
    return it.loft(name, mat, col, [R(x0, c), R(x0 + c, 0), R(x1 - c, 0), R(x1, c)], smooth=20, **k)
def dish(depth, a, b, y0=0): return lambda x, y, z: (x, y + y0 - depth * max(0, 1 - (x / a) ** 2 - (z / b) ** 2), z)
def pistol(it, mat, col, r=1.0):
    """The game's own hand grip of a crossbow: upright at the origin."""
    it.loft('hand_grip', mat, col, [[(ox + .0195 * r * k * x, .0165 * r * k * y, z) for x, y in circle(8, 1)] for z, k, ox in ((-.086, .92, .012), (-.078, 1.06, .010), (-.045, 1.0, .003), (0, 1.0, 0), (.030, 1.0, -.002))], smooth=60)
def sunk(P, h, d, w=.0022):
    """A sunk field: its lip at height h and its floor d lower, w further in. Returns the two lines; use P as its colour region."""
    from samples import offset_loop
    A = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1])); Q = [Vector(p[:2]) for p in (P if A > 0 else P[::-1])]; I = offset_loop(Q, [w] * len(Q)); g = h if callable(h) else (lambda x, z: h)
    o, i = [(p.x, p.y, g(p.x, p.y)) for p in Q], [(p.x, p.y, g(p.x, p.y) - d) for p in I]; return [o + o[:1], i + i[:1]]
def eased(P, closed=False, least=.040, turn=50):
    """One more point in the middle of every long, gently turning stretch, on the curve through its neighbours. Corners sharper than turn stay corners."""
    n = len(P); V = [Vector(p[:2]) for p in P]; out = []
    def bend(i): 
        if not closed and i in (0, n - 1): return 0
        a, b = V[i] - V[i - 1], V[(i + 1) % n] - V[i]; return math.degrees(a.angle(b, 0))
    for i in range(n):
        out.append(P[i]); j = (i + 1) % n
        if (j == 0 and not closed) or (V[j] - V[i]).length < least: continue
        a, b = P[i], P[j]; t0 = (V[j] - V[i - 1]) if (closed or i) and bend(i) < turn else V[j] - V[i]; t1 = (V[(j + 1) % n] - V[i]) if (closed or j < n - 1) and bend(j) < turn else V[j] - V[i]; l = (V[j] - V[i]).length
        m = (V[i] + V[j]) / 2 + (t0.normalized() - t1.normalized()) * l / 8; out.append((m.x, m.y, (a[2] + b[2]) / 2, *([(a[3] + b[3]) / 2] if len(a) > 3 and len(b) > 3 else [])))
    return out
def hollow(q, a, b, dip):
    """A flowing hollow between two ridges that meet at both ends, drawn with the same number of points. Returns its three lines and its outline."""
    A, B = q.pts(a), q.pts(b); A, B = eased(A, least=.035), eased(B, least=.035); A, B = (A, B) if len(A) == len(B) else (q.pts(a), q.pts(b)); return [A, B, [A[0]] + [((c[0] + d[0]) / 2, (c[1] + d[1]) / 2, max(.0015, min(c[2], d[2]) - dip)) for c, d in zip(A[1:-1], B[1:-1])] + [A[-1]]], [p[:2] for p in A] + [p[:2] for p in B[-2:0:-1]]
def vine(it, name, mat, col, P, flat=.75, n=6, up=(0, -1, 0), **k):
    """Round tendril through (x, y, z, radius); flat squeezes it front to back; radius 0 at the end makes a point."""
    return it.rod(name, mat, col, [p[:3] for p in P], lambda i, t: [(0, 0)] if P[i][3] <= 0 else circle(n, P[i][3], P[i][3] * flat), up=up, **{'smooth': 70, **k})
def helix(it, name, mat, col, r, z0, z1, a0, turns, w, t, n=10, x=lambda z: 0):
    """Ribbon wound round a shaft, thinning to nothing at both ends. r: radius or a function of z."""
    R = []
    for i in range(n + 1):
        u = i / n; a = a0 + turns * TAU * u; z = z0 + (z1 - z0) * u; k = max(.12, math.sin(math.pi * min(1, max(0, u))) ** .5); f = r(z) if callable(r) else r
        e = Vector(((z1 - z0) / turns / TAU, -f)).normalized() * (1 if turns > 0 else -1)      # across the ribbon: part along the shaft, part round it
        R.append([(x(z) + q * math.cos(a + d * e.y / f), q * math.sin(a + d * e.y / f), z + d * e.x) for q, d in ((f - .003, -w * k), (f + t * k, -w * k * .45), (f + t * k, w * k * .45), (f - .003, w * k))])
    return it.loft(name, mat, col, R, smooth=50)
def scroll(cx, cz, r, a0, turns, r0, r1, y=0, n=8, end=.22):
    """Points of a spiral that winds inward from radius r; the tendril thins from r0 to r1."""
    return [(cx + r * (1 - (1 - end) * u) * math.cos(a0 + turns * TAU * u), y, cz + r * (1 - (1 - end) * u) * math.sin(a0 + turns * TAU * u), r0 + (r1 - r0) * u) for u in [i / n for i in range(n + 1)]]
def fold(it, name, mat, col, P, crest=.15, sink=.004, **k):
    """Broad raised fold on a surface. P: (point, normal, half width, height); crest: how far its top lies to one side."""
    R = []
    for i, (c, n, w, h) in enumerate(P):
        c, n = Vector(c), Vector(n).normalized(); d = (Vector(P[min(i + 1, len(P) - 1)][0]) - Vector(P[max(i - 1, 0)][0])).normalized(); s = n.cross(d).normalized(); R.append([c - s * w - n * sink, c + s * w * (crest - .28) + n * h * .92, c + s * w * (crest + .22) + n * h, c + s * w - n * sink])
    return it.loft(name, mat, col, R, **{'smooth': 46, **k})
