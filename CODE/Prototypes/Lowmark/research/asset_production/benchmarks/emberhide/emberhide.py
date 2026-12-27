# Ember-hardened hide: boiled leather plates, curled by heat and pinned on with iron. Reference: benchmarks/references/Ranged/07 Ember-hardened hide.png, build brief: benchmarks/briefs/ranged/07_EMBER_HARDENED_HIDE.md.
# What makes it its own: every plate lifts away from the body at its lower rim; flat angular faces in lacquered leather; one iron pin at a corner; a forward chest wedge and pointed elbows; a cloak gathered to a six-sided pin on the left collarbone.
import armour as A, wear
from wear import Worn, shirt, trousers
from plates import *
from plate import close_crown, Hull, Limb, under, plate, curve, line, soft, clamp, mix, gore, seat
from hide import Norm, Cape, beneath, tube, fold, cord, strap, shoe, seam
from slab import slat, normal, rivet
from drape import cape_bind, cape_sleeve
from fur import buckle
HIDE = ('#24110c', '#43241a', '#613829', '#8a5540'); DEEP = ('#1a0d0a', '#301a14', '#46291f', '#633f31'); CLOAK = ('#1e0f0d', '#372020', '#4f302c', '#6f4a42'); EMBER = ('#4e2413', '#76401f', '#96562e', '#b87a4a')
CLOTH = ('#1b1a10', '#302e1c', '#46432a', '#625e40'); DARK = ('#170e0b', '#2a1b16', '#3f2b23', '#5c4337'); PANTS = ('#160e0c', '#271a16', '#392822', '#523d34'); BELT = ('#26120b', '#472616', '#653a24', '#8a573a'); IRON = ('#1c1c1e', '#38383b', '#59595d', '#8b8b90'); SOLE = ('#1c0f0a', '#352015', '#523523', '#735036'); INK = ('#0c0706', '#150e0c', '#211715', '#322623')
new = lambda b, n, slot: Worn(b, 'x', 'Ember-Hardened ' + n, slot, 'steel', 9000, metal=IRON); Z = lambda b, m, f: (m, f)[b.k]; rad = math.radians; SP = lambda n: tuple(i / n for i in range(1, n)); U = Vector((0, 0, 1))
LAC = dict(rim='b', rw=.0058, rise=.0004, rim_tone=0., bev=.0030, th=.0085, smooth=20, role='wrap', ramp=EMBER, fill=('wrap', dict(ramp=HIDE)), keep=True)      # a lacquered plate: flat faces, and a scorched rim only where it curls
def curl(k=.008, w=.20, c=.5):
    """The plate lifts off the body over the last part of its height, more toward the corners."""
    return lambda s, t: k * (1 + c * abs(2 * s - 1) ** 3) * max(0., (t - 1 + w) / w) ** 1.7
pin = lambda it, S, a, h, o, bind, both=True: rivet(it, S, a, h, o, bind, r=.0088, k=.0050, both=both, n=6, ramp=IRON)
def flat(S, a1, k):
    """A surface whose front half is one flat face from the middle to angle a1, blended with the round body by k; the middle stands forward as an edge."""
    def P(a, h, o=0.):
        q = (a + 180) % 360 - 180 if abs(a) < 120 else a; c = 0. if abs(a) < 120 else 180.; d = a - c; u = clamp(abs(d) / a1); e = c + math.copysign(a1, d if d else 1)
        return S(a, h, o).lerp(S(c, h, o).lerp(S(e, h, o), u), k) if abs(d) < a1 else S(a, h, o)
    return P

def cape(b):
    if b.k == 0: return Cape([(.088, 1.480), (.146, 1.472), (.208, 1.460), (.262, 1.424), (.300, 1.350), (.346, 1.215)], [(.104, 1.432), (.142, 1.388), (.176, 1.342), (.199, 1.300), (.210, 1.262), (.214, 1.215)], [(.066, 1.496), (.092, 1.456), (.120, 1.398), (.142, 1.325), (.152, 1.255), (.156, 1.175)], .060)
    return Cape([(.076, 1.426), (.121, 1.415), (.174, 1.402), (.220, 1.368), (.255, 1.311), (.298, 1.214)], [(.088, 1.380), (.124, 1.340), (.164, 1.298), (.186, 1.264), (.193, 1.236), (.192, 1.200)], [(.040, 1.442), (.062, 1.406), (.081, 1.351), (.097, 1.293), (.105, 1.242), (.108, 1.185)], .045)
def trunk_hull(b):
    if b.k == 0: r = [(1.00, .147, .124, .122, 2.2), (1.05, .142, .121, .111, 2.3), (1.10, .142, .123, .114, 2.3), (1.16, .151, .127, .133, 2.3), (1.22, .167, .132, .156, 2.4), (1.29, .177, .132, .180, 2.5), (1.35, .178, .113, .182, 2.5), (1.42, .160, .080, .168, 2.4)]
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

