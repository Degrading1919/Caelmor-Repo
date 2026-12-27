# Ash hound pelt: one ragged gray pelt thrown over a lean, strapped hunter. Reference: benchmarks/references/Ranged/03 Ash hound pelt.png, build brief: benchmarks/briefs/ranged/03_ASH_HOUND_PELT.md.
# What makes it its own: a lopsided mantle of large pointed fur clumps, long over the right arm and behind, tied in a knot on the left collarbone; everything else is slim, dark and strapped.
import armour as A, wear
from wear import Worn, shirt, trousers
from plates import *
from plate import Hull, Limb, under, plate, curve, line, soft, clamp, mix
from hide import Norm, Cape, beneath, tube, fold, cord, strap, shoe, seam
from slab import slat, normal
from drape import cape_bind, ride
from fur import clumps, buckle, local, rnd
FUR = ('#332e2b', '#5a524d', '#867b73', '#c9bcae'); VEST = ('#1b1513', '#312825', '#4a3e39', '#6a5b54'); CLOTH = ('#151413', '#262423', '#393635', '#55504d'); BELT = ('#1f120c', '#3c2418', '#5a3a29', '#80583f'); HOOD = ('#1a1817', '#302c2a', '#494341', '#69615d')
PANTS = ('#17110f', '#2a201d', '#3e312c', '#584841'); IRON = ('#2a2725', '#4d4844', '#736c66', '#a39b93'); TAB = ('#151716', '#272a28', '#3a3e3b', '#555b56'); SHOE = ('#1e130d', '#372217', '#523425', '#775039'); SOLE = ('#1a100a', '#2f1e13', '#4a3020', '#694730'); INK = ('#0d0907', '#15100c', '#201812', '#2e231b')
new = lambda b, n, slot: Worn(b, 'x', 'Ash Hound ' + n, slot, 'steel', 9000, metal=IRON); Z = lambda b, m, f: (m, f)[b.k]; rad = math.radians; SP = lambda n: tuple(i / n for i in range(1, n)); U = Vector((0, 0, 1)); KA = 24      # KA: the angle of the knot

def cape(b):
    if b.k == 0: return Cape([(.088, 1.477), (.145, 1.467), (.206, 1.453), (.255, 1.414), (.288, 1.335), (.312, 1.235), (.342, 1.140), (.366, 1.050)], [(.104, 1.430), (.142, 1.385), (.176, 1.340), (.197, 1.300), (.203, 1.262), (.200, 1.215), (.192, 1.160), (.186, 1.100)], [(.066, 1.492), (.092, 1.452), (.120, 1.392), (.142, 1.315), (.150, 1.235), (.147, 1.150), (.142, 1.060), (.140, .970)], .060)
    return Cape([(.076, 1.423), (.120, 1.410), (.172, 1.396), (.213, 1.362), (.243, 1.295), (.266, 1.215), (.292, 1.140), (.314, 1.060)], [(.088, 1.378), (.124, 1.338), (.164, 1.296), (.185, 1.262), (.188, 1.230), (.182, 1.195), (.172, 1.150), (.164, 1.100)], [(.040, 1.438), (.062, 1.402), (.081, 1.346), (.096, 1.286), (.103, 1.220), (.103, 1.150), (.102, 1.080), (.104, 1.010)], .045)

def trunk_hull(b):
    if b.k == 0: r = [(1.00, .147, .124, .122, 2.3), (1.05, .141, .121, .110, 2.3), (1.10, .140, .122, .112, 2.3), (1.16, .152, .127, .133, 2.4), (1.22, .168, .132, .156, 2.5), (1.29, .177, .131, .180, 2.6), (1.35, .178, .112, .182, 2.5), (1.42, .160, .080, .168, 2.4)]
    else: r = [(1.03, .137, .107, .100, 2.2), (1.08, .121, .106, .084, 2.2), (1.12, .118, .108, .081, 2.2), (1.17, .130, .119, .093, 2.3), (1.22, .144, .131, .110, 2.4), (1.265, .149, .128, .124, 2.4), (1.31, .146, .106, .127, 2.4), (1.38, .120, .066, .112, 2.2)]
    return Hull(r)

def calm(b, k=1., far=.035):
    """Weights for the vest: most of the pull of the arms goes to the chest, so it does not tear at the armhole."""
    def w(p):
        o = dict(b.weights(p)); q = k * (1 - soft((abs(p.x) - b.J['LeftArm'].x + .01) / far)); m = sum(o[n] for n in o if 'Arm' in n or 'Shoulder' in n) * q
        o = {n: x * (1 - q) if 'Arm' in n or 'Shoulder' in n else x for n, x in o.items()}; o['Spine2'] = o.get('Spine2', 0) + m; return o
    return w

