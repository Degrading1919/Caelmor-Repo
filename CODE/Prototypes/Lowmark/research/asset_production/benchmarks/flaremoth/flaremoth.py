# Flaremoth silk: thin red-gold layers that hang like broken glass over black. Reference: benchmarks/references/Mage/07 Flaremoth silk.png, build brief: benchmarks/briefs/mage/07_FLAREMOTH_SILK.md.
# What makes it its own: nothing is the same on both sides. Layers run from short at the left front to long at the right and behind, every hem breaks into sharp uneven points, and one amber glass drop hangs on the left breast.
import armour as A, wear
from wear import Worn, shirt, trousers
from plates import *
from plate import close_crown, Hull, Limb, under, plate, curve, line, soft, clamp, mix, gore
from hide import Norm, Cape, beneath, tube, fold, cord, shoe, seam
from drape import cape_bind, cape_sleeve, pressed
from robe import Robe, robe_bind, high_low
from shell import shell, ring, tight
from shell import ring as shell_ring
from mathutils.bvhtree import BVHTree
CLOTH = ('#100e0f', '#1f1b1c', '#342d2e', '#50474a'); RED = ('#2a0d0a', '#571f18', '#863527', '#b5573a'); WINE = ('#1c0c0c', '#3a1a19', '#5b2b28', '#80433b'); DEEP = ('#0b0a0a', '#161213', '#241d1e', '#393031'); GOLD = ('#5a2c10', '#a35a22', '#d58d3c', '#f2c274'); AMBER = ('#6b2f0c', '#b8661c', '#e69a3a', '#ffd890')
BELT = ('#1c110b', '#38241a', '#543a2a', '#7a5a44'); WIRE = ('#17130f', '#2d2620', '#4a4037', '#75685a'); WRAP = ('#17110e', '#2f231d', '#493830', '#6b5548'); SHOE = ('#1d120d', '#38241a', '#54392a', '#785844'); SOLE = ('#130c08', '#241710', '#38261b', '#503a2c'); INK = ('#070606', '#0e0c0c', '#171414', '#231f1f')
new = lambda b, n, slot: Worn(b, 'x', 'Flaremoth ' + n, slot, 'steel', 9000, metal=WIRE, wrap=CLOTH); Z = lambda b, m, f: (m, f)[b.k]; rad = math.radians; SP = lambda n: tuple(i / n for i in range(1, n))
burnt = lambda ramp, rim='blr', rw=.0060, **k: dict(role='wrap', rim=rim, rw=rw, rise=.0012, bev=.0012, ramp=GOLD, rim_tone=-.05, fill=('wrap', dict(ramp=ramp)), back=('wrap', dict(ramp=ramp)), **k)      # the bright broken edge
class Shard:
    """The hem of one layer: points (angle, height) from one side to the other. Low points stand out as ridges and high ones lie back, so the layer hangs in flat facets."""
    def __init__(s, P):
        a0, a1 = P[0][0], P[-1][0]; s.p = [((a - a0) / (a1 - a0), z) for a, z in P]; s.hem = line(*s.p); s.low = min(z for _, z in s.p); n = len(P)
        s.up = line(*[(q, 0. if i in (0, n - 1) else 1. if z < s.p[i - 1][1] and z < s.p[i + 1][1] else 0.) for i, (q, z) in enumerate(s.p)])
        g = [q for q, _ in s.p]; s.cols = tuple(sorted(set(round(x, 5) for i in range(n - 1) for x in ([g[i]] if i else []) + ([(g[i] + g[i + 1]) / 2] if g[i + 1] - g[i] > .05 else []))))

def shard(P, e0, e1, top, o, g, ramp, name, ridge=.014, all_round=False, rim=0., off=None):
    """One layer for tools/shell.py. P: its hem, (angle, height) from one side to the other, long slants that each end in a steep break; e0, e1: the angles of its two edges at the top. Low points stand out as ridges and high ones lie back, so the layer hangs in flat facets."""
    a0, a1 = P[0][0], P[-1][0]; n = len(P); zl = min(z for _, z in P); up = line(*[((a - a0) / (a1 - a0), 1. if 0 < i < n - 1 and z < P[i - 1][1] and z < P[i + 1][1] else 0.) for i, (a, z) in enumerate(P)]); tz = lambda z: clamp((top - z) / (top - zl))
    def relief(a, z):
        t = tz(z); l, h = mix(e0, a0, t), mix(e1, a1, t)
        while a < l - 1e-3: a += 360
        while a > h + 1e-3 and a - 360 >= l - 1e-3: a -= 360
        return ridge * up(clamp((a - l) / (h - l))) * soft(t * 1.6)
    s = [(a - a0) / (a1 - a0) for a, _ in P]; at = lambda q, z: (mix(mix(e0, a0, tz(z)), mix(e1, a1, tz(z)), q), z); H = [at(q, z) for q, (_, z) in zip(s, P)]
    lines = [[at(q, mix(top, z, i / 8)) for i in range(9)] for q, (_, z) in list(zip(s, P))[1:-1]]; col = lambda q, z: [at(q, mix(top, z, i / 8)) for i in range(8)]
    path = ring(line(*P), top, pts=[a for a, _ in P[:-1]]) if all_round else col(0., P[0][1]) + H + col(1., P[-1][1])[::-1]
    return dict(name=name, path=path, off=off or (lambda z: g + (o - g) * soft((top - .02 - z) / .15)), relief=relief, lines=lines, ramp=ramp, smooth=24, **({} if all_round or not rim else dict(rim=rim, rim_ramp=GOLD, wall_ramp=ramp, rise=.0015)))

