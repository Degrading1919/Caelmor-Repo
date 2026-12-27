# Boarhide: a few thick slabs of hide, joined with stitches as big as a hand. Reference: benchmarks/references/Ranged/01 Boarhide.png, build brief: benchmarks/briefs/ranged/01_BOARHIDE.md.
# What makes it its own: one stiff bristle ridge across the shoulders, square thick slabs with a pale raw edge, and big cross stitches.
import armour as A, wear
from wear import Worn, shirt, trousers
from plates import *
from plate import Hull, Limb, under, plate, curve, line, soft, clamp, mix
from hide import Norm, Cape, beneath, tube, fold, cord, strap, shoe, seam
from dish import spot, dish, cross
from drape import cape_bind, strands, nicks
HIDE = ('#2a190f', '#4a2e1c', '#69442b', '#8f6442'); DARK = ('#20130c', '#38231a', '#513424', '#6f4b34'); EDGE = ('#5e3f24', '#8a6039', '#b08350', '#d6ae78'); BRIS = ('#38230f', '#6a4726', '#96693b', '#c89a5e')
CLOTH = ('#1f2018', '#2f3024', '#434233', '#5e5b47'); PANTS = ('#1a120e', '#2c1f18', '#403025', '#5a4637'); COP = ('#5b2f18', '#94532b', '#c17a42', '#eab27a'); SOLE = ('#1a100a', '#2f1e13', '#4a3020', '#694730'); INK = ('#0d0907', '#15100c', '#201812', '#2e231b')
new = lambda b, n, slot: Worn(b, 'x', 'Boarhide ' + n, slot, 'steel', 9000, metal=COP); Z = lambda b, m, f: (m, f)[b.k]; rad = math.radians; SP = lambda n: tuple(i / n for i in range(1, n))
raw = lambda ramp=HIDE: dict(ramp=EDGE, fill=('wrap', dict(ramp=ramp)), rim_tone=.0); SLAB = dict(role='wrap', th=.010, rw=.0105, rise=.0025, lip=.016, smooth=50); ST = dict(ramp=EDGE, r=.0062, w=.027, l=.027)

def cape(b):
    if b.k == 0: return Cape([(.088, 1.477), (.145, 1.467), (.206, 1.453), (.257, 1.414), (.290, 1.335), (.304, 1.222)], [(.104, 1.430), (.142, 1.385), (.176, 1.340), (.197, 1.300), (.204, 1.262), (.202, 1.222)], [(.066, 1.492), (.092, 1.452), (.120, 1.392), (.142, 1.315), (.149, 1.235), (.147, 1.150)], .060)
    return Cape([(.076, 1.423), (.120, 1.410), (.172, 1.396), (.215, 1.362), (.245, 1.302), (.260, 1.228)], [(.088, 1.378), (.124, 1.338), (.164, 1.296), (.185, 1.262), (.189, 1.232), (.185, 1.200)], [(.040, 1.438), (.062, 1.402), (.081, 1.346), (.096, 1.286), (.102, 1.230), (.101, 1.178)], .045)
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