def pelt(b, C):
    """Where the pelt ends, as h on the cape surface, for angles 0 to 360. Short on the left, long over the right arm, a tip behind on the right."""
    lo = curve(*Z(b, ((0, 1.335), (KA, 1.355), (48, 1.335), (90, 1.300), (135, 1.315), (160, 1.265), (188, 1.120), (212, 1.020), (230, 1.045), (258, 1.115), (296, 1.160), (330, 1.250), (360, 1.335), (384, 1.355)),
                         ((0, 1.290), (KA, 1.310), (48, 1.300), (90, 1.290), (135, 1.305), (160, 1.270), (188, 1.150), (212, 1.060), (230, 1.080), (258, 1.140), (296, 1.180), (330, 1.240), (360, 1.290), (384, 1.310)))); out = []
    for i in range(129):
        a = 3 * i; u, w = 0., 1.15
        for _ in range(24): m = (u + w) / 2; u, w = (m, w) if C(a, m).z > lo(a) else (u, m)
        out.append((a, u))
    return line(*out)

def torso(b):
    it = new(b, 'Vest and Pelt', 'torso'); f = (1., .9)[b.k]; shirt(it, ramp=CLOTH, hem=.028, collar=.004); H = trunk_hull(b); hem = Z(b, 1.034, 1.078); C = cape(b); CN = Norm(C); J, e = b.J['LeftArm'], b.E['LeftArm']; vb = calm(b); CH = {'Spine2': 1}; ce = cape_bind(b, C, arm=.78, back=.72, start=.105)
    def cb(p):          # the long tip behind stays with the back, not with the arm
        o = dict(ce(p)); t = soft((Z(b, 1.36, 1.32) - p.z) / .20) * (1 - soft((-p.x - Z(b, .150, .125)) / .16)) * soft((p.y - C.cy) / .08) if p.x < 0 else 0.
        if t: o = {n: x * (1 - t) for n, x in o.items()}; o['Spine2'] = o.get('Spine2', 0) + .65 * t; o['Spine1'] = o.get('Spine1', 0) + .35 * t
        return o
    # slim vest with three seams, two halves that meet under the arms
    top = lambda a: Z(b, 1.285, 1.240) + .120 * f * abs(math.cos(rad(a))) ** .9; V = dict(role='wrap', smooth=66, th=.006, lip=.014)
    plate(it, H, 180, 88, lambda s: top(180 - 92 * s), hem, cols=SP(7), rows=SP(6), off=.004, rim='', bevel='b', edges='rb', center=True, bind=vb, name='vest_back', ramp=VEST, **V)
    plate(it, H, 0, 98, lambda s: top(98 * s), hem, cols=SP(7), rows=SP(6), off=.006, rim='', bevel='rb', edges='rb', center=True, bind=vb, name='vest_front', ramp=VEST, **V)
    zs = [mix(top(0) - .02, hem + .012, i / 9) for i in range(10)]; cord(it, [H(0, z, .0075) for z in zs], .0034, VEST, vb, 'seam', n=5, tone=.10); sa = lambda t: 36 - 8 * math.sin(math.pi * clamp(t)); cord(it, [H(sa(i / 9), mix(top(36) - .02, hem + .012, i / 9), .0075) for i in range(10)], .0034, VEST, vb, 'seam', n=5, both=True, tone=.10)
    # the pelt: one leather-backed sheet that starts and ends at the knot, with three rows of clumps
    hl = pelt(b, C); a_ = lambda s: KA + 2 + 356 * s; ht = lambda a: .085 + .10 * math.exp(-(min(abs(a - KA), abs(a - KA - 360)) / 24) ** 2)
    plate(it, CN, KA + 2, KA + 358, lambda s: ht(a_(s)), lambda s: mix(ht(a_(s)), hl(a_(s) % 360), .90), cols=SP(26), rows=(.2, .4, .6, .8), off=lambda s, t: .004 + .004 * t, rim='', bevel='blr', edges='blr', th=.008, lip=.02, bind=cb, both=False, role='wrap', ramp=FUR, name='mantle', smooth=84, tone=-.02)
    lean = curve((KA, .50), (60, .30), (110, .10), (150, .35), (185, .40), (215, .0), (240, -.25), (275, -.15), (310, -.30), (345, -.50), (384, -.60)); r = lambda i, q: rnd(i, q, 5)
    for k, (n, q0, q1, o, up, tn) in enumerate(((21, .50, 1.14, -.003, .012, .0), (14, .24, .76, .0, .022, .02), (8, .20, .56, .002, .026, .03))):
        sh = C.share((.75, .5, .3)[k]); L = []; t0 = [q for q in (i / 400 for i in range(400)) if True]; ang = [sh(q) for q in t0]
        for i in range(n):
            u = (i + .5 + .62 * (r(i + 40 * k, 1) - .5)) / n; a = KA + 6 + 348 * ((sh(u) % 360) / 360 if u < 1 else 1); g = a % 360; h1 = hl(g); h0 = ht(a); j = .10 * (r(i + 40 * k, 2) - .5); hr, he = mix(h0, h1, q0 + j), mix(h0, h1, q1 + .5 * j + .12 * (r(i + 40 * k, 6) - .5)); l = clamp((CN(g, he) - CN(g, hr)).length * 1.08, .070, .235)
            if min(abs(a - KA), abs(a - KA - 360)) < (15, 40, 58)[k]: continue          # near the knot the pelt is smooth
            L.append(dict(a=g, h=hr, l=l, w=clamp(l * (.24 + .10 * r(i + 40 * k, 3)), .022, .042) * f, lean=lean(a) + .55 * (r(i + 40 * k, 4) - .5), bend=.42 * (r(i + 40 * k, 5) - .5), o=o, up=up + .014 * r(i + 40 * k, 7) ** 2 + .010 * abs(math.sin(rad(g))) ** 6, t=.015 * f))
        clumps(it, CN, L, cb, FUR, 'fur', seed=3 + k, tone=tn)
    neck(it, b, f, C, CN, vb, H, hem, cb)
    # long narrow sleeve, soft folds at the elbow, and a second short layer on the left arm
    d = (e - J).normalized(); L = (e - J).length; cut = .32 * L; F = [fold(.40, .006 * f, 200, .05, .05), fold(.56, .008 * f, 30, .05, .05), fold(.70, .007 * f, 220, .05, .04)]
    tube(it, b, [('LeftArm', t) for t in (.32, .42, .52, .62, .72, .82, .92)] + [('LeftForeArm', t) for t in (.0, .08, .18, .32, .50)], 12, lambda i, a, u: (.011, Z(b, .010, .015), Z(b, .011, .018), .015, .013, .013, .013, .013, .012, .010, .007, .005)[i] * f + sum(q(a, u) for q in F) * soft(u * 6), 'sleeve', CLOTH, cap=Z(b, .064, .062), start=.5)
    A_ = Limb(b, ('LeftArm',), J, d, (1, 0, .3), ((.05, .020), (.10, .021), (.16, .020), (L - .03, .018))); plate(it, A_, 180, 540, .07 * f, lambda s: .175 * f + .030 * f * math.cos(math.tau * s) + .010 * math.sin(3 * math.tau * s), cols=SP(14), rows=(.35, .7), off=lambda s, t: .002 + .006 * t, rim='', bevel='b', edges='b', th=.006, lip=.03, bind='skin', both=False, role='wrap', ramp=VEST, name='over_sleeve', smooth=66)
    for p in it.parts:
        if p['name'] == 'shirt': p['bind'] = vb; keep = [i for i, q in enumerate(p['f']) if not all((Vector((abs(p['v'][x].x), p['v'][x].y, p['v'][x].z)) - J).dot(d) > cut - .008 and abs(p['v'][x].x) > J.x - .05 for x in q)]; p['tone'] = [p['tone'][i] for i in keep]; p['f'] = [p['f'][i] for i in keep]
    join = seam(it, 'sleeve', 'shirt', J, d, cut, 12, vb); it.clear(A.covers(b, 'torso'), only=('shirt', 'sleeve')); under(it, 'shirt', H, hem - .09, Z(b, 1.285, 1.245), lambda a, z: hem + .03 < z < Z(b, 1.23, 1.19), share=.86, wide=1.5, reach=J.x + .008)
    for p in it.parts:          # the shoulder sits lower under the pelt
        if p['name'] in ('shirt', 'sleeve'):
            for v in p['v']: q = Vector((abs(v.x), v.y, v.z)) - J; h = q.dot(d); r_ = q - d * h; v -= Vector((math.copysign(r_.x, v.x * r_.x), r_.y, r_.z)).normalized() * .012 * soft((abs(v.x) - J.x + .07) / .035) * (1 - soft((h - cut) / .055)) * soft((r_.z + .02) / .025)
    beneath([p for p in it.parts if p['name'] in ('shirt', 'vest_front', 'vest_back')], [p for p in it.parts if p['name'] == 'mantle'], gap=.030, edge=.012, deep=.035); join(); return it

