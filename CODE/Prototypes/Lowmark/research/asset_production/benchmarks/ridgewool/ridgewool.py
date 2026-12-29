# Ridge wool: a great felt bell with one warm stripe. Reference: benchmarks/references/Mage/02 Ridge wool.png, build brief: benchmarks/briefs/mage/02_RIDGE_WOOL.md.
# What makes it its own: body and sleeves both widen to heavy hems, every edge is one thick round roll of felt, there are only a few broad folds, and one rust stripe and one horn pin are the whole decoration.
import armour as A, wear
from wear import Worn, shirt, trousers
from plates import *
from plate import Hull, Limb, under, plate, curve, line, soft, clamp, mix, gore
from hide import Norm, Cape, beneath, tube, fold, cord, strip, shoe, seam
from slab import slat, slim
from drape import raised, cape_sleeve, cape_bind, ride
from robe import Robe, robe_bind, layer, behind
FELT = ('#372e25', '#5c4f42', '#7d6e5d', '#a0907b'); CAPE = ('#2c241e', '#4a3e35', '#66584c', '#84746a'); EDGE = ('#3d342a', '#67594b', '#8a7b68', '#ad9d88'); UNDER = ('#221b16', '#3a3029', '#524539', '#6c5d50'); RUST = ('#3f1e10', '#653420', '#874b30', '#a96a4a'); EMBER = ('#4f2b18', '#7b472c', '#9e6440', '#bf855e')
BELT = ('#26150d', '#46291a', '#66402a', '#8a5c40'); WRAP = ('#22150e', '#3d281b', '#583d2b', '#785840'); HORN = ('#5d4a30', '#97805a', '#c9b48c', '#efe2c2'); SHOE = ('#24150d', '#432a1b', '#61402a', '#875d3f'); SOLE = ('#1a100a', '#2f1e13', '#4a3020', '#694730'); LINEN = ('#2a2019', '#463930', '#625248', '#7f6d62'); INK = ('#0f0b08', '#19130f', '#251d17', '#352b23')
new = lambda b, n, slot: Worn(b, 'x', 'Ridge Wool ' + n, slot, 'steel', 9000, metal=HORN, wrap=FELT); Z = lambda b, m, f: (m, f)[b.k]; rad = math.radians; SP = lambda n: tuple(i / n for i in range(1, n)); fa = lambda a: abs((a + 180) % 360 - 180)

