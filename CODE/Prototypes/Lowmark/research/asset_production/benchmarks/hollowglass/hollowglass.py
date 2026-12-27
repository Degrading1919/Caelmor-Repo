# Hollowglass: a plain black soldier's armor with pieces of it replaced by red glass. Reference: benchmarks/references/Plate/09 Hollowglass.png, build brief: benchmarks/briefs/plate/09_HOLLOWGLASS.md.
# What makes it its own: broken left, plain right. Left shoulder, forearm and knee are glass, one huge shard goes through the chest, and no two glass edges match. The steel is smooth and severe.
from mathutils.geometry import tessellate_polygon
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

def shard(it, S, a, h, P, ends, t, bind, k=1., dn=-1, lip=True, name='glass', sink=-.008, rim=.0060, sag=.006, flat=.45, crease=.0030, mid=0):
    """A thick slab of broken glass driven into a surface. P: broken outline in cm (x along growing angle, y down). ends: the two corners joined by the one soft crease between its broad faces. The rim is cut at a slant, and a metal lip sags round it."""
    at = local(S, a, h, dn); k = k * .01; n = len(P); P = [Vector((x * k, y * k, 0)) for x, y in P]; w = lambda i, s: math.sin(i * 12.9898 + s * 78.233) * .5 + .5; I = lambda r, i: r * n + i % n
    c0, ux, uy = at(0, 0), (at(.01, 0) - at(-.01, 0)).normalized(), (at(0, .01) - at(0, -.01)).normalized(); nn = ux.cross(uy); nn = nn if nn.dot(at(0, 0, .01) - c0) > 0 else -nn
    top = lambda x, y, o: at(x, y, o).lerp(c0 + ux * x + uy * y + nn * o, flat); sgn = 1 if sum(P[i - 1].x * P[i].y - P[i].x * P[i - 1].y for i in range(n)) > 0 else -1
    def inset(d):
        out = []
        for i in range(n):
            e0, e1 = (P[i] - P[i - 1]).normalized(), (P[(i + 1) % n] - P[i]).normalized(); n0, n1 = Vector((-e0.y, e0.x, 0)) * sgn, Vector((-e1.y, e1.x, 0)) * sgn; m = (n0 + n1) / max(.42, 1 + n0.dot(n1)); out.append(P[i] + m * d)
        return out
    Q = inset(rim); hi = lambda i: t + (crease if i in ends else 0.); v = [at(p.x, p.y, sink) for p in P] + [top(p.x, p.y, t - rim * .85) for p in P] + [top(q.x, q.y, hi(i)) for i, q in enumerate(Q)]
    # points along the crease keep a long piece above a bulging surface
    e0_, e1_ = (Q[x] for x in sorted(ends)); M_ = [e0_.lerp(e1_, (x + 1) / (mid + 1)) for x in range(mid)]; Q = Q + M_; v += [at(q.x, q.y, t + crease) for q in M_]; C_ = list(range(n, n + mid)); I2 = lambda x: 2 * n + x
    def tris(R):      # broken outlines are not convex, so the face is cut into triangles that never leave it
        out = []
        for q in tessellate_polygon([[Q[x] for x in R]]):
            a_, b_, c_ = (Q[R[x]] for x in q); q = q if ((b_ - a_).cross(c_ - a_).z > 0) == (sgn > 0) else q[::-1]; out.append([I2(R[x]) for x in q])
        return out
    i, j = sorted(ends); A_, B_ = list(range(i, j + 1)), list(range(j, n)) + list(range(0, i + 1)); f = [[I(r, x), I(r, x + 1), I(r + 1, x + 1), I(r + 1, x)] for r in (0, 1) for x in range(n)] + tris(A_ + C_[::-1]) + tris(B_ + C_); g = sum(P, Vector()) / n; c = at(g.x, g.y, -.05)
    area = sum(((v[q[1]] - v[q[0]]).cross(v[q[2]] - v[q[0]]) for q in f[2 * n:]), Vector())
    f = f if area.dot(nn) > 0 else [q[::-1] for q in f]
    it.put(v, f, 'metal', bind, None, False, tone=[-.12] * n + [.34] * n + [.04] * (len(A_) + mid - 2) + [-.07] * (len(B_) + mid - 2), closed=False, name=name, ramp=GLASS, smooth=6)
    if not lip: return
    def out(g_, o, s=0.): R = inset(-g_); return [at(q.x, q.y + s * (.4 + .6 * w(i, 6)) * (1. if q.y > g.y else 0.), o) for i, q in enumerate(R)]
    v = out(.0070, -.0030, sag) + out(.0035, .0040, sag * .5) + out(-.0012, .0020); it.put(v, [[I(r, x), I(r, x + 1), I(r + 1, x + 1), I(r + 1, x)] for r in (0, 1) for x in range(n)], 'metal', bind, lambda p: p - c, False, tone=[.02] * n + [.16] * n, closed=False, name='lip', smooth=50)

