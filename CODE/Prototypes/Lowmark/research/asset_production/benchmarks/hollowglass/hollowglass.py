# Hollowglass: a plain black soldier's armor with pieces of it replaced by red glass. Reference: benchmarks/references/Plate/09 Hollowglass.png, build brief: benchmarks/briefs/plate/09_HOLLOWGLASS.md.
# What makes it its own: broken left, plain right. Left shoulder, forearm and knee are glass, one huge shard goes through the chest, and no two glass edges match. The steel is smooth and severe.
import armour as A, wear
from wear import Worn, shirt, trousers
from plates import *
from hide import shoe, strap
from fur import local
from plate import Hull, Sweep, Limb, under, gore, plate, curve, line, soft, clamp, mix, seat
from slab import Flat, normal, slim, nape
BLACK = ('#121011', '#2a2527', '#40393c', '#73696d'); GLASS = ('#35070f', '#7a1423', '#b02a39', '#e8686a'); MAIL = ('#0f0e0e', '#1d1b1b', '#2c2929', '#474242'); HIDE = ('#17110e', '#2a201b', '#3d3029', '#5f4e44'); IRON = ('#1b1819', '#332d2f', '#4c4447', '#7d7276'); DARK = ('#060505', '#0c0a0b', '#131011', '#1c1819'); SOLE = ('#0f0d0d', '#1d1919', '#2b2626', '#453d3d')
new = lambda b, n, slot: Worn(b, 'x', 'Hollowglass ' + n, slot, 'steel', 9000, metal=BLACK); Z = lambda b, m, f: (m, f)[b.k]; CH, WB, HP, TH, KN, HD = {'Spine2': 1}, {'Spine1': 1}, {'Hips': 1}, {'LeftUpLeg': 1}, {'LeftLeg': 1}, {'Head': 1}
SP = lambda n: tuple(i / n for i in range(1, n)); R1 = dict(rw=.0095, rise=.0026, bev=.0045, smooth=55); R2 = dict(rw=.0070, rise=.0018, bev=.0035, smooth=55); PL = dict(rim='', bevel='tblr', edges='tblr', bw=.0045, bd=.0030)      # plain, quiet edges
right = lambda S: (lambda a, h, o=0.: (lambda p: Vector((-p.x, p.y, p.z)))(S(a, h, o))); rb = lambda B: {k.replace('Left', 'Right'): w for k, w in B.items()}      # the same surface and bones on the right side

def shard(it, S, a, h, P, rid, t, bind, k=1., dn=-1, lip=True, name='glass', sink=-.006, inset=.24, sag=.006):
    """A piece of thick glass driven into a surface. P: broken outline in cm (x along growing angle, y down), rid: the points of its ridge, t: how far it stands out. A metal lip sags round it."""
    at = local(S, a, h, dn); k = k * .01; n = len(P); P = [(x * k, y * k) for x, y in P]; rid = [(x * k, y * k) for x, y in rid]; cx, cy = sum(p[0] for p in P) / n, sum(p[1] for p in P) / n; w = lambda i, s: math.sin(i * 12.9898 + s * 78.233) * .5 + .5
    near = [min(range(len(rid)), key=lambda j: math.dist(p, rid[j])) for p in P]; I = lambda r, i: r * n + i % n
    v = [at(x, y, sink) for x, y in P] + [at(x, y, t * (.42 + .22 * w(i, 1))) for i, (x, y) in enumerate(P)] + [at(mix(x, rid[near[i]][0], inset), mix(y, rid[near[i]][1], inset), t * (.80 + .16 * w(i, 2))) for i, (x, y) in enumerate(P)] + [at(x, y, t * (1.0 + .22 * w(j, 3))) for j, (x, y) in enumerate(rid)]
    f = [[I(r, i), I(r, i + 1), I(r + 1, i + 1), I(r + 1, i)] for r in (0, 1) for i in range(n)]; tn = [-.10] * n + [.26] * n
    for i in range(n): q, r = near[i], near[(i + 1) % n]; f.append([I(2, i), I(2, i + 1), 3 * n + r] + ([3 * n + q] if q != r else [])); tn.append(.10 * w(i, 4) - .08)
    c = at(cx, cy, -.05); it.put(v, f, 'metal', bind, lambda p: p - c, False, tone=tn, closed=False, name=name, ramp=GLASS, smooth=8)
    if not lip: return
    def out(g, o, s=0.): return [at(x + (x - cx) / r * e, y + (y - cy) / r * e, o + .0012 * w(i, 5)) for i, (x, y) in enumerate(P) for r in [max(.004, math.hypot(x - cx, y - cy))] for e in [g + s * (.4 + .6 * w(i, 6)) * (1.5 if y > cy else .7)]]
    v = out(.007, -.0030, sag) + out(.0035, .0040, sag * .5) + out(-.0012, .0020); it.put(v, [[I(r, i), I(r, i + 1), I(r + 1, i + 1), I(r + 1, i)] for r in (0, 1) for i in range(n)], 'metal', bind, lambda p: p - c, False, tone=[.02] * n + [.16] * n, closed=False, name='lip', smooth=50)

