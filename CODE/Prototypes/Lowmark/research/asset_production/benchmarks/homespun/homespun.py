# Homespun: a loose, mended working robe tied with rope. Reference: benchmarks/references/Mage/01 Homespun.png, build brief: benchmarks/briefs/mage/01_HOMESPUN.md.
# What makes it its own: a real twisted rope with a big knot, sleeves pushed up in fat rolls, frayed hems at three heights, and one square patch.
import armour as A, wear
from wear import Worn, shirt, trousers
from plates import *
from plate import Hull, Limb, under, plate, curve, line, soft, clamp, mix, gore
from hide import Norm, Cape, beneath, tube, fold, cord, strip, shoe, seam
from slab import slat, slim
from drape import raised, cape_sleeve, cape_bind
from robe import Robe, robe_bind, fray, rope, layer, behind
OAT = ('#5a4d38', '#8c7b5c', '#b7a582', '#d8c9a8'); MOSS = ('#2f2a1b', '#4d4730', '#6d6547', '#918864'); DEEP = ('#282417', '#403b28', '#5b543b', '#7b7354'); LINEN = ('#5e5644', '#8f866e', '#bbb196', '#ddd5bd'); WRAP = ('#1e1814', '#352b25', '#4e4138', '#6f5f53')
ROPE = ('#5a4424', '#8f6f3f', '#bd9a60', '#e2c48c'); WOOD = ('#4a2814', '#7d4823', '#a86a37', '#cf9458'); SHOE = ('#24150d', '#432a1b', '#61402a', '#875d3f'); SOLE = ('#1a100a', '#2f1e13', '#4a3020', '#694730'); DYE = ('#262c18', '#3f4a28', '#59663a', '#7a8855'); INK = ('#15120b', '#201c12', '#2e291b', '#3f3927')
new = lambda b, n, slot: Worn(b, 'x', 'Homespun ' + n, slot, 'steel', 9000, metal=WOOD, wrap=OAT); Z = lambda b, m, f: (m, f)[b.k]; rad = math.radians; SP = lambda n: tuple(i / n for i in range(1, n)); fa = lambda a: abs((a + 180) % 360 - 180)

def cape(b):
    if b.k == 0: return Cape([(.088, 1.478), (.144, 1.467), (.204, 1.454), (.252, 1.418), (.280, 1.355), (.294, 1.285)], [(.104, 1.430), (.140, 1.385), (.172, 1.340), (.192, 1.300), (.199, 1.262), (.196, 1.205)], [(.066, 1.492), (.090, 1.452), (.116, 1.392), (.136, 1.325), (.142, 1.265), (.138, 1.200)], .060)
    return Cape([(.076, 1.424), (.120, 1.411), (.170, 1.397), (.210, 1.366), (.237, 1.318), (.252, 1.265)], [(.088, 1.378), (.122, 1.338), (.160, 1.296), (.182, 1.264), (.186, 1.240), (.180, 1.205)], [(.040, 1.438), (.060, 1.402), (.078, 1.346), (.091, 1.296), (.096, 1.255), (.094, 1.205)], .045)
def trunk_hull(b):
    if b.k == 0: r = [(1.00, .150, .126, .126, 2.15), (1.05, .150, .128, .120, 2.15), (1.10, .153, .133, .128, 2.15), (1.16, .160, .135, .142, 2.2), (1.22, .170, .134, .158, 2.3), (1.29, .177, .132, .178, 2.4), (1.35, .178, .112, .180, 2.4), (1.42, .160, .080, .166, 2.3)]
    else: r = [(1.03, .140, .110, .106, 2.1), (1.08, .130, .112, .096, 2.1), (1.12, .131, .118, .096, 2.1), (1.17, .138, .125, .102, 2.2), (1.22, .147, .132, .114, 2.3), (1.265, .150, .129, .124, 2.35), (1.31, .146, .106, .126, 2.35), (1.38, .120, .066, .112, 2.2)]
    return Hull(r)
def calm(b, k=1., far=.035):
    """Cloth on the trunk: most of the pull of the arms goes to the chest, so it does not tear at the armhole."""
    def w(p):
        o = dict(b.weights(p)); q = k * (1 - soft((abs(p.x) - b.J['LeftArm'].x + .01) / far)); m = sum(o[n] for n in o if 'Arm' in n or 'Shoulder' in n) * q
        o = {n: x * (1 - q) if 'Arm' in n or 'Shoulder' in n else x for n, x in o.items()}; o['Spine2'] = o.get('Spine2', 0) + m; return o
    return w