def spike(it, S, a, h, P, tip, bind, k=1.):
    """The point of a shard coming out of a surface. tip: x, y in cm and how far it stands out, in m."""
    at = local(S, a, h, -1); k = k * .01; n = len(P); v = [at(x * k, y * k, -.008) for x, y in P] + [at(x * k * .72 + tip[0] * k * .28, y * k * .72 + tip[1] * k * .28, tip[2] * .42) for x, y in P] + [at(tip[0] * k, tip[1] * k, tip[2])]; c = at(0, 0, -.05)
    it.put(v, [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)] + [[n + i, n + (i + 1) % n, 2 * n] for i in range(n)], 'metal', bind, lambda p: p - c, False, tone=[(.10, -.08, .20, -.05, .05, .15)[i % 6] for i in range(n)] * 2, closed=False, name='glass', ramp=GLASS, smooth=6)
    r = lambda g, o: [at(x * k + x * k / max(.004, math.hypot(x * k, y * k)) * g, y * k + y * k / max(.004, math.hypot(x * k, y * k)) * g, o) for x, y in P]; v = r(.007, -.003) + r(.0035, .004) + r(-.0012, .002)
    it.put(v, [[q * n + i, q * n + (i + 1) % n, q * n + n + (i + 1) % n, q * n + n + i] for q in (0, 1) for i in range(n)], 'metal', bind, lambda p: p - c, False, tone=[.02] * n + [.16] * n, closed=False, name='lip', smooth=50)

class Net:
    """Panels given by their corners: angles A[column], heights Z[column][row]. Columns that lie inside one flat face stay invisible, so an edge can be jagged while the face stays broad."""
    def __init__(s, S, A, Z): s.S, s.A, s.Z, s.n, s.m = S, A, Z, len(A), len(Z[0])
    def __call__(s, a, h, o=0.):
        x, y = a / 100, h / .1; i, j = max(0, min(s.n - 2, int(x))), max(0, min(s.m - 2, int(y))); u, w = x - i, y - j; p = lambda i, j: s.S(s.A[i], s.Z[i][j], o); return p(i, j).lerp(p(i + 1, j), u).lerp(p(i, j + 1).lerp(p(i + 1, j + 1), u), w)
    def plate(s, it, **k): return plate(it, s, 0, 100 * (s.n - 1), 0, .1 * (s.m - 1), cols=SP(s.n - 1), rows=SP(s.m - 1), **k)
SLAB = dict(rim='', bevel='tblr', edges='tblr', ramp=GLASS, both=False, smooth=9)

def chest_hull(b):
    if b.k == 0: r = [(1.03, .146, .122, .118, 2.2), (1.09, .144, .125, .118, 2.2), (1.16, .155, .134, .134, 2.3), (1.215, .170, .150, .156, 2.6), (1.255, .182, .158, .172, 2.6), (1.31, .189, .149, .186, 2.6), (1.37, .185, .122, .186, 2.5), (1.41, .172, .096, .177, 2.3), (1.445, .146, .076, .160, 2.2), (1.475, .114, .064, .140, 2.1)]
    else: r = [(1.075, .124, .106, .092, 2.15), (1.11, .119, .109, .087, 2.15), (1.16, .126, .116, .096, 2.4), (1.205, .146, .140, .118, 2.6), (1.24, .157, .150, .133, 2.6), (1.30, .159, .125, .140, 2.5), (1.34, .150, .092, .131, 2.3), (1.37, .131, .072, .121, 2.3), (1.40, .104, .065, .108, 2.2), (1.425, .088, .066, .098, 2.1)]
    return Hull(r)