def chest_hull(b):
    if b.k == 0: r = [(1.03, .146, .122, .118, 2.2), (1.09, .144, .125, .118, 2.2), (1.16, .156, .138, .136, 2.2), (1.24, .180, .154, .168, 2.3), (1.31, .190, .152, .188, 2.4), (1.37, .186, .126, .188, 2.4), (1.41, .172, .096, .177, 2.3), (1.445, .146, .076, .160, 2.2), (1.475, .114, .064, .140, 2.1)]
    else: r = [(1.075, .124, .106, .092, 2.15), (1.11, .119, .109, .087, 2.15), (1.16, .129, .122, .098, 2.2), (1.21, .150, .142, .122, 2.3), (1.255, .160, .149, .137, 2.4), (1.30, .160, .128, .140, 2.4), (1.34, .150, .092, .131, 2.3), (1.37, .131, .072, .121, 2.3), (1.40, .104, .065, .108, 2.2), (1.425, .088, .066, .098, 2.1)]
    H = Hull(r); br, w = Z(b, (1.250, .05), (1.245, .045)); H.keel = lambda a, h: (.006 * math.exp(-(a / 20) ** 2) if abs(a) < 90 else .003 * max(0., 1 - abs(abs(a) - 180) / 7)); return H

def torso(b):
    it = new(b, 'Broken Plate', 'torso'); shirt(it, ramp=MAIL, hem=.028, collar=.006); nape(it, b); H = chest_hull(b); f = (1., .88)[b.k]; top, hem, wt, m0 = Z(b, 1.460, 1.394), Z(b, 1.046, 1.090), Z(b, 1.140, 1.160), Z(b, 1.172, 1.186)
    SB = lambda v: (lambda w: {'Spine1': 1 - w, 'Spine2': w} if 0 < w < 1 else CH if w else WB)(soft((v.z - m0) / .08)); nk = lambda s: top - .050 * f * (1 - soft(s / .7)) - .016 * soft((s - .7) / .3)
    for back in (0, 1):
        w = lambda q: 180 - q if back else q; plate(it, H, w(0), w(91), wt + (.105 if back else .050) * f, hem, cols=(.14, .28, .42, .56, .70, .85), rows=(.25, .48, .72), off=lambda s, t: .001 - .012 * (1 - soft(t / .55)), rim='', bevel='b', edges='b', lip=.02, bind=WB, center=True, name='waist', smooth=60)
        side = curve((0, 80), (.25, 73), (.55, 70), (.82, 75), (1, 86)); plate(it, H, w(0), lambda t: w(side(t)), nk if not back else (lambda s: top - .006 - .024 * (1 - soft(s / .5))), lambda s: wt - (.014 * f * (1 - soft(s / .8)) if not back else 0.), cols=(.12, .25, .38, .52, .66, .80, .91), rows=(.14, .30, .46, .62, .80), off=lambda s, t: .010 + .002 * soft(t / .8), rim='rb', edges='rb', bind=CH, center=True, name='breast' if not back else 'back', lip=.03, th=.008, **R1)
    collar(it, b, f)
    # the main shard from the right ribs to the left shoulder, a splinter above and one below
    zc = Z(b, 1.232, 1.240); F = lambda a, h, o=0.: H(a, h, o + .010); k = Z(b, 2.30, 1.98) / 10
    big = [(-46, -6), (-34, -26), (48, -63), (40, -14), (27, 2), (24, 16), (-6, 38), (-35, 64), (-36, 24)]; shard(it, F, 1, zc, [(x * 1., y * 1.) for x, y in big], [(24, -30), (-4, -2), (-24, 32)], .026, CH, k=k, inset=.22, sag=.009)
    shard(it, F, -4, Z(b, 1.372, 1.346), [(-1.9, .9), (-.6, -.8), (2.3, -1.3), (1.0, .7)], [(.3, 0.)], .015, CH, k=f, sag=.004); shard(it, F, 17, Z(b, 1.118, 1.146) + .03, [(-1.3, 2.0), (-1.0, -.3), (1.9, -1.9), (.7, .9)], [(-.1, .3)], .014, CH, k=f, sag=.004)
    # behind the left shoulder blade its tip comes out again
    shard(it, F, 153, Z(b, 1.328, 1.300), [(-3.2, -2.6), (-.4, -4.6), (2.0, -1.8), (3.1, 2.4), (.6, 4.0), (-2.3, 1.2)], [(-1.3, -2.0)], .040, CH, k=f, inset=.45, sag=.008)
    shoulders(it, b, f)
    it.clear(A.covers(b, 'torso'), only=('shirt',)); under(it, 'shirt', H, hem - .11, hem - .012, lambda a, z: False, share=.70, wide=2., bind=HP); under(it, 'shirt', H, hem - .012, hem + .035, lambda a, z: False, share=.79, wide=2.)
    under(it, 'shirt', H, hem + .035, Z(b, 1.45, 1.385), lambda a, z: hem + .06 < z < Z(b, 1.42, 1.36) and (a < 45 or a > 138), bind=SB, share=.88); slim(it, b, 'shirt'); gore(it, b, H, SB, MAIL, m0 - .04, off=lambda s, t: -.022 + .017 * (1 - soft((s - .12) / .25)), keep_front=62, sink=.010); return it