def torso(b):
    it = new(b, 'Vest and Cape', 'torso'); f = (1., .9)[b.k]; shirt(it, ramp=CLOTH, hem=.028, collar=.004); H = trunk_hull(b); hem = Z(b, 1.034, 1.078); C = cape(b); CN = Norm(C); J, e = b.J['LeftArm'], b.E['LeftArm']; cb = cape_bind(b, C); vb = calm(b)
    # vest: a front slab over two side slabs, and a back
    top = lambda a: Z(b, 1.285, 1.240) + .120 * f * abs(math.cos(rad(a))) ** .9; V = {**SLAB, 'th': .008, 'smooth': 58}
    plate(it, H, 180, 116, lambda s: top(180 - 64 * s), hem, cols=SP(5), rows=SP(6), off=.004, rim='', bevel='r', edges='rb', center=True, bind=vb, name='vest_back', ramp=HIDE, **V)
    plate(it, H, 48, 124, lambda s: top(48 + 76 * s) - .012, hem, cols=SP(5), rows=SP(6), off=lambda s, t: .0055 + .003 * soft((s - .7) / .3), rim='', bevel='r', edges='rb', bind=vb, name='vest_side', ramp=DARK, **V)
    fr = curve((0, 44), (.25, 50), (.6, 56), (1, 50)); plate(it, H, 0, fr, lambda s: top(46 * s), hem, cols=SP(5), rows=SP(6), off=lambda s, t: .0125 - .010 * (1 - soft((t - .12) / .25)) * soft((s - .4) / .4), relief=lambda s, t: -.003 * max(0, 1 - s / .06), keep=True, rim='r', edges='rb', center=True, bind=vb, name='vest_front', **{**V, 'rw': .008}, **raw())
    for z in (Z(b, 1.262, 1.226), Z(b, 1.142, 1.146)): cross(it, H, 0, z, vb, lift=.0125, both=False, bend=2., **{**ST, 'w': .024 * f, 'l': .026 * f})
    # cape: two stiff halves that part under the tab and meet in a seam behind
    k = {**SLAB, 'smooth': 56}; lc = curve((0, .93), (.10, .95), (.35, 1.0), (.70, .985), (.88, .95), (1, 1.0)); lo = lambda s: lc(s) + .014 * math.sin(s * 47) * (s < .97); a0 = lambda t: mix(2, 37, clamp(t) ** 1.15)
    plate(it, CN, a0, 180, lambda s: mix(.20, .06, soft(s / .3)), lo, cols=(.06, .13, .21, .29, .37, .45, .53, .61, .69, .77, .85, .93), rows=(.16, .32, .48, .64, .82), off=lambda s, t: .006 + .004 * soft(t / .7) - .003 * soft((s - .9) / .1) + Z(b, .020, .006) * math.exp(-((178 * s - 126) / 26) ** 2) * soft(t / .8), rim='bl', edges='blr', bind=cb, name='cape', taper=nicks(1), **{**k, 'rw': .021 * f, 'rise': .0035, 'th': .013}, **raw())
    cross(it, CN, 180, .80, cb, lift=.013, both=False, bend=2., **{**ST, 'w': .026 * f, 'l': .026 * f})
    # the bristle ridge: dips in front and behind
    ln = lambda a: curve((0, .30), (24, .30), (60, .34), (90, .40), (130, .35), (180, .405))(abs(a)); T = lambda s: mix(16, 180, s); plate(it, CN, 16, 180, lambda s: ln(T(s)) - .13, lambda s: ln(T(s)) + .05, cols=SP(12), rows=(.5,), off=lambda s, t: .012 + .010 * math.sin(math.pi * clamp(t)), rim='', edges='blr', th=.006, lip=.01, bind=cb, role='wrap', ramp=BRIS, name='bristle', smooth=70, tone=-.12)
    strands(it, CN, T, lambda s: ln(T(s)) - .05, lambda s: ln(T(s)) + .20, cb, BRIS, 36, w=.019 * f, h=.007, lift=(.014, .021), slant=5, jit=.42, seed=1, tone=-.05); strands(it, CN, T, lambda s: ln(T(s)) - .15, lambda s: ln(T(s)) + .09, cb, BRIS, 34, w=.019 * f, h=.008, lift=(.018, .034), slant=5, jit=.40, seed=2, tone=.04)
    neck(it, b, f, C, CN, vb)
    # short green sleeve over a thin brown one that covers the arm
    d = (e - J).normalized(); L = (e - J).length; F = [fold(.52, .007 * f, 200, .05, .05), fold(.74, .010 * f, 30, .05, .05)]; st = [('LeftArm', t) for t in (.32, .42, .52, .62, .72, .82, .90)]
    tube(it, b, st, 12, lambda i, a, u: (.012, Z(b, .012, .017), Z(b, .015, .022), Z(b, .020, .026), .027, .029, .020)[i] * f + sum(q(a, u) for q in F), 'sleeve', CLOTH, cap=Z(b, .064, .062), start=.5)
    tube(it, b, [('LeftArm', t) for t in (.70, .82, .92)] + [('LeftForeArm', t) for t in (.0, .10, .22, .40, .60)], 10, lambda i, a, u: .006 + .002 * (i % 2), 'undersleeve', DARK, cap=Z(b, .062, .060)); cut = .32 * L
    for p in it.parts:
        if p['name'] == 'shirt': p['bind'] = vb; keep = [i for i, q in enumerate(p['f']) if not all((Vector((abs(p['v'][x].x), p['v'][x].y, p['v'][x].z)) - J).dot(d) > cut - .008 and abs(p['v'][x].x) > J.x - .05 for x in q)]; p['tone'] = [p['tone'][i] for i in keep]; p['f'] = [p['f'][i] for i in keep]
    join = seam(it, 'sleeve', 'shirt', J, d, cut, 12, vb); it.clear(A.covers(b, 'torso'), only=('shirt', 'sleeve', 'undersleeve')); under(it, 'shirt', H, hem - .09, Z(b, 1.285, 1.245), lambda a, z: hem + .03 < z < Z(b, 1.23, 1.19), share=.86, wide=1.5, reach=J.x + .008)
    for p in it.parts:          # the shoulder sits lower under the cape
        if p['name'] in ('shirt', 'sleeve'):
            for v in p['v']: q = Vector((abs(v.x), v.y, v.z)) - J; h = q.dot(d); r = q - d * h; v -= Vector((math.copysign(r.x, v.x * r.x), r.y, r.z)).normalized() * .012 * soft((abs(v.x) - J.x + .07) / .035) * (1 - soft((h - cut) / .055)) * soft((r.z + .02) / .025)
    beneath([p for p in it.parts if p['name'] in ('shirt', 'vest_side', 'vest_back')], [p for p in it.parts if p['name'] == 'cape'], gap=.024, edge=.012, deep=.02); join(); return it

