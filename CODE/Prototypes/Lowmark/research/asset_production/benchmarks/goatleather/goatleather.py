# Goat leather: a warm padded coat with rolls of fleece at every opening. Reference: benchmarks/references/Ranged/02 Goat leather.png, build brief: benchmarks/briefs/ranged/02_GOAT_LEATHER.md.
# What makes it its own: thick round fleece rolls, large soft quilted diamonds, and horn toggles. A round, bundled outline without corners.
import armour as A, wear
from wear import Worn, shirt, trousers
from plates import *
from plate import Hull, Limb, under, plate, curve, line, soft, clamp, mix, gore
from hide import Norm, Cape, beneath, tube, fold, cord, strap, shoe, seam
from drape import raised, cape_sleeve, cape_bind, ride
from slab import normal
from soft import quilt, fleece, toggle
TAN = ('#4d3216', '#80552a', '#a97840', '#cfa066'); BROWN = ('#2b1b10', '#4b321f', '#6b4a30', '#8f6847'); DARK = ('#20140c', '#3a2517', '#553923', '#765338'); WOOL = ('#6d5a3e', '#9d8661', '#c4ae88', '#e2d2b1'); HORN = ('#5d4a30', '#97805a', '#c9b48c', '#efe2c2')
PANTS = ('#1b130d', '#30231a', '#463427', '#604a39'); SHIRT = ('#1f150e', '#37271b', '#50392a', '#6e533e'); STEEL = ('#2c2e30', '#5a5e61', '#8b9093', '#c4c8ca'); SOLE = ('#1a100a', '#2f1e13', '#4a3020', '#694730'); INK = ('#0d0907', '#15100c', '#201812', '#2e231b')
new = lambda b, n, slot: Worn(b, 'x', 'Goat Leather ' + n, slot, 'steel', 9000, metal=STEEL); Z = lambda b, m, f: (m, f)[b.k]; rad = math.radians; SP = lambda n: tuple(i / n for i in range(1, n)); W = dict(role='wrap', smooth=62)

def cape(b):
    if b.k == 0: return Cape([(.088, 1.477), (.145, 1.468), (.206, 1.454), (.254, 1.418), (.284, 1.350), (.298, 1.262)], [(.104, 1.430), (.142, 1.385), (.176, 1.340), (.200, 1.300), (.210, 1.262), (.210, 1.225)], [(.066, 1.492), (.092, 1.452), (.120, 1.392), (.143, 1.320), (.152, 1.250), (.152, 1.180)], .060)
    return Cape([(.076, 1.423), (.120, 1.411), (.172, 1.397), (.212, 1.364), (.240, 1.312), (.254, 1.255)], [(.088, 1.378), (.124, 1.338), (.164, 1.296), (.187, 1.262), (.193, 1.236), (.191, 1.208)], [(.040, 1.438), (.062, 1.402), (.081, 1.346), (.097, 1.290), (.105, 1.240), (.105, 1.200)], .045)
def trunk_hull(b):
    if b.k == 0: r = [(1.00, .152, .128, .127, 2.15), (1.05, .150, .127, .120, 2.15), (1.10, .152, .131, .126, 2.15), (1.16, .161, .135, .142, 2.2), (1.22, .172, .137, .161, 2.3), (1.29, .179, .134, .181, 2.35), (1.35, .179, .114, .183, 2.35), (1.42, .160, .080, .168, 2.3)]
    else: r = [(1.03, .142, .111, .107, 2.1), (1.08, .131, .113, .096, 2.1), (1.12, .130, .117, .095, 2.1), (1.17, .138, .126, .102, 2.2), (1.22, .148, .134, .115, 2.3), (1.265, .151, .131, .126, 2.3), (1.31, .147, .107, .128, 2.3), (1.38, .120, .066, .112, 2.2)]
    return Hull(r)
