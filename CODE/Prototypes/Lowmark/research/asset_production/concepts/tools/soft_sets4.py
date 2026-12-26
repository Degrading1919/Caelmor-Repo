"""Stillwater serpent (ranged) and Echohewn mantle (magic). One signature per set: a diagonal wrap of large graded scales, and a tall open collar with split tails.
Slot references are the same as in soft_sets.py and soft_sets3.py."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from soft_sets3 import *

def scale(P, D, N_, l, w, m, lift=.010, tone=0.):
    """One rounded teardrop scale, lying on the surface with its free end slightly raised."""
    W_ = N_.cross(D).normalized(); Q_ = [P - D * l * .15 - N_ * .004, P + D * l * .25 + N_ * lift * .9, P + D * l * .65 + N_ * lift * 1.5, P + D * l + N_ * lift * 1.2]
    o = fin3('scale', Q_, W_, lambda t: w * (.62 + .38 * min(1, t / .5) if t < .55 else max(.05, 1 - ((t - .55) / .45) ** 2.4) ** .5), lambda t: .0060 * (1 - .40 * t), m, 18, .72); a = Q_[0]; paint(o, lambda v: tone - .22 + .46 * max(0, min(1, (v - a).dot(D) / l))); return o

class Serpent(Ashhound):
    """Close-fitting leather with one broad band of scales that wraps from the left shoulder to the right hip, big at the shoulder and smaller at the hip."""
    m = 'serpent'; leather = 'serpentdark'; shirt = trousers = 'nightwool'; glove = boot = 'fenhide'
    def helmet(s):
        R = s.head(); T_ = s.top; b_ = T_ - .056; dip = lambda P, a: [p - UP * a * max(0, math.sin(math.radians(5 * j))) ** 14 for j, p in enumerate(P)]; F = lambda z, k, o=.006: R(z, k, o, 2.1, N72)   # one smooth point at the brow
        L = [dip(F(b_, 1.02), .020), dip(F(T_ - .034, 1.00), .006)] + [F(z, k) for z, k in ((T_ - .010, .90), (T_ + .008, .72), (T_ + .020, .46), (T_ + .025, .20), (T_ + .026, .01))]; shell('cap', s.dense(L, 3), s.m, .006, sharp=80); dome('crown_button', Vector((0, s.cy, T_ + .023)), UP, XX, .015, .015, .008, 'fenhide', .003, 14, 4)
        G = [arc(R(z, k, .006, 2.1, N72), a, 540 - a, 2) for z, k, a in ((T_ - s.z(.205, .196), .98, 150), (T_ - .150, 1.0, 135), (T_ - .100, 1.02, 125), (b_ + .004, 1.02, 122))]; n = min(map(len, G)); G = [[q[round(i * (len(q) - 1) / (n - 1))] for i in range(n)] for q in G]; shell('cap_side', G, s.leather, .007, closed=False, sharp=80)
        tube('reed_band', [p + UP * .002 for p in dip(F(b_, 1.03, .010), .020)], .0085, 'reedsash', 8)
    def torso(s):
        s.chest(); s.cloth(); s.neckcloth(); w0 = s.waist; s.under('vest', s.leather, .012, .10, w0 - .01, -.016); C0 = Vector((0, .03, 0))
        zs = [w0 - .16 + (s.hi - w0 + .16) * k / 13 for k in range(14)]; B = [s.body_ring(z, .020, 2.5) for z in zs]; B = s.smooth(B, .018, 3)
        def on(deg, z): x = max(0, min(12.999, (z - zs[0]) / (zs[1] - zs[0]))); i = int(x); return pick(B[i], deg).lerp(pick(B[i + 1], deg), x - i)
        nrm = lambda p: Vector((p.x, p.y - .03, 0)).normalized()
        cx, O_ = s.band([w0 - .02 * i for i in range(8)], .026, 2.8, N72); low = [s.clear([cx + v * k + UP * z for v in O_], .022, .06) for z, k in ((w0 - .012, .93), (w0 - .060, 1.02), (w0 - .125, 1.09))]; low[-1] = [p - UP * .045 * (.5 + .5 * math.cos(math.radians(5 * j - 150))) ** 2 for j, p in enumerate(low[-1])]; shell('curved_hem', low, s.leather, .007, sharp=80); tube('hem_edge', low[-1], .0065, 'serpentbelly', 8)
        zm, A = (w0 + s.hi) / 2 + .012, (s.hi - w0) / 2 - .110; mid = lambda d: zm + A * math.cos(math.radians(d - 12)); half = lambda d: s.z(.088, .076) * (1 + .30 * math.cos(math.radians(d - 12)))   # wide at the left shoulder, narrow at the right hip
        rows = 4; band = [[on(5 * j, mid(5 * j) + half(5 * j) * e) + nrm(on(5 * j, zm)) * .003 for j in range(N72)] for e in (-1.02, -.5, 0, .5, 1.02)]; shell('wrap_base', band, s.m + '.dark', .006, sharp=80)
        for e in (-1.04, 1.04): tube('wrap_rim', [on(5 * j, mid(5 * j) + half(5 * j) * e) + nrm(on(5 * j, zm)) * .010 for j in range(N72)], .0075, 'serpentbelly', 8)
        for r in range(rows):
            d = 0.; e = -.80 + 1.60 * r / (rows - 1); cnt = 0; D_ = []
            while d < 360 - 4: k = .5 + .5 * math.cos(math.radians(d - 12)); st = 13.5 + 5.5 * k; D_.append((d, k)); d += st
            f = 360 / d
            for d, k in D_:
                if abs((d * f - 12 + 180) % 360 - 180) < 26: continue   # hidden under the arm and the shoulder fan
                d = d * f + (r % 2) * 8; p = on(d, mid(d) + half(d) * e); q = on(d - 6, mid(d - 6) + half(d - 6) * e); t = (q - p).normalized(); N_ = nrm(p); t = (t - N_ * t.dot(N_)).normalized(); dn = (N_.cross(t)); dn = dn if dn.z < 0 else -dn; D = (t * .25 + dn).normalized()
                sz = .046 + .020 * k; scale(p + N_ * (.007 + .0022 * (r / rows)), D, N_, sz * 1.40, sz * .80, s.m, .0050, .05 * (r % 2))
        shell('wide_belt', [[cx + v * k + UP * (w0 + z) for v in O_] for z, k in ((.018, s.z(1.07, .98)), (-.010, s.z(1.09, 1.02)), (-.032, s.z(1.10, 1.06)))], 'fenhide', .007, sharp=60); f = min((cx + v * 1.09).y for v in O_) - .008; slab('buckle', (0, f, w0 - .008), XX, UP, 'M -2.3,2.0 L 2.3,2.0 L 2.3,-2.0 L -2.3,-2.0', 'iron', .006)
        h, t_, Ax, out = s.shoulder('Left', 1); k = s.z(1., .88)   # scale fan over the left shoulder only
        S_ = [s.armring('Left', e, .020, 2.2, N72) for e in (.02, .12, .24, .36, .50)]
        dome('shoulder_base', h + out * .004 + UP * .004, (out * .72 + UP * .70).normalized(), FR, .086 * k, .096 * k, .060 * k, s.m + '.dark', .008, 24, 6); N0 = (out * .72 + UP * .70).normalized(); O = h + out * .010 + UP * .006; dn = (-UP - N0 * (-UP).dot(N0)).normalized(); sd = N0.cross(dn)
        for ring, (el, n, l, w) in enumerate(((.18, 9, .078, .044), (.55, 7, .080, .046), (.98, 5, .078, .044))):
            for i in range(n):
                a = math.radians(-105 + 210 * i / (n - 1)); u = dn * math.cos(a) + sd * math.sin(a); p = O + (u * math.cos(el) * .096 + N0 * math.sin(el) * .066) * k; N_ = (u * math.cos(el) + N0 * math.sin(el) * 1.3).normalized(); D = (u * math.sin(el) * 1.0 - N0 * math.cos(el) * .8 + dn * .45); D = (D - N_ * D.dot(N_)).normalized(); scale(p, D, N_, l * k, w * k, s.m, .007, .04 * ring)
        scale(O + N0 * .064 * k - dn * .02, dn, N0, .085 * k, .048 * k, s.m, .007, .10)
        for side, sg in SIDES: shell('sleeve', [s.armring(side, q, o, 2.2, 32) for q, o in ((.05, .012), (.30, .016), (.60, .014), (.86, .013))], s.leather, .005, sharp=80); tube('sleeve_edge', s.armring(side, .86, .019, 2.2, 32), .0065, 'serpentbelly', 8)
    def gloves(s):
        for side, q in SIDES:
            s.gloveskin(side); shell('bracer', [[p + UP * .014 * math.sin(j * TAU / 28 + .8) for j, p in enumerate(s.fore(side, k, o, 2.2, 28))] for k, o in ((.36, .018), (.66, .014), (.95, .012))], s.m, .006, sharp=70); tube('bracer_edge', [p + UP * .014 * math.sin(j * TAU / 28 + .8) for j, p in enumerate(s.fore(side, .36, .020, 2.2, 28))], .0065, 'serpentbelly', 8)
    def legs(s):
        s.legskin(); w0 = s.waist; shell('waistband', [s.hipring(w0 + .012, .013), s.hipring(w0 - .046, .014)], 'fenhide', .005, sharp=60)
        for side, sg in SIDES:   # one smooth panel per leg with a curved, diagonal hem
            ks = (.10, .28, .46, .64, .80, .93); L = [s.leg(side, k, .013, 2.3, (4, 176), 30) for k in ks]; G = []
            for i in range(len(ks)): f = i / (len(ks) - 1); G.append([L[i][j].lerp(L[max(0, i - 1)][j], .85 * f * (j / 29 if sg > 0 else 1 - j / 29)) for j in range(30)])
            shell('leg_panel', s.dense(G, 2), s.m, .006, closed=False, sharp=80); tube('leg_edge', G[-1], .0065, 'serpentbelly', 8, False); s.straps(side, (.34, .58), 'fenhide', .010)
    def boots(s):
        for side, q in SIDES:
            top = s.z(.335, .325); s.bootskin(side, top); cross, D, S_, d0, d1 = s.foot(side); c_ = lambda P: [p + UP * .020 * math.sin(math.radians(360 * j / 32 + 0)) for j, p in enumerate(P)]
            T = c_(s.shinring(side, top, .018, 2.2, (0, 351), 32)); shell('boot_shaft', [T, s.shinring(side, .24, .014, 2.2, (0, 351), 32), s.shinring(side, .150, .013, 2.2, (0, 351), 32)], s.leather, .006, sharp=80); tube('boot_edge', T, .0070, 'serpentbelly', 8)
            e = [cross(d1 - .115, .009, .015), cross(d1 - .070, .009, .015), cross(d1 - .034, .009, .015)]; c = s.toe(e[2]); e += [[p.lerp(c, k) + D * d for p in e[2]] for k, d in ((.12, .026), (.45, .040), (.94, .045))]; shell('toe', e, s.m, .006, closed=False, sharp=70)

class Echohewn(Riverwarden):
    """A stiff violet mantle over a cream robe: a tall collar that stands open round the head, and long split tails that taper to points."""
    m = 'echohewn'; under_ = 'creamwool'; shirt = trousers = glove = 'echodark'; boot = 'echodark'; flare = 1.2; drop = .055
    def helmet(s):   # low cap with three flutes, small enough to sit inside the collar
        R = s.head(); T_ = s.top; b_ = T_ - .060; F = lambda z, k, o=.006: R(z, k, o, 2.1, N72)
        shell('cap', s.dense([F(z, k) for z, k in ((b_, 1.02), (T_ - .034, 1.00), (T_ - .010, .90), (T_ + .008, .72), (T_ + .020, .46), (T_ + .025, .20), (T_ + .026, .01))], 3), s.m, .006, sharp=80); shell('cap_band', [F(b_ + e, 1.03, .011) for e in (-.012, .014)], 'horn', .005, sharp=60); dome('crown_button', Vector((0, s.cy, T_ + .023)), UP, XX, .014, .014, .008, 'horn', .003, 14, 4)
        for a in (72, 90, 108): tube('flute', [pick(F(z, k, .010), a) for z, k in ((b_ + .018, 1.02), (T_ - .034, 1.00), (T_ - .010, .90), (T_ + .008, .72), (T_ + .018, .50))], .0055, s.m + '.light', 6, False)
        shell('nape', [arc(R(z, k, .006, 2.1, N72), a, 540 - a, 2) for z, k, a in ((T_ - .150, 1.0, 175), (T_ - .105, 1.02, 175), (b_ + .004, 1.02, 175))], s.m, .006, closed=False, sharp=80)
    def torso(s):
        had = set(bpy.data.objects)
        s.chest(); s.cloth(); s.neckcloth(); w0 = s.waist; s.under('inner_top', s.under_, .013, .10, s.arm - .10, -.016); zs = [s.hi + .004, s.arm - .035, s.arm - .09, s.arm - .14]; U = s.loose(zs, (.016, .018, .020, .020)); cx, O_ = s.band([w0 + .012 - .012 * i for i in range(4)], .024, 2.6, N72); at = lambda z, k: [cx + v * k + UP * z for v in O_]; z0 = zs[-1]
        low = [[p.lerp(q, e) + UP * (z0 + (w0 + .020 - z0) * k - p.lerp(q, e).z) for p, q in zip(U[-1], at(w0 + .020, 1.0))] for k, e in ((.35, .22), (.65, .50), (.88, .78), (1., 1.))]; G = s.dense(s.smooth(U + low + [at(w0 - .050, 1.02)], (.024, .024, .023, .022, .018, .014)), 3); shell('robe', G, s.under_, .005, sharp=80); n = len(G)
        out = lambda p, o: p + (p - Vector((0, .03, p.z))).normalized() * o; O2 = [[out(p, .010) for p in R] for R in G]
        for a0, a1, b0, b1 in ((-8, 60, 8, 74), (120, 188, 106, 172)): L = [[pick(R, (a0 + (b0 - a0) * i / (n - 1)) + ((a1 + (b1 - a1) * i / (n - 1)) - (a0 + (b0 - a0) * i / (n - 1))) * j / 24) for j in range(25)] for i, R in enumerate(O2)]; shell('coat_front', L, s.m, .009, closed=False, sharp=60)
        shell('coat_back', [arc(R, 196, 344, 2) for R in O2], s.m, .009, closed=False, sharp=60)
        shell('sash', [[out(p, .010) for p in at(w0 + z, 1.08)] for z in (.028, -.028)], s.m + '.dark', .007, sharp=60)
        for a in (84, 96): P = [out(pick(at(w0 + z, 1.08), a), .020) for z in (.024, .008, -.008, -.024)]; tube('horn_stay', P, .0085, 'horn', 8, False)
        nk, ny = s.z(.072, .062), (.034 if s.f else .052); lift = s.z(.150, .140)   # collar: a wide open V at the front, tallest behind the ears
        def ring(t):
            R = []
            for j in range(57):
                a = math.radians(118 + 304 * j / 56); b = max(0, -math.sin(a)); h = lift * (.42 + .58 * min(1, b * 1.35 + .10)) * t; k = 1.55 + .62 * t ** 1.1; R.append(Vector((nk * k * 1.06 * math.cos(a), ny - nk * k * 1.06 * math.sin(a), s.neck - .046 + h - .020 * max(0, math.sin(a)))))
            return R
        C = [ring(i / 5) for i in range(6)]; shell('tall_collar', C, s.m, .010, closed=False, sharp=60); tube('collar_edge', [q[0] for q in C] + C[-1][1:-1] + [q[-1] for q in C][::-1], .0065, s.m + '.light', 6, False)
        for j in (10, 19, 37, 46): tube('collar_stay', [q[j] + (q[j] - Vector((0, ny, q[j].z))).normalized() * .0085 for q in C], .0062, 'horn', 8, False)
        M = [[Vector((rx * math.cos(a), y - ry * math.sin(a), z)) for a in [j * TAU / N72 for j in range(N72)]] for z, rx, ry, y in ((s.neck - .040, nk * 1.5, nk * 1.5, ny), (s.neck - .062, nk * 2.0, nk * 1.75, ny), (s.hi + .012, s.z(.190, .164), s.z(.135, .120), .03), (s.hi - .020, s.z(.250, .216), s.z(.155, .138), .025))]
        M = [M[0]] + [s.clear(R, o, .10) for R, o in zip(M[1:], (.030, .046, .052))]; M = s.dense(s.smooth(M, (.018, .028, .044, .050), 2), 3); M = [[p - UP * .070 * (i / (len(M) - 1)) ** 1.5 * abs(math.cos(math.radians(5 * j))) ** 3 for j, p in enumerate(R)] for i, R in enumerate(M)]   # each shoulder ends in one crisp point
        for side, sg in SIDES: shell('sleeve', [s.armring(side, k, o, 2.2, 32) for k, o in ((.05, .015), (.25, .018), (.50, .019), (.90, .022))], s.under_, .006, sharp=80); tube('sleeve_edge', s.armring(side, .90, .024, 2.2, 32), .0070, s.m, 8)
        M = s.lay(M, [p for R in O2 for p in R] + [p for side in ('Left', 'Right') for k in [.04 * q for q in range(1, 13)] for p in s.armring(side, k, .020, 2.2, 32)], .016, 1); M = [s.clear(R, min(.042, .028 + .004 * i), .12) for i, R in enumerate(M)]; M = s.rest(M, [o for o in bpy.data.objects if o not in had and o.name.split('.')[0] in ('inner_top', 'robe', 'coat_front', 'coat_back', 'sleeve')], .016); shell('stiff_mantle', [arc(R, 104, 436, 1) for R in M], s.m, .010, closed=False, sharp=60); tube('mantle_edge', arc(M[-1], 104, 436, 1), .0065, s.m + '.light', 6, False)
    def gloves(s):
        for side, q in SIDES: s.gloveskin(side); shell('cuff', [[p + UP * (.026 * max(0, math.cos(j * TAU / 28 - (0 if q > 0 else math.pi))) ** 4 if i == 0 else 0) for j, p in enumerate(s.fore(side, k, o, 2.2, 28))] for i, (k, o) in enumerate(((.42, .020), (.68, .015), (.97, .013)))], s.m, .007, sharp=60); tube('horn_band', s.fore(side, .90, .018, 2.2, 28), .0060, 'horn', 8)
    def legs(s):
        Homespun.legs(s); A = s.panels; n = len(A) - 1; [s.recolor(o, s.under_) for o in bpy.data.objects if o.name.startswith(('front_panel', 'back_panel', 'front_hem', 'back_hem'))]
        push = lambda p, o: p + Vector((p.x, p.y - .02, 0)).normalized() * o; col = lambda d, x: pick(A[min(n - 1, int(x))], d).lerp(pick(A[min(n, int(x) + 1)], d), x - min(n - 1, int(x)))
        for a, e, tip, ln in ((16, 74, 40, .90), (106, 164, 140, .90), (194, 262, 232, 1.), (278, 346, 308, 1.)):   # four long tails, each narrowing to one off-center point
            G = []
            for i in range(17): t = i / 16; f = max(0, (t - .30) / .70) ** 1.25; l, r = a + (tip - a) * f * .97, e + (tip - e) * f * .97; G.append([push(col(l + (r - l) * j / 20, n * ln * t), .014) for j in range(21)])
            paint(shell('split_tail', G, s.m, .008, closed=False, sharp=60), lambda v, z1=G[-1][0].z, z0=G[0][0].z: .10 - .26 * (z0 - v.z) / (z0 - z1)); tube('tail_edge', [q[0] for q in G] + [q[-1] for q in G][::-1], .0060, s.m + '.light', 6, False)
            for w in (.36, .64): tube('slot', [push(col(a + (e - a) * w, n * x), .0225) for x in (.10, .15, .20, .25)], .0058, 'echodark', 6, False)   # one pair of slots per tail
    def boots(s):
        for side, q in SIDES:
            top = s.z(.260, .250); s.bootskin(side, top); cross, D, S_, d0, d1 = s.foot(side); tube('horn_band', s.shinring(side, top, .016, 2.2, (0, 351), 32), .0075, 'horn', 8)
            e = [cross(d1 - .115, .009, .015), cross(d1 - .070, .009, .015), cross(d1 - .034, .009, .015)]; c = s.toe(e[2]); e += [[p.lerp(c, k) + D * d for p in e[2]] for k, d in ((.12, .026), (.45, .040), (.94, .045))]; shell('toe', e, s.m, .005, closed=False, sharp=70)

SETS.update(serpent=Serpent, echohewn=Echohewn)
if __name__ == '__main__': run()