def cape(b):
    if b.k == 0: return Cape([(.092, 1.476), (.150, 1.466), (.216, 1.448), (.270, 1.408), (.303, 1.345), (.324, 1.250), (.334, 1.17)], [(.106, 1.430), (.144, 1.386), (.176, 1.342), (.198, 1.300), (.209, 1.262), (.216, 1.200), (.219, 1.12)], [(.068, 1.494), (.094, 1.454), (.121, 1.398), (.142, 1.325), (.152, 1.255), (.157, 1.175), (.160, 1.10)], .060, q=2.15)
    return Cape([(.078, 1.424), (.124, 1.412), (.180, 1.396), (.228, 1.360), (.258, 1.306), (.279, 1.220), (.288, 1.15)], [(.089, 1.379), (.125, 1.339), (.164, 1.298), (.185, 1.264), (.192, 1.236), (.194, 1.190), (.195, 1.12)], [(.042, 1.440), (.064, 1.404), (.082, 1.351), (.097, 1.293), (.105, 1.242), (.110, 1.180), (.112, 1.11)], .045, q=2.15)
def trunk_hull(b):
    if b.k == 0: r = [(1.00, .150, .126, .126, 2.15), (1.05, .149, .127, .118, 2.15), (1.10, .151, .130, .124, 2.15), (1.16, .158, .133, .140, 2.2), (1.22, .169, .133, .158, 2.3), (1.29, .177, .132, .178, 2.4), (1.35, .178, .112, .180, 2.4), (1.42, .160, .080, .166, 2.3)]
    else: r = [(1.03, .140, .110, .106, 2.1), (1.08, .130, .112, .096, 2.1), (1.12, .130, .116, .094, 2.1), (1.17, .137, .123, .101, 2.2), (1.22, .147, .131, .114, 2.3), (1.265, .150, .129, .124, 2.35), (1.31, .146, .106, .126, 2.35), (1.38, .120, .066, .112, 2.2)]
    return Hull(r)
def calm(b, k=1., far=.035):
    """Cloth on the trunk: most of the pull of the arms goes to the chest, so it does not tear at the armhole."""
    def w(p):
        o = dict(b.weights(p)); q = k * (1 - soft((abs(p.x) - b.J['LeftArm'].x + .01) / far)); m = sum(o[n] for n in o if 'Arm' in n or 'Shoulder' in n) * q
        o = {n: x * (1 - q) if 'Arm' in n or 'Shoulder' in n else x for n, x in o.items()}; o['Spine2'] = o.get('Spine2', 0) + m; return o
    return w
def press(p, high, gap, reach=5):
    """Press a layer down below the cape, and let the dent run out over the neighbouring points, so no notch is left at the cape's edge."""
    v0 = [v.copy() for v in p['v']]; beneath([p], high, gap=gap, edge=.012, deep=.015 + gap); D = [a - b for a, b in zip(p['v'], v0)]; nb = [set() for _ in v0]
    for q in p['f']:
        for i, x in enumerate(q): nb[x].add(q[i - 1]); nb[q[i - 1]].add(x)
    at = {}
    for i, v in enumerate(v0): at.setdefault(tuple(round(c, 4) for c in v), []).append(i)
    for g in at.values():
        for x in g: nb[x].update(g)
    for _ in range(reach): D = [max([d] + [D[j] * (.72 if (v0[i] - v0[j]).length > .002 else 1.) for j in nb[i]], key=lambda q: q.length) for i, d in enumerate(D)]
    p['v'] = [a + d for a, d in zip(v0, D)]
