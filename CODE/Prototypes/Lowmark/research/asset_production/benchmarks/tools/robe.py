# Long robe skirts: one shared cloth surface for all layers, weights that let the layers move alike, frayed hems, and twisted rope. Works together with plate.py and hide.py.
import math
from mathutils.kdtree import KDTree
from mathutils import Vector
from plate import Hull, plate, curve, line, soft, clamp, mix
from hide import cord

class Robe:
    """A skirt surface: a hull with folds that grow toward the hem (F) and gathers that die out below the belt (G). F and G hold (angle, half width, strength), the same on both sides. a may run past 360. hand: by how much (0 to 1) the layers are pressed together at the sides, at the height of the hands."""
    def __init__(s, rows, top, hem, F=(), G=(), f=1., deep=.040, pinch=.010, hand=0.): s.hand = hand; s.H = Hull(rows); s.top, s.hem, s.F, s.G, s.f, s.deep, s.pinch = top, hem, F, G, f, deep, pinch
    def wave(s, a, z):
        q = abs((a + 180) % 360 - 180); t = clamp((s.top - z) / (s.top - s.hem), 0, 1.1); g = soft(t / .06) * (1 - soft((t - .12) / .40)); b = lambda L: sum(k * math.exp(-((q - c) / w) ** 2) for c, w, k in L)
        return s.f * (s.deep * t ** 1.7 * b(s.F) + s.pinch * g * b(s.G))
    def __call__(s, a, z, o=0.):
        if s.hand and o > 0:          # beside the hanging hands the layers lie close to each other, so bare hands do not sink into the skirt
            o *= 1 - s.hand * soft((62 - abs(abs((a + 180) % 360 - 180) - 90)) / 34) * soft((z - .50) / .12) * soft((1.02 - z) / .10)
        return s.H(a, z, o + s.wave(a, z))
    def at(s, x, z, back=False):
        """Angle where the front (or back) of the surface is x metres to the left of the middle; x may be negative."""
        lo, hi = 0., 85.; q = abs(x); g = lambda m: abs(s(180 - m if back else m, z).x)
        for _ in range(24):
            m = (lo + hi) / 2
            if g(m) < q: lo = m
            else: hi = m
        r = 180 - lo if back else lo; return r if x >= 0 else 360 - r

def robe_bind(b, zt, zb, knee=.85, front=(.045, .115), back=(.010, .15), side=(.1, .1, 0.), low=None, even=False, knee_z=.16, knee_f=None):
    """Skirt cloth hangs from the hips. The middle is carried by both legs together, the sides go with their own leg. The bend at the knee is long and soft, so the layers fold without crossing. side: (from, over, share), by how much less the cloth at the sides follows the legs, so a wide hem stays wide when the legs close.
    The game keeps four bones per point. The hips are out before the knee begins, and `side` should begin where only one leg is left, or neighbouring points lose different bones and the layers tear through each other.
    low: `front` at the hem, if it should differ from higher up, so the hem in front of each shin goes with its own leg.
    knee_z: how far above the knee the cloth begins to follow the shin. Lower keeps it over a thigh that comes forward with a bent knee.
    knee_f: `knee` for the front. Knees are a little bent when standing; a front that follows the shins less hangs straight instead of drawing in toward the hem.
    even: at the hem in front, pass from leg to leg at an even rate. The cloth then goes with its leg sooner, without folding over itself when the legs close."""
    kz = b.J['LeftLeg'].z
    def w(p):
        a = soft((zt - p.z) / (zt - zb)) * (1 - side[2] * soft((abs(p.x) - side[0]) / side[1])); r = soft((p.y + .03) / .06); lo = soft((zt - .35 - p.z) / .35); f0, f1 = (mix(front[0], low[0], lo), mix(front[1], low[1], lo)) if low else (front[0] + .040 * lo, front[1]); s = (abs(p.x) - mix(f0, back[0], r)) / mix(f1, back[1], r); s = mix(soft(s), clamp(s), lo * (1 - r)) if even else soft(s); s = .5 + .5 * math.copysign(s, p.x); g = (knee if knee_f is None else mix(knee_f, knee, soft((p.y + .12) / .24))) * soft((kz + knee_z - p.z) / .42)
        o = {'Hips': 1 - a, 'LeftUpLeg': a * s * (1 - g), 'LeftLeg': a * s * g, 'RightUpLeg': a * (1 - s) * (1 - g), 'RightLeg': a * (1 - s) * g}
        return {k: v for k, v in o.items() if v > 1e-4}
    return w

def high_low(high, low, z0, z1):
    """Weights that pass from `low` at height z0 to `high` at z1. For a hem that stays wide when the legs close (`side` in robe_bind), while the cloth at the thigh still goes with the thigh; otherwise the raised leg comes through there."""
    def w(p):
        k = soft((p.z - z0) / (z1 - z0)); o = {}
        for m, q in ((high, k), (low, 1 - k)):
            if q > 0:
                for n, x in m(p).items(): o[n] = o.get(n, 0) + x * q
        return o
    return w

