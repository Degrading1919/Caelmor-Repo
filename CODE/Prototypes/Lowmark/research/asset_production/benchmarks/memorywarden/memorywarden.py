# Memorywarden wrap: a dark green mound of stepped, heavy layers. Reference: benchmarks/references/Mage/05 Memorywarden wrap.png, build brief: benchmarks/briefs/mage/05_MEMORYWARDEN_WRAP.md.
# What makes it its own: side layers and middle panels end at different levels, like terraces down to the ground, each step bound in a broad band; a double square-cut shoulder wrap, deep double cuffs and the widest belt.
import armour as A, wear
from wear import Worn, shirt, trousers
from plates import *
from plate import close_crown, Hull, Limb, under, plate, curve, line, soft, clamp, mix, gore
from hide import Norm, Cape, beneath, tube, fold, cord, shoe, seam
from drape import cape_bind, cape_sleeve, pressed
from fur import buckle
from robe import Robe, robe_bind, layer, behind
from mathutils.bvhtree import BVHTree
GREEN = ('#121a14', '#223024', '#344636', '#526852'); MOSS = ('#1a2519', '#304230', '#485e45', '#6b8064'); DEEP = ('#0c120e', '#18211a', '#243026', '#3a483a'); OCHRE = ('#2e2410', '#574620', '#7a6533', '#a08a52'); CLAY = ('#2c170d', '#573220', '#7f4d33', '#ab7655')
BELT = ('#1c110b', '#38241a', '#543a2a', '#7a5a44'); IRON = ('#2a2c2e', '#54575a', '#85898c', '#c6cacc'); WRAP = ('#17140f', '#2b2621', '#423b34', '#625950'); SHOE = ('#1f130d', '#3a2619', '#573b2a', '#7b5a43'); SOLE = ('#130c08', '#241710', '#38261b', '#503a2c'); INK = ('#070a08', '#0d120e', '#151c17', '#212b23')
new = lambda b, n, slot: Worn(b, 'x', 'Memorywarden ' + n, slot, 'steel', 9000, metal=IRON, wrap=GREEN); Z = lambda b, m, f: (m, f)[b.k]; rad = math.radians; SP = lambda n: tuple(i / n for i in range(1, n))
hemmed = lambda ramp, rim='b', rw=.032, **k: dict(role='wrap', rim=rim, rw=rw, rise=.0022, bev=.0020, ramp=OCHRE, rim_tone=.0, fill=('wrap', dict(ramp=ramp)), back=('wrap', dict(ramp=ramp)), **k)      # a broad bound edge

def cape(b):
    if b.k == 0: return Cape([(.088, 1.480), (.146, 1.472), (.210, 1.458), (.272, 1.414), (.312, 1.345), (.346, 1.225), (.366, 1.13)], [(.104, 1.432), (.142, 1.388), (.176, 1.342), (.199, 1.300), (.210, 1.262), (.216, 1.200), (.218, 1.12)], [(.066, 1.496), (.092, 1.456), (.120, 1.398), (.142, 1.325), (.152, 1.255), (.156, 1.175), (.158, 1.10)], .060)
    return Cape([(.076, 1.426), (.121, 1.415), (.174, 1.402), (.229, 1.361), (.266, 1.306), (.297, 1.214), (.313, 1.14)], [(.088, 1.380), (.124, 1.340), (.164, 1.298), (.186, 1.264), (.193, 1.236), (.194, 1.190), (.194, 1.12)], [(.040, 1.442), (.062, 1.406), (.081, 1.351), (.097, 1.293), (.105, 1.242), (.109, 1.180), (.110, 1.11)], .045)
def trunk_hull(b):
    if b.k == 0: r = [(1.00, .150, .126, .126, 2.15), (1.05, .149, .127, .118, 2.15), (1.10, .151, .130, .124, 2.15), (1.16, .158, .133, .140, 2.2), (1.22, .169, .133, .158, 2.3), (1.29, .177, .132, .178, 2.4), (1.35, .178, .112, .180, 2.4), (1.42, .160, .080, .166, 2.3)]
    else: r = [(1.03, .140, .110, .106, 2.1), (1.08, .130, .112, .096, 2.1), (1.12, .130, .116, .094, 2.1), (1.17, .137, .123, .101, 2.2), (1.22, .147, .131, .114, 2.3), (1.265, .150, .129, .124, 2.35), (1.31, .146, .106, .126, 2.35), (1.38, .120, .066, .112, 2.2)]
    return Hull(r)
def calm(b, k=1., far=.035):
    """Cloth on the trunk: most of the pull of the arms goes to the chest, so it does not tear at the armhole."""
    def w(p):
        o = dict(b.weights(p)); q = k * (1 - soft((abs(p.x) - b.J['LeftArm'].x + .01) / far)); m = sum(o[n] for n in o if 'Arm' in n or 'Shoulder' in n) * q
        o = {n: x * (1 - q) if 'Arm' in n or 'Shoulder' in n else x for n, x in o.items()}; o['Spine2'] = o.get('Spine2', 0) + m; return o
    return w