def torso(b):
    it = new(b, 'Broken Cape', 'torso'); f = (1., .9)[b.k]; shirt(it, ramp=CLOTH, hem=.028, collar=.004); H = trunk_hull(b); hem = Z(b, 1.044, 1.090); C = cape(b); CN = Norm(C); J, e = b.J['LeftArm'], b.E['LeftArm']; vb = calm(b); cb0 = cape_bind(b, C, arm=.44, back=.56, start=.125); SPN = {'Spine2': 1}
    def cb(p):          # in front the wrap stays more with the chest, or its corner folds over itself when an arm crosses
        x = abs(p.x); t = .66 * soft((x - .01) / .07) * (1 - soft((p.y - C.cy + .02) / .08)) * (1 - soft((x - J.x - .03) / .09)); t += .75 * soft((p.y - C.cy - .02) / .08) * (1 - soft((x - .13) / .10)); o = {n: q * (1 - t) for n, q in cb0(p).items()}; o['Spine2'] = o.get('Spine2', 0) + t; return {n: q for n, q in o.items() if q > 1e-4}
    cb = pressed(CN, cb, u1=1.25)
    # the coat: fitted, closed in the middle, with long seams that run together toward the waist
    top = lambda a: Z(b, 1.285, 1.240) + .115 * f * abs(math.cos(rad(a))) ** .9; k = dict(role='wrap', bind=vb, smooth=62, th=.005); R = (.12, .26, .40, .54, .68, .80, .90); O = lambda t: .0030 - .014 * soft((t - .84) / .16)
    plate(it, H, 0, 180, lambda s: top(180 * s), hem, cols=SP(14), rows=R, off=lambda s, t: O(t) + .0016 * (1 - soft(s / .02)), rim='', edges='', center=True, ramp=CLOTH, name='coat', **k)
    # one red strip crosses to the left shoulder
    zt, zb = Z(b, 1.360, 1.306), hem + .012; plate(it, H, lambda t: mix(16, -58, t), lambda t: mix(52, -14, t), zt, zb, cols=(.2, .42, .7), rows=(.2, .4, .6, .8), off=lambda s, t: .0145 + .007 * math.sin(math.pi * clamp(s * 1.6)) - .010 * soft((t - .86) / .14), both=False, bind=vb, name='strip', smooth=34, th=.004, lip=.010, edges='lr', bevel='lr', rim='', role='wrap', ramp=RED)
    # the broken cape: one thin layer all the way round, five uneven points, longest behind on the right; its ends cross at the left front under the drop
    def low(zf):
        def g(a):
            u, w = 0., 1.2
            for _ in range(24): m = (u + w) / 2; u, w = (m, w) if CN(a, m).z > zf(a) else (u, m)
            return u
        return g
    k_ = f; hz = Z(b, 1.262, 1.272); D_ = lambda P: [(a, hz + z * k_) for a, z in P]
    HU = .30; CP = lambda a, h, o=0.: CN(a % 360, -h / HU, o); LAY = []
    for name, P, o0, ramp, ri in (('yoke', D_([(-305, .070), (-262, .046), (-206, .040), (-152, .030), (-104, .050), (-60, .040), (-20, .056), (20, .070), (55, .070)]), .003, WINE, .004),
                                  ('petal', D_([(-196, .050), (-160, -.040), (-143, -.112), (-134, -.020), (-104, .050)]), .006, RED, .013), ('petal', D_([(104, .050), (136, -.002), (150, -.050), (158, .012), (186, .056)]), .008, WINE, .013),
                                  ('petal', D_([(-132, .052), (-104, .002), (-92, -.040), (-84, .018), (-58, .054)]), .011, WINE, .012), ('petal', D_([(60, .056), (84, .010), (96, -.020), (104, .028), (128, .056)]), .013, RED, .012),
                                  ('petal', D_([(-84, .056), (-54, -.030), (-42, -.082), (-35, -.012), (-8, .050)]), .016, RED, .012), ('petal', D_([(16, .062), (40, .020), (52, -.010), (59, .034), (84, .062)]), .018, WINE, .012)):
        g = low(lambda a, P=P: line(*P)(a)); Q = [(a, -HU * g(a)) for a, _ in P]; w_ = (Q[-1][0] - Q[0][0]) * .10 * (name == 'petal'); LAY.append(shard(Q, Q[0][0] - w_, Q[-1][0] + w_, -.012, 0, 0, ramp, name, ridge=ri, off=lambda h, o0=o0, q=min(z for _, z in Q): .003 + o0 * soft(-h / .12) + .007 * clamp((q + .09 - h) / .09) ** 1.5))
    shell(it, CP, cb, -.012, LAY, step=(11, .045), inner=lambda h: .0, inner_ramp=WINE, inner_to=9., seg_=.08)
    if b.k == 0: r = [(1.42, .108, .086, .128, 2.1), (1.47, .097, .082, .126, 2.1), (1.525, .088, .080, .112, 2.1)]
    else: r = [(1.36, .092, .076, .096, 2.1), (1.41, .083, .076, .092, 2.1), (1.462, .076, .080, .084, 2.1)]
    t0 = Z(b, 1.506, 1.442); NH = Hull(r); plate(it, NH, 0, 180, curve((0, t0 - .078 * f), (.14, t0 - .050 * f), (.34, t0 - .010), (.6, t0), (1, t0 + (.004, .042)[b.k])), t0 - .10 * f, cols=SP(8), rows=(.4,), off=lambda s, t: .004 + .004 * (1 - t), rim='', bevel='t', edges='t', th=.007, lip=.05, bind='skin', center=True, role='wrap', ramp=DEEP, name='collar_inner', smooth=66)
    # a loose cowl: two folds that hang deeper on the right
    mid = curve((0, .12), (30, .06), (90, .0), (180, -.02)); gg = curve((0, .55), (30, .74), (90, 1.), (180, 1.25)); far = lambda a: min(abs(a), 360 - abs(a)); sl = lambda a: .030 * math.sin(rad(-a - 20))
    for i, (h0, h1, am, o) in enumerate(((.08, .24, .010, .020), (-.04, .14, .013, .023))):
        plate(it, CN, -181.5, 181.5, lambda s, h0=h0: mid(far(360 * s - 180)) + h0 * gg(far(360 * s - 180)), lambda s, h1=h1, i=i: mid(far(360 * s - 180)) + (h1 + sl(360 * s - 180) * (2 - i)) * gg(far(360 * s - 180)), cols=SP(22), rows=(.2, .5, .8), off=o, relief=lambda s, t, am=am, i=i: am * f * (1.15 + .30 * math.sin(math.tau * (2 * s + .37 * i))) * math.sin(math.pi * clamp(t)) ** .8, keep=True, rim='', bevel='b', edges='b', th=.005, lip=.012, both=False, bind=lambda p: SPN, role='wrap', ramp=RED, name='cowl', smooth=52)
    # the amber drop: six-sided glass in a loop of charred wire, on a short dark strap that comes out from under the cowl. It lies on the cloth
    a_ = 24; g_ = low(lambda a: Z(b, 1.322, 1.292)); T = CN(a_, g_(a_), .024); dz = .092 * f; zq = T.z - .022 * f - dz; Q = H(math.degrees(math.asin(min(.9, T.x * .92 / H(90, zq).x))), zq, .0230); ax = (Q - T).normalized(); sd = Vector((1, 0, 0)); sd = (sd - ax * sd.dot(ax)).normalized(); fw = ax.cross(sd); fw = fw if fw.y < 0 else -fw
    pt = lambda x, y_, l: T + sd * x * f + fw * y_ * f + ax * l * f; cg = pt(0, 0, .06)
    v = [pt(r_ * math.cos(math.tau * i / 6), .8 * r_ * math.sin(math.tau * i / 6), l) for r_, l in ((.0045, .012), (.0185, .046), (.0205, .062), (.0010, .118)) for i in range(6)]; it.put(v, [[r_ * 6 + i, r_ * 6 + 6 + i, r_ * 6 + 6 + (i + 1) % 6, r_ * 6 + (i + 1) % 6] for r_ in range(3) for i in range(6)], 'metal', SPN, lambda p: p - cg, False, ramp=AMBER, closed=False, name='drop', smooth=10)
    cord(it, [pt(math.cos(q) * .020, .004 * math.sin(q), .000 - math.sin(q) * .021) for q in [math.tau * i / 10 for i in range(10)]], .0042 * f, WIRE, SPN, 'wire', n=5, loop=True); cord(it, [pt(*q) for q in ((-.012, .002, .042), (.010, .013, .032), (.013, -.004, .020), (-.008, .006, .012))], .0026 * f, WIRE, SPN, 'wire', n=5)
    plate(it, CN, lambda t: a_ - mix(9, 5, t) + 6 * (1 - t), lambda t: a_ + mix(9, 5, t) + 6 * (1 - t), .16, g_(a_) - .02, cols=(.5,), rows=(.25, .5, .75), off=.0235, rim='', bevel='lrb', edges='lrb', th=.004, lip=.006, both=False, bind=SPN, role='wrap', ramp=BELT, name='strap', smooth=40)
    d = (e - J).normalized(); L = (e - J).length; cut = .32 * L; n_ = 14; wb, sb = cape_sleeve(b, vb, cb, J, d, cut)
    # sleeves: a plain narrow one, and two thin lengths of silk that fall open from the elbow
    st = [('LeftArm', t) for t in (.32, .42, .52, .64, .76, .89)] + [('LeftForeArm', t) for t in (.0, .12, .24, .36, .48)]; gr = (.002, .003, .005, .006, .006, .006, .006, .005, .004, .003, .002)
    tube(it, b, st, n_, lambda i, a, u: gr[i] * f, 'sleeve', CLOTH, cap=Z(b, .064, .062), start=.5, smooth=60, bind=sb); sl = it.parts[-2:]; m = len(st)
    G = sl[0]['v'] if sl[0]['v'][-1].x > 0 else sl[1]['v']; ring = lambda i: [G[i * n_ + j].copy() for j in range(n_)]; ctr = lambda q: sum(q, Vector()) / len(q)
    def at(u, o):
        i = min(int(u), m - 2); q, w = ring(i), ring(i + 1); P = [a.lerp(c, u - i) if u <= m - 1 else c + (c - a) * (u - m + 1) for a, c in zip(q, w)]; c = ctr(P); return [p + (p - c).normalized() * o for p in P]
    jl = min(range(n_), key=lambda j: ring(m - 1)[j].z)          # the lowest side of the arm
    c_ = ctr(ring(m - 3)); jb = max(range(n_), key=lambda j: (ring(m - 3)[j] - c_).y * .8 - (ring(m - 3)[j] - c_).z * .6); tw = 1 if ring(m - 3)[(jb + 3) % n_].x > ring(m - 3)[(jb - 3) % n_].x else -1          # the point sits behind the elbow, the long slant runs over the outside
    # two thin layers, one stepped shell: angle round the arm (0 at the point behind the elbow), height = -stations * .03
    US = .03; M_ = Vector((-1, 1, 1)); rs = [[p.copy() for p in ring(i)] for i in range(m)]
    def round_(a, h, o):
        u = max(0., -h / US); i = min(int(u), m - 2); x_ = (a / 360 * n_ * tw + jb) % n_; k = int(x_); r = x_ - k; pt = lambda i: rs[i][k % n_].lerp(rs[i][(k + 1) % n_], r); P, Q = pt(i), pt(i + 1); c0, c1 = ctr(rs[i]), ctr(rs[i + 1]); p = P.lerp(Q, u - i); c = c0.lerp(c1, u - i); return p + (p - c).normalized() * o * f
    n0 = (round_(10, -.15, 0) - round_(-10, -.15, 0)).cross(round_(0, -.12, 0) - round_(0, -.18, 0)); sg = 1 if n0.dot(round_(0, -.15, .01) - round_(0, -.15, 0)) > 0 else -1
    def layer_(E_, u0, o0, o1, ramp, name):
        end = lambda a: mix(E_[1], E_[0], clamp(1 - (a / 218 if a > 0 else -a / 82)) ** 1.35) + 1.9 * math.exp(-((a - 104) / 15) ** 2) + 1.2 * math.exp(-((a + 64) / 13) ** 2)          # three points, none like another
        off = lambda a, h: mix(o0, o1, clamp((-h / US - u0) / (end(a) - u0)) ** 1.3) + .007 * max(0, 1 - abs(a) / 25) * clamp((-h / US - u0) / (end(a) - u0)); return name, end, off, ramp
    LS = [layer_((13.4, 6.8), 1.0, .008, .046, WINE, 'petal'), layer_((9.8, 4.6), 1.0, .013, .044, RED, 'petal')]; pts = [-180, -150, -120, -95, -78, -64, -50, -28, -12, 0, 14, 36, 60, 82, 104, 124, 150]
    for side in (1, -1):
        s_ = sg * side; CA = (lambda a, h, o=0.: round_(a * sg, h, o)) if side == 1 else (lambda a, h, o=0.: round_(-a * sg, h, o) * M_)
        shell(it, CA, sb, -US, [dict(name=n__, path=shell_ring(lambda a, e_=e_: -US * e_(a * s_ if a * s_ > -180 else 180.), -US, pts=[a if s_ == 1 else (-a if a > -180 else -180) for a in pts]), off=lambda h: 0., relief=lambda a, h, o_=o_: o_(a * s_, h), ramp=r__, smooth=34) for n__, e_, o_, r__ in LS], step=(24, .034), under=lambda a, h: LS[0][2](a * s_, h) - .0045, inner_ramp=WINE, inner_to=9., seg_=.09)
    for p in it.parts:
        if p['name'] == 'shirt': p['bind'] = wb; keep = [i for i, q in enumerate(p['f']) if not all((Vector((abs(p['v'][x].x), p['v'][x].y, p['v'][x].z)) - J).dot(d) > cut - .008 and abs(p['v'][x].x) > J.x - .05 for x in q)]; p['tone'] = [p['tone'][i] for i in keep]; p['f'] = [p['f'][i] for i in keep]
    join = seam(it, 'sleeve', 'shirt', J, d, cut, n_, wb); it.clear(A.covers(b, 'torso'), only=('shirt',)); under(it, 'shirt', H, hem - .09, Z(b, 1.285, 1.245), lambda a, z: hem + .03 < z < Z(b, 1.23, 1.19), share=.84, wide=1.5, reach=J.x + .008)
    for p in it.parts:          # the shoulder sits lower under the wrap
        if p['name'] in ('shirt', 'sleeve'):
            for v in p['v']: q = Vector((abs(v.x), v.y, v.z)) - J; h = q.dot(d); r = q - d * h; v -= Vector((math.copysign(r.x, v.x * r.x), r.y, r.z)).normalized() * .012 * soft((abs(v.x) - J.x + .07) / .035) * (1 - soft((h - cut) / .055)) * soft((r.z + .02) / .025)
    N = lambda *n: [p for p in it.parts if p['name'] in n]; cp = N('cape', 'yoke'); gore(it, b, H, vb, CLOTH, Z(b, 1.225, 1.190), off=-.014, wide=Z(b, 1.07, 1.12), much=.7, covered=lambda a, z: hem + .01 < z < Z(b, 1.265, 1.222) + .115 * f * abs(math.cos(rad(a))) ** .9); beneath(N('gore'), cp, gap=.052, edge=.012, deep=.060); beneath(N('shirt'), cp, gap=.050, edge=.012, deep=.064)
    for p in N('coat'): press(p, cp, .046, 2)
    for p in N('strip'): press(p, cp, .036, 5)
    join(); return it