def torso(b):
    it = new(b, 'Pinned Plates', 'torso'); f = (1., .9)[b.k]; shirt(it, ramp=CLOTH, hem=.028, collar=.004); H = trunk_hull(b); hem = Z(b, 1.032, 1.076); C = cape(b); CN = Norm(C); J, e = b.J['LeftArm'], b.E['LeftArm']; cb0 = cape_bind(b, C, arm=.66, back=.62, start=.125); vb = calm(b); W = dict(role='wrap', smooth=62)
    SB = lambda v: (lambda w: {n: x for n, x in {'Spine1': 1 - w, 'Spine2': w}.items() if x > 1e-4})(soft((v.z - hem) / .27))      # the plates bend with the back only, spread over the whole height
    def cb(p):      # along the spine the cloth stays with the chest
        t = (1 - soft((abs(p.x) - .055) / .075)) * soft((p.y - C.cy) / .05); o = {n: x * (1 - t) for n, x in cb0(p).items()}; o['Spine2'] = o.get('Spine2', 0) + t; return {n: x for n, x in o.items() if x > 1e-4}
    tp, ny = b.cut['neck'] + .006, b.J['Neck'].y
    for p in it.parts:
        for v in p['v']:
            if abs(v.z - tp) < .002 and v.y > ny - .06: v.z += .050 * soft((v.y - ny + .06) / .10); v.y += .003
    # dark hide underneath; over it a wedge of two plates in front and two behind, cut in straight lines
    top = lambda a: Z(b, 1.285, 1.240) + .120 * f * abs(math.cos(rad(a))) ** .9; z1, z2 = Z(b, (1.205, 1.068), (1.205, 1.110)); CH = {'Spine2': 1}
    for q, sg in ((0, 1), (180, -1)):
        plate(it, H, q, q + sg * 93, lambda s: top(93 * s) - (.050 * f * (1 - soft(s / .6)) if q else 0), hem, cols=SP(8), rows=SP(7), off=.003, rim='', bevel='', edges='b', th=.005, lip=.012, bind=SB, center=True, name='vest', ramp=DEEP, **W)
        F = flat(H, 46, .62 if not q else .40); rg = .024 if not q else .010; up = top(0) - (.020 * f if q else .012); wedge = lambda s, t, rg=rg: rg * (1 - s) * soft(t / .25)
        lo = Z(b, ((0, 40), (.35, 45), (.62, 41), (1, 25)), ((0, 36), (.35, 40), (.62, 35), (1, 23)))
        plate(it, F, q, (lambda t, q=q, sg=sg: q + sg * line(*lo)(t)), z1 + .050, lambda s: z2 + .026 * max(0., (s - .52) / .48), cols=(.52,), rows=(.35, .62, .84), off=lambda s, t: .0085, relief=lambda s, t, wedge=wedge: wedge(s, .5) + curl(.016, .22, 1.3)(.5 + .5 * s, t), center=True, edges='br', bevel='r', bind=SB, name='chest_low', lip=.014, **LAC)
        plate(it, F, q, (lambda t, q=q, sg=sg: q + sg * line(*Z(b, ((0, 37), (.55, 51), (1, 47)), ((0, 34), (.55, 45), (1, 41))))(t)), lambda s, up=up: up - .022 * f * s ** 1.6, lambda s: z1 + .046 * f * max(0., (s - .30) / .70), cols=(.30, .66), rows=(.3, .6, .84), off=lambda s, t, q=q: .0135 - (.004 if q else .016) * (1 - soft(t / .45)), relief=lambda s, t, wedge=wedge: wedge(s, t) + curl(.012, .24, 1.8)(.5 + .5 * s, t), center=True, edges='br', bevel='r', bind=SB, name='chest_up', lip=.014, **LAC)
        pin(it, F, q + sg * Z(b, 40, 34), z1 + .062 * f, .0150, SB); pin(it, F, q + sg * Z(b, 19, 17), z2 + .038, .0150 + .012 * (not q), SB)
    for zc in Z(b, (1.178, 1.118), (1.192, 1.146)):      # two pinned straps close each side
        plate(it, H, 36, 146, lambda s, zc=zc: zc + .0125 * f - .012 * math.sin(math.pi * s), lambda s, zc=zc: zc - .0125 * f - .012 * math.sin(math.pi * s), cols=SP(7), rows=(.5,), off=.0065, rim='', bevel='tb', edges='tblr', th=.005, lip=.008, bind=SB, name='side_strap', ramp=BELT, **W)
        pin(it, H, 60, zc - .009, .0110, SB)
    cloak(it, b, f, C, CN, cb)
    d = (e - J).normalized(); L = (e - J).length; cut = .32 * L; wb, sb = cape_sleeve(b, vb, cb, J, d, cut); F = [fold(.42, .008 * f, 200, .06, .05), fold(.58, .011 * f, 30, .06, .05), fold(.72, .009 * f, 220, .05, .04)]
    tube(it, b, [('LeftArm', t) for t in (.32, .42, .52, .62, .70, .76)], 12, lambda i, a, u: (.012, .015, .017, .020, .022, .013)[i] * f + sum(q(a, u) for q in F[:1]) * soft(u * 6), 'sleeve', CLOTH, cap=Z(b, .064, .062), start=.5, bind=sb)
    tube(it, b, [('LeftArm', t) for t in (.62, .72, .82, .92)] + [('LeftForeArm', t) for t in (.0, .08, .18, .32, .50)], 12, lambda i, a, u: (.008, .010, .011, .011, .011, .009, .007, .005, .004)[i] * f + sum(q(a, u) for q in (fold(.30, .007 * f, 220, .07, .04), fold(.48, .008 * f, 30, .07, -.04))), 'undersleeve', DARK, cap=Z(b, .062, .060), bind=sb)
    for p in it.parts:
        if p['name'] == 'shirt': p['bind'] = wb; keep = [i for i, q in enumerate(p['f']) if not all((Vector((abs(p['v'][x].x), p['v'][x].y, p['v'][x].z)) - J).dot(d) > cut - .008 and abs(p['v'][x].x) > J.x - .05 for x in q)]; p['tone'] = [p['tone'][i] for i in keep]; p['f'] = [p['f'][i] for i in keep]
    join = seam(it, 'sleeve', 'shirt', J, d, cut, 12, wb); it.clear(A.covers(b, 'torso'), only=('shirt', 'sleeve', 'undersleeve')); under(it, 'shirt', H, hem - .09, Z(b, 1.285, 1.245), lambda a, z: hem + .03 < z < Z(b, 1.23, 1.19), share=.79, wide=1.5, reach=J.x + .008)
    for p in it.parts:          # the shoulder sits lower under the cape
        if p['name'] in ('shirt', 'sleeve'):
            for v in p['v']: q = Vector((abs(v.x), v.y, v.z)) - J; h = q.dot(d); r = q - d * h; v -= Vector((math.copysign(r.x, v.x * r.x), r.y, r.z)).normalized() * .012 * soft((abs(v.x) - J.x + .07) / .035) * (1 - soft((h - cut) / .055)) * soft((r.z + .02) / .025)
    gore(it, b, H, vb, CLOTH, Z(b, 1.225, 1.190), off=-.014, wide=Z(b, 1.07, 1.12), much=.7, covered=lambda a, z: hem + .01 < z < Z(b, 1.268, 1.224) + .100 * f * abs(math.cos(rad(a))) ** .9)
    N = lambda *n: [p for p in it.parts if p['name'] in n]; cp = N('cloak'); beneath(N('gore'), cp, gap=.050, edge=.012, deep=.060); beneath(N('shirt'), cp, gap=.042, edge=.012, deep=.050); beneath(N('vest'), cp, gap=.026, edge=.010, deep=.035); beneath(N('vest', 'side_strap'), N('chest_low', 'chest_up'), gap=.011, edge=.008, deep=.030); join(); return it

