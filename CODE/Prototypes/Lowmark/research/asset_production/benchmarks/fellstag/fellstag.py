# Fell stag: a long laced coat cut to stream behind a runner. Reference: benchmarks/references/Ranged/05 Fell stag.png, build brief: benchmarks/briefs/ranged/05_FELL_STAG.md.
# What makes it its own: a split coat below the knee, cape corners and coat tails that all point down and back, lacing down the front and the spine, and one goat horn at the throat.
import armour as A, wear
from wear import Worn, shirt, trousers
from plates import *
from plate import Hull, Limb, under, plate, curve, line, soft, clamp, mix, gore
from hide import Norm, Cape, beneath, tube, fold, cord, strap, shoe, seam
from slab import slat, normal
from drape import cape_bind, cape_sleeve
from fur import buckle, local
HIDE = ('#38190f', '#6a321f', '#914a30', '#bd7a57'); EDGE = ('#7b5638', '#a87e56', '#c9a077', '#e2c49e'); LINE = ('#241009', '#401e13', '#5a2d1e', '#7a4330'); DARK = ('#1a100c', '#30201a', '#483228', '#66493b'); PANTS = ('#19110e', '#2c1f1a', '#403029', '#5b463c')
WOOL = ('#77684f', '#a4937a', '#c8b89c', '#e6dac2'); HORN = ('#6b573d', '#a28c69', '#cfbb95', '#f0e4c8'); BELT = ('#20120b', '#3f2617', '#5d3a26', '#83573a'); SKIRL = ('#3b3a3c', '#66656a', '#8f8d92', '#bfbdc0'); BRASS = ('#4a3416', '#7d5b28', '#a98142', '#d6b06d'); SOLE = ('#1a100a', '#2f1e13', '#4a3020', '#694730'); INK = ('#0d0907', '#170f0c', '#251913', '#34241c')
new = lambda b, n, slot: Worn(b, 'x', 'Fell Stag ' + n, slot, 'steel', 9000, metal=SKIRL); Z = lambda b, m, f: (m, f)[b.k]; rad = math.radians; SP = lambda n: tuple(i / n for i in range(1, n)); U = Vector((0, 0, 1))
CUT = dict(rw=.0062, rise=.0012, bev=.0016, fill=('wrap', dict(ramp=HIDE)), role='wrap', ramp=EDGE, rim_tone=.04)      # hide with a thin pale cut edge

def cape(b):
    if b.k == 0: return Cape([(.086, 1.478), (.142, 1.468), (.203, 1.454), (.254, 1.415), (.302, 1.338), (.388, 1.140)], [(.102, 1.432), (.140, 1.388), (.172, 1.344), (.194, 1.302), (.206, 1.262), (.214, 1.215)], [(.064, 1.494), (.090, 1.454), (.118, 1.396), (.140, 1.325), (.152, 1.255), (.160, 1.175)], .060)
    return Cape([(.074, 1.424), (.118, 1.411), (.169, 1.397), (.212, 1.362), (.256, 1.300), (.338, 1.140)], [(.086, 1.380), (.122, 1.340), (.161, 1.299), (.184, 1.264), (.191, 1.236), (.192, 1.200)], [(.038, 1.440), (.060, 1.404), (.079, 1.349), (.095, 1.293), (.105, 1.242), (.111, 1.185)], .045)
def trunk_hull(b):
    if b.k == 0: r = [(1.00, .147, .124, .122, 2.2), (1.05, .140, .121, .110, 2.2), (1.10, .139, .122, .112, 2.2), (1.16, .151, .127, .133, 2.3), (1.22, .167, .132, .156, 2.4), (1.29, .177, .132, .180, 2.5), (1.35, .178, .113, .182, 2.5), (1.42, .160, .080, .168, 2.4)]
    else: r = [(1.03, .137, .107, .100, 2.2), (1.08, .121, .106, .084, 2.2), (1.12, .118, .108, .081, 2.2), (1.17, .130, .119, .093, 2.3), (1.22, .144, .131, .110, 2.4), (1.265, .149, .129, .124, 2.4), (1.31, .146, .107, .127, 2.4), (1.38, .120, .066, .112, 2.2)]
    return Hull(r)
def calm(b, k=1., far=.035):
    """Weights for the bodice: most of the pull of the arms goes to the chest, so it does not tear at the armhole."""
    def w(p):
        o = dict(b.weights(p)); q = k * (1 - soft((abs(p.x) - b.J['LeftArm'].x + .01) / far)); m = sum(o[n] for n in o if 'Arm' in n or 'Shoulder' in n) * q
        o = {n: x * (1 - q) if 'Arm' in n or 'Shoulder' in n else x for n, x in o.items()}; o['Spine2'] = o.get('Spine2', 0) + m
        t = soft((p.z - Z(b, 1.20, 1.17)) / .08) * soft((p.y - .02) / .05)      # high on the back it moves as the cape does
        if t: o = {n: x * (1 - t) for n, x in o.items()}; o['Spine2'] = o.get('Spine2', 0) + t
        return o
    return w