def collar(it, b, f):
    """Plain and tall, with two dull rings that close in front."""
    r = [(1.405, .146, .112, .158, 2.1), (1.452, .110, .096, .134, 2.1), (1.520, .106, .098, .130, 2.1)] if b.k == 0 else [(1.345, .128, .094, .128, 2.1), (1.392, .096, .088, .105, 2.1), (1.458, .092, .089, .101, 2.1)]
    N = Hull(r); t = r[2][0] - .006; dp = lambda s: .010 * f * (1 - soft(s / .35)); low = r[0][0] + .006
    plate(it, N, 0, 180, lambda s: t - dp(s), lambda s: low - .012 * f * (1 - soft(s / .4)), cols=SP(9), rows=(.25, .5, .75), off=.002, rim='', bevel='t', edges='tb', bind=CH, center=True, name='collar', lip=.04, th=.006, smooth=60)
    for z0, z1, o in ((t - .012, t - .028, .0055), (r[1][0] + .012, r[1][0] - .008, .0065)): plate(it, N, 0, 180, lambda s: z0 - dp(s), lambda s: z1 - dp(s), cols=SP(9), rows=(), off=o, rim='', bevel='tb', edges='tb', bind=CH, center=True, name='collar_ring', lip=.004, th=.005, ramp=IRON, smooth=50)

def shoulders(it, b, f):
    J = b.J; h, e = J['LeftArm'], b.E['LeftArm']; d = (e - h).normalized(); o = Vector((-d.z, 0, d.x)).normalized(); o = o if o.x > 0 else -o; q = lambda t, r: h + (e - h) * t + o * r; r0 = (.094, .088)[b.k]; LA = {'LeftArm': 1}
    P = [*Z(b, [(.112, 1.462), (.140, 1.474), (.168, 1.474)], [(.092, 1.402), (.114, 1.411), (.140, 1.412)]), (h.x + .042 * f, h.z + .090 * f), (h.x + .080 * f, h.z + .064 * f)] + [(p.x, p.z) for p in (q(.18, r0 * 1.08), q(.42, r0 * 1.03), q(.64, r0 * .99), q(.84, r0 * .97))]
    G = Sweep(P, ((0, .070), (.25, .096), (.5, .100), (1, .090)), ((0, .034 * f), (.12, .050 * f), (.30, .078 * f), (.5, .098 * f), (.75, .098 * f), (1, .086 * f)), ((0, h.y - .004), (.5, h.y - .006), (1, e.y + (h.y - e.y) * .3)))
    U0 = lambda s: abs(2 * s - 1)
    for S, B in ((G, LA), (right(G), rb(LA))): plate(it, S, -88, 88, .52, lambda s: .74 - .02 * U0(s), cols=SP(8), rows=(.5,), off=lambda s, t: .000 + .003 * t, rim='b', edges='b', bind=B, both=False, name='arm_band', th=.007, lip=.02, **R2)
    # right: a plain cap
    plate(it, right(G), curve((0, -48), (.4, -80), (1, -72)), curve((0, 48), (.4, 80), (1, 72)), .03, lambda s: .60 - .10 * U0(s) ** 2.2, cols=(.08, .2, .35, .5, .65, .8, .92), rows=(.12, .3, .5, .7, .86), off=lambda s, t: .006 + .004 * t, rim='tblr', edges='tblr', bind=rb(LA), both=False, name='cap', th=.008, lip=.025, **R1)
    # left: one slab of glass, a fifth larger, its lower edge broken
    c = (.27, .40, .52, .68); lo = line((0, .46), (.27, .60), (.40, .84), (.52, .64), (.68, .72), (1, .44)); up_ = line((0, .12), (.27, .04), (.52, .0), (1, .12)); K = (-90, -36, 18, 90)
    g0 = lambda a, u, o=0.: G(a, clamp(u, 0., 1.), o); L = Flat(g0, K, (0., .30, .80), True); wob = lambda s, t: 0.
    plate(it, L, line((0, -54), (.45, -86), (1, -78)), line((0, 56), (.40, 88), (1, 74)), up_, lo, cols=c, rows=(.45,), off=lambda s, t: .014 + .010 * t + wob(s, t), bind=LA, both=False, name='glass_cap', ramp=GLASS, th=.020, lip=.012, inside=True, rim='', bevel='tblr', edges='tblr', bw=.013, bd=.0095, smooth=10)