def press(p, high, gap, reach=5):
    """Press a layer down below the cape, and let the dent run out over the neighbouring points, so no notch is left at the cape's edge."""
    v0 = [v.copy() for v in p['v']]; beneath([p], high, gap=gap, edge=.012, deep=.015 + gap); D = [a - b for a, b in zip(p['v'], v0)]; nb = [set() for _ in v0]
    for q in p['f']:
        for i, x in enumerate(q): nb[x].add(q[i - 1]); nb[q[i - 1]].add(x)
    at = {}
    for i, v in enumerate(v0): at.setdefault(tuple(round(c, 4) for c in v), []).append(i)
    for g in at.values():
        for x in g: nb[x].update(g)
    for _ in range(reach): D = [max([d] + [D[j] * (.72 if (v0[i] - v0[j]).length > .002 else 1.) for j in nb[i]], key=lambda q: q.length) for i, d in enumerate(D)]
    p['v'] = [a + d for a, d in zip(v0, D)]
def torso(b):
    it = new(b, 'Robe', 'torso'); f = (1., .9)[b.k]; shirt(it, ramp=GREEN, hem=.028, collar=.004); H = trunk_hull(b); hem = Z(b, 1.044, 1.090); C = cape(b); CN = Norm(C); J, e = b.J['LeftArm'], b.E['LeftArm']; vb = calm(b); cb0 = cape_bind(b, C, arm=.44, back=.56, start=.125); SPN = {'Spine2': 1}
    def cb(p):          # in front the wrap stays more with the chest, or its corner folds over itself when an arm crosses
        x = abs(p.x); t = .55 * soft((x - .02) / .08) * (1 - soft((p.y - C.cy + .02) / .08)) * (1 - soft((x - J.x - .03) / .09)); o = {n: q * (1 - t) for n, q in cb0(p).items()}; o['Spine2'] = o.get('Spine2', 0) + t; return {n: q for n, q in o.items() if q > 1e-4}
    cb = pressed(CN, cb, u1=1.25)
    # heavy crossed cloth, plain
    top = lambda a: Z(b, 1.285, 1.240) + .115 * f * abs(math.cos(rad(a))) ** .9; k = dict(role='wrap', bind=vb, smooth=68, th=.005); R = (.16, .32, .48, .62, .74, .85, .93); tw = Z(b, .78, .655); bl = lambda t: (.010 * soft((t - tw + .28) / .25) - .030 * soft((t - tw) / .16)) * f
    plate(it, H, 66, 180, lambda s: top(mix(66, 180, s)), hem, cols=SP(8), rows=R, off=lambda s, t: .002 + bl(t), rim='', edges='', center=True, ramp=GREEN, name='coat', **k)
    eR = lambda t: mix(30, -10, t ** .9)
    plate(it, H, 80, lambda t: eR(t) - 16, lambda s: top(mix(80, 14, s)) - .003, hem, cols=SP(9), rows=R, off=lambda s, t: .0095 + bl(t) - .0055 * soft((s - .68) / .14), rim='', edges='', both=False, ramp=GREEN, name='front', **k)
    plate(it, H, -80, eR, lambda s: top(mix(-80, 30, s)) - .003, hem, cols=SP(12), rows=R, off=lambda s, t: .0095 + bl(t) + .005 * soft((s - .85) / .15), both=False, bevel='r', edges='r', name='front', lip=.010, bind=vb, smooth=68, th=.006, **hemmed(GREEN, 'r', .020))
    # the shoulder wrap: two thick layers, one over the other, cut square in front and blunt behind
    def low(zf):
        def g(a):
            u, w = 0., 1.2
            for _ in range(24): m = (u + w) / 2; u, w = (m, w) if CN(a, m).z > zf(a) else (u, m)
            return u
        return line(*[(a, g(a)) for a in range(0, 361, 5)])
    hz = Z(b, 1.196, 1.212); fz = Z(b, 1.150, 1.158); bz = Z(b, 1.098, 1.116)
    def zf(d, u=0.): return lambda a: (lambda q: line((0, fz + d), (30, fz + d), (62, hz + d - .004), (92, hz + d), (125, hz + d - .010), (166, bz + d + .008), (180, bz + d))(q))(min(a % 360, 360 - a % 360))
    for d, o0, a_, name, ramp in ((0., .006, 27, 'cape', GREEN), (.052 * f, .021, 31, 'yoke', MOSS)):
        g = low(zf(d)); A0 = lambda t, a_=a_: mix(7, a_, soft(t * 1.1)); an = lambda s, a_=a_: mix(a_, 360 - a_, s); cs = tuple((q - a_) / (360 - 2 * a_) for q in (42, 54, 66, 78, 90, 102, 116, 132, 148, 164, 180, 196, 212, 228, 244, 258, 270, 282, 294, 306, 318))
        plate(it, CN, A0, lambda t, A0=A0: 360 - A0(t), .06 if name == 'cape' else .04, lambda s, g=g, an=an: g(an(s)), cols=cs, rows=(.2, .4, .58, .74, .88), off=lambda s, t, o0=o0: o0 + .005 * t + (.014 if o0 < .01 else .004) * t ** 3, both=False, bind=cb, name=name, smooth=66, th=.008, lip=.022, edges='blr', bevel='blr', **hemmed(ramp, 'blr', .020))
    # two clay toggles hold it in front
    for h in Z(b, (1.392, 1.350), (1.336, 1.298)):
        u, w = 0., 1.2
        for _ in range(24): m = (u + w) / 2; u, w = (m, w) if CN(12, m).z > h else (u, m)
        p = CN(12, u, .040); p = Vector((0, p.y - .004, p.z)); cord(it, [p + Vector((x * .044 * f, .006 * abs(x) ** 2, 0)) for x in (-1, -.94, -.6, -.2, .2, .6, .94, 1)], lambda t: (.0045, .0085, .0100, .0105, .0105, .0100, .0085, .0045)[round(t * 7)] * f, CLAY, SPN, 'toggle', n=8)
        cord(it, [p + Vector((math.cos(q) * .013 * f, .004 + .010 * math.sin(q), math.sin(q) * .0125 * f)) for q in [math.tau * i / 10 for i in range(10)]], .0032, BELT, SPN, 'toggle_loop', n=5, loop=True)
    # collar and two heavy folds of the hood round the neck
    if b.k == 0: r = [(1.42, .108, .086, .128, 2.1), (1.47, .097, .082, .126, 2.1), (1.525, .088, .080, .112, 2.1)]
    else: r = [(1.36, .092, .076, .096, 2.1), (1.41, .083, .076, .092, 2.1), (1.462, .076, .080, .084, 2.1)]
    t0 = Z(b, 1.506, 1.442); plate(it, Hull(r), 0, 180, curve((0, t0 - .078 * f), (.14, t0 - .050 * f), (.34, t0 - .010), (.6, t0), (1, t0 + (.004, .030)[b.k])), t0 - .10 * f, cols=SP(8), rows=(.4,), off=lambda s, t: .004 + .004 * (1 - t), rim='', bevel='t', edges='t', th=.007, lip=.05, bind='skin', center=True, role='wrap', ramp=DEEP, name='collar', smooth=66)
    mid = curve((0, .12), (30, .06), (90, .0), (180, -.02)); g = curve((0, .55), (30, .74), (90, 1.), (180, 1.25))
    for i, (h0, h1, am, o) in enumerate(((.10, .29, .015, .028), (-.04, .17, .020, .031))):
        plate(it, CN, 0, 180, lambda s, h0=h0: mid(180 * s) + h0 * g(180 * s), lambda s, h1=h1: mid(180 * s) + h1 * g(180 * s), cols=SP(12), rows=(.18, .42, .68, .88), off=o, relief=lambda s, t, am=am: am * f * (1 + .25 * s) * math.sin(math.pi * clamp(t)) ** .75, keep=True, rim='', bevel='b', edges='b', th=.006, lip=.014, center=True, bind=lambda p: SPN, role='wrap', ramp=GREEN, name='cowl', smooth=74)
    # wide sleeves with a deep cuff turned back twice
    d = (e - J).normalized(); L = (e - J).length; cut = .32 * L; n_ = 14; wb, sb = cape_sleeve(b, vb, cb, J, d, cut)
    st = [('LeftArm', t) for t in (.32, .42, .52, .64, .76, .89)] + [('LeftForeArm', t) for t in (.0, .12, .24, .36, .48)]; gr = (.002, .004, .009, .014, .019, .024, .028, .032, .035, .038, .040); F = [fold(.40, .010 * f, 30, .06, .05), fold(.56, .012 * f, 210, .06, .05)]
    tube(it, b, st, n_, lambda i, a, u: gr[i] * f + sum(q(a, u) for q in F) * soft(u * 6), 'sleeve', GREEN, cap=Z(b, .064, .062), start=.5, smooth=70, bind=sb); sl = it.parts[-2:]; m = len(st)
    G = sl[0]['v'] if sl[0]['v'][-1].x > 0 else sl[1]['v']; ring = lambda i: [G[i * n_ + j].copy() for j in range(n_)]; ctr = lambda q: sum(q, Vector()) / len(q)
    def at(u, o):         # a ring round the sleeve, u stations from the elbow end, o metres outside it; below the last station it runs on along the arm
        i = min(int(u), m - 2); q, w = ring(i), ring(i + 1); P = [a.lerp(c, u - i) if u <= m - 1 else c + (c - a) * (u - m + 1) for a, c in zip(q, w)]; c = ctr(P); return [p + (p - c).normalized() * o for p in P]
    def cuff(us, os, ramp, name, inner):
        W_ = [at(u, o * f) for u, o in zip(us, os)]; k_ = len(W_); I = lambda r_, j: r_ * n_ + j % n_; cs = [ctr(q) for q in W_]; it.put([p for q in W_ for p in q], [[I(r_, j), I(r_, j + 1), I(r_ + 1, j + 1), I(r_ + 1, j)] for r_ in range(k_ - 1) for j in range(n_)], 'wrap', sb, (lambda p: min(cs, key=lambda c: (c - p).length) - p) if inner else (lambda p: p - min(cs, key=lambda c: (c - p).length)), True, ramp=ramp, closed=False, name=name, smooth=52)
    E = m - 1
    cuff((E - 3.1, E - 3.15, E - 2.8, E - 1.2, E - 1.1, E - 1.0), (.000, .011, .015, .019, .015, .004), MOSS, 'cuff', False)            # upper turn
    cuff((E - 1.35, E - 1.40, E - .35), (.004, .022, .026), MOSS, 'cuff', False); cuff((E - .35, E - .32, E + .42, E + .47, E + .42), (.025, .029, .031, .025, .013), OCHRE, 'cuff_edge', False)       # lower turn with its band
    cuff((E + .42, E - .2, E - 1.6), (.014, -.004, -.012), DEEP, 'sleeve_lining', True)
    tube(it, b, [('LeftForeArm', t) for t in (.04, .12, .20, .28, .36)], 12, lambda i, a, u: .0055 - .003 * (i == 4), 'undersleeve', WRAP, cap=Z(b, .062, .060), bind=sb)
    for p in it.parts:
        if p['name'] == 'shirt': p['bind'] = wb; keep = [i for i, q in enumerate(p['f']) if not all((Vector((abs(p['v'][x].x), p['v'][x].y, p['v'][x].z)) - J).dot(d) > cut - .008 and abs(p['v'][x].x) > J.x - .05 for x in q)]; p['tone'] = [p['tone'][i] for i in keep]; p['f'] = [p['f'][i] for i in keep]
    join = seam(it, 'sleeve', 'shirt', J, d, cut, n_, wb); it.clear(A.covers(b, 'torso'), only=('shirt', 'undersleeve')); under(it, 'shirt', H, hem - .09, Z(b, 1.285, 1.245), lambda a, z: hem + .03 < z < Z(b, 1.23, 1.19), share=.84, wide=1.5, reach=J.x + .008)
    for p in it.parts:          # the shoulder sits lower under the wrap
        if p['name'] in ('shirt', 'sleeve'):
            for v in p['v']: q = Vector((abs(v.x), v.y, v.z)) - J; h = q.dot(d); r = q - d * h; v -= Vector((math.copysign(r.x, v.x * r.x), r.y, r.z)).normalized() * .012 * soft((abs(v.x) - J.x + .07) / .035) * (1 - soft((h - cut) / .055)) * soft((r.z + .02) / .025)
    N = lambda *n: [p for p in it.parts if p['name'] in n]; cp = N('cape'); gore(it, b, H, vb, GREEN, Z(b, 1.225, 1.190), off=-.014, wide=Z(b, 1.07, 1.12), much=.7, covered=lambda a, z: hem + .01 < z < Z(b, 1.265, 1.222) + .115 * f * abs(math.cos(rad(a))) ** .9); beneath(N('gore'), cp, gap=.041, edge=.012, deep=.049); beneath(N('shirt'), cp, gap=.031, edge=.012, deep=.045)
    for p, g_, n__ in zip(N('coat') + N('front'), [.030] * len(N('coat')) + [.026] * 9, [2] * len(N('coat')) + [5] * 9): press(p, cp, g_, n__)
    join(); return it

