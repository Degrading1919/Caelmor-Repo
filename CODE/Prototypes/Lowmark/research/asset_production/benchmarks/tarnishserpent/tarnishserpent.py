# Tarnish serpent: wide belly plates stacked across the body, over heavy hide. Reference: benchmarks/references/Ranged/06 Tarnish serpent.png, build brief: benchmarks/briefs/ranged/06_TARNISH_SERPENT.md.
# What makes it its own: few, broad, nearly straight horizontal bands with blunt square ends down the chest, the stomach and the skirt; the widest belt; shoulders and skirt equally broad.
import armour as A, wear
from wear import Worn, shirt, trousers
from plates import *
from plate import close_crown, Hull, Limb, under, plate, curve, line, soft, clamp, mix, gore, seat
from hide import Norm, Cape, beneath, tube, fold, cord, strap, shoe, seam
from slab import slat, normal, rivet
from drape import cape_bind, cape_sleeve
from fur import buckle
HORN = ('#33301a', '#605a34', '#8a824f', '#b9b07c'); HIDE = ('#262513', '#444326', '#605e39', '#858257'); CLOTH = ('#1c1f12', '#333821', '#4a5032', '#697050'); DARK = ('#1b120d', '#32231a', '#4a3527', '#694e3b'); PANTS = ('#19120e', '#2b201a', '#3e3027', '#584539')
BELT = ('#2a120c', '#532419', '#773929', '#a1604a'); BRASS = ('#46371c', '#76602f', '#a08748', '#cdb679'); SOLE = ('#1c110b', '#352116', '#523624', '#735038'); INK = ('#0c0b07', '#14140d', '#1f2015', '#2f3122')
new = lambda b, n, slot: Worn(b, 'x', 'Tarnish Serpent ' + n, slot, 'steel', 9000, metal=HORN); Z = lambda b, m, f: (m, f)[b.k]; rad = math.radians; SP = lambda n: tuple(i / n for i in range(1, n)); U = Vector((0, 0, 1))
SCUTE = dict(rim='', bw=.0030, bd=.0014, th=.0085, smooth=44, role='wrap', ramp=HORN)      # a belly plate: one firm layer, slightly curved, with a crisp blunt edge and no rim
belly = lambda k: (lambda s, t: .30 * k * math.sin(math.pi * clamp(t, .02, .98)) ** .7 * (1 - .5 * abs(2 * s - 1) ** 3))       # it bulges softly like horn
blunt = lambda z, dip=.008, r=.016: (lambda s: z + r * max(0., (abs(2 * s - 1) - .86) / .14) ** 2 - dip * (1 - abs(2 * s - 1)))      # a nearly straight lower edge with rounded corners