def lace(it, S, q, zs, a, h, o, bind, r=.0026):
    """Crossed lacing over a gap at angle q (0 front, 180 back): one cross per height, a = half its width in degrees, h = half its height."""
    for z in zs:
        for s in (1, -1): cord(it, [S(q + s * a * u, z + h * u, o + .0035 * (1 - abs(u)) + (.0022 if s > 0 else 0)) for u in (-1, -.45, .45, 1)], r, WOOL, bind, 'lace', n=5, up=lambda p, q=q: (0, 1 if q else -1, 0))

def torso(b):
    it = new(b, 'Laced Coat', 'torso'); f = (1., .9)[b.k]; shirt(it, ramp=DARK, hem=.028, collar=.004); H = trunk_hull(b); hem = Z(b, 1.032, 1.076); C = cape(b); CN = Norm(C); J, e = b.J['LeftArm'], b.E['LeftArm']; cb0 = cape_bind(b, C, arm=.62, back=.62, start=.115); vb = calm(b); W = dict(role='wrap', smooth=62)
    SB = lambda v: (lambda w: {n: x for n, x in {'Spine1': 1 - w, 'Spine2': w}.items() if x > 1e-4})(soft((v.z - hem) / .27))      # the bodice bends with the back only, so its armhole keeps a clean edge; the dark cloth behind takes the pull of the arm
    def cb(p):      # along the spine the cape stays with the chest, so nothing under it can come through when one arm goes forward
        t = (1 - soft((abs(p.x) - .055) / .075)) * soft((p.y - C.cy) / .05); o = {n: x * (1 - t) for n, x in cb0(p).items()}; o['Spine2'] = o.get('Spine2', 0) + t; return {n: x for n, x in o.items() if x > 1e-4}
    tp, ny = b.cut['neck'] + .006, b.J['Neck'].y      # the inner collar stands higher behind, so no skin shows under the hood when the head bows
    for p in it.parts:
        for v in p['v']:
            if abs(v.z - tp) < .002 and v.y > ny - .06: v.z += .050 * soft((v.y - ny + .06) / .10); v.y += .003
    # bodice: narrow upright panels, open by a finger's width in front and behind over a dark strip, laced
    top = lambda a: Z(b, 1.285, 1.240) + .120 * f * abs(math.cos(rad(a))) ** .9
    front_top = top; top = lambda a: front_top(a) - .062 * f * (1 - soft(abs(a) / 24))      # in the middle it ends under the knot
    for q, sg in ((0, 1), (180, -1)):
        top = (lambda a: front_top(a) - .062 * f * (1 - soft(abs(a) / 24))) if not q else (lambda a: front_top(a) - .060 * f * abs(math.cos(rad(a))))      # behind, it ends well under the cape
        g0 = 6.; g1 = 92; ang = lambda s, q=q, sg=sg: q + sg * mix(g0, g1, s)
        plate(it, H, q - 13, q + 13, top(0) - .004, hem, cols=(.25, .5, .75), rows=SP(6), off=.001, rim='', edges='', bind=SB, both=False, ramp=LINE, name='strip', **W)
        plate(it, H, lambda t, q=q, sg=sg: q + sg * (g0 + 1.5 * soft((t - .55) / .45)), lambda t, q=q, sg=sg: q + sg * g1, lambda s: top(ang(s)), hem, cols=(.08, .17, .28, .40, .54, .70, .85), rows=SP(7), off=lambda s, t: .006 + .001 * (1 - s), rim='l', edges='bl', th=.006, lip=.012, bind=SB, name='bodice', smooth=62, **CUT)
        for a0, bow in ((29, 9), (56, 6)):      # raised seams that draw in to the waist
            sa = lambda t, a0=a0, bow=bow: a0 - bow * math.sin(math.pi * clamp(t * .92)); cord(it, [H(q + sg * sa(i / 10), mix(top(a0) - .015, hem + .010, i / 10), .0075) for i in range(11)], .0030, HIDE, SB, 'seam', n=5, both=True, tone=.12)
        z0, z1 = top(0) - (Z(b, .070, .062) if not q else Z(b, .085, .070)), Z(b, 1.075, 1.120); lace(it, H, q, [mix(z0, z1, i / 4) for i in range(5)], 9.5, .0125 * f, .0125, SB)
    # cape in two halves; the left one crosses over the right behind. Its hem falls from the knot to one sharp corner over each arm
    hz = line(*Z(b, ((0, 1.372), (14, 1.360), (46, 1.335), (68, 1.268), (84, 1.168), (100, 1.250), (124, 1.292), (150, 1.303), (180, 1.306), (220, 1.312)), ((0, 1.322), (14, 1.314), (46, 1.294), (68, 1.246), (84, 1.166), (100, 1.232), (124, 1.262), (150, 1.271), (180, 1.274), (220, 1.280))))
    def low(a):
        u, w = 0., 1.12
        for _ in range(24): m = (u + w) / 2; u, w = (m, w) if CN(a, m).z > hz(a) else (u, m)
        return u
    def half(a1, o, name, S, s_):
        an = lambda s: 4 + (a1(1) - 4) * s; c0 = 80 / (a1(1) - 4); T = line(*[(i / 48, low(an(i / 48))) for i in range(49)] + [(c0, low(84))])
        rel = lambda s, t: .014 * f * soft((t - .22) / .3) * (math.exp(-((an(s) - mix(26, 80, t)) / 10) ** 2) + .7 * math.exp(-((an(s) - mix(8, 52, t)) / 8) ** 2) + math.exp(-((an(s) - mix(156, 94, t)) / 12) ** 2) + .8 * math.exp(-((an(s) - mix(176, 126, t)) / 10) ** 2))
        plate(it, S, lambda t: 4 - 6 * (1 - soft((t - .38) / .25)), a1, .03, T, cols=tuple(sorted([c0 * k for k in (.12, .28, .45, .62, .78, .90, .96, 1.)] + [mix(c0, 1, k) for k in (.04, .10, .2, .33, .47, .61, .75, .89)])), rows=(.2, .4, .6, .8), off=lambda s, t: o + .003 * t, relief=rel, keep=True, rim='br', edges='br', th=.007, lip=.02, bind=cb, both=False, name=name, smooth=58, back=('wrap', dict(ramp=LINE)), **CUT)
    M = lambda a, h, o=0.: (lambda p: Vector((-p.x, p.y, p.z)))(CN(a, h, o)); half(lambda t: 186, .005, 'cape_r', M, -1); half(lambda t: mix(158, 216, soft(t)), .022, 'cape_l', CN, 1)
    scarf(it, b, f, CN, cb, vb)
    # slim dark sleeve; over its top a smaller second layer of hide that ends in a point
    d = (e - J).normalized(); L = (e - J).length; cut = .32 * L; wb, sb = cape_sleeve(b, vb, cb, J, d, cut); F = [fold(.42, .006 * f, 200, .05, .05), fold(.58, .008 * f, 30, .05, .05), fold(.72, .007 * f, 220, .05, .04)]
    tube(it, b, [('LeftArm', t) for t in (.32, .42, .52, .62, .72, .82, .92)] + [('LeftForeArm', t) for t in (.0, .08, .18, .32, .50)], 12, lambda i, a, u: (.011, .011, .012, .013, .012, .012, .012, .012, .011, .009, .006, .004)[i] * f + sum(q(a, u) for q in F) * soft(u * 6), 'sleeve', DARK, cap=Z(b, .064, .062), start=.5, bind=sb)
    A_ = Limb(b, ('LeftArm',), J, d, (1, -.2, .3), ((.05, .015), (.10, .017), (.16, .018), (L - .03, .018))); pt = line((0, .10), (.30, .30), (.5, 1), (.70, .30), (1, .10))
    plate(it, A_, -180, 180, .07 * f, lambda s: .150 * f + .062 * f * pt(s), cols=(.1, .2, .3, .4, .5, .6, .7, .8, .9), rows=(.35, .7), off=lambda s, t: .003 + .006 * t, rim='b', edges='b', th=.006, lip=.03, bind=sb, name='over_sleeve', smooth=62, **CUT)
    for p in it.parts:
        if p['name'] == 'shirt': p['bind'] = wb; keep = [i for i, q in enumerate(p['f']) if not all((Vector((abs(p['v'][x].x), p['v'][x].y, p['v'][x].z)) - J).dot(d) > cut - .008 and abs(p['v'][x].x) > J.x - .05 for x in q)]; p['tone'] = [p['tone'][i] for i in keep]; p['f'] = [p['f'][i] for i in keep]
    join = seam(it, 'sleeve', 'shirt', J, d, cut, 12, wb); it.clear(A.covers(b, 'torso'), only=('shirt', 'sleeve')); under(it, 'shirt', H, hem - .09, Z(b, 1.285, 1.245), lambda a, z: hem + .03 < z < Z(b, 1.23, 1.19), share=.79, wide=1.5, reach=J.x + .008)
    for p in it.parts:          # the shoulder sits lower under the cape
        if p['name'] in ('shirt', 'sleeve'):
            for v in p['v']: q = Vector((abs(v.x), v.y, v.z)) - J; h = q.dot(d); r = q - d * h; v -= Vector((math.copysign(r.x, v.x * r.x), r.y, r.z)).normalized() * .012 * soft((abs(v.x) - J.x + .07) / .035) * (1 - soft((h - cut) / .055)) * soft((r.z + .02) / .025)
    gore(it, b, H, vb, DARK, Z(b, 1.225, 1.190), off=-.020, wide=1.12, much=.7, covered=lambda a, z: hem + .01 < z < Z(b, 1.268, 1.224) + .100 * f * abs(math.cos(rad(a))) ** .9)
    N = lambda *n: [p for p in it.parts if p['name'] in n]; cp = N('cape_l', 'cape_r'); beneath(N('gore'), cp, gap=.050, edge=.012, deep=.060); beneath(N('shirt'), cp, gap=.042, edge=.012, deep=.050); beneath(N('bodice', 'strip', 'seam'), cp, gap=.034, edge=.010, deep=.045); join(); return it