def hands(b):
    """Dark cloth wound round forearm and palm; the fingers are bare, so the skin that is not under a wrap has to stay visible."""
    it = new(b, 'Wraps', 'hands'); J, e = b.J['LeftForeArm'], b.E['LeftForeArm']; d = (e - J).normalized(); L = (e - J).length; hh, ht = b.J['LeftHand'], b.E['LeftHand']; hl = (ht - hh).length; f = (1., .9)[b.k]
    V = Limb(b, ('LeftForeArm',), J, d, (1, 0, .3), ((.055, .0100), (.09, .0095), (.13, .0080), (L - .06, .0060), (L - .006, .0052))); W = dict(role='wrap', rim='', keep=True, ramp=WRAP, smooth=60, bind='skin'); n = 5; h0, h1 = .056 * f, L - .004; w = (h1 - h0) / n
    plate(it, V, -180, 180, h0 + .006, L + .010, cols=SP(12), rows=(.25, .5, .75), off=0., bevel='t', edges='tb', th=.004, lip=.02, name='wrap', **W)
    for i in range(n): q = lambda s, i=i: h0 + w * i + .013 * f * math.sin(rad(s * 360 + 70 * (i % 2) + 20 * i)) + .006; plate(it, V, -180, 180, q, lambda s, q=q: q(s) + w * 1.12, cols=SP(12), rows=(.5,), off=lambda s, t: .0025 + .0028 * t, bevel='b', edges='b', th=.004, lip=.01, name='wrap', **W)
    hb = tuple(q for q in set(b.dom) if q.startswith('LeftHand') and 'Thumb' not in q); m = hand_frame(b)[2]; M = Limb(b, hb, hh, ht - hh, m, [(k * hl, .0046 + .0040 * (k > .6)) for k in (.06, .2, .45, .70, .95)], second=(0, 1, 0), half=.012)
    plate(it, M, -180, 180, -.06 * hl, lambda s: hl * (.80 + .04 * math.cos(rad(s * 360))), cols=SP(14), rows=(.12, .25, .5, .75), off=lambda s, t: -.0055 * (1 - soft((t - .10) / .10)), bevel='b', edges='b', th=.0035, lip=.012, name='wrap', **W)
    plate(it, M, -180, 180, lambda s: hl * (.36 - .17 * math.sin(rad(s * 360))), lambda s: hl * (.62 - .17 * math.sin(rad(s * 360))), cols=SP(14), rows=(.5,), off=.003, relief=lambda s, t: .0012, bevel='tb', edges='tb', th=.004, lip=.01, name='wrap', **W); return it

