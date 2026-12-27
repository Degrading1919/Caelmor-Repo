# Soft and layered shapes for the hide and cloth benchmark sets: offset surfaces, a mantle surface, rounded scales,
# wrapped strips, folded sleeves and legs, cords, and a leather shoe. Works together with plate.py.
import math
from mathutils import Vector
import armour as A
from plates import Foot, U, X
from plate import plate, curve, line, soft, clamp, mix, Limb
rad = math.radians

class Norm:
    """Any surface S(angle, height), with the offset taken along its true outward direction instead of sideways."""
    def __init__(s, S, away=None, da=2., dh=.006): s.S, s.away, s.da, s.dh = S, away, da, dh
    def __call__(s, a, h, o=0.):
        p = s.S(a, h)
        if not o: return p
        n = (s.S(a + s.da, h) - s.S(a - s.da, h)).cross(s.S(a, h + s.dh) - s.S(a, h - s.dh)); q = s.S(a, h, .01) - p if not s.away else p - s.away(p)
        if n.length < 1e-9: n = q
        n.normalize(); n = n if n.dot(q) > 0 else -n; return p + n * o

class Cape:
    """A surface that hangs from the neck over the shoulders. Side, front and back each have a profile of (distance from the axis, height),
    all with the same number of points; h runs 0 at the neck to 1 at the hem. Angles as elsewhere: 0 front, 90 left, 180 back."""
    def __init__(s, side, front, back, cy, q=2.3):
        T = lambda P, i: curve(*[(k / (len(P) - 1), p[i]) for k, p in enumerate(P)]); s.p = [(T(P, 0), T(P, 1)) for P in (side, front, back)]; s.cy, s.q = cy, q
    def ext(s, f, h): return f(h) if 0 <= h <= 1 else f(1) + (f(1) - f(.96)) / .04 * (h - 1) if h > 1 else f(0) + (f(.04) - f(0)) / .04 * h
    def __call__(s, a, h, o=0.):
        r = rad(a); x, y = math.sin(r), math.cos(r); S, D = s.p[0], s.p[1 if y >= 0 else 2]; e = lambda f: s.ext(f, h); k = 2 / s.q; c = y * y
        return Vector(((e(S[0]) + o) * math.copysign(abs(x) ** k, x), s.cy - (e(D[0]) + o) * math.copysign(abs(y) ** k, y), mix(e(S[1]), e(D[1]), c)))
    def share(s, h, n=180):
        """Angle for a share of the way round at height h (0 front, .25 left side, .5 back), by real distance."""
        P = [s(360 * i / n, h) for i in range(n + 1)]; L = [0.]
        for p, q in zip(P, P[1:]): L.append(L[-1] + (q - p).length)
        f = line(*[(l / L[-1], 360 * i / n) for i, l in enumerate(L)]); return lambda t: f(t % 1) + 360 * math.floor(t)

def leaf(k=.22, p=2., e=1.6, lean=0.):
    """Lower outline of a scale as a share of its length: full in the middle, rounded, k at the sides. lean moves the tip to one side."""
    def f(s): u = clamp(2 * s - 1, -1, 1); u = (u - lean) / (1 + abs(lean) * (1 if (u - lean) * lean < 0 else -1)) if lean else u; return k + (1 - k) * max(0., 1 - abs(clamp(u, -1, 1)) ** p) ** (1 / e)
    return f
def scale(it, S, a0, a1, top, tip, bind, ramp, edge=None, shape=None, belly=.006, lift=(.002, .012), twist=0., cols=(.10, .24, .38, .5, .62, .76, .90), rows=(.35, .68), rw=.008, rise=.0028, off=0., both=False, name='scale', fade=None, sides='', tuck=0., **k):
    """One rounded hide scale: soft belly across it, tip lifted off the layer below, one side raised (twist) so neighbours overlap. edge: ramp of a pale border, or None for a rolled edge."""
    g = shape or leaf(); q = dict(rim='b' + sides, fill=('wrap', dict(ramp=ramp)), rim_tone=.04, back=('wrap', dict(ramp=ramp))) if edge else dict(rim='', bevel='b' + sides)
    return plate(it, S, a0, a1, top, lambda s: top + (tip - top) * g(s), cols=cols, rows=rows, off=lambda s, t: off + mix(*lift, t) + twist * (s - .5) - tuck * (1 - soft(t / .4)), relief=lambda s, t: belly * (1 - (2 * s - 1) ** 2) * soft(t / .4 + .3), keep=True,
                 edges=k.pop('edges', 'blr'), th=k.pop('th', .0065), lip=k.pop('lip', .022), rw=rw, rise=rise, bev=.003, bind=bind, role='wrap', ramp=edge or ramp, both=both, name=name, smooth=k.pop('smooth', 62), fade=fade or (lambda s, t: .35 + .65 * soft((1 - abs(2 * s - 1)) / .7)), **q, **k)

