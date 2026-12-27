# Cinderweave silk: black tailoring pressed into knife pleats, each drawn with one orange thread. Reference: benchmarks/references/Mage/06 Cinderweave silk.png, build brief: benchmarks/briefs/mage/06_CINDERWEAVE_SILK.md.
# What makes it its own: ruler-straight knife pleats from waist to hem, a pointed panel in front and behind, a fitted coat with long seams, and flat angular shoulders. Only straight lines.
import armour as A, wear
from wear import Worn, shirt, trousers
from plates import *
from plate import close_crown, Hull, Limb, under, plate, curve, line, soft, clamp, mix, gore
from hide import Norm, Cape, beneath, tube, fold, cord, shoe, seam
from drape import cape_bind, cape_sleeve, pressed
from robe import Robe, robe_bind, behind
from mathutils.bvhtree import BVHTree
CLOTH = ('#110f10', '#211e1f', '#363132', '#534c4c'); FACE = ('#171415', '#2a2627', '#423c3d', '#625a5a'); DEEP = ('#0b0a0a', '#151313', '#221f1f', '#363131'); UNDER = ('#180f0b', '#33211a', '#4d3428', '#6d4d3d'); THREAD = ('#4c210e', '#8f421a', '#bd5f25', '#dd8c4c')
BELT = ('#1c110b', '#38241a', '#543a2a', '#7a5a44'); PIN = ('#575047', '#8b8376', '#b8b0a2', '#dcd7cb'); SHOE = ('#1d120d', '#38241a', '#54392a', '#785844'); SOLE = ('#130c08', '#241710', '#38261b', '#503a2c'); INK = ('#070606', '#0e0c0c', '#171414', '#231f1f')
new = lambda b, n, slot: Worn(b, 'x', 'Cinderweave ' + n, slot, 'steel', 9000, metal=PIN, wrap=CLOTH); Z = lambda b, m, f: (m, f)[b.k]; rad = math.radians; SP = lambda n: tuple(i / n for i in range(1, n))
threaded = lambda ramp, rim, rw=.0065, **k: dict(role='wrap', rim=rim, rw=rw, rise=.0022, bev=.0016, ramp=THREAD, rim_tone=.0, fill=('wrap', dict(ramp=ramp)), back=('wrap', dict(ramp=ramp)), **k)      # a panel drawn round with the thread
def thread(it, P, bind, r=.0027, both=True, name='thread'): cord(it, P, r, THREAD, bind, name, n=4, both=both, tone=0.)
def pin(it, c, w, h, bind, name, hole=True, both=False):
    """A six-sided pin, flat in front; with a hole it is a buckle."""
    ring = lambda k, d: [c + Vector((w * k * x, -d, h * k * z)) for x, z in ((-1, 0), (-.5, -1), (.5, -1), (1, 0), (.5, 1), (-.5, 1))]; R = [(1., 0.), (1., .006), (.86, .011)] + ([(.66, .011), (.60, .002)] if hole else [(.30, .011)]); v = [p for k, d in R for p in ring(k, d)]
    F = [[r * 6 + i, r * 6 + (i + 1) % 6, r * 6 + 6 + (i + 1) % 6, r * 6 + 6 + i] for r in range(len(R) - 1) for i in range(6)] + ([] if hole else [[len(v) - 6 + i for i in range(6)]])
    it.put(v, F, 'metal', bind, None, both, closed=False, name=name, smooth=20)