def cloak(it, b, f, C, CN, cb):
    if b.k == 0: r = [(1.42, .110, .088, .130, 2.1), (1.47, .099, .084, .128, 2.1), (1.525, .092, .083, .118, 2.1)]
    else: r = [(1.36, .094, .078, .098, 2.1), (1.41, .085, .078, .094, 2.1), (1.462, .080, .083, .090, 2.1)]
    t = Z(b, 1.508, 1.446); plate(it, Hull(r), 0, 180, curve((0, t - .040 * f), (.14, t - .028 * f), (.34, t - .008), (.6, t), (1, t + (.006, .026)[b.k])), t - .10 * f, cols=SP(8), rows=(.4,), off=lambda s, u: .003 + .005 * (1 - u), rim='', bevel='t', edges='t', th=.007, lip=.05, bind=b.weights, center=True, inside=2, paired=True, role='wrap', ramp=CLOTH, name='collar', smooth=66)
    def low(zf):
        def g(a):
            u, w = 0., 1.12
            for _ in range(24): m = (u + w) / 2; u, w = (m, w) if CN(a, m).z > zf(a) else (u, m)
            return u
        return line(*[(a, g(a)) for a in range(0, 361, 6)])
    A0 = 25.; d_ = lambda a: (a - A0 + 180) % 360 - 180; HP = .33; W = dict(role='wrap', both=False, bind=cb); EM = dict(ramp=EMBER, fill=('wrap', dict(ramp=CLOAK)), rim='b', rw=.0055, rise=.0004, rim_tone=0., bev=.003, th=.008)
    # everything runs together at the pin on the left collarbone: folds fan out from there over both shoulders
    fan = lambda a, h: sum(k * math.exp(-((h - HP - m * abs(d_(a)) / 100) / .050) ** 2) for m, k in ((.02, 1.), (.26, 1.), (-.20, .8))) * soft((abs(d_(a)) - 8) / 26) * (.86 + .14 * math.cos(rad(d_(a) * .8)))
    # second layer, pointed over the arms and behind
    zs = line(*Z(b, ((0, 1.330), (40, 1.320), (62, 1.262), (90, 1.212), (118, 1.252), (150, 1.298), (180, 1.222), (210, 1.298), (242, 1.252), (270, 1.222), (298, 1.262), (320, 1.320), (360, 1.330)), ((0, 1.290), (40, 1.285), (62, 1.252), (90, 1.224), (118, 1.246), (150, 1.272), (180, 1.212), (210, 1.272), (242, 1.246), (270, 1.224), (298, 1.252), (320, 1.285), (360, 1.290)))); g2 = low(zs); a2 = lambda s: 40 + 280 * s
    plate(it, CN, 40, 320, .30, lambda s: g2(a2(s)), cols=tuple((a - 40) / 280 for a in (48, 56, 64, 74, 82, 90, 98, 108, 120, 134, 148, 160, 170, 180, 190, 200, 212, 226, 240, 252, 262, 270, 278, 286, 296, 304, 312)), rows=(.3, .55, .80), off=lambda s, t: -.004 + .010 * soft((t - .3) / .6), relief=lambda s, t: curl(.008, .20, 0)(s, t), keep=True, edges='blr', lip=.02, name='cloak', smooth=58, **EM, **W)
    # the upper layer, gathered
    zu = line(*Z(b, ((0, 1.372), (25, 1.392), (50, 1.352), (90, 1.284), (120, 1.322), (152, 1.350), (180, 1.286), (208, 1.350), (240, 1.322), (270, 1.284), (310, 1.322), (340, 1.346), (360, 1.372)), ((0, 1.326), (25, 1.342), (50, 1.312), (90, 1.272), (120, 1.298), (152, 1.318), (180, 1.264), (208, 1.318), (240, 1.298), (270, 1.272), (310, 1.294), (340, 1.306), (360, 1.326)))); g1 = low(zu)
    plate(it, CN, 0, 360, .02, lambda s: g1(360 * s), cols=SP(30), rows=(.18, .34, .5, .66, .82), off=.019, relief=lambda s, t: (.020 + .016 * soft((abs(d_(360 * s)) - 60) / 60)) * f * fan(360 * s, mix(.02, g1(360 * s), t)) + curl(.007, .18, 0)(s, t), keep=True, edges='b', lip=.02, name='cloak', smooth=66, **EM, **W)
    m = lambda a: mix(HP - .13, -.05 - .03 * soft((abs(d_(a)) - 90) / 60), soft(abs(d_(a)) / 95)); w = lambda a: mix(.12, .22, soft(abs(d_(a)) / 60))
    plate(it, CN, A0 - 180, A0 + 180, lambda s: m(A0 - 180 + 360 * s), lambda s: m(A0 - 180 + 360 * s) + w(A0 - 180 + 360 * s), cols=SP(30), rows=(.12, .28, .46, .64, .80, .92), off=.020, relief=lambda s, u: f * .017 * math.sin(math.pi * clamp(u)) ** .75, keep=True, rim='', bevel='b', edges='tb', th=.008, lip=.014, ramp=CLOAK, name='cloak_fold', smooth=74, **W)
    # the six-sided pin stays with the chest
    c = CN(A0, HP, .034); n = normal(CN, A0, HP); x = n.cross(U).normalized(); y = n.cross(x); R = .031 * f; CH = {'Spine2': 1}
    cord(it, [c + (x * math.cos(q) + y * math.sin(q)) * R + n * .004 for q in [math.tau * i / 6 for i in range(6)]], .0058 * f, IRON, CH, 'pin', n=6, loop=True, up=lambda p: n); it.stud(c - n * .004, n, R * .96, .010, 6, 'metal', CH, False, ramp=HIDE)