def torso(b):
    it = new(b, 'Tunic', 'torso'); f = (1., .9)[b.k]; shirt(it, ramp=MOSS, hem=.028, collar=.004); H = trunk_hull(b); hem = Z(b, 1.034, 1.080); C = cape(b); CN = Norm(C); J, e = b.J['LeftArm'], b.E['LeftArm']; vb = calm(b); cb = cape_bind(b, C)
    # loose tunic: a light front and back panel over darker sides, bloused over the rope
    top = lambda a: Z(b, 1.285, 1.240) + .115 * f * abs(math.cos(rad(a))) ** .9; bl = lambda a, t: (.016 * soft((t - .55) / .25) - .030 * soft((t - .86) / .14)) * f * (1 + .25 * math.sin(rad(a * 7)) + .2 * math.sin(rad(a * 11 + 40))); k = dict(role='wrap', th=.005, lip=.012, smooth=66, bind=vb); R = (.14, .28, .42, .55, .66, .76, .85, .93)
    plate(it, H, 28, 152, lambda s: top(28 + 124 * s) - .012, hem, cols=SP(9), rows=R, off=lambda s, t: .003 + bl(28 + 124 * s, t), rim='', edges='', ramp=MOSS, name='side', **k)
    for q, w in ((0, 44), (180, 40)): plate(it, H, q, lambda t, q=q, w=w: q + (1 if q == 0 else -1) * (w - 6 * t), lambda s, q=q, w=w: top(q + w * s), hem, cols=SP(5), rows=R, off=lambda s, t, q=q, w=w: .0085 + bl(abs(q - w * s), t), rim='', bevel='r', edges='r', center=True, ramp=OAT, name='panel', **k)
    # short worn cape, all of one piece, with a soft point in front and behind
    lo = lambda a: curve((0, 1.26), (10, 1.14), (26, .95), (48, .82), (85, .79), (120, .81), (150, .91), (168, 1.07), (180, 1.18))(a); n = 36; cs, ed = fray(lambda s: lo(180 * s), n, 2, .016, -.075, 4)
    plate(it, CN, 0, 180, .06, ed, cols=cs, rows=(.22, .44, .66, .85), off=lambda s, t: .009 + .004 * t, relief=lambda s, t: .0065 * soft((t - .35) / .5) * math.sin(rad(s * 180 * 6 + 30)), keep=True, rim='', bevel='b', edges='b', center=True, bind=cb, role='wrap', ramp=MOSS, name='cape', smooth=62, th=.006, lip=.022)
    # the hood lies round the neck in two slack folds
    if b.k == 0: r = [(1.42, .108, .086, .128, 2.1), (1.47, .097, .082, .126, 2.1), (1.525, .088, .080, .112, 2.1)]
    else: r = [(1.36, .092, .076, .096, 2.1), (1.41, .083, .076, .092, 2.1), (1.462, .076, .080, .084, 2.1)]
    t0 = Z(b, 1.506, 1.442); SPN = {'Spine2': 1}; plate(it, Hull(r), 0, 180, curve((0, t0 - .078 * f), (.14, t0 - .050 * f), (.34, t0 - .010), (.6, t0), (1, t0 + (.004, .030)[b.k])), t0 - .10 * f, cols=SP(8), rows=(.4,), off=lambda s, t: .004 + .004 * (1 - t), rim='', bevel='t', edges='t', th=.007, lip=.05, bind='skin', center=True, role='wrap', ramp=DEEP, name='collar', smooth=66)
    mid = curve((0, .16), (35, .085), (90, .0), (180, -.01)); g = curve((0, .55), (30, .70), (90, 1.), (180, 1.3))
    for i, (h0, h1, am, o) in enumerate(((.12, .34, .012, .010), (-.02, .19, .016, .015))):
        cn = lambda s, i=i: .006 * math.sin(s * 9 + i * 2); plate(it, CN, 0, 180, lambda s, h0=h0: mid(180 * s) + h0 * g(180 * s) + cn(s), lambda s, h1=h1: mid(180 * s) + h1 * g(180 * s) + cn(s), cols=SP(11), rows=(.18, .42, .68, .88), off=o, relief=lambda s, t, am=am: am * f * (1 + .25 * s) * math.sin(math.pi * clamp(t)) ** .75, keep=True, rim='', bevel='b', edges='b', th=.006, lip=.014, center=True, bind=lambda p: SPN, role='wrap', ramp=MOSS, name='cowl', smooth=72)
    # sleeves: a short wide one, then the long one pushed up in two fat rolls, then a thin linen sleeve on the arm
    d = (e - J).normalized(); L = (e - J).length; cut = .32 * L; wb, sb = cape_sleeve(b, vb, cb, J, d, cut); wb, sb = raised(b, J, d, L, wb), raised(b, J, d, L, sb); rolls = [(.745, .030), (.90, .031)]; F = [fold(.45, .007 * f, 200, .06, .05), fold(.80, .006 * f, 60, .06, -.05)]
    tube(it, b, [('LeftArm', t) for t in (.32, .42, .51, .59, .65, .675, .69)], 12, lambda i, a, u: ((.012, .018, .023, .027, .028, .018, .004)[i] * f + sum(q(a, u) for q in F) * (i < 5) + .004 * math.sin(rad(a * 3 + 50)) * (i in (3, 4, 5))), 'sleeve', OAT, cap=Z(b, .062, .060), start=.5, bind=sb)
    pr = curve((.60, .016), (.625, .034), (.67, .043), (.72, .045), (.765, .039), (.795, .029), (.82, .036), (.86, .041), (.905, .041), (.94, .031), (.96, .018), (.975, .006))      # soft folds: they lie at a slant and run into each other on one side
    RS = [('LeftArm', t) for t in (.60, .625, .67, .72, .765, .795, .82, .86, .905, .94, .96, .975)]; tube(it, b, RS, 13, lambda i, a, u: (pr(RS[i][1] + .034 * math.sin(rad(a + 30)) * math.sin(math.pi * clamp((RS[i][1] - .60) / .375)) ** .8) + .014 * math.exp(-((RS[i][1] + .034 * math.sin(rad(a + 30)) - .795) / .028) ** 2) * soft((math.cos(rad(a - 150)) + .1) / .7) + .003 * math.sin(rad(a * 2 + i * 35)) * (0 < i < 10)) * f, 'roll', MOSS, cap=Z(b, .064, .062), smooth=74, bind=sb)
    tube(it, b, [('LeftArm', t) for t in (.80, .90)] + [('LeftForeArm', t) for t in (.0, .08, .16, .24, .34)], 12, lambda i, a, u: .0055 + .0025 * (i in (2, 4)) - .003 * (i == 6), 'undersleeve', LINEN, cap=Z(b, .062, .060))
    for p in it.parts:
        if p['name'] == 'shirt': p['bind'] = wb; keep = [i for i, q in enumerate(p['f']) if not all((Vector((abs(p['v'][x].x), p['v'][x].y, p['v'][x].z)) - J).dot(d) > cut - .008 and abs(p['v'][x].x) > J.x - .05 for x in q)]; p['tone'] = [p['tone'][i] for i in keep]; p['f'] = [p['f'][i] for i in keep]
    join = seam(it, 'sleeve', 'shirt', J, d, cut, 12, wb); it.clear(A.covers(b, 'torso'), only=('shirt', 'sleeve', 'undersleeve')); under(it, 'shirt', H, hem - .09, Z(b, 1.285, 1.245), lambda a, z: hem + .03 < z < Z(b, 1.23, 1.19), share=.84, wide=1.5, reach=J.x + .008)
    for p in it.parts:          # the shoulder sits lower under the cape
        if p['name'] in ('shirt', 'sleeve'):
            for v in p['v']: q = Vector((abs(v.x), v.y, v.z)) - J; h = q.dot(d); r = q - d * h; v -= Vector((math.copysign(r.x, v.x * r.x), r.y, r.z)).normalized() * .012 * soft((abs(v.x) - J.x + .07) / .035) * (1 - soft((h - cut) / .055)) * soft((r.z + .02) / .025)
    gore(it, b, H, vb, MOSS, Z(b, 1.225, 1.190), off=-.014, wide=1.12, much=0.8, covered=lambda a, z: hem + .01 < z < Z(b, 1.265, 1.222) + .115 * f * abs(math.cos(rad(a))) ** .9); beneath([p for p in it.parts if p['name'] == 'gore'], [p for p in it.parts if p['name'] == 'cape'], gap=0.046, edge=.012, deep=0.054)
    for p in it.parts:          # shows under a raised arm: little baked shade
        if p['name'] in ('shirt', 'gore'): p['ao'] = .15
    pn = [p for p in it.parts if p['name'] == 'panel']; cp = [p for p in it.parts if p['name'] == 'cape']; beneath([p for p in it.parts if p['name'] in ('shirt', 'side')] + pn[1:], cp, gap=.036, edge=.012, deep=.04); beneath(pn[:1], cp, gap=.024, edge=.010, deep=.035); join(); return it