C_FRONT = ([(.104, 1.432), (.142, 1.388), (.176, 1.342), (.199, 1.300), (.210, 1.262), (.214, 1.215)], [(.088, 1.380), (.124, 1.340), (.164, 1.298), (.186, 1.264), (.193, 1.236), (.192, 1.200)])
C_BACK = ([(.066, 1.496), (.092, 1.456), (.120, 1.398), (.142, 1.325), (.152, 1.255), (.156, 1.175)], [(.040, 1.442), (.062, 1.406), (.081, 1.351), (.097, 1.293), (.105, 1.242), (.108, 1.185)])
def cape(b):
    if b.k == 0: return Cape([(.088, 1.480), (.146, 1.472), (.208, 1.460), (.262, 1.424), (.306, 1.356), (.364, 1.232)], [(.104, 1.432), (.142, 1.388), (.176, 1.342), (.199, 1.300), (.210, 1.262), (.214, 1.215)], [(.066, 1.496), (.092, 1.456), (.120, 1.398), (.142, 1.325), (.152, 1.255), (.156, 1.175)], .060)
    return Cape([(.076, 1.426), (.121, 1.415), (.174, 1.402), (.220, 1.368), (.259, 1.315), (.312, 1.228)], [(.088, 1.380), (.124, 1.340), (.164, 1.298), (.186, 1.264), (.193, 1.236), (.192, 1.200)], [(.040, 1.442), (.062, 1.406), (.081, 1.351), (.097, 1.293), (.105, 1.242), (.108, 1.185)], .045)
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
    it = new(b, 'Belly Plates', 'torso'); f = (1., .9)[b.k]; shirt(it, ramp=CLOTH, hem=.028, collar=.004); H = trunk_hull(b); hem = Z(b, 1.032, 1.076); C = cape(b); CN = Norm(C); J, e = b.J['LeftArm'], b.E['LeftArm']; cb0 = cape_bind(b, C, arm=.66, back=.62, start=.125); vb = calm(b); W = dict(role='wrap', smooth=62)
    SB = lambda v: (lambda w: {n: x for n, x in {'Spine1': 1 - w, 'Spine2': w}.items() if x > 1e-4})(soft((v.z - hem) / .27))      # the plates bend with the back only, spread over the whole height
    def cb(p):      # along the spine the cloth stays with the chest
        t = (1 - soft((abs(p.x) - .055) / .075)) * soft((p.y - C.cy) / .05); o = {n: x * (1 - t) for n, x in cb0(p).items()}; o['Spine2'] = o.get('Spine2', 0) + t; return {n: x for n, x in o.items() if x > 1e-4}
    tp, ny = b.cut['neck'] + .006, b.J['Neck'].y
    for p in it.parts:
        for v in p['v']:
            if abs(v.z - tp) < .002 and v.y > ny - .06: v.z += .050 * soft((v.y - ny + .06) / .10); v.y += .003
    # hide vest underneath, then three belly plates in front and three behind, each lying over the next one down
    top = lambda a: Z(b, 1.285, 1.240) + .120 * f * abs(math.cos(rad(a))) ** .9; z1, z2 = Z(b, (1.222, 1.158), (1.232, 1.182)); z3 = Z(b, 1.055, 1.098)
    for q, sg in ((0, 1), (180, -1)):
        plate(it, H, q, q + sg * 93, lambda s: top(93 * s) - (.050 * f * (1 - soft(s / .6)) if q else 0), hem, cols=SP(8), rows=SP(7), off=.004, rim='', bevel='', edges='b', th=.005, lip=.012, bind=SB, center=True, name='vest', ramp=HIDE, **W)
        up = top(0) - (.020 * f if q else .012)
        for w0, w1, t_, z, o0, o1, k_, nm in ((36, 32, z2 + .012, z3, .0070, .0145, .0050, 'band3'), (42, 37, z1 + .012, z2, .0085, .0185, .0055, 'band2'), (47, 50, up, z1, .0100, .0225, .0065, 'chest')):
            hw = (lambda t, w0=w0, w1=w1: q + sg * mix(w0, w1, t)) if nm != 'chest' else (lambda t: q + sg * curve(*Z(b, ((0, 38), (.45, 52), (.8, 51), (1, 47)), ((0, 35), (.45, 46), (.8, 45), (1, 42))))(t))
            plate(it, H, q, hw, lambda s, t_=t_, nm=nm: t_ - (0. if nm != 'chest' else .022 * f * s ** 1.6), lambda s, z=z: blunt(z)(.5 + .5 * s), cols=(.2, .4, .6, .78, .92), rows=(.16, .34, .52, .70, .86), off=lambda s, t, o0=o0, o1=o1, nm=nm: mix(o0, o1, soft(t / .8)) * (1 - .25 * (nm == 'chest') * soft((s - .7) / .3)) - (.004 if q else .016) * (nm == 'chest') * (1 - soft(t / .45)), relief=lambda s, t, k_=k_: belly(k_)(.5 + .5 * s, t), keep=True, bevel='br', edges='tbr', bind=SB, center=True, name=nm, lip=.014, **SCUTE)
    # two wide plates over each shoulder, almost flat like a roof, square at both ends, the upper clearly stepped over the lower. They hang from under the cloth
    def roof(sd): return Norm(Cape(sd, C_FRONT[b.k], C_BACK[b.k], Z(b, .060, .045)))
    def low(R, z):
        def g(a):
            u, w = 0., 1.25
            for _ in range(24): m = (u + w) / 2; u, w = (m, w) if R(a, m).z > z else (u, m)
            return u
        return line(*[(a, g(a)) for a in range(20, 165, 5)])
    R1 = roof(Z(b, [(.088, 1.486), (.150, 1.481), (.214, 1.468), (.272, 1.436), (.330, 1.386), (.392, 1.322)], [(.076, 1.432), (.124, 1.424), (.178, 1.410), (.226, 1.382), (.278, 1.340), (.332, 1.286)])); R2 = roof(Z(b, [(.088, 1.478), (.146, 1.470), (.208, 1.456), (.262, 1.418), (.314, 1.342), (.372, 1.240)], [(.076, 1.424), (.121, 1.413), (.174, 1.398), (.220, 1.364), (.264, 1.308), (.318, 1.226)]))
    for R, a0, a1, zl, h0, nm in ((R2, 56, 132, Z(b, 1.225, 1.216), .56, 'pauldron2'), (R1, 48, 139, Z(b, 1.328, 1.292), .22, 'pauldron1')):
        g = low(R, zl); an = lambda s, a0=a0, a1=a1: mix(a0, a1, s); hb = lambda s, g=g: g(an(s)) - .030 * max(0., (abs(2 * s - 1) - .88) / .12) ** 2
        plate(it, R, a0, a1, h0, hb, cols=(.06, .16, .33, .5, .67, .84, .94), rows=(.2, .45, .7, .9), off=lambda s, t, nm=nm: .006 - (.024 * (1 - soft((t - .20) / .24)) if nm == 'pauldron1' else 0), edges='blr', bevel='blr', bind=cb, name=nm, lip=.022, **SCUTE)
    cowl(it, b, f, C, CN, cb)
    # a short square strap on each side holds the chest plate; it is pinned on the plate and runs up under the cloth
    P = [(26 - 3 * t, mix(Z(b, 1.292, 1.264), top(24) - .006, t)) for t in [i / 5 for i in range(6)]]; o = (.0225, .0225, .0205, .0165, .0125, .0100); slat(it, [H(a, h, o[i]) for i, (a, h) in enumerate(P)], [normal(H, a, h) for a, h in P], .0165 * f, .0055, SB, 'tab', role='wrap', ramp=BELT, bev=.002, smooth=50); rivet(it, H, 25.6, P[0][1] + .013, .0275, SB, r=.0070, k=.0040, ramp=BRASS)
    d = (e - J).normalized(); L = (e - J).length; cut = .32 * L; wb, sb = cape_sleeve(b, vb, cb, J, d, cut); F = [fold(.42, .008 * f, 200, .06, .05), fold(.58, .011 * f, 30, .06, .05), fold(.72, .009 * f, 220, .05, .04)]
    tube(it, b, [('LeftArm', t) for t in (.32, .42, .52, .62, .72, .82, .92)] + [('LeftForeArm', t) for t in (.0, .08, .18, .32, .50)], 12, lambda i, a, u: (.011, .013, .015, .017, .017, .016, .015, .014, .012, .009, .006, .004)[i] * f + sum(q(a, u) for q in F) * soft(u * 6), 'sleeve', CLOTH, cap=Z(b, .064, .062), start=.5, bind=sb)
    for p in it.parts:
        if p['name'] == 'shirt': p['bind'] = wb; keep = [i for i, q in enumerate(p['f']) if not all((Vector((abs(p['v'][x].x), p['v'][x].y, p['v'][x].z)) - J).dot(d) > cut - .008 and abs(p['v'][x].x) > J.x - .05 for x in q)]; p['tone'] = [p['tone'][i] for i in keep]; p['f'] = [p['f'][i] for i in keep]
    join = seam(it, 'sleeve', 'shirt', J, d, cut, 12, wb); it.clear(A.covers(b, 'torso'), only=('shirt', 'sleeve')); under(it, 'shirt', H, hem - .09, Z(b, 1.285, 1.245), lambda a, z: hem + .03 < z < Z(b, 1.23, 1.19), share=.79, wide=1.5, reach=J.x + .008)
    for p in it.parts:          # the shoulder sits lower under the cape
        if p['name'] in ('shirt', 'sleeve'):
            for v in p['v']: q = Vector((abs(v.x), v.y, v.z)) - J; h = q.dot(d); r = q - d * h; v -= Vector((math.copysign(r.x, v.x * r.x), r.y, r.z)).normalized() * .012 * soft((abs(v.x) - J.x + .07) / .035) * (1 - soft((h - cut) / .055)) * soft((r.z + .02) / .025)
    gore(it, b, H, vb, CLOTH, Z(b, 1.225, 1.190), off=-.014, wide=Z(b, 1.07, 1.12), much=.7, covered=lambda a, z: hem + .01 < z < Z(b, 1.268, 1.224) + .100 * f * abs(math.cos(rad(a))) ** .9)
    N = lambda *n: [p for p in it.parts if p['name'] in n]; cp = N('cowl', 'pauldron1'); beneath(N('gore'), cp, gap=.050, edge=.012, deep=.060); beneath(N('shirt'), cp, gap=.042, edge=.012, deep=.050); beneath(N('vest'), cp, gap=.026, edge=.010, deep=.035); join(); return it