def hands(b):
    it = new(b, 'Wedge Bracers', 'hands'); glove(it, b, DARK); J, e = b.J['LeftForeArm'], b.E['LeftForeArm']; d = (e - J).normalized(); L = (e - J).length; B = {'LeftForeArm': 1}; f = (1., .9)[b.k]
    V = Limb(b, ('LeftForeArm',), J, d, (1, 0, .3), ((.015, .014), (.05, .0135), (.10, .0115), (.15, .0095), (L - .02, .009)))
    plate(it, V, 0, 360, .016, L - .008, cols=SP(12), rows=(.35, .7), off=-.002, rim='', bevel='tb', edges='tb', lip=.02, th=.005, ramp=DARK, name='bracer', bind=B, role='wrap', smooth=62)
    # a long wedge with two flat faces, and a separate pointed plate over the elbow
    hw = line((0, 44), (.25, 54), (1, 38)); K = dict(both=True, bind=B, edges='tblr', bevel='tlr'); wd = lambda k: (lambda s, t: k * (1 - abs(2 * s - 1)))
    plate(it, V, lambda t: -hw(t), hw, .034 * f, lambda s: L - .052 * f + .010 * (1 - abs(2 * s - 1)), cols=(.5,), rows=(.30, .62, .84), off=.0085, relief=lambda s, t: wd(.011)(s, t) + curl(.006, .20)(s, t), name='arm_plate', lip=.012, **K, **LAC)
    ew = line((0, 5), (.45, 50), (.70, 58), (1, 40)); plate(it, V, lambda t: -ew(t), ew, -.070 * f, lambda s: .046 * f + .026 * f * (1 - abs(2 * s - 1)), cols=(.5,), rows=(.22, .45, .70, .88), off=lambda s, t: .0150 + .006 * (1 - soft(t / .4)), relief=lambda s, t: wd(.013)(s, t) * soft(t / .3) + curl(.007, .22)(s, t), name='elbow', lip=.012, **K, **LAC)
    for h in (.092 * f, L - .076 * f): slat(it, [V(a, h, .0055) for a in range(38, 323, 19)], [normal(V, a, h) for a in range(38, 323, 19)], .0095 * f, .0045, B, 'strap', role='wrap', ramp=BELT, smooth=62); pin(it, V, 66, h, .0095, B)
    plate(it, V, -50, 50, L - .044 * f, lambda s: L + .010 + .008 * (1 - abs(2 * s - 1)), cols=(.5,), rows=(.5, .8), off=.0085, relief=lambda s, t: wd(.007)(s, t) + curl(.005, .35)(s, t), name='wrist_plate', lip=.010, **K, **LAC)
    hh, ht = b.J['LeftHand'], b.E['LeftHand']; hl = (ht - hh).length; n = hand_frame(b)[2]; hb = tuple(q for q in set(b.dom) if q.startswith('LeftHand') and 'Thumb' not in q); M = Limb(b, hb, hh, ht - hh, n, [(q * hl, .0085) for q in (.05, .3, .6, .9)], second=(0, 1, 0), half=.012)
    plate(it, M, -44, 78, .08 * hl, lambda s: hl * (.44 + .12 * (1 - abs(2 * s - 1))), cols=(.5,), rows=(.4, .8), off=.0005, relief=lambda s, t: .004 * (1 - abs(2 * s - 1)), name='hand_plate', both=True, bind={'LeftHand': 1}, edges='tblr', bevel='tlr', lip=.008, **{**LAC, 'th': .006, 'rw': .005})
    V.tuck(it, 'glove', .0, L - .004, .006); it.clear(A.covers(b, 'hands'), .002, only=('glove',)); return it

