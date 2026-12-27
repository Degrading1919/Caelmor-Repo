# Mirewrought: thick layers stacked like cut peat, heavier and wider the lower they go. Reference: benchmarks/references/Plate/07 Mirewrought.png, build brief: benchmarks/briefs/plate/07_MIREWROUGHT.md.
# What makes it its own: terraces. Every large plate is a stack of thick, soft-lipped steps that run level and drop at their ends in square steps; the skirt, cuffs and boots carry the weight.
import armour as A, wear
from wear import Worn, shirt, trousers
from plates import *
from hide import shoe, strap, cord
from fur import local
from plate import Hull, Sweep, Limb, crease, under, gore, plate, curve, line, soft, clamp, mix, seat
from slab import slim, nape
PEAT = ('#2f3227', '#4b4f3e', '#666a54', '#969a7f'); IRON = ('#26221f', '#40372f', '#5d4f43', '#85756a'); MAIL = ('#17181a', '#25272a', '#363a3d', '#53585b'); MOSS = ('#20261b', '#31392a', '#434d39', '#626d53'); HIDE = ('#231c15', '#382c21', '#4e3f30', '#73604b'); STONE = ('#3a332d', '#5a5048', '#786c61', '#a2958a'); DARK = ('#0c0d0b', '#131511', '#1b1e18', '#272b23'); SOLE = ('#2a2c22', '#3e4133', '#525644', '#72765f')
new = lambda b, n, slot: Worn(b, 'x', 'Mirewrought ' + n, slot, 'steel', 9000, metal=PEAT); Z = lambda b, m, f: (m, f)[b.k]; CH, WB, HP, TH, KN, HD = {'Spine2': 1}, {'Spine1': 1}, {'Hips': 1}, {'LeftUpLeg': 1}, {'LeftLeg': 1}, {'Head': 1}
X, Y_ = Vector((1, 0, 0)), Vector((0, 1, 0)); SP = lambda n: tuple(i / n for i in range(1, n))
R0 = dict(rw=.0230, rise=.0100, bev=.0050, smooth=44); R1 = dict(rw=.0150, rise=.0042, bev=.0070, smooth=52); R2 = dict(rw=.0110, rise=.0032, bev=.0055, smooth=52); R3 = dict(rw=.0070, rise=.0022, bev=.0036, smooth=52)      # soft, thick lips
def steps(z, d, at=.76, w=.035, dip=0.):
    """A level lower edge that drops in one square step near its end. s runs from the front to the side."""
    e = line((0, z - dip), (at - w * 4, z), (at, z), (at + w, z - d), (1, z - d)); return e
def both_ends(z, d, at=.80, w=.03):
    """The same on both ends of a plate that is drawn from one side to the other."""
    return line((0, z - d), (1 - at - w, z - d), (1 - at, z), (at, z), (at + w, z - d), (1, z - d))

def slot(it, S, a, h, l, w, tilt, bind, both=True, dn=1, off=0., m=12):
    """A narrow slot: a raised lip round a dark, sunken lens."""
    at = local(S, a, h, dn); q0 = math.radians(tilt); co, si = math.cos(q0), math.sin(q0)
    def ring_(g, z): return [at(x * co - y * si, x * si + y * co, off + z) for i in range(m) for q in [math.tau * i / m] for x, y in [((l + g) * math.copysign(abs(math.cos(q)) ** 1.2, math.cos(q)), (w + g) * math.sin(q))]]
    I = lambda k, i: k * m + i % m; c = at(0, 0, -.05)
    it.put(ring_(.0050, -.0012) + ring_(.0026, .0026) + ring_(0., .0010), [[I(k, i), I(k, i + 1), I(k + 1, i + 1), I(k + 1, i)] for k in (0, 1) for i in range(m)], 'metal', bind, lambda p: p - c, both, tone=.06, closed=False, name='slot_lip', smooth=40)
    it.put(ring_(.0004, .0012), [list(range(m))], 'dark', bind, lambda p: p - c, both, ramp=DARK, closed=False, name='slot', smooth=40)
    for p in it.parts:
        if p['name'] in ('slot', 'slot_lip'): p['ghost'] = True

def chest_hull(b):
    if b.k == 0: r = [(1.02, .150, .126, .122, 2.3), (1.08, .147, .128, .119, 2.3), (1.14, .156, .137, .131, 2.3), (1.22, .180, .154, .165, 2.4), (1.30, .192, .158, .189, 2.5), (1.36, .191, .138, .191, 2.5), (1.40, .181, .104, .182, 2.4), (1.435, .153, .078, .166, 2.3), (1.465, .118, .065, .143, 2.2), (1.49, .100, .062, .128, 2.1)]
    else: r = [(1.06, .130, .109, .098, 2.2), (1.10, .123, .111, .089, 2.2), (1.15, .130, .122, .097, 2.3), (1.20, .149, .141, .120, 2.4), (1.250, .160, .147, .138, 2.5), (1.29, .163, .132, .142, 2.5), (1.335, .155, .094, .134, 2.4), (1.37, .131, .067, .121, 2.3), (1.40, .103, .064, .107, 2.2), (1.425, .088, .066, .098, 2.1)]
    return Hull(r)