def scarf(it, b, f, CN, cb, vb):
    if b.k == 0: r = [(1.42, .108, .086, .128, 2.1), (1.47, .090, .078, .118, 2.1), (1.525, .078, .072, .102, 2.1)]
    else: r = [(1.36, .092, .076, .096, 2.1), (1.41, .077, .072, .086, 2.1), (1.462, .067, .070, .075, 2.1)]
    t = Z(b, 1.506, 1.442); plate(it, Hull(r), 0, 180, curve((0, t - .040 * f), (.14, t - .030 * f), (.34, t - .010), (.6, t), (1, t + (.004, .030)[b.k])), t - .10 * f, cols=SP(10), rows=(.12, .3, .5, .75), off=.002, relief=lambda s, u: .010 * f * math.sin(math.pi * clamp(u * 1.1)) ** .7, keep=True, rim='', bevel='t', edges='t', th=.007, lip=.03, bind='skin', center=True, ramp=WOOL, name='collar_inner', role='wrap', smooth=62)
    # cream wool scarf: two soft folds that run down into the knot
    g_ = lambda a: min(a, 360 - a); CH = {'Spine2': 1}
    for m0, w, o, bump in ((.05, .20, .016, .017), (-.10, .20, .022, .016)):
        m = lambda a, m0=m0: m0 + (.30 - m0) * math.exp(-(g_(a) / 30) ** 2) - .03 * soft((g_(a) - 110) / 60); wd = lambda a, w=w: w * (1 - .55 * math.exp(-(g_(a) / 26) ** 2)); a_ = lambda s: 3 + 354 * s
        plate(it, CN, 3, 357, lambda s: m(a_(s)), lambda s: m(a_(s)) + wd(a_(s)), cols=SP(24), rows=(.16, .38, .62, .84), off=o, relief=lambda s, u, bump=bump: bump * f * math.sin(math.pi * clamp(u)) ** .7, keep=True, rim='', bevel='b', edges='tbl', th=.007, lip=.014, bind=cb, both=False, role='wrap', ramp=WOOL, name='scarf', smooth=72)
    # the tie: a band of hide round both ends, and one curved goat horn that hangs from it
    c = CN(0, .37, .030); c.x = 0; n = (CN(0, .37, .05) - CN(0, .37, 0)); n.x = 0; n.normalize(); X = Vector((1, 0, 0)); y = n.cross(X); R = .0135 * f
    cord(it, [c + X * x * R * 2.2 + n * (.004 - .004 * abs(x)) for x in (-1, -.8, -.4, 0, .4, .8, 1)], lambda u: R * 1.25 * curve((0, .75), (.2, 1), (.8, 1), (1, .75))(u), WOOL, CH, 'knot', n=9)
    cord(it, [c + (y * math.cos(q) * 1.45 + n * math.sin(q) * 1.35) * R + X * R * .25 * math.sin(q) for q in [math.tau * i / 12 for i in range(12)]], R * .62, HIDE, CH, 'knot', n=6, loop=True, flat=.7)
    P = [c + n * (.016 + .014 * math.sin(math.pi * u) - .008 * u) * f - U * (.006 + .118 * u) * f + X * f * (.028 * math.sin(math.pi * u * .9) - .034 * u * u) for u in [i / 9 for i in range(10)]]; cord(it, P, lambda u: .0170 * f * curve((0, .85), (.12, 1), (.45, .78), (.8, .40), (1, .08))(u), HORN, CH, 'horn', n=9, role='metal', tone=.04)