def neck(it, b, f, C, CN, vb, H, hem, cb):
    if b.k == 0: r = [(1.42, .110, .088, .130, 2.1), (1.47, .099, .084, .128, 2.1), (1.525, .090, .082, .114, 2.1)]
    else: r = [(1.36, .094, .078, .098, 2.1), (1.41, .085, .078, .094, 2.1), (1.462, .078, .082, .086, 2.1)]
    N = Hull(r); t = Z(b, 1.508, 1.444); CH = {'Spine2': 1}; g_ = lambda a: min(abs(a - KA), abs(a - KA - 360))
    plate(it, N, 0, 180, curve((0, t - .080 * f), (.14, t - .052 * f), (.34, t - .012), (.6, t), (1, t + (.004, .028)[b.k])), t - .10 * f, cols=SP(8), rows=(.4,), off=lambda s, u: .004 + .004 * (1 - u), rim='', bevel='t', edges='t', th=.008, lip=.05, bind='skin', center=True, role='wrap', ramp=CLOTH, name='collar', smooth=66)
    # soft cloth band round the neck: two folds that run down across the chest into the knot
    for m0, wd, o, k in ((.15, .20, .016, 0), (-.01, .19, .012, 1)):
        m = lambda a, m0=m0: m0 - .02 + (.36 - m0) * math.exp(-(g_(a) / 26) ** 2) + .05 * math.exp(-((a - 345) / 30) ** 2); w = lambda a, wd=wd: wd * (1 - .55 * math.exp(-(g_(a) / 22) ** 2) - .25 * soft((g_(a) - 90) / 70)); a_ = lambda s: KA + 3 + 354 * s
        plate(it, CN, KA + 3, KA + 357, lambda s: m(a_(s)), lambda s: m(a_(s)) + w(a_(s)), cols=SP(24), rows=(.16, .38, .62, .84), off=o, relief=lambda s, u, o=o: .014 * f * math.sin(math.pi * clamp(u)) ** .8, keep=True, rim='', bevel='b', edges='bl', th=.007, lip=.014, bind=cb, both=False, role='wrap', ramp=HOOD, name='cowl', smooth=72)
    # the knot of leather, with two tails
    kh = .36; c = CN(KA, kh, .040); n = (CN(KA, kh, .05) - CN(KA, kh, 0)).normalized(); x = U.cross(n).normalized(); y = n.cross(x); R = .0125 * f; q = rad(-25); ka, kv = x * math.cos(q) + y * math.sin(q), y * math.cos(q) - x * math.sin(q)
    cord(it, [c + ka * R * 1.75 * (u - 1) + (kv * math.cos(math.tau * u) * 1.95 + n * math.sin(math.tau * u) * 1.25) * R * (1.2 - .25 * abs(u - 1)) for u in [2 * i / 30 for i in range(31)]], R * 1.05, BELT, CH, 'knot', n=8)
    cord(it, [c + (kv * .5 + ka) * R * 2.5 * math.cos(s) + kv * R * .8 * math.sin(2 * s) + n * R * 2.5 * math.sin(s) for s in [math.pi * (i / 12 * 1.24 - .12) for i in range(13)]], R * 1.05, BELT, CH, 'knot', n=8, tone=.10)
    for s, l in ((-.35, .115), (.30, .100)):
        P = [c - U * (.012 + l * f * i / 5) + x * s * .055 * f * (i / 5) ** .8 + n * (-.012 - .008 * i / 5) for i in range(6)]
        lim = [H(math.degrees(math.atan2(p.x, -p.y)), p.z, .017) for p in P]; P = [Vector((p.x, min(p.y, l_.y), p.z)) for p, l_ in zip(P, lim)]; slat(it, P, [n] * 6, [.0095 * f, .011 * f, .012 * f, .013 * f, .0135 * f, .010 * f], .005, CH, 'tail', role='wrap', ramp=BELT, both=False, smooth=60)
    # flat strap from the knot to the right hip
    za, ze = CN(KA, kh).z - .015, hem + .030; m = 12; A0 = KA - 6; P = [(mix(A0, -80, i / m), mix(za, ze, (i / m) ** .92)) for i in range(m + 1)]; slat(it, [H(a, z, .0115) for a, z in P], [normal(H, a, z) for a, z in P], .0145 * f, .0055, vb, 'strap', role='wrap', ramp=BELT, both=False, smooth=60)