def hands(b):
    """Dark cloth wound round forearm and palm; the fingers are bare, so the skin that is not under a wrap has to stay visible."""
    it = new(b, 'Dark Wraps', 'hands'); J, e = b.J['LeftForeArm'], b.E['LeftForeArm']; d = (e - J).normalized(); L = (e - J).length; hh, ht = b.J['LeftHand'], b.E['LeftHand']; hl = (ht - hh).length; f = (1., .9)[b.k]
    V = Limb(b, ('LeftForeArm',), J, d, (1, 0, .3), ((.055, .0100), (.09, .0095), (.13, .0080), (L - .06, .0060), (L - .006, .0052))); W = dict(role='wrap', rim='', keep=True, ramp=WRAP, smooth=60, bind='skin'); n = 5; h0, h1 = .056 * f, L - .004; w = (h1 - h0) / n
    plate(it, V, -180, 180, h0 + .006, L + .010, cols=SP(12), rows=(.25, .5, .75), off=0., bevel='t', edges='tb', th=.004, lip=.02, name='wrap', **W)
    for i in range(n): q = lambda s, i=i: h0 + w * i + .013 * f * math.sin(rad(s * 360 + 70 * (i % 2) + 20 * i)) + .006; plate(it, V, -180, 180, q, lambda s, q=q: q(s) + w * 1.12, cols=SP(12), rows=(.5,), off=lambda s, t: .0025 + .0028 * t, bevel='b', edges='b', th=.004, lip=.01, name='wrap', **W)
    hb = tuple(q for q in set(b.dom) if q.startswith('LeftHand') and 'Thumb' not in q); m = hand_frame(b)[2]; M = Limb(b, hb, hh, ht - hh, m, [(k * hl, .0046 + .0040 * (k > .6)) for k in (.06, .2, .45, .70, .95)], second=(0, 1, 0), half=.012)
    plate(it, M, -180, 180, -.06 * hl, lambda s: hl * (.80 + .04 * math.cos(rad(s * 360))), cols=SP(14), rows=(.12, .25, .5, .75), off=lambda s, t: -.0055 * (1 - soft((t - .10) / .10)), bevel='b', edges='b', th=.0035, lip=.012, name='wrap', **W)
    plate(it, M, -180, 180, lambda s: hl * (.36 - .17 * math.sin(rad(s * 360))), lambda s: hl * (.62 - .17 * math.sin(rad(s * 360))), cols=SP(14), rows=(.5,), off=.003, relief=lambda s, t: .0012, bevel='tb', edges='tb', th=.004, lip=.01, name='wrap', **W); return it

