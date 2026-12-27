# Padded and woolly shapes: quilted panels with real diamond valleys, and lumpy rolls of fleece. Works together with plate.py.
import math
from mathutils import Vector
from plate import soft, clamp, mix, curve

def quilt(it, S, a0, a1, top, bot, nx, nz, puff, bind, ramp, off=0., name='quilt', both=True, warp=None, wa=None, tone=0., inner=.80, smooth=88, **k):
    """A quilted panel. The seams are edges of the mesh: nx diamonds across and nz up and down (halves allowed), each a broad cushion puff high that only falls away close to its seam. a runs a0(t)..a1(t), height runs top(s)..bot(s). warp and wa bend the spacing up and down, and across."""
    c = lambda q: q if callable(q) else (lambda _: q); A0, A1, T0, T1, O = c(a0), c(a1), c(top), c(bot), off if callable(off) else (lambda s, t: off); W = warp or (lambda t: t); V = wa or (lambda s: s); n, m = round(2 * nx), round(2 * nz); v = []; f = []; tn = []; idx = {}; ref = []
    def P(x, y, o): s, t = V(x / n), W(y / m); return S(mix(A0(t), A1(t), s), mix(T0(s), T1(s), t), O(s, t) + o)
    def node(x, y, o):
        q = (round(x, 3), round(y, 3))
        if q not in idx: idx[q] = len(v); v.append(P(x, y, o)); ref.append(P(x, y, o + .02))
        return idx[q]
    for i in range(n + 1):
        for j in range(m + 1):
            if (i + j) % 2 == 0: continue
            mid = node(i, j, puff * 1.05); C = [(i, j - 1), (i + 1, j), (i, j + 1), (i - 1, j)]; ok = [0 <= x <= n and 0 <= y <= m for x, y in C]
            for q in range(4):
                a, b = C[q], C[(q + 1) % 4]
                if not (ok[q] and ok[(q + 1) % 4]): continue
                h = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
                for a_, b_ in ((a, h), (h, b)):         # the seam also bends halfway, so the outline stays round
                    r = [[node(mix(i, x, k), mix(j, y, k), puff * u) for x, y in (a_, b_)] for k, u in ((1., 0.), (inner, .74), (.42, 1.))]
                    for w, (p, q_) in enumerate(zip(r, r[1:])): f.append([p[0], p[1], q_[1], q_[0]]); tn.append(tone + (-.12, .02)[w])
                    f.append([r[2][0], r[2][1], mid]); tn.append(tone + .03)
    F = []
    for q in f:
        nrm = sum(((v[q[i]] - v[q[0]]).cross(v[q[i + 1]] - v[q[0]]) for i in range(1, len(q) - 1)), Vector()); o = sum((ref[x] - v[x] for x in q), Vector()); F.append(q if nrm.dot(o) > 0 else q[::-1])
    return it.put(v, F, 'wrap', bind, None, both, ramp=ramp, closed=False, name=name, smooth=smooth, tone=tn, **k)

def fleece(it, P, r, bind, ramp, name='fleece', loop=False, both=True, n=8, lump=.26, step=1.0, seed=1, ends=.45, flat=1., up=None, tone=.02):
    """A thick, lumpy roll of fleece along points. r may be a function of the share along. step: distance between rings as a share of r. ends: how thin an open end gets. flat squeezes it toward `up`."""
    rnd = lambda i, j: (math.sin(i * 12.9898 + (j + seed * 13) * 78.233) * 43758.5453) % 1; R = r if callable(r) else (lambda t: r); Q = P + [P[0]] if loop else P; L = [0.]
    for p, q in zip(Q, Q[1:]): L.append(L[-1] + (q - p).length)
    cu = [curve(*[(l, p[i]) for l, p in zip(L, Q)]) for i in range(3)]; m = max(6, round(L[-1] / (R(.5) * step))); D = m if loop else m - 1; C = [Vector([c(L[-1] * i / D) for c in cu]) for i in range(m)]; v = []; f = []; t = []; x = None
    for i, p in enumerate(C):
        d = (C[(i + 1) % m] - C[i - 1]) if loop else C[min(m - 1, i + 1)] - C[max(0, i - 1)]; d.normalize(); x = Vector(up(p)) if up else x or d.orthogonal(); x = (x - d * x.dot(d)).normalized(); y = d.cross(x); u = i / D; e = 1. if loop else mix(ends, 1, min(1, min(i, m - 1 - i) / 1.6) ** .6); q = R(u) * e
        for j in range(n): a = math.tau * (j + .5 * (i % 2)) / n; g = q * (1 + lump * (2 * rnd(i, j) - 1)); v.append(p + x * math.cos(a) * g * flat + y * math.sin(a) * g)
    I = lambda i, j: (i % m) * n + j % n
    for i in range(m if loop else m - 1):
        for j in range(n):
            a, b, c, d = I(i, j), I(i, j + 1), I(i + 1, j), I(i + 1, j + 1); f += [[a, b, c], [b, d, c]] if i % 2 == 0 else [[a, b, d], [a, d, c]]; g = .10 * (rnd(i, j + 50) - .5); t += [tone + g] * 2
    if not loop: f += [list(range(n))[::-1], list(range((m - 1) * n, m * n))]; t += [tone] * 2
    near = lambda p: min(C, key=lambda q: (q - p).length); return it.put(v, f, 'wrap', bind, lambda p: p - near(p), both, ramp=ramp, closed=False, name=name, smooth=75, tone=t)

def toggle(it, p, n, ax, l, r, bind, horn, cord_, both=True, name='toggle'):
    """A horn peg, thick in the middle, lying at p with its length along ax, held by a leather loop. n points away from the body."""
    from hide import cord
    ax = (ax - n * ax.dot(n)).normalized(); y = n.cross(ax); cord(it, [p + ax * l * q + n * r * (.9 - .35 * abs(q) ** 2) for q in (-1, -.86, -.4, 0, .4, .86, 1)], lambda t: r * curve((0, .55), (.07, .95), (.3, .80), (.5, .72), (.7, .80), (.93, .95), (1, .55))(t), horn, bind, name, n=8, role='metal', both=both, tone=.04)
    cord(it, [p + y * q * r * 2.6 + n * r * (2.1 * math.cos(q * math.pi / 2) - .15) for q in (-1, -.6, -.2, .2, .6, 1)], r * .55, cord_, bind, name, n=6, both=both)