def skirt(b):
    if b.k == 0: r = [(.08, .372, .282, .326, 2.05), (.24, .342, .256, .300, 2.05), (.36, .314, .226, .280, 2.05), (.50, .276, .194, .250, 2.1), (.64, .246, .176, .222, 2.1), (.76, .221, .159, .197, 2.15), (.86, .197, .141, .178, 2.2), (.94, .169, .131, .156, 2.2), (1.00, .151, .126, .130, 2.2), (1.05, .149, .127, .119, 2.2), (1.13, .154, .132, .132, 2.2)]
    else: r = [(.08, .360, .270, .314, 2.05), (.24, .332, .244, .288, 2.05), (.36, .306, .214, .268, 2.05), (.50, .270, .190, .240, 2.1), (.64, .243, .170, .213, 2.1), (.77, .220, .153, .188, 2.15), (.87, .200, .136, .172, 2.15), (.96, .173, .114, .145, 2.15), (1.03, .140, .110, .114, 2.15), (1.10, .129, .113, .094, 2.15), (1.18, .139, .124, .103, 2.15)]
    return Robe(r, Z(b, 1.03, 1.08), .10, F=((62, 13, .7), (96, 13, .8), (130, 13, .7)), G=((66, 7, .8), (92, 7, .8), (120, 7, .8)), f=(1., .97)[b.k], deep=.022, pinch=.008)