def torso(b):
    it = new(b, 'Stacked Plate', 'torso'); shirt(it, ramp=MAIL, hem=.028, collar=.030); nape(it, b); H = chest_hull(b); f = (1., .88)[b.k]; top, hem, m0 = Z(b, 1.462, 1.396), Z(b, 1.050, 1.094), Z(b, 1.172, 1.186)
    # belly plate, then three thick tiers, the lowest first; each reaches further round the ribs than the one above
    low = Z(b, 1.066, 1.104)
    for back in (0, 1):
        plate(it, H, 180 * back, 180 * back + (91 if not back else -91), Z(b, 1.235, 1.245), lambda s: low, cols=(.14, .28, .42, .56, .70, .85), rows=(.35, .7), off=lambda s, t: -.0100 * (1 - soft(t / .5)) + .002, rim='b', edges='b', lip=.02, bind=WB, center=True, name='belly', **R2)
    # two thick tiers in one plate, so they share one smooth armhole border. The plate is drawn over steps: u counts them, K_ says how high and how far out each lies
    e1, e2 = Z(b, (1.276, 1.196), (1.274, 1.212)); nk = lambda s: top - .046 * f * (1 - soft(s / .72)); drop = lambda a: -.016 * f * soft((abs(a) - 40) / 5) * (1 - soft((abs(a) - 66) / 10))
    def tiers(back):
        k_ = -.022 * back * f; lp_ = .024 * f; E1, E2 = e1 + k_ * .6, e2 + k_; hn = (lambda a: nk(abs(a) / 86)) if not back else (lambda a: top - .006); up_ = lambda q: lambda a: mix(hn(a), E1 + lp_ + drop(a), q); at_ = lambda z: lambda a: z + drop(a) - .008 * math.cos(math.radians(min(90, abs(a) * 2))) * (1 - back)
        K_ = [(up_(0), .012), (up_(.35), .013), (up_(.70), .015), (at_(E1 + lp_), .018), (at_(E1 + lp_ * .62), .0290), (at_(E1 + .003), .0300), (at_(E1 - .003), .0130), (at_(mix(E1, E2 + lp_, .6)), .0150), (at_(E2 + lp_), .0190), (at_(E2 + lp_ * .62), .0310), (at_(E2 + .003), .0325), (at_(E2 - .002), .0260)]; n = len(K_) - 1
        def S_(a, u, o=0.):
            a_ = abs(a) if not back else abs(180 - a); i = min(n - 1, max(0, int(u))); q = u - i; r = soft((a_ - 60) / 12); return H(a, mix(K_[i][0](a_), K_[i + 1][0](a_), q), mix(mix(K_[i][1], K_[i + 1][1], q), .0165, r) + o)
        zb, zt_ = K_[-1][0](80), K_[0][0](80); hu = lambda t: (lambda i, q: (mix(K_[i][0](80), K_[i + 1][0](80), q) - zb) / (zt_ - zb))(min(n - 1, int(t * n)), t * n - min(n - 1, int(t * n))); g1 = curve((0, 86), (.30, 78), (.60, 71), (.80, 72), (1, 80)); a1 = lambda t: g1(clamp(hu(t))); plate(it, S_, 180 * back, a1 if not back else (lambda t: 180 - a1(t)), 0, n, cols=(.10, .22, .35, .48, .56, .64, .73, .84), rows=tuple(k / n for k in range(1, n)), off=0., rim='r', edges='br', bind=CH, center=True, name='tier', lip=.03, th=.012, **{**R1, 'smooth': 40})
    for back in (0, 1): tiers(back)
    # neckline: a thick rolled edge, and soft mail standing in it
    plate(it, H, 0, 180, lambda s: mix(nk(clamp(s * 2)), top - .006, soft(s * 2 - .6)) + .012, lambda s: mix(nk(clamp(s * 2)), top - .006, soft(s * 2 - .6)) - .016 * f, cols=SP(12), rows=(.5,), off=.0225, relief=lambda s, t: .004, rim='', bevel='tb', edges='tb', bind=CH, center=True, name='neckline', th=.010, lip=.016, smooth=60)
    r = [(1.40, .134, .112, .152, 2.05), (1.47, .108, .095, .133, 2.05), (1.535, .101, .094, .128, 2.05)] if b.k == 0 else [(1.34, .121, .104, .126, 2.05), (1.405, .097, .089, .107, 2.05), (1.47, .090, .087, .100, 2.05)]
    N = Hull(r); t0 = Z(b, 1.500, 1.440); plate(it, N, 0, 180, lambda s: t0 - .016 * f * (1 - soft(s / .4)), lambda s: mix(top - .070 * f, top - .004, soft((s - .2) / .4)), cols=SP(9), rows=(.25, .5, .75), off=lambda s, t: .002 + .006 * math.sin(math.pi * clamp(t * 1.6)), rim='', bevel='t', edges='t', bind=CH, center=True, name='mail_collar', role='wrap', ramp=MAIL, th=.007, lip=.02, smooth=60)
    # the stone: a mudstone block on a leather loop, lying on the second tier
    zs = e2 + .030 * f; y = H(0, zs, .0290).y; w, h_, d_ = .0285 * f, .034 * f, .023; P = [(-.62, 1.04), (.10, .92), (.70, 1.0), (1.0, .52), (.92, -.40), (.55, -1.02), (-.30, -.90), (-.88, -.98), (-1.04, -.20), (-.90, .60)]; n_ = len(P)
    v = [Vector((w * x * (1 - .15 * z) * q + .0015 * math.sin(i * 2.3 + k), y + .012 - dy + .0016 * math.sin(i * 1.7 + k * 2), zs + h_ * z * q)) for k, (q, dy) in enumerate(((.96, 0.), (1.0, d_ * .55), (.84, d_))) for i, (x, z) in enumerate(P)]
    it.put(v, [[k * n_ + i, k * n_ + (i + 1) % n_, k * n_ + n_ + (i + 1) % n_, k * n_ + n_ + i] for k in (0, 1) for i in range(n_)] + [list(range(2 * n_, 3 * n_))], 'wrap', CH, lambda p: p - Vector((0, y + .03, zs)), False, ramp=STONE, closed=False, name='stone', smooth=24)
    lp = [H(a, zs + h_ * q, o) for a, q, o in ((-3, (e1 - .002 - zs) / h_, .018), (-4, 1.12, .031), (-5, .78, .043), (-4.5, .50, .046), (4.5, .50, .046), (5, .78, .043), (4, 1.12, .031), (3, (e1 - .002 - zs) / h_, .018))]; cord(it, lp, .0045, HIDE, CH, 'loop', n=6)
    shoulders(it, b, f); SB = lambda v: (lambda w: {'Spine1': 1 - w, 'Spine2': w} if 0 < w < 1 else CH if w else WB)(soft((v.z - m0) / .08))
    it.clear(A.covers(b, 'torso'), only=('shirt',)); under(it, 'shirt', H, hem - .11, hem - .012, lambda a, z: False, share=.70, wide=2., bind=HP); under(it, 'shirt', H, hem - .012, hem + .035, lambda a, z: False, share=.79, wide=2.)
    under(it, 'shirt', H, hem + .035, Z(b, 1.45, 1.385), lambda a, z: hem + .06 < z < Z(b, 1.42, 1.36) and (a < 20 or a > 138), bind=SB, share=.88); slim(it, b, 'shirt'); gore(it, b, H, SB, MAIL, m0 - .04, off=lambda s, t: -.022 + .017 * (1 - soft((s - .12) / .25)), keep_front=62, sink=.010); return it