def hands(b):
    it = new(b, 'Bracers', 'hands'); glove(it, b, SHOE); J, e = b.J['LeftForeArm'], b.E['LeftForeArm']; d = (e - J).normalized(); L = (e - J).length; B = {'LeftForeArm': 1}; f = (1., .9)[b.k]
    V = Limb(b, ('LeftForeArm',), J, d, (1, 0, .3), ((.012, .015), (.05, .013), (.10, .011), (.15, .009), (L - .02, .008))); k = dict(bind=B, role='wrap', smooth=62); P = dict(bind=B, role='metal', ramp=IRON, smooth=44, th=.006, rw=.0055, rise=.0020, lip=.014)
    plate(it, V, 0, 360, .022, L - .010, cols=SP(12), rows=(.35, .7), off=0., rim='', bevel='tb', edges='tb', lip=.02, th=.005, ramp=VEST, name='bracer', **k)
    # iron only at the elbow and the wrist, each cut on a slant
    plate(it, V, -74, 88, lambda s: -.012 + .036 * f * s, lambda s: .066 * f + .010 * f * math.sin(math.pi * s), cols=SP(8), rows=(.5,), off=lambda s, t: .006 + .010 * (1 - t) ** 1.5, rim='tblr', edges='tblr', name='elbow_plate', **P)
    plate(it, V, -70, 84, L - .058 * f, lambda s: L - .004 + .012 * f * (1 - s), cols=SP(8), rows=(.5,), off=lambda s, t: .006 + .006 * t ** 1.5, rim='tblr', edges='tblr', name='wrist_plate', **P)
    for h, w in ((.088 * f, .0125 * f), (L - .078 * f, .0115 * f)): strap(it, V, -180, 180, lambda s, h=h: h, w, BELT, B, n=16, loop=True, lift=.0030, th=.0045); buckle(it, V, 10, h, B, IRON, w * 1.25, .0115 * f, .0150, r=.0029)
    hh, ht = b.J['LeftHand'], b.E['LeftHand']; hl = (ht - hh).length; n = hand_frame(b)[2]; hb = tuple(q for q in set(b.dom) if q.startswith('LeftHand') and 'Thumb' not in q); M = Limb(b, hb, hh, ht - hh, n, [(q * hl, .0080) for q in (.05, .3, .6, .9)], second=(0, 1, 0), half=.012)
    plate(it, M, -44, 80, .06 * hl, lambda s: hl * (.50 - .14 * abs(2 * s - 1) ** 1.6), cols=SP(6), rows=(.35, .7), off=.0, rim='', bevel='tblr', edges='tblr', bind={'LeftHand': 1}, name='hand_plate', role='wrap', ramp=VEST, th=.005, smooth=62)
    V.tuck(it, 'glove', .0, L - .004, .006); it.clear(A.covers(b, 'hands'), .002, only=('glove',)); return it