def hands(b):
    it = new(b, 'Long Bracers', 'hands'); glove(it, b, DARK); J, e = b.J['LeftForeArm'], b.E['LeftForeArm']; d = (e - J).normalized(); L = (e - J).length; B = {'LeftForeArm': 1}; f = (1., .9)[b.k]; k = dict(bind=B, role='wrap', smooth=62)
    V = Limb(b, ('LeftForeArm',), J, d, (1, 0, .3), ((.022, .014), (.06, .0125), (.10, .011), (.15, .009), (L - .02, .008)))
    plate(it, V, 0, 360, .026, L - .008, cols=SP(12), rows=(.35, .7), off=0., rim='', bevel='tb', edges='tb', lip=.02, th=.005, ramp=BELT, name='bracer', **k)
    # the long Skirl plate: a keel down the middle, a point past the elbow, slim at the wrist
    hw = line((0, 3), (.26, 46), (.36, 50), (1, 34)); zt = -.050 * f
    plate(it, V, lambda t: -hw(t), hw, zt, lambda s: L - .012 + .012 * f * (1 - abs(2 * s - 1)), cols=(.25, .5, .75), rows=(.10, .26, .36, .55, .78), off=lambda s, t: .0095 + .004 * (1 - soft(t / .25)), relief=lambda s, t: .0085 * (1 - abs(2 * s - 1)) * soft(t / .3), keep=True, rim='tblr', edges='tblr', th=.007, rw=.0055, rise=.0018, lip=.012, bind=B, role='metal', ramp=SKIRL, name='arm_plate', smooth=26)
    for h in (.098 * f, L - .062 * f): slat(it, [V(a, h, .0055) for a in range(38, 323, 19)], [normal(V, a, h) for a in range(38, 323, 19)], .0095 * f, .0045, B, 'strap', role='wrap', ramp=HIDE, smooth=62); buckle(it, V, 68, h, B, BRASS, .0125 * f, .0105 * f, .0125, r=.0025)
    V.tuck(it, 'glove', .0, L - .004, .006); it.clear(A.covers(b, 'hands'), .002, only=('glove',)); return it