def shoulders(it, b, f):
    """Low, wide slabs: two terraces over one broad plate, all on the arm."""
    J = b.J; h, e = J['LeftArm'], b.E['LeftArm']; d = (e - h).normalized(); o = Vector((-d.z, 0, d.x)).normalized(); o = o if o.x > 0 else -o; q = lambda t, r: (h + (e - h) * t + o * r); r0 = (.094, .088)[b.k]; LA = {'LeftArm': 1}
    P = [*Z(b, [(.104, 1.462), (.130, 1.474), (.162, 1.476)], [(.088, 1.400), (.107, 1.411), (.136, 1.414)]), (h.x + .038 * f, h.z + .092 * f), (h.x + .080 * f, h.z + .068 * f)] + [(p.x, p.z) for p in (q(.18, r0 * 1.12), q(.42, r0 * 1.10), q(.64, r0 * 1.08), q(.84, r0 * 1.06))]
    G = Sweep(P, ((0, .088), (.25, .104), (.5, .104), (1, .096)), ((0, .040 * f), (.12, .056 * f), (.30, .082 * f), (.5, .100 * f), (.75, .100 * f), (1, .088 * f)), ((0, h.y - .004), (.5, h.y - .006), (1, e.y + (h.y - e.y) * .3)))
    ra = (-16, 46) if G(40, .3).y < G(-40, .3).y else (-46, 16)      # short behind, or its corner swings out past the back plate in casting
    plate(it, G, *ra, .10, .42, cols=(.2, .4, .6, .8), rows=(.25, .6), off=lambda s, t: -.046 + .034 * soft(t / .3) - .014 * soft((abs(2 * s - 1) - .3) / .7), rim='', edges='', bind={'LeftShoulder': 1}, role='wrap', ramp=MAIL, name='pad', smooth=60)
    C = (.10, .17, .20, .30, .40, .5, .60, .70, .80, .83, .90); lv = lambda z, d_: both_ends(z, -d_, at=.80)
    plate(it, G, -80, 80, .46, lv(.765, .030), cols=C, rows=(.35, .7), off=lambda s, t: .002 + .008 * t, rim='blr', edges='blr', bind=LA, name='arm_plate', th=.009, lip=.02, **R2)
    plate(it, G, line((0, -46), (.4, -84), (1, -84)), line((0, 46), (.4, 84), (1, 84)), .20, lv(.560, .026), cols=C, rows=(.35, .7), off=lambda s, t: .010 + .010 * t - .010 * (1 - soft(t / .4)), rim='blr', edges='blr', bind=LA, name='slab', th=.011, lip=.025, **R1)
    plate(it, G, line((0, -52), (.35, -70), (1, -82)), line((0, 52), (.35, 70), (1, 82)), .02, lv(.360, .022), cols=C, rows=(.12, .32, .54, .76), off=lambda s, t: .012 + .009 * soft((t - .4) / .6), rim='tblr', edges='tblr', bind=LA, name='slab', th=.011, lip=.025, **R1)