def cowl(it, b, f, C, CN, cb):
    if b.k == 0: r = [(1.42, .110, .088, .130, 2.1), (1.47, .101, .086, .130, 2.1), (1.525, .096, .086, .122, 2.1)]
    else: r = [(1.36, .094, .078, .098, 2.1), (1.41, .087, .080, .096, 2.1), (1.462, .084, .086, .094, 2.1)]
    t = Z(b, 1.512, 1.450); plate(it, Hull(r), 0, 180, curve((0, t - .050 * f), (.14, t - .036 * f), (.34, t - .010), (.6, t), (1, t + (.006, .026)[b.k])), t - .10 * f, cols=SP(8), rows=(.4,), off=lambda s, u: .004 + .006 * (1 - u), rim='', bevel='t', edges='t', th=.008, lip=.05, bind=b.weights, center=True, inside=2, paired=True, role='wrap', ramp=CLOTH, name='cowl_inner', smooth=66)
    # heavy cloth folded round the shoulders: a wide lower layer, and a thick fold over it that dips in front
    g_ = lambda a: min(a, 360 - a); dip = lambda a, w: math.exp(-(g_(a) / w) ** 2)
    hem = lambda a: .47 + .02 * dip(a, 24) - .05 * math.exp(-((g_(a) - 62) / 22) ** 2) + .08 * math.exp(-((g_(a) - 180) / 34) ** 2); a_ = lambda s: 360 * s
    fo = lambda s, u: .012 + .008 * math.sin(math.pi * clamp(u * 1.0)) ; rl = lambda s, u: f * soft(u / .25) * (.009 * math.exp(-((u - .55 - .10 * math.cos(rad(a_(s)))) / .13) ** 2) + .006 * math.exp(-((u - .84) / .10) ** 2))
    plate(it, CN, 0, 360, .02, lambda s: hem(a_(s)), cols=SP(28), rows=(.18, .36, .5, .62, .75, .88), off=fo, relief=rl, keep=True, rim='', bevel='b', edges='b', th=.008, lip=.016, bind=cb, both=False, role='wrap', ramp=CLOTH, name='cowl', smooth=74)
    m = lambda a: -.06 + .27 * dip(a, 34) + .02 * math.sin(rad(2 * a)); w = lambda a: .24 - .04 * dip(a, 30)
    plate(it, CN, 0, 360, lambda s: m(a_(s)), lambda s: m(a_(s)) + w(a_(s)), cols=SP(28), rows=(.12, .28, .46, .64, .80, .92), off=.018, relief=lambda s, u: f * (.018 * math.sin(math.pi * clamp(u)) ** .75 + .005 * math.exp(-((u - .62 + .12 * math.sin(rad(a_(s) * 1.5))) / .10) ** 2)), keep=True, rim='', bevel='b', edges='tb', th=.008, lip=.014, bind=cb, both=False, role='wrap', ramp=CLOTH, name='cowl_fold', smooth=74)