def hands(b):
    it = new(b, 'Half-Glass Gauntlets', 'hands'); glove(it, b, MAIL); J, e = b.J['LeftForeArm'], b.E['LeftForeArm']; d = (e - J).normalized(); L = (e - J).length; B = {'LeftForeArm': 1}; f = (1., .9)[b.k]
    V = Limb(b, ('LeftForeArm',), J, d, (1, 0, .3), ((.012, .012), (.05, .012), (.10, .012), (.15, .011), (L - .02, .010))); u_ = lambda s: abs(2 * s - 1)
    for S, BB in ((V, B), (right(V), rb(B))):      # leather under both, so the plates have something to sit on
        plate(it, S, -180, 180, L - .060 * f, L - .004, cols=SP(12), rows=(.5,), off=.001, rim='', bevel='tb', edges='tb', bind=BB, both=False, name='cuff', role='wrap', ramp=HIDE, lip=.02, th=.005, smooth=60)
        plate(it, S, -180, 180, .078, .098, cols=SP(12), rows=(), off=.001, rim='', bevel='tb', edges='tb', bind=BB, both=False, name='strap', role='wrap', ramp=HIDE, lip=.006, th=.004, smooth=60)
    plate(it, right(V), lambda t: -mix(96, 84, t), lambda t: mix(96, 84, t), lambda s: -.022 + .034 * u_(s) ** 2, L - .030 * f, cols=SP(8), rows=(.2, .45, .72), off=lambda s, t: .006 + .008 * (1 - soft(t / .45)) + .003 * max(0., 1 - u_(s) / .25), rim='tblr', edges='tblr', bind=rb(B), both=False, name='forearm', lip=.02, th=.007, inside=True, **R1)
    # left: one long shard, the elbow end broken
    K = Flat(V, (-104, -58, -14, 22, 70, 104), (-.07, .03, .11, L)); c = (.15, .30, .46, .62, .80); plate(it, K, line((0, -70), (.35, -98), (1, -62)), line((0, 78), (.5, 92), (1, 74)), line((0, .030), (.15, -.006), (.30, .012), (.46, -.052), (.62, -.020), (.80, .006), (1, .044)), line((0, L - .046), (.30, L - .020), (.46, L - .034), (.62, L - .010), (1, L - .040)), cols=c, rows=(.3, .62), off=lambda s, t: .013 + .013 * (1 - soft(t / .6)) + .008 * (1 - u_(s)) + .003 * math.sin(11 * s + 6 * t), bind=B, both=False, name='glass_forearm', ramp=GLASS, th=.015, lip=.01, inside=True, rim='', bevel='tblr', edges='tblr', bw=.010, bd=.0075, smooth=10)
    p, x, nn, u = hand_frame(b); hh, ht = b.J['LeftHand'], b.E['LeftHand']; hl = (ht - hh).length; hb = tuple(q for q in set(b.dom) if q.startswith('LeftHand') and 'Thumb' not in q); HB_ = {'LeftHand': 1}
    M = Limb(b, hb, hh, ht - hh, nn, [(k * hl, .0085) for k in (.05, .3, .6, .85, 1.)], second=(0, 1, 0), half=.012); cc = (.14, .3, .5, .7, .86)
    for h0, h1, a0, a1, o_ in ((.60, .94, -58, 102, .0025), (-.10, .66, -62, 106, .0055)): plate(it, M, a0, a1, h0 * hl, lambda s: hl * (h1 - .10 * u_(s) ** 2), cols=cc, rows=(.4, .75), off=lambda s, t: o_ + .002 * t, rim='blr', edges='blr', bind=HB_, name='hand_plate', lip=.010, th=.005, **R2)
    it.clear(A.covers(b, 'hands'), .002, only=('glove',)); M.tuck(it, 'glove', -.05 * hl, .95 * hl, .0050, lambda u: (u - hh).dot(nn) > .0)
    for g in it.parts:
        if g['name'] == 'glove': g.setdefault('over', {}).update({j: {('Left' if v.x > 0 else 'Right') + 'Hand': 1} for j, v in enumerate(g['v']) for q in [Vector((abs(v.x), v.y, v.z)) - hh] if -.02 * hl < q.dot((ht - hh).normalized()) < .92 * hl and q.dot(nn) > .008})
    V.tuck(it, 'glove', .0, L - .004, .006); return it

