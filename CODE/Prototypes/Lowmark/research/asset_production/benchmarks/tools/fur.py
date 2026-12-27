"""Pointed fur clumps, for the Ash hound pelt. Each clump is a closed piece that grows out of the pelt, thickest in the middle, with a bent tip that is paler than the rest."""
import math
from mathutils import Vector
from plate import curve, soft, clamp, mix

def local(S, a, h, dn=1):
    """A flat frame on a surface at (a, h), in metres: at(x, y, o), x along growing angle, y down the surface, o outward. dn: +1 if h grows downward, -1 if h is a height."""
    ka = 4 / max(1e-5, (S(a + 2, h) - S(a - 2, h)).length); kh = .02 / max(1e-5, (S(a, h + .01) - S(a, h - .01)).length) * dn
    return lambda x, y, o=0.: S(a + x * ka, h + y * kh, o)

def rnd(i, q, seed=1): return (math.sin(i * 12.9898 + (q + seed * 17) * 78.233) * 43758.5453) % 1

def clumps(it, S, L, bind, ramp, name='fur', dn=1, seed=1, tone=0., smooth=86, both=False, hold=.25, **k):
    """L: a list of dicts a, h (root), l (length), w (half width), lean (sideways share of the length), bend (curve of the tip), o (height at the root), up (height at the tip), t (thickness). hold: how much a clump bends with the cloth under it. At 0 it moves as one stiff piece, at 1 it crumples with every fold."""
    T = (0., .28, .56, .80); W = (.72, 1., .84, .50); K = (.10, .80, 1., .70); G = (-.12, -.06, .01, .16)
    for i, c in enumerate(L):
        v = []; f = []; tn = []; vt = []; at = local(S, c['a'], c['h'], dn); l, w, b0 = c['l'], c['w'], 0; th = c.get('t', .010); g = tone + .05 * (rnd(i, 3, seed) - .5); s_ = 1 if rnd(i, 4, seed) > .5 else -1; o0, o1 = c.get('o', .006), c.get('up', .014)
        X = lambda t: l * (c['lean'] * t + c['bend'] * t * t); O = lambda t: mix(o0, o1, t ** .8)
        for t, ws, kh in zip(T, W, K):
            d = c['lean'] + 2 * c['bend'] * t; n = math.hypot(1, d); cx, cy = 1 / n, -d / n
            for u, z in ((-1, 0), (-.50 - .06 * s_, .80 + .10 * s_), (.08 * s_, .92), (.50 - .06 * s_, .80 - .10 * s_), (1, 0)): q = u * w * ws; vt.append(G[T.index(t)] + (.03 if abs(u) < .2 else -.05 * abs(u))); v.append(at(X(t) + q * cx, l * t + q * cy, O(t) + z * th * kh))
        v.append(at(X(1), l, O(1) + th * .12)); vt.append(.40); e = b0 + 20
        for r in range(3):
            for j in range(4): a = b0 + r * 5 + j; f.append([a, a + 1, a + 6, a + 5]); tn.append(g)
            f.append([b0 + r * 5 + 4, b0 + r * 5, b0 + r * 5 + 5, b0 + r * 5 + 9]); tn.append(g - .16)
        for j in range(4): f.append([b0 + 15 + j, b0 + 16 + j, e]); tn.append(g)
        f += [[b0 + 19, b0 + 15, e], [b0 + j for j in range(5)][::-1]]; tn += [g - .05, g - .16]
        m = at(X(.35), l * .35); it.put(v, f, 'wrap', lambda p, m=m: bind(m + (p - m) * hold), None, both, ramp=ramp, name=name, smooth=smooth, tone=tn, vtone=vt, **k)          # color fades point by point, so no facet shows

def buckle(it, S, a, h, bind, ramp, w, l, o, r=.0032, dn=1, both=True, name='buckle'):
    """A small square buckle with its pin, lying on a strap."""
    from hide import cord
    at = local(S, a, h, dn); c = at(0, 0, -.05); sq = lambda q: math.copysign(abs(q) ** .45, q)
    cord(it, [at(l * sq(math.cos(t)), w * sq(math.sin(t)), o) for t in [math.tau * (i + .5) / 12 for i in range(12)]], r, ramp, bind, name, loop=True, n=5, up=lambda p: p - c, role='metal', both=both)
    cord(it, [at(-l, 0, o + r * .6), at(l, 0, o + r * 1.1)], r * .7, ramp, bind, name, n=5, role='metal', both=both)