def hands(b):
    it = new(b, 'Wrapped Bracers', 'hands'); glove(it, b, DARK); J, e = b.J['LeftForeArm'], b.E['LeftForeArm']; d = (e - J).normalized(); L = (e - J).length; B = {'LeftForeArm': 1}; f = (1., .9)[b.k]
    V = Limb(b, ('LeftForeArm',), J, d, (1, 0, .3), ((.015, .014), (.05, .0135), (.10, .0115), (.15, .0095), (L - .02, .009)))
    plate(it, V, 0, 360, .012, L - .008, cols=SP(12), rows=(.35, .7), off=-.002, rim='', bevel='tb', edges='tb', lip=.02, th=.005, ramp=DARK, name='bracer', bind=B, role='wrap', smooth=62)
    for i in range(5): h = mix(.030 * f, L - .055 * f, i / 4); plate(it, V, 0, 360, lambda s, h=h: h - .017 * f + .010 * f * math.sin(math.tau * s), lambda s, h=h: h + .019 * f + .010 * f * math.sin(math.tau * s), cols=SP(12), rows=(.5,), off=lambda s, t: .001 + .0035 * t, rim='', bevel='b', edges='b', lip=0, th=.004, ramp=DARK, name='wrap', bind=B, role='wrap', smooth=62, tone=.05 * (i % 2))
    hw = curve((0, 58), (.2, 62), (1, 40)); S_ = {**SCUTE, 'th': .008, 'bw': .0065}
    plate(it, V, lambda t: -hw(t), hw, lambda s: -.006 - .022 * f * s, lambda s: L - .070 * f + .006 * s, cols=(.12, .3, .5, .7, .88), rows=(.15, .35, .55, .75, .9), off=lambda s, t: .0095 + .006 * (1 - soft(t / .3)), relief=lambda s, t: .005 * (1 - (2 * s - 1) ** 2), keep=True, bevel='tblr', edges='tblr', bind=B, name='arm_plate', lip=.012, **S_)
    plate(it, V, -52, 52, L - .058 * f, L + .004, cols=(.15, .38, .62, .85), rows=(.5,), off=lambda s, t: .0085 + .004 * t, relief=belly(.003), keep=True, bevel='tblr', edges='tblr', bind=B, name='wrist_plate', lip=.010, **S_)
    hh, ht = b.J['LeftHand'], b.E['LeftHand']; hl = (ht - hh).length; n = hand_frame(b)[2]; hb = tuple(q for q in set(b.dom) if q.startswith('LeftHand') and 'Thumb' not in q); M = Limb(b, hb, hh, ht - hh, n, [(q * hl, .0085) for q in (.05, .3, .6, .9)], second=(0, 1, 0), half=.012)
    plate(it, M, -46, 80, .05 * hl, lambda s: hl * (.52 - .10 * abs(2 * s - 1) ** 3), cols=SP(6), rows=(.35, .7), off=.0005, relief=belly(.002), keep=True, bevel='tblr', edges='tblr', bind={'LeftHand': 1}, name='hand_plate', lip=.008, **{**S_, 'th': .006, 'bw': .005})
    V.tuck(it, 'glove', .0, L - .004, .006); it.clear(A.covers(b, 'hands'), .002, only=('glove',)); return it