def cape(b):
    if b.k == 0: return Cape([(.092, 1.476), (.150, 1.466), (.216, 1.448), (.276, 1.408), (.318, 1.345), (.352, 1.250), (.372, 1.17)], [(.106, 1.430), (.144, 1.386), (.176, 1.342), (.198, 1.300), (.209, 1.262), (.216, 1.200), (.219, 1.12)], [(.068, 1.494), (.094, 1.454), (.121, 1.398), (.142, 1.325), (.152, 1.255), (.157, 1.175), (.160, 1.10)], .060, q=2.15)
    return Cape([(.078, 1.424), (.124, 1.412), (.180, 1.396), (.232, 1.360), (.270, 1.306), (.302, 1.220), (.320, 1.15)], [(.089, 1.379), (.125, 1.339), (.164, 1.298), (.185, 1.264), (.192, 1.236), (.194, 1.190), (.195, 1.12)], [(.042, 1.440), (.064, 1.404), (.082, 1.351), (.097, 1.293), (.105, 1.242), (.110, 1.180), (.112, 1.11)], .045, q=2.15)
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
    it = new(b, 'Robe', 'torso'); f = (1., .9)[b.k]; shirt(it, ramp=CLOTH, hem=.028, collar=.004); H = trunk_hull(b); hem = Z(b, 1.044, 1.090); C = cape(b); CN = Norm(C); J, e = b.J['LeftArm'], b.E['LeftArm']; vb = calm(b); cb0 = cape_bind(b, C, arm=.44, back=.56, start=.125); SPN = {'Spine2': 1}
    def cb(p):          # in front the wrap stays more with the chest, or its corner folds over itself when an arm crosses
        x = abs(p.x); t = .66 * soft((x - .01) / .07) * (1 - soft((p.y - C.cy + .02) / .08)) * (1 - soft((x - J.x - .03) / .09)); o = {n: q * (1 - t) for n, q in cb0(p).items()}; o['Spine2'] = o.get('Spine2', 0) + t; return {n: q for n, q in o.items() if q > 1e-4}
    cb = pressed(CN, cb, u1=1.25)
    # the coat: fitted, closed in the middle, with long seams that run together toward the waist
    top = lambda a: Z(b, 1.285, 1.240) + .115 * f * abs(math.cos(rad(a))) ** .9; k = dict(role='wrap', bind=vb, smooth=62, th=.005); R = (.12, .26, .40, .54, .68, .80, .90); O = lambda t: .0030 - .014 * soft((t - .84) / .16)
    plate(it, H, 0, 180, lambda s: top(180 * s), hem, cols=SP(14), rows=R, off=lambda s, t: O(t) + .0016 * (1 - soft(s / .02)), rim='', edges='', center=True, ramp=CLOTH, name='coat', **k)
    def ax(x, z, back):          # the angle where the trunk is x to the left
        lo, hi = 0., 88.
        for _ in range(22): m_ = (lo + hi) / 2; lo, hi = (m_, hi) if H(180 - m_ if back else m_, z).x < x else (lo, m_)
        return 180 - lo if back else lo
    for x0, x1, back in ((.050, .024, 0), (.108, .062, 0), (.085, .040, 1)):
        z0, z1 = Z(b, 1.345, 1.292), hem + .040; thread(it, [H(ax(mix(x0, x1, (i / 9) ** .85) * f, mix(z0, z1, i / 9), back), mix(z0, z1, i / 9), .0045) for i in range(10)], vb)
    # shoulders: a short stiff cape under a flat angular collar piece; two points in front, one behind
    def low(zf):
        def g(a):
            u, w = 0., 1.2
            for _ in range(24): m = (u + w) / 2; u, w = (m, w) if CN(a, m).z > zf(a) else (u, m)
            return u
        return line(*[(a, g(a)) for a in range(0, 361, 3)])
    sy = lambda F: (lambda a: F(min(a % 360, 360 - a % 360)))
    zc = sy(line(*Z(b, ((0, 1.372), (6, 1.360), (39, 1.236), (66, 1.262), (96, 1.258), (138, 1.272), (180, 1.222)), ((0, 1.322), (6, 1.312), (39, 1.226), (66, 1.258), (96, 1.256), (138, 1.262), (180, 1.216)))))
    zp = sy(line(*Z(b, ((0, 1.398), (6, 1.390), (45, 1.304), (92, 1.366), (135, 1.352), (180, 1.284)), ((0, 1.346), (6, 1.340), (45, 1.276), (92, 1.340), (135, 1.324), (180, 1.262)))))
    for name, z_, o0, ramp, cs in (('cape', zc, .008, CLOTH, (22, 39, 52, 66, 81, 96, 110, 124, 138, 152, 166)), ('yoke', zp, .026, FACE, (24, 45, 60, 76, 92, 106, 120, 135, 150, 166))):
        g = low(z_); a_ = 5; an = lambda s, a_=a_: mix(a_, 360 - a_, s); C_ = tuple((q - a_) / (360 - 2 * a_) for q in cs + (180,) + tuple(360 - q for q in cs[::-1])); up = .018 if name == 'yoke' else .003
        plate(it, CN, a_, 360 - a_, (lambda s, g=g, an=an: g(an(s)) * .42) if name == 'cape' else .04, lambda s, g=g, an=an: g(an(s)), cols=C_, rows=(.25, .5, .72, .9) if name == 'cape' else (.30, .62), off=lambda s, t, o0=o0, up=up, an=an: o0 + .004 * t + up * soft(t * 1.2) * math.exp(-((min(an(s), 360 - an(s)) - 92) / 26) ** 2), both=False, bind=cb, name=name, smooth=24, th=.007, lip=.022, edges='blr', bevel='blr', rim='', role='wrap', ramp=ramp)
    # a stiff standing collar, cut square, over the plain inner one
    if b.k == 0: r = [(1.42, .108, .086, .128, 2.1), (1.47, .097, .082, .126, 2.1), (1.525, .088, .080, .112, 2.1)]
    else: r = [(1.36, .092, .076, .096, 2.1), (1.41, .083, .076, .092, 2.1), (1.462, .076, .080, .084, 2.1)]
    t0 = Z(b, 1.506, 1.442); NH = Hull(r); plate(it, NH, 0, 180, curve((0, t0 - .078 * f), (.14, t0 - .050 * f), (.34, t0 - .010), (.6, t0), (1, t0 + (.004, .030)[b.k])), t0 - .10 * f, cols=SP(8), rows=(.4,), off=lambda s, t: .004 + .004 * (1 - t), rim='', bevel='t', edges='t', th=.007, lip=.05, bind='skin', center=True, role='wrap', ramp=DEEP, name='collar_inner', smooth=66)
    plate(it, NH, lambda t: mix(27, 9, t), 180, lambda s: t0 + mix(-.012, .016, soft(s * 2)) * f, t0 - .088 * f, cols=SP(7), rows=(.35, .7), off=lambda s, t: .011 + .004 * (1 - t), bevel='tl', edges='tl', rim='', th=.007, lip=.05, bind='skin', center=True, role='wrap', ramp=FACE, name='collar', smooth=40)
    # one pale six-sided pin
    u = low(sy(lambda a: Z(b, 1.392, 1.340)))(4); p = CN(4, u, .030); pin(it, Vector((0, p.y, p.z)), .023 * f, .021 * f, SPN, 'pin', hole=False)
    # fitted sleeves with one sharp fold above the elbow; the lower sleeve is slim
    d = (e - J).normalized(); L = (e - J).length; cut = .32 * L; n_ = 14; wb, sb = cape_sleeve(b, vb, cb, J, d, cut)
    st = [('LeftArm', t) for t in (.32, .42, .52, .62, .72, .80, .86, .905)]; gr = (.002, .003, .006, .011, .017, .022, .019, .006)
    tube(it, b, st, n_, lambda i, a, u: gr[i] * f + .006 * f * soft((i - 3) / 3) * (i < 7) * max(0., math.cos(rad(a - 200))), 'sleeve', CLOTH, cap=Z(b, .064, .062), start=.5, smooth=44, bind=sb)
    tube(it, b, [('LeftArm', t) for t in (.80, .90, .96)] + [('LeftForeArm', t) for t in (.0, .05, .12, .24, .36)], 12, lambda i, a, u: .0055 - .003 * (i == 7), 'undersleeve', DEEP, cap=Z(b, .062, .060), bind=sb)
    for p in it.parts:
        if p['name'] == 'shirt': p['bind'] = wb; keep = [i for i, q in enumerate(p['f']) if not all((Vector((abs(p['v'][x].x), p['v'][x].y, p['v'][x].z)) - J).dot(d) > cut - .008 and abs(p['v'][x].x) > J.x - .05 for x in q)]; p['tone'] = [p['tone'][i] for i in keep]; p['f'] = [p['f'][i] for i in keep]
    join = seam(it, 'sleeve', 'shirt', J, d, cut, n_, wb); it.clear(A.covers(b, 'torso'), only=('shirt', 'undersleeve')); under(it, 'shirt', H, hem - .09, Z(b, 1.285, 1.245), lambda a, z: hem + .03 < z < Z(b, 1.23, 1.19), share=.84, wide=1.5, reach=J.x + .008)
    for p in it.parts:          # the shoulder sits lower under the wrap
        if p['name'] in ('shirt', 'sleeve'):
            for v in p['v']: q = Vector((abs(v.x), v.y, v.z)) - J; h = q.dot(d); r = q - d * h; v -= Vector((math.copysign(r.x, v.x * r.x), r.y, r.z)).normalized() * .012 * soft((abs(v.x) - J.x + .07) / .035) * (1 - soft((h - cut) / .055)) * soft((r.z + .02) / .025)
    N = lambda *n: [p for p in it.parts if p['name'] in n]; cp = N('cape'); gore(it, b, H, vb, CLOTH, Z(b, 1.225, 1.190), off=-.014, wide=Z(b, 1.07, 1.12), much=.7, covered=lambda a, z: hem + .01 < z < Z(b, 1.265, 1.222) + .115 * f * abs(math.cos(rad(a))) ** .9); beneath(N('gore'), cp, gap=.041, edge=.012, deep=.049); beneath(N('shirt'), cp, gap=.031, edge=.012, deep=.045)
    for p in N('coat'): press(p, cp, .030, 2)
    for p in N('thread'): press(p, cp, .024, 2)
    join(); return it