def behind(C, UA, inner, outer, top, push=.008, wide=(.18, .06)):
    """An under-robe whose columns lie behind those of the outer cloth. UA(share round, height): angle of the outer cloth there. Near the front it lies straight behind the outer cloth, not along its normal, so the step from leg to leg cannot push it through from either side.
    Returns the surface S(share, height, offset) and the pairs (place on it, place on the outer cloth) for `layer`."""
    def both(u, h, x=0.):
        q = UA(u, h); p, o = C(q, h, inner(h) + x), C(q, h, outer(h)); r = soft((.01 - o.y) / .06) * (1 - soft((abs(o.x) - wide[0]) / wide[1])) * soft((top - .10 - h) / .15); return Vector((mix(p.x, o.x, r), p.y + push * r, p.z)), o
    return (lambda u, h, x=0.: both(u, h, x)[0]), [both(i / 180, mix(.12, top, j / 60)) for i in range(180) for j in range(61)]

def layer(C, inner, outer, w, z0, z1, G=None):
    """Weights for a cloth layer: in front, each place takes those of the outer cloth exactly in front of it (same angle and height on C), so the two bend alike. Behind, it keeps its own. G: use these pairs (place on the layer, place on the outer cloth) instead."""
    G = G or [(C(a * 3, mix(z0, z1, h / 60), inner(mix(z0, z1, h / 60))), C(a * 3, mix(z0, z1, h / 60), outer(mix(z0, z1, h / 60)))) for a in range(120) for h in range(61)]; T = KDTree(len(G))
    for i, (g, _) in enumerate(G): T.insert(g, i)
    T.balance()
    def f(p):
        q = [(G[i], 1 / (d + 1e-4) ** 2) for _, i, d in T.find_n(p, 4)]; s = sum(k for _, k in q); d = sum(((o - g) * k for (g, o), k in q), Vector()) / s; return w(p + d * soft((.01 - p.y) / .06))
    return f

def fray(hem, n, seed=1, wavy=.006, nick=.018, every=3, cols=None):
    """A worn cloth edge over n columns: hem(s) with small uneven waves and torn nicks, large and small, at uneven distances, about 1.7 in `every` columns. cols: use these columns instead. Returns (columns, edge)."""
    r = lambda i, q: (math.sin(i * 12.9898 + (q + seed) * 78.233) * 43758.5453) % 1; n = n or len(cols) + 1; S = [i / n for i in range(n + 1)]; S = [s + (r(i, 1) - .5) * .85 / n if 0 < i < n else s for i, s in enumerate(S)]
    if cols: S = [0., *cols, 1.]; n = len(S) - 1
    e = line(*[(s, wavy * (r(i, 2) * 2 - 1) * (0 < i < n) + (nick * (1.45 if r(i, 4) < .3 else .75 if r(i, 4) < .6 else .4) * (.8 + .4 * r(i, 3)) if r(i, 5) < 1.7 / every and 0 < i < n else 0)) for i, s in enumerate(S)]); return tuple(S[1:-1]), (lambda s: hem(s) + e(s))

def rope(it, P, r, ramp, bind, name='rope', loop=False, both=False, twist=7., strands=3, n=9, tone=.04, **k):
    """A twisted rope along points: its cross-section has strands that wind round it. twist: length of one full turn in rope radii."""
    L = [0.]; Q = P + [P[0]] if loop else P
    for p, q in zip(Q, Q[1:]): L.append(L[-1] + (q - p).length)
    cu = [curve(*[(l, p[i]) for l, p in zip(L, Q)]) for i in range(3)]; step = r * 1.3; m = max(4, round(L[-1] / step)); turns = L[-1] / (r * twist * 2); turns = max(1, round(turns * strands)) / strands if loop else turns
    C = [Vector([c(L[-1] * i / (m if loop else m - 1)) for c in cu]) for i in range(m)]; v = []; f = []; t = []; x = None; X = []
    for i, p in enumerate(C):
        d = (C[(i + 1) % m] - C[i - 1]) if loop else C[min(m - 1, i + 1)] - C[max(0, i - 1)]; d.normalize(); x = x or d.orthogonal(); x = (x - d * x.dot(d)).normalized(); X.append((d, x.copy()))
    w = 0.
    if loop:            # close the frame without a jump
        d, x = X[-1]; d0, x0 = X[0]; y = (x - d0 * x.dot(d0)).normalized(); w = math.atan2(y.cross(x0).dot(d0), y.dot(x0))
    for i, p in enumerate(C):
        d, x = X[i]; y = d.cross(x); ph = math.tau * turns * i / (m if loop else m - 1) + w * i / m
        for j in range(n): a = math.tau * j / n; q = r * (.93 + .11 * math.cos(strands * a)); v.append(p + (x * math.cos(a + ph) + y * math.sin(a + ph)) * q)
    sh = round(turns * n) if loop else 0         # a loop closes a third of a turn further on, strand to strand
    for i in range(m if loop else m - 1):
        k_ = sh if i == m - 1 else 0
        for j in range(n): f.append([i * n + j, i * n + (j + 1) % n, (i + 1) % m * n + (j + 1 + k_) % n, (i + 1) % m * n + (j + k_) % n]); t.append(tone + (-.16 if j % 3 == 1 else .05))
    if not loop: f += [list(range(n))[::-1], list(range((m - 1) * n, m * n))]; t += [tone] * 2
    near = lambda p: min(C, key=lambda q: (q - p).length); return it.put(v, f, 'wrap', bind, lambda p: p - near(p), both, ramp=ramp, name=name, smooth=70, closed=False, tone=t, **k)