def hip_hull(b):
    if b.k == 0: r = [(.58, .232, .176, .206, 2.3), (.68, .228, .170, .203, 2.3), (.78, .217, .160, .194, 2.3), (.88, .194, .146, .179, 2.3), (.96, .162, .131, .152, 2.3), (1.02, .146, .123, .125, 2.3), (1.06, .140, .120, .113, 2.3)]
    else: r = [(.60, .230, .166, .197, 2.25), (.70, .226, .160, .194, 2.25), (.80, .215, .149, .185, 2.25), (.90, .191, .133, .169, 2.25), (.98, .160, .118, .146, 2.25), (1.04, .136, .110, .113, 2.3), (1.08, .124, .107, .092, 2.3), (1.11, .118, .106, .086, 2.3)]
    return Hull(r)

def legs(b):
    it = new(b, 'Uneven Leg Armor', 'legs'); trousers(it, low=-.004, ramp=MAIL); H = hip_hull(b); f = (1., .97)[b.k]; belt = Z(b, 1.078, 1.120); bb = belt - .056; q0 = Z(b, 0., .024); BT = lambda v: (lambda w: {'Spine': w, 'Hips': 1 - w} if 0 < w < 1 else {'Spine': 1} if w else HP)(1 - soft((v.y + .03) / .12))
    mid = lambda k_: lambda v: (lambda w, x: {'LeftUpLeg': w * x, 'RightUpLeg': w * (1 - x), 'Hips': 1 - w} if w > 0 else HP)(k_ * soft((bb - .02 - v.z) / .22), clamp(.5 + v.x / .16)); B = mid(.86)
    plate(it, H, 0, 180, belt, bb, cols=(.12, .26, .38, .5, .62, .74, .88), rows=(.5,), off=lambda s, t: .017 + .002 * t, rim='', bevel='tb', edges='tb', lip=.014, th=.007, bind=BT, center=True, role='wrap', ramp=HIDE, name='belt', smooth=50)
    zc = (belt + bb) / 2; y = H(0, zc, .019).y; w, h, t_ = .036 * f, .034 * f, .0085
    for x0, x1, z0, z1 in ((-w, w, h - t_, h), (-w, w, -h, -h + t_), (-w, -w + t_, -h + t_, h - t_), (w - t_, w, -h + t_, h - t_)): it.block(((x0 + x1) / 2, y - .003, zc + (z0 + z1) / 2), ((x1 - x0) / 2, .0060, (z1 - z0) / 2), None, 'metal', .3, {'Spine': 1}, False, ramp=IRON, name='buckle')
    it.block((w * .15, y - .005, zc), (w * .84, .0042, .0036), None, 'metal', .3, {'Spine': 1}, False, ramp=IRON, name='buckle')
    # mail in the gap
    k = dict(role='wrap', ramp=MAIL, rim='', name='mail', edges='b', lip=.012); plate(it, H, -44, 44, bb - .02, Z(b, .700, .722), cols=SP(8), rows=(.2, .45, .72), off=-.014, bind=B, both=False, smooth=60, **k)
    # uneven leaves. Negative angles are the right side
    def leaf(a0, a1, top, bot, o, cols, name='leaf', flare=.012, rows=(.15, .32, .52, .75), sides='blr'):
        plate(it, H, a0, a1, top, bot, cols=cols, rows=rows, off=lambda s, t: o - .024 * (1 - soft(t / .30)) + flare * t, rim=sides, edges=sides, bind=B, both=False, name=name, lip=.03, th=.007, **R1)
    z = lambda m: m + q0
    leaf(line((0, 6), (1, 26)), 100, bb + .01, line((0, z(.655)), (.10, z(.640)), (.45, z(.715)), (1, z(.745))), -.002, (.10, .27, .45, .63, .82))
    leaf(-104, line((0, -4), (1, -30)), bb + .01, line((0, z(.760)), (.55, z(.725)), (.88, z(.622)), (1, z(.650))), .000, (.18, .37, .55, .72, .88))
    leaf(94, line((0, 172), (1, 164)), bb + .01, line((0, z(.735)), (.40, z(.712)), (.78, z(.632)), (1, z(.668))), -.004, (.20, .40, .60, .78)); leaf(line((0, 186), (1, 200)), 264, bb + .01, line((0, z(.700)), (.20, z(.668)), (.60, z(.730)), (1, z(.752))), -.002, (.20, .40, .60, .80))
    leaf(148, 218, bb + .01, line((0, z(.835)), (.42, z(.765)), (.62, z(.800)), (1, z(.850))), .003, (.20, .42, .62, .82), flare=.010)
    # upper leaves: left below, the right one laps far across; behind, one broad plate cut on a slant
    leaf(line((0, -4), (1, 24)), 112, bb + .014, line((0, z(.915)), (.30, z(.860)), (.68, z(.822)), (1, z(.840))), .013, (.14, .30, .50, .68, .85))
    leaf(-112, line((0, 25), (.5, 14), (1, -6)), bb + .014, line((0, z(.842)), (.30, z(.805)), (.62, z(.835)), (.90, z(.892)), (1, z(.925))), .022, (.15, .30, .46, .62, .78, .90))
    leaf(100, 262, bb + .014, line((0, z(.842)), (.22, z(.872)), (.50, z(.838)), (.74, z(.780)), (1, z(.838))), .025, (.11, .22, .36, .50, .62, .74, .87))
    F = lambda a, h, o=0.: H(a, h, o + .030); shard(it, F, -58, z(.905), [(-2.9, 4.4), (-1.9, .2), (.4, -3.0), (3.0, -4.4), (1.8, .6), (-.4, 2.8)], [(1.2, -2.0), (-1.2, 1.8)], .017, B, k=f, sag=.006); shard(it, F, -50, z(.968), [(-1.8, 1.7), (-.2, -1.5), (1.9, -2.1), (.8, 1.0)], [(.2, -.2)], .012, B, k=f, sag=.004)
    knees(it, b, f)
    for p in it.parts:
        if p['name'] == 'trousers': p.setdefault('over', {}).update({i: HP for i, v in enumerate(p['v']) if v.y > .045 and v.z > Z(b, .86, .885)})
    it.clear(A.covers(b, 'legs'), only=('trousers',)); under(it, 'trousers', H, Z(b, .60, .62), Z(b, .80, .82), lambda a, z: False, share=.90, wide=1.5); under(it, 'trousers', H, Z(b, .80, .82), 1.2, lambda a, z: False, share=.82, wide=1.5); under(it, 'trousers', H, bb - .004, 1.2, lambda a, z: False, share=.76, wide=1.5, bind=HP); under(it, 'trousers', H, Z(b, .89, .93), bb - .004, lambda a, z: False, share=.72, wide=1.5, bind=HP); seat(it, H, Z(b, .770, .795), bb - .004, B, share=.60); it.shin.tuck(it, 'trousers', .030, .60, .010); it.kneecap.tuck(it, 'trousers', -.09, .10, .012); return it