def neck(it, b, f, C, CN, vb):
    if b.k == 0: r = [(1.42, .110, .088, .130, 2.1), (1.47, .099, .084, .128, 2.1), (1.525, .090, .082, .114, 2.1)]
    else: r = [(1.36, .094, .078, .098, 2.1), (1.41, .085, .078, .094, 2.1), (1.462, .078, .082, .086, 2.1)]
    N = Hull(r); t = Z(b, 1.512, 1.448); CH = {'Spine2': 1}
    plate(it, N, 0, 180, curve((0, t - .080 * f), (.14, t - .052 * f), (.34, t - .012), (.6, t), (1, t + (.004, .028)[b.k])), t - .10 * f, cols=SP(8), rows=(.4,), off=lambda s, u: .004 + .004 * (1 - u), rim='', bevel='t', edges='t', th=.008, lip=.05, bind='skin', center=True, role='wrap', ramp=HIDE, name='collar', smooth=66)
    # the hood lies folded round the neck: one thick roll that runs down to the tab
    a0 = 5; g = curve((0, .42), (30, .60), (80, .95), (130, 1.05), (180, 1.25)); m = curve((0, .13), (30, .075), (80, .0), (180, -.02)); w = lambda s: mix(a0, 180, s)
    plate(it, CN, a0, 180, lambda s: m(w(s)), lambda s: m(w(s)) + .25 * g(w(s)), cols=(.04, .09, .16, .24, .33, .42, .52, .62, .72, .82, .91), rows=(.14, .32, .54, .78), off=lambda s, u: .010 + .006 * u, relief=lambda s, u: (.012 + .012 * s) * f * math.sin(math.pi * clamp(u)) ** .7, keep=True, rim='', bevel='b', edges='bl', th=.008, lip=.016, bind=lambda p: CH, role='wrap', ramp=DARK, name='cowl', smooth=70)
    # round leather disc that joins the two halves on the breast, held by one cross
    zc = Z(b, 1.392, 1.338); at = spot(lambda a, z, o=0.: CN(a, clamp((Z(b, 1.430, 1.378) - z) / (Z(b, .208, .178)) * 1.0, -.1, 1), o), 0., zc, .25); r = .043 * f; at0 = at; at = lambda u, v, o=0.: at0(u, v * (.90, .84)[b.k], o)
    dish(it, at, r, r, ((0, .0300), (.45, .0295), (.76, .0270), (.80, .0300)), CH, n=20, seat=.029, both=False, name='disc', role='wrap', ramp=HIDE, wob=.012); v = [at(r * q * math.cos(t), r * q * math.sin(t), h) for q, h in ((.80, .0300), (.86, .0325), (.98, .0315), (1.03, .0270), (1.0, .010)) for i in range(20) for t in [math.tau * (i + .5) / 20]]
    c = at(0, 0, -.04); it.put(v, [[j * 20 + i, j * 20 + (i + 1) % 20, (j + 1) * 20 + (i + 1) % 20, (j + 1) * 20 + i] for j in range(4) for i in range(20)], 'wrap', CH, lambda p: p - c, False, ramp=EDGE, closed=False, name='disc', smooth=50)
    cross(it, lambda a, h, o=0.: at(a, h, .0295 + o), 0, 0, CH, lift=.0005, both=False, **{**ST, 'w': .022 * f, 'l': .021 * f, 'r': .0052})