def hip_hull(b):
    if b.k == 0: r = [(.62, .222, .152, .196, 2.5), (.72, .220, .150, .195, 2.5), (.83, .205, .143, .185, 2.4), (.91, .184, .135, .168, 2.3), (.97, .160, .128, .144, 2.3), (1.02, .148, .126, .124, 2.3), (1.06, .144, .125, .114, 2.3)]
    else: r = [(.64, .221, .142, .187, 2.4), (.75, .219, .139, .186, 2.4), (.86, .205, .129, .175, 2.3), (.95, .180, .116, .155, 2.25), (1.01, .148, .109, .122, 2.2), (1.06, .127, .109, .095, 2.2), (1.10, .121, .109, .086, 2.2)]
    return Hull(r)

def skirt(b, bb):
    """Skirt cloth: hips at the belt, more and more thigh below, both legs together in the middle."""
    zt, zb = bb - .01, b.J['LeftUpLeg'].z - .07
    def w(p): a = .97 * soft((zt - p.z) / (zt - zb)); s = clamp(.5 + p.x / .20); return {k: v for k, v in {'Hips': 1 - a, 'LeftUpLeg': a * s, 'RightUpLeg': a * (1 - s)}.items() if v > 1e-4}
    return w

def legs(b):
    it = new(b, 'Hip Panels', 'legs'); trousers(it, low=-.002, ramp=PANTS); H = hip_hull(b); f = (1., .97)[b.k]; HP = {'Hips': 1}; belt, bb = Z(b, 1.044, 1.092), Z(b, 1.000, 1.050); SW = skirt(b, bb); lc = dict(role='wrap', smooth=64)
    # square dark cloth, a pointed leather tab, both in front and behind
    for q, s_ in ((0, 1), (180, -1)):
        plate(it, H, q, lambda t, q=q, s_=s_: q + s_ * 34, bb + .012, Z(b, .765, .795), cols=SP(4), rows=SP(5), off=lambda s, t: -.006 + .004 * t, rim='', bevel='b', edges='br', inside=True, th=.005, lip=.02, bind=SW, center=True, ramp=TAB, name='cloth', **lc)
        plate(it, H, q, lambda t, q=q, s_=s_: q + s_ * mix(20, 25, t), bb + .010, lambda s: mix(Z(b, .848, .888), Z(b, .884, .924), s), cols=(.3, .65), rows=(.25, .5, .75), off=lambda s, t: .003 + .004 * t, rim='', bevel='br', edges='br', bind=SW, center=True, name='tab', ramp=VEST, th=.006, lip=.016, **lc)
    # smooth side panels that turn to fur at the edge, longer on the right
    for s_, dz in ((1, Z(b, .030, .030)), (-1, 0.)):
        A_ = lambda s: 90 + s_ * 0 + (s - .5) * 134; lo = curve((0, Z(b, .900, .935)), (.12, Z(b, .845, .880)), (.35, Z(b, .775, .805)), (.60, Z(b, .750, .780)), (.88, Z(b, .820, .855)), (1, Z(b, .890, .925))); S = (lambda a, z, o=0., s_=s_: (lambda p: Vector((p.x * s_, p.y, p.z)))(H(a, z, o)))
        plate(it, S, lambda t: 23 + 0 * t, 157, bb + .006, lambda s: lo(s) + dz, cols=SP(12), rows=(.2, .4, .6, .8), off=lambda s, t: .008 + .006 * soft(t), rim='', bevel='lr', edges='blr', inside=True, th=.007, lip=.018, bind=SW, both=False, name='hip_panel', ramp=VEST, **lc)
        for k, (n, up, l0, o, tn) in enumerate(((10, .100, .185, .000, .0),)):
            L = []; r = lambda i, q: rnd(i + 30 * k, q, 7 + s_)
            for i in range(n): s = clamp((i + .5 + .5 * (r(i, 1) - .5)) / n); l = l0 * (.70 + .45 * r(i, 2)) * (.70 + .30 * math.sin(math.pi * s)); L.append(dict(a=23 + 134 * s, h=lo(s) + dz + up * (.75 + .5 * r(i, 3)), l=l, w=clamp(l * .22, .022, .034), lean=.35 * (s - .5) * -1 + .30 * (r(i, 4) - .5), bend=.35 * (r(i, 5) - .5), o=o, up=o + .012 + .006 * r(i, 6), t=.013))
            clumps(it, S, L, SW, FUR, 'fur', dn=-1, seed=11 + k + s_, tone=tn)
    # belt with an iron buckle, and a second belt that hangs to the right
    zc = (belt + bb) / 2; plate(it, H, 0, 180, belt, bb, cols=SP(9), rows=(.5,), off=.018, rim='', bevel='tb', edges='tb', lip=.010, th=.008, bind=HP, center=True, ramp=BELT, name='belt', **lc); buckle(it, H, 0, zc, HP, IRON, .030, .036, .0290, r=.0060, dn=-1, both=False)
    zb = lambda a: zc - .012 - Z(b, .098, .098) * (.5 + .5 * math.cos(rad(a + 78))); n = 32; an = [360 * i / n for i in range(n + 1)]; slat(it, [H(a, zb(a), .024) for a in an], [normal(H, a, zb(a)) for a in an], .0165, .0055, HP, 'slant_belt', role='wrap', ramp=BELT, both=False, smooth=62)
    # trouser legs, narrow, with soft folds above the boot
    F = [fold(.55, .010, 60, .08, .05), fold(.70, .014, 100, .060, .05), fold(.84, .016, 60, .055, -.05)]
    st = [('LeftUpLeg', t) for t in (.42, .52, .62, .71, .79, .87, .94)] + [('LeftLeg', t) for t in (.0, .055, .11, .165, .23)]; tube(it, b, st, 16, lambda i, a, u: .011 + .012 * math.sin(math.pi * clamp(u * .95)) ** 1.3 + sum(q(a, u) for q in F) - .012 * soft((u - .84) / .16), 'leg', PANTS, ref=(-1, 0, 0), cap=.13, minx=.004)
    kz = b.J['LeftLeg'].z; Limb(b, ('LeftLeg',), b.J['LeftLeg'], (b.J['LeftFoot'] - b.J['LeftLeg']).normalized(), (0, -1, 0), ((.03, .010), (.12, .009), (.30, .008)), (1, 0, 0), half=.022).tuck(it, 'trousers', .13, .60, .012)
    for p in it.parts:
        if p['name'] == 'trousers': keep = [i for i, q in enumerate(p['f']) if not all(kz - .06 < p['v'][x].z < kz + .20 for x in q)]; p['tone'] = [p['tone'][i] for i in keep]; p['f'] = [p['f'][i] for i in keep]
    it.clear(A.covers(b, 'legs'), only=('trousers', 'leg')); under(it, 'trousers', H, Z(b, .76, .79), 1.2, lambda a, z: False, share=.86, wide=1.5)
    def tb(v):          # under the panels the trousers move with them
        t = soft((v.z - Z(b, .72, .75)) / .10); o = {n: x * (1 - t) for n, x in b.weights(v).items()}
        for n, x in SW(v).items(): o[n] = o.get(n, 0) + x * t
        return o
    for p in it.parts:
        if p['name'] in ('trousers', 'leg'): p['bind'] = tb
    return it