def hip_hull(b):
    if b.k == 0: r = [(.60, .226, .168, .208, 2.3), (.70, .222, .164, .204, 2.3), (.80, .210, .155, .196, 2.3), (.89, .193, .143, .176, 2.3), (.96, .165, .131, .148, 2.3), (1.02, .148, .126, .124, 2.3), (1.07, .143, .124, .113, 2.3)]
    else: r = [(.62, .224, .158, .198, 2.3), (.73, .220, .153, .195, 2.3), (.83, .210, .142, .188, 2.3), (.93, .190, .125, .165, 2.25), (1.00, .155, .111, .128, 2.2), (1.06, .127, .109, .095, 2.2), (1.11, .121, .108, .085, 2.2)]
    return Hull(r)

def knees(it, b, f):
    """A six-sided cap with a flat top face, on one strap."""
    J, hip, ank = b.J['LeftLeg'], b.J['LeftUpLeg'], b.J['LeftFoot']; up = (J - hip).normalized(); BO = ('LeftUpLeg', 'LeftLeg'); KN = {'LeftLeg': 1}; TH = {'LeftUpLeg': 1}
    K = Limb(b, BO, J, up, (0, -1, 0), ((-.12, .014, 2.1), (-.09, .015, 2.1), (-.07, .016, 2.1), (-.03, .018, 2.1), (.0, .020, 2.1), (.03, .020, 2.1), (.07, .020, 2.1)), (1, 0, 0)); it.kneecap = K; hz = lambda z: J.z - z; zt, zb = Z(b, .602, .620), Z(b, .452, .466); zm = (zt + zb) / 2
    face = lambda s, t: .020 * min(1., 2.1 * min(1 - abs(2 * s - 1), 1.15 * (1 - abs(2 * t - 1))))
    plate(it, K, line((0, -30), (.5, -62), (1, -26)), line((0, 30), (.5, 62), (1, 26)), hz(zt), lambda s: hz(zb) - .010 * abs(2 * s - 1), cols=(.26, .74), rows=(.24, .5, .76), off=.013, relief=lambda s, t: face(s, t) + curl(.004, .15)(s, t), edges='tblr', bevel='tlr', bind=KN, name='knee', lip=.02, **{**LAC, 'smooth': 12})
    plate(it, K, 50, 310, hz(zm + .013), hz(zm - .015), cols=(.14, .32, .5, .68, .86), rows=(), off=.002, rim='', edges='tb', lip=.006, bind=TH, role='wrap', ramp=BELT, name='strap', smooth=60)