def hands(b):
    it = new(b, 'Heavy-Cuffed Gauntlets', 'hands'); glove(it, b, MAIL); J, e = b.J['LeftForeArm'], b.E['LeftForeArm']; d = (e - J).normalized(); L = (e - J).length; B = {'LeftForeArm': 1}; f = (1., .9)[b.k]
    V = Limb(b, ('LeftForeArm',), J, d, (1, 0, .3), ((.012, .018), (.05, .018), (.10, .016), (.15, .0145), (L - .03, .0135), (L - .006, .0140)))
    plate(it, V, -180, 180, lambda s: -.010 + .046 * soft(abs(2 * s - 1) / .7), L - .050 * f, cols=SP(14), rows=(.10, .22, .30, .5, .75), off=lambda s, t: .002 + .011 * (1 - soft((t - .20) / .06)) * (.35 + .65 * math.cos(math.pi * (s - .5))) + .001, rim='t', edges='t', bind=B, name='shell', lip=.03, th=.009, **R2)
    plate(it, V, -180, 180, L - .078 * f, L - .004, cols=SP(14), rows=(.3, .7), off=lambda s, t: .0135 + .0035 * t, rim='tb', edges='tb', bind=B, name='cuff', lip=.03, th=.011, **R1)
    strap(it, V, 60, 150, lambda s: L - .041 * f, .019, HIDE, B, n=8, name='strap'); it.block(V(100, L - .041 * f, .0235), (.0125, .0042, .0125), (V(110, L - .041 * f) - V(90, L - .041 * f), V(100, L - .041 * f, .02) - V(100, L - .041 * f), -d), 'metal', .25, B, True, ramp=IRON, name='stud')
    p, x, nn, u = hand_frame(b); hh, ht = b.J['LeftHand'], b.E['LeftHand']; hl = (ht - hh).length; hb = tuple(q for q in set(b.dom) if q.startswith('LeftHand') and 'Thumb' not in q); HB_ = {'LeftHand': 1}
    M = Limb(b, hb, hh, ht - hh, nn, [(k * hl, .0085) for k in (.05, .3, .6, .85, 1.)], second=(0, 1, 0), half=.012); cc = (.13, .27, .42, .58, .73, .87)
    for h0, h1, a0, a1, o_ in ((.72, .97, -58, 102, .0020), (.52, .78, -62, 106, .0052), (-.12, .60, -68, 112, .0084)):
        plate(it, M, a0, a1, h0 * hl, lambda s: hl * (h1 - .05 * max(0., abs(2 * s - 1) - .5)), cols=cc, rows=(.4, .75), off=lambda s, t: o_ + .0022 * t, rim='blr', edges='blr', bind=HB_, name='hand_plate', lip=.010, th=.006, **R3)
    it.clear(A.covers(b, 'hands'), .002, only=('glove',)); M.tuck(it, 'glove', -.05 * hl, .95 * hl, .0050, lambda u: (u - hh).dot(nn) > .0)
    for g in it.parts:
        if g['name'] == 'glove': g.setdefault('over', {}).update({j: {('Left' if v.x > 0 else 'Right') + 'Hand': 1} for j, v in enumerate(g['v']) for q in [Vector((abs(v.x), v.y, v.z)) - hh] if -.02 * hl < q.dot((ht - hh).normalized()) < .92 * hl and q.dot(nn) > .008})
    V.tuck(it, 'glove', .0, L - .004, .005); return it