def feet(b):
    it = new(b, 'Strapped Boots', 'feet'); J, ank = b.J['LeftLeg'], b.J['LeftFoot']; dn = (ank - J).normalized(); L = (ank - J).length; KN = {'LeftLeg': 1}; f = (1., .94)[b.k]; F, N, hz, arch = shoe(it, b, SHOE, SOLE, Z(b, .175, .173), finish=True, nose=True, grow=.0085, clean=True); hs = lambda z: (J.z - z) / -dn.z
    G = Limb(b, ('LeftLeg',), J, dn, (0, -1, 0), ((.03, .012), (.07, .0115), (.12, .011), (.18, .011), (.24, .0115), (.30, .0115), (L - .075, .0115)), (1, 0, 0), half=.022); k = dict(bind=KN, role='wrap', smooth=62)
    plate(it, G, 180, 540, hs(Z(b, .472, .490)), hs(Z(b, .142, .140)), cols=SP(16), rows=(.15, .3, .45, .6, .75, .9), off=lambda s, t: .002 + .013 * soft((.16 - t) / .16) + .005 * soft((t - .85) / .15), rim='', bevel='tb', edges='tb', th=.007, lip=.03, name='shaft', ramp=VEST, **k)
    cord(it, [G(180, hs(z), .0045) for z in [mix(Z(b, .462, .480), .155, i / 6) for i in range(7)]], .0034, VEST, KN, 'seam', n=5, both=True, tone=.1)
    # one plain blunt shield below the knee, held by a strap at its middle, and a second strap lower down
    zt, zl = Z(b, .482, .500), Z(b, .362, .372); W = curve((0, 30), (.12, 40), (.55, 40), (.85, 27), (1, 15)); plate(it, G, lambda t: -W(t), lambda t: W(t), lambda s: hs(zt) + .007 * (2 * s - 1) ** 2, hs(zl), cols=SP(8), rows=(.12, .32, .55, .72, .86), off=.0115, relief=lambda s, t: .014 * (1 - (2 * s - 1) ** 2) * math.sin(math.pi * clamp(.12 + t * .80)), keep=True, rim='tblr', edges='tblr', th=.008, rw=.0065, rise=.0022, lip=.018, bind=KN, role='metal', ramp=IRON, name='shin_plate', smooth=62)
    slt = lambda z, a0, a1, w, o: slat(it, [G(mix(a0, a1, i / 14), hs(z), o) for i in range(15)], [normal(G, mix(a0, a1, i / 14), hs(z)) for i in range(15)], w, .0050, KN, 'strap', role='wrap', ramp=BELT, smooth=62)
    z1, z2 = Z(b, .432, .448), Z(b, .318, .326); slt(z1, 34, 326, .0165 * f, .0085); strap(it, G, 180, 540, lambda s: hs(z2), .0145 * f, BELT, KN, n=18, loop=True, lift=.003, th=.005)
    for z in (z1, z2): buckle(it, G, 84, hs(z), KN, IRON, .0185 * f, .0145 * f, .0165, r=.0034)
    # leather guard over the ankle
    plate(it, G, -78, 78, lambda s: hs(Z(b, .186, .186)) + .010 * abs(2 * s - 1), hs(Z(b, .146, .145)), cols=SP(8), rows=(.5,), off=lambda s, t: .010 + .006 * t, rim='', bevel='tblr', edges='tblr', th=.006, lip=.014, name='ankle', ramp=BELT, **k); return it

