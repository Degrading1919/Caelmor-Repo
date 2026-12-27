# Dawnmetal: the least detail and the best curves in the game. Reference: benchmarks/references/Plate/11 Dawnmetal.png, build brief: benchmarks/briefs/plate/11_DAWNMETAL.md.
# What makes it its own: few, long, slender plates without rim, rivet or buckle, and one pale line that forks at the collarbones and runs down the whole body.
import armour as A, wear
from wear import Worn, shirt, trousers
from plates import *
from hide import cord
from hide import shoe
from fur import local
from plate import close_crown, Hull, Sweep, Limb, under, gore, plate, curve, line, soft, clamp, mix, seat
from slab import slim, nape
DAWN = ('#6d5530', '#a5874f', '#c9ad70', '#efdcaa'); RAY = ('#cbb98f', '#e6d9b4', '#f6eed5', '#fffbee'); IVORY = ('#8d8064', '#b9ab89', '#d6caab', '#efe6cd'); MAIL = ('#171412', '#27221e', '#39322c', '#574d44'); DARK = ('#0a0807', '#130f0d', '#1c1714', '#28211d'); SOLE = ('#4d3b22', '#775e36', '#96794a', '#b99c69')
new = lambda b, n, slot: Worn(b, 'x', 'Dawnmetal ' + n, slot, 'steel', 9000, metal=DAWN); Z = lambda b, m, f: (m, f)[b.k]; CH, WB, HP, TH, KN, HD = {'Spine2': 1}, {'Spine1': 1}, {'Hips': 1}, {'LeftUpLeg': 1}, {'LeftLeg': 1}, {'Head': 1}
SP = lambda n: tuple(i / n for i in range(1, n)); E = dict(rim='', bw=.0065, bd=.0030, th=.0045, smooth=66)      # no border anywhere: every edge only thins and catches the light