def hip_hull(b):
    if b.k == 0: r = [(.60, .236, .166, .210, 2.4), (.70, .230, .163, .206, 2.4), (.80, .216, .155, .197, 2.35), (.89, .193, .143, .176, 2.3), (.96, .165, .131, .148, 2.3), (1.02, .148, .126, .124, 2.3), (1.07, .143, .124, .113, 2.3)]
    else: r = [(.62, .234, .156, .199, 2.35), (.73, .228, .152, .196, 2.35), (.83, .215, .142, .188, 2.3), (.93, .190, .125, .165, 2.25), (1.00, .155, .111, .128, 2.2), (1.06, .127, .109, .095, 2.2), (1.11, .121, .108, .085, 2.2)]
    return Hull(r)

def legs(b):
    it = new(b, 'Banded Skirt', 'legs'); trousers(it, low=-.002, ramp=PANTS); H = hip_hull(b); f = (1., .97)[b.k]; HP = {'Hips': 1}; belt = Z(b, 1.066, 1.110); bb = belt - .070; W = dict(role='wrap', smooth=64); inner = dict(inside=2, paired=True)
    BT = lambda v: (lambda w: {'Spine': w, 'Hips': 1 - w} if 0 < w < 1 else {'Spine': 1} if w else HP)(1 - soft((v.y + .03) / .12))
    fw = lambda v: soft((-v.y - .01) / .07); B = lambda v: (lambda w, x: {n: y for n, y in {'LeftUpLeg': w * x, 'RightUpLeg': w * (1 - x), 'Hips': 1 - w}.items() if y > 1e-4})(mix(.90, 1., fw(v)) * soft((bb + mix(-.01, .01, fw(v)) - v.z) / mix(.21, .15, fw(v))), clamp(.5 + v.x / mix(.18, .15, fw(v))))
    sink = lambda t, d, l: -d * (1 - soft(t * l / .05))       # every layer goes in under the belt over the same 5 cm
    M = lambda v: (lambda w, x: {n: y for n, y in {'LeftUpLeg': w * x, 'RightUpLeg': w * (1 - x), 'Hips': 1 - w}.items() if y > 1e-4})(Z(b, .55, .55) * soft((bb - .03 - v.z) / .22), clamp(.5 + v.x / .90))      # the middle follows the hips and only its lower end gives way, so the bands stay level
    def MR(v):          # behind, the cloth goes with the thighs below the wide band, or a leg swung back comes through it
        t = soft((Z(b, .900, .935) - v.z) / .13); o = {n: x * (1 - t) for n, x in M(v).items()}
        w = .96 * soft((bb - .01 - v.z) / .21); x = clamp(.5 + v.x / .13)
        for n, q in (('LeftUpLeg', w * x), ('RightUpLeg', w * (1 - x)), ('Hips', 1 - w)): o[n] = o.get(n, 0) + q * t
        return {n: x for n, x in o.items() if x > 1e-4}
    # olive cloth in the middle, front and back
    for q, zl in ((0, Z(b, .700, .728)), (180, Z(b, .668, .698))): plate(it, H, q - 36, q + 36, bb + .010, zl, cols=SP(9), rows=SP(7), off=lambda s, t, q=q: -.012 + sink(t, .006, .3) + .003 * math.sin(math.pi * 5 * s) * t + (.020 * soft((t - .35) / .5) if q else 0), rim='', bevel='b', edges='b', th=.005, lip=.02, bind=MR if q else M, both=False, ramp=CLOTH, name='cloth', **W)
    # hide panels at the sides
    plate(it, H, lambda t: 25 + 2 * t, lambda t: 157 - 2 * t, bb + .010, lambda s: Z(b, .640, .670) + .012 * abs(2 * s - 1) ** 4, cols=SP(11), rows=SP(6), off=lambda s, t: -.003 + sink(t, .012, .4) + .005 * t, rim='', bevel='blr', edges='blr', th=.007, lip=.02, bind=B, ramp=HIDE, name='panel', bw=.006, bd=.003, **inner, **W)
    # one long slab on each hip with its inner lower corner cut off, a small flap above it
    lo = Z(b, .730, .760); cor = lambda s: lo + .055 * max(0., (.13 - s) / .13) + .040 * max(0., (s - .89) / .11)
    plate(it, H, lambda t: 27 + 5 * t, lambda t: 153 - 4 * t, bb + .010, cor, cols=(.06, .13, .24, .37, .5, .63, .76, .89, .95), rows=(.14, .30, .46, .62, .78, .90), off=lambda s, t: .010 + sink(t, .018, .3) + .006 * t, relief=belly(.0065), keep=True, bevel='blr', edges='blr', bind=B, name='slab', lip=.022, **inner, **SCUTE)
    plate(it, H, 31, 147, bb + .010, lambda s: Z(b, .918, .962) + .030 * max(0., (.14 - s) / .14) + .030 * max(0., (s - .86) / .14), cols=(.08, .14, .30, .5, .70, .86, .92), rows=(.3, .55, .8), off=lambda s, t: .022 + sink(t, .022, .08) + .003 * t, relief=belly(.004), keep=True, bevel='blr', edges='blr', bind=B, name='flap', lip=.018, **inner, **SCUTE)
    # belly bands down the middle: two in front, one wide one behind
    for q, zt, zl, w, o, nm in ((0, Z(b, .895, .925), Z(b, .800, .830), 24, .004, 'front2'), (0, bb + .010, Z(b, .880, .910), 25.5, .011, 'front1'), (180, bb + .010, Z(b, .888, .925), 29, .012, 'rear')):
        plate(it, H, q - w, q + w, zt, blunt(zl, .010, .012), cols=(.07, .18, .34, .5, .66, .82, .93), rows=(.2, .45, .7, .88), off=lambda s, t, o=o, q=q, nm=nm: o + (sink(t, .019, .11) if nm != 'front2' else -.004 * (1 - soft(t / .3))) + .005 * t, relief=belly(.0050), keep=True, bevel='blr', edges='blr', bind=M, both=False, name=nm, lip=.016, **inner, **SCUTE)
    zc = (belt + bb) / 2; plate(it, H, 0, 180, belt, bb, cols=SP(10), rows=(.33, .67), off=lambda s, t: .021 + .002 * math.sin(math.pi * t), rim='', bevel='tb', edges='tb', lip=.014, th=.009, bw=.006, bd=.0025, bind=BT, center=True, ramp=BELT, name='belt', **W); buckle(it, H, 0, zc, {'Spine': 1}, BRASS, .037, .037, .0340, r=.0068, dn=-1, both=False)
    # full trousers with soft folds above the boot
    F = [fold(.52, .008, 60, .08, .05), fold(.68, .012, 100, .060, .05), fold(.83, .016, 60, .055, -.05)]; st = [('LeftUpLeg', t) for t in (.42, .52, .62, .71, .79, .87, .94)] + [('LeftLeg', t) for t in (.0, .055, .11, .165, .23)]
    tube(it, b, st, 16, lambda i, a, u: .013 + .014 * math.sin(math.pi * clamp(u * .95)) ** 1.3 + sum(q(a, u) for q in F) - .012 * soft((u - .84) / .16), 'leg', PANTS, ref=(-1, 0, 0), cap=.13, minx=.004)
    kz = b.J['LeftLeg'].z; Limb(b, ('LeftLeg',), b.J['LeftLeg'], (b.J['LeftFoot'] - b.J['LeftLeg']).normalized(), (0, -1, 0), ((.03, .010), (.12, .009), (.30, .008)), (1, 0, 0), half=.022).tuck(it, 'trousers', .13, .60, .012)
    for p in it.parts:
        if p['name'] == 'trousers': keep = [i for i, q in enumerate(p['f']) if not all(kz - .06 < p['v'][x].z < kz + .20 for x in q)]; p['tone'] = [p['tone'][i] for i in keep]; p['f'] = [p['f'][i] for i in keep]
    it.clear(A.covers(b, 'legs'), only=('trousers', 'leg')); under(it, 'trousers', H, Z(b, .76, .79), 1.2, lambda a, z: False, share=.86, wide=1.5)
    def tb(v):          # near the belt the trousers move with the coat
        t = soft((v.z - Z(b, .74, .77)) / .10); o = {n: x * (1 - t) for n, x in b.weights(v).items()}
        for n, x in B(v).items(): o[n] = o.get(n, 0) + x * t
        return o
    for p in it.parts:
        if p['name'] in ('trousers', 'leg'): p['bind'] = tb
    return it

