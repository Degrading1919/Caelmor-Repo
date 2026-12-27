# Stillsilver: pale metal that looks poured. Reference: benchmarks/references/Plate/05 Stillsilver.png, build brief: benchmarks/briefs/plate/05_STILLSILVER.md.
# What makes it its own: one wave runs round the whole body, from the right ribs over the left shoulder and down the back. It is lopsided, every edge is an S-curve, and no strap or rivet shows.
import armour as A, wear
from wear import Worn, shirt, trousers
from plates import *
from hide import shoe, cord
from fur import local
from plate import Hull, Sweep, Limb, crease, under, gore, plate, curve, line, soft, clamp, mix
from slab import normal, slim, nape
SILVER = ('#4b545b', '#79838a', '#98a1a6', '#ced4d5'); INLAY = ('#364853', '#526974', '#6c838e', '#97abb3'); MAIL = ('#1d2126', '#2c3238', '#3d444b', '#5a626a'); BEAD = ('#0f4a48', '#1f7a72', '#3fa898', '#a9e4d6'); SOLE = ('#39424a', '#566069', '#6f7a83', '#8f9aa2')
new = lambda b, n, slot: Worn(b, 'x', 'Stillsilver ' + n, slot, 'steel', 9000, metal=SILVER); Z = lambda b, m, f: (m, f)[b.k]; CH, WB, HP, TH, KN, HD = {'Spine2': 1}, {'Spine1': 1}, {'Hips': 1}, {'LeftUpLeg': 1}, {'LeftLeg': 1}, {'Head': 1}
X, Y_ = Vector((1, 0, 0)), Vector((0, 1, 0)); SP = lambda n: tuple(i / n for i in range(1, n))
R1 = dict(rw=.0125, rise=.0046, bev=.0050, smooth=44); R2 = dict(rw=.0090, rise=.0034, bev=.0040, smooth=44); R3 = dict(rw=.0060, rise=.0024, bev=.0028, smooth=44)      # strong, light and fine edges
flip = lambda S: (lambda a, h, o=0.: (lambda p: Vector((-p.x, p.y, p.z)))(S(a, h, o)))