def torso(b):
    it = new(b, 'Broken Plate', 'torso'); shirt(it, ramp=MAIL, hem=.028, collar=.006); nape(it, b); H = chest_hull(b); f = (1., .88)[b.k]; top, hem, wt, m0 = Z(b, 1.460, 1.394), Z(b, 1.046, 1.090), Z(b, 1.140, 1.160), Z(b, 1.172, 1.186)
    SB = lambda v: (lambda w: {'Spine1': 1 - w, 'Spine2': w} if 0 < w < 1 else CH if w else WB)(soft((v.z - m0) / .08)); nk = lambda s: top - .050 * f * (1 - soft(s / .7)) - .016 * soft((s - .7) / .3)
    side = curve((0, 80), (.25, 73), (.55, 70), (.82, 75), (1, 86)); sideb = curve((0, 72), (.12, 66), (.30, 67), (.55, 70), (.82, 75), (1, 86))
    def PL_(x, z, o=0., bk=0):
        # plain steel in true planes: on each half one broad flat face from the center edge to 60, then a firm side. x runs from 0 to 100
        q = (sideb if bk else side)(clamp((top - z) / (top - wt))) / 100; u = lambda k: (180 - k * q) if bk else k * q; fade = soft((top - .01 - z) / .05); e0, e1 = (.0115 if bk else .0175) * fade, .0095 * fade; m = abs(x); p = H(u(0), z, o + e0).lerp(H(u(60), z, o + e1), m / 60) if m <= 60 else H(u(60), z, o + e1).lerp(H(u(100), z, o), (m - 60) / 40); return Vector((-p.x if x < 0 else p.x, p.y, p.z))
    for back in (0, 1):
        w = lambda q: 180 - q if back else q; plate(it, H, w(0), w(91), wt + (.105 if back else .050) * f, hem, cols=(.14, .28, .42, .56, .70, .85), rows=(.25, .48, .72), off=lambda s, t: .001 - .012 * (1 - soft(t / .55)), rim='', bevel='b', edges='b', lip=.02, bind=WB, center=True, name='waist', smooth=60)
        plate(it, lambda x, z, o=0., bk=back: PL_(x, z, o, bk), 0, 100, nk if not back else (lambda s: top - .006 - .024 * (1 - soft(s / .5))), wt - .012 * f, cols=(.15, .30, .45, .60, .73, .87), rows=(.14, .30, .46, .60, .70, .84), off=lambda s, t, back=back: .010 + .002 * soft(t / .8) + (0. if back else Z(b, .007, .005) * max(0., 1 - abs(t - .70) / .20)), rim='rb', edges='rb', bind=CH, center=True, name='breast' if not back else 'back', lip=.03, th=.008, **{**R1, 'smooth': 12})
    collar(it, b, f)
    # the main shard from the right ribs to the left shoulder, a splinter above and one below
    zc = Z(b, 1.232, 1.240); F = lambda a, h, o=0.: (lambda g, bk: PL_((g if not bk else math.copysign(180 - abs(g), g)) * 100 / (sideb if bk else side)(clamp((top - h) / (top - wt))), h, o + .010, bk))((a + 180) % 360 - 180, abs((a + 180) % 360 - 180) > 90); k = Z(b, 2.30, 1.98) / 10
    big = [(46, -66), (37, -34), (31, -31), (33, -10), (12, 14), (8, 10), (-8, 38), (-36, 67), (-42, 36), (-33, 12), (-38, 6), (-22, -14), (4, -40)]; shard(it, F, 1, zc, big, (0, 7), Z(b, .024, .027), CH, k=k, rim=.0085, sag=.009, mid=3, flat=.12)
    shard(it, F, -5, Z(b, 1.376, 1.348), [(-2.4, 1.2), (-.8, -.7), (3.0, -1.7), (1.2, .8), (.2, .6)], (0, 2), .014, CH, k=f, rim=.0032, sag=.004); shard(it, F, 19, Z(b, 1.150, 1.174), [(-1.7, 2.7), (-1.2, .2), (-.5, .3), (2.2, -2.3), (.9, .9)], (0, 3), .013, CH, k=f, rim=.0032, sag=.004)
    # behind the left shoulder blade its point comes out again
    spike(it, F, 153, Z(b, 1.318, 1.292), [(-2.6, -1.6), (-.6, -3.4), (1.9, -1.9), (2.4, 1.6), (.3, 3.0), (-2.2, 1.4)], (-3.0, -4.6, .062), CH, k=f)
    shoulders(it, b, f)
    it.clear(A.covers(b, 'torso'), only=('shirt',)); under(it, 'shirt', H, hem - .11, hem - .012, lambda a, z: False, share=.70, wide=2., bind=HP); under(it, 'shirt', H, hem - .012, hem + .035, lambda a, z: False, share=.79, wide=2.)
    under(it, 'shirt', H, hem + .035, Z(b, 1.45, 1.385), lambda a, z: wt + .03 < z < Z(b, 1.42, 1.36) and (a < 30 or a > 138), bind=SB, share=.88); slim(it, b, 'shirt'); gore(it, b, H, SB, MAIL, m0 - .04, off=lambda s, t: -.022 + .017 * (1 - soft((s - .12) / .25)), keep_front=62, sink=.007); return it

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
    g0 = lambda a, u, o=0.: G(a, clamp(u, 0., 1.), o); L = Flat(g0, (-88, -30, 46, 88), (0., .32, .84), True); T_ = [(-84, .13, .44), (-54, .06, .52), (-30, .03, .50), (-14, .05, .86), (4, -.02, .66), (24, .02, .70), (46, .02, .76), (62, .07, .54), (84, .14, .47)]
    Net(L, [q[0] for q in T_], [[q[1], .32, q[2]] for q in T_]).plate(it, off=.014, bind=LA, name='glass_cap', th=.020, lip=.012, inside=True, bw=.012, bd=.0090, **SLAB)