def skirt(b):
    if b.k == 0: r = [(.08, .318, .282, .312, 2.25), (.24, .296, .256, .284, 2.3), (.40, .273, .232, .255, 2.4), (.56, .249, .211, .226, 2.6), (.70, .227, .192, .214, 2.65), (.80, .211, .180, .201, 2.8), (.88, .189, .158, .186, 2.5), (.95, .165, .131, .163, 2.2), (1.00, .150, .126, .130, 2.2), (1.05, .148, .127, .119, 2.2), (1.13, .154, .132, .132, 2.2)]
    else: r = [(.08, .312, .276, .304, 2.25), (.24, .291, .250, .276, 2.3), (.40, .270, .228, .248, 2.4), (.56, .248, .208, .221, 2.6), (.70, .221, .187, .206, 2.7), (.80, .209, .174, .194, 2.85), (.89, .186, .148, .178, 2.45), (.97, .160, .115, .152, 2.15), (1.03, .140, .110, .114, 2.15), (1.10, .129, .113, .094, 2.15), (1.18, .139, .124, .103, 2.15)]
    return Robe(r, Z(b, 1.03, 1.08), .10, f=(1., .97)[b.k], deep=0., pinch=0., hand=(.55, .75)[b.k])

def on_bell(C, w, z0, z1):
    """Weights for stacked skirt layers: each point takes those of the nearest places on the bare bell C, so layers that lie over each other move side by side."""
    from mathutils.kdtree import KDTree
    P = [C(a, mix(z0, z1, i / 70), 0.) for a in range(0, 360, 3) for i in range(71)]; T = KDTree(len(P)); [T.insert(p, i) for i, p in enumerate(P)]; T.balance(); W = {}
    def f(p):
        o = {}; q = [(i, 1 / (d + 2e-3) ** 2) for _, i, d in T.find_n(p, 5)]; s = sum(k for _, k in q)
        for i, k in q:
            if i not in W: W[i] = w(P[i])
            for n, x in W[i].items(): o[n] = o.get(n, 0) + x * k / s
        return {n: x for n, x in sorted(o.items(), key=lambda e: -e[1])[:4] if x > 1e-4}
    return f