def coat_hull(b):
    if b.k == 0: r = [(.30, .290, .190, .285, 2.2), (.45, .270, .182, .262, 2.2), (.62, .246, .172, .232, 2.2), (.78, .218, .156, .203, 2.2), (.90, .184, .139, .170, 2.2), (.97, .160, .129, .144, 2.2), (1.02, .148, .126, .124, 2.2), (1.06, .144, .125, .114, 2.2)]
    else: r = [(.31, .285, .180, .270, 2.2), (.46, .266, .172, .248, 2.2), (.64, .244, .160, .220, 2.2), (.80, .220, .146, .196, 2.2), (.92, .188, .126, .165, 2.2), (1.01, .150, .110, .122, 2.2), (1.06, .127, .109, .095, 2.2), (1.10, .121, .109, .086, 2.2)]
    return Hull(r)
def coat_bind(b, bb, split, knee=.80):
    """One field for the whole coat: hips at the belt, thighs below. Down to the split both legs share the middle; below it each tail goes with its own leg, and from the knee on with the lower leg."""
    zt, zb, kz = bb - .005, b.J['LeftUpLeg'].z - .12, b.J['LeftLeg'].z
    def w(p):
        a = .97 * soft((zt - p.z) / (zt - zb)); s = mix(clamp(.5 + p.x / .22), 1. if p.x > 0 else 0., soft((split + .02 - p.z) / .20)); g = knee * soft((kz + .13 - p.z) / .34) * soft((p.y + .10) / .10)
        return {k: v for k, v in {'Hips': 1 - a, 'LeftUpLeg': a * s * (1 - g), 'LeftLeg': a * s * g, 'RightUpLeg': a * (1 - s) * (1 - g), 'RightLeg': a * (1 - s) * g}.items() if v > 1e-4}
    return w