def legs(b):
    it = new(b, 'Curled Hip Plates', 'legs'); trousers(it, low=-.002, ramp=PANTS); H = hip_hull(b); f = (1., .97)[b.k]; HP = {'Hips': 1}; belt = Z(b, 1.066, 1.110); bb = belt - .046; W = dict(role='wrap', smooth=64); inner = dict(inside=2, paired=True)
    BT = lambda v: (lambda w: {'Spine': w, 'Hips': 1 - w} if 0 < w < 1 else {'Spine': 1} if w else HP)(1 - soft((v.y + .03) / .12))
    fw = lambda v: soft((-v.y - .01) / .07); B = lambda v: (lambda w, x: {n: y for n, y in {'LeftUpLeg': w * x, 'RightUpLeg': w * (1 - x), 'Hips': 1 - w}.items() if y > 1e-4})(mix(.90, 1., fw(v)) * soft((bb + mix(-.01, .01, fw(v)) - v.z) / mix(.21, .15, fw(v))), clamp(.5 + v.x / mix(.18, .15, fw(v))))
    sink = lambda t, d, l: -d * (1 - soft(t * l / .05))       # every layer goes in under the belt over the same 5 cm
    M = lambda v: (lambda w, x: {n: y for n, y in {'LeftUpLeg': w * x, 'RightUpLeg': w * (1 - x), 'Hips': 1 - w}.items() if y > 1e-4})(mix(.90, 1., fw(v)) * soft((bb + mix(-.01, .01, fw(v)) - v.z) / mix(.21, .15, fw(v))), clamp(.5 + v.x / .28))      # the middle shares both thighs, so the bands stay flat when one leg moves
    def MC(v):          # the hanging cloth goes with the thighs, or a raised or swung leg comes through it
        w = .97 * soft((bb - .01 - v.z) / mix(.21, .15, fw(v))); x = clamp(.5 + v.x / .13); return {n: q for n, q in {'LeftUpLeg': w * x, 'RightUpLeg': w * (1 - x), 'Hips': 1 - w}.items() if q > 1e-4}
    # olive cloth in the middle, front and back
    q = 180; plate(it, H, q - 25, q + 25, bb + .010, Z(b, .770, .800), cols=SP(8), rows=SP(6), off=lambda s, t: -.010 + sink(t, .008, .3) + .003 * math.sin(math.pi * 4 * s) * t + .018 * soft((t - .25) / .5), rim='', bevel='blr', edges='blr', th=.005, lip=.02, bind=MC, both=False, ramp=CLOTH, name='cloth', **W)
    def MF(v): w = soft((bb + .01 - v.z) / .15); x = clamp(.5 + v.x / Z(b, .26, .19)); return {n: q for n, q in {'LeftUpLeg': w * x, 'RightUpLeg': w * (1 - x), 'Hips': 1 - w}.items() if q > 1e-4}
    # in front long enough to lie over a raised thigh; a short one turns up behind the belt with it
    plate(it, H, Z(b, -33, -28), Z(b, 33, 28), bb + .010, lambda s: Z(b, .690, .716) + .016 * abs(2 * s - 1), cols=SP(10), rows=SP(8), off=lambda s, t: .002 + sink(t, .018, .3) + .038 * soft(t / .8) + .003 * math.sin(math.pi * 4 * s) * t, rim='', bevel='blr', edges='blr', th=.005, lip=.02, bind=MF, both=False, ramp=CLOTH, name='cloth', **W)
    # three plates on each hip, the upper over the lower. Their inner corners are cut on a slant and each curls by its own amount
    for i, (zl, o, a_, ck, ct) in enumerate(((Z(b, .730, .760), .000, 24, .007, .110), (Z(b, .850, .885), .0140, 27, .010, .070), (Z(b, .955, .998), .0280, 31, .008, .045))):
        z0, z1_ = bb + .010, 180 - a_ - 3; lo = line((0, zl + ct), (.17, zl + .006), (.5, zl - .006), (.83, zl + .006), (1, zl + ct * .8))
        plate(it, H, lambda t, a_=a_: a_ + 7 * t, lambda t, z1_=z1_: z1_ - 6 * t, z0, lo, cols=(.17, .5, .83), rows=((.12, .35, .60, .84), (.18, .5, .80), (.30, .74))[i], off=lambda s, t, o=o, i=i: o + sink(t, .010 + .0085 * i, (.32, .19, .08)[i]) + .004 * t, relief=lambda s, t, ck=ck: curl(ck, .24, .5)(s, t) + .003 * (1 - abs(2 * s - 1)), edges='blr', bevel='lr', bind=B, name='hip_plate', lip=.016, **inner, **LAC)
        pin(it, H, a_ + 13, zl + ct * .60 + .014, o + .0145, B)
    zc = (belt + bb) / 2; plate(it, H, 0, 180, belt, bb, cols=SP(10), rows=(.5,), off=.022, rim='', bevel='tb', edges='tb', lip=.014, th=.009, bw=.006, bd=.0025, bind=BT, center=True, ramp=BELT, name='belt', **W); buckle(it, H, 0, zc, {'Spine': 1}, IRON, .029, .031, .0305, r=.0056, dn=-1, both=False)
    # full trousers with soft folds above the boot
    F = [fold(.52, .008, 60, .08, .05), fold(.68, .012, 100, .060, .05), fold(.83, .016, 60, .055, -.05)]; st = [('LeftUpLeg', t) for t in (.24, .33, .42, .52, .62, .71, .79, .87, .94)] + [('LeftLeg', t) for t in (.0, .055, .11, .165, .23)]
    tube(it, b, st, 16, lambda i, a, u: .0035 + .0055 * soft(u / .34) + .006 * soft((u - .3) / .4) + .7 * sum(q(a, u) for q in F) - .010 * soft((u - .84) / .16), 'leg', PANTS, ref=(-1, 0, 0), cap=.13, minx=.004)
    kz = b.J['LeftLeg'].z; Limb(b, ('LeftLeg',), b.J['LeftLeg'], (b.J['LeftFoot'] - b.J['LeftLeg']).normalized(), (0, -1, 0), ((.03, .010), (.12, .009), (.30, .008)), (1, 0, 0), half=.022).tuck(it, 'trousers', .13, .60, .012)
    for p in it.parts:
        if p['name'] == 'trousers': keep = [i for i, q in enumerate(p['f']) if not kz - .06 < sum(p['v'][x].z for x in q) / len(q) < kz + .232]; p['tone'] = [p['tone'][i] for i in keep]; p['f'] = [p['f'][i] for i in keep]
    knees(it, b, f)
    it.clear(A.covers(b, 'legs'), only=('trousers', 'leg')); under(it, 'trousers', H, Z(b, .76, .79), 1.2, lambda a, z: False, share=.86, wide=1.5)
    def tb(v):          # near the belt the trousers move with the coat
        t = soft((v.z - Z(b, .74, .77)) / .10); o = {n: x * (1 - t) for n, x in b.weights(v).items()}
        for n, x in B(v).items(): o[n] = o.get(n, 0) + x * t
        return o
    for p in it.parts:
        if p['name'] in ('trousers', 'leg'): p['bind'] = tb
    it.kneecap.tuck(it, 'leg', -.10, .10, .016); return it