def hands(b):
    """Slim dark cloth, leather bands crossing on the forearm, a half glove; the fingers are bare, so the skin that is not under a wrap has to stay visible."""
    it = new(b, 'Half Gloves', 'hands'); J, e = b.J['LeftForeArm'], b.E['LeftForeArm']; d = (e - J).normalized(); L = (e - J).length; hh, ht = b.J['LeftHand'], b.E['LeftHand']; hl = (ht - hh).length; f = (1., .9)[b.k]
    V = Limb(b, ('LeftForeArm',), J, d, (1, 0, .3), ((.055, .0100), (.09, .0095), (.13, .0080), (L - .06, .0060), (L - .006, .0052))); W = dict(role='wrap', rim='', keep=True, ramp=DEEP, smooth=60, bind='skin'); n = 5; h0, h1 = .056 * f, L - .004; w = (h1 - h0) / n
    plate(it, V, -180, 180, h0 + .006, L + .010, cols=SP(12), rows=(.25, .5, .75), off=0., bevel='t', edges='tb', th=.004, lip=.02, name='wrap', **W)
    for i, (c, am, ph) in enumerate(((.30, .030, 0), (.30, .030, 180), (.66, .026, 0), (.66, .026, 180))):          # two pairs of leather bands that cross in front and behind; straight strips, so a sharp turn at the sides
        zig = lambda s, ph=ph: 1 - 4 * abs(((s + ph / 360) % 1) - .5); q = lambda s, c=c, am=am, z_=zig: L * c + am * f * z_(s) - .009 * f
        plate(it, V, -180, 180, q, lambda s, q=q: q(s) + .019 * f, cols=SP(12), rows=(.5,), off=.0032 + .0034 * (i % 2), bevel='tb', edges='tb', th=.004, lip=.006, name='band', **{**W, 'ramp': BELT, 'smooth': 40})
    for c, w_ in ((.115, .022), (.925, .018)): plate(it, V, -180, 180, L * c, L * c + w_ * f, cols=SP(12), rows=(), off=.0072, bevel='tb', edges='tb', th=.005, lip=.008, name='band', **{**W, 'ramp': BELT, 'smooth': 40})
    hb = tuple(q for q in set(b.dom) if q.startswith('LeftHand') and 'Thumb' not in q); m = hand_frame(b)[2]; M = Limb(b, hb, hh, ht - hh, m, [(k * hl, .0046 + .0040 * (k > .6)) for k in (.06, .2, .45, .70, .95)], second=(0, 1, 0), half=.012)
    plate(it, M, -180, 180, -.06 * hl, lambda s: hl * (.80 + .04 * math.cos(rad(s * 360))), cols=SP(14), rows=(.12, .25, .5, .75), off=lambda s, t: -.0055 * (1 - soft((t - .10) / .10)), bevel='b', edges='b', th=.0035, lip=.012, name='wrap', **W); return it