def calm(b, k=1., far=.035):
    """Weights for the coat: most of the pull of the arms goes to the chest, so it does not tear at the armhole."""
    def w(p):
        o = dict(b.weights(p)); q = k * (1 - soft((abs(p.x) - b.J['LeftArm'].x + .01) / far)); m = sum(o[n] for n in o if 'Arm' in n or 'Shoulder' in n) * q
        o = {n: x * (1 - q) if 'Arm' in n or 'Shoulder' in n else x for n, x in o.items()}; o['Spine2'] = o.get('Spine2', 0) + m; return o
    return w

def torso(b):
    it = new(b, 'Coat', 'torso'); f = (1., .9)[b.k]; shirt(it, ramp=SHIRT, hem=.028, collar=.004); H = trunk_hull(b); hem = Z(b, 1.030, 1.075); C = cape(b); CN = Norm(C); J, e = b.J['LeftArm'], b.E['LeftArm']; cb = cape_bind(b, C, arm=.42, back=.62, start=.115); vb = calm(b)
    # quilted coat: light front and back, brown sides
    top = lambda a: Z(b, 1.290, 1.245) + .100 * f * abs(math.cos(rad(a))) ** .9
    qo = lambda s, t: .008 - .013 * soft((t - .86) / .12) - .016 * soft((s - .22) / .25) * (1 - soft((t - .22) / .16))      # flat under the belt and under the cape
    quilt(it, H, 0, 64, lambda s: top(64 * s), hem, 1.5, 2, .0105, vb, TAN, off=qo); quilt(it, H, 180, 122, lambda s: top(180 - 58 * s), hem, 1.5, 2, .0105, vb, TAN, off=qo)
    plate(it, H, 58, 128, lambda s: top(58 + 70 * s) - .012, hem, cols=SP(5), rows=SP(5), off=.004, rim='', edges='', bind=vb, ramp=BROWN, name='coat_side', **W)
    # smooth short cape, open in front with round corners; fleece along its edge
    lo = curve((0, .60), (.05, .80), (.12, .93), (.24, .985), (.45, 1.0), (.62, .99), (.80, .95), (1, 1.0)); A0 = 9
    plate(it, CN, lambda t: A0 + 5 * soft(t), 180, lambda s: mix(.24, .06, soft(s / .3)), lo, cols=(.03, .08, .14, .21, .29, .37, .45, .53, .61, .69, .77, .85, .93), rows=(.18, .36, .54, .70, .86), off=lambda s, t: .007 + .004 * t, rim='', edges='bl', th=.008, lip=.02, bind=cb, ramp=BROWN, name='cape', role='wrap', smooth=58)
    P = [CN(mix(A0 + 5 * soft(lo(0)), 180, s), lo(s), .008) for s in [0, .02, .05, .09, .14] + [.14 + .86 * i / 16 for i in range(1, 17)]]; P = [CN(A0 + 1, .42, .010), CN(A0 + 2.5, .52, .010)] + P + [P[-2].copy()]; P[-1].x *= -1
    fleece(it, P[:-1], .0210 * f, cb, WOOL, seed=2, ends=.6)
    # the big double collar
    m = curve((0, .13), (35, Z(b, .222, .135)), (80, Z(b, .180, .075)), (125, .01), (180, -.02)); a_ = [4 + 176 * i / 13 for i in range(14)]; full = lambda q: [CN(a, *q(a)) for a in a_] + [CN(360 - a, *q(a)) for a in a_[-2::-1]]; CH = {'Spine2': 1}; up = lambda p: (0, 0, 1)
    k = dict(name='collar', both=False, n=10, step=.66, lump=.11, ends=.72, up=up); drop = lambda a, w: 1 - soft((a - 2) / w)
    R_ = full(lambda a: (m(a) + .25 + .13 * drop(a, 62) + .03 * soft((a - 100) / 60), .026 * f)); fleece(it, R_, lambda t: .038 * f * (.70 + .30 * math.sin(math.pi * t) ** .5), ride(cb, R_), WOOL, seed=3, **k)
    R_ = full(lambda a: (m(a) + .02 + .24 * drop(a, 60), .034 * f)); fleece(it, R_, lambda t: .036 * f * (.68 + .32 * math.sin(math.pi * t) ** .5), ride(cb, R_), WOOL, seed=4, **k)
    neck(it, b, f, vb)
    # one large horn toggle on a leather bridge
    p = CN(0, .52); p = Vector((0, p.y - .040 * f, p.z)); X = Vector((1, 0, 0)); w = .056 * f; cord(it, [p + X * w * q for q in (-1, -.88, -.5, 0, .5, .88, 1)], lambda t: .0175 * f * curve((0, .50), (.07, .95), (.27, .84), (.5, .74), (.73, .84), (.93, .95), (1, .50))(t), HORN, CH, 'toggle', n=9, role='metal', tone=.04)
    for s in (-1, 1): cord(it, [p + X * s * .030 * f + (U * math.cos(t) + Vector((0, 1, 0)) * math.sin(t)) * .0195 * f for t in [math.tau * i / 10 for i in range(10)]], .0062 * f, DARK, CH, 'toggle', n=6, loop=True); q = CN(s * 17, .52, .012); cord(it, [p + X * s * .030 * f + Vector((0, .016 * f, 0)), p + X * s * .052 * f + Vector((0, .024 * f, 0)), q], .0075 * f, DARK, cb, 'toggle', n=6)
    # full quilted sleeve, fleece above the elbow, thin sleeve below
    d = (e - J).normalized(); L = (e - J).length; cut = .32 * L; wb, sb = cape_sleeve(b, vb, cb, J, d, cut); wb, sb = raised(b, J, d, L, wb), raised(b, J, d, L, sb); sleeve(it, b, f, J, d, L, sb)
    for p in it.parts:
        if p['name'] == 'shirt': p['bind'] = wb; keep = [i for i, q in enumerate(p['f']) if not all((Vector((abs(p['v'][x].x), p['v'][x].y, p['v'][x].z)) - J).dot(d) > cut - .008 and abs(p['v'][x].x) > J.x - .05 for x in q)]; p['tone'] = [p['tone'][i] for i in keep]; p['f'] = [p['f'][i] for i in keep]
    join = seam(it, 'sleeve', 'shirt', J, d, cut, 12, wb); it.clear(A.covers(b, 'torso'), only=('shirt', 'sleeve', 'undersleeve')); under(it, 'shirt', H, hem - .09, Z(b, 1.285, 1.245), lambda a, z: hem + .03 < z < Z(b, 1.23, 1.19), share=.84, wide=1.5, reach=J.x + .008)
    for p in it.parts:          # the shoulder sits lower under the cape
        if p['name'] in ('shirt', 'sleeve'):
            for v in p['v']: q = Vector((abs(v.x), v.y, v.z)) - J; h = q.dot(d); r = q - d * h; v -= Vector((math.copysign(r.x, v.x * r.x), r.y, r.z)).normalized() * .012 * soft((abs(v.x) - J.x + .07) / .035) * (1 - soft((h - cut) / .055)) * soft((r.z + .02) / .025)
    gore(it, b, H, vb, BROWN, Z(b, 1.225, 1.190), off=-.014, wide=1.12, much=0.7, covered=lambda a, z: hem + .01 < z < Z(b, 1.268, 1.224) + .100 * f * abs(math.cos(rad(a))) ** .9); beneath([p for p in it.parts if p['name'] == 'gore'], [p for p in it.parts if p['name'] == 'cape'], gap=0.060, edge=.012, deep=0.068)
    for p in it.parts:          # shows under a raised arm: little baked shade
        if p['name'] in ('shirt', 'gore'): p['ao'] = .15
    cp = [p for p in it.parts if p['name'] == 'cape']; qu = [p for p in it.parts if p['name'] == 'quilt']; beneath([p for p in it.parts if p['name'] in ('shirt', 'coat_side')] + qu[2:], cp, gap=.050, edge=.012, deep=.055); beneath(qu[:2], cp, gap=.024, edge=.010, deep=.035); join(); return it