def cape(b):
    if b.k == 0: return Cape([(.088, 1.478), (.146, 1.468), (.208, 1.454), (.258, 1.416), (.290, 1.345), (.308, 1.250)], [(.104, 1.430), (.142, 1.385), (.176, 1.340), (.200, 1.300), (.210, 1.262), (.212, 1.222)], [(.066, 1.492), (.092, 1.452), (.120, 1.392), (.143, 1.320), (.152, 1.262), (.154, 1.205)], .060)
    return Cape([(.076, 1.424), (.121, 1.411), (.173, 1.397), (.215, 1.363), (.245, 1.306), (.262, 1.238)], [(.088, 1.378), (.124, 1.338), (.164, 1.296), (.187, 1.262), (.194, 1.236), (.194, 1.208)], [(.040, 1.438), (.062, 1.402), (.081, 1.346), (.097, 1.290), (.105, 1.245), (.107, 1.205)], .045)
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
    it = new(b, 'Bell Coat', 'torso'); f = (1., .9)[b.k]; shirt(it, ramp=FELT, hem=.028, collar=.004); H = trunk_hull(b); hem = Z(b, 1.034, 1.080); C = cape(b); CN = Norm(C); J, e = b.J['LeftArm'], b.E['LeftArm']; vb = calm(b); cb = cape_bind(b, C, arm=.42, back=.62, start=.115); SPN = {'Spine2': 1}
    # the body: thick felt, a little bloused over the belt, closed left of the middle with a rolled edge
    top = lambda a: Z(b, 1.285, 1.240) + .115 * f * abs(math.cos(rad(a))) ** .9; bl = lambda t: (.013 * soft((t - .55) / .25) - .030 * soft((t - .86) / .14)) * f; R = (.14, .28, .42, .55, .66, .76, .85, .93)
    plate(it, H, 0, 180, lambda s: top(180 * s), hem, cols=SP(12), rows=R, off=lambda s, t: .006 + bl(t), rim='', edges='', center=True, ramp=FELT, name='coat', role='wrap', smooth=70, bind=vb)
    cord(it, [H(20 - 4 * t, mix(Z(b, 1.36, 1.31), hem, t), .012 + bl(t)) for t in [i / 11 for i in range(12)]], .0185 * f, EDGE, vb, 'edge', n=8, flat=.45, up=lambda p: Vector((p.x, p.y, 0)))
    # one round cape with rounded front corners; its edge is a single roll
    c0, c1 = 13, 371; lo = lambda s: 1 - .34 * (1 - soft(min(s, 1 - s) / .075)) ** 1.6; cs = (.012, .03, .055, .085, .12, .17, .22, .28, .34, .40, .46, .52, .58, .64, .70, .76, .82, .87, .905, .935, .96, .98, .992); of = lambda s, t: .010 + .004 * t + .012 * soft((s - .93) / .05) * (1 - soft((t - .7) / .3))
    plate(it, CN, c0, c1, .06, lo, cols=cs, rows=(.2, .4, .6, .8), off=of, rim='', edges='', both=False, bind=cb, role='wrap', ramp=CAPE, name='cape', smooth=70)
    P = [CN(c0, h, of(0, h)) for h in (.30, .40, .50, .58)] + [CN(mix(c0, c1, s), lo(s), of(s, 1)) for s in (0., *cs, 1.)] + [CN(c1, h, of(1, h)) for h in (.58, .50, .40, .30)]
    cord(it, P, .0225 * f, EDGE, cb, 'cape_edge', n=8, flat=.52, up=lambda p: p - Vector((0, C.cy, Z(b, 1.20, 1.17))))
    # a soft standing collar roll and a second one below it
    if b.k == 0: r = [(1.42, .108, .086, .128, 2.1), (1.47, .097, .082, .126, 2.1), (1.525, .088, .080, .112, 2.1)]
    else: r = [(1.36, .092, .076, .096, 2.1), (1.41, .083, .076, .092, 2.1), (1.462, .076, .080, .084, 2.1)]
    t0 = Z(b, 1.506, 1.442); plate(it, Hull(r), 0, 180, curve((0, t0 - .078 * f), (.14, t0 - .050 * f), (.34, t0 - .010), (.6, t0), (1, t0 + (.004, .030)[b.k])), t0 - .10 * f, cols=SP(8), rows=(.4,), off=lambda s, t: .004 + .004 * (1 - t), rim='', bevel='t', edges='t', th=.007, lip=.05, bind='skin', center=True, role='wrap', ramp=CAPE, name='collar', smooth=66)
    KA = 17; g_ = lambda a: min(abs(a - KA), abs(a - KA - 360)); aa = lambda s: KA + 3 + 354 * s
    for m0, wd, o, h_ in ((.13, .25, .015, .021), (-.05, .24, .012, .023)):      # two thick folds of felt, close to the neck, that meet under the pin
        m = lambda a, m0=m0: m0 - .02 + (.33 - m0) * math.exp(-(g_(a) / 27) ** 2) + .05 * math.exp(-((a - 340) / 30) ** 2); w = lambda a, wd=wd: wd * (1 - .45 * math.exp(-(g_(a) / 22) ** 2))
        plate(it, CN, KA + 3, KA + 357, lambda s: m(aa(s)), lambda s: m(aa(s)) + w(aa(s)), cols=SP(26), rows=(.10, .26, .48, .70, .88), off=o, relief=lambda s, u, h_=h_: h_ * f * math.sin(math.pi * clamp(u)) ** .62, keep=True, rim='', bevel='b', edges='bl', th=.007, lip=.014, bind=cb, both=False, role='wrap', ramp=FELT, name='collar_roll', smooth=74)
    # the horn pin, slanting through the overlap, bound in leather
    q = lambda x, z, o: (lambda p: Vector((x, p.y - o, z)))(CN(math.degrees(math.atan2(x, .2)), .42, 0)); z0 = Z(b, 1.345, 1.293); T = [q(x * f, z0 + z * f, o * f) for x, z, o in ((.112, .050, .040), (.102, .056, .048), (.078, .046, .053), (.052, .022, .053), (.026, -.010, .048), (.002, -.048, .040), (-.014, -.086, .028))]
    cord(it, T, lambda t: curve((0, .006), (.08, .0160), (.3, .0170), (.6, .0130), (.85, .0058), (1, .0015))(t) * f, HORN, cb(T[2]), 'pin', n=9, role='metal'); d_ = (T[3] - T[2]).normalized(); cord(it, [T[2].lerp(T[3], k) for k in (.05, .25, .5, .75, .95)], .0208 * f, BELT, cb(T[2]), 'pin_wrap', n=9)
    # bell sleeves: one tube from the shoulder to below the wrist, widening all the way and hanging lower underneath
    d = (e - J).normalized(); L = (e - J).length; cut = .32 * L; n = 14
    def ab(p):          # the wide sleeve hangs from its own arm only, never from the hip beside it
        s = 'Left' if p.x > 0 else 'Right'; u = soft(((Vector((abs(p.x), p.y, p.z)) - J).dot(d) - L + .07) / .14); return {s + 'Arm': 1 - u, s + 'ForeArm': u}
    wb, sb = cape_sleeve(b, vb, cb, J, d, cut, ab); wb, sb = raised(b, J, d, L, wb), raised(b, J, d, L, sb)
    st = [('LeftArm', t) for t in (.32, .42, .53, .65, .77, .89)] + [('LeftForeArm', t) for t in (.0, .11, .22, .33, .44, .55, .64)]; gr = (.002, .002, .004, .010, .020, .035, .040, .046, .052, .058, .064, .070, .074)
    tube(it, b, st, n, lambda i, a, u: (gr[i] + .050 * (.5 + .5 * math.cos(rad(a))) ** 1.4 * soft((u - .40) / .60) + .005 * math.sin(rad(a * 2 + 40)) * soft(u * 2)) * f, 'sleeve', FELT, cap=Z(b, .062, .060), start=.5, smooth=74, bind=sb)
    G = it.parts[-2]['v']; G = G if G[-1].x > 0 else it.parts[-1]['v']; last = [G[(len(st) - 1) * n + j].copy() for j in range(n)]; cord(it, last, .0245 * f, EDGE, sb, 'sleeve_edge', n=8, flat=.50, up=lambda p, c=sum(last, Vector()) / n: p - c - d * (p - c).dot(d), loop=True, both=True)
    rows = []
    for i in range(len(st) - 1, 5, -1): g = [G[i * n + j] for j in range(n)]; c = sum(g, Vector()) / n; rows.append([p.lerp(c, .09 + .03 * (len(st) - 1 - i)) for p in g])
    cc = [sum(g, Vector()) / n for g in rows]; k = len(rows); I = lambda r, j: r * n + j % n; it.put([p for g in rows for p in g], [[I(r, j), I(r, j + 1), I(r + 1, j + 1), I(r + 1, j)] for r in range(k - 1) for j in range(n)], 'wrap', sb, lambda p: min(cc, key=lambda c: (c - p).length) - p, True, ramp=UNDER, closed=False, name='sleeve_lining', smooth=80)
    tube(it, b, [('LeftArm', t) for t in (.80, .90)] + [('LeftForeArm', t) for t in (.0, .08, .16, .24, .34)], 12, lambda i, a, u: .0055 - .003 * (i == 6), 'undersleeve', LINEN, cap=Z(b, .062, .060))
    for p in it.parts:
        if p['name'] == 'shirt': p['bind'] = wb; keep = [i for i, q in enumerate(p['f']) if not all((Vector((abs(p['v'][x].x), p['v'][x].y, p['v'][x].z)) - J).dot(d) > cut - .008 and abs(p['v'][x].x) > J.x - .05 for x in q)]; p['tone'] = [p['tone'][i] for i in keep]; p['f'] = [p['f'][i] for i in keep]
    join = seam(it, 'sleeve', 'shirt', J, d, cut, n, wb); it.clear(A.covers(b, 'torso'), only=('shirt', 'undersleeve')); under(it, 'shirt', H, hem - .09, Z(b, 1.285, 1.245), lambda a, z: hem + .03 < z < Z(b, 1.23, 1.19), share=.84, wide=1.5, reach=J.x + .008)
    for p in it.parts:          # the shoulder sits lower under the cape
        if p['name'] in ('shirt', 'sleeve'):
            for v in p['v']: q = Vector((abs(v.x), v.y, v.z)) - J; h = q.dot(d); r = q - d * h; v -= Vector((math.copysign(r.x, v.x * r.x), r.y, r.z)).normalized() * .012 * soft((abs(v.x) - J.x + .07) / .035) * (1 - soft((h - cut) / .055)) * soft((r.z + .02) / .025)
    gore(it, b, H, vb, FELT, Z(b, 1.225, 1.190), off=-.014, wide=1.12, much=0.7, covered=lambda a, z: hem + .01 < z < Z(b, 1.265, 1.222) + .115 * f * abs(math.cos(rad(a))) ** .9); beneath([p for p in it.parts if p['name'] == 'gore'], [p for p in it.parts if p['name'] == 'cape'], gap=0.070, edge=.012, deep=0.078)
    for p in it.parts:          # shows under a raised arm: little baked shade
        if p['name'] in ('shirt', 'gore'): p['ao'] = .15
    beneath([p for p in it.parts if p['name'] in ('shirt', 'coat', 'edge')], [p for p in it.parts if p['name'] == 'cape'], gap=.060, edge=.014, deep=.065); join(); return it