def wave(it, S, path, wide, high, bind, dn=1, n=22, both=False, name='wave', rise=lambda t: 1.):
    """One poured band along a path of (angle, height) on a surface: a rolled edge on each side and a hollow of darker silver between. wide(t): half width, high: height of the rolls."""
    T = [i / (len(path) - 1) for i in range(len(path))]; A_, H_ = (curve(*[(t, p[k]) for t, p in zip(T, path)]) for k in (0, 1))
    pf = ((-1., -.35), (-.93, .55), (-.80, 1.), (-.64, .72), (-.52, .30), (-.18, .42), (.22, .42), (.52, .30), (.62, .78), (.78, 1.12), (.93, .60), (1., -.35)); m = len(pf); v = []; c = []
    for i in range(n + 1):
        t = i / n; at = local(S, A_(t), H_(t), dn); o = at(0, 0, 0); ex, ey = (at(1e-3, 0, 0) - o) * 1e3, (at(0, 1e-3, 0) - o) * 1e3; e = .5 / n; d = S(A_(min(1, t + e)), H_(min(1, t + e))) - S(A_(max(0, t - e)), H_(max(0, t - e))); x, y = d.dot(ex), d.dot(ey); L = math.hypot(x, y) or 1; x, y = x / L, y / L; w = wide(t); hh = high * min(1., w / .016) * rise(t); c.append(at(0, 0, -.05))
        for u, q in pf: v.append(at(-y * w * u, x * w * u, .0008 + (hh * q if q > 0 else -min(.0025, hh * .35))))
    g = (n // 2) * m + 5; way = (v[g + 1] - v[g]).cross(v[g + m] - v[g]).dot(v[g] - c[n // 2]) > 0      # one winding for the whole band, so the steep sides face outward too
    for mid in (0, 1):
        F = []; 
        for i in range(n):
            for j in range(m - 1):
                if (4 <= j <= 6) == bool(mid): q = [i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j]; F.append(q if way else q[::-1])
        ix = {}; G = [[ix.setdefault(k, len(ix)) for k in q] for q in F]; it.put([v[k] for k in ix], G, 'metal', bind, None, both, tone=-.02 if mid else .06, closed=False, name=name, smooth=62, **(dict(ramp=INLAY) if mid else {}))

def curl(it, S, a, h, R, r, bind, dn=1, turn=1, start=0., turns=1.25, both=False, off=.004, name='curl'):
    """The end of a wave: a round roll that winds in on itself and gets thinner."""
    at = local(S, a, h, dn); m = 18; P = []
    for i in range(m + 1): t = i / m; q = start + turn * math.tau * turns * t; k = R * (1 - .72 * t); P.append(at(k * math.cos(q), k * math.sin(q), off + .004 * t))
    cord(it, P, lambda t: r * (1 - .45 * t), None, bind, name, n=7, both=both, role='metal', up=lambda p, c=at(0, 0, -.06): p - c)
def swell(it, P, w, h, free, snap, f, up):
    """The crest: a broad swell of the skull itself. Its flanks run out on the skull (snap(point, height)); only toward the tip does it leave the skull and close underneath. w: half width, h: height, free: 0 on the skull, 1 in the air."""
    m = len(P); v = []; U_ = (-1., -.72, -.46, -.22, 0., .22, .46, .72, 1.); n = len(U_) + 3
    for i, p in enumerate(P):
        u = i / (m - 1); e = (P[min(m - 1, i + 1)] - P[max(0, i - 1)]).normalized(); x = up(p, u); x = (x - e * x.dot(e)).normalized(); y = e.cross(x); W_, H_, g = w(u) * f, h(u) * f, free(u); bell = lambda q: (math.cos(math.pi * q) * .5 + .5) ** .75
        for q in U_: v.append(snap(p + y * W_ * q, H_ * bell(q) - .003 * abs(q) ** 3).lerp(p + y * W_ * .62 * math.sin(q * math.pi / 2) + x * H_ * math.cos(q * math.pi / 2), g))
        for q in (.55, 0., -.55): v.append(snap(p + y * W_ * q, -.012).lerp(p + y * W_ * .62 * q - x * H_ * .7 * (1 - q * q), g))
    F = [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(m - 1) for j in range(n)] + [list(range(n))[::-1], list(range((m - 1) * n, m * n))]
    it.put(v, F, 'metal', HD, lambda p: p - min(P, key=lambda q: (q - p).length), False, tone=.05, closed=False, name='crest', smooth=75)
def bead(it, S, a, h, r, bind, dn=1, both=False, off=.002):
    """Riverglass, seated in a ring of metal."""
    at = local(S, a, h, dn); m = 14; R = [(1.38, -.004), (1.34, .0045), (1.16, .0062), (1.02, .0040)]; G = [(1.02, .0035), (.86, .0095), (.52, .0135)]; c = at(0, 0, -.05); I = lambda k, i: k * m + i % m
    ring_ = lambda Q: [at(r * k * math.cos(q), r * k * math.sin(q), off + o) for k, o in Q for q in [math.tau * i / m for i in range(m)]]
    it.put(ring_(R), [[I(k, i), I(k, i + 1), I(k + 1, i + 1), I(k + 1, i)] for k in range(3) for i in range(m)], 'metal', bind, lambda p: p - c, both, closed=False, name='seat', smooth=60)
    it.put(ring_(G) + [at(0, 0, off + .0150)], [[I(k, i), I(k, i + 1), I(k + 1, i + 1), I(k + 1, i)] for k in range(2) for i in range(m)] + [[I(2, i), I(2, i + 1), 3 * m] for i in range(m)], 'metal', bind, lambda p: p - c, both, ramp=BEAD, closed=False, name='bead', smooth=70)

def chest_hull(b):
    if b.k == 0: r = [(1.02, .143, .120, .116, 2.2), (1.08, .140, .122, .112, 2.2), (1.14, .152, .134, .127, 2.2), (1.22, .176, .152, .164, 2.3), (1.29, .189, .157, .188, 2.4), (1.35, .190, .138, .191, 2.4), (1.40, .180, .102, .181, 2.4), (1.435, .153, .077, .165, 2.3), (1.465, .118, .065, .143, 2.2), (1.49, .100, .062, .128, 2.1)]
    else: r = [(1.06, .124, .104, .092, 2.1), (1.10, .116, .106, .082, 2.1), (1.15, .125, .119, .092, 2.2), (1.20, .145, .139, .118, 2.3), (1.245, .157, .146, .136, 2.4), (1.29, .161, .131, .141, 2.4), (1.335, .154, .092, .133, 2.4), (1.37, .131, .067, .121, 2.3), (1.40, .103, .064, .107, 2.2), (1.425, .088, .066, .098, 2.1)]
    return Hull(r)

def torso(b):
    it = new(b, 'Wave Plate', 'torso'); shirt(it, ramp=MAIL, hem=.028, collar=.006); nape(it, b); H = chest_hull(b); f = (1., .88)[b.k]; top, seam_, hem = Z(b, 1.462, 1.396), Z(b, 1.172, 1.186), Z(b, 1.050, 1.094); C = (.06, .14, .23, .32, .41, .5, .59, .68, .77, .86, .94)
    # breast and belly part along one long ripple that is higher on the left
    rip = lambda a: seam_ + (.028 * math.sin(math.radians(a * 1.15)) + .010 * math.sin(math.radians(a * 2.6 + 20))) * f
    side = curve((0, 80), (.18, 65), (.42, 62), (.66, 68), (.88, 80), (1, 91)); sideb = curve((0, 82), (.18, 68), (.42, 59), (.66, 64), (.88, 78), (1, 89.5)); nk = lambda u: top - .052 * f * (1 - soft(u / .85))
    for back in (0, 1):
        c0 = 180 * back; sd = sideb if back else side; w = 91 if not back else 89.5; low = lambda a: Z(b, 1.066, 1.104)
        plate(it, H, c0 - w, c0 + w, lambda s: rip((2 * s - 1) * w * (1 - 2 * back)) + .050 * f, lambda s: low((2 * s - 1) * w), cols=C, rows=(.3, .62), off=lambda s, t: -.0115 * (1 - soft(t / .45)) + Z(b, .001, .0065) * soft((t - .5) / .4), rim='b', edges='b', lip=.03, bind=WB, both=False, name='belly', **R2)
        plate(it, H, lambda t: c0 - sd(t), lambda t: c0 + sd(t), (lambda s: nk(abs(2 * s - 1))) if not back else (lambda s: top - .008 * (1 - abs(2 * s - 1))), lambda s: rip((2 * s - 1) * w * (1 - 2 * back)), cols=C, rows=(.14, .30, .46, .62, .78, .90), off=lambda s, t: .0085 + .004 * soft((t - .8) / .2), rim='blr', edges='blr', bind=CH, both=False, name='breast' if not back else 'back_plate', lip=.03, th=.007, **R1)
    # the wave: narrow at the right ribs, full over the breast, wound round the bead; behind it comes over the left shoulder and falls wide to the right ribs
    ba, bh = Z(b, 24, 25), Z(b, 1.350, 1.326); S9 = lambda a, h, o=0.: H(a, h, o + .0095)
    wave(it, S9, [(-80, Z(b, 1.135, 1.160)), (-58, Z(b, 1.185, 1.198)), (-34, Z(b, 1.262, 1.252)), (-10, Z(b, 1.312, 1.292)), (12, Z(b, 1.326, 1.304)), (32, Z(b, 1.352, 1.326)), (52, Z(b, 1.396, 1.352)), (74, Z(b, 1.440, 1.378))], curve((0, .012), (.18, .034 * f), (.42, .052 * f), (.66, .036 * f), (.84, .036 * f), (1, .030 * f)), .0100, CH, dn=1, n=26)
    bead(it, S9, ba, bh, .0165 * f, CH, off=.0065)
    wave(it, S9, [(104, Z(b, 1.446, 1.380)), (120, Z(b, 1.438, 1.372)), (136, Z(b, 1.412, 1.348)), (158, Z(b, 1.352, 1.308)), (182, Z(b, 1.282, 1.258)), (208, Z(b, 1.222, 1.216)), (236, Z(b, 1.176, 1.190)), (262, Z(b, 1.150, 1.172))], curve((0, .030 * f), (.3, .054 * f), (.65, .046 * f), (1, .012 * f)), .0100, CH, dn=1, n=20)
    # waist: one smooth band, dipped off the middle
    wt = Z(b, 1.092, 1.126); BT = lambda v: (lambda w: {'Spine': w, 'Hips': 1 - w} if 0 < w < 1 else {'Spine': 1} if w else HP)(1 - soft((v.y + .03) / .12)); WH = Hull([(z, w_, q, r, 2.2) for z, w_, q, r in (Z(b, ((.96, .170, .140, .154), (1.02, .150, .133, .126), (1.06, .144, .129, .117), (1.12, .149, .131, .124)), ((1.00, .150, .121, .130), (1.05, .131, .117, .099), (1.09, .121, .112, .086), (1.15, .125, .118, .092))))])
    plate(it, WH, 0, 360, wt, lambda s: wt - (.070 + .016 * math.cos(math.tau * s + .5) + .006 * math.sin(2 * math.tau * s)) * f, cols=SP(24), rows=(.35, .7), off=lambda s, t: -.004 + .012 * soft(t / .6), rim='b', edges='b', bind=BT, both=False, name='waist', lip=.016, th=.007, **R1)
    collar(it, b, H, f, top); shoulders(it, b, f); SB = lambda v: (lambda w: {'Spine1': 1 - w, 'Spine2': w} if 0 < w < 1 else CH if w else WB)(soft((v.z - seam_) / .08))
    it.clear(A.covers(b, 'torso'), only=('shirt',)); under(it, 'shirt', H, hem - .11, hem - .012, lambda a, z: False, share=.70, wide=2., bind=HP); under(it, 'shirt', H, hem - .012, hem + .035, lambda a, z: False, share=.79, wide=2.)
    under(it, 'shirt', H, hem + .035, Z(b, 1.45, 1.385), lambda a, z: hem + .06 < z < Z(b, 1.42, 1.36) and (a < 20 or (a > 138 and not seam_ - .04 < z < seam_ + .15 * f)), bind=SB, share=.88); slim(it, b, 'shirt'); gore(it, b, H, SB, MAIL, seam_ - .04, off=lambda s, t: -.022 + .017 * (1 - soft((s - .12) / .25)), keep_front=62, sink=.010); return it

def collar(it, b, H, f, top):
    plate(it, H, 0, 180, curve((0, top + .004), (.3, top + .016), (1, top + .022)), curve((0, top - .100 * f), (.2, top - .078 * f), (.45, top - .052 * f), (1, top - .040 * f)), cols=(.1, .22, .36, .5, .64, .8), rows=(.5,), off=-.0010, rim='', edges='', bind=CH, center=True, name='gorget', smooth=50)
    if b.k == 0: r = [(1.40, .134, .112, .152, 2.05), (1.47, .110, .096, .134, 2.05), (1.525, .108, .100, .134, 2.05)]
    else: r = [(1.34, .121, .104, .126, 2.05), (1.405, .099, .090, .108, 2.05), (1.46, .097, .093, .106, 2.05)]
    N = Hull(r); t = Z(b, 1.508, 1.446); tp = lambda s: t - .020 * f * (1 - soft(s / .40))
    plate(it, N, 0, 180, tp, lambda s: t - (.082 - .012 * soft(s / .5)) * f, cols=SP(9), rows=(.3, .62), off=.002, rim='t', edges='tb', bind=CH, center=True, name='collar', th=.008, lip=.02, **R2)

def shoulders(it, b, f):
    """Left: the wave rolls over the cap in a crest. Right: a plain rounded cap. Two softly lapped plates below each."""
    J = b.J; h, e = J['LeftArm'], b.E['LeftArm']; d = (e - h).normalized(); o = Vector((-d.z, 0, d.x)).normalized(); o = o if o.x > 0 else -o; q = lambda t, r: (h + (e - h) * t + o * r); r0 = (.088, .083)[b.k]; LA = {'LeftArm': 1}
    P = [*Z(b, [(.112, 1.482), (.132, 1.488), (.160, 1.484)], [(.094, 1.420), (.110, 1.426), (.136, 1.421)]), (h.x + .034 * f, h.z + .097 * f), (h.x + .072 * f, h.z + .070 * f)] + [(p.x, p.z) for p in (q(.16, r0 * 1.10), q(.40, r0 * 1.03), q(.62, r0 * .98), q(.80, r0 * .96))]
    G = Sweep(P, ((0, .080), (.25, .096), (.5, .095), (1, .084)), ((0, .040 * f), (.12, .056 * f), (.30, .082 * f), (.5, .098 * f), (1, .090 * f)), ((0, h.y - .004), (.5, h.y - .006), (1, e.y + (h.y - e.y) * .3)))
    plate(it, G, -44, 44, .19, .40, cols=(.3, .5, .7), rows=(.25, .6), off=lambda s, t: -.060 + .036 * soft(t / .3), rim='', edges='', bind={'LeftShoulder': 1}, role='wrap', ramp=MAIL, name='pad', smooth=60)
    C = (.08, .18, .29, .40, .5, .60, .71, .82, .92); rnd_ = lambda s: math.sin(math.pi * s) ** .8
    A0, A1 = line((0, -38), (.18, -60), (.5, -88), (1, -80)), line((0, 38), (.18, 60), (.5, 88), (1, 80))
    # lower plates first: each edge swells toward the front
    for left in (1, 0):      # the left ones step out like ripples, the right ones lie close, so that side is one rounded form
        S = G if left else flip(G)
        for i, (t0, t1, o_) in enumerate(((.66, .955, -.004), (.46, .790, .003)) if left else ((.50, .870, -.008),)):
            plate(it, S, -80 + 4 * i, 80 - 4 * i, t0, lambda s, t1=t1: t1 - .060 + .060 * rnd_(clamp(s * 1.12 - .06)) + (.020 if left else .060) * math.sin(math.tau * s), cols=C, rows=(.35, .7), off=lambda s, t, o_=o_, k_=(.003, .013)[left]: o_ + k_ * t, rim='blr', edges='blr', bind=LA if left else {'RightArm': 1}, both=False, name='arm_plate', th=.006, lip=.02, **(R2 if left else R3))
    for left in (1, 0):
        S = G if left else flip(G); B = LA if left else {'RightArm': 1}
        bot = (lambda s: .50 + .125 * rnd_(s) - .030 * math.sin(math.tau * s)) if left else (lambda s: .50 + .120 * rnd_(s) + .060 * math.sin(math.tau * s))
        plate(it, S, A0, A1, 0., bot, cols=C, rows=(.10, .26, .44, .62, .80), off=lambda s, t, l=left: (.006 + .012 * (1 - soft(t / .13)) + .009 * soft((t - .5) / .5)) if not l else .008 + .012 * (1 - soft(t / .13)) + .020 * soft((t - .30) / .45) * math.sin(math.pi * s) ** .7, rim='tblr', edges='tblr', bind=B, both=False, name='cap', th=.007, lip=.025, **R1)
        if left:
            S9 = lambda a, h_, o=0.: G(a, h_, o + .0120 + .016 * soft((h_ / .55 - .30) / .45) * math.cos(math.radians(min(90, abs(a)))) ** .7)
            wave(it, S9, [(-66, .36), (-42, .25), (-10, .215), (20, .255), (48, .345), (72, .450)], curve((0, .003), (.25, .028 * f), (.55, .043 * f), (.85, .022 * f), (1, .003)), .0150, B, dn=-1, n=18, name='crest', rise=lambda t: 1 + .5 * math.sin(math.pi * t))

def hands(b):
    it = new(b, 'Poured Gauntlets', 'hands'); glove(it, b, MAIL); J, e = b.J['LeftForeArm'], b.E['LeftForeArm']; d = (e - J).normalized(); L = (e - J).length; B = {'LeftForeArm': 1}; f = (1., .9)[b.k]
    V = Limb(b, ('LeftForeArm',), J, d, (1, 0, .3), ((.012, .016), (.05, .016), (.10, .013), (.15, .0105), (L - .03, .0085), (L - .006, .0100)))
    sh = lambda s, t: .012 * (1 - soft(t / .30)) * (.4 + .6 * math.cos(math.pi * (s - .5))) + .006 * soft((t - .84) / .16) + .0025
    tp = lambda s: -.026 + .058 * soft(abs(2 * s - 1) / .7) - .012 * math.sin(math.tau * s); C = SP(14)
    plate(it, V, -180, 180, tp, lambda s: L - .010 + .012 * math.cos(math.tau * (s - .5)), cols=C, rows=(.12, .30, .52, .76, .9), off=sh, rim='tb', edges='tb', bind=B, name='shell', lip=.03, **R2)
    # the wrapped seam runs from the inner elbow round to the back of the wrist and ends in the one curl
    S4 = lambda a, h, o=0.: V(a, h, o + .0012 + (lambda s: sh(s, clamp((h - tp(s)) / (L - .010 - tp(s)))))((a + 180) / 360 % 1)); ca, ch = 40, L - .043 * f
    wave(it, S4, [(-120, .030), (-86, .052), (-52, .092), (-22, L - .108 * f), (8, L - .070 * f), (24, L - .054 * f)], curve((0, .006), (.3, .0215 * f), (.65, .0205 * f), (1, .0095 * f)), .0066, B, n=16, both=True, name='seam'); curl(it, S4, ca, ch, .0245 * f, .0074 * f, B, start=-2.6, turn=1, turns=1.2, both=True, off=.0035)
    p, x, n, u = hand_frame(b); hh, ht = b.J['LeftHand'], b.E['LeftHand']; hl = (ht - hh).length; hb = tuple(q for q in set(b.dom) if q.startswith('LeftHand') and 'Thumb' not in q); HB_ = {'LeftHand': 1}
    M = Limb(b, hb, hh, ht - hh, n, [(k * hl, .0085) for k in (.05, .3, .6, .85, 1.)], second=(0, 1, 0), half=.012); cc = (.13, .27, .42, .58, .73, .87)
    for h0, h1, o in ((.62, .97, .0010), (.44, .78, .0040), (-.12, .58, .0072)):      # two ripples over the knuckles under one smooth hand plate
        plate(it, M, -62, 106, h0 * hl, lambda s, h1=h1: hl * (h1 - .10 * abs(2 * s - .9) ** 2), cols=cc, rows=(.4, .75), off=lambda s, t, o=o: o + .0025 * t, rim='blr', edges='blr', bind=HB_, name='hand_plate', lip=.010, th=.0045, **R3)
    it.clear(A.covers(b, 'hands'), .002, only=('glove',)); M.tuck(it, 'glove', -.05 * hl, .95 * hl, .0050, lambda u: (u - hh).dot(n) > .0)
    for g in it.parts:
        if g['name'] == 'glove': g.setdefault('over', {}).update({j: {('Left' if v.x > 0 else 'Right') + 'Hand': 1} for j, v in enumerate(g['v']) for q in [Vector((abs(v.x), v.y, v.z)) - hh] if -.02 * hl < q.dot((ht - hh).normalized()) < .92 * hl and q.dot(n) > .008})
    V.tuck(it, 'glove', .0, L - .004, .005); return it

def hip_hull(b):
    if b.k == 0: r = [(.58, .226, .158, .192, 2.2), (.66, .228, .157, .193, 2.2), (.74, .224, .153, .191, 2.2), (.83, .210, .146, .184, 2.2), (.91, .188, .136, .168, 2.2), (.97, .162, .127, .146, 2.2), (1.02, .146, .121, .122, 2.2), (1.06, .138, .117, .112, 2.2)]
    else: r = [(.60, .224, .149, .185, 2.15), (.69, .226, .148, .186, 2.15), (.77, .222, .143, .183, 2.15), (.86, .207, .133, .174, 2.15), (.95, .180, .118, .157, 2.15), (1.01, .148, .109, .124, 2.15), (1.06, .127, .107, .097, 2.15), (1.10, .117, .104, .085, 2.15)]
    return Hull(r)

def legs(b):
    it = new(b, 'Sweeping Leg Armor', 'legs'); trousers(it, low=-.004, ramp=MAIL); H = hip_hull(b); f = (1., .97)[b.k]; bb = Z(b, 1.030, 1.074); up = Z(b, 0., .025); RT = {'RightUpLeg': 1}
    k = dict(role='wrap', ramp=MAIL, rim='', name='mail', edges='br', lip=.012, off=-.016); k['bind'] = lambda v: (lambda w: {'LeftUpLeg': w, 'RightUpLeg': 1 - w})(clamp(.5 + v.x / .16)); plate(it, H, -1.5, 27, bb - .02, Z(b, .690, .716), cols=(.06, .5), rows=(.2, .45, .72), **k)
    k['bind'] = lambda v: (lambda w: {'LeftUpLeg' if v.x > 0 else 'RightUpLeg': w, 'Hips': 1 - w})(max(.02, .4 * clamp((bb - .07 - v.z) / .20))); plate(it, H, 181, 152, bb - .07, Z(b, .700, .726), cols=(.5,), rows=(.25, .5, .75), **{**k, 'off': lambda s, t: -.022 - .010 * t})
    # tapered inner panels, their points turned a little outward
    lp = Z(b, .630, .652); pn = lambda s: lp + .056 * (abs(s - .36) / .64) ** 1.9 + .008 * math.sin(math.tau * s)
    plate(it, H, curve((0, 9), (.45, 12), (1, 21)), curve((0, 44), (.45, 46), (1, 56)), bb - .03, pn, cols=(.14, .28, .42, .6, .8), rows=(.3, .55, .8), off=lambda s, t: -.003 - .026 * (1 - soft(t / .45)), bind=TH, name='panel', rim='lrb', edges='lrb', lip=.03, fill=('metal', dict(ramp=INLAY)), **R2)
    plate(it, H, line((0, 138), (1, 133)), line((0, 172), (1, 169)), bb - .08, lambda s: pn(1 - s), cols=(.2, .4, .58, .72, .86), rows=(.3, .55, .8), off=lambda s, t: -.006 - .020 * (1 - soft(t / .30)), bind=TH, name='panel', rim='lrb', edges='lrb', lip=.03, fill=('metal', dict(ramp=INLAY)), **R2)
    # outer thigh plates stay beneath the sweep
    plate(it, H, 62, 118, Z(b, .80, .83), lambda s: Z(b, .608, .628) + .030 * abs(2 * s - 1) ** 2, cols=(.2, .4, .6, .8), rows=(.35, .7), off=lambda s, t: -.012 + .006 * t - .026 * (1 - soft(t / .6)), bind=TH, name='thigh_plate', rim='lrb', edges='lrb', lip=.03, **R2)
    # four sweeps, laid like water: on each side one long and one short, front and back turned against each other
    sR, sL = Z(b, .655, .676), Z(b, .715, .738); C = (.06, .13, .21, .30, .40, .50, .60, .70, .80, .90)
    def sweep(a0, a1, z0, z1, top, bind, o, name, belly):
        sg = 1 if a1 > a0 else -1; ed = lambda s: mix(z0, z1, s ** .82) - belly * math.sin(math.pi * s) + .012 * math.sin(math.tau * s)
        lo, hi = (a0, a1) if sg > 0 else (a1, a0); g = ed if sg > 0 else (lambda s: ed(1 - s)); cs = C if sg > 0 else tuple(sorted(1 - c for c in C))
        plate(it, H, lo, hi, top, g, cols=cs, rows=(.22, .45, .72), off=lambda s, t: o - .030 * (1 - soft(t / .45)) + .010 * t ** 2 - (0 if o > .023 else .024 * (1 - soft((s if sg > 0 else 1 - s) / .24))), bind=bind, both=False, name=name, rim='b' + ('r' if sg > 0 else 'l'), edges='b' + ('r' if sg > 0 else 'l'), lip=.03, **R1)
    def leaf(a0, a1, z0, z1, bind, o, short=False):
        sg = 1 if a1 > a0 else -1; ed = lambda s: mix(z0, z1, clamp(s + (.10 if short else .13) * math.sin(math.tau * s))) - (.010 if short else .016) * math.sin(3 * math.pi * s) * soft(s / .3)
        g = ed if sg > 0 else (lambda s: ed(1 - s)); cs = C if sg > 0 else tuple(sorted(1 - c for c in C)); e = lambda s: s if sg > 0 else 1 - s
        plate(it, H, min(a0, a1), max(a0, a1), bb + .012, g, cols=cs, rows=(.22, .45, .72), off=lambda s, t: o - .024 * (1 - soft(t / .45)) + .010 * t ** 2 * soft(e(s) / .3), bind=bind, both=False, name='leaf', rim='b', edges='b', lip=.03, **R1)
    sk = lambda k_, z0: lambda L: lambda v: (lambda w: {('Left' if L else 'Right') + 'UpLeg': w, 'Hips': 1 - w} if w > 0 else HP)(k_ * soft((z0 - v.z) / .13)); low = sk(.85, bb - .03); hig = sk(.62, bb - .005)      # the top stays with the hips, so the skirt never opens under the waist
    for bk in (0, 1):
        c = 180 * bk; q = .009 * (1 - bk); a_ = lambda a: c + a
        if not bk:      # in front broad leaves part from the center: each edge falls steeply, swings outward and ends in a roll
            for L, z1 in ((0, sR), (1, sL)):
                g_ = 1 if L else -1; leaf(-2 * g_, 97 * g_, bb - .010, z1, low(L), .012 + .003 * L); leaf(-3 * g_, 97 * g_, bb + .004, z1 + .115, hig(L), .025 + .004 * L, True)
            continue
        sweep(a_(14), a_(-97 + 7 * bk), bb - .062, sR if not bk else sL, bb - .045, low(bk), .004 + q, 'sweep', .030)
        sweep(a_(-10), a_(97 - 7 * bk), bb - .062, sL if not bk else sR, bb - .045, low(1 - bk), .006 + q, 'sweep', .030)
        sweep(a_(-12), a_(97 - 7 * bk), bb - .004, (sL if not bk else sR) + .115, bb + .012, hig(1 - bk), .016 + q, 'upper_sweep', .022)
        sweep(a_(36), a_(-97 + 7 * bk), bb - .004, (sR if not bk else sL) + .115, bb + .012, hig(bk), .024 + q, 'upper_sweep', .022)
    knees(it, b, f)
    for p in it.parts:
        if p['name'] == 'trousers': p.setdefault('over', {}).update({i: HP for i, v in enumerate(p['v']) if v.y > .045 and v.z > Z(b, .86, .885)})
    it.clear(A.covers(b, 'legs'), only=('trousers',)); under(it, 'trousers', H, Z(b, .80, .82), 1.2, lambda a, z: False, share=.82, wide=1.5); under(it, 'trousers', H, bb - .004, 1.2, lambda a, z: False, share=.76, wide=1.5, bind=HP); under(it, 'trousers', H, Z(b, .89, .93), bb - .004, lambda a, z: False, share=.72, wide=1.5, bind=HP); it.shin.tuck(it, 'trousers', .030, .60, .019); it.kneecap.tuck(it, 'trousers', -.09, .10, .020); return it

def knees(it, b, f):
    J, hip, ank = b.J['LeftLeg'], b.J['LeftUpLeg'], b.J['LeftFoot']; up = (J - hip).normalized(); dn = (ank - J).normalized(); FR, O = (0, -1, 0), (1, 0, 0); hz = lambda z: J.z - z; hs = hz; L = (ank - J).length
    K = Limb(b, ('LeftUpLeg', 'LeftLeg'), J, up, FR, ((-.12, .013), (-.08, .014), (-.03, .017), (.0, .018), (.04, .018)), O); K.keel = lambda a, h: .006 * math.exp(-(((a + 180) % 360 - 180) / 34) ** 2)
    G = Limb(b, ('LeftLeg',), J, dn, FR, ((.02, .012), (.09, .013), (.15, .012), (.22, .009), (.29, .008), (L - .085, .011)), O, half=.024); it.shin, it.kneecap = G, K; bt = hs(Z(b, .150, .148)); C = SP(14); u_ = lambda s: abs(2 * s - 1)
    plate(it, G, -180, 180, lambda s: hs(Z(b, .478, .490)) + .030 * (1 - math.cos(math.tau * (s - .5))) * .5, lambda s: bt - .006 + .014 * math.cos(math.tau * (s - .46)), cols=C, rows=(.12, .32, .55, .76, .9), off=lambda s, t: -.003 + .006 * soft(t / .2) + .008 * soft((t - .84) / .16), rim='b', edges='b', bind=KN, name='greave', lip=.03, **R2)
    S3 = lambda a, h, o=0.: G(a, h, o + .0040); wave(it, S3, [(112, hs(Z(b, .452, .464))), (78, hs(Z(b, .405, .414))), (44, hs(Z(b, .345, .352))), (18, hs(Z(b, .290, .294))), (2, hs(Z(b, .245, .248))), (-4, hs(Z(b, .212, .212)))], curve((0, .010), (.3, .031 * f), (.6, .026 * f), (1, .0035)), .0072, KN, n=18, both=True, name='shin_wave')
    # the knee is one long drop of metal, tip downward; the inner side is a little flatter so the two pass each other
    kt, kb = Z(b, .634, .646), Z(b, .418, .431); w = curve((0, 22), (.14, 46), (.34, 60), (.54, 50), (.75, 28), (.9, 12), (1, 4)); inn = lambda s: soft((.34 - s) / .30)
    plate(it, K, lambda t: -.74 * w(t), w, hz(kt), hz(kb), cols=(.10, .22, .34, .5, .66, .78, .90), rows=(.10, .22, .36, .50, .64, .78, .90), off=lambda s, t: .012 + .011 * math.sin(math.pi * clamp(t * .95 + .05)) ** .8 + .003 * soft((t - .6) / .3) - .009 * inn(s), rim='tblr', edges='tblr', bind=TH, name='knee', lip=.018, th=.0065, inside=True, **R1)

def feet(b):
    it = new(b, 'Rippled Shoes', 'feet'); f = (1., .94)[b.k]; FT, TO = {'LeftFoot': 1}, {'LeftToeBase': 1}; top = Z(b, .178, .176)
    F, Q, hq, arch0 = shoe(it, b, SILVER, SOLE, top, finish=True, snug=.003, grow=.0095, nose=True); D, d0, d1 = F.D, F.d0, F.d1; toe = d1 - .078 * f
    def arch(a, d, o=0.): p = arch0(a, d, o + .0065); p.z = max(p.z, .0172); return p
    C = SP(10); u_ = lambda s: abs(2 * s - 1)
    for i, (x0, x1) in enumerate(((toe - .060 * f, toe + .016 * f), (d0 + .085 * f, toe - .036 * f))):
        plate(it, arch, -108, 108, x0, lambda s, x1=x1: x1 + .012 * f * math.cos(math.pi * u_(s)) + .005 * math.sin(math.tau * s), cols=C, rows=(.35, .7), off=lambda s, t, i=i: (.0015 + .0045 * i + .004 * t) * (1 - soft((u_(s) - .66) / .3)) - .003 * soft((u_(s) - .8) / .2), rim='b', edges='b', bind=FT, name='foot_plate', lip=.018, inside=True, **R3)
    for p in it.parts:
        if p['name'] == 'sole': p.setdefault('over', {}).update({i: {('Left' if v.x > 0 else 'Right') + 'Foot': 1} for i, v in enumerate(p['v']) if Vector((abs(v.x), v.y, v.z)).dot(D) < d0 + .10})
        if p['name'] != 'quarter': continue
        LR = 'Left' if sum(v.x for v in p['v']) > 0 else 'Right'; w = lambda v: soft((v.z - .108) / (top - .118)); p.setdefault('over', {}).update({i: {LR + 'Foot': 1 - w(v), LR + 'Leg': w(v)} if 0 < w(v) < 1 else {LR + ('Leg' if w(v) else 'Foot'): 1} for i, v in enumerate(p['v'])})
    return it

def head(b):
    it = new(b, 'Crested Helm', 'head'); M = Head(b, .011); f = (1., .95)[b.k]; eye, chin, ap = Z(b, 1.592, 1.552), Z(b, 1.488, 1.438), Z(b, 1.732, 1.692); rx, rf, cy = M.rx, M.ry, M.cy; fr = lambda x, y, h: Vector((x, cy - y, h)); z0 = eye + .026
    dome = [(z0 + (ap - z0) * u, q, q * 1.03, q * 1.05, 2.1) for u in (0., .25, .47, .66, .82, .93) for q in [math.sqrt(1 - u * u)]]
    r = sorted([(chin - .02, .80, .86, .88, 2.1), (chin + .04, .92, .99, .98, 2.1), (eye - .02, .99, 1.03, 1.04, 2.1), (ap, .001, .001, .001, 2.)] + dome); H = Hull([(z, w * rx, a * rf, c * rf, k) for z, w, a, c, k in r], fr); H.keel = lambda a, h: .017 * math.exp(-(a / 24) ** 2) * soft((eye + .075 - h) / .07)
    sl = lambda s: eye + .012 - .010 * (1 - soft(s / .5)); C = (.045, .10, .18, .28, .39, .50, .61, .72, .82, .90, .955); nb = chin + Z(b, .046, .026)
    plate(it, H, 0, 180, ap, lambda s: mix(sl(s * 2), nb + .02, soft((s - .38) / .12)), cols=C, rows=(.07, .15, .25, .38, .54, .72, .87), off=0., rim='', edges='', bind=HD, center=True, name='skull', smooth=60)
    plate(it, H, 0, 82, lambda s: sl(s) + (.034 * (1 - soft(s / .95)) + .009) * f, lambda s: sl(s) - .002, cols=SP(8), rows=(.5,), off=lambda s, t: .0050 - .0035 * soft((s - .6) / .4), rim='b', edges='tbr', bind=HD, center=True, name='brow', lip=.010, **R3)
    dk = lambda a, h, o=0.: H(a, h, o - .0045); plate(it, dk, 0, 92, lambda s: sl(s) + .012, chin + .006, cols=(.2, .45, .72, .89), rows=(.12, .3, .6), off=0., rim='', edges='', bind=HD, center=True, name='slit', role='dark', ramp=('#0b0f12', '#11171b', '#192025', '#242d33'), smooth=60)
    face(it, H, sl, eye, chin - .014 * f, f)
    plate(it, H, 180, 80, nb + .080, lambda s: nb - (.010, .000)[b.k] + .012 * s, cols=SP(7), rows=(.3, .55, .8), off=lambda s, t: .0020 + .0045 * (1 - soft((s - .7) / .3)) * soft(t / .3) + .022 * f * soft((t - .25) / .75) ** 1.4 * (1 - .75 * soft((s - .55) / .45)), rim='b', edges='tbr', bind=HD, center=True, name='neck_guard', lip=.03, **R2)
    # the wave: from behind the right cheek over the crown, then it leaves the helmet and curls to the left
    S5 = lambda a, h, o=0.: H(a, h, o + .0020); wave(it, S5, [(-118, eye - .018), (-96, eye + .030), (-74, eye + .066), (-50, eye + .096), (-26, eye + .118 * f), (4, eye + .130 * f)], curve((0, .006), (.3, .022 * f), (.65, .030 * f), (1, .004)), .0085, HD, n=18)
    c0 = Vector((0, cy, z0))
    def snap(p, o):
        d = p - c0; k_ = math.sqrt((d.x / rx) ** 2 + (d.y / (rf * (1.03 if d.y < 0 else 1.05))) ** 2 + (max(0., d.z) / (ap - z0)) ** 2); q = c0 + d / k_; return q + (q - c0).normalized() * o
    P = [H(-78, eye + .040 * f), H(-56, eye + .080 * f), Vector((-.030 * f, cy - .066 * f, ap - .020)), Vector((-.010 * f, cy - .020 * f, ap - .001)), Vector((.006 * f, cy + .030 * f, ap - .004)), Vector((.014 * f, cy + .070 * f, ap - .004)), Vector((.018 * f, cy + .104 * f, ap - .002)), Vector((.019 * f, cy + .124 * f, ap - .018)), Vector((.016 * f, cy + .114 * f, ap - .036)), Vector((.013 * f, cy + .101 * f, ap - .033))]
    fr_ = curve((0, 0), (.50, 0), (.66, .55), (.76, 1), (1, 1)); Q_ = catmull(P, 3); Q_ = [snap(q, 0.).lerp(q, soft((i / (len(Q_) - 1) - .45) / .15)) for i, q in enumerate(Q_)]
    swell(it, Q_, curve((0, .010), (.16, .022), (.27, .046), (.40, .066), (.58, .062), (.72, .040), (.86, .020), (1, .003)), curve((0, -.006), (.16, -.005), (.27, .006), (.40, .027), (.55, .037), (.70, .025), (.86, .011), (1, .002)), fr_, snap, f, lambda p, u: p - c0 if u < .7 else p - Vector((.014 * f, cy + .100 * f, ap - .024)))
    bead(it, S5, 84, eye + .020, .0135 * f, HD, off=.005); aventail(it, b, H, chin, f); return it

def catmull(P, m):
    Q = [P[0]]
    for i in range(len(P) - 1):
        a, b_, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for j in range(1, m + 1): t = j / m; Q.append(((b_ * 2) + (c - a) * t + (a * 2 - b_ * 5 + c * 4 - d) * t * t + (b_ * 3 - a - c * 3 + d) * t ** 3) * .5)
    return Q

def face(it, H, sl, eye, zb, f):
    """A calm, rounded face plate with one soft upright slot a side, cut right through."""
    g_ = .0165 * f; W = 88; S = lambda s, z, o=0.: H(s * W, z, .0075 - .003 * abs(s) + o); low = lambda s: zb + .046 * f * abs(s) ** 1.7; tp = lambda s: sl(abs(s) * 1.05) - g_ + (.030 * soft((abs(s) - .78) / .12)); c, hw = .235, .034
    xs = sorted({round(g * q, 4) for q in (c - hw, c - hw * .4, c + hw * .4, c + hw, .10, .40, .55, .70, .80, .90, 1.) for g in (-1, 1)} | {0.}); m = len(xs); on = lambda j: c - hw < abs((xs[j] + xs[j + 1]) / 2) < c + hw
    rd = lambda s: math.sqrt(max(0., 1 - ((abs(s) - c) / (hw * 1.02)) ** 2)) if abs(abs(s) - c) <= hw + 1e-6 else 0.; mid = eye - .050 * f; half = .026 * f
    Zs = lambda s: (tp(s), mid + half * mix(.72, 1., rd(s)), mid - half * mix(.72, 1., rd(s)), mix(low(s), mid - half, .45), low(s)); v = [S(s, z, o) for o in (0., -.0055) for z_ in range(5) for s in xs for z in [Zs(s)[z_]]]; I = lambda o, i, j: o * 5 * m + i * m + j; F = []; T = []; ref = []
    ax = lambda j: S((xs[j] + xs[j + 1]) / 2, mid, .01) - S((xs[j] + xs[j + 1]) / 2, mid); solid = {(i, j) for i in range(4) for j in range(m - 1) if not (i == 1 and on(j))}
    for i, j in solid:
        F.append([I(0, i, j), I(0, i + 1, j), I(0, i + 1, j + 1), I(0, i, j + 1)]); T.append(0.); ref.append(ax(j))
        for (di, dj), (a, e), r in (((-1, 0), ((i, j), (i, j + 1)), U), ((1, 0), ((i + 1, j), (i + 1, j + 1)), -U), ((0, -1), ((i, j), (i + 1, j)), -X), ((0, 1), ((i, j + 1), (i + 1, j + 1)), X)):
            if (i + di, j + dj) not in solid: F.append([I(0, *a), I(0, *e), I(1, *e), I(1, *a)]); T.append(.12); ref.append(r)
    G = [q if (v[q[1]] - v[q[0]]).cross(v[q[2]] - v[q[0]]).dot(r) > 0 else q[::-1] for q, r in zip(F, ref)]; it.put(v, G, 'metal', HD, None, False, tone=T, closed=False, name='face', smooth=50)

def aventail(it, b, H, chin, f):
    """Mail from the helmet's rim down into the collar."""
    z1, z0 = chin + .055, Z(b, 1.452, 1.398); wn = (.086, .074)[b.k]; N = Hull([(z0, wn * 1.02, .066 * f, (.106, .094)[b.k], 2.1), (chin, wn, .074 * f, (.104, .092)[b.k], 2.1)]); zi = chin + .030; chn = lambda a, z: .016 * b.k * soft(1 - abs(a) / 45) * soft((z - chin + .025) / .02); drape = lambda a, z, o=0.: N(a, z, o + chn(a, z)).lerp(H(a, z, o - .0075), soft((z - chin + .004) / (zi - chin + .004)))
    plate(it, drape, 0, 180, z1, curve((0, z0), (.32, z0 + .006), (.52, mix(z0, chin, .8)), (.70, chin - .034), (1, chin - .042)), cols=(.08, .18, .30, .42, .55, .68, .84), rows=(.27, .44, .58, .76), off=0., rim='', bevel='b', edges='b', th=.005, lip=.01, bind=lambda v: (lambda w: {'Head': w, 'Neck': 1 - w} if w > 0 else {'Neck': 1})(clamp((v.z - chin + .01) / .04)), center=True, role='wrap', ramp=MAIL, name='aventail', smooth=60)

A.SETS['stillsilver'] = dict(torso=torso, hands=hands, legs=legs, feet=feet, head=head)