def sleeve(it, b, f, J, d, L, sb):
    """Plain cloth under the cape, then quilted down to the fleece roll."""
    tube(it, b, [('LeftArm', t) for t in (.32, .42, .50)], 12, lambda i, a, u: (.012, .017, .018)[i] * f, 'sleeve', BROWN, cap=Z(b, .062, .060), start=.5, bind=sb)
    M = Limb(b, ('LeftArm',), J, d, (0, -1, 0), [(q * L, o * f) for q, o in ((.40, .017), (.50, .021), (.62, .025), (.74, .027), (.84, .024), (.92, .018))], (1, 0, 0), half=.02)
    quilt(it, M, 0, 360, .42 * L, .90 * L, 3, 1.5, .0095, sb, BROWN, name='sleeve_quilt'); fleece(it, [M(a, .90 * L + .004 * math.sin(rad(2 * a)), .004) for a in range(0, 360, 24)], .0235 * f, 'skin', WOOL, loop=True, seed=5, up=lambda p: d)
    tube(it, b, [('LeftArm', t) for t in (.82, .92)] + [('LeftForeArm', t) for t in (.0, .08, .16, .26, .40)], 12, lambda i, a, u: .0065, 'undersleeve', SHIRT, cap=Z(b, .062, .060))

def neck(it, b, f, vb):
    if b.k == 0: r = [(1.42, .108, .086, .128, 2.1), (1.47, .097, .082, .126, 2.1), (1.525, .088, .080, .112, 2.1)]
    else: r = [(1.36, .092, .076, .096, 2.1), (1.41, .083, .076, .092, 2.1), (1.462, .076, .080, .084, 2.1)]
    t = Z(b, 1.506, 1.442); plate(it, Hull(r), 0, 180, curve((0, t - .078 * f), (.14, t - .050 * f), (.34, t - .010), (.6, t), (1, t + (.004, .030)[b.k])), t - .10 * f, cols=SP(8), rows=(.4,), off=lambda s, u: .004 + .004 * (1 - u), rim='', bevel='t', edges='t', th=.007, lip=.05, bind='skin', center=True, ramp=DARK, name='collar_inner', **W)