def hands(b):
    it = new(b, 'Bracers', 'hands'); glove(it, b, DARK); J, e = b.J['LeftForeArm'], b.E['LeftForeArm']; d = (e - J).normalized(); L = (e - J).length; B = {'LeftForeArm': 1}; f = (1., .9)[b.k]
    V = Limb(b, ('LeftForeArm',), J, d, (1, 0, .3), ((.012, .016), (.05, .015), (.10, .013), (.15, .010), (L - .02, .009))); k = dict(bind=B, role='wrap', smooth=60)
    plate(it, V, 0, 360, .026, L - .012, cols=SP(12), rows=(.35, .7), off=0., rim='', bevel='tb', edges='tb', lip=.02, th=.005, ramp=DARK, name='bracer', **k)
    # one curved slab, open on the inside, with two straps across the gap
    plate(it, V, -132, 132, .040 * f, L - .030, cols=SP(10), rows=(.33, .67), off=.007, rim='lr', edges='lrb', bind=B, name='slab', **{**SLAB, 'smooth': 60, 'rw': .0085}, **raw())
    for h in (.42, .72): strap(it, V, 108, 252, lambda s, h=h: h * L, .017 * f, HIDE, B, n=7, lift=.003, th=.004)
    plate(it, V, 180, 540, lambda s: -.004 + .010 * math.cos(math.tau * s) + .003 * math.sin(s * 40), lambda s: .048 * f + .010 * math.cos(math.tau * s), cols=SP(16), rows=(.5,), off=lambda s, t: .012 + .014 * (1 - t) ** 1.2, rim='t', edges='tb', bind=B, name='elbow_cuff', taper=nicks(3), **{**SLAB, 'rw': .013, 'rise': .003, 'smooth': 60}, **raw())      # flat band that flares toward the elbow
    plate(it, V, 180, 540, L - .048, L - .008, cols=SP(16), rows=(.5,), off=lambda s, t: .010 + .009 * t, rim='b', edges='tb', bind=B, name='wrist_cuff', taper=nicks(4), **{**SLAB, 'rw': .011, 'rise': .003, 'smooth': 60}, **raw())
    for h in (.44, .68): cross(it, V, 8, h * L, B, lift=.0085, bend=8, **{**ST, 'w': .019 * f, 'l': .019 * f, 'r': .0046})
    hh, ht = b.J['LeftHand'], b.E['LeftHand']; hl = (ht - hh).length; n = hand_frame(b)[2]; hb = tuple(q for q in set(b.dom) if q.startswith('LeftHand') and 'Thumb' not in q); M = Limb(b, hb, hh, ht - hh, n, [(q * hl, .0085) for q in (.05, .3, .6, .9)], second=(0, 1, 0), half=.012)
    plate(it, M, -50, 88, -.04 * hl, lambda s: hl * (.56 - .10 * abs(2 * s - 1) ** 2), cols=SP(6), rows=(.35, .7), off=.0, rim='b', edges='blr', bind={'LeftHand': 1}, name='hand_slab', **{**SLAB, 'th': .006, 'rw': .007, 'smooth': 62}, **raw())
    V.tuck(it, 'glove', .0, L - .004, .006); it.clear(A.covers(b, 'hands'), .002, only=('glove',)); return it

def hip_hull(b):
    if b.k == 0: r = [(.62, .222, .152, .196, 2.5), (.72, .220, .150, .195, 2.5), (.83, .205, .143, .185, 2.4), (.91, .184, .135, .168, 2.3), (.97, .160, .128, .144, 2.3), (1.02, .148, .126, .124, 2.3), (1.06, .144, .125, .114, 2.3)]
    else: r = [(.64, .221, .142, .187, 2.4), (.75, .219, .139, .186, 2.4), (.86, .205, .129, .175, 2.3), (.95, .180, .116, .155, 2.25), (1.01, .148, .109, .122, 2.2), (1.06, .127, .109, .095, 2.2), (1.10, .121, .109, .086, 2.2)]
    return Hull(r)