def hands(b):
    """Dark cloth strips wound from below the elbow to the palm; the fingers are bare, as on Echohewn: the skin that is not under a wrap has to stay visible."""
    it = new(b, 'Arm Wraps', 'hands'); J, e = b.J['LeftForeArm'], b.E['LeftForeArm']; d = (e - J).normalized(); L = (e - J).length; hh, ht = b.J['LeftHand'], b.E['LeftHand']; hl = (ht - hh).length; f = (1., .9)[b.k]
    V = Limb(b, ('LeftForeArm',), J, d, (1, 0, .3), ((.055, .0125), (.09, .0115), (.13, .0095), (L - .06, .0065), (L - .006, .0055))); W = dict(role='wrap', rim='', keep=True, ramp=WRAP, smooth=60, bind='skin'); n = 7; h0, h1 = .052 * f, L - .004; w = (h1 - h0) / n
    plate(it, V, -180, 180, h0 + .006, L + .010, cols=SP(12), rows=(.25, .5, .75), off=0., bevel='t', edges='tb', th=.004, lip=.02, name='wrap', **W)
    for i in range(n - 1, -1, -1): tl = (.009, -.011, .012, -.008, .010, -.012, .007)[i] * f; c = h0 + w * i; plate(it, V, -180, 180, lambda s, c=c, tl=tl, i=i: c + tl * math.sin(rad(s * 360 + 40 * i)) + .004, lambda s, c=c, tl=tl, i=i: c + w * 1.12 + tl * math.sin(rad(s * 360 + 40 * i)) + .004, cols=SP(12), rows=(), off=lambda s, t: .0045 - .0025 * t, bevel='t', edges='t', th=.004, lip=.01, name='wrap', **W)
    hb = tuple(q for q in set(b.dom) if q.startswith('LeftHand') and 'Thumb' not in q); m = hand_frame(b)[2]; M = Limb(b, hb, hh, ht - hh, m, [(k * hl, .0046 + .0040 * (k > .6)) for k in (.06, .2, .45, .70, .95)], second=(0, 1, 0), half=.012)
    plate(it, M, -180, 180, -.06 * hl, lambda s: hl * (.80 + .04 * math.cos(rad(s * 360))), cols=SP(14), rows=(.12, .25, .5, .75), off=lambda s, t: -.0055 * (1 - soft((t - .10) / .10)), bevel='b', edges='b', th=.0035, lip=.012, name='wrap', **W)
    for a0, sg in ((.34, 1), (.40, -1)): plate(it, M, -180, 180, lambda s: hl * (a0 + sg * .20 * math.sin(rad(s * 360))), lambda s: hl * (a0 + .23 + sg * .20 * math.sin(rad(s * 360))), cols=SP(14), rows=(.5,), off=.0028 + .002 * (sg < 0), relief=lambda s, t: .0012, bevel='tb', edges='tb', th=.0035, lip=.01, name='wrap', **W)
    return it