def hands(b):
    it = new(b, 'Bracers', 'hands'); glove(it, b, DARK); J, e = b.J['LeftForeArm'], b.E['LeftForeArm']; d = (e - J).normalized(); L = (e - J).length; B = {'LeftForeArm': 1}; f = (1., .9)[b.k]
    V = Limb(b, ('LeftForeArm',), J, d, (1, 0, .3), ((.030, .0135), (.06, .0135), (.10, .012), (.15, .010), (L - .02, .009)))
    plate(it, V, 0, 360, .030, L - .010, cols=SP(12), rows=(.35, .7), off=0., rim='', bevel='tb', edges='tb', lip=.02, th=.005, ramp=DARK, bind=B, name='bracer', **W)
    plate(it, V, -74, 74, .034 * f, L - .034, cols=SP(6), rows=(.33, .67), off=.0055, relief=lambda s, t: .004 * math.sin(math.pi * clamp(s)) ** .7, keep=True, rim='', bevel='tblr', edges='tblr', lip=.006, th=.006, ramp=TAN, bind=B, name='guard', **W)
    for h in (.36, .66): strap(it, V, -170, 190, lambda s, h=h: h * L, .017 * f, DARK, B, n=15, loop=True, lift=.012, th=.004); p = V(4, h * L, .015); n = normal(V, 4, h * L); toggle(it, p, n, n.cross(d), .026 * f, .0100 * f, B, HORN, DARK)
    fleece(it, [V(a, L - .020, .006) for a in range(0, 360, 24)], .0165 * f, B, WOOL, loop=True, seed=6, up=lambda p: d)
    V.tuck(it, 'glove', .0, L - .004, .006); it.clear(A.covers(b, 'hands'), .002, only=('glove',)); return it