def skirt(b):
    if b.k == 0: r = [(.08, .318, .254, .304, 2.1), (.24, .294, .232, .280, 2.1), (.40, .268, .206, .252, 2.1), (.56, .240, .180, .224, 2.1), (.70, .218, .164, .214, 2.15), (.80, .203, .153, .201, 2.15), (.88, .186, .142, .186, 2.2), (.95, .165, .131, .163, 2.2), (1.00, .150, .126, .130, 2.2), (1.05, .148, .127, .119, 2.2), (1.13, .154, .132, .132, 2.2)]
    else: r = [(.08, .310, .244, .294, 2.1), (.24, .287, .222, .270, 2.1), (.40, .263, .196, .243, 2.1), (.56, .238, .170, .217, 2.1), (.70, .222, .154, .206, 2.15), (.80, .211, .143, .194, 2.15), (.89, .196, .131, .178, 2.15), (.97, .169, .115, .152, 2.15), (1.03, .140, .110, .114, 2.15), (1.10, .129, .113, .094, 2.15), (1.18, .139, .124, .103, 2.15)]
    return Robe(r, Z(b, 1.03, 1.08), .10, f=(1., .97)[b.k], deep=0., pinch=0.)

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
    """One pleated sheet a side, with flat layers and the two pointed panels over it. Everything is cut from one bell (C) and takes the weights of the bell below it, so the pleats open together and nothing folds across."""
    it = new(b, 'Pleated Skirts', 'legs'); trousers(it, low=-.002, ramp=DEEP); C = skirt(b); f = C.f; belt, bb = Z(b, 1.100, 1.146), Z(b, 1.026, 1.074); top = Z(b, 1.040, 1.088); y = Z(b, 0., .018)
    bd = robe_bind(b, bb - .03, b.J['LeftUpLeg'].z - .20, front=(-.015, .26), back=(-.01, .26), low=(-.02, Z(b, .135, .125)), even=True, side=(.20, .16, .42)); out = lambda o, g=.002: (lambda z: g + (o - g) * soft((top - .02 - z) / .15)); PW = on_bell(C, bd, .05, top + .03)
    ex = lambda x0, x1, z1, back=False: (lambda t: C.at(mix(x0, x1, t) * f, mix(top, z1, t), back)); flat = dict(role='wrap', rim='', smooth=40, lip=.024, inside=True, paired=True, in_tone=-.12, hollow=.5, th=.006, bind=PW); RW = (.14, .30, .46, .62, .78, .90)
    # brown underskirt, seen between the pleats in front and below the hem
    U1, GP = behind(C, lambda u, h: 360 * u, out(-.034, -.010), out(.0, .001), top, push=.026, wide=(.24, .07)); plate(it, U1, 0, 1, .60, Z(b, .155, .165), cols=SP(48), rows=(.22, .44, .66, .85), bind=PW, role='wrap', rim='', bevel='b', edges='', ramp=UNDER, name='underskirt', smooth=60, th=.005, both=False)
    # knife pleats: one flat face rising to a sharp edge, then straight back. They fan out from the waist
    n = 9; zh = Z(b, .190, .200); f0, f1 = ex(.026, .118, zh), ex(.030, .090, zh, True); hem = lambda s: zh + .050 * soft(s / .45) - .030 * soft((s - .6) / .4)
    fold_ = .93; cs = tuple(q for i in range(n) for q in (i / n, (i + .5) / n, (i + fold_) / n))[1:]; dp = lambda t: mix(.005, .015, soft(t * 1.6))
    def rise(s): q = s * n - 1e-6; q -= math.floor(q); return q / fold_ if q < fold_ else (1 - q) / (1 - fold_)
    O = out(-.002, .000); SK = lambda a, h, x=0.: C(a, h, O(h) + x)
    plate(it, SK, f0, f1, top, hem, cols=cs, rows=RW, off=lambda s, t: dp(t) * rise(s), name='pleats', ramp=CLOTH, edges='b', bevel='b', both=True, **{**flat, 'smooth': 26})
    for i in range(n):
        s = (i + fold_ - .05) / n; P = []
        for t in (.02, .16, .32, .48, .64, .80, .92, .995): h = mix(top, hem(s), t); P.append(SK(mix(f0(t), f1(t), s), h, dp(t) * (rise(s)) + .0022))
        thread(it, P, PW, r=.0026)
    # side layers over the pleats, cut straight on a slant
    for x0, x1, x2, x3, H_, o, g, ramp, nm in ((.112, .225, .070, .165, ((0, .500), (.40, .385), (1, .455)), .020, .008, FACE, 'side'), (.112, .190, .090, .160, ((0, .770), (.48, .655), (1, .735)), .031, .014, CLOTH, 'side_short')):
        q = line(*[(s, z + y) for s, z in H_]); O_ = out(o, g); lo = min(z for _, z in H_) + y; plate(it, lambda a, h, x=0., O_=O_: C(a, h, O_(h) + x), ex(x0, x1, lo), ex(x2, x3, lo, True), top, q, cols=(.13, .27, H_[1][0], .55, .7, .85) if nm == 'side' else (.16, .32, .48, .65, .82), rows=RW if nm == 'side' else (.25, .5, .75), off=0., name=nm, ramp=ramp, edges='blr', bevel='blr', both=True, **flat)
    # the pointed panels, drawn round with the thread
    for nm, w0, w1, tip, up, back, o, g in (('panel', .064, .090, Z(b, .470, .490), .085, False, .024, .010), ('panel_back', .052, .125, Z(b, .105, .115), .085, True, .023, .010)):
        O_ = out(o, g); S_ = lambda a, h, x=0., O_=O_: C(a, h, O_(h) + x); e_ = ex(w0, w1, tip + up, back); kw = {**flat, **threaded(FACE, 'blr')}
        a0, a1 = ((lambda t, e_=e_: -e_(t)), e_) if not back else (e_, (lambda t, e_=e_: 360 - e_(t)))
        plate(it, S_, a0, a1, top, lambda s, tip=tip, up=up: tip + up * abs(2 * s - 1), cols=(.12, .3, .5, .7, .88), rows=RW, off=0., name=nm, edges='blr', bevel='blr', both=False, **kw)
    # belt: two layers of leather, a six-sided pin buckle, two short straps
    def hp(p): u = .5 * soft((p.z - bb - .02) / .10); return {'Hips': 1 - u, 'Spine': u}
    zc = (belt + bb) / 2; hw = (belt - bb) / 2; sk = dict(role='wrap', ramp=BELT, rim='', center=True, bind=hp, bevel='tb', edges='tb', smooth=50); plate(it, C.H, 0, 180, belt, bb, cols=SP(10), rows=(.5,), off=.021, lip=.020, th=.008, name='belt', **sk)
    plate(it, C.H, 0, 180, zc + hw * .46, zc - hw * .54, cols=SP(10), rows=(), off=.028, lip=.006, th=.006, tone=.05, name='belt', **sk); p = C.H(0, zc, .029); pin(it, Vector((0, p.y, zc - hw * .04)), .036 * f, .029 * f, hp(p), 'buckle')
    O_ = out(.046, .018); sx = lambda x: (lambda t: C.at(x * f, mix(bb + .01, bb - .105, t))); plate(it, lambda a, h, x=0.: C(a, h, O_(h) + x), sx(.082), sx(.112), bb + .010, lambda s: bb - .092 - .016 * (1 - abs(2 * s - 1)), cols=(.5,), rows=(.33, .66), off=0., name='strap', ramp=BELT, edges='blr', bevel='blr', both=True, **{**flat, 'inside': False, 'paired': False})
    z = bb - .074; it.stud(C(C.at(.097 * f, z), z, O_(z) + .001), Vector((.2, -1, 0)), .0065, bind=PW(C(C.at(.097 * f, z), z)))
    # trousers move with the cloth above the hem, so a raised knee cannot come through
    it.clear(A.covers(b, 'legs'), only=('trousers',)); under(it, 'trousers', C.H, Z(b, .66, .66), 1.2, lambda a, z: False, share=(.68, .62)[b.k], wide=1.6); under(it, 'trousers', C.H, .30, Z(b, .66, .66), lambda a, z: False, share=.66, wide=1.6)
    def tb(v):
        q = soft((v.z - .15) / .08); o = {}
        for w, m_ in ((PW(v), q), (b.weights(v), 1 - q)):
            for n_, x_ in w.items(): o[n_] = o.get(n_, 0) + x_ * m_
        return o
    for p in it.parts:
        if p['name'] == 'trousers': p['bind'] = tb; keep = [i for i, q in enumerate(p['f']) if max(p['v'][i_].z for i_ in q) < bb]; p['tone'] = [p['tone'][i] for i in keep]; p['f'] = [p['f'][i] for i in keep]
    return it

