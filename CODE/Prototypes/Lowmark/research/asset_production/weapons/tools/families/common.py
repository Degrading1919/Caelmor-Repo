# Small helpers for drawing in sheet pixels and for the fixed measures every family keeps.
import math
from mathutils import Vector
from wkit import Item, interp, TAU
class Px:
    """Sheet pixels to metres: pixel (ox, oy) lies at (0, z)."""
    def __init__(s, ox, oy, z, k, kx=None, mirror=False): s.ox, s.oy, s.z, s.k, s.kx = ox, oy, z, k, (kx or k) * (-1 if mirror else 1)
    def __call__(s, x, y): return ((x - s.ox) * s.kx, s.z + (s.oy - y) * s.k)
    def pts(s, text, h=0):
        """'x,y x,y:h ...': h in millimetres of half thickness, else the given one."""
        out = []
        for t in text.split(): p, _, q = t.partition(':'); x, y = p.split(','); out.append((*s(float(x), float(y)), float(q) / 1000 if q else h))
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