def hip_hull(b):
    if b.k == 0: r = [(.58, .238, .172, .204, 2.4), (.66, .238, .170, .204, 2.4), (.74, .231, .163, .199, 2.4), (.83, .216, .152, .190, 2.4), (.91, .185, .141, .172, 2.3), (.97, .162, .131, .150, 2.3), (1.02, .151, .125, .127, 2.3), (1.06, .144, .122, .118, 2.3)]
    else: r = [(.60, .236, .162, .197, 2.35), (.69, .236, .160, .196, 2.35), (.77, .230, .152, .190, 2.35), (.86, .213, .139, .179, 2.35), (.95, .176, .123, .161, 2.3), (1.01, .149, .113, .128, 2.3), (1.06, .132, .110, .101, 2.3), (1.10, .123, .108, .090, 2.3)]
    return Hull(r)

def legs(b):
    it = new(b, 'Terraced Leg Armor', 'legs'); trousers(it, low=-.004, ramp=MAIL); H = hip_hull(b); f = (1., .97)[b.k]; belt = Z(b, 1.082, 1.122); bb = belt - .070; BT = lambda v: (lambda w: {'Spine': w, 'Hips': 1 - w} if 0 < w < 1 else {'Spine': 1} if w else HP)(1 - soft((v.y + .03) / .12))
    sk = lambda k_, z0: lambda v: (lambda w, x: {'LeftUpLeg': w * x, 'RightUpLeg': w * (1 - x), 'Hips': 1 - w} if w > 0 else HP)(k_ * soft((z0 - v.z) / .15), soft(.5 + v.x / .16)); mid = lambda k_: lambda v: (lambda w, x: {'LeftUpLeg': w * x, 'RightUpLeg': w * (1 - x), 'Hips': 1 - w} if w > 0 else HP)(k_ * soft((bb - .02 - v.z) / .22), clamp(.5 + v.x / .16))
    HW = Hull([(z, w_ + .010, q + .010, r + .010, 2.3) for z, w_, q, r in (Z(b, ((.98, .160, .133, .146), (1.02, .150, .130, .128), (1.06, .146, .129, .120), (1.12, .150, .133, .126)), ((1.02, .148, .121, .126), (1.06, .132, .116, .101), (1.10, .124, .113, .090), (1.16, .131, .121, .098))))])
    plate(it, HW, 0, 180, belt, bb, cols=(.12, .26, .38, .5, .62, .74, .88), rows=(.5,), off=lambda s, t: .004 + .004 * t, relief=lambda s, t: .002, rim='', bevel='tb', edges='tb', lip=.014, th=.008, bind=BT, center=True, role='wrap', ramp=HIDE, name='belt', smooth=50)
    zc = (belt + bb) / 2; y = HW(0, zc, .010).y; w, h, t_ = .044 * f, .041 * f, .0105
    for x0, x1, z0, z1 in ((-w, w, h - t_, h), (-w, w, -h, -h + t_), (-w, -w + t_, -h + t_, h - t_), (w - t_, w, -h + t_, h - t_)): it.block(((x0 + x1) / 2, y - .003, zc + (z0 + z1) / 2), ((x1 - x0) / 2, .0070, (z1 - z0) / 2), None, 'metal', .3, {'Spine': 1}, False, ramp=IRON, name='buckle')
    it.block((w * .10, y - .006, zc), (w * .86, .0050, .0042), None, 'metal', .3, {'Spine': 1}, False, ramp=IRON, name='buckle')
    # green cloth hangs between the front plates, behind them
    cz = Z(b, .620, .640); plate(it, H, 0, 35, bb + .01, lambda s: cz + (.012 if s < .45 else 0.) , cols=(.2, .42, .48, .74), rows=(.12, .28, .45, .62, .80), off=lambda s, t: -.012 - .018 * (1 - soft(t / .30)) + .006 * math.cos(3 * math.pi * s) * t, rim='', bevel='b', edges='b', bind=mid(.92), center=True, name='cloth', role='wrap', ramp=MOSS, lip=.03, th=.0045, smooth=60)
    # three terraces, the lowest first. Each starts beneath the one above and stands out further at its foot
    z1, z2, z3 = Z(b, (.850, .742, .658), (.890, .772, .682)); C = (.07, .16, .28, .40, .52, .64, .76, .86, .93)
    def row(a0, a1, zt, zb, o, flare, k_, z0, d, cols=C, ctr=False, th=.011):
        g = lambda s: zb - d * (soft((s - .84) / .03) if ctr else 0.) + (0. if ctr else .018 * f * (soft((.075 - s) / .02)))
        plate(it, H, a0, a1, zt, g, cols=cols, rows=(.25, .5, .75), off=lambda s, t: o - .024 * (1 - soft(t / .45)) + flare * t, rim='b', bevel='lr' if not ctr else 'r', edges='blr' if not ctr else 'br', bw=.010, bd=.005, bind=sk(k_, z0), center=ctr, name='terrace', lip=.03, th=th, **R0)
    row(28, 164, z2 + .055, z3, .010, .026, .92, bb - .04, 0.); 
    row(25, 158, z1 + .055, z2, .013, .021, .85, bb - .02, 0.)
    row(180, 21, bb + .012, z1, .018, .014, .62, bb, .0, cols=(.06, .14, .23, .32, .42, .52, .62, .72, .82, .92), ctr=True)
    row(180, 134, z1 + .050, z2 + .040, .0165, .014, .70, bb - .02, .016 * f, cols=(.2, .4, .6, .80, .88), ctr=True)
    # a small stepped plate in front
    fz = Z(b, .905, .940); plate(it, H, 0, 15, fz + .03, fz - .052 * f, cols=(.35, .7), rows=(.5,), off=lambda s, t: .002 + .006 * t, rim='br', edges='br', bind=mid(.45), center=True, name='front_plate', lip=.02, th=.008, **R2); plate(it, H, 0, 21, bb + .012, fz, cols=(.3, .6, .8), rows=(.35, .7), off=lambda s, t: .013 + .006 * t - .014 * (1 - soft(t / .4)), rim='br', edges='br', bind=HP, center=True, name='front_plate', lip=.02, th=.010, **R1)
    for a in (34,): plate(it, H, a - 4.2, a + 4.2, bb + .012, z1 + .075, cols=(.5,), rows=(.3, .6), off=lambda s, t: .036 + .010 * t - .012 * (1 - soft(t / .3)), rim='', bevel='tblr', edges='tblr', bind=sk(.62, bb), name='hanger', role='wrap', ramp=HIDE, th=.005, lip=.012, smooth=45); it.block(H(a, z1 + .090, .049), (.0062, .0040, .0062), (H(a + 5, z1) - H(a - 5, z1), H(a, z1, .02) - H(a, z1), (0, 0, 1)), 'metal', .4, sk(.62, bb), True, ramp=IRON, name='stud')
    knees(it, b, f)
    for p in it.parts:
        if p['name'] == 'trousers': p.setdefault('over', {}).update({i: HP for i, v in enumerate(p['v']) if v.y > .045 and v.z > Z(b, .86, .885)})
    it.clear(A.covers(b, 'legs'), only=('trousers',)); under(it, 'trousers', H, Z(b, .80, .82), 1.2, lambda a, z: False, share=.82, wide=1.5); under(it, 'trousers', H, bb - .004, 1.2, lambda a, z: False, share=.76, wide=1.5, bind=HP); under(it, 'trousers', H, Z(b, .89, .93), bb - .004, lambda a, z: False, share=.72, wide=1.5, bind=HP); seat(it, H, Z(b, .770, .795), bb - .004, sk(.62, bb)); it.shin.tuck(it, 'trousers', .030, .60, .012); it.kneecap.tuck(it, 'trousers', -.09, .10, .015); return it

