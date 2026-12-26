"""Ash hound pelt (ranged) and Riverwarden linen (magic). One signature per set: an uneven fur mantle, and layered robes that wrap in one long S-curve.
Slot reference: pre-Evolution of Combat RuneScape splits magic robes into hat, robe top, robe bottom and boots (https://oldschool.runescape.wiki/w/Mystic_robe_top)."""
import sys, os, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from soft_sets2 import *

def pick(R, deg):   # point on a ring at any angle
    x = (deg / 5) % N72; i = int(x); return R[i].lerp(R[(i + 1) % N72], x - i)
def paint(o, f):    # painted light or shade by position
    me = o.data; tn = me.attributes.get('tone') or me.attributes.new('tone', 'FLOAT', 'POINT')
    for i, v in enumerate(me.vertices): tn.data[i].value = f(v.co)
    return o

class Ashhound(Goatleather):
    """One whole pelt, long over the left arm and short on the right, strapped over plain dark leather. Slim limbs with narrow straps."""
    m = 'ashhound'; fur = 'ashfur'; leather = 'houndleather'; shirt = trousers = 'nightwool'; glove = boot = 'darkhide'
    def helmet(s):
        R = s.head(); T_ = s.top; b_ = T_ - .052; F = lambda z, k, o=.006: R(z, k, o, 2.2, N72)
        shell('coif', s.dense([F(z, k) for z, k in ((b_, 1.02), (T_ - .034, 1.00), (T_ - .010, .90), (T_ + .008, .72), (T_ + .020, .46), (T_ + .025, .20), (T_ + .026, .01))], 3), s.leather, .006, sharp=80); dome('crown_button', Vector((0, s.cy, T_ + .023)), UP, XX, .013, .013, .007, 'darkhide', .003, 14, 4)
        shell('coif_side', [arc(R(z, k, .006, 2.2, N72), 132, 408, 2) for z, k in ((T_ - s.z(.196, .190), .98), (T_ - .120, 1.01), (b_ + .004, 1.02))], s.leather, .007, closed=False, sharp=80)
        shell('brow_strap', [F(b_ + e, 1.03, .012) for e in (-.010, .012)], 'darkhide', .004, sharp=60); P = pick(F(b_, 1.03, .018), 38); d = (P - Vector((0, s.cy, P.z))).normalized(); s.knot(P, d)
    def knot(s, P, d, l=.050):
        dome('knot', P - d * .004, d, UP, .015, .013, .013, 'darkhide', .004, 12, 4); u = UP.cross(d)
        for x, k in ((-.012, 1.), (.014, .75)): tube('knot_end', [P, P + d * .010 + u * x * .7 - UP * l * .4 * k, P + d * .006 + u * x * 1.4 - UP * l * k], .0056, 'darkhide', 6, False)
    def pelt(s):
        nk, ny = s.z(.072, .062), (.034 if s.f else .052); z0 = s.neck - .030; G = []
        for i in range(9):
            t = i / 8; R = []
            for j in range(N72):
                a = j * TAU / N72; c = .5 + .5 * math.cos(a); rx = nk * 1.25 + ((s.z(.255, .222) + s.z(.085, .075) * c) - nk * 1.25) * t ** .62; ry = nk * 1.2 + (s.z(.195, .176) - nk * 1.2) * t ** .75; D = s.z(.120, .110) + s.z(.135, .120) * c ** 1.3 + .045 * max(0, -math.sin(a))
                R.append(Vector((rx * math.cos(a), ny + (.02 - ny) * t - ry * math.sin(a), z0 - D * t - .02 * t * t * abs(math.sin(a)))))
            G.append(s.clear(R, .034, .16))
        return s.smooth(G, .030, 5)
    def torso(s):
        s.chest(); s.cloth(); s.neckcloth(); w0 = s.waist; s.under('vest', s.leather, .012, .10, w0 - .01, -.016)
        cx, O_ = s.band([w0 - .02 * i for i in range(8)], .026, 2.8, N72); low = [s.clear([cx + v * k + UP * z for v in O_], .022, .06) for z, k in ((w0 - .012, .93), (w0 - .060, 1.02), (w0 - .135, 1.09))]
        for a, b in ((12, 86), (94, 168)): shell('front_tail', [arc(q, a, b, 1) for q in low], s.leather, .006, closed=False, sharp=60)
        shell('back_tail', [arc(q, 188, 352, 2) for q in low], s.leather, .007, closed=False, sharp=60)
        shell('wide_belt', [[cx + v * k + UP * (w0 + z) for v in O_] for z, k in ((.020, s.z(1.05, .97)), (-.010, s.z(1.07, 1.01)), (-.036, s.z(1.08, 1.06)))], 'darkhide', .007, sharp=60); f = min((cx + v * 1.07).y for v in O_) - .008; slab('buckle', (0, f - .002, w0 - .011), XX, UP, 'M -2.3,2.0 L 2.3,2.0 L 2.3,-2.0 L -2.3,-2.0', 'iron', .006)
        zs = [w0 + .03 + (s.hi - w0 - .03) * k / 9 for k in range(10)]; B = [s.body_ring(z, .019, 2.6) for z in zs]
        def on(deg, z): x = max(0, min(8.999, (z - zs[0]) / (zs[1] - zs[0]))); i = int(x); return pick(B[i], deg).lerp(pick(B[i + 1], deg), x - i)
        zm, A = (w0 + s.hi) / 2 + .02, (s.hi - w0) / 2 - .06; loop = lambda e: [on(5 * j, zm + A * math.cos(math.radians(5 * j)) + e) for j in range(N72)]; shell('pelt_strap', [loop(e) for e in (-.017, .017)], 'darkhide', .006, sharp=60)
        P = on(122, zm + A * math.cos(math.radians(122))); d = (P - Vector((0, .03, P.z))).normalized(); s.knot(P + d * .010, d, .085)
        G = s.pelt(); shell('pelt', G[:7], s.m + '.dark', .010, sharp=80); rnd = random.Random(7); n = len(G) - 1
        def S(u, t): x = max(0, min(n - .001, t * n)); i = int(x); return pick(G[i], u).lerp(pick(G[i + 1], u), x - i)
        def Nn(u, t): e = (S(u + 4, t) - S(u - 4, t)); q = S(u, min(1, t + .06)) - S(u, max(0, t - .06)); N_ = e.cross(q).normalized(); p = S(u, t); return N_ if N_.dot(p - Vector((0, .03, p.z - .10))) > 0 else -N_
        def hide(name, t1, W, amp, lift, thick, seed):
            """One layer of hide. Its lower edge breaks into a few broad matted clumps of uneven width and length; the strands are painted."""
            K = 288; rows = 26; rn = random.Random(seed); tot = sum(w for w, _ in W); E_ = [0]; [E_.append(E_[-1] + w * 360 / tot) for w, _ in W]; sk = [rn.uniform(-.35, .35) for _ in W]; ph = [rn.uniform(0, 6) for _ in W]; info = []
            for j in range(K):
                u = 360 * j / K; i = next(i for i in range(len(W)) if u < E_[i + 1] + 1e-6); v = 2 * (u - E_[i]) / (E_[i + 1] - E_[i]) - 1; v = v + sk[i] * (1 - v * v); info.append((u, i, v, t1 + amp * W[i][1] * ((1 - abs(v)) ** 1.15 * .80 + .24 * abs((1.9 * v + ph[i]) % 1 * 2 - 1) * (1 - abs(v)) ** .4)))
            def SS(u, t): return S(u, t) if t <= 1 else S(u, 1.) + (S(u, 1.) - S(u, .92)) * (t - 1) / .08
            G_ = []; tone = {}
            for r in range(rows + 1):
                R = []
                for u, i, v, e in info:
                    q = r / rows; t = q * e; puff = max(0, min(1, (q - .15) / .5)); p = SS(u, t) + Nn(u, min(.93, max(.07, t))) * (lift + thick * puff * (1 - v * v) ** .55 * (1 - 1.15 * max(0, (q - .45) / .55) ** 1.4) + .0022 * puff * math.sin(7 * v + ph[i])); R.append(p)
                G_.append(R)
            o = shell(name, G_, s.fur, .010, sharp=80); from mathutils.kdtree import KDTree; kd = KDTree(K * (rows + 1)); [kd.insert(p, r * K + j) for r, R in enumerate(G_) for j, p in enumerate(R)]; kd.balance()
            def f(p):
                k = kd.find(p)[1]; q = k // K / rows; u, i, v, e = info[k % K]; st = .5 * math.sin(11 * v + ph[i] + 2.2 * q) + .5 * math.sin(23 * v + 2 * ph[i] - 3 * q); return -.27 - .26 * abs(v) ** 4 * min(1, 2 * q) + .20 * st * min(1, q * 2.5) + (.92 + .22 * st) * max(0, min(1, (q - .58 - .14 * st) / .42)) ** 1.25 * (1 - .6 * abs(v) ** 2)
            paint(o, f)
        hide('pelt_hide', .74, ((30, .7), (44, 1.15), (34, .5), (48, .95), (38, .45), (30, .7), (46, 1.05), (34, .5), (42, .85), (36, .6)), .50, .004, .042, 5)
        hide('pelt_ruff', .24, ((52, 1.), (38, .55), (60, .9), (44, .6), (56, 1.), (48, .6), (62, .8)), .34, .032, .024, 9)
        for side, sg in SIDES:
            shell('sleeve', [s.armring(side, k, o, 2.2, 32) for k, o in ((.05, .012), (.30, .016), (.60, .014), (.86, .013))], s.leather, .005, sharp=80)
            for k in (.62, .80): shell('arm_strap', [s.armring(side, k + e, .021, 2.2, 32) for e in (0, .075)], 'darkhide', .004, sharp=60)
    def gloves(s):
        for side, q in SIDES:
            s.gloveskin(side); shell('bracer', [s.fore(side, k, o, 2.2, 28) for k, o in ((.34, .016), (.66, .013), (.97, .011))], s.leather, .006, sharp=70)
            for k in (.44, .64, .84): shell('bracer_strap', [s.fore(side, k + e, .021 - .004 * k, 2.2, 28) for e in (0, .060)], 'darkhide', .004, sharp=60)
    def legs(s):
        s.legskin(); w0 = s.waist; shell('waistband', [s.hipring(w0 + .012, .013), s.hipring(w0 - .046, .014)], 'darkhide', .005, sharp=60)
        for side, sg in SIDES:
            shell('leg_leather', [s.leg(side, k, .013, 2.3, (4, 176), 30) for k in (.12, .32, .52, .72, .94)], s.leather, .006, closed=False, sharp=80)
            s.straps(side, (.40, .62), 'darkhide', .010)
            for k in (.40, .62): shell('leg_strap', [s.leg(side, k + e, .0165, 2.4, (2, 178), 32) for e in (0, .055)], 'darkhide', .004, closed=False, sharp=60)
    def boots(s):
        for side, q in SIDES:
            top = s.z(.335, .325); s.bootskin(side, top); cross, D, S_, d0, d1 = s.foot(side)
            shell('boot_shaft', [s.shinring(side, z, o, 2.2, (0, 355), 32) for z, o in ((top + .010, .018), (.24, .014), (.150, .013))], s.leather, .006, sharp=80)
            for z in (top - .030, top - .085, top - .140): shell('boot_strap', [s.shinring(side, z + e, .0235, 2.2, (0, 355), 32) for e in (.010, -.010)], 'darkhide', .004, sharp=60)
            e = [cross(d1 - .115, .009, .015), cross(d1 - .070, .009, .015), cross(d1 - .034, .009, .015)]; c = s.toe(e[2]); e += [[p.lerp(c, k) + D * d for p in e[2]] for k, d in ((.12, .026), (.45, .040), (.94, .045))]; shell('toe', e, s.leather, .006, closed=False, sharp=70)