def hands(b):
    it = new(b, 'Half-Glass Gauntlets', 'hands'); glove(it, b, MAIL); J, e = b.J['LeftForeArm'], b.E['LeftForeArm']; d = (e - J).normalized(); L = (e - J).length; B = {'LeftForeArm': 1}; f = (1., .9)[b.k]
    V = Limb(b, ('LeftForeArm',), J, d, (1, 0, .3), ((.012, .012), (.05, .012), (.10, .012), (.15, .011), (L - .02, .010))); u_ = lambda s: abs(2 * s - 1)
    for S, BB in ((V, B), (right(V), rb(B))):      # leather under both, so the plates have something to sit on
        plate(it, S, -180, 180, L - .060 * f, L - .004, cols=SP(12), rows=(.5,), off=.001, rim='', bevel='tb', edges='tb', bind=BB, both=False, name='cuff', role='wrap', ramp=HIDE, lip=.02, th=.005, smooth=60)
        plate(it, S, -180, 180, .078, .098, cols=SP(12), rows=(), off=.001, rim='', bevel='tb', edges='tb', bind=BB, both=False, name='strap', role='wrap', ramp=HIDE, lip=.006, th=.004, smooth=60)
    plate(it, right(V), lambda t: -mix(96, 84, t), lambda t: mix(96, 84, t), lambda s: -.022 + .034 * u_(s) ** 2, L - .030 * f, cols=SP(8), rows=(.2, .45, .72), off=lambda s, t: .006 + .008 * (1 - soft(t / .45)) + .003 * max(0., 1 - u_(s) / .25), rim='tblr', edges='tblr', bind=rb(B), both=False, name='forearm', lip=.02, th=.007, inside=True, **R1)
    # left: one long shard, the elbow end broken
    K = Flat(V, (-104, -34, 40, 104), (-.05, L), True); T_ = [(-92, .040, L - .050), (-60, -.006, L - .022), (-34, .012, L - .030), (-16, -.060, L - .012), (4, -.026, L - .030), (22, -.020, L - .020), (40, .010, L - .012), (64, .004, L - .036), (88, .046, L - .044)]
    Net(K, [q[0] for q in T_], [[q[1], mix(q[1], q[2], .5), q[2]] for q in T_]).plate(it, off=lambda s, t: .010 + .010 * (1 - soft(t / .8)), bind=B, name='glass_forearm', th=.015, lip=.01, inside=True, bw=.0095, bd=.0070, **SLAB)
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
    k = dict(role='wrap', ramp=MAIL, rim='', name='mail', edges='b', lip=.012); plate(it, H, -44, 44, bb - .02, Z(b, .700, .722), cols=SP(8), rows=(.2, .45, .72), off=-.014 if b.k == 0 else -.028, bind=B, both=False, smooth=60, **k)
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
    F = lambda a, h, o=0.: H(a, h, o + .036); shard(it, F, -58, z(.905), [(-3.6, 5.4), (-2.2, .4), (-1.4, .6), (.4, -3.4), (3.6, -5.4), (2.0, .2), (-.2, 3.0)], (0, 4), .016, B, k=f, rim=.0042, sag=.006); shard(it, F, -48, z(.970), [(-1.9, 2.1), (-.3, -1.3), (2.3, -2.5), (.9, .9)], (0, 2), .012, B, k=f, rim=.0032, sag=.004)
    knees(it, b, f)
    for p in it.parts:
        if p['name'] == 'trousers': p.setdefault('over', {}).update({i: HP for i, v in enumerate(p['v']) if v.y > .045 and v.z > Z(b, .86, .885)})
    it.clear(A.covers(b, 'legs'), only=('trousers',)); under(it, 'trousers', H, Z(b, .60, .62), Z(b, .80, .75), lambda a, z: False, share=Z(b, .90, .84), wide=1.5); under(it, 'trousers', H, Z(b, .80, .75), 1.2, lambda a, z: False, share=Z(b, .82, .74), wide=1.5, bind=B if b.k else None); under(it, 'trousers', H, bb - .004, 1.2, lambda a, z: False, share=.76, wide=1.5, bind=HP); under(it, 'trousers', H, Z(b, .89, .93), bb - .004, lambda a, z: False, share=.72, wide=1.5, bind=HP); seat(it, H, Z(b, .770, .795), bb - .004, B, share=.60); it.shin.tuck(it, 'trousers', .030, .60, .010); it.kneecap.tuck(it, 'trousers', -.09, .10, .012); return it

