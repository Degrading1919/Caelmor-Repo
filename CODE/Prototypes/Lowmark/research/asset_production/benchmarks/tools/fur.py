"""Combed fur for the Ash hound pelt, and small strap buckles."""
import math
from mathutils import Vector
from plate import curve, soft, clamp, mix

def local(S, a, h, dn=1):
    """A flat frame on a surface at (a, h), in metres: at(x, y, o), x along growing angle, y down the surface, o outward. dn: +1 if h grows downward, -1 if h is a height."""
    ka = 4 / max(1e-5, (S(a + 2, h) - S(a - 2, h)).length); kh = .02 / max(1e-5, (S(a, h + .01) - S(a, h - .01)).length) * dn
    return lambda x, y, o=0.: S(a + x * ka, h + y * kh, o)

def rnd(i, q, seed=1): return (math.sin(i * 12.9898 + (q + seed * 17) * 78.233) * 43758.5453) % 1

def coat(it, S, A, top, tip, n, bind, ramp, sweep=lambda a: 0., flick=lambda a: 0., depth=.12, o=(.008, .026, .018), furrow=.010, lift=.009, steps=(.34, .64), broad=lambda s: 1., dn=1, seed=1, name='fur', fade=.040, dark=0., both=False, smooth=150, **k):
    """One thick sheet of combed fur. n broad locks lie side by side: each has a rounded section and ends in a plump, tapering tip, and the valleys between them run up the whole sheet as furrows. Soft steps, at another place in each lock, let the hair seem to lie in layers although there is only one.
    A(s): the angle for a share s of the way along the edge; it should give even distances. top(a), tip(a): where the sheet starts and ends, as heights on S. sweep(a): how far the hair runs sideways, as a share of its length (toward growing angles). flick(a): how far only the ends bend sideways, as a share of depth. depth: length of the tips in metres. o: height over the surface at the top, in the middle and at the edge. lift: height of a step. steps: where they lie, as shares of the length. broad(s): makes the locks wider at some places. fade: length of the pale ends in metres."""
    r = lambda i, q: rnd(i, q, seed); C = []; X = [0.]; prof = curve((0, o[0]), (.35, mix(o[0], o[1], .85)), (.6, o[1]), (1, o[2]))
    for i in range(n): X.append(X[-1] + ((.62, 1.18)[i % 2] + .5 * r(i, 1)) * broad(i / n))          # broad and narrow locks
    D = [[d + (.075 if i % 2 else -.045) + .07 * (r(i, 7 + j) - .5) for j, d in enumerate(steps)] for i in range(n)]
    for i in range(n):
        s0, w = X[i] / X[-1], (X[i + 1] - X[i]) / X[-1]; k_ = (.70, .98)[i % 2] + .22 * r(i, 2); m0 = .22 * (r(i, 5) - .5)
        for c in (-1., -.62, 0., .62):
            s_ = s0 + w * (c + 1) / 2 + m0 * w * (1 - abs(c)); dd = [(x + y) / 2 for x, y in zip(D[i], D[max(0, i - 1)])] if c == -1 else [x + .055 * (1 - abs(c) / .62) - .01 for x in D[i]]; C.append((A(s_), k_ * (1 - abs(c) ** 1.5), -.46 * c * w / 2, c, s_, dd, A(s0 + w * (.5 + m0))))
    C.append((A(1), 0., 0., 1., 1., D[-1], A(1))); F = []; B = []; tn = []; W = []; held = lambda t: t if t < .5 else .5 + (t - .5) * .35
    for a, l, pull, c, s_, dd, ac in C:
        h0, h1 = top(a), mix(tip(a), tip(ac), .9 * (1 - c * c)); ka = 4 / max(1e-5, (S(a + 2, (h0 + h1) / 2) - S(a - 2, (h0 + h1) / 2)).length); kh = .02 / max(1e-5, (S(a, h1 + .01) - S(a, h1 - .01)).length) * dn; L = abs(h1 - h0) / abs(kh); d = min(depth, .80 * L); he = h1 + (l - .9) * d * kh; s = sweep(a); T = [(0., 0.)]; last = 0.; rd = 1 - abs(c) ** 2; fd = min(.30, fade / L)
        for x in dd: T += [(mix(last, x, .5), .45), (x, 1.), (x + .030, .08)]; last = x + .030
        T += [(mix(last, 1, .38), .25), (mix(last, 1, .74), .25), (1., 0.)]; m = len(T)
        for t, up in T:
            sm = soft(t / .22); end_ = soft((t - .78) / .22); x = s * L * t ** 1.4 + flick(a) * soft((t - .62) / .38) ** 1.5 * d; da = (A(clamp(s_ + pull)) - a) * soft((t - .45) / .55) ** 1.3; h = mix(h0, he, t); q = a + x * ka + da
            z = prof(t) + (furrow * (rd - .62) * sm + lift * up * (.25 + .75 * rd) * sm) * (1 - .55 * end_)
            W.append(S(a + s * L * held(t) ** 1.4 * ka, mix(h0, h1, held(t)), 0.)); F.append(S(q, h, z)); B.append(F[-1].copy() if t == 1 else S(q, h, max(.004, prof(t) - .62 * furrow - .002 - .010 * rd * (1 - end_))))
            tn.append(dark - .15 + .09 * soft(t / .5) - .11 * (1 - rd) * sm * (1 - .5 * end_) + .10 * (up - .30) * rd * sm + mix(.10, .34, rd) * soft((t - 1 + fd) / fd))
    I = lambda c, j: c * m + j; q = [[I(c, j), I(c + 1, j), I(c + 1, j + 1), I(c, j + 1)] for c in range(len(C) - 1) for j in range(m - 1)]; mid = [x for x in q if x[0] % m == m // 2]; sg = 0
    for x in mid: p = F[x[0]]; c = C[x[0] // m]; h = (top(c[0]) + tip(c[0])) / 2; nn = (F[x[1]] - p).cross(F[x[3]] - p); sg += nn.dot(S(c[0], h, .02) - S(c[0], h, 0.))
    q = q if sg > 0 else [x[::-1] for x in q]; fix = lambda p, ids: p.setdefault('over', {}).update({i: (lambda _, w=W[y]: bind(w)) for i, y in enumerate(ids)})          # the tips move almost as stiff pieces
    p = it.put(F, q, 'wrap', bind, None, both, ramp=ramp, name=name, smooth=smooth, vtone=tn, closed=False, **k); fix(p, range(len(F))); ix = {}
    # the underside, with fewer rows
    J = [m // 2, m - 3, m - 1]; keep = [[I(c, i), I(c + 1, i), I(c + 1, j), I(c, j)] for c in range(len(C) - 1) for i, j in zip(J, J[1:])]; keep = [[ix.setdefault(y, len(ix)) for y in (x[::-1] if sg > 0 else x)] for x in keep]
    p = it.put([B[y] for y in ix], keep, 'wrap', bind, None, both, ramp=ramp, name=name, smooth=smooth, vtone=[tn[y] - .08 for y in ix], closed=False, **k); fix(p, list(ix))

def buckle(it, S, a, h, bind, ramp, w, l, o, r=.0032, dn=1, both=True, name='buckle'):
    """A small square buckle with its pin, lying on a strap."""
    from hide import cord
    at = local(S, a, h, dn); c = at(0, 0, -.05); sq = lambda q: math.copysign(abs(q) ** .45, q)
    cord(it, [at(l * sq(math.cos(t)), w * sq(math.sin(t)), o) for t in [math.tau * (i + .5) / 12 for i in range(12)]], r, ramp, bind, name, loop=True, n=5, up=lambda p: p - c, role='metal', both=both)
    cord(it, [at(-l, 0, o + r * .6), at(l, 0, o + r * 1.1)], r * .7, ramp, bind, name, n=5, role='metal', both=both)