def on_bell(C, w, z0, z1):
    """Weights for stacked skirt layers: each point takes those of the nearest places on the bare bell C, so layers that lie over each other move side by side."""
    from mathutils.kdtree import KDTree
    P = [C(a, mix(z0, z1, i / 70), 0.) for a in range(0, 360, 3) for i in range(71)]; T = KDTree(len(P)); [T.insert(p, i) for i, p in enumerate(P)]; T.balance(); W = {}
    def f(p):
        o = {}; q = [(i, 1 / (d + 2e-3) ** 2) for _, i, d in T.find_n(p, 5)]; s = sum(k for _, k in q)
        for i, k in q:
            if i not in W: W[i] = w(P[i])
            for n, x in W[i].items(): o[n] = o.get(n, 0) + x * k / s
        return {n: x for n, x in sorted(o.items(), key=lambda e: -e[1])[:4] if x > 1e-4}
    return f

def legs(b):
    """Stepped layers. All of them are cut from one bell (C) and move with the same weights, each about 1.2 cm further out than the one below, so that two neighbouring steps lie at least 2 cm apart at the hem."""
    it = new(b, 'Skirts', 'legs'); trousers(it, low=-.002, ramp=DEEP); C = skirt(b); f = C.f; belt, bb = Z(b, 1.106, 1.150), Z(b, 1.020, 1.066); top = Z(b, 1.040, 1.088); y = Z(b, 0., .018)
    bd = robe_bind(b, bb - .03, b.J['LeftUpLeg'].z - .20, front=Z(b, (-.015, .26), (-.035, .245)), back=Z(b, (-.01, .26), (-.02, .23)), low=(-.02, Z(b, .135, .125)), even=True, side=(.20, .16, .42)); out = lambda o, g=.002: (lambda z: g + (o - g) * soft((top - .02 - z) / .15))
    PW = on_bell(C, bd, .05, top + .03); lay = lambda o: PW          # every layer takes the weights of the bell straight below it
    lay0 = lambda o: (lambda p: bd(Vector((p.x, p.y, 0)) * (1 - o * soft((.01 - p.y) / .06) / max(.05, math.hypot(p.x, p.y))) + U * p.z))
    def cloth(a0, a1, hem, o, g, ramp, name, n, both=True, rim='blr', rows=(.14, .30, .46, .62, .78, .90), hollow=.55):
        """a0, a1: angle by share of the height; hem: height by share round."""
        O0 = out(o, g); zl = min(hem(i / 20) for i in range(21)); O = lambda h: O0(h) + .017 * clamp((top - h) / (top - zl)) ** 3          # each step flares out toward its own hem
        plate(it, lambda a, h, x=0.: C(a, h, O(h) + x), a0, a1, top, hem, cols=SP(n), rows=rows, off=0., bind=lay(o), name=name, lip=.024, inside=True, paired=True, in_tone=-.10, hollow=hollow, edges=rim, bevel=rim, smooth=66, th=.007, both=both, **hemmed(ramp, rim))
    ex = lambda x0, x1, z1, back=False: (lambda t: C.at(mix(x0, x1, t) * f, mix(top, z1, t), back))
    # under-robe to just above the ground
    U_ = out(-.034, -.010); L_ = out(.0, .001); U1, GP = behind(C, lambda u, h: 360 * u, U_, L_, top, push=.026, wide=(.24, .07))
    plate(it, U1, 0, 1, .32, Z(b, .075, .078), cols=SP(48), rows=(.33, .66), bind=PW, role='wrap', rim='', bevel='b', edges='', ramp=DEEP, name='under_robe', smooth=68, th=.005, both=False)
    zf_, zs_ = (.155, .335 + y, .530 + y), (.205, .420 + y, .665 + y)           # levels of the middle panels and of the side layers
    # sides: three layers, each cut away in a slant toward the front
    fr = lambda x1, z1: ex(.030, x1, z1); bk = lambda x1, z1: ex(.050, x1, z1, True)
    for i, (x0, x1, o, g, ramp, n) in enumerate(((.070, .085, .000, .000, GREEN, 11), (.075, .080, .021, .008, GREEN, 10), (.150, .135, .042, .016, MOSS, 8))):
        z = zs_[i]; dz = (.030, .040, .060)[i]; cloth(fr(x0, z + dz), bk(x1, z + dz * .7), lambda s, z=z, dz=dz: z + dz * (abs(2 * s - 1) ** 2.2) - (.012 if i == 2 else 0) * math.sin(math.pi * s), o, g, ramp, 'side', n, rows=(.14, .30, .46, .62, .78, .90) if i < 2 else (.2, .42, .64, .84))
    # middle panels in front, folded over each other: each one hangs a little to its own side and ends in a slant
    for i, (xa, xb, sl, o, g, ramp) in enumerate(((-.115, .125, .010, .0165, .004, GREEN), (-.120, .090, .034, .0375, .012, MOSS), (-.070, .108, .040, .0585, .020, MOSS))):
        z = zf_[i]; a0 = (lambda xa, z: lambda t: C.at(mix(-.040, xa, soft(t * 1.1)) * f, mix(top, z, t)) - 360)(xa, z); a1 = (lambda xb, z: lambda t: C.at(mix(.040, xb, soft(t * 1.1)) * f, mix(top, z, t)))(xb, z)
        cloth(a0, a1, lambda s, z=z, sl=sl: z + sl * (s - .5), o, g, ramp, 'panel', 8, both=False)
    # and behind: three wide panels
    for i, (x1, o, g, ramp) in enumerate(((.135, .0165, .004, GREEN), (.118, .0375, .012, MOSS), (.100, .0585, .020, MOSS))):
        z = zf_[i] + (.0, .0, .010)[i]; e0 = ex(.045, x1, z, True); cloth(e0, (lambda e0: lambda t: 360 - e0(t))(e0), lambda s, z=z: z, o, g, ramp, 'panel_back', 8, both=False)
    # the belt: two layers of leather, a plain square iron buckle
    def hp(p): u = .5 * soft((p.z - bb - .02) / .10); return {'Hips': 1 - u, 'Spine': u}
    zc = (belt + bb) / 2; hw = (belt - bb) / 2; sk = dict(role='wrap', ramp=BELT, rim='', center=True, bind=hp, bevel='tb', edges='tb', smooth=56); plate(it, C.H, 0, 180, belt, bb, cols=SP(10), rows=(.5,), off=.027, lip=.020, th=.008, name='belt', **sk)
    plate(it, C.H, 0, 180, zc + hw * .56, zc - hw * .56, cols=SP(10), rows=(), off=.035, lip=.006, th=.007, tone=.05, name='belt', **sk); buckle(it, C.H, 0, zc, hp(C.H(0, zc)), IRON, .040 * f, .040 * f, .0460, r=.0066, dn=-1, both=False)
    # two toggles hold the upper panel closed at the left
    for z in (.800 + y, .715 + y):
        t = (top - z) / (top - zf_[2]); x = mix(.040, .108, soft(t * 1.1)) * f; O = out(.0585, .020)(z) + .017 * t ** 3; q = lambda dx, o, dz=0.: C(C.at(x + dx * f, z + dz), z + dz, O + .010 + o); w = lay(.06)(q(0, 0))
        cord(it, [q(dx, .012) for dx in (-.036, -.033, -.018, 0, .018, .033, .036)], lambda t: (.0042, .0080, .0092, .0098, .0092, .0080, .0042)[round(t * 6)] * f, CLAY, w, 'toggle', n=8, both=False); cord(it, [q(math.cos(c_) * .011, .012 + .010 * abs(math.sin(c_)) - .006, math.sin(c_) * .0115 * f) for c_ in [math.tau * i / 10 for i in range(10)]], .0030, BELT, w, 'toggle_loop', n=5, loop=True, both=False)
    # trousers move with the cloth above the hem, so a raised knee cannot come through
    it.clear(A.covers(b, 'legs'), only=('trousers',)); under(it, 'trousers', C.H, Z(b, .66, .66), 1.2, lambda a, z: False, share=(.68, .62)[b.k], wide=1.6)
    def tb(v):
        q = soft((v.z - .19) / .12); o = {}
        for w, m_ in ((PW(v), q), (b.weights(v), 1 - q)):
            for n_, x_ in w.items(): o[n_] = o.get(n_, 0) + x_ * m_
        return o
    for p in it.parts:
        if p['name'] == 'trousers': p['bind'] = tb; keep = [i for i, q in enumerate(p['f']) if max(p['v'][i_].z for i_ in q) < bb]; p['tone'] = [p['tone'][i] for i in keep]; p['f'] = [p['f'][i] for i in keep]
    return it