def legs(b):
    it = new(b, 'Split Coat', 'legs'); trousers(it, low=-.002, ramp=PANTS); H = coat_hull(b); f = (1., .97)[b.k]; HP = {'Hips': 1}; belt, bb = Z(b, 1.044, 1.092), Z(b, 1.002, 1.052); split = Z(b, .85, .89); SW = coat_bind(b, bb, split); back = ('wrap', dict(ramp=LINE)); C_ = dict(bind=SW, th=.007, lip=.016, inside=2, paired=True, back=back, smooth=62, **CUT)
    # two narrow laced strips in front
    plate(it, H, lambda t: 2.5 + 1.5 * t, lambda t: 18 + 1 * t, bb + .012, lambda s: Z(b, .750, .770) + .012 * abs(2 * s - 1), cols=(.33, .67), rows=SP(6), off=lambda s, t: .000 + .003 * t, rim='blr', edges='blr', name='front_strip', **C_)
    lace(it, H, 0, [mix(bb - .030, split - .01, i / 2) for i in range(3)], 7., .013, .0070, SW)
    # the coat: its front edge opens and sweeps back, the lower edge falls to a corner at the side and on to a long tip beside the split
    a0, a1 = lambda t: 13 + 12 * t ** 1.2, lambda t: 180 - Z(b, .3, .3) - 9 * soft((t - Z(b, .22, .22)) / .5); an = lambda s: mix(a0(1), a1(1), s)
    lo = line(*Z(b, ((25, .712), (56, .650), (82, .555), (103, .425), (118, .505), (146, .425), (168, .333), (180, .333)), ((25, .732), (56, .670), (82, .575), (103, .440), (118, .520), (146, .437), (168, .343), (180, .343)))); sc = (103 - a0(1)) / (a1(1) - a0(1)); drape = lambda s, t: .010 * f * t * (math.exp(-((an(s) - 66) / 12) ** 2) + math.exp(-((an(s) - 128) / 12) ** 2)) - .004 * t
    plate(it, H, a0, a1, bb + .008, lambda s: lo(an(s)), cols=tuple(sorted([sc * k for k in (.14, .32, .5, .68, .85, .94, 1.)] + [mix(sc, 1, k) for k in (.07, .18, .36, .54, .72, .88)])), rows=(.08, .17, .27, .38, .49, .60, .71, .81, .91), off=lambda s, t: .008 + .004 * t, relief=drape, keep=True, rim='blr', edges='blr', name='coat', **C_)
    lace(it, H, 180, [mix(bb - .030, split + .010, i / 3) for i in range(4)], 6., .012, .0160, SW)
    # a small flap over each hip, its corner drawn down and back
    fl = line((0, Z(b, .955, 1.000)), (.30, Z(b, .915, .957)), (.62, Z(b, .868, .908)), (1, Z(b, .945, .988))); plate(it, H, 38, 146, bb + .006, fl, cols=(.12, .3, .46, .62, .74, .87), rows=(.35, .7), off=lambda s, t: .017 + .007 * t, rim='blr', edges='blr', name='flap', **C_)
    zc = (belt + bb) / 2; plate(it, H, 0, 180, belt, bb, cols=SP(9), rows=(.5,), off=.021, rim='', bevel='tb', edges='tb', lip=.012, th=.008, bind=HP, center=True, role='wrap', ramp=BELT, name='belt', smooth=62); buckle(it, H, 0, zc, HP, BRASS, .027, .031, .0320, r=.0052, dn=-1, both=False)
    # close trousers with soft folds above the boot
    F = [fold(.52, .008, 60, .08, .05), fold(.68, .012, 100, .060, .05), fold(.83, .016, 60, .055, -.05)]; st = [('LeftUpLeg', t) for t in (.42, .52, .62, .71, .79, .87, .94)] + [('LeftLeg', t) for t in (.0, .055, .11, .165, .23)]
    tube(it, b, st, 16, lambda i, a, u: .011 + .010 * math.sin(math.pi * clamp(u * .95)) ** 1.3 + sum(q(a, u) for q in F) - .012 * soft((u - .84) / .16), 'leg', PANTS, ref=(-1, 0, 0), cap=.13, minx=.004)
    kz = b.J['LeftLeg'].z; Limb(b, ('LeftLeg',), b.J['LeftLeg'], (b.J['LeftFoot'] - b.J['LeftLeg']).normalized(), (0, -1, 0), ((.03, .010), (.12, .009), (.30, .008)), (1, 0, 0), half=.022).tuck(it, 'trousers', .13, .60, .012)
    for p in it.parts:
        if p['name'] == 'trousers': keep = [i for i, q in enumerate(p['f']) if not all(kz - .06 < p['v'][x].z < kz + .20 for x in q)]; p['tone'] = [p['tone'][i] for i in keep]; p['f'] = [p['f'][i] for i in keep]
    it.clear(A.covers(b, 'legs'), only=('trousers', 'leg')); under(it, 'trousers', H, Z(b, .76, .79), 1.2, lambda a, z: False, share=.86, wide=1.5)
    def tb(v):          # near the belt the trousers move with the coat
        t = soft((v.z - Z(b, .80, .84)) / .10); o = {n: x * (1 - t) for n, x in b.weights(v).items()}
        for n, x in SW(v).items(): o[n] = o.get(n, 0) + x * t
        return o
    for p in it.parts:
        if p['name'] in ('trousers', 'leg'): p['bind'] = tb
    return it