def knees(it, b, f):
    J, hip, ank = b.J['LeftLeg'], b.J['LeftUpLeg'], b.J['LeftFoot']; up = (J - hip).normalized(); dn = (ank - J).normalized(); FR, O = (0, -1, 0), (1, 0, 0); hz = lambda z: J.z - z; L = (ank - J).length
    K = Limb(b, ('LeftUpLeg', 'LeftLeg'), J, up, FR, ((-.12, .014), (-.08, .015), (-.03, .018), (.0, .019), (.04, .019)), O)
    G = Limb(b, ('LeftLeg',), J, dn, FR, ((.02, .013), (.09, .015), (.15, .014), (.22, .012), (.29, .012), (L - .085, .015)), O, half=.024); it.shin, it.kneecap = G, K; bt = hz(Z(b, .142, .140)); C = SP(14); inn = lambda s: soft((.34 - s) / .30)
    plate(it, G, -180, 180, hz(Z(b, .440, .452)), bt - .02, cols=C, rows=(.25, .5, .75), off=.0, rim='', edges='', bind=KN, name='greave', smooth=60)
    zb = Z(b, .462, .474); plate(it, G, -180, 180, lambda s: hz(zb) + .012 * (1 - math.cos(math.tau * (s - .5))), hz(zb - .072), cols=C, rows=(.3, .7), off=lambda s, t: .0085 + .003 * t, rim='tb', edges='tb', bind=KN, name='shin_band', lip=.03, th=.010, **R1)
    for z0, z1, o_ in ((.212, .160, .0085), (.178, .134, .0180)): plate(it, G, -180, 180, hz(z0 * mix(1, f, .5)), hz(z1 * mix(1, f, .5)), cols=SP(10), rows=(.5,), off=lambda s, t: o_ + .003 * t, rim='tb', edges='tb', bind=KN, name='ankle_cuff', lip=.02, th=.009, **R2)
    # two stacked trapezoids, the lower one wider
    for t0, t1, w0, w1, o_ in ((.578, .476, 52, 66, .008), (.642, .546, 30, 44, .0240)):
        q = Z(b, 0., .012); w = line((0, w0), (1, w1)); plate(it, K, lambda t: -.60 * w(t), w, hz(t0 + q), hz(t1 + q), cols=(.14, .30, .5, .70, .86), rows=(.25, .5, .75), off=lambda s, t: o_ + .008 * math.sin(math.pi * clamp(t * .8 + .2)) ** .8 - .009 * inn(s), rim='tblr', edges='tblr', bind=TH, name='knee', lip=.018, th=.009, inside=True, **R2)