def feet(b):
    it = new(b, 'Soft Boots', 'feet'); J, ank = b.J['LeftLeg'], b.J['LeftFoot']; dn = (ank - J).normalized(); L = (ank - J).length; KN = {'LeftLeg': 1}; F, N, hz, arch = shoe(it, b, SHOE, SOLE, Z(b, .175, .173), finish=True, nose=True, grow=.0105, clean=True); hs = lambda z: (J.z - z) / -dn.z
    G = Limb(b, ('LeftLeg',), J, dn, (0, -1, 0), [(q, .0050) for q in (L - .200, L - .150, L - .110, L - .075, L - .040)], (1, 0, 0), half=.022); plate(it, G, 270, 630, lambda s: hs(Z(b, .236, .232) + .006 * math.sin(math.tau * s)), hs(Z(b, .146, .144)), cols=SP(14), rows=(.2, .4, .6, .8), off=lambda s, t: .004 + .003 * math.sin(math.tau * (s + t)) * soft(t * 4), rim='', bevel='tb', edges='tb', th=.007, lip=.04, name='shaft', bind=KN, role='wrap', ramp=SHOE, smooth=66)
    plate(it, G, 270, 630, lambda s: hs(Z(b, .216, .214) + .012 * math.sin(math.tau * s)), lambda s: hs(Z(b, .194, .192) + .012 * math.sin(math.tau * s)), cols=SP(14), rows=(.5,), off=.0075, rim='', bevel='tb', edges='tb', th=.004, lip=.006, name='strap', bind=KN, role='wrap', ramp=WRAP, smooth=50); return it