def ray(it, S, path, bind, n=16, hw=.0032, up=.0022, dn=1, both=True, ends=(1., 1.)):
    """The line of light: a slim inlaid band along a path of (angle, height)."""
    T = [i / (len(path) - 1) for i in range(len(path))]; A_, H_ = (curve(*[(t, p[k]) for t, p in zip(T, path)]) for k in (0, 1)); pf = ((-1.55, -.0022), (-1., up), (1., up), (1.55, -.0022)); m = 4; v = []; c = []
    for i in range(n + 1):
        t = i / n; e = .5 / n; at = local(S, A_(t), H_(t), dn); o = at(0, 0, 0); ex, ey = (at(1e-3, 0, 0) - o) * 1e3, (at(0, 1e-3, 0) - o) * 1e3; d = S(A_(min(1, t + e)), H_(min(1, t + e))) - S(A_(max(0, t - e)), H_(max(0, t - e))); x, y = d.dot(ex), d.dot(ey); L = math.hypot(x, y) or 1; x, y = x / L, y / L; w = hw * mix(ends[0], ends[1], t); c.append(at(0, 0, -.05)); v += [at(-y * w * u, x * w * u, q) for u, q in pf]
    g = (n // 2) * m + 1; way = (v[g + 1] - v[g]).cross(v[g + m] - v[g]).dot(v[g] - c[n // 2]) > 0; F = [[i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j] for i in range(n) for j in range(3)]
    it.put(v, F if way else [q[::-1] for q in F], 'metal', bind, None, both, tone=.05, closed=False, name='ray', smooth=70, ramp=RAY)

side_ = lambda a: (lambda u: (u, 0) if u <= 90 else (180 - u, 1))(abs((a + 180) % 360 - 180))
def chest_hull(b):
    f = (1., .88)[b.k]; z0 = Z(b, 1.326, 1.298)
    if b.k == 0: r = [(1.03, .136, .113, .111, 2.15), (1.08, .131, .113, .105, 2.1), (1.14, .139, .120, .117, 2.15), (1.22, .168, .146, .155, 2.3), (1.29, .188, .162, .184, 2.35), (1.35, .188, .140, .188, 2.35), (1.40, .178, .101, .179, 2.4), (1.435, .152, .076, .163, 2.3), (1.465, .117, .064, .142, 2.2), (1.49, .100, .062, .128, 2.1)]
    else: r = [(1.075, .119, .101, .086, 2.1), (1.11, .113, .103, .080, 2.1), (1.16, .124, .115, .092, 2.15), (1.205, .143, .134, .117, 2.25), (1.25, .155, .143, .134, 2.3), (1.29, .159, .130, .139, 2.35), (1.335, .153, .092, .132, 2.4), (1.37, .131, .067, .121, 2.3), (1.40, .103, .064, .107, 2.2), (1.425, .088, .066, .098, 2.1)]
    H = Hull(r); H.fork = lambda u: z0 + Z(b, .098, .072) * clamp(u / 58, 0, 1.2) ** .46
    def keel(a, h):      # soft ridges under the line, so the light breaks along it; between the branches the metal lies a little lower
        u, bk = side_(a); k = (.0150, -.0065)[bk]; below = soft((z0 + .02 - h) / .05); return k * math.exp(-(u / (14 if bk else 21)) ** 1.5) * below * soft((h - r[0][0]) / .06) + (0. if bk else .0065 * math.exp(-((h - H.fork(u)) / (.021 * f)) ** 2) * soft(u / 14) * (1 - soft((u - 50) / 16)))
    H.keel = keel; return H

def torso(b):
    it = new(b, 'Unbroken Plate', 'torso'); shirt(it, ramp=MAIL, hem=.028, collar=.006); nape(it, b); H = chest_hull(b); f = (1., .88)[b.k]; top, hem, m0 = Z(b, 1.462, 1.396), Z(b, 1.040, 1.084), Z(b, 1.150, 1.170)
    SB = lambda v: (lambda w: {'Spine1': 1 - w, 'Spine2': w} if 0 < w < 1 else CH if w else WB)(soft((v.z - hem) / .27)); nk = lambda u: top - .050 * f * (1 - soft(u / .85))
    sd = curve((0, 81), (.14, 70), (.32, 67), (.50, 72), (.68, 83), (.82, 89.5), (1, 90.5)); sb = curve((0, 58), (.12, 54), (.32, 58), (.50, 68), (.68, 81), (.82, 89.5), (1, 90.5)); C = (.045, .10, .17, .25, .33, .41, .46, .5, .54, .59, .67, .75, .83, .90, .955); R = (.06, .13, .20, .27, .34, .42, .50, .59, .69, .80, .90)
    for back in (0, 1):
        c0 = 180 * back; s_ = sb if back else sd
        plate(it, H, lambda t: c0 - s_(t), lambda t: c0 + s_(t), (lambda s: nk(abs(2 * s - 1))) if not back else (lambda s: top - .010 * (1 - abs(2 * s - 1))), hem, cols=C, rows=R, off=(lambda s, t: .0095 - .006 * soft((abs(2 * s - 1) - .78) / .2) * soft((.8 - t) / .2)) if back else .0095, bevel='tlr', edges='tlr', lip=.02, bind=SB, both=False, name='back' if back else 'breast', **E)
        S8 = lambda a, h, o=0.: H(a, h, o + .0095); zf = H.fork(0)
        ray(it, S8, [(c0, hem + .03), (c0, mix(hem, zf, .3)), (c0, mix(hem, zf, .65)), (c0, zf + .002)], SB, n=22, both=False)
        sg = -1 if back else 1; ray(it, S8, [(c0 + sg * u, H.fork(u)) for u in (0, 1.2, 4, 9, 17, 27, *((36, 45) if back else (42, 60)))], SB, n=22, ends=(1., .55))
    collar(it, b, H, f, top); shoulders(it, b, f)
    it.clear(A.covers(b, 'torso'), only=('shirt',)); under(it, 'shirt', H, hem - .11, hem - .012, lambda a, z: False, share=Z(b, .70, .60), wide=2., bind=HP); under(it, 'shirt', H, hem - .012, hem + .035, lambda a, z: False, share=.79, wide=2.)
    under(it, 'shirt', H, hem + .035, Z(b, 1.45, 1.385), lambda a, z: hem + .06 < z < Z(b, 1.42, 1.36) and (a < 22 or a > 138), bind=SB, share=.88); slim(it, b, 'shirt'); gore(it, b, H, SB, MAIL, m0 - .06, off=lambda s, t: -.022 + .017 * (1 - soft((s - .12) / .25)), keep_front=62, sink=.008)
    for p in it.parts:      # behind, the cloth lies deeper, so it cannot break over the edge of the plate when an arm swings back
        if p['name'] != 'shirt': continue
        for i, v in enumerate(p['v']):
            if v.y < .02 or not m0 < v.z < Z(b, 1.465, 1.40): continue
            q = H.q(v.z); e = (abs(v.x / H.w(v.z)) ** q + abs(v.y / H.b(v.z)) ** q) ** (1 / q); m = 1 - .20 * soft((v.y - .02) / .05)
            if m < e < 1.15: p['v'][i] = Vector((v.x * m / e, v.y * m / e, v.z))
            k_ = .85 * (1 - soft((e - 1.) / .35)) * soft((v.z - Z(b, 1.27, 1.23)) / .05) * soft((v.y - .01) / .04)      # and round the shoulder blade it moves mostly with the plate
            if k_ > .01:
                o = {n: x * (1 - k_) for n, x in b.weights(v).items()}
                for n, x in SB(v).items(): o[n] = o.get(n, 0) + x * k_
                p.setdefault('over', {})[i] = o
    for p in it.parts:      # the shirt's hem below the waist band would stick out at the hips
        if p['name'] == 'shirt': k_ = [i for i, q in enumerate(p['f']) if min(p['v'][x].z for x in q) > hem - .030]; p['tone'] = [p['tone'][i] for i in k_]; p['f'] = [p['f'][i] for i in k_]
    return it

def collar(it, b, H, f, top):
    """Low and smooth, with one soft dip: it rises out of the chest without a second tier."""
    r = [(1.41, .150, .104, .166, 2.05), (1.445, .126, .096, .148, 2.05), (1.470, .110, .092, .136, 2.05), (1.515, .106, .097, .131, 2.05)] if b.k == 0 else [(1.35, .134, .096, .130, 2.05), (1.385, .110, .088, .114, 2.05), (1.408, .099, .088, .106, 2.05), (1.450, .094, .090, .103, 2.05)]
    N = Hull(r); t = Z(b, 1.496, 1.436); plate(it, N, 0, 180, lambda s: t - .026 * f * (1 - soft(s / .45)), lambda s: Z(b, 1.412, 1.352) - .050 * soft((s - .3) / .2), cols=SP(9), rows=(.3, .65), off=lambda s, t: .002 + .004 * (1 - soft(t / .4)), bevel='t', edges='t', bind=CH, center=True, name='collar', lip=.03, **E)

def shoulders(it, b, f):
    J = b.J; h, e = J['LeftArm'], b.E['LeftArm']; d = (e - h).normalized(); o = Vector((-d.z, 0, d.x)).normalized(); o = o if o.x > 0 else -o; q = lambda t, r: (h + (e - h) * t + o * r); r0 = (.084, .079)[b.k]; LA = {'LeftArm': 1}
    P = [*Z(b, [(.116, 1.474), (.136, 1.480), (.160, 1.476)], [(.096, 1.413), (.112, 1.419), (.136, 1.414)]), (h.x + .032 * f, h.z + .088 * f), (h.x + .066 * f, h.z + .064 * f)] + [(p.x, p.z) for p in (q(.16, r0 * 1.10), q(.40, r0 * 1.04), q(.62, r0 * .99), q(.80, r0 * .95))]
    G = Sweep(P, ((0, .080), (.25, .094), (.5, .092), (1, .082)), ((0, .030 * f), (.12, .050 * f), (.30, .076 * f), (.5, .091 * f), (1, .085 * f)), ((0, h.y - .004), (.5, h.y - .006), (1, e.y + (h.y - e.y) * .3)))
    C = (.07, .16, .26, .38, .5, .62, .74, .84, .93); rn = lambda s: math.sqrt(max(0., 1 - abs(2 * s - 1) ** 2.4)); A0, A1 = line((0, -34), (.18, -58), (.5, -82), (1, -70)), line((0, 34), (.18, 58), (.5, 82), (1, 70))
    plate(it, G, -40, -6, .19, .40, cols=(.3, .5, .7), rows=(.25, .6), off=lambda s, t: -.060 + .036 * soft(t / .3), rim='', edges='', bind={'LeftShoulder': 1}, role='wrap', ramp=MAIL, name='pad', smooth=60)
    plate(it, G, -76, 76, .44, lambda s: .630 + .135 * rn(s), cols=C, rows=(.3, .65), off=lambda s, t: -.004 + .006 * t, bevel='blr', edges='blr', bind=LA, name='arm_plate', lip=.02, inside=True, **E)
    plate(it, G, A0, A1, 0., lambda s: .40 + .185 * rn(s), cols=C, rows=(.08, .20, .34, .50, .66, .83), off=lambda s, t: .006 + .008 * math.sin(math.pi * clamp(t * .9 + .05)), bevel='tblr', edges='tblr', bind=LA, name='cap', lip=.025, inside=True, **E)

def hands(b):
    it = new(b, 'Long Gauntlets', 'hands'); glove(it, b, MAIL); J, e = b.J['LeftForeArm'], b.E['LeftForeArm']; d = (e - J).normalized(); L = (e - J).length; B = {'LeftForeArm': 1}; f = (1., .9)[b.k]
    V = Limb(b, ('LeftForeArm',), J, d, (1, 0, .3), ((.012, .013), (.05, .015), (.10, .0135), (.15, .0110), (L - .03, .0085), (L - .006, .0095))); V.keel = lambda a, h: .0050 * math.exp(-(((a + 180) % 360 - 180) / 26) ** 2)
    c_ = lambda s: math.cos(math.pi * clamp(abs(2 * s - 1), 0, 1)) * .5 + .5; tp = lambda s: .040 - .078 * f * c_(s) ** 1.6; bt = lambda s: L - .012 + .014 * c_(s); sh = lambda s, t: .003 + .010 * (1 - soft(t / .30)) * c_(s) + .004 * soft((t - .85) / .15)
    plate(it, V, -180, 180, tp, bt, cols=SP(16), rows=(.10, .25, .45, .66, .85), off=sh, bevel='tb', edges='tb', bind=B, name='shell', lip=.03, **E)
    S4 = lambda a, h, o=0.: V(a, h, o + sh(.5, clamp((h - tp(.5)) / (bt(.5) - tp(.5))))); ray(it, S4, [(0, tp(.5) + .010), (0, .03), (0, L * .5), (0, L - .004)], B, n=14, ends=(.6, 1.))
    p, x, n, u = hand_frame(b); hh, ht = b.J['LeftHand'], b.E['LeftHand']; hl = (ht - hh).length; hb = tuple(q for q in set(b.dom) if q.startswith('LeftHand') and 'Thumb' not in q); HB_ = {'LeftHand': 1}
    M = Limb(b, hb, hh, ht - hh, n, [(k * hl, .0085) for k in (.05, .3, .6, .85, 1.)], second=(0, 1, 0), half=.012); cc = (.13, .27, .42, .58, .73, .87)
    for h0, h1, o in ((.50, .93, .0015), (-.12, .60, .0055)): plate(it, M, -60, 104, h0 * hl, lambda s, h1=h1: hl * (h1 - .13 * abs(2 * s - .95) ** 2), cols=cc, rows=(.25, .5, .75), off=lambda s, t, o=o: o + .0025 * t, bevel='blr', edges='blr', bind=HB_, name='hand_plate', lip=.010, **{**E, 'bw': .005, 'th': .004})
    it.clear(A.covers(b, 'hands'), .002, only=('glove',)); M.tuck(it, 'glove', -.05 * hl, .93 * hl, .0050, lambda u: (u - hh).dot(n) > .0)
    for g in it.parts:
        if g['name'] == 'glove': g.setdefault('over', {}).update({j: {('Left' if v.x > 0 else 'Right') + 'Hand': 1} for j, v in enumerate(g['v']) for q in [Vector((abs(v.x), v.y, v.z)) - hh] if -.02 * hl < q.dot((ht - hh).normalized()) < .92 * hl and q.dot(n) > .008})
    V.tuck(it, 'glove', .0, L - .001, .009); return it

def hip_hull(b):
    if b.k == 0: r = [(.58, .212, .152, .186, 2.15), (.66, .214, .152, .187, 2.15), (.74, .211, .149, .185, 2.15), (.83, .200, .143, .179, 2.15), (.91, .181, .134, .165, 2.15), (.97, .157, .126, .143, 2.15), (1.02, .143, .120, .120, 2.15), (1.06, .137, .117, .111, 2.15)]
    else: r = [(.60, .212, .144, .179, 2.1), (.69, .214, .144, .180, 2.1), (.77, .211, .140, .178, 2.1), (.86, .199, .131, .170, 2.1), (.95, .175, .117, .154, 2.1), (1.01, .146, .108, .122, 2.1), (1.06, .126, .106, .096, 2.1), (1.10, .117, .104, .085, 2.1)]
    return Hull(r)

def legs(b):
    it = new(b, 'Leaf Leg Armor', 'legs'); trousers(it, low=-.004, ramp=MAIL); H = hip_hull(b); f = (1., .97)[b.k]; belt = Z(b, 1.066, 1.108); bb = belt - .040; q0 = Z(b, 0., .026); z = lambda m: m + q0
    BT = lambda v: (lambda w: {'Spine': w, 'Hips': 1 - w} if 0 < w < 1 else {'Spine': 1} if w else HP)(1 - soft((v.y + .03) / .12)); fw = lambda v: soft((-v.y - .01) / .07); mid = lambda k_: lambda v: (lambda w, x: {'LeftUpLeg': w * x, 'RightUpLeg': w * (1 - x), 'Hips': 1 - w} if w > 0 else HP)(mix(k_, 1., fw(v)) * soft((bb - mix(.02, -.01, fw(v)) - v.z) / mix(.22, .14, fw(v))), clamp(.5 + v.x / mix(.16, .12, fw(v)))); B = mid(.86)
    plate(it, H, 0, 180, belt, bb, cols=SP(10), rows=(.5,), off=lambda s, t: .017 + .003 * math.sin(math.pi * t), bevel='tb', edges='tb', bind=BT, center=True, role='wrap', ramp=IVORY, name='waist_band', **{**E, 'th': .007, 'bw': .008})
    sink = lambda t, d=.024, e=.40: -d * (1 - soft(t / e))
    BO = lambda v: (lambda w, x: {'LeftUpLeg': w * x, 'RightUpLeg': w * (1 - x), 'Hips': 1 - w} if w > 0 else HP)(.97 * soft((bb + .01 - v.z) / .13), clamp(.5 + v.x / .23))      # the oval turns as one piece: the two thighs share it broadly
    # a strip of mail closes the top of the gap; it ends hidden under the front plate, because the trousers below are dark already
    plate(it, H, -30, 30, bb - .01, lambda s: z(.805), cols=SP(9), rows=SP(7), off=lambda s, t: -.028 + .004 * t, rim='', bevel='b', edges='b', bind=BO, both=False, role='wrap', ramp=MAIL, name='mail', lip=.012, smooth=66)
    # behind, one smooth tail plate beneath the hip plates
    plate(it, H, 126, 234, bb - .03, lambda s: z(.680) + .070 * abs(2 * s - 1) ** 2.2, cols=SP(12), rows=(.2, .4, .6, .8), off=lambda s, t: -.004 + sink(t) + .004 * t, bevel='blr', edges='blr', bind=B, both=False, name='tail', lip=.03, **E)
    # one long leaf on each hip. Its front edge falls in a single curve; behind, the two meet at the spine line
    def BL(v):      # under the oval the leaf moves with it, lower down and at the sides with its own thigh
        q = soft((.105 - abs(v.x)) / .05) * soft((v.z - z(.735)) / .10) * soft((-v.y - .03) / .04); m = {}
        for w, k_ in ((B(v), 1 - q), (BO(v), q)):
            for n_, g in w.items(): m[n_] = m.get(n_, 0.) + g * k_
        return {n_: g for n_, g in m.items() if g > 1e-4}
    leaf = curve((0, z(.930)), (.10, z(.850)), (.24, z(.735)), (.38, z(.655)), (.50, z(.622)), (.60, z(.640)), (.74, z(.720)), (.88, z(.805)), (1, z(.850)))
    plate(it, H, 10, 179.6, bb + .010, leaf, cols=(.05, .10, .17, .24, .31, .38, .45, .52, .60, .68, .76, .84, .92), rows=(.10, .22, .36, .50, .64, .80), off=lambda s, t: .009 + sink(t, .013, .22) + .007 * t * math.sin(math.pi * clamp(s * 1.05)), bevel='bl', edges='bl', bind=BL, name='hip_leaf', lip=.03, **E)
    # in front a shorter oval over both
    ov = lambda s: z(.772) + .170 * (1 - math.sqrt(max(0., 1 - abs(2 * s - 1) ** 2.2))); so = lambda s, t: .025 + sink(t, .018, .16) + .004 * t; plate(it, H, -31, 31, bb + .010, ov, cols=(.05, .13, .24, .37, .5, .63, .76, .87, .95), rows=(.2, .4, .6, .8), off=so, bevel='blr', edges='blr', bind=BO, both=False, name='front_oval', lip=.03, **E)
    zt = bb - .004; ray(it, lambda a, h, o=0.: H(a, h, o + so(.5, clamp((bb + .010 - h) / (bb + .010 - z(.772))))), [(0, zt), (0, z(.93)), (0, z(.85)), (0, z(.778))], BO, n=10, both=False, ends=(1., .7))
    ray(it, lambda a, h, o=0.: H(a, h, o + .009 + sink(clamp((bb + .010 - h) / (bb + .010 - z(.850))), .013, .22)), [(180, zt), (180, z(.95)), (180, z(.90)), (180, z(.854))], B, n=10, both=False)
    BF = lambda v: BL(v) if v.y < 0 else B(v) if v.z < Z(b, .89, .93) else HP      # in front the trousers move with the plates over them
    knees(it, b, f)
    for p in it.parts:
        if p['name'] == 'trousers': p.setdefault('over', {}).update({i: HP for i, v in enumerate(p['v']) if v.y > .045 and v.z > Z(b, .86, .885)})
    it.clear(A.covers(b, 'legs'), only=('trousers',)); under(it, 'trousers', H, Z(b, .80, .82), 1.2, lambda a, z: False, share=.76, wide=1.5, bind=BF); under(it, 'trousers', H, bb - .004, 1.2, lambda a, z: False, share=.74, wide=1.5, bind=HP); under(it, 'trousers', H, Z(b, .89, .93), bb - .004, lambda a, z: False, share=.68, wide=1.5, bind=BF); seat(it, H, Z(b, .770, .795), bb - .004, B, share=.66); it.shin.tuck(it, 'trousers', .030, .60, .012); it.kneecap.tuck(it, 'trousers', -.09, .10, .015); return it

def knees(it, b, f):
    J, hip, ank = b.J['LeftLeg'], b.J['LeftUpLeg'], b.J['LeftFoot']; up = (J - hip).normalized(); dn = (ank - J).normalized(); FR, O = (0, -1, 0), (1, 0, 0); hz = lambda z: J.z - z; L = (ank - J).length; an = lambda a: (a + 180) % 360 - 180
    K = Limb(b, ('LeftUpLeg', 'LeftLeg'), J, up, FR, ((-.12, .013), (-.08, .014), (-.03, .016), (.0, .017), (.04, .016)), O); K.keel = lambda a, h: .0065 * math.exp(-(an(a) / 30) ** 2)
    G = Limb(b, ('LeftLeg',), J, dn, FR, ((.02, .008), (.09, .010), (.15, .010), (.22, .008), (.29, .007), (L - .085, .010)), O, half=.024); G.keel = lambda a, h: .0050 * math.exp(-(an(a) / 24) ** 2); it.shin, it.kneecap = G, K; bt = hz(Z(b, .146, .144)); tz = hz(Z(b, .470, .482))
    tp = lambda s: tz + .038 * f * math.exp(-((s - .5) / .085) ** 2) + .020 * abs(2 * s - 1) ** 2; bot = lambda s: bt - .010 + .016 * math.exp(-((s - .5) / .2) ** 2); go = lambda s, t: .001 + .005 * (1 - soft(t / .2)) + .005 * soft((t - .86) / .14)
    plate(it, G, -180, 180, tp, bot, cols=(.08, .17, .26, .34, .40, .45, .5, .55, .60, .66, .74, .83, .92), rows=(.10, .25, .42, .58, .72, .82, .91), off=go, bevel='tb', edges='tb', bind=KN, name='greave', lip=.03, **E)
    S4 = lambda a, h, o=0.: (lambda s: G(a, h, o + go(s, clamp((h - tp(s)) / (bot(s) - tp(s))))))((an(a) + 180) / 360); fk = hz(Z(b, .400, .410)); ray(it, S4, [(0, bot(.5) - .003), (0, mix(fk, bt, .6)), (0, mix(fk, bt, .3)), (0, fk)], KN, n=16)
    for sg in (-1, 1): ray(it, S4, [(0, fk), (sg * 7, fk - .020 * f), (sg * 20, mix(fk, tz, .62)), (sg * 38, tz + .012)], KN, n=9, ends=(1., .6))
    kt, kb = Z(b, .622, .634), Z(b, .452, .464); w = curve((0, 14), (.10, 34), (.28, 49), (.48, 54), (.70, 46), (.88, 29), (1, 13)); inn = lambda s: soft((.34 - s) / .30); ko = lambda s, t: .005 + .015 * math.sin(math.pi * clamp(t * .92 + .04)) ** .8 - .006 * inn(s)
    plate(it, K, lambda t: -Z(b, .74, .80) * w(t), w, hz(kt), hz(kb), cols=(.10, .22, .34, .42, .5, .62, .76, .90), rows=(.10, .22, .36, .50, .64, .78, .90), off=ko, bevel='tblr', edges='tblr', bind=TH, name='knee', lip=.018, inside=True, **E)
    KS = lambda a, h, o=0.: K(a, h, o + ko(.45, clamp((h - hz(kt)) / (hz(kb) - hz(kt))))); ray(it, KS, [(0, hz(kt) + .005), (0, hz(mix(kt, kb, .33))), (0, hz(mix(kt, kb, .66))), (0, hz(kb) - .005)], TH, n=12, ends=(.7, .7))

def feet(b):
    it = new(b, 'Slim Shoes', 'feet'); f = (1., .94)[b.k]; FT = {'LeftFoot': 1}; top = Z(b, .178, .176)
    F, Q, hq, arch0 = shoe(it, b, DAWN, SOLE, top, finish=True, snug=.003, grow=.0035, nose=True); D, W_, d0, d1 = F.D, F.W, F.d0, F.d1; toe = d1 - .078 * f; it.parts = [p for p in it.parts if p['name'] not in ('toe', 'vamp')]
    cw = curve(*[(d, (arch0(88, d).dot(W_) + arch0(-88, d).dot(W_)) / 2) for d in [mix(d0 + .06, d1, i / 8) for i in range(9)]]); nar = lambda p: p - W_ * (p.dot(W_) - cw(p.dot(D))) * .10 * soft((p.dot(D) - d0 - .06) / .08)      # slimmer than the foot rule asks
    def arch(a, d, o=0.): p = nar(arch0(a, d, o + .0045)); p.z = max(p.z, .0172); return p
    x0, x1 = d0 + .085 * f, d1 + .0104; fo = lambda s, t: .0035 * soft((1 - t) / .25) + .0035 * soft((.55 - t) / .2)
    def fb(v): w = soft((Vector((abs(v.x), v.y, v.z)).dot(D) - toe + .030) / .050); n = 'Left' if v.x > 0 else 'Right'; return {k: x for k, x in ((n + 'ToeBase', w), (n + 'Foot', 1 - w)) if x > 0}
    # one smooth plate over the whole shoe, from the instep to the tip
    plate(it, arch, -120, 120, x0, x1, cols=SP(14), rows=(.14, .28, .42, .55, .67, .77, .85, .91, .955), off=fo, edges='', bind=fb, name='foot_plate', **{**E, 'smooth': 85}); cap = [arch(-120 + 240 * i / 14, x1, fo(0, 1)) for i in range(15)]; it.put(cap, [list(range(15))], 'metal', {'LeftToeBase': 1}, lambda p: D, True, closed=False, name='foot_plate', smooth=85)
    ray(it, lambda a, d, o=0.: arch(a, d, o + fo(.5, clamp((d - x0) / (x1 - x0)))), [(0, x0 + .012), (0, mix(x0, x1, .3)), (0, mix(x0, x1, .55)), (0, mix(x0, x1, .80))], fb, n=10, dn=1, ends=(1., .6))
    for p in it.parts:
        if p['name'] == 'sole': p['v'] = [(lambda q: Vector((math.copysign(q.x, v.x), q.y, v.z)))(nar(Vector((abs(v.x), v.y, v.z)))) for v in p['v']]; p.setdefault('over', {}).update({i: {('Left' if v.x > 0 else 'Right') + 'Foot': 1} for i, v in enumerate(p['v']) if Vector((abs(v.x), v.y, v.z)).dot(D) < d0 + .10})
        if p['name'] != 'quarter': continue
        for i, v in enumerate(p['v']):      # it ends well inside the plate
            q = Vector((abs(v.x), v.y, v.z)); t = soft((q.dot(D) - d0 - .085) / .03) * soft((.11 - v.z) / .03)
            if t: q = q - W_ * (q.dot(W_) - cw(q.dot(D))) * .22 * t; p['v'][i] = Vector((math.copysign(q.x, v.x), q.y, q.z))
        LR = 'Left' if sum(v.x for v in p['v']) > 0 else 'Right'; w = lambda v: soft((v.z - .108) / (top - .118)); p.setdefault('over', {}).update({i: {LR + 'Foot': 1 - w(v), LR + 'Leg': w(v)} if 0 < w(v) < 1 else {LR + ('Leg' if w(v) else 'Foot'): 1} for i, v in enumerate(p['v'])})
    return it

def head(b):
    """One arc from the brow over the crown and down to the nape."""
    it = new(b, 'Dawn Helm', 'head'); M = Head(b, .011); f = (1., .95)[b.k]; eye, chin, ap = Z(b, 1.592, 1.552), Z(b, 1.488, 1.438), Z(b, 1.730, 1.688); rx, rf, cy = M.rx * 1.01, M.ry * 1.01, M.cy; fr = lambda x, y, h: Vector((x, cy - y, h)); z0 = eye + .022; nb = chin + Z(b, .030, .012)
    dome = [(z0 + (ap - z0) * u, q, q * 1.04, q * 1.09, 2.1) for u in (0., .25, .47, .66, .82, .93, .985) for q in [(1 - u ** 2.1) ** .50]]
    H = Hull([(z, w * rx, a * rf, c * rf, k) for z, w, a, c, k in sorted([(chin - .03, .80, .90, 1.02, 2.1), (chin + .035, .92, 1.02, 1.04, 2.1), (eye - .02, .99, 1.06, 1.08, 2.1), (ap, .001, .001, .001, 2.)] + dome)], fr); cg = lambda a: (lambda u: min(u, 180 - u))(abs((a + 180) % 360 - 180))
    H.keel = lambda a, h: .0055 * math.exp(-(cg(a) / 13) ** 2) * soft((h - eye + .02) / .05) * soft((ap - h) / .02) + (.013 * math.exp(-(a / 26) ** 2) * soft((eye + .03 - h) / .05) if abs(a) < 90 else 0.)
    br = lambda s: eye + .014 - .024 * f * (1 - soft(s / .30)); lo = lambda s: mix(br(s), nb - .010 * soft((s - .6) / .4), soft((s - .46) / .16)); so = lambda s, t: .003 + .004 * soft((t - .55) / .4) + .024 * f * soft((s - .45) / .4) * soft((t - .55) / .45) ** 1.5
    plate(it, H, 0, 180, ap, lo, cols=(.03, .08, .15, .24, .34, .44, .54, .64, .75, .86, .95), rows=(.07, .15, .25, .37, .50, .63, .76, .88), off=so, bevel='b', edges='b', bind=HD, center=True, name='skull', lip=.014, **{**E, 'th': .006})
    close_crown(it, 'skull', Vector((0, cy, ap + .003)), .012); dk = lambda a, h, o=0.: H(a, h, o - .006); plate(it, dk, 0, 112, eye + .032, chin + .002, cols=(.1, .25, .45, .72, .89), rows=(.2, .45, .75), off=0., rim='', edges='', bind=HD, center=True, name='slit', role='dark', ramp=DARK, smooth=60)
    ct = lambda s: br(.56 * s) - .0150 * f - .004 * f * math.sin(math.pi * clamp(s / .62)); cb = lambda s: chin - .012 * f + .046 * f * soft((s - .1) / .9) ** 1.2
    plate(it, H, lambda t: mix(4.4, 2.6, t), 108, ct, cb, cols=(.07, .16, .27, .40, .54, .70, .86), rows=(.2, .45, .72), off=lambda s, t: .0020 + .002 * t - .009 * soft((s - .74) / .20), bevel='tbl', edges='tblr', bind=HD, name='cheek', lip=.012, **{**E, 'th': .006})
    ln = lambda k_: lambda a, h, o=0.: H(a, h, o + so(k_, clamp((ap - h) / (ap - lo(k_))))); ray(it, ln(0.), [(0, br(0) + .004), (0, eye + .045), (0, mix(eye, ap, .62)), (0, mix(eye, ap, .86)), (0, ap - .004)], HD, n=16, both=False, ends=(.7, 1.)); ray(it, ln(1.), [(180, ap - .004), (180, mix(eye, ap, .86)), (180, mix(eye, ap, .55)), (180, eye), (180, mix(eye, nb, .6)), (180, nb - .004)], HD, n=20, both=False)
    cord(it, [ln(0.)(0, ap - d, -.0012) for d in (.034, .025, .017, .011, .0065, .003, .001)] + [Vector((0, cy, ap + .0006))] + [ln(1.)(180, ap - d, -.0012) for d in (.001, .003, .0065, .011, .017, .025, .034)], .0042, RAY, HD, 'ray', n=7, up=lambda p: (1, 0, 0))      # closes the crown
    aventail(it, b, H, chin, f); return it

def aventail(it, b, H, chin, f):
    """Mail from the helmet's rim down into the collar."""
    z1, z0 = chin + .055, Z(b, 1.452, 1.398); wn = (.086, .074)[b.k]; N = Hull([(z0, wn * 1.02, .066 * f, (.106, .094)[b.k], 2.1), (chin, wn, .074 * f, (.104, .092)[b.k], 2.1)]); zi = chin + .030; chn = lambda a, z: .016 * b.k * soft(1 - abs(a) / 45) * soft((z - chin + .025) / .02); drape = lambda a, z, o=0.: N(a, z, o + chn(a, z)).lerp(H(a, z, o - .0075), soft((z - chin + .004) / (zi - chin + .004)))
    plate(it, drape, 0, 180, z1, curve((0, z0), (.32, z0 + .006), (.52, mix(z0, chin, .8)), (.70, chin - .034), (1, chin - .042)), cols=(.08, .18, .30, .42, .55, .68, .84), rows=(.27, .44, .58, .76), off=0., rim='', bevel='b', edges='b', th=.005, lip=.01, bind=lambda v: (lambda w: {'Head': w, 'Neck': 1 - w} if w > 0 else {'Neck': 1})(clamp((v.z - chin + .01) / .04)), center=True, role='wrap', ramp=MAIL, name='aventail', smooth=60)

A.SETS['dawnmetal'] = dict(torso=torso, hands=hands, legs=legs, feet=feet, head=head)