def tube(it, b, st, n, off, name, ramp, start=0., cap=.10, ref=(-1, 0, -.3), both=True, smooth=64, bind='skin', minx=None, tone=0.):
    """Cloth round a limb: rings at stations (bone, share). off(i, angle, share along) gives the distance from the skin, so folds are drawn as offsets."""
    R = []; m = len(st)
    for i, (bn, t) in enumerate(st):
        c, w, f, d = b.frame(bn, t, ref)
        if i and 0 < i < m - 1:          # rings near a joint lean halfway
            d0 = (b.frame(*st[i - 1], ref)[0] - c).normalized(); d1 = (b.frame(*st[i + 1], ref)[0] - c).normalized(); d2 = (d1 - d0).normalized(); w = (w - d2 * w.dot(d2)).normalized(); f2 = d2.cross(w); f = f2 if f2.dot(f) > 0 else -f2
        r = []
        for j in range(n):
            a = (j + start + .5 * (i % 2)) / n * math.tau; v = w * math.cos(a) + f * math.sin(a); p = c + v * (min(b.ray(c, v) or cap, cap) + off(i, math.degrees(a), i / (m - 1)))
            if minx is not None: p.x = max(minx, p.x)
            r.append(p)
        R.append(r)
    C = [sum(r, Vector()) / n for r in R]; v = [p for r in R for p in r]; f = []; 
    for i in range(m - 1):
        for j in range(n):
            a, c, d, e = i * n + j, i * n + (j + 1) % n, (i + 1) * n + j, (i + 1) * n + (j + 1) % n; f += [[a, c, d], [c, e, d]] if i % 2 == 0 else [[a, c, e], [a, e, d]]
    near = lambda p: min(C, key=lambda c: (c - p).length); return it.put(v, f, 'wrap', bind, lambda p: p - near(p), both, ramp=ramp, name=name, smooth=smooth, closed=False, tone=tone)
def seam(it, a, b, J, d, cut, n, bind=None):
    """Join the first ring (n points) of sleeve `a` to the open armhole edge of shirt `b`, which has 10 points at distance `cut` along the arm.
    Call it as soon as the shirt is cut, then call the returned function when both are finished."""
    at = lambda v: abs((Vector((abs(v.x), v.y, v.z)) - J).dot(d) - cut); E = {}; S = [p for p in it.parts if p['name'] == b][0]; out = []
    for q in S['f']:
        for x, y in zip(q, q[1:] + q[:1]): k = (min(x, y), max(x, y)); E[k] = E.get(k, 0) + 1
    rim = {x for k, c in E.items() if c == 1 for x in k}
    for p in it.parts:
        if p['name'] != a: continue
        side = 1 if p['v'][0].x > 0 else -1; V = S['v']; T = sorted((i for i in rim if V[i].x * side > J.x - .06), key=lambda i: at(V[i]))[:10]
        R = p['v'][:n]; c = sum((V[i] for i in T), Vector()) / 10; u = (R[0] - c).normalized(); w = u.cross(Vector((d.x * side, d.y, d.z))).normalized(); T.sort(key=lambda i: math.atan2((V[i] - c).dot(w), (V[i] - c).dot(u)))
        def ring(g, o, T=T, V=V):
            L = [0.]; Q = [V[i] for i in T] + [V[T[0]]]
            for x, y in zip(Q, Q[1:]): L.append(L[-1] + (y - x).length)
            cu = [line(*[(l, q[x]) for l, q in zip(L, Q)]) for x in range(3)]; return [Vector([k(((g * i / n + o) % 1) * L[-1]) for k in cu]) for i in range(n)]
        g, o = min((sum((x - y).length for x, y in zip(R, ring(g, o / 40))), g, o / 40) for g in (1, -1) for o in range(40))[1:]; out.append((p, ring, g, o))
    def finish():
        for p, ring, g, o in out:
            for i, q in enumerate(ring(g, o)):
                p['v'][i] = q
                if bind: p.setdefault('over', {})[i] = bind
    return finish

def fold(u0, amp, a0, w=.07, lean=.05, arc=.65):
    """One soft fold: a raised roll across the limb, strongest at angle a0, that climbs by `lean` round it."""
    return lambda a, u: amp * math.exp(-((u - u0 - lean * math.sin(rad(a - a0))) / w) ** 2) * (1 - arc + arc * math.cos(rad(a - a0)))

