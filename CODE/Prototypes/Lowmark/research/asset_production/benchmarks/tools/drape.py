# Weights for short capes and shoulder cloth, and tufts of bristle or fur. Works together with plate.py and hide.py.
import math
from mathutils import Vector
from mathutils.kdtree import KDTree
from plate import plate, soft, clamp, mix, line

def on_surface(w, pts):
    """Weights w taken at the nearest place on one surface, so both faces of a layer and the layers above and below it move alike."""
    T = KDTree(len(pts))
    for i, g in enumerate(pts): T.insert(g, i)
    T.balance()
    def f(p): q = [(g, 1 / (d + 1e-4) ** 2) for g, _, d in T.find_n(p, 4)]; return w(sum((g * k for g, k in q), Vector()) / sum(k for _, k in q))
    return f

def ride(w, P, loop=False):
    """For a roll lying on a cape: every ring takes the weights of the cape under its middle, so the roll keeps its round section."""
    return on_surface(w, [p.lerp(q, k / 6) for p, q in zip(P, P[1:] + (P[:1] if loop else [])) for k in range(6)])

def cape_bind(b, C, arm=.60, back=.45, start=.065):
    """A short cape: chest near the neck, shoulder over the shoulder, and part upper arm at the hem. arm and back: the arm's share at the hem in front and behind. start: how far from the middle the front begins to follow the shoulder."""
    x0 = b.J['LeftArm'].x
    def w(p):
        x = abs(p.x); r = soft((p.y - C.cy + .03) / .14); q = mix(soft((x - start) / .140), clamp((x - .02) / (x0 + .09)) ** 1.2, r); u = mix(arm, back, r) * soft((x - x0 + .01 + .03 * r) / (.13 + .05 * r)); S = 'Left' if p.x > 0 else 'Right'
        return {k: v for k, v in {'Spine2': 1 - q, S + 'Shoulder': q * (1 - u), S + 'Arm': q * u}.items() if v > 1e-4}
    return on_surface(w, [C(a * 4, h / 24) for a in range(90) for h in range(27)])

def cape_sleeve(b, vb, cb, J, d, cut, arm=None):
    """Weights for what lies under a cape: the armhole and the top of the sleeve take the cape's own, so neither can come through it when an arm crosses the chest. vb: weights of the trunk cloth, cb: of the cape. arm(p): weights of the free sleeve (default: the body's, arm bones only).
    Returns those for the armhole and those for the sleeve, which passes over to `arm` within 16 cm below `cut`."""
    def both(A, B, q):
        o = {}
        for a, m in ((A, 1 - q), (B, q)):
            for k, x in a.items(): o[k] = o.get(k, 0) + x * m
        return {k: x for k, x in o.items() if x > 1e-4}
    def free(p):      # the body's own weights, arm bones only: cloth on the inside of the arm must not pick up the chest beside it
        o = {k: x for k, x in b.weights(p).items() if 'Arm' in k or 'Hand' in k}; s = sum(o.values()); return {k: x / s for k, x in o.items()} if s > 1e-3 else {('Left' if p.x > 0 else 'Right') + 'Arm': 1}
    wb = lambda p: both(vb(p), cb(p), soft((abs(p.x) - J.x + .07) / .05))
    return wb, lambda p: both(wb(p), (arm or free)(p), soft(((Vector((abs(p.x), p.y, p.z)) - J).dot(d) - cut) / .16))

def raised(b, J, d, L, w):
    """The cloth under the arm goes with the arm, so it does not hang down as a torn pocket when the arm is raised. w: the weights to change; J, d, L: start, direction and length of the upper arm."""
    def g(p):
        q = Vector((abs(p.x), p.y, p.z)) - J; h = q.dot(d); r = q - d * h; k = .85 * soft((-r.z - .005) / .03) * soft((h - .01) / .05) * soft((abs(p.x) - J.x + .02) / .04); o = {n: x * (1 - k) for n, x in w(p).items()}; n = 'LeftArm' if p.x > 0 else 'RightArm'
        if h > .5 * L: return w(p)
        o[n] = o.get(n, 0) + k; return o
    return g