def legs(b):
    """A black under-robe and seven thin tapering lengths, none of them alike. All are cut from one bell (C) and take the weights of the bell below them, about 8 mm apart."""
    it = new(b, 'Broken Skirts', 'legs'); C = skirt(b); f = C.f; belt, bb = Z(b, 1.096, 1.142), Z(b, 1.030, 1.078); top = Z(b, 1.040, 1.088); y = Z(b, 0., .018)
    hang = lambda s: robe_bind(b, bb - .03, b.J['LeftUpLeg'].z - .20, front=(0., Z(b, .14, .12)), back=(0., .20), low=(0., Z(b, .23, .19)), even=True, side=(.20, .16, s), knee_z=.06, knee_f=.48); bd = high_low(hang(.05), hang(.42), .38, .62); out = lambda o, g=.002: (lambda z: g + (o - g) * soft((top - .02 - z) / .15)); PW = on_bell(C, bd, .05, top + .03)
    LAY = []; lay = lambda P, e0, e1, o, g, ramp, name, **k: LAY.append(shard([(a, z + y * min(1., z * 2)) for a, z in P], e0, e1, top, o, g, ramp, name, **k))
    # black under-robe, its hem broken into uneven points
    U = [(-180, .200), (-150, .160), (-143, .225), (-104, .180), (-97, .235), (-58, .165), (-51, .225), (-14, .150), (-7, .205), (26, .240), (52, .170), (59, .230), (98, .185), (106, .240), (142, .165), (149, .215), (180, .200)]; lay(U, -180, 180, -.012, -.004, CLOTH, 'under_robe', all_round=True, ridge=.024)
    # the layers, from the inside out. Angles: 0 front, 90 left, 180 back, 270 right
    # seven tapering lengths fall from the left hip, some round the front and some round the back, and end lower and lower to a long point behind the right heel. No two are alike; between them the black robe shows
    def fall(e0, e1, P, o, ramp, ridge=.016):
        zt = min(z for _, z in P); lay(P, e0, e1, 0, 0, ramp, 'length', ridge=ridge, off=lambda z: .001 + o * soft((top - .02 - z) / .12) + .013 * clamp((zt + .30 - z) / .30) ** 1.5)          # each lifts off the one below toward its end
    fall(152, 248, [(182, .430), (207, .215), (215, .118), (221, .290), (228, .262), (250, .400)], .002, RED)
    fall(-78, 8, [(-112, .500), (-93, .345), (-86, .262), (-79, .400), (-46, .530)], .005, WINE)
    fall(116, 178, [(140, .590), (166, .400), (174, .318), (180, .470), (187, .440), (206, .560)], .009, WINE)
    fall(-34, 44, [(-72, .650), (-56, .490), (-49, .410), (-42, .560), (-10, .660)], .012, RED)
    fall(76, 136, [(94, .720), (118, .560), (126, .490), (132, .620), (156, .700)], .015, RED)
    fall(4, 76, [(-32, .770), (-18, .640), (-11, .560), (-4, .690), (3, .665), (28, .760)], .018, WINE)
    fall(34, 104, [(8, .860), (22, .745), (29, .690), (36, .800), (64, .860)], .022, RED)
    shell(it, C, bd, top, LAY, step=(9., .062), inner=out(-.016, -.007), inner_ramp=WINE, seg_=.075)
    # waist: thin silk wound round, no knot
    def hp(p): u = .5 * soft((p.z - bb - .02) / .10); return {'Hips': 1 - u, 'Spine': u}
    zc = (belt + bb) / 2; plate(it, C.H, -180, 180, belt, bb, cols=SP(20), rows=(.5,), off=.018, lip=.018, th=.006, rim='', both=False, bind=hp, bevel='tb', edges='tb', role='wrap', ramp=WINE, name='sash', smooth=56)
    for i, (am, ph, o, w) in enumerate(((.004, 30, .0215, .050), (.017, 205, .0245, .022))):
        q = lambda s, am=am, ph=ph: zc + am * math.sin(rad(360 * s + ph)); plate(it, C.H, -180, 180, lambda s, q=q, w=w: q(s) + w / 2, lambda s, q=q, w=w: q(s) - w / 2, cols=SP(20), rows=(.5,), off=o, relief=lambda s, t: .0015 * math.sin(math.pi * t), keep=True, lip=.008, th=.005, rim='', both=False, bind=hp, bevel='tb', edges='tb', role='wrap', ramp=RED, tone=(-.04, .03)[i], name='sash', smooth=60)
    # trousers: they follow the leg itself. Under the skirt they have its colors, so a raised thigh that presses against the cloth reads as cloth lying tight over the leg
    def half(s):          # one side of the trousers: the skirt is black on the left and dark red on the right
        def make(n, r):
            trousers(it, off=.004, low=-.002, ramp=r); p = it.parts[-1]; keep = [i for i, q in enumerate(p['f']) if sum(p['v'][k].x for k in q) * s > 0]; p['tone'] = [p['tone'][i] for i in keep]; p['f'] = [p['f'][i] for i in keep]
        return make
    for s, r in ((1, CLOTH), (-1, WINE)): tight(it, b, half(s), ((DEEP, 0., .24), (CLOTH, .24, .50), (r, .50, bb)), A.covers(b, 'legs'), slim=lambda z: .013 + .006 * math.exp(-((z - .77) / .08) ** 2))
    return it