def hands(b):
    """Broad leather strips wound round the forearm and palm; the fingers are bare, so the skin that is not under a wrap has to stay visible."""
    it = new(b, 'Leather Wraps', 'hands'); J, e = b.J['LeftForeArm'], b.E['LeftForeArm']; d = (e - J).normalized(); L = (e - J).length; hh, ht = b.J['LeftHand'], b.E['LeftHand']; hl = (ht - hh).length; f = (1., .9)[b.k]
    V = Limb(b, ('LeftForeArm',), J, d, (1, 0, .3), ((.055, .0095), (.09, .0095), (.13, .0085), (L - .06, .0065), (L - .006, .0055))); W = dict(role='wrap', rim='', keep=True, ramp=WRAP, smooth=60, bind='skin'); n = 5; h0, h1 = .060 * f, L - .004; w = (h1 - h0) / n
    plate(it, V, -180, 180, h0 + .006, L + .010, cols=SP(12), rows=(.25, .5, .75), off=0., bevel='t', edges='tb', th=.004, lip=.02, name='wrap', **W)
    for i in range(n - 1, -1, -1): tl = (.016, .014, .017, .013, .010)[i] * f; q = lambda s, i=i, tl=tl: h0 + w * i + tl * math.sin(rad(s * 360 + 25 * i)) + .008; plate(it, V, -180, 180, q, lambda s, q=q: q(s) + w * 1.10, cols=SP(12), rows=(.5,), off=lambda s, t: .0050 - .0030 * t, bevel='t', edges='t', th=.005, lip=.01, name='wrap', **W)
    hb = tuple(q for q in set(b.dom) if q.startswith('LeftHand') and 'Thumb' not in q); m = hand_frame(b)[2]; M = Limb(b, hb, hh, ht - hh, m, [(k * hl, .0046 + .0040 * (k > .6)) for k in (.06, .2, .45, .70, .95)], second=(0, 1, 0), half=.012)
    plate(it, M, -180, 180, -.06 * hl, lambda s: hl * (.80 + .04 * math.cos(rad(s * 360))), cols=SP(14), rows=(.12, .25, .5, .75), off=lambda s, t: -.0055 * (1 - soft((t - .10) / .10)), bevel='b', edges='b', th=.0035, lip=.012, name='wrap', **W)
    plate(it, M, -180, 180, lambda s: hl * (.30 + .16 * math.sin(rad(s * 360))), lambda s: hl * (.62 + .16 * math.sin(rad(s * 360))), cols=SP(14), rows=(.5,), off=.003, relief=lambda s, t: .0012, bevel='tb', edges='tb', th=.004, lip=.01, name='wrap', **W)
    return it