def tufts(it, S, A, top, tip, bind, ramp, n, name='bristle', teeth=3, lift=(.004, .016), fat=.008, over=.18, both=True, sweep=0., jit=1., **k):
    """A row of thick, pointed tufts lying on a surface. A(s): the angle along the row. top(s), tip(s): where they start and end. Each tuft ends in a few uneven teeth and lies partly over the last one."""
    rnd = lambda i, q: (math.sin(i * 12.9898 + q * 78.233) * 43758.5453) % 1
    for i in range(n):
        s0, s1 = (i - over) / n, (i + 1 + over) / n; m = 2 * teeth; pts = [(j / m, (.70 + .10 * rnd(i, j)) if j % 2 == 0 else 1. - .16 * jit * rnd(i, j + 9)) for j in range(m + 1)]; pts[0] = (0, .45); pts[-1] = (1, .45); z = line(*pts); c = (i + .5) / n
        lo = lambda s, z=z, c=c: mix(top(c), tip(c), z(s)); up = .0035 * (i % 2)
        plate(it, S, lambda t, s0=s0: A(s0) + sweep * t, lambda t, s1=s1: A(s1) + sweep * t, lambda s, c=c: top(c), lo, cols=tuple(j / m for j in range(1, m)), rows=(.45,), off=lambda s, t, up=up: up + mix(*lift, t), relief=lambda s, t: fat * (1 - (2 * s - 1) ** 2) * (1 - .55 * t) * soft(t / .2 + .15), keep=True, rim='', bevel='', edges='blr', th=.005, lip=.012, bind=bind, role='wrap', ramp=ramp, both=both, name=name, smooth=34, tone=.10 * (rnd(i, 5) - .5), **k)

def strands(it, S, A, top, tip, bind, ramp, n, name='bristle', w=.011, h=.007, lift=(.010, .020), slant=.0, jit=.30, seed=1, both=True, tone=0., **k):
    """A row of narrow, stiff strands of uneven length on a surface, each a three-sided spike with a ridge. A(s): angle along the row, top(s) and tip(s): where they start and end, lift: height over the surface at root and tip, slant: how far (in angle) a tip may lean to either side."""
    rnd = lambda i, q: (math.sin(i * 12.9898 + (q + seed * 17) * 78.233) * 43758.5453) % 1; v = []; f = []; t = []
    for i in range(n):
        s = clamp((i + .5 + .5 * (rnd(i, 1) - .5)) / n); a0 = A(s); a1 = a0 + slant * (2 * rnd(i, 2) - 1); z0 = top(s); z1 = mix(z0, tip(s), 1 - jit * rnd(i, 3)); up = .004 * (i % 2) + .003 * rnd(i, 4); b0 = len(v)
        C = [S(mix(a0, a1, u), mix(z0, z1, u), mix(*lift, u) + up) for u in (0, .5, 1)]; O = [S(mix(a0, a1, u), mix(z0, z1, u), mix(*lift, u) + up + .02) for u in (0, .5, 1)]
        for j, q in enumerate((.85, 1.)):
            x = (C[j + 1] - C[j]).normalized(); y = (O[j] - C[j]).normalized(); e = x.cross(y).normalized() * w * q * (.8 + .4 * rnd(i, 5)) / 2; v += [C[j] - e - y * .003, C[j] + y * h * (.7, 1.)[j], C[j] + e - y * .003]
        v.append(C[2]); g = tone + .10 * (rnd(i, 6) - .5)
        for a, b, c, d in ((0, 3, 4, 1), (1, 4, 5, 2)): f.append([b0 + a, b0 + b, b0 + c, b0 + d]); t.append(g - .06)
        f += [[b0 + 3, b0 + 6, b0 + 4], [b0 + 4, b0 + 6, b0 + 5]]; t += [g + .10] * 2
    m = [S(A(i / 40), mix(top(i / 40), tip(i / 40), .5), -.05) for i in range(41)]; return it.put(v, f, 'wrap', bind, lambda p: p - min(m, key=lambda q: (q - p).length), both, ramp=ramp, closed=False, name=name, smooth=30, tone=t, **k)
def nicks(seed=1, k=.22):
    """Width of a raw edge along its length: uneven, with a deeper cut now and then."""
    r = lambda i: (math.sin((i + seed * 31) * 12.9898) * 43758.5453) % 1; return line(*[(i / 24, 1 + k * (2 * r(i) - 1) - (.35 if i % 7 == seed % 7 else 0)) for i in range(25)])

def pressed(C, w, a1=360, u1=1.16):
    """Weights for several layers over one cape: each point takes the weights of the place on the bare cape C straight below it, so all layers bend side by side and cannot cross."""
    from mathutils.kdtree import KDTree
    P = [C(a, u1 * i / 58) for a in range(0, a1, 4) for i in range(59)]; T = KDTree(len(P)); [T.insert(p, i) for i, p in enumerate(P)]; T.balance(); W = {}
    def f(p):
        o = {}; q = [(i, 1 / (d + 1e-3) ** 2) for _, i, d in T.find_n(p, 5)]; s = sum(k for _, k in q)
        for i, k in q:
            if i not in W: W[i] = w(P[i])
            for n, x in W[i].items(): o[n] = o.get(n, 0) + x * k / s
        return {n: x for n, x in sorted(o.items(), key=lambda e: -e[1])[:4] if x > 1e-4}
    return f