def feet(b):
    it = new(b, 'Soft Boots', 'feet'); J, ank = b.J['LeftLeg'], b.J['LeftFoot']; dn = (ank - J).normalized(); L = (ank - J).length; KN = {'LeftLeg': 1}; F, N, hz, arch = shoe(it, b, SHOE, SOLE, Z(b, .175, .173), finish=True, nose=True, grow=.0085, clean=True); hs = lambda z: (J.z - z) / -dn.z
    G = Limb(b, ('LeftLeg',), J, dn, (0, -1, 0), [(q, .0036) for q in (L - .200, L - .150, L - .110, L - .075, L - .040)], (1, 0, 0), half=.022); plate(it, G, 270, 630, lambda s: hs(Z(b, .236, .232) + .006 * math.sin(math.tau * s)), hs(Z(b, .146, .144)), cols=SP(14), rows=(.2, .4, .6, .8), off=lambda s, t: .004 + .002 * (1 - t), rim='', bevel='tb', edges='tb', th=.007, lip=.04, name='shaft', bind=KN, role='wrap', ramp=SHOE, smooth=66)
    plate(it, G, 270, 630, hs(Z(b, .206, .202)), hs(Z(b, .186, .183)), cols=SP(12), rows=(), off=.0085, rim='', bevel='tb', edges='tb', th=.004, lip=.006, name='strap', bind=KN, role='wrap', ramp=BELT, smooth=44); return it