def knees(it, b, f):
    J, hip, ank = b.J['LeftLeg'], b.J['LeftUpLeg'], b.J['LeftFoot']; up = (J - hip).normalized(); dn = (ank - J).normalized(); FR, O = (0, -1, 0), (1, 0, 0); hz = lambda z: J.z - z; L = (ank - J).length; RK = rb(KN)
    K = Limb(b, ('LeftUpLeg', 'LeftLeg'), J, up, FR, ((-.12, .014), (-.08, .015), (-.03, .017), (.0, .018), (.04, .018)), O); zt, zb = Z(b, .604, .616), Z(b, .466, .478)
    plate(it, K, 34, 326, hz(Z(b, .548, .560)), hz(Z(b, .522, .534)), cols=SP(9), rows=(), off=.004, rim='', bevel='tb', edges='tb', lip=.006, th=.004, bind=TH, name='knee_strap', role='wrap', ramp=HIDE, smooth=60)
    # right: a plain cap with a soft ridge
    e = curve((0, 40), (.40, 56), (.8, 40), (1, 22)); plate(it, right(K), lambda t: -.82 * e(t), e, lambda s: hz(zt) + .014 * abs(2 * s - 1) ** 2, lambda s: hz(zb + .016) - .010 * abs(2 * s - 1), cols=(.14, .32, .5, .68, .86), rows=(.2, .42, .65, .85), off=lambda s, t: .008 + .014 * math.sin(math.pi * clamp(t * .9 + .05)) * (1 - .6 * abs(2 * s - 1)) , rim='tblr', edges='tblr', bind=RK, both=False, name='knee', inside=True, lip=.015, th=.007, **R1)
    # left: broken glass bent round the knee, sitting in a plain metal cup
    e2 = curve((0, 44), (.40, 62), (.8, 46), (1, 26)); plate(it, K, lambda t: 6 - 1.12 * e2(t), lambda t: 6 + 1.12 * e2(t), lambda s: hz(zt - .004) + .014 * abs(2 * s - 1) ** 2, lambda s: hz(zb + .014) - .010 * abs(2 * s - 1), cols=(.14, .32, .5, .68, .86), rows=(.2, .42, .65, .85), off=.006, rim='tblr', edges='tblr', bind=KN, both=False, name='knee_cup', inside=True, lip=.015, th=.006, **R1)
    KG = Flat(K, (-56, -20, 40, 66), (hz(zt), hz(mix(zt, zb, .5)), hz(zb)), True); T_ = [(-36, .562, .526), (-20, .590, .500), (4, .626, .474), (22, .596, .498), (44, .578, .524)]; dz = Z(b, 0., .011)
    Net(KG, [q[0] for q in T_], [[hz(q[1] + dz), hz(mix(zt, zb, .5)), hz(q[2] + dz)] for q in T_]).plate(it, off=.015, bind=KN, name='glass_knee', th=.012, lip=.01, inside=True, bw=.0085, bd=.0065, **SLAB)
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
    H = Hull([(z, w * rx, a * rf, c * rf, k) for z, w, a, c, k in sorted([(chin - .03, .84, .92, .92, 2.1), (chin + .035, .95, 1.03, .99, 2.15), (eye - .02, 1.0, 1.05, 1.05, 2.15), (ap, .001, .001, .001, 2.)] + dome)], fr); cg = lambda a: (lambda u: min(u, 180 - u))(abs((a + 180) % 360 - 180)); H.keel = lambda a, h: .0190 * max(0., 1 - cg(a) / 30) * soft((h - (eye if abs(a) < 90 else nb)) / .04) * soft((ap - h) / .02) + (.012 * math.exp(-(a / 24) ** 2) * soft((eye + .03 - h) / .05) if abs(a) < 90 else 0.)
    C = (.03, .09, .17, .26, .36, .46, .56, .67, .78, .89); br = lambda s: eye + .012 - .036 * f * (1 - soft(s / .26))
    # skull and brow in one: its edge dips to a point between the eyes and runs back over the cheeks
    plate(it, H, 0, 180, ap, lambda s: mix(br(s), nb - .014, soft((s - .50) / .10)), cols=C, rows=(.07, .15, .25, .38, .54, .72, .88), off=lambda s, t: .006 * soft((t - .55) / .4), rim='b', edges='b', bind=HD, center=True, name='skull', lip=.014, th=.007, **{**R1, 'smooth': 24})
    dk = lambda a, h, o=0.: H(a, h, o - .005); plate(it, dk, 0, 116, eye + .030, chin + .002, cols=(.1, .25, .45, .72, .89), rows=(.2, .45, .75), off=0., rim='', edges='', bind=HD, center=True, name='slit', role='dark', ramp=DARK, smooth=60)
    ct = lambda s: br(.5 * s) - .0145 * f - .003 * f * math.sin(math.pi * clamp(s / .6)); cb = lambda s: chin - .012 * f + .052 * f * soft((s - .1) / .9)
    plate(it, H, lambda t: mix(3.6, 2.4, t), 110, ct, cb, cols=(.07, .16, .27, .40, .54, .70, .86), rows=(.2, .45, .72), off=lambda s, t: .0035 + .003 * t - .002 * s - .009 * soft((s - .80) / .15), rim='tbl', edges='tblr', bind=HD, name='cheek', lip=.012, th=.007, **R2)
    # the glass through the left brow, and a splinter above it
    wd = lambda h: max(.02, H(90, h).x); SF = lambda a, h, o=0.: H(30 + (a - 30) * wd(eye + .068 * f) / wd(h), h, o + .003);      # widths stay true on the dome, so a straight shard stays straight
    shard(it, SF, 30, eye + .060 * f, [(-4.8, 5.8), (-3.6, 1.2), (-2.6, 1.4), (-.4, -2.8), (5.0, -6.0), (4.2, -2.2), (3.0, -1.6), (2.4, 1.4), (-1.0, 3.4)], (0, 4), .019, HD, k=f, rim=.0050, sag=.006); shard(it, SF, 14, eye + .104 * f, [(-2.0, 1.5), (-.9, -.7), (2.5, -1.9), (.9, 1.0)], (0, 2), .013, HD, k=f, sag=.004)
    aventail(it, b, H, chin, f); return it

