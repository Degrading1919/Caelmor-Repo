"""Combed fur for the Ash hound pelt, and small strap buckles."""
import math
from mathutils import Vector
from plate import curve, soft, clamp, mix

def local(S, a, h, dn=1):
    """A flat frame on a surface at (a, h), in metres: at(x, y, o), x along growing angle, y down the surface, o outward. dn: +1 if h grows downward, -1 if h is a height."""
    ka = 4 / max(1e-5, (S(a + 2, h) - S(a - 2, h)).length); kh = .02 / max(1e-5, (S(a, h + .01) - S(a, h - .01)).length) * dn
    return lambda x, y, o=0.: S(a + x * ka, h + y * kh, o)

def rnd(i, q, seed=1): return (math.sin(i * 12.9898 + (q + seed * 17) * 78.233) * 43758.5453) % 1

def coat(it, S, A, top, tip, n, bind, ramp, sweep=lambda a: 0., flick=lambda a: 0., depth=.075, o=(.004, .012), furrow=.006, rows=(0, .2, .4, .58, .74, .88, 1), dn=1, seed=1, name='fur', fade=.045, dark=0., both=False, smooth=80, **k):
    """One continuous sheet of combed fur. Its own lower edge breaks into n large, plump, tapering tips, some with a nick at one side, and the valleys between them run up into the sheet as long furrows, so there are no roots and no separate blades.
    A(s): the angle for a share s of the way along the edge; it should give even distances. top(a), tip(a): where the sheet starts and ends, as heights on S. sweep(a): how far the hair runs sideways, as a share of its length (toward growing angles). depth: length of the tips in metres. o: height over the surface at the top and at the edge. fade: length of the pale ends in metres. flick(a): how far only the ends bend sideways, as a share of depth."""
    r = lambda i, q: rnd(i, q, seed); C = []; X = [0.]
    for i in range(n): X.append(X[-1] + .72 + .56 * r(i, 1))          # the tips differ in width
    for i in range(n):
        s0, w = X[i] / X[-1], (X[i + 1] - X[i]) / X[-1]; k_ = .80 + .40 * r(i, 2); side = 1 if r(i, 3) > .5 else -1; nick = r(i, 4) > .35; m0 = .16 * (r(i, 5) - .5)
        for c in (-1., -.68, -.36, 0., .36, .68):
            l = k_ * (1 - abs(c) ** 1.35) + (.16 if c == .36 * side else -.07 if c == .68 * side else 0.) * nick; C.append((A(s0 + w * (c + 1) / 2 + m0 * w * (1 - abs(c))), l, -.40 * c * w / 2, c, s0 + w * (c + 1) / 2 + m0 * w * (1 - abs(c))))
    C.append((A(1), 0., 0., 1., 1.)); F = []; B = []; tn = []; W = []; m = len(rows); held = lambda t: t if t < .5 else .5 + (t - .5) * .35
    for a, l, pull, c, s_ in C:
        h0, h1 = top(a), tip(a); ka = 4 / max(1e-5, (S(a + 2, (h0 + h1) / 2) - S(a - 2, (h0 + h1) / 2)).length); kh = .02 / max(1e-5, (S(a, h1 + .01) - S(a, h1 - .01)).length) * dn; L = abs(h1 - h0) / abs(kh); d = min(depth, .55 * L); he = h1 + (l - .9) * d * kh; s = sweep(a)
        for t in rows:
            e = soft((t - .5) / .5); x = s * L * t ** 1.4 + flick(a) * soft((t - .62) / .38) ** 1.5 * d; da = (A(clamp(s_ + pull)) - a) * soft((t - .45) / .55) ** 1.3; ff = furrow * (1 - 1.55 * c * c + .22 * math.cos(math.pi * 3 * c)) * soft((t - .12) / .35) * (1 - .70 * soft((t - .86) / .14)); h = mix(h0, he, t); q = a + x * ka + da; z = mix(o[0], o[1], t) + .004 * (r(int(a * 7), 6) - .5) * e
            W.append(S(a + s * L * held(t) ** 1.4 * ka, mix(h0, h1, held(t)), 0.)); F.append(S(q, h, z + ff)); B.append(F[-1].copy() if t == 1 else S(q, h, z + ff - .0025 - .5 * furrow * (1 - c * c))); tn.append(dark - .16 + .10 * soft(t / .6) + mix(.03, .30, max(0., 1 - c * c)) * soft((t - 1 + min(.34, fade / L)) / min(.34, fade / L)) - (.07 * c * c - .02) * soft(t / .4))
    I = lambda c, j: c * m + j; q = [[I(c, j), I(c + 1, j), I(c + 1, j + 1), I(c, j + 1)] for c in range(len(C) - 1) for j in range(m - 1)]; mid = [x for x in q if x[0] % m == m // 2]; sg = 0
    for x in mid: p = F[x[0]]; c = C[x[0] // m]; h = (top(c[0]) + tip(c[0])) / 2; nn = (F[x[1]] - p).cross(F[x[3]] - p); sg += nn.dot(S(c[0], h, .02) - S(c[0], h, 0.))
    q = q if sg > 0 else [x[::-1] for x in q]; fix = lambda p, ids: p.setdefault('over', {}).update({i: (lambda _, w=W[y]: bind(w)) for i, y in enumerate(ids)})          # the tips move almost as stiff pieces
    p = it.put(F, q, 'wrap', bind, None, both, ramp=ramp, name=name, smooth=smooth, vtone=tn, closed=False, **k); fix(p, range(len(F))); keep = [x[::-1] for x in q if min(y % m for y in x) >= 1]; ix = {}; keep = [[ix.setdefault(y, len(ix)) for y in x] for x in keep]
    p = it.put([B[y] for y in ix], keep, 'wrap', bind, None, both, ramp=ramp, name=name, smooth=smooth, vtone=[tn[y] - .04 for y in ix], closed=False, **k); fix(p, list(ix))

def buckle(it, S, a, h, bind, ramp, w, l, o, r=.0032, dn=1, both=True, name='buckle'):
    """A small square buckle with its pin, lying on a strap."""
    from hide import cord
    at = local(S, a, h, dn); c = at(0, 0, -.05); sq = lambda q: math.copysign(abs(q) ** .45, q)
    cord(it, [at(l * sq(math.cos(t)), w * sq(math.sin(t)), o) for t in [math.tau * (i + .5) / 12 for i in range(12)]], r, ramp, bind, name, loop=True, n=5, up=lambda p: p - c, role='metal', both=both)
    cord(it, [at(-l, 0, o + r * .6), at(l, 0, o + r * 1.1)], r * .7, ramp, bind, name, n=5, role='metal', both=both)