def hip_hull(b):
    if b.k == 0: r = [(.62, .224, .158, .200, 2.2), (.72, .222, .156, .199, 2.2), (.83, .206, .148, .188, 2.2), (.91, .184, .139, .170, 2.2), (.97, .160, .130, .145, 2.2), (1.02, .149, .127, .125, 2.2), (1.06, .146, .126, .116, 2.2)]
    else: r = [(.64, .223, .148, .191, 2.2), (.75, .221, .145, .190, 2.2), (.86, .206, .134, .178, 2.2), (.95, .180, .120, .157, 2.2), (1.01, .150, .111, .124, 2.15), (1.06, .131, .111, .099, 2.15), (1.10, .125, .111, .090, 2.15)]
    return Hull(r)
def skirt(b, bb):
    """Coat skirt: hips at the belt, more and more thigh below, both legs together in the middle."""
    zt, zb = bb, b.J['LeftUpLeg'].z - .14
    def w(p): a = .74 * soft((zt - p.z) / (zt - zb)); s = clamp(.5 + p.x / .20); return {k: v for k, v in {'Hips': 1 - a, 'LeftUpLeg': a * s, 'RightUpLeg': a * (1 - s)}.items() if v > 1e-4}
    return w

def legs(b):
    it = new(b, 'Coat Skirt', 'legs'); trousers(it, low=-.002, ramp=PANTS); H = hip_hull(b); f = (1., .97)[b.k]; HP = {'Hips': 1}; belt, bb = Z(b, 1.044, 1.092), Z(b, .992, 1.042); SW = skirt(b, bb)
    # middle panels, the same in front and behind, ending in a rounded lozenge
    lz = lambda s: Z(b, .782, .814) + .070 * soft(s) ** 1.0 * (1 if s > .25 else .8); mo = lambda s, t: -.002 + .008 * t
    for q, sg in ((0, 1), (180, -1)):
        quilt(it, H, q, lambda t, q=q, sg=sg: q + sg * (24 - 3 * t), bb + .006, lz, 1, 1.5, .0090, SW, TAN, off=mo); cord(it, [H(q + sg * (24 - 3) * s, lz(abs(s)), .008) for s in [-1 + i / 7 for i in range(15)]], .0062, BROWN, SW, 'hem', n=6, both=False)
    # side panels sweep down and back, bordered in brown, fleece all along the edge
    a0, a1 = lambda t: 18 + 8 * t, lambda t: 160 - 5 * t; lo = curve((0, Z(b, .812, .842)), (.08, Z(b, .775, .805)), (.25, Z(b, .738, .768)), (.55, Z(b, .712, .742)), (.80, Z(b, .728, .758)), (.94, Z(b, .762, .790)), (1, Z(b, .800, .828))); so = lambda s, t: .008 + .012 * soft(t / .8)
    quilt(it, H, a0, a1, bb + .006, lo, 3, 1.5, .0105, SW, BROWN, off=so)
    P = [H(a0(t), mix(bb + .006, lo(0), t), so(0, t) + .004) for t in (.06, .25, .45, .65, .85)] + [H(mix(a0(1), a1(1), s), lo(s), so(s, 1) + .002) for s in [i / 16 for i in range(17)]] + [H(a1(t), mix(bb + .006, lo(1), t), so(1, t) + .004) for t in (.85, .65, .45, .25, .06)]
    fleece(it, P, lambda t: .0165 * f * mix(.62, 1, soft(min(t, 1 - t) / .22)), SW, WOOL, seed=7, ends=.6)
    # inner side of the skirt, seen from below when it lifts
    v = [H(mix(a0(t), a1(t), s), mix(bb, lo(s), t), so(s, t) - .006) for t in (.35, .7, 1.) for s in [i / 10 for i in range(11)]]; it.put(v, [[r * 11 + i, r * 11 + i + 1, (r + 1) * 11 + i + 1, (r + 1) * 11 + i] for r in range(2) for i in range(10)], 'wrap', SW, lambda p: Vector((0, 0, p.z)) - p, True, ramp=DARK, closed=False, name='lining', smooth=70)
    # belt with a square steel buckle
    plate(it, H, 0, 180, belt, bb, cols=SP(9), rows=(.5,), off=.017, rim='', bevel='tb', edges='tb', lip=.010, th=.008, bind=HP, center=True, ramp=DARK, name='belt', **W); zc = (belt + bb) / 2; buckle(it, H(0, zc, .020), Vector((1, 0, 0)), U, .035, .032, .0062, HP, False)
    # loose trousers, folded over the boots
    F = [fold(.44, .012, 60, .09, .05), fold(.58, .016, 100, .070, .06), fold(.72, .022, 60, .060, -.05), fold(.86, .026, 120, .055, .05)]; st = [('LeftUpLeg', t) for t in (.42, .52, .62, .71, .79, .87, .94)] + [('LeftLeg', t) for t in (.0, .055, .11, .165, .23)]
    tube(it, b, st, 16, lambda i, a, u: .014 + .020 * math.sin(math.pi * clamp(u * .92)) ** 1.3 + sum(q(a, u) for q in F) - .013 * soft((u - .88) / .12), 'leg', PANTS, ref=(-1, 0, 0), cap=.13, minx=.004)
    kz = b.J['LeftLeg'].z; Limb(b, ('LeftLeg',), b.J['LeftLeg'], (b.J['LeftFoot'] - b.J['LeftLeg']).normalized(), (0, -1, 0), ((.03, .012), (.12, .011), (.30, .010)), (1, 0, 0), half=.022).tuck(it, 'trousers', .13, .60, .012)
    for p in it.parts:
        if p['name'] == 'trousers': keep = [i for i, q in enumerate(p['f']) if not all(kz - .06 < p['v'][x].z < kz + .20 for x in q)]; p['tone'] = [p['tone'][i] for i in keep]; p['f'] = [p['f'][i] for i in keep]
    it.clear(A.covers(b, 'legs'), only=('trousers', 'leg')); under(it, 'trousers', H, Z(b, .76, .79), 1.2, lambda a, z: False, share=.88, wide=1.5)
    def tb(v):          # under the skirt the trousers move with it
        t = soft((v.z - Z(b, .70, .73)) / .10); o = {n: x * (1 - t) for n, x in b.weights(v).items()}
        for n, x in SW(v).items(): o[n] = o.get(n, 0) + x * t
        return o
    for p in it.parts:
        if p['name'] in ('trousers', 'leg'): p['bind'] = tb
    return it