def knees(it, b, f):
    J, hip, ank = b.J['LeftLeg'], b.J['LeftUpLeg'], b.J['LeftFoot']; up = (J - hip).normalized(); dn = (ank - J).normalized(); FR, O = (0, -1, 0), (1, 0, 0); hz = lambda z: J.z - z; L = (ank - J).length; RK = rb(KN)
    K = Limb(b, ('LeftUpLeg', 'LeftLeg'), J, up, FR, ((-.12, .014), (-.08, .015), (-.03, .017), (.0, .018), (.04, .018)), O); zt, zb = Z(b, .604, .616), Z(b, .466, .478)
    plate(it, K, 34, 326, hz(Z(b, .548, .560)), hz(Z(b, .522, .534)), cols=SP(9), rows=(), off=.004, rim='', bevel='tb', edges='tb', lip=.006, th=.004, bind=TH, name='knee_strap', role='wrap', ramp=HIDE, smooth=60)
    # right: a plain cap with a soft ridge
    e = curve((0, 40), (.40, 56), (.8, 40), (1, 22)); plate(it, right(K), lambda t: -.82 * e(t), e, lambda s: hz(zt) + .014 * abs(2 * s - 1) ** 2, lambda s: hz(zb) - .010 * abs(2 * s - 1), cols=(.14, .32, .5, .68, .86), rows=(.2, .42, .65, .85), off=lambda s, t: .008 + .014 * math.sin(math.pi * clamp(t * .9 + .05)) * (1 - .6 * abs(2 * s - 1)) , rim='tblr', edges='tblr', bind=RK, both=False, name='knee', inside=True, lip=.015, th=.007, **R1)
    # left: one broken piece of glass, off center
    shard(it, K, 10, hz(Z(b, .536, .548)), [(-6.4, -4.6), (-.6, -9.6), (3.4, -6.6), (7.0, -6.0), (6.4, 2.2), (.8, 10.2), (-1.6, 5.8), (-5.6, 3.6)], [(1.0, -5.0), (1.4, 4.2)], .026, KN, k=f, dn=1, lip=False, sink=.000, inset=.16)
    G = Limb(b, ('LeftLeg',), J, dn, FR, ((.02, .012), (.09, .012), (.15, .011), (.22, .010), (.29, .010), (L - .085, .012)), O, half=.024); it.shin, it.kneecap = G, K; bt = hz(Z(b, .142, .140)); C = SP(14); sag_ = lambda s: .012 * (1 - math.cos(math.tau * (s - .5))) * .5
    plate(it, G, -180, 180, lambda s: hz(Z(b, .452, .464)) + sag_(s), bt - .004, cols=C, rows=(.25, .5, .75), off=.0, rim='', bevel='t', edges='t', bind=KN, name='greave', lip=.02, smooth=60)
    zb_ = Z(b, .446, .458); plate(it, G, -180, 180, lambda s: hz(zb_) + sag_(s), lambda s: hz(zb_ - .034) + sag_(s), cols=C, rows=(.5,), off=.0055, rim='tb', edges='tb', bind=KN, name='shin_band', lip=.012, th=.006, **R2)
    for z in (Z(b, .388, .400), Z(b, .210, .208)):
        plate(it, G, -180, 180, hz(z + .009), hz(z - .009), cols=C, rows=(), off=.004, rim='', bevel='tb', edges='tb', bind=KN, name='shin_strap', role='wrap', ramp=HIDE, lip=.004, th=.004, smooth=60); n = normal(G, 62, hz(z)); it.block(G(62, hz(z), .009), (.0105, .0045, .0125), (dn.cross(n), n, -dn), 'metal', .3, KN, True, ramp=IRON, name='shin_buckle')
    plate(it, G, -180, 180, lambda s: bt - .024 + .006 * math.cos(math.tau * (s - .5)), bt + .006, cols=SP(12), rows=(.5,), off=lambda s, t: .006 + .003 * t, rim='b', edges='tb', bind=KN, name='ankle', lip=.02, th=.006, **R2)