def skirt(b):
    if b.k == 0: r = [(.12, .415, .248, .338, 2.05), (.24, .392, .240, .326, 2.05), (.36, .348, .217, .296, 2.05), (.50, .286, .196, .266, 2.1), (.64, .254, .174, .234, 2.1), (.76, .226, .157, .205, 2.15), (.86, .200, .143, .184, 2.2), (.94, .170, .132, .159, 2.2), (1.00, .150, .126, .130, 2.2), (1.06, .146, .126, .118, 2.2)]
    else: r = [(.12, .405, .236, .326, 2.05), (.24, .381, .228, .314, 2.05), (.36, .338, .205, .285, 2.05), (.50, .278, .184, .256, 2.1), (.64, .249, .164, .225, 2.1), (.77, .222, .146, .194, 2.15), (.87, .202, .130, .173, 2.15), (.96, .174, .114, .148, 2.15), (1.03, .140, .109, .114, 2.15), (1.10, .125, .110, .092, 2.15)]
    return Robe(r, Z(b, 1.0, 1.05), .16, F=((52, 15, .7), (96, 17, 1.), (140, 15, .8)), G=((70, 9, 1.), (106, 9, 1.), (146, 9, 1.)), f=(1., .97)[b.k], deep=.060, pinch=.014)

def legs(b):
    it = new(b, 'Bell Skirt', 'legs'); trousers(it, low=-.002, ramp=SHOE); C = skirt(b); f = C.f; HP = {'Hips': 1}; belt, bb = Z(b, 1.048, 1.096), Z(b, .996, 1.046); top = Z(b, 1.010, 1.060); bd = robe_bind(b, bb - .03, b.J['LeftUpLeg'].z - .20, front=(-.04, .26), back=(-.02, .23), side=(.24, .20, .30), low=(-.03, .22))
    out = lambda o, g=.003: (lambda z: g + (o - g) * soft((top - .02 - z) / .16)); U_, O_ = out(-.034, -.002), out(.004); lay = lambda o: (lambda p: bd(Vector((p.x, p.y, 0)) * (1 + o * soft((.01 - p.y) / .06) / max(.05, math.hypot(p.x, p.y))) + U * p.z)); k = dict(role='wrap', smooth=68, rim='', edges='', both=False)
    # the bell: one cloth from the left front edge round the back to the wide right front, which crosses over and is cut away to a corner
    ex = line((.18, -.112), (.26, -.112), (Z(b, .40, .41), -.108), (Z(b, .47, .48), -.070), (Z(b, .69, .71), .080), (Z(b, .74, .76), .074), (top, .040)); hm = curve((0, .205), (30, .225), (80, .262), (130, .250), (180, .232)); q0 = lambda t: C.at(.016 * f, mix(top, .205, t)); q1 = lambda t: (lambda z: C.at(ex(z) * f, z) + (0 if ex(z) < 0 else 360))(mix(top, .262, t)); an = lambda s: mix(8, 340, s)
    n = 46; cs = SP(n); hs = lambda s: mix(hm(fa(an(s))), .262, soft((s - .90) / .08)); t0, t1, t2 = .835, .880, .945; R = (.09, .18, .27, (top - Z(b, .69, .71)) / (top - .262), .50, .57, .64, (top - Z(b, .47, .48)) / (top - .262), (top - Z(b, .40, .41)) / (top - .262), t0, t1, t2); o_ = lambda s, z: O_(z) + .017 * soft((s - .88) / .06); S = lambda s, t: (lambda z: C(mix(q0(t), q1(t), s), z, o_(s, z)))(mix(top, hs(s), t))
    plate(it, lambda s, t, o=0.: S(s, t) + (S(s, t) - Vector((0, 0, S(s, t).z))).normalized() * o, 0, 1, 0, 1, cols=cs, rows=R, bind=bd, ramp=FELT, name='bell', **k); p = it.parts[-1]; nf = len(p['f']); m = n; row = lambda i: i // m
    for a, c, ramp in ((R.index(t0) + 1, R.index(t1) + 1, EMBER), (R.index(t1) + 1, R.index(t2) + 1, RUST)):          # the stripe is a change of cloth in the bell itself
        ii = [i for i in range(nf) if a <= row(i) < c]; it.put([v.copy() for v in p['v']], [list(p['f'][i]) for i in ii], 'wrap', bd, None, False, ramp=ramp, closed=False, name='stripe', smooth=68)
    kp = [i for i in range(nf) if not R.index(t0) + 1 <= row(i) < R.index(t2) + 1]; p['f'], p['tone'] = [p['f'][i] for i in kp], [p['tone'][i] for i in kp]
    cord(it, [S(0, t) for t in (.49, .54, .60, .68, .76, .84, .92, .98)] + [S(i / n, .982) for i in range(n + 1)] + [S(1, t) for t in (.98, .92, .86, .80, .74, .68, .62, .56, .50, .44, .40, .36, .30, .22, .14, .06)], .0260 * f, EDGE, bd, 'bell_edge', n=8, tone=.02, flat=.46, up=lambda p: Vector((p.x, p.y, .0)))
    # the underskirt follows the bell
    K = .95; cu = [c * K for c in cs] + [mix(K, 1, q) for q in (0, .25, .5, .75)]
    def UA(u, h): s = clamp(u / K); t = clamp((top - h) / (top - hs(s))); x, y = q0(t), q1(t); return mix(x, y, s) if u < K else mix(y, x + 360, (u - K) / (1 - K))
    US, G = behind(C, UA, U_, O_, top, push=.030, wide=(.27, .07)); plate(it, US, 0, 1, top, .132, cols=cu, rows=tuple(t * (top - .250) / (top - .132) for t in R) + (.93,), bind=layer(C, 0, 0, bd, 0, 0, G), ramp=UNDER, name='underskirt', **{**k, 'edges': 'b', 'lip': .03, 'th': .006, 'bevel': 'b'})
    # plain belt with a buckle covered in leather, and one wide hanging end
    plate(it, C.H, 0, 180, belt, bb, cols=SP(11), rows=(.30, .5, .70), off=lambda s, t: .018 - .004 * math.exp(-((t - .5) / .08) ** 2), rim='', bevel='tb', edges='tb', lip=.010, th=.009, bind=HP, center=True, role='wrap', ramp=BELT, name='belt', smooth=50); zc = (belt + bb) / 2; xb = .020 * f
    p0 = C(C.at(xb, zc), zc, .025); sg = lambda v: math.copysign(abs(v) ** .5, v); X_ = Vector((1, 0, 0)); cord(it, [p0 + X_ * .036 * f * sg(math.cos(a)) + U * .034 * f * sg(math.sin(a)) + Vector((0, .010 * math.cos(a) ** 2, 0)) for a in [math.tau * (i + .5) / 16 for i in range(16)]], .0098 * f, BELT, HP, 'buckle', n=7, loop=True, tone=.10); cord(it, [p0 + U * .036 * f + Vector((0, -.002, 0)), p0 + Vector((0, -.008, 0)), p0 - U * .040 * f + Vector((0, -.002, 0))], .0125 * f, BELT, HP, 'buckle', n=6, tone=.05, flat=.6)
    ze = Z(b, .712, .742); wd = lambda t: (.027 + .008 * t) * f; hz = lambda s, t: mix(bb + .012, ze + .030 * abs(s - .35), t); T = lambda s, t, o=0.: (lambda z: C(C.at(xb + .004 + (2 * s - 1) * wd(t), z), z, O_(z) + .036 + .004 * math.sin(t * 5) + o))(hz(s, t))
    plate(it, T, 0, 1, 0, 1, cols=(.2, .5, .8), rows=(.15, .3, .45, .6, .75, .9), off=0., rim='', bevel='lrb', edges='lrb', th=.006, lip=.006, both=False, bind=bd, role='wrap', ramp=BELT, name='belt_end', smooth=50)
    # trousers move with the cloth above the hem, so a raised knee cannot come through
    it.clear(A.covers(b, 'legs'), only=('trousers',)); under(it, 'trousers', C.H, Z(b, .66, .66), 1.2, lambda a, z: False, share=(.66, .60)[b.k], wide=1.6)
    def tb(v):
        q = soft((v.z - .25) / .13); o = {}
        for w, m in ((bd(Vector((v.x * 1.1, v.y * 1.4, v.z))), q), (b.weights(v), 1 - q)):
            for n, x in w.items(): o[n] = o.get(n, 0) + x * m
        return o
    for p in it.parts:
        if p['name'] == 'trousers': p['bind'] = tb
    return it