def head(b):
    it = new(b, 'Hood', 'head'); HD = {'Head': 1}; f = (1., .98)[b.k]; pt = Z(b, 1.742, 1.690); cy = Z(b, .006, -.016); z = lambda m: pt - (1.742 - m) * (1., .985)[b.k]
    r = [(z(1.462), Z(b, .088, .080), Z(b, .080, .066), .088, 2.2), (z(1.480), Z(b, .102, .094), Z(b, .090, .078), .100, 2.2), (z(1.505), Z(b, .126, .118), Z(b, .109, .101), Z(b, .128, .112), 2.2), (z(1.55), .143, .122, Z(b, .146, .138), 2.3), (z(1.60), .128, .125, .142, 2.3), (z(1.64), .108, .124, .130, 2.3), (z(1.675), .083, .113, .108, 2.2), (z(1.702), .056, .092, .083, 2.1), (z(1.725), .028, .056, .050, 2.), (pt, .004, .010, .012, 2.)]
    r = [(h, w * f, a * f, c * f, q) for h, w, a, c, q in r]; S = Norm(Hull(r, lambda x, y, h: Vector((x, cy - y, h))), lambda p: Vector((0, cy, min(p.z - .001, z(1.60)))), dh=.004); ap = z(1.675); bo = z(1.462)
    op = curve((bo, 54), (z(1.480), 62), (z(1.505), 68), (z(1.55), 63), (z(1.60), 52), (z(1.64), 37), (z(1.660), 20), (ap, 0)); A0 = lambda h: op(h) if h < ap else 0.; hh = lambda t: mix(pt, bo, t); T = tuple((pt - z(q)) / (pt - bo) for q in (1.722, 1.702, 1.6751, 1.659, 1.64, 1.61, 1.58, 1.545, 1.505, 1.480))
    plate(it, S, 180, lambda t: A0(hh(t)), pt, lambda s: mix(z(1.478), bo, soft((s - .30) / .5)), cols=(.12, .25, .38, .52, .66, .80, .91), rows=T, off=.004, relief=lambda s, t: .005 * math.exp(-((s - .30) / .12) ** 2) * soft((t - .5) / .3), keep=True, rim='', edges='b', th=.008, lip=.012, bind=HD, center=True, role='wrap', ramp=HOOD, smooth=66, name='hood')
    # raised seam where the two slabs meet, over the crown and down behind
    zs = [z(1.700), z(1.716), z(1.728)]; Pm = [S(0, z(1.6765), .006), S(0, z(1.688), .004)] + [S(0, h, .004) for h in zs] + [Vector((0, cy, pt + .004))] + [S(180, h, .004) for h in zs[::-1] + [z(1.68), z(1.64), z(1.60), z(1.56), z(1.52), z(1.485)]]; c = Vector((0, cy, z(1.60))); from slab import slat; slat(it, Pm, [(p - c).normalized() for p in Pm], .0055, .0055, HD, 'crown_seam', role='wrap', ramp=HOOD, both=False, smooth=60)
    hs = [bo, z(1.470), z(1.482), z(1.505), z(1.53), z(1.56), z(1.595), z(1.625), z(1.648), z(1.664), z(1.6749)]; P = [S(A0(h), h, .003) for h in hs]; P[-1].x = 0; Q = P + [Vector((-p.x, p.y, p.z)) for p in P[-2::-1]]; cord(it, Q, .0072 * f, HOOD, HD, 'hood_rim', n=7, up=lambda p: p - Vector((0, cy, p.z)))
    m = len(Q); hl = curve((bo, 98), (z(1.505), 98), (z(1.55), 92), (z(1.60), 78), (z(1.64), 56), (z(1.663), 34), (ap, 0))      # dark lining back to the hairline, and behind the jaw
    def skin(a, h): o = Vector((0, Z(b, -.004, -.028), h)); d = Vector((math.sin(rad(a)), -math.cos(rad(a)), .0)); x = b.ray(o, d) or .08; return o + d * (min(x, .1) + .005)
    I = [skin(hl(h), min(h, z(1.655))) for h in hs]; I[-1].x = 0; I = I + [Vector((-p.x, p.y, p.z)) for p in I[-2::-1]]; rows = [Q, [p.lerp(i, .5) + (p - Vector((0, cy, p.z))).normalized() * .006 for p, i in zip(Q, I)], I]; ln = dict(ramp=INK, closed=False, name='lining', smooth=80)
    it.put([p for w in rows for p in w], [[k * m + i, k * m + i + 1, (k + 1) * m + i + 1, (k + 1) * m + i] for k in (0, 1) for i in range(m - 1)], 'wrap', HD, lambda p: Vector((0, cy - .5, p.z)) - p + Vector((-p.x * 2, 0, 0)), False, **ln)
    n = 13; B = [[S(mix(op(h), 360 - op(h), j / n), h, -.004) for j in range(n + 1)] for h in (z(1.500), z(1.53), z(1.57), z(1.62))]; it.put([p for w in B for p in w], [[k * (n + 1) + j, k * (n + 1) + j + 1, (k + 1) * (n + 1) + j + 1, (k + 1) * (n + 1) + j] for k in range(3) for j in range(n)], 'wrap', HD, lambda p: Vector((0, cy, p.z)) - p, False, **ln); return it

A.SETS['ashhound'] = dict(torso=torso, hands=hands, legs=legs, feet=feet, head=head)