def feet(b):
    it = new(b, 'Flat Boots', 'feet'); f = (1., .94)[b.k]; FT = {'LeftFoot': 1}; top = Z(b, .178, .176)
    F, Q, hq, arch0 = shoe(it, b, PEAT, SOLE, top, finish=True, snug=.004, grow=.0050); D, d0, d1 = F.D, F.d0, F.d1; toe = d1 - .078 * f
    def arch(a, d, o=0.): p = arch0(a, d, o + .0065 + .003 * soft((abs(a) - 30) / 30) * (1 - soft((abs(a) - 62) / 22))); p.z = max(p.z, .0172); return p
    C = (.1, .2, .32, .44, .56, .68, .8, .9); u_ = lambda s: abs(2 * s - 1)
    for i, (x0, x1) in enumerate(((toe - .030 * f, toe + .040 * f), (toe - .086 * f, toe - .014 * f), (d0 + .085 * f, toe - .064 * f))):
        plate(it, arch, -86, 86, x0, lambda s, x1=x1: x1 - .010 * f * soft((u_(s) - .55) / .1), cols=C, rows=(.25, .55) if i == 2 else (.5,), off=lambda s, t, i=i: -.028 * (i == 2) * (1 - soft(t / .5)) + (.0012 + .0046 * i + .0045 * t) * (1 - soft((u_(s) - .74) / .26)) - .018 * soft((u_(s) - .70) / .28), rim='b', edges='b', bind=FT, name='foot_plate', lip=.018, inside=True, th=.006, **R3)
    # the widest boot of all: the forefoot spreads and ends square, on a thick slab of a sole
    cl = lambda d: ((arch0(90, d) + arch0(-90, d)) / 2).dot(F.W)
    for p in it.parts:
        for i, v in enumerate(p['v']):
            u = Vector((abs(v.x), v.y, v.z)); d = u.dot(D); q = soft((d - d0 - .055) / .07) * (1 - soft((v.z - .085) / .05)); m = u - F.W * u.dot(F.W); lat = u.dot(F.W) - cl(min(d, d1 - .03)); sl_ = p['name'] == 'sole'; out = lat * F.W.x > 0; g = 1 + q * ((.24 if out else .02) + ((.10 if sl_ else .26) if out else (.02 if sl_ else .20)) * soft((d - toe) / .05))
            u = m + F.W * (cl(min(d, d1 - .03)) + lat * g + (math.copysign(.004, lat) if sl_ else 0.)) + D * (.004 * q if sl_ else 0.)
            if sl_ and v.z > .010: u.z = v.z + .009
            if not sl_: u.z = v.z + .30 * max(0., v.z - .026) * soft((d - d0 - .10) / .07) * (1 - soft((v.z - .075) / .04))
            p['v'][i] = Vector((math.copysign(u.x, v.x), u.y, u.z))
    for p in it.parts:
        if p['name'] == 'sole': p.setdefault('over', {}).update({i: {('Left' if v.x > 0 else 'Right') + 'Foot': 1} for i, v in enumerate(p['v']) if Vector((abs(v.x), v.y, v.z)).dot(D) < d0 + .10})
        if p['name'] != 'quarter': continue
        LR = 'Left' if sum(v.x for v in p['v']) > 0 else 'Right'; w = lambda v: soft((v.z - .108) / (top - .118)); p.setdefault('over', {}).update({i: {LR + 'Foot': 1 - w(v), LR + 'Leg': w(v)} if 0 < w(v) < 1 else {LR + ('Leg' if w(v) else 'Foot'): 1} for i, v in enumerate(p['v'])})
    return it