def cord(it, P, r, ramp, bind, name, n=6, loop=False, both=False, ends=True, tone=.05, flat=1., up=None, role='wrap'):
    """A round cord or thick rolled edge along points. r may be a function of the share along; flat squeezes it."""
    m = len(P); R = r if callable(r) else (lambda t: r); v = []; f = []; prev = None
    for i, p in enumerate(P):
        d = (P[(i + 1) % m] - P[i - 1]) if loop else P[min(m - 1, i + 1)] - P[max(0, i - 1)]; d.normalize(); x = Vector(up(p)) if up else prev or d.orthogonal(); x = (x - d * x.dot(d)).normalized(); prev = x; y = d.cross(x); q = R(i / max(1, m - 1))
        v += [p + x * q * flat * math.cos(math.tau * j / n) + y * q * math.sin(math.tau * j / n) for j in range(n)]
    for i in range(m if loop else m - 1): f += [[i * n + j, i * n + (j + 1) % n, (i + 1) % m * n + (j + 1) % n, (i + 1) % m * n + j] for j in range(n)]
    if ends and not loop: f += [list(range(n))[::-1], list(range((m - 1) * n, m * n))]
    c = lambda p: min(P, key=lambda q: (q - p).length); return it.put(v, f, role, bind, lambda p: p - c(p), both, ramp=ramp, name=name, smooth=80, closed=False, tone=tone)

def strip(it, S, a0, a1, z0, z1, w, ramp, bind, name='reed', off=.012, n=9, both=True, th=.0045, **k):
    """A flat woven band laid on a surface from (a0, z0) to (a1, z1)."""
    f = (lambda s: mix(z0, z1, s)) if not callable(z0) else z0; inner = tuple(i / (n - 1) for i in range(1, n - 1))
    return plate(it, S, a0, a1, lambda s: f(s) + w / 2, lambda s: f(s) - w / 2, cols=inner, rows=(.5,), off=off if callable(off) else (lambda s, t: off), relief=lambda s, t: .0012, rim='', bevel='tb', edges=k.pop('edges', 'tblr'), lip=0, th=th, bind=bind, role='wrap', ramp=ramp, both=both, name=name, smooth=50, **k)

def land(it, S, reach=.05, skip=()):
    """How far the outermost piece built so far stands off the surface S at (angle, height), or None where there is none."""
    from mathutils.bvhtree import BVHTree
    v = []; t = []
    for p in it.parts:
        if p['name'] in skip: continue
        n = len(v); v += p['v']; t += [(n + q[0], n + q[i], n + q[i + 1]) for q in p['f'] for i in range(1, len(q) - 1)]
    T = BVHTree.FromPolygons(v, t)
    def f(a, h):
        p, q = S(a, h, reach), S(a, h, 0.); d = T.ray_cast(p, (q - p).normalized(), reach + .012)[3]; return None if d is None else reach - d
    return f
def beneath(low, high, gap=.0095, edge=.004, deep=.03):
    """Press the part of scale `low` that lies under scale `high` down until it is `gap` below the outer face of `high`, so no edge of it can come through. Both are lists of parts."""
    from mathutils.bvhtree import BVHTree
    for h in high:
        t = []
        for q in h['f']:
            for i in range(1, len(q) - 1):
                a, b, d = h['v'][q[0]], h['v'][q[i]], h['v'][q[i + 1]]; n = (b - a).cross(d - a)
                if n.length > 1e-10 and n.normalized().dot(Vector((a.x + b.x + d.x, a.y + b.y + d.y, .30)).normalized()) > .15: t.append((q[0], q[i], q[i + 1]))
        T = BVHTree.FromPolygons(h['v'], t)
        for p in low:
            for i, v in enumerate(p['v']):
                q, n, _, d = T.find_nearest(v, deep + .01)
                if q is None: continue
                e = (v - q).dot(n)
                if -gap < e < deep and (v - q - n * e).length < edge: p['v'][i] = v - n * (e + gap)