def head(b):
    it = new(b, 'Hood', 'head'); HD = {'Head': 1}; f = (1.03, .98)[b.k]; pt = Z(b, 1.758, 1.700); cy = Z(b, .006, -.016); z = lambda m: pt - (1.736 - m) * (1.01, .985)[b.k]
    # crisp: a sharp fold over the crown, drawn up to a point, and straight cheeks
    r = [(z(1.456), Z(b, .100, .092), Z(b, .084, .070), .108, 2.05), (z(1.480), Z(b, .124, .116), Z(b, .102, .090), .134, 2.0), (z(1.505), Z(b, .138, .130), Z(b, .118, .110), Z(b, .152, .138), 2.0), (z(1.535), .140, .129, Z(b, .158, .149), 2.0), (z(1.57), .134, .134, Z(b, .156, .149), 1.95), (z(1.61), .120, .138, .151, 1.9), (z(1.645), .101, .137, .141, 1.85), (z(1.675), .080, .128, .126, 1.8), (z(1.702), .055, .108, .104, 1.75), (z(1.724), .028, .070, .070, 1.7), (pt, .0004, .0006, .0008, 2.)]
    r = [(h, w * f, a * f, c * f, q) for h, w, a, c, q in r]; S = Norm(Hull(r, lambda x, y, h: Vector((x, cy - y, h))), lambda p: Vector((0, cy, min(p.z - .001, z(1.60)))), dh=.004); ap = z(1.675); bo = z(1.456)
    op = curve((bo, 46), (z(1.480), 54), (z(1.505), 60), (z(1.55), 57), (z(1.60), 47), (z(1.64), 34), (z(1.660), 20), (ap, 0)); A0 = lambda h: op(h) if h < ap else 0.; hh = lambda t: mix(pt, bo, t); T = tuple((pt - z(q)) / (pt - bo) for q in (1.724, 1.702, 1.6751, 1.659, 1.64, 1.615, 1.59, 1.565, 1.54, 1.515, 1.490, 1.472))
    plate(it, S, 180, lambda t: A0(hh(t)), pt, bo, cols=(.10, .22, .35, .50, .64, .78, .90), rows=T, off=.004, relief=lambda s, t: .004 * math.exp(-((hh(t) - z(1.520) - .040 * s) / .018) ** 2) * (1 - soft((s - .55) / .35)), keep=True, rim='', edges='b', th=.007, lip=.012, bind=HD, center=True, role='wrap', ramp=CLOTH, smooth=40, name='hood')
    # one thread along the fold, from the brow over the crown and down the back
    V = []; Q = []
    for p in it.parts:
        if p['name'] == 'hood': n0 = len(V); V += [v.copy() for v in p['v']]; Q += [[n0 + i for i in q] for q in p['f']]
    T_ = BVHTree.FromPolygons(V, Q); o0 = Vector((0, cy, z(1.600))); hw = .0036 * f; m = 24; rows = []
    for i in range(m + 1):
        q = rad(mix(Z(b, 32, 32), 238, i / m)); dr = Vector((0, -math.cos(q), math.sin(q))); w = []
        for x in (-1.9, -1., 0, 1., 1.9):
            c = Vector((x * hw, o0.y, o0.z)); hit = T_.ray_cast(c + dr * .5, -dr, .5)[0]; w.append((hit or c + dr * .13) + dr * (-.004 if abs(x) > 1.03 else .0052))
        rows.append(w)
    n = 5; it.put([p for w in rows for p in w], [[i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j] for i in range(m) for j in range(n - 1)], 'wrap', HD, lambda p: p - o0, False, ramp=THREAD, closed=False, name='thread', smooth=50)
    hs = [bo, z(1.472), z(1.482), z(1.505), z(1.53), z(1.56), z(1.595), z(1.625), z(1.648), z(1.664), z(1.6749)]; P = [S(A0(h), h, .003) for h in hs]; P[-1].x = 0; Q = P + [Vector((-p.x, p.y, p.z)) for p in P[-2::-1]]; cord(it, Q, .0058 * f, FACE, HD, 'hood_rim', n=6, up=lambda p: p - Vector((0, cy, p.z)), tone=.0)
    m = len(Q); hl = curve((bo, 98), (z(1.505), 98), (z(1.55), 92), (z(1.60), 78), (z(1.64), 56), (z(1.663), 34), (ap, 0))
    def skin(a, h): o = Vector((0, Z(b, -.004, -.028), h)); d = Vector((math.sin(rad(a)), -math.cos(rad(a)), .0)); x = b.ray(o, d) or .08; return o + d * (min(x, .1) + .005)
    I = [skin(hl(h), min(h, z(1.655))) for h in hs]; I[-1].x = 0; I = I + [Vector((-p.x, p.y, p.z)) for p in I[-2::-1]]; rows = [Q, [p.lerp(i, .5) + (p - Vector((0, cy, p.z))).normalized() * .006 for p, i in zip(Q, I)], I]; ln = dict(ramp=INK, closed=False, name='lining', smooth=80)
    it.put([p for w in rows for p in w], [[k * m + i, k * m + i + 1, (k + 1) * m + i + 1, (k + 1) * m + i] for k in (0, 1) for i in range(m - 1)], 'wrap', HD, lambda p: Vector((0, cy - .5, p.z)) - p + Vector((-p.x * 2, 0, 0)), False, **ln)
    n = 13; B = [[S(mix(op(h), 360 - op(h), j / n), h, -.004) for j in range(n + 1)] for h in (z(1.500), z(1.53), z(1.57), z(1.62))]; it.put([p for w in B for p in w], [[k * (n + 1) + j, k * (n + 1) + j + 1, (k + 1) * (n + 1) + j + 1, (k + 1) * (n + 1) + j] for k in range(3) for j in range(n)], 'wrap', HD, lambda p: Vector((0, cy, p.z)) - p, False, **ln); close_crown(it, 'hood', S(0, pt), .012); return it

A.SETS['cinderweave'] = dict(torso=torso, hands=hands, legs=legs, feet=feet, head=head)
