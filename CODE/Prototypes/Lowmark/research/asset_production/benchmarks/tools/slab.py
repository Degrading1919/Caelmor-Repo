# Flat, square-cut shapes for sets that are bolted together from slabs and bars, and the fitting of the soft layer
# under any plate set. Works together with plate.py.
import math
from mathutils import Vector
from plate import plate, soft, clamp, mix, Limb

class Flat:
    """Any surface S(angle, height) turned into flat panels: it is only read at the key angles and heights, and is straight between them."""
    def __init__(s, S, angles, heights, clear=False):
        s.S, s.A, s.H = S, sorted(angles), sorted(heights); s.keep = {}; s.add = {(a, h): 0. for a in s.A for h in s.H}
        for _ in range(3 if clear else 0):      # clear: move the corners out until no panel cuts below the surface it stands on
            s.keep = {}; need = {}
            for a0, a1 in zip(s.A, s.A[1:]):
                for h0, h1 in zip(s.H, s.H[1:]):
                    g = 0.
                    for i in range(1, 8):
                        for j in range(5): a, h = mix(a0, a1, i / 8), mix(h0, h1, j / 4); n = normal(S, a, h); g = max(g, (S(a, h) - s(a, h)).dot(n))
                    for k in ((a0, h0), (a1, h0), (a0, h1), (a1, h1)): need[k] = max(need.get(k, 0.), g)
            for k, g in need.items(): s.add[k] += g * .8
        s.keep = {}
    def at(s, a, h, o):
        k = (a, h, round(o, 5))
        if k not in s.keep: s.keep[k] = s.S(a, h, o + s.add[a, h])
        return s.keep[k]
    @staticmethod
    def seat(K, x):
        i = 0
        while i < len(K) - 2 and x > K[i + 1]: i += 1
        return K[i], K[i + 1], (x - K[i]) / (K[i + 1] - K[i])
    def __call__(s, a, h, o=0.):
        while a < s.A[0] - 1e-6 and a + 360 <= s.A[-1] + 1e-6: a += 360
        while a > s.A[-1] + 1e-6 and a - 360 >= s.A[0] - 1e-6: a -= 360
        a0, a1, u = s.seat(s.A, a); h0, h1, w = s.seat(s.H, h); return s.at(a0, h0, o).lerp(s.at(a1, h0, o), u).lerp(s.at(a0, h1, o).lerp(s.at(a1, h1, o), u), w)

def normal(S, a, h, o=0., da=1., dh=.004):
    n = (S(a + da, h, o) - S(a - da, h, o)).cross(S(a, h + dh, o) - S(a, h - dh, o)).normalized(); return n if n.dot(S(a, h, o + .01) - S(a, h, o)) > 0 else -n

def rivet(it, S, a, h, o, bind, r=.0080, k=.0055, both=True, n=7, **kw):
    """Dome rivet on a surface, standing o above it."""
    m = normal(S, a, h); it.stud(S(a, h) + m * o, m, r, k, n, 'metal', bind, both, **kw)

def slat(it, P, N, w, th, bind, name, role='metal', bev=.0025, both=True, wide=None, smooth=24, tone=0., out=None, **k):
    """A flat bar bent along the points P. N is the outward direction at each point, w half the width (a number or one per point), th the thickness."""
    m = len(P); v = []; f = []; t = []; ws = w if isinstance(w, (list, tuple)) else [w] * m
    for i, p in enumerate(P):
        d = (P[min(m - 1, i + 1)] - P[max(0, i - 1)]).normalized(); n = (N[i] - d * N[i].dot(d)).normalized(); x = d.cross(n); q = ws[i]; e = min(bev, q * .4)
        v += [p - x * q, p - x * q + n * (th - e), p - x * (q - e) + n * th, p + x * (q - e) + n * th, p + x * q + n * (th - e), p + x * q]
    for i in range(m - 1):
        for j in range(5): f.append([i * 6 + j, i * 6 + j + 1, i * 6 + j + 7, i * 6 + j + 6]); t.append(tone + (0., .20, .04, .20, 0.)[j])
    f += [list(range(6)), list(range((m - 1) * 6, m * 6))]; t += [tone + .1] * 2; mid = sum(P, Vector()) / m
    near = lambda p: min(range(m), key=lambda i: (P[i] - p).length); ends = (P[0] - P[1]).normalized(), (P[-1] - P[-2]).normalized()
    # faces are turned outward one by one, because a bar bent round the head has no single middle
    g = []
    for q, tt in zip(f, t):
        c = sum((v[i] for i in q), Vector()) / len(q); nn = (v[q[1]] - v[q[0]]).cross(v[q[2]] - v[q[0]])
        if len(q) == 6: ref = ends[0] if q[0] == 0 else ends[1]
        else: i = near(c); j = min(range(m), key=lambda i: (P[i] + N[i] * th * .4 - c).length); ref = c - (sum((v[x] for x in range((q[0] // 6) * 6, (q[0] // 6) * 6 + 12)), Vector()) / 12)
        g.append(q if nn.dot(ref) > 0 else q[::-1])
    return it.put(v, g, role, bind, None, both, tone=t, closed=False, smooth=smooth, name=name, **k)

def along(S, a0, a1, h0, h1, n, o=0.):
    """Points and outward directions on a surface from (a0, h0) to (a1, h1), for slat."""
    q = [(mix(a0, a1, i / (n - 1)), mix(h0, h1, i / (n - 1))) for i in range(n)]; N = [normal(S, *x) for x in q]; return [S(*x) + m * o for x, m in zip(q, N)], N

def slim(it, b, name, pad=.0065):
    """The sleeve lies close to the arm, so that it fits under the armor."""
    J, e = b.J['LeftForeArm'], b.E['LeftForeArm']; L = (e - J).length; Limb(b, ('LeftForeArm', 'LeftArm'), J, e - J, (1, 0, .3), [(h, pad) for h in (-.03, .02, .07, .12, .17, L - .01)]).tuck(it, name, .0, L + .03, 0., lambda v: v.x > b.J['LeftArm'].x + .03)
    J, e = b.J['LeftArm'], b.E['LeftArm']; L = (e - J).length; Limb(b, ('LeftForeArm', 'LeftArm', 'LeftShoulder'), J, e - J, (1, 0, .3), [(h, .003) for h in (.05, .09, .13, .17, L - .03)]).tuck(it, name, .035, L - .02, 0., lambda v: v.x > b.J['LeftArm'].x + .02)

def nape(it, b, up=.037):
    """Her collar layer stands a little higher behind, so that no skin shows under a helmet when she looks down."""
    if b.k == 0: return
    top = b.cut['neck'] + .006; y = b.J['Neck'].y
    for p in it.parts:
        if p['name'] != 'shirt': continue
        for v in p['v']:
            if abs(v.z - top) < .002 and v.y > y - .06: v.z += up * soft((v.y - y + .06) / .10); v.y += .002