def feet(b):
    it = new(b, 'Runner Boots', 'feet'); J, ank = b.J['LeftLeg'], b.J['LeftFoot']; dn = (ank - J).normalized(); L = (ank - J).length; KN = {'LeftLeg': 1}; f = (1., .94)[b.k]; F, N, hz, arch = shoe(it, b, BELT, SOLE, Z(b, .175, .173), finish=True, nose=True, grow=.0070, clean=True); hs = lambda z: (J.z - z) / -dn.z
    G = Limb(b, ('LeftLeg',), J, dn, (0, -1, 0), ((.03, .0125), (.07, .0125), (.12, .0125), (.18, .0125), (.24, .0120), (.30, .0110), (L - .075, .0110)), (1, 0, 0), half=.022); k = dict(bind=KN, role='wrap', smooth=62)
    plate(it, G, 180, 540, lambda s: hs(Z(b, .455, .465)) + .014 * abs(math.sin(math.pi * s)), hs(Z(b, .142, .140)), cols=SP(16), rows=(.15, .3, .45, .6, .75, .9), off=lambda s, t: .002 + .010 * soft((.12 - t) / .12) + .005 * soft((t - .85) / .15), rim='', bevel='tb', edges='tb', th=.007, lip=.03, name='shaft', ramp=BELT, **k)
    cord(it, [G(180, hs(z), .0045) for z in [mix(Z(b, .444, .454), .155, i / 6) for i in range(7)]], .0032, BELT, KN, 'seam', n=5, both=True, tone=.12)
    # one long tapering Skirl plate with a keel
    zt, zl = Z(b, .430, .440), Z(b, .220, .230); W = line((0, 40), (.10, 54), (.22, 56), (.62, 32), (1, 17)); plate(it, G, lambda t: -W(t), W, lambda s: hs(zt) + .020 * f * abs(2 * s - 1), lambda s: hs(zl) - .012 * f * abs(2 * s - 1), cols=(.25, .5, .75), rows=(.10, .22, .42, .62, .82), off=.0085, relief=lambda s, t: .0110 * (1 - abs(2 * s - 1)) * (1 - .4 * t), keep=True, rim='tblr', edges='tblr', th=.008, rw=.0060, rise=.0018, lip=.014, bind=KN, role='metal', ramp=SKIRL, name='shin_plate', smooth=26)
    slt = lambda z, x0, x1, w, o: slat(it, [G(mix(x0, x1, i / 14), hs(z), o) for i in range(15)], [normal(G, mix(x0, x1, i / 14), hs(z)) for i in range(15)], w, .0048, KN, 'strap', role='wrap', ramp=HIDE, smooth=62)
    z1 = Z(b, .398, .408); slt(z1, 46, 314, .0125 * f, .0055); buckle(it, G, 82, hs(z1), KN, BRASS, .0150 * f, .0120 * f, .0125, r=.0028); z2 = Z(b, .196, .200); strap(it, G, 180, 540, lambda s: hs(z2), .0230 * f, HIDE, KN, n=16, loop=True, lift=.003, th=.005); buckle(it, G, 84, hs(z2), KN, BRASS, .0140 * f, .0115 * f, .0185, r=.0028)
    return it