def feet(b):
    it = new(b, 'Plated Boots', 'feet'); J, ank = b.J['LeftLeg'], b.J['LeftFoot']; dn = (ank - J).normalized(); L = (ank - J).length; KN = {'LeftLeg': 1}; f = (1., .94)[b.k]; F, N, hz, arch = shoe(it, b, DARK, SOLE, Z(b, .175, .173), finish=True, nose=True, grow=.0095, clean=True); hs = lambda z: (J.z - z) / -dn.z
    G = Limb(b, ('LeftLeg',), J, dn, (0, -1, 0), ((.03, .013), (.07, .013), (.12, .013), (.18, .013), (.24, .0125), (.30, .012), (L - .075, .0115)), (1, 0, 0), half=.022); k = dict(bind=KN, role='wrap', smooth=62)
    plate(it, G, 180, 540, hs(Z(b, .440, .450)), hs(Z(b, .142, .140)), cols=SP(16), rows=(.15, .3, .45, .6, .75, .9), off=lambda s, t: .001 + .005 * soft((t - .85) / .15) + .008 * soft((.2 - t) / .2), rim='', bevel='b', edges='tb', th=.007, lip=.03, name='shaft', ramp=DARK, **k)
    S_ = {**SCUTE, 'th': .0085}
    # a plain shin plate under one broad band that slants down to the inside
    plate(it, G, -66, 82, hs(Z(b, .400, .410)), hs(Z(b, .222, .226)), cols=SP(7), rows=(.2, .4, .6, .8), off=.0035, relief=lambda s, t: .003 * (1 - (2 * s - 1) ** 2), keep=True, bevel='blr', edges='blr', bind=KN, name='shin_plate', lip=.014, **S_)
    sl = lambda s: .020 * f * (2 * s - 1); plate(it, G, lambda t: -88 + 6 * t, lambda t: 100 - 6 * t, lambda s: hs(Z(b, .446, .456)) + sl(s) * -1, lambda s: hs(Z(b, .352, .362)) - sl(s) - .010 * max(0., (abs(2 * s - 1) - .86) / .14) ** 2, cols=(.05, .16, .33, .5, .67, .84, .95), rows=(.33, .67, .9), off=lambda s, t: .0130 + .005 * soft((.3 - t) / .3), edges='tblr', bevel='tblr', bind=KN, name='top_band', lip=.016, **S_)
    strap(it, G, 180, 540, lambda s: hs(Z(b, .272, .278)), .0220 * f, BELT, KN, n=16, loop=True, lift=.003, th=.005)
    # stepped ankle plate
    for z0, z1, w, o in ((.196, .150, 74, .009), (.226, .180, 70, .013)): plate(it, G, -w, w, hs(z0), lambda s, z1=z1: hs(z1) - .008 * abs(2 * s - 1) ** 3, cols=(.1, .28, .5, .72, .9), rows=(.5,), off=lambda s, t, o=o: o + .003 * t, relief=belly(.003), keep=True, bevel='blr', edges='tblr', bind=KN, name='ankle_plate', lip=.010, **S_)
    return it