def head(b):
    it = new(b, 'Terraced Helm', 'head'); M = Head(b, .011); f = (1., .95)[b.k]; eye, chin, ap = Z(b, 1.592, 1.552), Z(b, 1.488, 1.438), Z(b, 1.714, 1.675); rx, rf, cy = M.rx * 1.03, M.ry * 1.01, M.cy; fr = lambda x, y, h: Vector((x, cy - y, h)); z0 = eye + .030
    dome = [(z0 + (ap - z0) * u, q, q * 1.03, q * 1.05, 2.25) for u in (0., .25, .47, .66, .82, .93, .985) for q in [(1 - u ** 2.5) ** .46]]
    r = sorted([(chin - .02, .92, .94, .94, 2.3), (chin + .04, .97, 1.02, 1.00, 2.3), (eye - .02, 1.0, 1.04, 1.04, 2.3), (ap, .001, .001, .001, 2.)] + dome); H = Hull([(z, w * rx, a * rf, c * rf, k) for z, w, a, c, k in r], fr); H.keel = lambda a, h: .010 * math.exp(-(a / 26) ** 2) * soft((eye + .06 - h) / .06) if abs(a) < 90 else 0.
    nb = chin + Z(b, .046, .028); C = (.06, .13, .22, .32, .43, .54, .65, .76, .88); sl = lambda s: eye + .004
    plate(it, H, 0, 180, ap, lambda s: mix(sl(s), nb + .02, soft((s - .38) / .12)), cols=C, rows=(.07, .15, .25, .38, .54, .72, .87), off=0., rim='', edges='', bind=HD, center=True, name='skull', smooth=60)
    # upper terrace of the dome, then the heavy brow
    zt = lambda s: eye + (.074 - .040 * soft((s - .12) / .75)) * f; plate(it, H, 0, 180, ap, zt, cols=C, rows=(.10, .22, .38, .58, .8), off=lambda s, t: .0060 * soft((t - .3) / .7) + .001, rim='b', edges='b', bind=HD, center=True, name='dome', lip=.015, th=.010, **{**R0, 'rw': .017, 'rise': .0065})
    plate(it, H, 0, 180, lambda s: zt(s) + .010, lambda s: sl(s) - .001 - .030 * f * soft((s - .42) / .22), cols=SP(12), rows=(.4, .7), off=lambda s, t: .001 + (.015 - .006 * soft((s - .3) / .2)) * soft(t / .7), rim='b', edges='b', bind=HD, center=True, name='brow', lip=.016, th=.010, **{**R0, 'rw': .016, 'rise': .0055})      # the brow ledge runs round into the first tier behind
    dk = lambda a, h, o=0.: H(a, h, o - .0045); plate(it, dk, 0, 92, eye + .016, chin + .006, cols=(.2, .45, .72, .89), rows=(.12, .3, .6), off=0., rim='', edges='', bind=HD, center=True, name='slit', role='dark', ramp=DARK, smooth=60)
    zb = chin - .012 * f; gp = lambda s: .0135 * f * (1 - soft((s - .70) / .10)); plate(it, H, 0, 90, lambda s: sl(s) - gp(s), lambda s: zb + .030 * f * soft((s - .45) / .5), cols=(.08, .17, .28, .39, .50, .61, .72, .80, .90), rows=(.14, .36, .60, .82), off=lambda s, t: .0080 - .002 * s, rim='tb', edges='tbr', bind=HD, center=True, name='face', lip=.012, th=.007, **R3)
    SF = lambda a, h, o=0.: H(a, h, o + .0074)
    for a in (20, 31, 42): slot(it, SF, a, eye - .050 * f, .0170 * f, .0036 * f, 90, HD)
    # behind: three tiers stepping down and out
    for i, (z1, z2, o_, fl) in enumerate(((nb + .034, nb - .012, .0010, .020), (eye - .010, nb + .018, .0050, .008))):
        plate(it, H, 180, 84, z1, lambda s, z2=z2: z2 + .010 * s * (i == 0), cols=SP(7), rows=(.35, .7), off=lambda s, t, o_=o_, fl=fl: o_ + (fl * f * t ** 1.3) * (1 - .7 * soft((s - .6) / .4)), rim='b', edges='tbr', bind=HD, center=True, name='neck_guard', lip=.025, th=.008, **R2)
    aventail(it, b, H, chin, f); return it

def aventail(it, b, H, chin, f):
    """Mail from the helmet's rim down into the collar."""
    z1, z0 = chin + .055, Z(b, 1.452, 1.398); wn = (.086, .074)[b.k]; N = Hull([(z0, wn * 1.02, .066 * f, (.106, .094)[b.k], 2.1), (chin, wn, .074 * f, (.104, .092)[b.k], 2.1)]); zi = chin + .030; chn = lambda a, z: .016 * b.k * soft(1 - abs(a) / 45) * soft((z - chin + .025) / .02); drape = lambda a, z, o=0.: N(a, z, o + chn(a, z)).lerp(H(a, z, o - .0075), soft((z - chin + .004) / (zi - chin + .004)))
    plate(it, drape, 0, 180, z1, curve((0, z0), (.32, z0 + .006), (.52, mix(z0, chin, .8)), (.70, chin - .034), (1, chin - .042)), cols=(.08, .18, .30, .42, .55, .68, .84), rows=(.27, .44, .58, .76), off=0., rim='', bevel='b', edges='b', th=.005, lip=.01, bind=lambda v: (lambda w: {'Head': w, 'Neck': 1 - w} if w > 0 else {'Neck': 1})(clamp((v.z - chin + .01) / .04)), center=True, role='wrap', ramp=MAIL, name='aventail', smooth=60)

A.SETS['mirewrought'] = dict(torso=torso, hands=hands, legs=legs, feet=feet, head=head)