def skirt(b, bb):
    """Skirt cloth: hips at the belt, more and more thigh below, both legs together in the middle."""
    zt, zb = bb, b.J['LeftUpLeg'].z - .14
    def w(p): a = .74 * soft((zt - p.z) / (zt - zb)); s = clamp(.5 + p.x / .20); return {k: v for k, v in {'Hips': 1 - a, 'LeftUpLeg': a * s, 'RightUpLeg': a * (1 - s)}.items() if v > 1e-4}
    return w

def legs(b):
    it = new(b, 'Hip Slabs', 'legs'); trousers(it, low=-.002, ramp=PANTS); H = hip_hull(b); f = (1., .97)[b.k]; HP = {'Hips': 1}; belt, bb = Z(b, 1.044, 1.092), Z(b, .992, 1.042); SW = skirt(b, bb); lc = dict(role='wrap', smooth=62)
    # green cloth all round, a pointed leather tab, then one square slab on each side
    plate(it, H, 0, 180, bb + .012, lambda s: Z(b, .742, .772) + .008 * math.sin(9 * s), cols=SP(12), rows=SP(6), off=lambda s, t: -.004 + .004 * t, rim='', bevel='b', edges='b', inside=True, th=.006, lip=.02, bind=SW, center=True, ramp=CLOTH, name='cloth', **lc)
    for q in (0, 180): plate(it, H, q, lambda t, q=q: q + (1 if q == 0 else -1) * 27, bb + .010, lambda s: mix(Z(b, .880, .920), Z(b, .918, .956), s ** .9), cols=(.3, .65), rows=(.3, .6), off=lambda s, t: .004 + .006 * t, rim='', bevel='b', edges='br', bind=SW, center=True, name='tab', ramp=DARK, **{**SLAB, 'smooth': 55})
    lo = Z(b, .772, .792); G = {'LeftUpLeg': .62, 'Hips': .38}
    plate(it, H, lambda t: 25 + 5 * soft((t - .30) / .4) - 0 * t, lambda t: 155 - 4 * t, lambda s: bb + .004 - .012 * (1 - soft(s / .08)), lambda s: lo - .012 * math.sin(math.pi * s) + .014 * soft((abs(2 * s - 1) - .92) / .08), cols=SP(10), rows=(.25, .5, .75), off=lambda s, t: .010 + .013 * soft(t / .8), rim='blr', edges='blr', inside=True, bind=G, name='hip_slab', taper=nicks(2), **{**SLAB, 'rw': .021, 'rise': .0035, 'th': .013}, **raw())
    for a in (46, 134): cross(it, H, a, mix(bb, lo, .30), G, lift=.0245, bend=4, **{**ST, 'w': .024, 'l': .022})
    # belt with a square copper buckle
    plate(it, H, 0, 180, belt, bb, cols=SP(9), rows=(.5,), off=.018, rim='', bevel='tb', edges='tb', lip=.010, th=.008, bind=HP, center=True, ramp=DARK, name='belt', **lc)
    zc = (belt + bb) / 2; y = H(0, zc, .021).y; P = [Vector((.037 * math.copysign(abs(math.cos(a)) ** .4, math.cos(a)), y - .007, zc + .034 * math.copysign(abs(math.sin(a)) ** .4, math.sin(a)))) for a in [math.tau * (i + .5) / 16 for i in range(16)]]
    cord(it, P, .0068, COP, HP, 'buckle', loop=True, n=6, up=lambda p: (0, -1, 0), role='metal'); cord(it, [Vector((-.036, y - .009, zc)), Vector((.036, y - .013, zc))], .0042, COP, HP, 'buckle', n=6, role='metal')
    # trouser legs with folds, gathered into the bristle cuffs
    F = [fold(.44, .012, 60, .09, .05), fold(.58, .018, 100, .070, .06), fold(.71, .023, 60, .060, -.05), fold(.85, .027, 120, .055, .05)]
    st = [('LeftUpLeg', t) for t in (.42, .52, .62, .71, .79, .87, .94)] + [('LeftLeg', t) for t in (.0, .055, .11, .165, .23)]; tube(it, b, st, 16, lambda i, a, u: .013 + .019 * math.sin(math.pi * clamp(u * .92)) ** 1.3 + sum(q(a, u) for q in F) - .013 * soft((u - .88) / .12), 'leg', PANTS, ref=(-1, 0, 0), cap=.13, minx=.004)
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