def strap(it, S, a0, a1, z, w, ramp, bind, n=15, lift=.0022, th=.0028, base=.006, loop=False, tail=None, close=False, **k):
    """A flat woven strap that lies on whatever is already there: its distance is measured from the pieces beneath it."""
    L = land(it, S); m = 2 * n; at = lambda G, i: G[i % m] if loop else G[clamp(i, 0, m)]; E = []
    for es in ((.35, .5, .65), (-.2, 0, .2), (-.65, -.5, -.35)) if close else ((-.7, -.5, -.25, 0, .25, .5, .7),) * 3:        # close: upper edge, middle and lower edge each lie on what is under them
        H = []
        for i in range(m + 1): s = i / m; q = [L(mix(a0, a1, s), z(s) + e * w) for e in es]; H.append(max([x for x in q if x is not None] + [base]))
        H = [max(at(H, i - 1), H[i], at(H, i + 1)) for i in range(m + 1)]; H = [(at(H, i - 1) + 2 * H[i] + at(H, i + 1)) / 4 for i in range(m + 1)]; E.append(line(*[(i / m, x) for i, x in enumerate(H)]))
    f = lambda s, t: mix(E[0](s), E[1](s), t * 2) if t < .5 else mix(E[1](s), E[2](s), t * 2 - 1)
    return strip(it, S, a0, a1, z, None, w, ramp, bind, off=lambda s, t: f(s, t) + lift - (tail(s) if tail else 0), n=n, th=th, **k)