def feet(b):
    it = new(b, 'Heavy Boots', 'feet'); f = (1., .94)[b.k]; FT = {'LeftFoot': 1}; top = Z(b, .178, .176)
    F, Q, hq, arch0 = shoe(it, b, BLACK, SOLE, top, finish=True, snug=.004, grow=.0060); D, d0, d1 = F.D, F.d0, F.d1; toe = d1 - .078 * f; u_ = lambda s: abs(2 * s - 1)
    def arch(a, d, o=0.): p = arch0(a, d, o + .0065); p.z = max(p.z, .0172); return p
    for i, (x0, x1) in enumerate(((toe - .070 * f, toe - .002 * f), (d0 + .085 * f, toe - .050 * f))):
        plate(it, arch, -88, 88, x0, lambda s, x1=x1: x1 - .016 * f * u_(s) ** 2, cols=(.1, .22, .36, .5, .64, .78, .9), rows=(.25, .55) if i else (.5,), off=lambda s, t, i=i: -.028 * i * (1 - soft(t / .5)) + .0012 + .0046 * i + .003 * t - .018 * soft((u_(s) - .72) / .28), rim='b', edges='b', bind=FT, name='foot_plate', lip=.018, inside=True, th=.005, **R2)
    for p in it.parts:
        if p['name'] == 'sole': p.setdefault('over', {}).update({i: {('Left' if v.x > 0 else 'Right') + 'Foot': 1} for i, v in enumerate(p['v']) if Vector((abs(v.x), v.y, v.z)).dot(D) < d0 + .10})
        if p['name'] != 'quarter': continue
        LR = 'Left' if sum(v.x for v in p['v']) > 0 else 'Right'; w = lambda v: soft((v.z - .108) / (top - .118)); p.setdefault('over', {}).update({i: {LR + 'Foot': 1 - w(v), LR + 'Leg': w(v)} if 0 < w(v) < 1 else {LR + ('Leg' if w(v) else 'Foot'): 1} for i, v in enumerate(p['v'])})
    return it