def buckle(it, c, x, u, w, h, r, B, both):
    n = x.cross(u).normalized(); c = c + n * .006; sg = lambda v: math.copysign(abs(v) ** .4, v); cord(it, [c + x * w * sg(math.cos(a)) + u * h * sg(math.sin(a)) for a in [math.tau * (i + .5) / 16 for i in range(16)]], r, None, B, 'buckle', loop=True, n=6, up=lambda p: n, role='metal', both=both); cord(it, [c - x * w * .95, c + x * w * 1.02 + n * .003], r * .6, None, B, 'buckle', n=5, role='metal', both=both)

def feet(b):
    it = new(b, 'Boots', 'feet'); J, ank = b.J['LeftLeg'], b.J['LeftFoot']; dn = (ank - J).normalized(); L = (ank - J).length; KN = {'LeftLeg': 1}; f = (1., .94)[b.k]; F, N, hz, arch = shoe(it, b, BROWN, SOLE, Z(b, .175, .173), finish=True, nose=True, grow=.0085, clean=True); hs = lambda z: (J.z - z) / -dn.z
    G = Limb(b, ('LeftLeg',), J, dn, (0, -1, 0), ((.03, .013), (.07, .0125), (.12, .012), (.18, .012), (.24, .012), (.30, .011), (L - .075, .0115)), (1, 0, 0), half=.022); bt = hs(Z(b, .142, .140)); tp = hs(Z(b, .420, .432)); k = dict(bind=KN, role='wrap')
    plate(it, G, 180, 540, tp, bt, cols=SP(15), rows=(.2, .4, .6, .8), off=lambda s, t: .0075 + .003 * soft((t - .85) / .15), rim='', bevel='b', edges='b', th=.007, lip=.02, ramp=BROWN, name='shaft', smooth=60, **k)
    # long soft lozenge down the front, one buckled strap, a fold at the ankle
    zt, zb_ = Z(b, .352, .360), Z(b, .196, .194); hw = lambda t: 50 * curve((0, .16), (.22, .95), (.4, 1.), (1, .30))(t); plate(it, G, lambda t: -hw(t), hw, hs(zt), hs(zb_), cols=SP(5), rows=(.12, .25, .42, .6, .8), off=.0095, relief=lambda s, t: .004 * math.sin(math.pi * clamp(s)), keep=True, rim='', bevel='tblr', edges='tblr', th=.006, lip=.004, ramp=TAN, name='panel', smooth=50, **k)
    strap(it, G, 100, 460, lambda s: hs(Z(b, .372, .380)), .023, DARK, KN, n=17, loop=True, lift=.007, th=.005); p = G(14, hs(Z(b, .372, .380)), .012); n = normal(G, 14, hs(Z(b, .372, .380))); x = U.cross(n).normalized(); buckle(it, p, x, n.cross(x).normalized(), .019, .018, .0042, KN, True)
    plate(it, G, 180, 540, hs(Z(b, .200, .198)), hs(Z(b, .158, .156)), cols=SP(14), rows=(.33, .67), off=.008, relief=lambda s, t: .008 * math.sin(math.pi * clamp(t)) * (.7 + .3 * math.sin(math.tau * s)), keep=True, rim='', bevel='tb', edges='tb', th=.006, lip=.012, ramp=DARK, name='ankle', smooth=66, **k)
    fleece(it, [G(a, hs(Z(b, .424, .436)), .010) for a in range(0, 360, 24)], .030 * f, KN, WOOL, loop=True, n=9, step=.85, seed=8, up=lambda p: (0, 0, 1), flat=1.12); return it