def shoe(it, b, ramp, sole, top, smooth=58, finish=False, snug=.0085, grow=.005, nose=False, clean=False):
    """A plain leather boot foot: rounded toe, a vamp laid over the toe part, a quarter round the heel, a flat sole with a low heel. top: height where the shaft takes over."""
    F = Foot(it, b, ramp, b.cut['ankle'] + .055); D, W, d0, d1 = F.D, F.W, F.d0, F.d1; FT, TO = {'LeftFoot': 1}, {'LeftToeBase': 1}; f = (1., .94)[b.k]; H0 = .017
    it.parts = [p for p in it.parts if p['name'] != 'boot']; end = d1 - .026; T = Limb(b, F.fb, U * .030, D, U, [(d, .0075) for d in (d0 + .07, d0 + .115, d0 + .16, d1 - .075, end)], second=W, half=.026, pick=lambda v: v.z < .13); cl = curve((0, 1), (.010, .95), (.020, .82), (.029, .62), (.034, .40), *(((.0365, .05),) if nose else ())); tip = .0104 if nose else .007
    def arch(a, d, o=0.):
        h = min(d, end); p = T(clamp(a, -90, 90), h, o)
        if d > end: c = T(90, h).lerp(T(-90, h), .5); c = c - D * c.dot(D) + D * end; p = c + (p - c) * cl(d - end) + D * (d - end)
        e = clamp((abs(a) - 90) / 30); p.z = mix(p.z, H0 - .006, e); return p
    C = (.125, .25, .375, .5, .625, .75, .875); k = dict(role='wrap', ramp=ramp, smooth=smooth); toe = d1 - .078 * f
    plate(it, arch, -120, 120, toe - .014, d1 + tip, cols=C, rows=(.25, .5, .7, .84, .95) if nose else (.25, .5, .7, .86), off=0., rim='', edges='', bind=TO, name='toe', **{**k, 'smooth': 85 if nose else smooth}); cap = [arch(a, d1 + tip) for a in [-120 + 240 * c for c in (0,) + C + (1,)]]; it.put(cap, [list(range(9))], 'wrap', TO, lambda p: D, True, ramp=ramp, closed=False, name='toe', smooth=85 if nose else smooth)
    def vamp():
        base = lambda s, t: .0045 + (.0055 if clean else .002) * t; g = base
        if clean:       # the vamp lies on the quarter with a finished edge
            Q = land(it, arch); g = lambda s, t: max(base(s, t), min(.022 - .014 * soft((abs(2 * s - 1) - .55) / .25) * (t > .75), (max(Q(mix(-120, 120, clamp(s + e)), mix(d0 + .085, toe, t) + h) or 0 for e in (-.04, 0, .04) for h in (-.012, 0, .012))) + .0034) * (t < .75))
        plate(it, arch, -120, 120, (lambda s: d0 + .078 + .020 * abs(2 * s - 1) ** 2) if clean else d0 + .085, lambda s: toe + .012 - .016 * abs(2 * s - 1) ** 1.6, cols=C if not clean else (.07, .14, .22, .30, .40, .5, .60, .70, .78, .86, .93), rows=(.15, .3, .45, .6, .8) if clean else (.3, .6), off=g, rim='', bevel='tb' if clean else 'b', edges='tb' if clean else 'b', lip=.012, dip=.012 if clean else 0., bind=FT, name='vamp', **k)
    if not clean: vamp()
    N = Limb(b, ('LeftLeg', 'LeftFoot'), b.J['LeftFoot'] * 1., U, D, [(z - b.J['LeftFoot'].z, .0085 if z < .1 else snug) for z in (.030, .055, .080, .105, .135, max(.165, top))], second=W, half=.016, pick=lambda v: v.z > .012 and v.dot(D) < d0 + (.150 if v.z < .07 else .40)); hz = lambda z: z - b.J['LeftFoot'].z
    plate(it, N, 0, 360, hz(top), lambda s: hz(mix(.075, H0 - .006, soft((1 - abs(2 * s - 1) - .17) / .16))), cols=(.07, .14, .21, .28, .36, .44, .5, .56, .64, .72, .79, .86, .93), rows=(.2, .4, .6, .8), off=.0, rim='', bevel='t' if finish else '', edges='t' if finish else '', lip=.015, bind='skin', name='quarter', **k)
    if clean: vamp()
    # sole: the outline of everything above it, 15 mm thick, with a low heel
    sN = 1 if N(90, hz(.03)).dot(W) > N(-90, hz(.03)).dot(W) else -1; sT = 1 if arch(120, d0 + .12).dot(W) > arch(-120, d0 + .12).dot(W) else -1; side = [d0 + .10, d0 + .14, d0 + .18, end, d1 - .010, d1 + .003, d1 + .010]
    O = [arch(sT * 120, d, grow) for d in side] + [arch(-sT * 120, d, grow) for d in side[::-1]] + [N(-sN * a, hz(.030), grow) for a in (100, 125, 150)] + [N(180, hz(.030), grow)] + [N(sN * a, hz(.030), grow) for a in (150, 125, 100)]; n = len(O); G = sum(O, Vector()) / n
    if clean:       # follow the heel closely, and round the corners
        O = [arch(sT * 120, d, grow) for d in side] + [arch(-sT * 120, d, grow) for d in side[::-1]] + [N(-sN * a, hz(.030), .0025) for a in (100, 118, 136, 154)] + [N(180, hz(.030), .0025)] + [N(sN * a, hz(.030), .0025) for a in (154, 136, 118, 100)]; n = 28; O.append(O[0]); L = [0.]
        for p, q in zip(O, O[1:]): L.append(L[-1] + (q - p).length)
        cu = [line(*[(l, p[x]) for l, p in zip(L, O)]) for x in range(3)]; O = [Vector([c(L[-1] * i / n) for c in cu]) for i in range(n)]      # even spacing, then two soft passes
        for _ in (0, 1): O = [O[i - 1] * .25 + O[i] * .5 + O[(i + 1) % n] * .25 for i in range(n)]
        G = sum(O, Vector()) / n; O = [p + Vector((p.x - G.x, p.y - G.y, 0)).normalized() * .0030 for p in O]
        rim = sorted((math.atan2(p.y - G.y, p.x - G.x), math.hypot(p.x - G.x, p.y - G.y)) for p in O); rim = [(rim[-1][0] - math.tau, rim[-1][1])] + rim + [(rim[0][0] + math.tau, rim[0][1])]; ro = line(*rim)
        for p in it.parts:          # the upper stays inside the edge of the sole, so the sole shows as one clean line
            if p['name'] not in ('toe', 'vamp', 'quarter'): continue
            for i, v in enumerate(p['v']):
                if v.z > .046: continue
                x, y = abs(v.x) - G.x, v.y - G.y; r = math.hypot(x, y); m = ro(math.atan2(y, x)) - .0045 + .014 * soft((v.z - H0) / .029)
                if r > m: p['v'][i] = Vector((math.copysign(G.x + x * m / r, v.x), G.y + y * m / r, v.z))
    lift = lambda p: .0045 * soft((p.dot(D) - d0 - .085) / .012) * (1 - soft((p.dot(D) - d0 - .125) / .03)); v = [Vector((p.x, p.y, z)) for z in (H0, H0 - .003) for p in O] + [Vector((p.x, p.y, 0. + lift(p) - .002)) for p in O]; v[:n] = [p + (Vector((G.x, G.y, p.z)) - p).normalized() * (.0012 if clean else .003) for p in v[:n]]
    q = [[r * n + i, r * n + (i + 1) % n, (r + 1) * n + (i + 1) % n, (r + 1) * n + i] for r in (0, 1) for i in range(n)]; it.put(v, q + [list(range(n)), list(range(2 * n, 3 * n))], 'wrap', 'skin', lambda p: p - Vector((G.x, G.y, .007)), True, ramp=sole, smooth=34, name='sole', closed=False)
    return F, N, hz, arch