def feet(b):
    it = new(b, 'Boots', 'feet'); J, ank = b.J['LeftLeg'], b.J['LeftFoot']; dn = (ank - J).normalized(); L = (ank - J).length; KN = {'LeftLeg': 1}; f = (1., .94)[b.k]; F, N, hz, arch = shoe(it, b, HIDE, SOLE, Z(b, .175, .173), finish=True, nose=True, grow=.0085, clean=True); hs = lambda z: (J.z - z) / -dn.z
    G = Limb(b, ('LeftLeg',), J, dn, (0, -1, 0), ((.03, .013), (.07, .0125), (.12, .012), (.18, .012), (.24, .013), (.30, .013), (L - .075, .0125)), (1, 0, 0), half=.022); k = dict(bind=KN, role='wrap', smooth=60); bt = hs(Z(b, .142, .140)); tp = hs(Z(b, .428, .438))
    # tall slab wrapped round the shin, its edge lapping on the outside
    plate(it, G, 100, 472, tp, bt, cols=SP(15), rows=(.2, .4, .6, .8), off=lambda s, t: .004 + .009 * soft((s - .93) / .05) + .005 * soft((t - .85) / .15), rim='b', bevel='r', edges='br', name='shaft', **{**SLAB, 'smooth': 60, 'bind': KN}, **raw())
    for z in (Z(b, .345, .350), Z(b, .235, .238)): cross(it, G, 8, hs(z), KN, lift=.0045, bend=7, **{**ST, 'w': .024 * f, 'l': .024 * f})
    strap(it, G, 100, 460, lambda s: hs(Z(b, .188, .188)), .022, DARK, KN, n=17, loop=True, lift=.003, th=.005)
    # bristle cuff
    ct = hs(Z(b, .462, .472)); cm = hs(Z(b, .436, .446)); cb = hs(Z(b, .390, .400))
    plate(it, G, 180, 540, ct, cb - .012, cols=SP(14), rows=(.2, .5, .8), off=.010, relief=lambda s, t: .014 * math.sin(math.pi * clamp(t)) ** .6, keep=True, rim='', bevel='tb', edges='tb', th=.008, lip=.02, ramp=BRIS, name='cuff', tone=-.10, **k)       # a thick roll of bristle, combed down
    for i, (z0, z1, l0, l1, n) in enumerate(((ct + .022, cb + .008, .024, .020, 30), (ct - .002, cb - .018, .018, .030, 28))): strands(it, G, lambda s: 180 + 360 * s, lambda s, z0=z0: z0, lambda s, z1=z1: z1, KN, BRIS, n, w=.021 * f, h=.007, lift=(l0, l1), slant=5, jit=.38, seed=3 + i, tone=-.04 + .08 * i)
    return it