class Riverwarden(Homespun):
    """Smooth long linen in two offset layers. The top layer wraps over the body and its edge runs in one S-curve from collar to hem. Woven reed sash."""
    m = 'riverwarden'; under_ = 'riverdeep'; shirt = trousers = 'riverdark'; glove = 'riverdark'; boot = 'reedhide'; flare = 1.35; drop = .085
    def patch(s, *a, **k): pass
    def helmet(s):   # close head wrap with one long tail, no peak
        R = s.head(); T_ = s.top; b_ = T_ - .056; s.clear([Vector((0, 0, 9.))], .001); F = lambda z, k, o=.006, dy=0.: R(z, k, o, 2.1, N72, dy=dy)
        shell('wrap_cap', [F(z, k, .008, dy) for z, k, dy in ((b_, 1.04, 0), (T_ - .026, 1.04, 0), (T_ - .002, .92, .004), (T_ + .016, .68, .010), (T_ + .025, .36, .016), (T_ + .027, .01, .018))], s.m, .006, sharp=80); dome('crown_fold', Vector((0, s.cy + .018, T_ + .024)), UP, XX, .015, .015, .007, s.m, .003, 14, 4)
        shell('wrap_side', [arc(R(z, k, .010, 2.1, N72), 134, 406, 2) for z, k in ((T_ - s.z(.215, .205), 1.02), (T_ - .150, 1.01), (T_ - .100, 1.03), (b_ + .004, 1.04))], s.under_, .006, closed=False, sharp=80)
        for e, k, a in ((-.006, 1.05, .010), (.018, 1.05, -.012)): tube('wrap_fold', [p + UP * a * math.cos(math.radians(5 * j)) for j, p in enumerate(F(b_ + e, k, .012))], .0125, s.m, 10)
        P = pick(F(b_, 1.05, .020), 20); d = (P - Vector((0, s.cy, P.z))).normalized(); dome('glass_drop', P + d * .004 + UP * .004, d, UP, .021, .014, .012, 'riverglass', .004, 16, 5)
        neck = s.z(1.521, 1.439); y0 = .034 if s.f else .052; Z = lambda t: b_ + (neck - .20 - b_) * t; C = []
        for i in range(14):   # tail falls behind the left ear and forward over the shoulder
            t = i / 13; p = Vector((P.x + .018 + (s.z(.135, .118) - P.x) * math.sin(t * math.pi * .5) ** 1.4 * .9, P.y + .035 - .150 * t ** 1.5 + .030 * math.sin(t * TAU), Z(t))); h = s.b.tree.find_nearest(p)
            if h[0] is not None and ((p - h[0]).dot(h[1]) < .040): p = h[0] + h[1] * .040
            C.append(p)
        for _ in range(4): C = [C[0]] + [(a + b * 2 + c) / 4 for a, b, c in zip(C, C[1:], C[2:])] + [C[-1]]
        R_ = []
        for i, p in enumerate(C):
            t = i / 13; dd = (C[min(13, i + 1)] - C[max(0, i - 1)]).normalized(); o = (p - Vector((0, y0, p.z))).normalized(); o = (o - dd * o.dot(dd)).normalized(); w_ = dd.cross(o); w = .020 + .034 * math.sin(math.pi * min(1, t * .92) ** 1.6) ; w *= 1 if t < .95 else .45; R_.append([p + w_ * w * math.cos(a) + o * .011 * math.sin(a) for a in [j * TAU / 14 for j in range(14)]])
        paint(loft('wrap_tail', R_, s.m, 80), lambda v: -.22 * max(0, min(1, (Z(.55) - v.z) / (Z(.55) - Z(1)))))
    def torso(s):
        s.chest(); s.cloth(); s.neckcloth(); w0 = s.waist; s.under('inner_top', s.under_, .013, .10, s.arm - .10, -.016); zs = [s.hi + .004, s.arm - .035, s.arm - .09, s.arm - .14]; U = s.loose(zs, (.016, .018, .020, .020))
        cx, O_ = s.band([w0 + .012 - .012 * i for i in range(4)], .024, 2.6, N72); at = lambda z, k: [cx + v * k + UP * z for v in O_]; z0 = zs[-1]
        low = [[p.lerp(q, e) + UP * (z0 + (w0 + .020 - z0) * k - p.lerp(q, e).z) for p, q in zip(U[-1], at(w0 + .020, 1.0))] for k, e in ((.35, .22), (.65, .50), (.88, .78), (1., 1.))]; G = s.dense(s.smooth(U + low + [at(w0 - .050, 1.02)], (.024, .024, .023, .022, .018, .014)), 3)
        shell('inner_robe', G, s.under_, .005, sharp=80); n = len(G); O2 = [[p + (p - Vector((0, .03, p.z))).normalized() * .009 for p in R] for R in G]
        edge = lambda t: 62 + 62 * (3 * t * t - 2 * t ** 3); gap = lambda t: 34 * max(0, 1 - t / .55) ** 1.2   # the edge starts at the left collar and ends at the right hip
        L = []
        for i, R in enumerate(O2): t = i / (n - 1); a, e = edge(t) + gap(t), 360 + edge(t); L.append([pick(R, a + (e - a) * j / 90) for j in range(91)])
        lz = s.hi - .050; k1 = next(i for i, R in enumerate(O2) if R[18].z < s.hi - .030); k0 = next(i for i, R in enumerate(O2) if R[18].z < lz); shell('wrap_robe', L[k1:], s.m, .006, closed=False, sharp=80); out = lambda p, o: p + (p - Vector((0, .03, p.z))).normalized() * o
        tube('wrap_edge', [out(q[-1], .004) for q in L[k0:]], .0085, s.m, 8, False); tube('ripple', [out(pick(R, edge(i / (n - 1)) - 9), .006) for i, R in enumerate(O2[:-3]) if i >= k0], .0042, 'riverlight', 6, False); tube('wrap_edge_r', [out(q[0], .003) for q in L[k0:n * 6 // 10]], .0085, s.m, 8, False)
        for i, (z, ph) in enumerate(((.026, 0), (.010, 1), (-.006, 0), (-.022, 1))):   # woven reed sash: strands pass over and under
            R = at(w0 + z, 1.08); tube('reed_strand', [out(p, .0065 * math.cos(math.pi * (j / 3 + ph))) for j, p in enumerate(R)], .0088, 'reedsash', 8)
        for j in range(0, N72, 6): R = [at(w0 + z, 1.08)[j] for z in (.034, .010, -.030)]; tube('reed_cross', [out(p, .0085 if j % 12 else .0070) for p in R], .0056, 'reedpale', 6, False)
        P = pick(at(w0 + .002, 1.08), 124); d = (P - Vector((0, .03, P.z))).normalized(); dome('sash_knot', P + d * .004, d, UP, .030, .024, .020, 'reedsash', .005, 18, 5); u = UP.cross(d)
        for x, l in ((-.020, .250), (.018, .190)): C = [P + d * .012, P + d * .034 + u * x - UP * l * .35, P + d * .040 + u * x * 1.5 - UP * l * .7, P + d * .046 + u * x * 1.7 - UP * l]; loft('sash_end', [[c + u * w * math.cos(a) + d * .0065 * math.sin(a) for a in [q * TAU / 10 for q in range(10)]] for c, w in zip(C, (.012, .018, .020, .022))], 'reedsash', 60)
        ny, nk = (.034 if s.f else .052), s.z(.072, .062); ring = lambda z, rx, ry, y, dip: [Vector((rx * math.cos(a), y - ry * math.sin(a), z - dip * max(0, math.sin(a)) ** 2)) for a in [j * TAU / N72 for j in range(N72)]]
        C = [ring(s.neck + .004, nk * 1.18, nk * 1.16, ny, .022), ring(s.neck - .026, nk * 1.34, nk * 1.32, ny, .026), s.clear(ring(s.neck - .055, nk * 1.85, nk * 1.6, ny, .040), .034, .06), s.clear(ring(s.hi + .014, s.z(.178, .152), s.z(.128, .114), .03, .036), .050, .10), s.clear(ring(s.hi - .022, s.z(.215, .184), s.z(.150, .134), .025, .042), .054, .10)]
        C = s.lay(s.dense(s.smooth(C, (.018, .020, .034, .046, .050), 2), 3), [p for R in O2[k1:] for p in R] + [p for side in ('Left', 'Right') for k in (.05, .10, .15, .20, .25, .30) for p in s.armring(side, k, .020, 2.2, 32)], .012, 4)
        shell('shawl', C, s.under_, .006, sharp=80); tube('shawl_edge', C[-1], .0075, s.under_, 8)
        for side, sg in SIDES:
            paint(shell('sleeve', [s.armring(side, k, o, 2.2, 32) for k, o in ((.05, .017), (.25, .020), (.50, .022), (.72, .028), (.90, .037))], s.m, .006, sharp=80), lambda v, z=s.b.B[side + 'Arm'][1].z: -.25 * max(0, min(1, 1 - (v.z - z) / .12))); tube('sleeve_ripple', s.armring(side, .80, .036, 2.2, 32), .0040, 'riverlight', 6)
    def dense(s, G, k=3): return Goatleather.dense(s, G, k)
    def gloves(s):
        for side, q in SIDES: s.gloveskin(side); shell('cuff', [s.fore(side, k, o, 2.2, 28) for k, o in ((.44, .013), (.70, .014), (.98, .021))], s.under_, .005, sharp=80); tube('reed_band', s.fore(side, .50, .019, 2.2, 28), .0075, 'reedsash', 8)
    def legs(s):
        Homespun.legs(s); A = s.panels; n = len(A) - 1
        for o in bpy.data.objects:
            if o.name.startswith(('front_panel', 'back_panel', 'front_hem', 'back_hem')): s.recolor(o, s.under_)
        col = lambda d, x: pick(A[min(n - 1, int(x))], d).lerp(pick(A[min(n, int(x) + 1)], d), x - min(n - 1, int(x))); push = lambda p, o: p + Vector((p.x, p.y - .02, 0)).normalized() * o
        cut = lambda d: n * (.70 + .17 * math.sin(math.radians(d * 1.0 - 20)) * (1 if d < 180 else -1) * math.cos(math.radians((d % 180) - 40)) + .035 * math.sin(math.radians(3 * d)))   # one long wave, not a scalloped hem
        for name, a, e in (('over_front', 14, 166), ('over_back', 194, 346)):
            D = [a + (e - a) * j / 60 for j in range(61)]; G = [[push(col(d, cut(d) * i / 12), .013) for d in D] for i in range(13)]; paint(shell(name, G, s.m, .006, closed=False, sharp=80), lambda v, G=G: -.34 * max(0, min(1, (G[-1][30].z + .11 - v.z) / .13)))
            tube('wave_hem', G[-1][1:-1], .0070, s.m, 8, False); tube('ripple', [push(col(d, cut(d) * .86), .0185) for d in D[1:-1]], .0042, 'riverlight', 6, False)
    def recolor(s, o, m):
        import kit; o.data.materials.clear(); o.data.materials.append(kit.paint(m))
    def boots(s):
        for side, q in SIDES:
            top = s.z(.260, .250); s.bootskin(side, top); cross, D, S_, d0, d1 = s.foot(side)
            for z in (top, top - .026): tube('reed_band', s.shinring(side, z, .018, 2.2, (0, 351), 32), .0088, 'reedsash', 8)
            e = [cross(d1 - .115, .009, .015), cross(d1 - .070, .009, .015), cross(d1 - .034, .009, .015)]; c = s.toe(e[2]); e += [[p.lerp(c, k) + D * d for p in e[2]] for k, d in ((.12, .026), (.45, .040), (.94, .045))]; shell('toe', e, s.under_, .005, closed=False, sharp=70)

SETS.update(ashhound=Ashhound, riverwarden=Riverwarden)
if __name__ == '__main__': run()