def skirt(b):
    if b.k == 0: r = [(.14, .286, .226, .286, 2.1), (.25, .280, .212, .272, 2.1), (.36, .270, .192, .256, 2.1), (.50, .252, .166, .234, 2.1), (.64, .232, .155, .210, 2.15), (.76, .214, .147, .190, 2.2), (.86, .194, .139, .177, 2.2), (.94, .168, .131, .157, 2.2), (1.00, .150, .126, .130, 2.2), (1.06, .146, .126, .118, 2.2)]
    else: r = [(.14, .280, .216, .274, 2.1), (.25, .274, .202, .260, 2.1), (.36, .264, .181, .246, 2.1), (.50, .248, .154, .226, 2.1), (.64, .230, .145, .203, 2.1), (.77, .213, .136, .181, 2.15), (.87, .198, .126, .168, 2.15), (.96, .172, .113, .146, 2.15), (1.03, .140, .109, .114, 2.15), (1.10, .125, .110, .092, 2.15)]
    return Robe(r, Z(b, 1.0, 1.05), .16, F=((40, 9, .5), (68, 10, .9), (98, 11, 1.1), (126, 10, .8), (152, 10, 1.), (173, 7, .8)), G=((62, 6, 1.), (84, 6, 1.2), (112, 6, 1.), (136, 6, 1.2), (160, 5, 1.)), f=(1., .97)[b.k], deep=.042, pinch=.013)