def head(b):
    it = new(b, 'Broken Helm', 'head'); M = Head(b, .011); f = (1., .95)[b.k]; eye, chin, ap = Z(b, 1.592, 1.552), Z(b, 1.488, 1.438), Z(b, 1.728, 1.686); rx, rf, cy = M.rx * 1.03, M.ry * 1.01, M.cy; fr = lambda x, y, h: Vector((x, cy - y, h)); z0 = eye + .030; nb = chin + Z(b, .046, .028)
    dome = [(z0 + (ap - z0) * u, q, q * 1.04, q * 1.06, 2.15) for u in (0., .25, .47, .66, .82, .93, .985) for q in [(1 - u ** 2.2) ** .50]]
    H = Hull([(z, w * rx, a * rf, c * rf, k) for z, w, a, c, k in sorted([(chin - .03, .84, .92, .92, 2.1), (chin + .035, .95, 1.03, .99, 2.15), (eye - .02, 1.0, 1.05, 1.05, 2.15), (ap, .001, .001, .001, 2.)] + dome)], fr); H.keel = lambda a, h: .0055 * max(0., 1 - abs((a + 180) % 360 - 180) / 9) * soft((h - eye) / .04) * soft((ap - h) / .02) + (.012 * math.exp(-(a / 24) ** 2) * soft((eye + .03 - h) / .05) if abs(a) < 90 else 0.)
    C = (.03, .09, .17, .26, .36, .46, .56, .67, .78, .89); br = lambda s: eye + .012 - .036 * f * (1 - soft(s / .26))
    # skull and brow in one: its edge dips to a point between the eyes and runs back over the cheeks
    plate(it, H, 0, 180, ap, lambda s: mix(br(s), nb - .014, soft((s - .50) / .10)), cols=C, rows=(.07, .15, .25, .38, .54, .72, .88), off=lambda s, t: .006 * soft((t - .55) / .4), rim='b', edges='b', bind=HD, center=True, name='skull', lip=.014, th=.007, **R1)
    dk = lambda a, h, o=0.: H(a, h, o - .005); plate(it, dk, 0, 116, eye + .030, chin + .002, cols=(.1, .25, .45, .72, .89), rows=(.2, .45, .75), off=0., rim='', edges='', bind=HD, center=True, name='slit', role='dark', ramp=DARK, smooth=60)
    ct = lambda s: br(.5 * s) - .0145 * f - .003 * f * math.sin(math.pi * clamp(s / .6)); cb = lambda s: chin - .012 * f + .052 * f * soft((s - .1) / .9)
    plate(it, H, lambda t: mix(3.6, 2.4, t), 110, ct, cb, cols=(.07, .16, .27, .40, .54, .70, .86), rows=(.2, .45, .72), off=lambda s, t: .0035 + .003 * t - .002 * s - .009 * soft((s - .80) / .15), rim='tbl', edges='tblr', bind=HD, name='cheek', lip=.012, th=.007, **R2)
    # the glass through the left brow, and a splinter above it
    wd = lambda h: max(.02, H(90, h).x); SF = lambda a, h, o=0.: H(30 + (a - 30) * wd(eye + .068 * f) / wd(h), h, o + .003);      # widths stay true on the dome, so a straight shard stays straight
    shard(it, SF, 30, eye + .060 * f, [(-4.4, 5.2), (-4.0, 1.6), (-.6, -2.4), (4.2, -5.2), (4.8, -2.6), (2.0, 1.4), (-1.0, 3.4)], [(2.4, -2.6), (-2.0, 2.2)], .022, HD, k=f, sag=.006, inset=.28); shard(it, SF, 14, eye + .104 * f, [(-2.0, 1.3), (-.9, -.8), (2.3, -1.7), (.9, 1.2)], [(.1, 0.)], .015, HD, k=f, sag=.004)
    aventail(it, b, H, chin, f); return it

def aventail(it, b, H, chin, f):
    """Mail from the helmet's rim down into the collar."""
    z1, z0 = chin + .055, Z(b, 1.452, 1.398); wn = (.086, .074)[b.k]; N = Hull([(z0, wn * 1.02, .066 * f, (.106, .094)[b.k], 2.1), (chin, wn, .074 * f, (.104, .092)[b.k], 2.1)]); zi = chin + .030; chn = lambda a, z: .016 * b.k * soft(1 - abs(a) / 45) * soft((z - chin + .025) / .02); drape = lambda a, z, o=0.: N(a, z, o + chn(a, z)).lerp(H(a, z, o - .0075), soft((z - chin + .004) / (zi - chin + .004)))
    plate(it, drape, 0, 180, z1, curve((0, z0), (.32, z0 + .006), (.52, mix(z0, chin, .8)), (.70, chin - .034), (1, chin - .042)), cols=(.08, .18, .30, .42, .55, .68, .84), rows=(.27, .44, .58, .76), off=0., rim='', bevel='b', edges='b', th=.005, lip=.01, bind=lambda v: (lambda w: {'Head': w, 'Neck': 1 - w} if w > 0 else {'Neck': 1})(clamp((v.z - chin + .01) / .04)), center=True, role='wrap', ramp=MAIL, name='aventail', smooth=60)

A.SETS['hollowglass'] = dict(torso=torso, hands=hands, legs=legs, feet=feet, head=head)