def aventail(it, b, H, chin, f):
    """Mail from the helmet's rim down into the collar."""
    z1, z0 = chin + .055, Z(b, 1.452, 1.398); wn = (.086, .074)[b.k]; N = Hull([(z0, wn * 1.02, .066 * f, (.106, .094)[b.k], 2.1), (chin, wn, .074 * f, (.104, .092)[b.k], 2.1)]); zi = chin + .030; chn = lambda a, z: .016 * b.k * soft(1 - abs(a) / 45) * soft((z - chin + .025) / .02); drape = lambda a, z, o=0.: N(a, z, o + chn(a, z)).lerp(H(a, z, o - .0075), soft((z - chin + .004) / (zi - chin + .004)))
    plate(it, drape, 0, 180, z1, curve((0, z0), (.32, z0 + .006), (.52, mix(z0, chin, .8)), (.70, chin - .034), (1, chin - .042)), cols=(.08, .18, .30, .42, .55, .68, .84), rows=(.27, .44, .58, .76), off=0., rim='', bevel='b', edges='b', th=.005, lip=.01, bind=lambda v: (lambda w: {'Head': w, 'Neck': 1 - w} if w > 0 else {'Neck': 1})(clamp((v.z - chin + .01) / .04)), center=True, role='wrap', ramp=MAIL, name='aventail', smooth=60)

A.SETS['hollowglass'] = dict(torso=torso, hands=hands, legs=legs, feet=feet, head=head)