def legs(b):
    it = new(b, 'Robe Skirt', 'legs'); trousers(it, low=-.002, ramp=SHOE); C = skirt(b); f = C.f; HP = {'Hips': 1}; belt, bb = Z(b, 1.050, 1.098), Z(b, .992, 1.042); top = Z(b, 1.010, 1.060); bd = robe_bind(b, bb - .03, b.J['LeftUpLeg'].z - .20, front=(-.04, .24), back=(-.02, .23), low=(-.02, .16)); out = lambda o, g=.003: (lambda z: g + (o - g) * soft((top - .02 - z) / .16))
    # the change from leg to leg lies near the slit, so the front panels stay flat
    U_, O_, Y_ = out(-.036, -.002), out(.004), out(.024, .008); RW = lambda h: tuple((top - z) / (top - h) for z in (.93, .84, .75, .66, .585, .51, .435, .36)); k = dict(role='wrap', bind=bd, smooth=64, th=.0045, rim='', bevel='b')
    def sheet(a0, a1, zb, o, zt=top, rows=(.2, .4, .6, .8), **q): return plate(it, lambda a, h, x=0.: C(a, h, o(h) + x), a0, a1, zt, zb, rows=rows, **{**k, **q})
    # outer cloth: one piece from the left front edge round the back to the right front edge, a little open left of the middle
    q0, q1 = lambda t: C.at(mix(.026, .064, soft(t)) * f, mix(top, .27, t)), lambda t: C.at(mix(.012, -.020, soft(t)) * f, mix(top, .27, t)) + (0 if mix(.012, -.020, soft(t)) < 0 else 360)
    hm = curve((0, .262), (18, .285), (50, .325), (90, .340), (135, .318), (165, .290), (180, .278)); an = lambda s: mix(12, 356, s); cs, ed = fray(lambda s: hm(fa(an(s))), 58, 1, .010, .030, 4)
    sheet(q0, q1, ed, O_, cols=cs, rows=RW(.30), edges='blr', bevel='blr', lip=.004, both=False, ramp=OAT, name='outer_robe')
    # darker robe underneath, all round, longest in front of the shins; its columns are those of the outer cloth, so the two bend alike
    lay = lambda o: (lambda p: bd(Vector((p.x, p.y, 0)) * (1 + o * soft((.01 - p.y) / .06) / max(.05, math.hypot(p.x, p.y))) + U * p.z))      # each layer takes the weights of the outer cloth right in front of it (behind, both keep their own)
    K = (q1(.5) - q0(.5)) / 360; cu, eu = fray(lambda s: .185 + .012 * math.sin(math.tau * 4 * s + 1), 0, 3, .009, .026, 4, cols=[c * K for c in cs] + [mix(K, 1, q) for q in (0, .33, .67)])
    def UA(u, h):       # share of the way round -> angle, with every column exactly behind the same column of the outer cloth, also where the front edges slant
        t = clamp((top - h) / (top - hm(fa(an(clamp(u / K)))))); x, y = q0(t), q1(t); return mix(x, y, u / K) if u < K else mix(y, x + 360, (u - K) / (1 - K))
    US, G = behind(C, UA, U_, O_, top, push=Z(b, .018, .011), wide=(.24, .07))
    plate(it, US, 0, 1, top, eu, cols=cu, rows=RW(.185) + ((top - .305) / (top - .185), (top - .245) / (top - .185)), edges='b', both=False, ramp=DEEP, name='under_robe', **{**k, 'lip': .03, 'bind': layer(C, 0, 0, bd, 0, 0, G)})
    # short side flaps, cut on a slant
    cs, ed = fray(lambda s: curve((0, bb - .02), (.10, Z(b, .86, .90)), (.30, Z(b, .785, .815)), (.55, Z(b, .760, .790)), (.80, Z(b, .775, .805)), (.94, Z(b, .83, .87)), (1, Z(b, .90, .94)))(s), 18, 2, .008, .024, 4); sheet(38, 146, ed, Y_, cols=cs, edges='blr', bevel='blr', lip=.02, ramp=MOSS, name='side_flap', bind=lay(-.020))
    # the patch: square, plain and slightly crooked, with eight stitches
    S = lambda x, z, o=0.: (lambda a: C(a, z, O_(z) + o))(C.at(x, z)); x0, z0, w = -.128 * f, Z(b, .558, .578), .056 * f; c, s_ = math.cos(.07), math.sin(.07); Q = lambda u, v, o=0.: S(x0 + u * c - v * s_, z0 + (u * s_ + v * c) * 1.22, o)
    plate(it, Q, -w, w, w, -w, cols=(.25, .5, .75), rows=(.25, .5, .75), off=.0095, edges='tblr', both=False, ramp=DYE, name='patch', **{**k, 'bevel': 'tblr', 'lip': .004, 'smooth': 50})
    for i in range(8):
        u = (-.5, .5)[i % 2] * w; q = [(u, w, 0, 1), (u, -w, 0, 1), (w, u, 1, 0), (-w, u, 1, 0)][i // 2]; P = [Q(q[0] + q[2] * j * .011, q[1] + q[3] * j * .011, .0135) for j in (-1, 0, 1)]; n = (Q(q[0], q[1], .02) - Q(q[0], q[1], 0)).normalized(); slat(it, P, [n] * 3, .0028, .0030, bd, 'patch_stitch', role='wrap', ramp=LINEN, both=False, smooth=60)
    # the rope: two turns, a big knot left of the middle, two hanging ends with wooden beads
    r = .0132; m = (belt + bb) / 2; a_ = Z(b, 28, 30); ring = lambda z, o: [C(360 * i / 28, z + .004 * math.sin(rad(360 * i / 28 + 60)), o) for i in range(28)]
    for z, o in ((m + .0128, .017), (m - .0128, .019)): rope(it, ring(z, o), r, ROPE, HP, loop=True)
    kc = C(a_, m, .042); n = (C(a_, m, .05) - C(a_, m, 0)); n.z = 0; n.normalize(); x = U.cross(n).normalized(); g = 1.12 * r; ti = rad(28); ka, kv = x * math.cos(ti) + U * math.sin(ti), U * math.cos(ti) - x * math.sin(ti)
    # the knot: three tight turns, the middle one the fullest, and one strand drawn over them
    rope(it, [kc + ka * g * 1.65 * (u - 1.5) * .95 + (kv * math.cos(math.tau * u) * 1.55 + n * math.sin(math.tau * u) * 1.1) * r * (1.25 - .30 * abs(u - 1.5)) for u in [3 * i / 40 for i in range(41)]], g, ROPE, HP, name='knot')
    rope(it, [kc + (kv * .9 + ka * .2) * r * 2.3 * math.cos(t) * 1.05 + ka * r * 1.7 * math.cos(t) + n * r * 3.1 * math.sin(t) for t in [math.pi * (i / 10 * 1.3 - .15) for i in range(11)]], g, ROPE, HP, name='knot')
    for x1, x2, lo, sg in ((.086, .098, Z(b, .735, .760), 0), (.108, .134, Z(b, .690, .712), 1)):
        zs = [m - .012, m - .045, bb - .03, mix(bb, lo, .35), mix(bb, lo, .6), mix(bb, lo, .82), lo + .018]; P = []
        for i, z in enumerate(zs): u = i / 6; a = C.at(mix(x1, x2, u) * f, z); P.append(C(a, z, max(O_(z), Y_(z)) + mix(.036, .017, soft(u * 2.2))))
        rope(it, P, r * .92, ROPE, bd, name='rope_end'); D = (P[-1] - P[-2]).normalized(); c0 = P[-1]
        cord(it, [c0 - D * .008, c0 - D * .006, c0 + D * .024, c0 + D * .026], lambda t: (.0135, .0175, .0165, .0120)[round(t * 3)], WOOD, bd, 'bead', n=9, role='metal', tone=.05); cord(it, [c0 + D * .024, c0 + D * .040, c0 + D * .056], lambda t: (.0085, .0125, .0095)[round(t * 2)], ROPE, bd, 'tassel', n=7)
    # trousers move with the cloth above the hem, so a raised knee cannot come through
    it.clear(A.covers(b, 'legs'), only=('trousers',)); under(it, 'trousers', C.H, Z(b, .66, .66), 1.2, lambda a, z: False, share=(.70, .64)[b.k], wide=1.6)
    def tb(v):
        q = soft((v.z - .25) / .13); o = {}
        for w, m in ((bd(Vector((v.x * 1.1, v.y * 1.4, v.z))), q), (b.weights(v), 1 - q)):
            for n, x in w.items(): o[n] = o.get(n, 0) + x * m
        return o
    for p in it.parts:
        if p['name'] == 'trousers': p['bind'] = tb; keep = [i for i, q in enumerate(p['f']) if max(p['v'][x].z for x in q) < bb]; p['tone'] = [p['tone'][i] for i in keep]; p['f'] = [p['f'][i] for i in keep]
    return it

def feet(b):
    it = new(b, 'Ankle Boots', 'feet'); J, ank = b.J['LeftLeg'], b.J['LeftFoot']; dn = (ank - J).normalized(); L = (ank - J).length; KN = {'LeftLeg': 1}; F, N, hz, arch = shoe(it, b, SHOE, SOLE, Z(b, .175, .173), finish=True, nose=True, grow=.0085, clean=True); hs = lambda z: (J.z - z) / -dn.z
    G = Limb(b, ('LeftLeg',), J, dn, (0, -1, 0), [(q, .0105) for q in (L - .200, L - .150, L - .110, L - .075, L - .040)], (1, 0, 0), half=.022); rl = lambda t: .0075 * abs(math.sin(math.pi * clamp(t) * 2)) ** .8
    plate(it, G, 270, 630, lambda s: hs(Z(b, .272, .272) + .006 * math.sin(math.tau * s)), hs(Z(b, .146, .144)), cols=SP(14), rows=(.12, .25, .38, .5, .62, .75, .88), off=lambda s, t: .004 + .003 * math.sin(math.tau * (s + t)) * soft(t * 4), relief=lambda s, t: rl(t), keep=True, rim='', bevel='tb', edges='tb', th=.007, lip=.04, name='shaft', bind=KN, role='wrap', ramp=SHOE, smooth=66); return it

def head(b):
    it = new(b, 'Hood', 'head'); HD = {'Head': 1}; f = (1., .95)[b.k]; pt = Z(b, 1.736, 1.696); cy = Z(b, .006, -.016); z = lambda m: pt - (1.736 - m) * (1., .985)[b.k]
    r = [(z(1.462), Z(b, .080, .074), Z(b, .078, .064), .084, 2.1), (z(1.480), Z(b, .098, .091), Z(b, .088, .076), .102, 2.1), (z(1.505), Z(b, .126, .119), Z(b, .107, .100), Z(b, .142, .124), 2.1), (z(1.535), .140, .118, Z(b, .156, .146), 2.1), (z(1.57), .136, .122, Z(b, .150, .144), 2.1), (z(1.61), .120, .125, .144, 2.1), (z(1.645), .101, .124, .132, 2.1), (z(1.675), .086, .113, .116, 2.1), (z(1.702), .066, .092, .094, 2.05), (z(1.724), .042, .062, .066, 2.), (pt, .0004, .0006, .0008, 2.)]
    r = [(h, w * f, a * f, c * f, q) for h, w, a, c, q in r]; S = Norm(Hull(r, lambda x, y, h: Vector((x, cy - y, h))), lambda p: Vector((0, cy, min(p.z - .001, z(1.60)))), dh=.004); ap = z(1.675); bo = z(1.462)
    op = curve((bo, 52), (z(1.480), 60), (z(1.505), 66), (z(1.55), 62), (z(1.60), 51), (z(1.64), 36), (z(1.660), 20), (ap, 0)); A0 = lambda h: op(h) if h < ap else 0.; hh = lambda t: mix(pt, bo, t); T = tuple((pt - z(q)) / (pt - bo) for q in (1.724, 1.702, 1.6751, 1.659, 1.64, 1.615, 1.59, 1.565, 1.54, 1.515, 1.490, 1.475))
    sag = lambda s, t: .013 * math.exp(-((hh(t) - z(1.528) - .030 * s) / .013) ** 2) * (1 - soft((s - .45) / .35)) - .006 * math.exp(-((hh(t) - z(1.552) - .030 * s) / .012) ** 2) * (1 - soft((s - .45) / .35))      # the fold that sags at the back of the neck
    plate(it, S, 180, lambda t: A0(hh(t)), pt, lambda s: mix(z(1.478), bo, soft((s - .30) / .5)), cols=(.10, .22, .35, .50, .64, .78, .90), rows=T, off=.004, relief=lambda s, t: sag(s, t) + .004 * math.exp(-((s - .62) / .10) ** 2) * soft((t - .35) / .3), keep=True, rim='', edges='b', th=.006, lip=.012, bind=HD, center=True, role='wrap', ramp=MOSS, smooth=68, name='hood')
    cord(it, [S(0, z(q), .0045) for q in (1.680, 1.702, 1.722)] + [S(180, pt - .001, .004)] + [S(180, z(q), .0045 + sag(0, (pt - z(q)) / (pt - bo))) for q in (1.724, 1.702, 1.675, 1.64, 1.60, 1.56, 1.53, 1.50)], .0034, MOSS, HD, 'hood_seam', n=5, up=lambda p: p - Vector((0, cy, z(1.60))), tone=-.06)      # the seam over the crown, which also closes the tip
    hs = [bo, z(1.470), z(1.482), z(1.505), z(1.53), z(1.56), z(1.595), z(1.625), z(1.648), z(1.664), z(1.6749)]; P = [S(A0(h), h, .003) for h in hs]; P[-1].x = 0; Q = P + [Vector((-p.x, p.y, p.z)) for p in P[-2::-1]]; cord(it, Q, lambda t: .0092 * f * (1 + .12 * math.sin(t * 31)), MOSS, HD, 'hood_rim', n=7, up=lambda p: p - Vector((0, cy, p.z)), tone=.12)
    m = len(Q); hl = curve((bo, 98), (z(1.505), 98), (z(1.55), 92), (z(1.60), 78), (z(1.64), 56), (z(1.663), 34), (ap, 0))
    def skin(a, h): o = Vector((0, Z(b, -.004, -.028), h)); d = Vector((math.sin(rad(a)), -math.cos(rad(a)), .0)); x = b.ray(o, d) or .08; return o + d * (min(x, .1) + .005)
    I = [skin(hl(h), min(h, z(1.655))) for h in hs]; I[-1].x = 0; I = I + [Vector((-p.x, p.y, p.z)) for p in I[-2::-1]]; rows = [Q, [p.lerp(i, .5) + (p - Vector((0, cy, p.z))).normalized() * .006 for p, i in zip(Q, I)], I]; ln = dict(ramp=INK, closed=False, name='lining', smooth=80)
    it.put([p for w in rows for p in w], [[k * m + i, k * m + i + 1, (k + 1) * m + i + 1, (k + 1) * m + i] for k in (0, 1) for i in range(m - 1)], 'wrap', HD, lambda p: Vector((0, cy - .5, p.z)) - p + Vector((-p.x * 2, 0, 0)), False, **ln)
    n = 13; B = [[S(mix(op(h), 360 - op(h), j / n), h, -.004) for j in range(n + 1)] for h in (z(1.500), z(1.53), z(1.57), z(1.62))]; it.put([p for w in B for p in w], [[k * (n + 1) + j, k * (n + 1) + j + 1, (k + 1) * (n + 1) + j + 1, (k + 1) * (n + 1) + j] for k in range(3) for j in range(n)], 'wrap', HD, lambda p: Vector((0, cy, p.z)) - p, False, **ln); return it

A.SETS['homespun'] = dict(torso=torso, hands=hands, legs=legs, feet=feet, head=head)