def head(b):
    it = new(b, 'Hood', 'head'); HD = {'Head': 1}; f = (1., .98)[b.k]; pt = Z(b, 1.752, 1.696); cy = Z(b, .006, -.016); z = lambda m: pt - (1.752 - m) * (1., .985)[b.k]
    # straight sides from the crown to a wide lower edge, the brow drawn forward to a point
    r = [(z(1.455), Z(b, .118, .110), Z(b, .094, .080), Z(b, .118, .106), 2.1), (z(1.480), Z(b, .131, .125), Z(b, .108, .097), Z(b, .134, .120), 1.95), (z(1.510), Z(b, .136, .131), .120, Z(b, .146, .133), 1.85), (z(1.55), .132, .134, .150, 1.8), (z(1.60), .119, .148, .145, 1.8), (z(1.64), Z(b, .101, .106), .160, .130, 1.75), (z(1.675), Z(b, .079, .087), .164, .110, 1.7), (z(1.704), Z(b, .056, .063), .124, .084, 1.7), (z(1.728), .031, .068, .052, 1.75), (pt, .003, .006, .008, 1.9)]
    r = [(h, w * f, a * f, c * f, q) for h, w, a, c, q in r]; S = Norm(Hull(r, lambda x, y, h: Vector((x, cy - y, h))), lambda p: Vector((0, cy, min(p.z - .001, z(1.60)))), dh=.004); ap = z(1.680); bo = z(1.455)
    op = curve((bo, 60), (z(1.480), 66), (z(1.510), 68), (z(1.55), 62), (z(1.60), 48), (z(1.64), 31), (z(1.662), 17), (ap, 0)); A0 = lambda h: op(h) if h < ap else 0.; hh = lambda t: mix(pt, bo, t); T = tuple((pt - z(q)) / (pt - bo) for q in (1.720, 1.702, 1.6801, 1.664, 1.64, 1.61, 1.58, 1.545, 1.510, 1.480))
    plate(it, S, 180, lambda t: A0(hh(t)), pt, lambda s: mix(z(1.450), bo, soft((s - .30) / .5)), cols=(.12, .25, .38, .52, .66, .80, .91), rows=T, off=.004, relief=lambda s, t: .005 * math.exp(-(s / .07) ** 1.3) * soft(t / .15), keep=True, rim='', edges='b', th=.008, lip=.012, bind=HD, center=True, role='wrap', ramp=HIDE, smooth=60, name='hood')
    cord(it, [Vector((0, cy, pt + q)) for q in (-.014, -.006, .002, .006)], lambda t: .0125 * curve((0, 1), (.4, .85), (.75, .55), (1, .15))(t), HIDE, HD, 'hood_seam', n=7, up=lambda p: (0, 1, 0))
    cord(it, [S(180, h, .004) for h in (z(1.722), z(1.702), z(1.675), z(1.64), z(1.60), z(1.55), z(1.51), z(1.474))], .0034, HIDE, HD, 'hood_seam', n=5, up=lambda p: p - Vector((0, cy, z(1.60))), tone=.12)
    cord(it, [S(a, mix(z(1.450), bo, soft(((180 - a) / 120 - .30) / .5)) + .003, .005) for a in [60 + 240 * i / 24 for i in range(25)]], .0042, EDGE, HD, 'hood_edge', n=5, up=lambda p: p - Vector((0, cy, p.z)))
    hs = [bo, z(1.466), z(1.482), z(1.510), z(1.535), z(1.565), z(1.60), z(1.63), z(1.652), z(1.668), z(1.6799)]; P = [S(A0(h), h, .003) for h in hs]; P[-1].x = 0; Q = P + [Vector((-p.x, p.y, p.z)) for p in P[-2::-1]]; cord(it, Q, .0060 * f, EDGE, HD, 'hood_rim', n=7, up=lambda p: p - Vector((0, cy, p.z)))
    m = len(Q); hl = curve((bo, 98), (z(1.505), 98), (z(1.55), 92), (z(1.60), 78), (z(1.64), 56), (z(1.663), 34), (ap, 0))      # dark lining back to the hairline, and behind the jaw
    def skin(a, h): o = Vector((0, Z(b, -.004, -.028), h)); d = Vector((math.sin(rad(a)), -math.cos(rad(a)), .0)); x = b.ray(o, d) or .08; return o + d * (min(x, .1) + .005)
    I = [skin(hl(h), min(h, z(1.655))) for h in hs]; I[-1].x = 0; I = I + [Vector((-p.x, p.y, p.z)) for p in I[-2::-1]]; rows = [Q, [p.lerp(i, .5) + (p - Vector((0, cy, p.z))).normalized() * .006 for p, i in zip(Q, I)], I]; ln = dict(ramp=INK, closed=False, name='lining', smooth=80)
    it.put([p for w in rows for p in w], [[k * m + i, k * m + i + 1, (k + 1) * m + i + 1, (k + 1) * m + i] for k in (0, 1) for i in range(m - 1)], 'wrap', HD, lambda p: Vector((0, cy - .5, p.z)) - p + Vector((-p.x * 2, 0, 0)), False, **ln)
    n = 13; B = [[S(mix(op(h), 360 - op(h), j / n), h, -.004) for j in range(n + 1)] for h in (z(1.480), z(1.53), z(1.57), z(1.62))]; it.put([p for w in B for p in w], [[k * (n + 1) + j, k * (n + 1) + j + 1, (k + 1) * (n + 1) + j + 1, (k + 1) * (n + 1) + j] for k in range(3) for j in range(n)], 'wrap', HD, lambda p: Vector((0, cy, p.z)) - p, False, **ln); return it

A.SETS['fellstag'] = dict(torso=torso, hands=hands, legs=legs, feet=feet, head=head)