def head(b):
    it = new(b, 'Hood', 'head'); HD = {'Head': 1}; f = (1., .95)[b.k]; pt = Z(b, 1.724, 1.682); cy = Z(b, .006, -.016); z = lambda m: pt - (1.724 - m) * (1., .985)[b.k]
    r = [(z(1.462), Z(b, .096, .088), Z(b, .084, .070), .102, 2.1), (z(1.480), Z(b, .110, .102), Z(b, .094, .082), .116, 2.1), (z(1.505), Z(b, .128, .121), Z(b, .110, .102), Z(b, .134, .120), 2.1), (z(1.55), .136, .121, Z(b, .146, .138), 2.1), (z(1.60), .125, .125, .143, 2.1), (z(1.64), .108, .124, .131, 2.1), (z(1.672), .088, .113, .112, 2.1), (z(1.696), .066, .092, .090, 2.05), (z(1.714), .040, .060, .058, 2.), (pt, .003, .005, .006, 2.)]
    r = [(h, w * f, a * f, c * f, q) for h, w, a, c, q in r]; S = Norm(Hull(r, lambda x, y, h: Vector((x, cy - y, h))), lambda p: Vector((0, cy, min(p.z - .001, z(1.60)))), dh=.004); ap = z(1.672); bo = z(1.462)
    op = curve((bo, 56), (z(1.480), 63), (z(1.505), 67), (z(1.55), 61), (z(1.60), 50), (z(1.64), 34), (z(1.660), 17), (ap, 0)); A0 = lambda h: op(h) if h < ap else 0.
    wp = curve((0, 0), (.125, .045), (.25, .13), (.375, .24), (.5, .38), (.625, .53), (.75, .69), (.875, .85), (1, 1)); hh = lambda t: mix(pt, bo, t)
    quilt(it, S, 180, lambda t: A0(hh(t)), pt, bo, 2, 2, .0110, HD, BROWN, off=.004, warp=wp)
    n = 6; B = [[S(-24 + 48 * j / n, h, .001) for j in range(n + 1)] for h in (z(1.650), z(1.676), z(1.702))]; it.put([p for w in B for p in w], [[k * (n + 1) + j, k * (n + 1) + j + 1, (k + 1) * (n + 1) + j + 1, (k + 1) * (n + 1) + j] for k in range(2) for j in range(n)], 'wrap', HD, lambda p: p - Vector((0, cy, p.z)), False, ramp=BROWN, closed=False, name='brow_seat', smooth=80)      # closes the notch above the middle of the brow fleece
    cord(it, [S(180, h, .006) for h in (pt - .002, z(1.714), z(1.696), z(1.672), z(1.64), z(1.60), z(1.55), z(1.51), z(1.478))], .0045, DARK, HD, 'hood_seam', n=5, both=False, up=lambda p: p - Vector((0, cy, z(1.60))))
    cord(it, [Vector((0, cy, pt + q)) for q in (-.010, .002, .010, .016, .020)], lambda t: .0170 * f * curve((0, .9), (.45, 1.), (.8, .72), (1, .30))(t), DARK, HD, 'hood_seam', n=8, both=False, up=lambda p: (0, 1, 0))          # the seams meet in a small leather button
    hs = [bo, z(1.470), z(1.482), z(1.505), z(1.53), z(1.56), z(1.595), z(1.625), z(1.648), z(1.662), z(1.6719)]; P = [S(A0(h), h, .004) for h in hs]; P[-1].x = 0; Q = P + [Vector((-p.x, p.y, p.z)) for p in P[-2::-1]]; fleece(it, Q, .0150 * f, HD, WOOL, name='hood_fleece', both=False, seed=9, ends=.8, up=lambda p: p - Vector((0, cy, p.z)))
    fleece(it, [S(a, z(1.474), .004) for a in [58 + 244 * i / 14 for i in range(15)]], .0150 * f, HD, WOOL, name='hood_fleece', both=False, seed=10, ends=.8, up=lambda p: p - Vector((0, cy, p.z)))
    m = len(Q); hl = curve((bo, 98), (z(1.505), 98), (z(1.55), 92), (z(1.60), 78), (z(1.64), 56), (z(1.660), 34), (ap, 0))      # dark lining back to the hairline, and behind the jaw
    def skin(a, h): o = Vector((0, Z(b, -.004, -.028), h)); d = Vector((math.sin(rad(a)), -math.cos(rad(a)), .0)); x = b.ray(o, d) or .08; return o + d * (min(x, .1) + .005)
    I = [skin(hl(h), min(h, z(1.655))) for h in hs]; I[-1].x = 0; I = I + [Vector((-p.x, p.y, p.z)) for p in I[-2::-1]]; rows = [Q, [p.lerp(i, .5) + (p - Vector((0, cy, p.z))).normalized() * .006 for p, i in zip(Q, I)], I]; ln = dict(ramp=INK, closed=False, name='lining', smooth=80)
    it.put([p for w in rows for p in w], [[k * m + i, k * m + i + 1, (k + 1) * m + i + 1, (k + 1) * m + i] for k in (0, 1) for i in range(m - 1)], 'wrap', HD, lambda p: Vector((0, cy - .5, p.z)) - p + Vector((-p.x * 2, 0, 0)), False, **ln)
    n = 13; B = [[S(mix(op(h), 360 - op(h), j / n), h, -.004) for j in range(n + 1)] for h in (z(1.480), z(1.53), z(1.57), z(1.62))]; it.put([p for w in B for p in w], [[k * (n + 1) + j, k * (n + 1) + j + 1, (k + 1) * (n + 1) + j + 1, (k + 1) * (n + 1) + j] for k in range(3) for j in range(n)], 'wrap', HD, lambda p: Vector((0, cy, p.z)) - p, False, **ln); return it

A.SETS['goatleather'] = dict(torso=torso, hands=hands, legs=legs, feet=feet, head=head)