def head(b):
    it = new(b, 'Hood', 'head'); HD = {'Head': 1}; f = (1.03, .98)[b.k]; pt = Z(b, 1.752, 1.694); cy = Z(b, .006, -.016); z = lambda m: pt - (1.736 - m) * (1.01, .985)[b.k]
    # wide and heavy: a broad crown, straight sides that spread onto the shoulders
    r = [(z(1.456), Z(b, .166, .154), Z(b, .092, .078), Z(b, .176, .158), 2.1), (z(1.480), Z(b, .163, .152), Z(b, .106, .094), Z(b, .173, .157), 2.1), (z(1.505), Z(b, .159, .149), Z(b, .119, .111), Z(b, .169, .156), 2.15), (z(1.535), .152, .127, Z(b, .165, .156), 2.15), (z(1.57), .142, .130, Z(b, .160, .153), 2.15), (z(1.61), .128, .133, .152, 2.2), (z(1.645), .112, .133, .140, 2.25), (z(1.675), .096, .124, .124, 2.3), (z(1.702), .075, .104, .102, 2.3), (z(1.724), .046, .068, .070, 2.2), (pt, .0004, .0006, .0008, 2.)]
    r = [(h, w * f, a * f, c * f, q) for h, w, a, c, q in r]; S = Norm(Hull(r, lambda x, y, h: Vector((x, cy - y, h))), lambda p: Vector((0, cy, min(p.z - .001, z(1.60)))), dh=.004); ap = z(1.675); bo = z(1.456)
    op = curve((bo, 46), (z(1.480), 54), (z(1.505), 60), (z(1.55), 57), (z(1.60), 47), (z(1.64), 34), (z(1.660), 20), (ap, 0)); A0 = lambda h: op(h) if h < ap else 0.; hh = lambda t: mix(pt, bo, t); T = tuple((pt - z(q)) / (pt - bo) for q in (1.724, 1.702, 1.6751, 1.659, 1.64, 1.615, 1.59, 1.565, 1.54, 1.515, 1.490, 1.472))
    plate(it, S, 180, lambda t: A0(hh(t)), pt, bo, cols=(.10, .22, .35, .50, .64, .78, .90), rows=T, off=.004, relief=lambda s, t: .010 * math.exp(-((hh(t) - z(1.520) - .040 * s) / .018) ** 2) * (1 - soft((s - .55) / .35)), keep=True, rim='', edges='b', th=.007, lip=.012, bind=HD, center=True, role='wrap', ramp=GREEN, smooth=70, name='hood')
    # a flat band from the brow over the crown and down the back
    V = []; Q = []
    for p in it.parts:
        if p['name'] == 'hood': n0 = len(V); V += [v.copy() for v in p['v']]; Q += [[n0 + i for i in q] for q in p['f']]
    T_ = BVHTree.FromPolygons(V, Q); o0 = Vector((0, cy, z(1.600))); hw = .024 * f; m = 22; rows = []
    for i in range(m + 1):
        q = rad(mix(Z(b, 32, 32), 238, i / m)); dr = Vector((0, -math.cos(q), math.sin(q))); w = []
        for x in (-1.06, -1., -.9, 0, .9, 1., 1.06):
            c = Vector((x * hw, o0.y, o0.z)); hit = T_.ray_cast(c + dr * .5, -dr, .5)[0]; w.append((hit or c + dr * .13) + dr * (-.004 if abs(x) > 1.03 else .0055 if abs(x) < .95 else .0040))
        rows.append(w)
    n = 7; it.put([p for w in rows for p in w], [[i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j] for i in range(m) for j in range(n - 1)], 'wrap', HD, lambda p: p - o0, False, ramp=MOSS, closed=False, name='crown_band', smooth=50)
    hs = [bo, z(1.472), z(1.482), z(1.505), z(1.53), z(1.56), z(1.595), z(1.625), z(1.648), z(1.664), z(1.6749)]; P = [S(A0(h), h, .003) for h in hs]; P[-1].x = 0; Q = P + [Vector((-p.x, p.y, p.z)) for p in P[-2::-1]]; cord(it, Q, .0078 * f, OCHRE, HD, 'hood_rim', n=7, up=lambda p: p - Vector((0, cy, p.z)), tone=.0)
    m = len(Q); hl = curve((bo, 98), (z(1.505), 98), (z(1.55), 92), (z(1.60), 78), (z(1.64), 56), (z(1.663), 34), (ap, 0))
    def skin(a, h): o = Vector((0, Z(b, -.004, -.028), h)); d = Vector((math.sin(rad(a)), -math.cos(rad(a)), .0)); x = b.ray(o, d) or .08; return o + d * (min(x, .1) + .005)
    I = [skin(hl(h), min(h, z(1.655))) for h in hs]; I[-1].x = 0; I = I + [Vector((-p.x, p.y, p.z)) for p in I[-2::-1]]; rows = [Q, [p.lerp(i, .5) + (p - Vector((0, cy, p.z))).normalized() * .006 for p, i in zip(Q, I)], I]; ln = dict(ramp=INK, closed=False, name='lining', smooth=80)
    it.put([p for w in rows for p in w], [[k * m + i, k * m + i + 1, (k + 1) * m + i + 1, (k + 1) * m + i] for k in (0, 1) for i in range(m - 1)], 'wrap', HD, lambda p: Vector((0, cy - .5, p.z)) - p + Vector((-p.x * 2, 0, 0)), False, **ln)
    n = 13; B = [[S(mix(op(h), 360 - op(h), j / n), h, -.004) for j in range(n + 1)] for h in (z(1.500), z(1.53), z(1.57), z(1.62))]; it.put([p for w in B for p in w], [[k * (n + 1) + j, k * (n + 1) + j + 1, (k + 1) * (n + 1) + j + 1, (k + 1) * (n + 1) + j] for k in range(3) for j in range(n)], 'wrap', HD, lambda p: Vector((0, cy, p.z)) - p, False, **ln); close_crown(it, 'hood', S(0, pt), .012); return it

A.SETS['memorywarden'] = dict(torso=torso, hands=hands, legs=legs, feet=feet, head=head)