def feet(b):
    it = new(b, 'Shin Plates', 'feet'); J, ank = b.J['LeftLeg'], b.J['LeftFoot']; dn = (ank - J).normalized(); L = (ank - J).length; KN = {'LeftLeg': 1}; f = (1., .94)[b.k]; F, N, hz, arch = shoe(it, b, DARK, SOLE, Z(b, .175, .173), finish=True, nose=True, grow=.0095, clean=True); hs = lambda z: (J.z - z) / -dn.z
    G = Limb(b, ('LeftLeg',), J, dn, (0, -1, 0), ((.03, .013), (.07, .013), (.12, .013), (.18, .013), (.24, .0125), (.30, .012), (L - .075, .0115)), (1, 0, 0), half=.022); k = dict(bind=KN, role='wrap', smooth=62)
    plate(it, G, 180, 540, hs(Z(b, .415, .428)), hs(Z(b, .142, .140)), cols=SP(16), rows=(.15, .3, .45, .6, .75, .9), off=lambda s, t: .001 + .005 * soft((t - .85) / .15), rim='', bevel='b', edges='tb', th=.007, lip=.03, name='shaft', ramp=DARK, **k)
    # one flat-fronted shin plate, open leather behind, two pinned straps and a pointed ankle plate
    w = line((0, 54), (.18, 58), (.6, 46), (1, 38)); face = lambda s, t: .010 * min(1., 2.6 * (1 - abs(2 * s - 1)))
    plate(it, G, lambda t: -w(t), w, lambda s: hs(Z(b, .392, .404)) - .010 * f * (1 - abs(2 * s - 1)), hs(Z(b, .190, .193)), cols=(.27, .73), rows=(.14, .45, .74, .90), off=lambda s, t: .0045 + .006 * soft((.16 - t) / .16), relief=lambda s, t: face(s, t) + curl(.006, .14)(s, t), edges='tblr', bevel='tlr', bind=KN, name='shin_plate', lip=.014, **LAC)
    for z in (Z(b, .352, .362), Z(b, .232, .236)): slat(it, [G(48 + 264 * i / 14, hs(z), .0050) for i in range(15)], [normal(G, 48 + 264 * i / 14, hs(z)) for i in range(15)], .0120 * f, .0050, KN, 'strap', role='wrap', ramp=BELT, smooth=62); pin(it, G, 70, hs(z), .0095, KN)
    aw = line((0, 40), (.4, 62), (1, 8)); plate(it, G, lambda t: -aw(t), aw, hs(Z(b, .214, .216)), hs(Z(b, .128, .126)), cols=(.5,), rows=(.4, .72, .88), off=.0110, relief=lambda s, t: .006 * (1 - abs(2 * s - 1)) + curl(.005, .25)(s, t), edges='tblr', bevel='tlr', bind=KN, name='ankle_plate', lip=.010, **LAC)
    return it