def head(b):
    it = new(b, 'Hood', 'head'); HD = {'Head': 1}; f = (1., .95)[b.k]; pt = Z(b, 1.734, 1.694); cy = Z(b, .006, -.016); z = lambda m: pt - (1.734 - m) * (1., .985)[b.k]
    r = [(z(1.462), Z(b, .088, .080), Z(b, .080, .066), .088, 2.2), (z(1.480), Z(b, .102, .094), Z(b, .090, .078), .100, 2.2), (z(1.505), Z(b, .126, .118), Z(b, .109, .101), Z(b, .128, .112), 2.2), (z(1.55), .143, .122, Z(b, .146, .138), 2.3), (z(1.60), .128, .125, .142, 2.3), (z(1.64), .108, .124, .130, 2.3), (z(1.675), .083, .113, .108, 2.2), (z(1.702), .058, .092, .083, 2.1), (z(1.722), .034, .062, .056, 2.), (pt, .004, .010, .012, 2.)]
    r = [(h, w * f, a * f, c * f, q) for h, w, a, c, q in r]; S = Norm(Hull(r, lambda x, y, h: Vector((x, cy - y, h))), lambda p: Vector((0, cy, min(p.z - .001, z(1.60)))), dh=.004); ap = z(1.675); bo = z(1.462)
    op = curve((bo, 54), (z(1.480), 62), (z(1.505), 68), (z(1.55), 63), (z(1.60), 52), (z(1.64), 37), (z(1.660), 20), (ap, 0)); A0 = lambda h: op(h) if h < ap else 0.; hh = lambda t: mix(pt, bo, t); T = tuple((pt - z(q)) / (pt - bo) for q in (1.722, 1.702, 1.6751, 1.659, 1.64, 1.61, 1.58, 1.545, 1.505, 1.480))
    plate(it, S, 180, lambda t: A0(hh(t)), pt, lambda s: mix(z(1.478), bo, soft((s - .30) / .5)), cols=(.12, .25, .38, .52, .66, .80, .91), rows=T, off=.004, relief=lambda s, t: .005 * math.exp(-((s - .30) / .12) ** 2) * soft((t - .5) / .3), keep=True, rim='', edges='b', th=.008, lip=.012, bind=HD, center=True, role='wrap', ramp=HIDE, smooth=62, name='hood')
    # raised seam where the two slabs meet, over the crown and down behind
    zs = [z(1.700), z(1.716), z(1.728)]; Pm = [S(0, z(1.6765), .006), S(0, z(1.688), .004)] + [S(0, h, .004) for h in zs] + [Vector((0, cy, pt + .004))] + [S(180, h, .004) for h in zs[::-1] + [z(1.68), z(1.64), z(1.60), z(1.56), z(1.52), z(1.485)]]; c = Vector((0, cy, z(1.60))); from slab import slat; slat(it, Pm, [(p - c).normalized() for p in Pm], .012, .0075, HD, 'crown_seam', role='wrap', ramp=DARK, both=False, smooth=60)
    cross(it, S, 180, z(1.655), HD, lift=.0105, both=False, bend=2., **{**ST, 'w': .024 * f, 'l': .023 * f, 'r': .0054})
    cross(it, S, 0, z(1.700), HD, lift=.0105, both=False, bend=2., **{**ST, 'w': .019 * f, 'l': .017 * f, 'r': .0048})
    hs = [bo, z(1.470), z(1.482), z(1.505), z(1.53), z(1.56), z(1.595), z(1.625), z(1.648), z(1.664), z(1.6749)]; P = [S(A0(h), h, .003) for h in hs]; P[-1].x = 0; Q = P + [Vector((-p.x, p.y, p.z)) for p in P[-2::-1]]; cord(it, Q, .0108 * f, EDGE, HD, 'hood_rim', n=7, up=lambda p: p - Vector((0, cy, p.z)))
    m = len(Q); hl = curve((bo, 98), (z(1.505), 98), (z(1.55), 92), (z(1.60), 78), (z(1.64), 56), (z(1.663), 34), (ap, 0))      # dark lining back to the hairline, and behind the jaw
    def skin(a, h): o = Vector((0, Z(b, -.004, -.028), h)); d = Vector((math.sin(rad(a)), -math.cos(rad(a)), .0)); x = b.ray(o, d) or .08; return o + d * (min(x, .1) + .005)
    I = [skin(hl(h), min(h, z(1.655))) for h in hs]; I[-1].x = 0; I = I + [Vector((-p.x, p.y, p.z)) for p in I[-2::-1]]; rows = [Q, [p.lerp(i, .5) + (p - Vector((0, cy, p.z))).normalized() * .006 for p, i in zip(Q, I)], I]; ln = dict(ramp=INK, closed=False, name='lining', smooth=80)
    it.put([p for w in rows for p in w], [[k * m + i, k * m + i + 1, (k + 1) * m + i + 1, (k + 1) * m + i] for k in (0, 1) for i in range(m - 1)], 'wrap', HD, lambda p: Vector((0, cy - .5, p.z)) - p + Vector((-p.x * 2, 0, 0)), False, **ln)
    n = 13; B = [[S(mix(op(h), 360 - op(h), j / n), h, -.004) for j in range(n + 1)] for h in (z(1.500), z(1.53), z(1.57), z(1.62))]; it.put([p for w in B for p in w], [[k * (n + 1) + j, k * (n + 1) + j + 1, (k + 1) * (n + 1) + j + 1, (k + 1) * (n + 1) + j] for k in range(3) for j in range(n)], 'wrap', HD, lambda p: Vector((0, cy, p.z)) - p, False, **ln); return it

A.SETS['boarhide'] = dict(torso=torso, hands=hands, legs=legs, feet=feet, head=head)