def feet(b):
    it = new(b, 'Wrapped Boots', 'feet'); J, ank = b.J['LeftLeg'], b.J['LeftFoot']; dn = (ank - J).normalized(); L = (ank - J).length; KN = {'LeftLeg': 1}; F, N, hz, arch = shoe(it, b, SHOE, SOLE, Z(b, .175, .173), finish=True, nose=True, grow=.0085, clean=True); hs = lambda z: (J.z - z) / -dn.z
    G = Limb(b, ('LeftLeg',), J, dn, (0, -1, 0), [(q, .0036) for q in (L - .200, L - .150, L - .110, L - .075, L - .040)], (1, 0, 0), half=.022); plate(it, G, 270, 630, lambda s: hs(Z(b, .236, .232) + .006 * math.sin(math.tau * s)), hs(Z(b, .146, .144)), cols=SP(14), rows=(.2, .4, .6, .8), off=lambda s, t: .004 + .002 * (1 - t), rim='', bevel='tb', edges='tb', th=.007, lip=.04, name='shaft', bind=KN, role='wrap', ramp=SHOE, smooth=66)
    for i, (z_, am, ph) in enumerate(((.214, .010, 0), (.188, .012, 160), (.164, .009, 60))): plate(it, G, 270, 630, lambda s, z_=z_, am=am, ph=ph: hs(Z(b, z_ + .012, z_ + .010) + am * math.sin(rad(360 * s + ph))), lambda s, z_=z_, am=am, ph=ph: hs(Z(b, z_ - .010, z_ - .011) + am * math.sin(rad(360 * s + ph))), cols=SP(12), rows=(), off=.0075 + .0012 * i, rim='', bevel='tb', edges='tb', th=.004, lip=.006, name='wrap', bind=KN, role='wrap', ramp=WRAP, smooth=50)
    return it