def head(b):
    it = new(b, 'Hood', 'head'); HD = {'Head': 1}; f = (1., .98)[b.k]; pt = Z(b, 1.734, 1.690); cy = Z(b, .006, -.016); z = lambda m: pt - (Z(b, 1.745, 1.742) - m) * (1., .985)[b.k]
    # boiled leather in flat faces like the plates: it stands out wide at the bottom, runs straight up to the point, and its rim curls outward
    r = [(z(1.455), Z(b, .150, .141), Z(b, .100, .086), Z(b, .150, .136), 1.8), (z(1.480), Z(b, .152, .144), Z(b, .110, .099), Z(b, .148, .134), 1.8), (z(1.510), Z(b, .148, .142), .120, Z(b, .150, .138), 1.8), (z(1.55), .141, .128, .152, 2.0), (z(1.60), .121, .136, .143, 1.95), (z(1.64), Z(b, .101, .105), .137, .126, 1.9), (z(1.675), Z(b, .078, .089), .127, .104, 1.85), (z(1.704), Z(b, .052, .065), .094, .078, 1.85), (z(1.728), .027, .048, .040, 1.9), (pt, .003, .006, .008, 1.9)]
    r = [(h, w * f, a * f, c * f, q) for h, w, a, c, q in r]; S = Norm(Hull(r, lambda x, y, h: Vector((x, cy - y, h))), lambda p: Vector((0, cy, min(p.z - .001, z(1.60)))), dh=.004); ap = z(1.680); bo = z(1.455)
    op = curve((bo, 60), (z(1.480), 66), (z(1.510), 68), (z(1.55), 62), (z(1.60), 48), (z(1.64), 31), (z(1.662), 17), (ap, 0)); A0 = lambda h: op(h) if h < ap else 0.; hh = lambda t: mix(pt, bo, t); T = tuple((pt - z(q)) / (pt - bo) for q in (1.720, 1.702, 1.6801, 1.664, 1.64, 1.61, 1.58, 1.545, 1.510, 1.480))
    plate(it, S, 180, lambda t: A0(hh(t)), pt, lambda s: mix(z(1.450), bo, soft((s - .30) / .5)), cols=(.05, .30, .62, .84, .93), rows=T, off=.004, relief=lambda s, t: .008 * soft((s - .88) / .12) * soft((t - .30) / .2), keep=True, rim='', edges='b', th=.008, lip=.012, bind=HD, center=True, role='wrap', ramp=CLOAK, smooth=15, name='hood')
    close_crown(it, 'hood', Vector((0, cy, pt + .003)), .014)
    cord(it, [S(180, h, .004) for h in (z(1.722), z(1.702), z(1.675), z(1.64), z(1.60), z(1.55), z(1.51), z(1.474))], .0034, CLOAK, HD, 'hood_seam', n=5, up=lambda p: p - Vector((0, cy, z(1.60))), tone=.12)
    hs = [bo, z(1.466), z(1.482), z(1.510), z(1.535), z(1.565), z(1.60), z(1.63), z(1.652), z(1.668), z(1.6799)]; P = [S(A0(h), h, .012 * soft((z(1.70) - h) / .05) + .002) for h in hs]; P[-1].x = 0; Q = P + [Vector((-p.x, p.y, p.z)) for p in P[-2::-1]]; cord(it, Q, .0060 * f, EMBER, HD, 'hood_rim', n=7, up=lambda p: p - Vector((0, cy, p.z)))
    m = len(Q); hl = curve((bo, 98), (z(1.505), 98), (z(1.55), 92), (z(1.60), 78), (z(1.64), 56), (z(1.663), 34), (ap, 0))      # dark lining back to the hairline, and behind the jaw
    def skin(a, h): o = Vector((0, Z(b, -.004, -.028), h)); d = Vector((math.sin(rad(a)), -math.cos(rad(a)), .0)); x = b.ray(o, d) or .08; return o + d * (min(x, .1) + .005)
    I = [skin(hl(h), min(h, z(1.655))) for h in hs]; I[-1].x = 0; I = I + [Vector((-p.x, p.y, p.z)) for p in I[-2::-1]]; rows = [Q, [p.lerp(i, .5) + (p - Vector((0, cy, p.z))).normalized() * -.006 for p, i in zip(Q, I)], I]; ln = dict(ramp=INK, closed=False, name='lining', smooth=80)
    it.put([p for w in rows for p in w], [[k * m + i, k * m + i + 1, (k + 1) * m + i + 1, (k + 1) * m + i] for k in (0, 1) for i in range(m - 1)], 'wrap', HD, lambda p: Vector((0, cy - .5, p.z)) - p + Vector((-p.x * 2, 0, 0)), False, **ln)
    n = 13; B = [[S(mix(op(h), 360 - op(h), j / n), h, -.010) for j in range(n + 1)] for h in (z(1.480), z(1.53), z(1.57), z(1.62))]; it.put([p for w in B for p in w], [[k * (n + 1) + j, k * (n + 1) + j + 1, (k + 1) * (n + 1) + j + 1, (k + 1) * (n + 1) + j] for k in range(3) for j in range(n)], 'wrap', HD, lambda p: Vector((0, cy, p.z)) - p, False, **ln); return it

A.SETS['emberhide'] = dict(torso=torso, hands=hands, legs=legs, feet=feet, head=head)