def feet(b):
    it = new(b, 'Felt Shoes', 'feet'); J, ank = b.J['LeftLeg'], b.J['LeftFoot']; dn = (ank - J).normalized(); L = (ank - J).length; KN = {'LeftLeg': 1}; F, N, hz, arch = shoe(it, b, SHOE, SOLE, Z(b, .175, .173), finish=True, nose=True, grow=.0085, clean=True); hs = lambda z: (J.z - z) / -dn.z
    G = Limb(b, ('LeftLeg',), J, dn, (0, -1, 0), [(q, .0105) for q in (L - .200, L - .150, L - .110, L - .075, L - .040)], (1, 0, 0), half=.022); rl = lambda t: .006 * math.sin(math.pi * clamp(t))
    plate(it, G, 270, 630, lambda s: hs(Z(b, .272, .272) + .006 * math.sin(math.tau * s)), hs(Z(b, .146, .144)), cols=SP(14), rows=(.12, .25, .38, .5, .62, .75, .88), off=lambda s, t: .004 + .003 * math.sin(math.tau * (s + t)) * soft(t * 4), relief=lambda s, t: rl(t), keep=True, rim='', bevel='tb', edges='tb', th=.007, lip=.04, name='shaft', bind=KN, role='wrap', ramp=SHOE, smooth=66); return it