def head(b):
    it = new(b, 'Hood', 'head'); HD = {'Head': 1}; f = (1.03, .98)[b.k]; pt = Z(b, 1.758, 1.700); cy = Z(b, .006, -.016); z = lambda m: pt - (1.736 - m) * (1.01, .985)[b.k]
    # slim, in hard facets, leaning back to a point
    r = [(z(1.456), Z(b, .100, .092), Z(b, .084, .070), .108, 2.05), (z(1.480), Z(b, .124, .116), Z(b, .102, .090), .134, 2.0), (z(1.505), Z(b, .138, .130), Z(b, .118, .110), Z(b, .152, .138), 2.0), (z(1.535), .140, .129, Z(b, .158, .149), 2.0), (z(1.57), .134, .134, Z(b, .156, .149), 1.95), (z(1.61), .120, .138, .151, 1.9), (z(1.645), .101, .137, .141, 1.85), (z(1.675), .080, .128, .126, 1.8), (z(1.702), .055, .108, .104, 1.75), (z(1.724), .028, .070, .070, 1.7), (pt, .0004, .0006, .0008, 2.)]
    r = [(h, w * f, a * f, c * f, q) for h, w, a, c, q in r]; S = Norm(Hull(r, lambda x, y, h: Vector((x, cy - y, h))), lambda p: Vector((0, cy, min(p.z - .001, z(1.60)))), dh=.004); ap = z(1.675); bo = z(1.456)
    op = curve((bo, 46), (z(1.480), 54), (z(1.505), 60), (z(1.55), 57), (z(1.60), 47), (z(1.64), 34), (z(1.660), 20), (ap, 0)); A0 = lambda h: op(h) if h < ap else 0.; hh = lambda t: mix(pt, bo, t); T = tuple((pt - z(q)) / (pt - bo) for q in (1.724, 1.702, 1.6751, 1.659, 1.64, 1.615, 1.59, 1.565, 1.54, 1.515, 1.490, 1.472))
    plate(it, S, 180, lambda t: A0(hh(t)), pt, bo, cols=(.10, .22, .35, .50, .64, .78, .90), rows=T, off=.004, relief=lambda s, t: .004 * math.exp(-((hh(t) - z(1.520) - .040 * s) / .018) ** 2) * (1 - soft((s - .55) / .35)), keep=True, rim='', edges='b', th=.007, lip=.012, bind=HD, center=True, role='wrap', ramp=WINE, smooth=26, name='hood')
    # one layer grows out of the hood behind and stands free only toward its point on the right
    P = [(112, z(1.600)), (150, z(1.560)), (192, z(1.500)), (222, z(1.418)), (233, z(1.500)), (252, z(1.545)), (276, z(1.610))]; h_ = Shard(P)
    plate(it, S, lambda t: mix(150, 112, t), lambda t: mix(214, 276, t), z(1.716), h_.hem, cols=SP(10), rows=SP(9), off=lambda s, t: .0066 + .024 * soft((t - .30) / .70) * soft((s - .10) / .5), both=False, bind=HD, name='split', smooth=30, th=.0025, lip=.008, inside=True, edges='blr', bevel='', rim='', role='wrap', ramp=RED, back=('wrap', dict(ramp=WINE)))
    beneath([p for p in it.parts if p['name'] == 'hood'], [p for p in it.parts if p['name'] == 'split'], gap=.0042, edge=.012, deep=.010)
    hs = [bo, z(1.472), z(1.482), z(1.505), z(1.53), z(1.56), z(1.595), z(1.625), z(1.648), z(1.664), z(1.6749)]; P = [S(A0(h), h, .003) for h in hs]; P[-1].x = 0; Q = P + [Vector((-p.x, p.y, p.z)) for p in P[-2::-1]]; cord(it, Q, .0040 * f, RED, HD, 'hood_rim', n=6, up=lambda p: p - Vector((0, cy, p.z)), tone=.0)
    m = len(Q); hl = curve((bo, 98), (z(1.505), 98), (z(1.55), 92), (z(1.60), 78), (z(1.64), 56), (z(1.663), 34), (ap, 0))
    def skin(a, h): o = Vector((0, Z(b, -.004, -.028), h)); d = Vector((math.sin(rad(a)), -math.cos(rad(a)), .0)); x = b.ray(o, d) or .08; return o + d * (min(x, .1) + .005)
    I = [skin(hl(h), min(h, z(1.655))) for h in hs]; I[-1].x = 0; I = I + [Vector((-p.x, p.y, p.z)) for p in I[-2::-1]]; rows = [Q, [p.lerp(i, .5) + (p - Vector((0, cy, p.z))).normalized() * .006 for p, i in zip(Q, I)], I]; ln = dict(ramp=INK, closed=False, name='lining', smooth=80)
    it.put([p for w in rows for p in w], [[k * m + i, k * m + i + 1, (k + 1) * m + i + 1, (k + 1) * m + i] for k in (0, 1) for i in range(m - 1)], 'wrap', HD, lambda p: Vector((0, cy - .5, p.z)) - p + Vector((-p.x * 2, 0, 0)), False, **ln)
    n = 13; B = [[S(mix(op(h), 360 - op(h), j / n), h, -.004) for j in range(n + 1)] for h in (z(1.500), z(1.53), z(1.57), z(1.62))]; it.put([p for w in B for p in w], [[k * (n + 1) + j, k * (n + 1) + j + 1, (k + 1) * (n + 1) + j + 1, (k + 1) * (n + 1) + j] for k in range(3) for j in range(n)], 'wrap', HD, lambda p: Vector((0, cy, p.z)) - p, False, **ln); close_crown(it, 'hood', S(0, pt), .012); return it

A.SETS['flaremoth'] = dict(torso=torso, hands=hands, legs=legs, feet=feet, head=head)