def head(b):
    it = new(b, 'Hood', 'head'); HD = {'Head': 1}; f = (1., .98)[b.k]; pt = Z(b, 1.728, 1.676); cy = Z(b, .006, -.016); z = lambda m: pt - (Z(b, 1.728, 1.722) - m) * (1., .985)[b.k]
    # two stiff halves that meet in a ridge, firm at the brow and cut off short behind
    r = [(z(1.452), Z(b, .110, .102), Z(b, .096, .082), Z(b, .126, .112), 2.1), (z(1.480), Z(b, .134, .126), Z(b, .110, .099), Z(b, .142, .128), 2.1), (z(1.510), Z(b, .143, .137), .120, Z(b, .152, .140), 2.1), (z(1.55), .137, .132, .154, 1.95), (z(1.60), .125, .146, .151, 1.85), (z(1.64), Z(b, .106, .110), .154, .141, 1.75), (z(1.670), Z(b, .082, .088), .152, .125, 1.7), (z(1.694), Z(b, .052, .058), .132, .104, 1.7), (z(1.712), .024, .098, .076, 1.8), (pt, .0008, .040, .034, 2.)]
    r = [(h, w * f, a * f, c * f, q) for h, w, a, c, q in r]; S = Norm(Hull(r, lambda x, y, h: Vector((x, cy - y, h))), lambda p: Vector((0, cy, min(p.z - .001, z(1.60)))), dh=.004); ap = z(1.668); bo = z(1.452); S0 = S
    op = curve((bo, 56), (z(1.480), 64), (z(1.510), 67), (z(1.55), 62), (z(1.60), 50), (z(1.64), 33), (z(1.654), 18), (ap, 0)); A0 = lambda h: op(h) if h < ap else 0.; hh = lambda t: mix(pt, bo, t); T = tuple((pt - z(q)) / (pt - bo) for q in (1.708, 1.690, 1.6681, 1.654, 1.632, 1.605, 1.575, 1.545, 1.510, 1.480)); bk = lambda s, x: mix(z(x), bo, soft((s - .34) / .36))
    H_ = dict(cols=(.05, .16, .29, .42, .55, .68, .81, .92), rows=T, keep=True, bind=HD, center=True, role='wrap', smooth=52); rg = lambda s, t: .010 * math.exp(-(s / .07) ** 1.3) * soft((t - .06) / .10)
    plate(it, S, 180, lambda t: A0(hh(t)), pt, lambda s: bk(s, 1.500), off=.001, relief=lambda s, t: 0., rim='', bevel='b', edges='b', th=.010, lip=.012, ramp=HIDE, name='hood_under', **H_)
    plate(it, S, 180, lambda t: A0(hh(t)), pt, lambda s: bk(s, 1.528) + .004, off=.0135, relief=rg, rim='', bevel='b', edges='b', th=.011, lip=.010, bw=.008, bd=.004, ramp=HORN, name='hood', **H_)
    for n_, o_ in (('hood_under', .001), ('hood', .0135)): close_crown(it, n_, Vector((0, cy, pt + o_)), .060, .009, ridge=True)
    hs = [bo] + [z(q) for q in (1.480, 1.510, 1.545, 1.575, 1.605, 1.632, 1.654, 1.6680)]; P = [S(A0(h), h, .0105) for h in hs]; P[-1].x = 0; Q = P + [Vector((-p.x, p.y, p.z)) for p in P[-2::-1]]; cord(it, Q, .0120 * f, HORN, HD, 'hood_rim', n=8, up=lambda p: p - Vector((0, cy, p.z)))
    fr = [S(0, h, .0175) for h in (z(1.672), z(1.690), z(1.706))] + [Vector((0, cy, pt + .0165))] + [S(180, h, .0175) for h in (z(1.708), z(1.690), z(1.665), z(1.63), z(1.59), z(1.56), z(1.536))]; cord(it, fr, lambda t: .0118 * curve((0, .8), (.12, 1.25), (.30, 1.35), (.45, 1.1), (.8, 1), (1, .8))(t), HORN, HD, 'crown', n=7, up=lambda p: (1, 0, 0))
    m = len(Q); hl = curve((bo, 98), (z(1.505), 98), (z(1.55), 92), (z(1.60), 78), (z(1.64), 56), (z(1.652), 34), (ap, 0))      # dark lining back to the hairline, and behind the jaw
    def skin(a, h): o = Vector((0, Z(b, -.004, -.028), h)); d = Vector((math.sin(rad(a)), -math.cos(rad(a)), .0)); x = b.ray(o, d) or .08; return o + d * (min(x, .1) + .005)
    I = [skin(hl(h), min(h, z(1.645))) for h in hs]; I[-1].x = 0; I = I + [Vector((-p.x, p.y, p.z)) for p in I[-2::-1]]; rows = [Q, [p.lerp(i, .5) + (p - Vector((0, cy, p.z))).normalized() * .006 for p, i in zip(Q, I)], I]; ln = dict(ramp=INK, closed=False, name='lining', smooth=80)
    it.put([p for w in rows for p in w], [[k * m + i, k * m + i + 1, (k + 1) * m + i + 1, (k + 1) * m + i] for k in (0, 1) for i in range(m - 1)], 'wrap', HD, lambda p: Vector((0, cy - .5, p.z)) - p + Vector((-p.x * 2, 0, 0)), False, **ln)
    n = 13; B = [[S(mix(op(h), 360 - op(h), j / n), h, -.004) for j in range(n + 1)] for h in (z(1.480), z(1.53), z(1.57), z(1.62))]; it.put([p for w in B for p in w], [[k * (n + 1) + j, k * (n + 1) + j + 1, (k + 1) * (n + 1) + j + 1, (k + 1) * (n + 1) + j] for k in range(3) for j in range(n)], 'wrap', HD, lambda p: Vector((0, cy, p.z)) - p, False, **ln); return it

A.SETS['tarnishserpent'] = dict(torso=torso, hands=hands, legs=legs, feet=feet, head=head)