def head(b):
    it = new(b, 'Hood', 'head'); HD = {'Head': 1}; f = (1., .95)[b.k]; pt = Z(b, 1.744, 1.700); cy = Z(b, .006, -.016); z = lambda m: pt - (1.736 - m) * (1., .985)[b.k]
    r = [(z(1.462), Z(b, .080, .074), Z(b, .078, .064), .084, 2.1), (z(1.480), Z(b, .098, .091), Z(b, .088, .076), .102, 2.1), (z(1.505), Z(b, .134, .127), Z(b, .120, .113), Z(b, .142, .124), 2.1), (z(1.535), .150, .136, Z(b, .154, .146), 2.1), (z(1.57), .148, .144, Z(b, .152, .146), 2.1), (z(1.61), .133, .149, .148, 2.1), (z(1.645), .113, .149, .137, 2.1), (z(1.675), .092, .137, .120, 2.1), (z(1.702), .067, .108, .096, 2.05), (z(1.724), .042, .062, .066, 2.), (pt, .0004, .0006, .0008, 2.)]
    r = [(h, w * f, a * f, c * f, q) for h, w, a, c, q in r]; S = Norm(Hull(r, lambda x, y, h: Vector((x, cy - y, h))), lambda p: Vector((0, cy, min(p.z - .001, z(1.60)))), dh=.004); ap = z(1.675); bo = z(1.462)
    op = curve((bo, 52), (z(1.480), 60), (z(1.505), 66), (z(1.55), 62), (z(1.60), 51), (z(1.64), 36), (z(1.660), 20), (ap, 0)); A0 = lambda h: op(h) if h < ap else 0.; hh = lambda t: mix(pt, bo, t); T = tuple((pt - z(q)) / (pt - bo) for q in (1.724, 1.702, 1.6751, 1.659, 1.64, 1.615, 1.59, 1.565, 1.54, 1.515, 1.490, 1.475))
    sag = lambda s, t: .013 * math.exp(-((hh(t) - z(1.528) - .030 * s) / .013) ** 2) * (1 - soft((s - .45) / .35)) - .006 * math.exp(-((hh(t) - z(1.552) - .030 * s) / .012) ** 2) * (1 - soft((s - .45) / .35))      # the fold that sags at the back of the neck
    plate(it, S, 180, lambda t: A0(hh(t)), pt, lambda s: mix(z(1.478), bo, soft((s - .30) / .5)), cols=(.10, .22, .35, .50, .64, .78, .90), rows=T, off=.004, relief=lambda s, t: sag(s, t) + .004 * math.exp(-((s - .62) / .10) ** 2) * soft((t - .35) / .3), keep=True, rim='', edges='b', th=.006, lip=.012, bind=HD, center=True, role='wrap', ramp=CAPE, smooth=68, name='hood')
    cord(it, [S(0, z(q), .0045) for q in (1.680, 1.702, 1.722)] + [S(180, pt - .001, .004)] + [S(180, z(q), .0060 + sag(0, (pt - z(q)) / (pt - bo))) for q in (1.724, 1.702, 1.675, 1.64, 1.59, 1.565, 1.54, 1.515, 1.490)], .0034, CAPE, HD, 'hood_seam', n=5, up=lambda p: p - Vector((0, cy, z(1.60))), tone=-.06)      # the seam over the crown, which also closes the tip
    hs = [bo, z(1.470), z(1.482), z(1.505), z(1.53), z(1.56), z(1.595), z(1.625), z(1.648), z(1.664), z(1.6749)]; P = [S(A0(h), h, .003) for h in hs]; P[-1].x = 0; Q = P + [Vector((-p.x, p.y, p.z)) for p in P[-2::-1]]; cord(it, Q, lambda t: .0185 * f * (.25 + .75 * soft(min(t, 1 - t) / .10)), EDGE, HD, 'hood_rim', n=8, up=lambda p: p - Vector((0, cy, p.z)), tone=.02, flat=.66)
    m = len(Q); hl = curve((bo, 98), (z(1.505), 98), (z(1.55), 92), (z(1.60), 78), (z(1.64), 56), (z(1.663), 34), (ap, 0))
    def skin(a, h): o = Vector((0, Z(b, -.004, -.028), h)); d = Vector((math.sin(rad(a)), -math.cos(rad(a)), .0)); x = b.ray(o, d) or .08; return o + d * (min(x, .1) + .005)
    I = [skin(hl(h), min(h, z(1.655))) for h in hs]; I[-1].x = 0; I = I + [Vector((-p.x, p.y, p.z)) for p in I[-2::-1]]; rows = [Q, [p.lerp(i, .5) + (p - Vector((0, cy, p.z))).normalized() * .006 for p, i in zip(Q, I)], I]; ln = dict(ramp=INK, closed=False, name='lining', smooth=80)
    it.put([p for w in rows for p in w], [[k * m + i, k * m + i + 1, (k + 1) * m + i + 1, (k + 1) * m + i] for k in (0, 1) for i in range(m - 1)], 'wrap', HD, lambda p: Vector((0, cy - .5, p.z)) - p + Vector((-p.x * 2, 0, 0)), False, **ln)
    n = 13; B = [[S(mix(op(h), 360 - op(h), j / n), h, -.004) for j in range(n + 1)] for h in (z(1.500), z(1.53), z(1.57), z(1.62))]; it.put([p for w in B for p in w], [[k * (n + 1) + j, k * (n + 1) + j + 1, (k + 1) * (n + 1) + j + 1, (k + 1) * (n + 1) + j] for k in range(3) for j in range(n)], 'wrap', HD, lambda p: Vector((0, cy, p.z)) - p, False, **ln); return it

A.SETS['ridgewool'] = dict(torso=torso, hands=hands, legs=legs, feet=feet, head=head)
