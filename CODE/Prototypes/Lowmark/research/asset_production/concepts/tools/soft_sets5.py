"""Fell stag (ranged) and Memorywarden wrap (magic). One signature per set: a long coat split into pointed tails, and a stepped mound of heavy wraps.
Slot references are the same as in soft_sets.py and soft_sets3.py."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from soft_sets4 import *
FROM = Vector((0, .03, 0))
def outw(p, o): return p + Vector((p.x, p.y - .03, 0)).normalized() * o

def drape(s, top, lo, off, flare=.10, fold=0., it=5, n=13):
    """Rings of cloth that hang straight from the widest point of the hips."""
    b = s.b; ids = b.group('Hips', 'Spine', 'LeftUpLeg', 'RightUpLeg', 'LeftLeg', 'RightLeg'); out = []
    for z in [top + (lo - top) * k / (n - 1) for k in range(n)]:
        R = s.clear(boxy(b.section(Vector((0, .02, z)), Vector((0, .02, z + 1)), 0, ids, .02), off, 2.5, N72), off + .006, .06)
        if out: R = [Vector((p.x if abs(p.x) > abs(q.x) else q.x, p.y if abs(p.y - .02) > abs(q.y - .02) else q.y, z)) for p, q in zip(R, out[-1])]
        out.append(R)
    out = s.smooth(out, off, it)
    for i, R in enumerate(out): t = (i / (n - 1)) ** 1.2; out[i] = [Vector((p.x * (1 + flare * t), .02 + (p.y - .02) * (1 + 1.4 * flare * t), p.z)) + Vector((p.x, p.y - .02, 0)).normalized() * fold * t * abs(math.cos(math.radians(5 * j - 90) * 3.375)) ** .8 for j, p in enumerate(R)]
    return out
def on_rings(A): n = len(A) - 1; return lambda d, x: pick(A[min(n - 1, int(x * n))], d).lerp(pick(A[min(n, int(x * n) + 1)], d), x * n - min(n - 1, int(x * n)))

class Fellstag(Ashhound):
    """A fitted russet coat in narrow vertical panels, two swept points on each shoulder, and two long tails behind."""
    m = 'fellstag'; leather = 'fellstag'; shirt = trousers = 'nightwool'; glove = boot = 'darkhide'
    def swirl(s, at, r, turns=1.6, m='staglight', w=.0050):
        """One pale swirl. at(x, y) returns a point on the surface."""
        tube('swirl', [at(r * (1 - t * .86) * math.cos(TAU * turns * t + 1.9), r * (1 - t * .86) * math.sin(TAU * turns * t + 1.9)) for t in [i / 30 for i in range(31)]] , w, m, 6, False)
    def helmet(s):
        R = s.head(); T_ = s.top; b_ = T_ - .054; F = lambda z, k, o=.006: R(z, k, o, 2.1, N72)
        shell('cap', s.dense([F(z, k) for z, k in ((b_, 1.02), (T_ - .034, 1.00), (T_ - .010, .90), (T_ + .008, .72), (T_ + .020, .46), (T_ + .025, .20), (T_ + .026, .01))], 3), s.m, .006, sharp=80); dome('crown_button', Vector((0, s.cy, T_ + .023)), UP, XX, .014, .014, .008, 'horn', .003, 14, 4)
        zs = [(b_ + .004, 122), (T_ - .110, 128), (T_ - .165, 138), (T_ - s.z(.215, .205), 150)]; G = [arc(R(z, 1.02, .007, 2.1, N72), a, 540 - a, 2) for z, a in zs]; n = min(map(len, G)); G = [[q[round(i * (len(q) - 1) / (n - 1))] for i in range(n)] for q in G]; G[-1] = [p - UP * .060 * max(0, 1 - abs(i / (n - 1) - .5) * 5) for i, p in enumerate(G[-1])]; shell('cap_side', G, s.m, .007, closed=False, sharp=80)   # one point at the nape
        shell('brow_band', [F(b_ + e, 1.03, .011) for e in (-.012, .012)], 'creamwool', .005, sharp=60)
    def torso(s):
        s.chest(); s.cloth(); s.neckcloth(); w0 = s.waist; s.under('coat_top', s.m, .015, .10, s.arm - .10, -.016); zs = [s.hi + .004, s.arm - .035, s.arm - .09, s.arm - .14]; U = s.loose(zs, (.016, .018, .020, .020))
        cx, O_ = s.band([w0 - .02 * i for i in range(8)], .034, 2.6, N72); at = lambda z, k: [cx + v * k + UP * z for v in O_]; mid = [[p.lerp(q, e) + UP * (zs[-1] + (w0 + .030 - zs[-1]) * k - p.lerp(q, e).z) for p, q in zip(U[-1], at(w0, .95))] for k, e in ((.33, .25), (.66, .6), (1., 1.))]
        G = s.dense(s.smooth(U + mid + [at(w0 - .020, .97)], (.024, .023, .022, .021, .017, .015, .014)), 3); shell('coat', G, s.m, .006, sharp=80); C = on_rings(G)
        for a in (62, 118, 208, 242, 298, 332): tube('panel_seam', [outw(C(a + (4 if a < 90 else -4 if a < 180 else 0) * t, t), .003) for t in [i / 12 for i in range(13)]], .0042, 'stagdark', 6, False)
        for x in ((.12, .30, .48, .66) if s.f else (.12, .28, .44, .60, .76)): P, q = outw(C(87, x), .006), outw(C(93, x), .006); u = (q - P).normalized(); c = (P + q) / 2; tube('wool_lace', [c - u * .030 + UP * .010, c + FR * .006, c + u * .030 - UP * .010], .0052, 'creamwool', 7, False); tube('wool_lace', [c + u * .030 + UP * .010, c + FR * .006, c - u * .030 - UP * .010], .0052, 'creamwool', 7, False)
        tube('front_seam', [outw(C(90, t), .003) for t in [i / 12 for i in range(13)]], .0046, 'stagdark', 6, False)
        A = drape(s, w0 - .010, s.z(.33, .32), .024, .20); T = on_rings(A)
        for a, e, tip, ln in ((92, 178, 150, .52), (2, 88, 30, .52), (184, 268, 226, 1.), (272, 356, 314, 1.)):   # short pointed fronts, two long tails behind
            Gt = []
            for i in range(19): t = i / 18; f = max(0, (t - .35) / .65) ** 1.3; l, r = a + (tip - a) * f * .97, e + (tip - e) * f * .97; Gt.append([T(l + (r - l) * j / 24, ln * t) for j in range(25)])
            zt, zb = Gt[0][0].z, Gt[-1][0].z; paint(shell('coat_tail', Gt, s.m, .007, closed=False, sharp=60), lambda v, zt=zt, zb=zb: .08 - .24 * (zt - v.z) / (zt - zb)); tube('tail_edge', [q[0] for q in Gt] + [q[-1] for q in Gt][::-1], .0052, 'stagdark', 6, False)
            if ln == 1.: c = (a + e) / 2; s.swirl(lambda x, y, c=c: outw(T(c + x * 330, .30 + y * 1.75), .010), .062)
        s.swirl(lambda x, y: outw(C(140 + x * 330, .34 + y * 2.6), .009), .040)   # one on the right breast
        shell('belt', [[outw(p, .006) for p in at(w0 + z, k)] for z, k in ((.018, 1.03), (-.030, 1.06))], 'darkhide', .007, sharp=60); f = min(p.y for p in at(w0, 1.04)) - .016; slab('buckle', (0, f, w0 - .006), XX, UP, 'M -2.3,2.0 L 2.3,2.0 L 2.3,-2.0 L -2.3,-2.0', 'horn', .006)
        nk, ny = s.z(.072, .062), (.034 if s.f else .052); shell('collar', [[Vector((nk * k * math.cos(a), ny - nk * k * math.sin(a), z - .022 * max(0, math.sin(a)))) for a in [j * TAU / 48 for j in range(48)]] for z, k in ((s.neck - .046, 1.46), (s.neck - .018, 1.28), (s.neck + .008, 1.30))], 'creamwool', .008, sharp=80)
        for side, sg in SIDES:
            shell('sleeve', [s.armring(side, k, o, 2.2, 32) for k, o in ((.05, .016), (.28, .018), (.55, .017), (.90, .018))], s.m, .006, sharp=80); shell('sleeve_band', [s.armring(side, k, .023, 2.2, 32) for k in (.80, .93)], 'creamwool', .005, sharp=60)
            h, t_, Ax, out = s.shoulder(side, sg); k = s.z(1., .88); N0 = (out * .55 + UP * .85).normalized(); BK = Vector((0, 1, 0))
            for q, (l, w, lift) in enumerate(((.205, .078, .010), (.160, .062, .024))):   # two layered points that sweep out and back
                O = h - out * .075 * k + UP * (.034 + .010 * q) * k; P = [O, O + (out * .40 + UP * .06) * l * k + N0 * lift, O + (out * .80 - UP * .22 + BK * .12) * l * k + N0 * lift, O + (out * 1.10 - UP * .26 + BK * .46) * l * k + N0 * (lift - .004)]
                fin3('shoulder_point', P, BK, lambda t, w=w: w * k * (.80 + .20 * min(1, t * 4)) * (1 - max(0, t - .22) / .78) ** .85 + .001, lambda t: .0075 * (1 - .5 * t), s.m if q == 0 else 'stagdark', 16, .75)
    def gloves(s):
        for side, q in SIDES: s.gloveskin(side); shell('cuff', [[p + UP * (.045 * max(0, math.cos(j * TAU / 28 - (0 if q > 0 else math.pi))) ** 6 if i == 0 else 0) for j, p in enumerate(s.fore(side, k, o, 2.2, 28))] for i, (k, o) in enumerate(((.42, .017), (.68, .014), (.97, .012)))], s.m, .006, sharp=70); shell('cuff_band', [s.fore(side, k, .017, 2.2, 28) for k in (.84, .95)], 'creamwool', .004, sharp=60)
    def legs(s):
        s.legskin(); w0 = s.waist; shell('waistband', [s.hipring(w0 + .012, .011), s.hipring(w0 - .046, .012)], 'darkhide', .005, sharp=60)
        for side, sg in SIDES:
            shell('leg_panel', s.dense([s.leg(side, k, .012, 2.3, (4, 176), 30) for k in (.16, .32, .52, .72, .94)], 2), 'stagdark', .006, closed=False, sharp=80); s.straps(side, (.42, .64), 'darkhide', .010)
    def boots(s):
        for side, q in SIDES:
            top = s.z(.345, .335); s.bootskin(side, top); cross, D, S_, d0, d1 = s.foot(side); T = [p + UP * .050 * max(0, math.sin(math.radians(360 * j / 32))) ** 5 for j, p in enumerate(s.shinring(side, top, .018, 2.2, (0, 351), 32))]
            shell('boot_shaft', [T, s.shinring(side, .24, .014, 2.2, (0, 351), 32), s.shinring(side, .150, .013, 2.2, (0, 351), 32)], s.m, .006, sharp=80); shell('boot_band', [s.shinring(side, z, .021, 2.2, (0, 351), 32) for z in (.235, .205)], 'creamwool', .005, sharp=60)
            e = [cross(d1 - .115, .009, .015), cross(d1 - .070, .009, .015), cross(d1 - .034, .009, .015)]; c = s.toe(e[2]); e += [[p.lerp(c, k) + D * d for p in e[2]] for k, d in ((.12, .026), (.45, .040), (.94, .045))]; shell('toe', e, s.m, .006, closed=False, sharp=70)

class Memorywarden(Riverwarden):
    """Heavy layered wraps that step outward from head to ground, held by one wide belt with a clay toggle."""
    m = 'memorywarden'; under_ = 'memorylight'; shirt = trousers = glove = 'memorydark'; boot = 'peathide'
    def marks(s, at, a0, a1, step, h, m='ironbloom'):
        """A row of short cut marks in groups of four; deliberately not letters."""
        d, i = a0, 0
        while d < a1: tube('cut_mark', [at(d, 0), at(d + .4 * (i % 3 - 1), h)], .0046, m, 6, False); i += 1; d += step * (2.1 if i % 4 == 0 else 1)
    def helmet(s):   # low cap built from three thick stacked bands
        R = s.head(); T_ = s.top; b_ = T_ - .066; F = lambda z, k, o=.006: R(z, k, o, 2.4, N72)
        for z0, z1, k0, k1, m in ((b_ - .006, b_ + .034, 1.06, 1.05, s.m), (b_ + .032, b_ + .062, .99, .95, s.under_), (b_ + .060, T_ + .016, .86, .74, s.m)): shell('cap_band', [F(z0, k0 - .03, .004), F(z0, k0, .012), F(z1, k1, .012), F(z1 + .003, k1 - .10, .004)], m, .007, sharp=50)
        shell('cap_top', [F(z, k) for z, k in ((T_ + .010, .74), (T_ + .020, .52), (T_ + .023, .25), (T_ + .024, .01))], s.m, .006, sharp=80)
        shell('nape_wrap', [arc(R(z, k, .010, 2.3, N72), 136, 404, 2) for z, k in ((T_ - s.z(.210, .200), 1.06), (T_ - .140, 1.03), (b_ + .002, 1.03))], s.under_, .009, closed=False, sharp=80); s.marks(lambda d, h: outw(pick(F(b_ + .006 + h, 1.055, .012), d), .003), 66, 116, 7, .018)
    def torso(s):
        s.chest(); s.cloth(); s.neckcloth(); w0 = s.waist; s.under('inner_top', s.m, .013, .10, s.arm - .10, -.016); zs = [s.hi + .004, s.arm - .035, s.arm - .09, s.arm - .14]; U = s.loose(zs, (.016, .018, .020, .020)); cx, O_ = s.band([w0 + .012 - .012 * i for i in range(4)], .024, 2.6, N72); at = lambda z, k: [cx + v * k + UP * z for v in O_]; z0 = zs[-1]
        low = [[p.lerp(q, e) + UP * (z0 + (w0 + .020 - z0) * k - p.lerp(q, e).z) for p, q in zip(U[-1], at(w0 + .020, 1.0))] for k, e in ((.35, .22), (.65, .50), (.88, .78), (1., 1.))]; G = s.dense(s.smooth(U + low + [at(w0 - .060, 1.03)], (.024, .024, .023, .022, .018, .014)), 3); shell('robe', G, s.m, .006, sharp=80)
        for z, k, m in ((.050, 1.12, 'peathide'), (.006, 1.15, 'peathide')): shell('wide_belt', [at(w0 + z + .022, k), at(w0 + z - .034, k + .01)], m, .010, sharp=60)
        f = min(p.y for p in at(w0, 1.16)) - .014; dome('clay_toggle', Vector((0, f, w0 + .024)), FR, XX, .046, .026, .020, 'mudstone', .006, 22, 6, sq=2.8); [tube('toggle_tie', [Vector((x, f + .006, w0 + .058)), Vector((x, f - .020, w0 + .026)), Vector((x, f + .006, w0 - .010))], .0050, s.under_, 6, False) for x in (-.020, .020)]
        nk, ny = s.z(.072, .062), (.034 if s.f else .052); sl = [p for side in ('Left', 'Right') for k in [.05 * q for q in range(1, 15)] for p in s.armring(side, k, .020, 2.2, 32)]; base = [p for R in G for p in R] + sl
        def wrap(d0, rx, ry, dz, o, over):   # one heavy shoulder wrap
            L = []
            for i in range(9): t = i / 8; L.append(s.clear([Vector(((nk * 1.35 + (rx - nk * 1.35) * t ** .62) * math.cos(a), ny + (.02 - ny) * t - (nk * 1.3 + (ry - nk * 1.3) * t ** .75) * math.sin(a), d0 - dz * t)) for a in [j * TAU / N72 for j in range(N72)]], o, .16))
            return s.lay(s.smooth(L, o - .012, 4), over, .018, 1)
        W1 = wrap(s.neck - .050, s.z(.345, .305), s.z(.205, .188), s.z(.250, .225), .040, base); shell('wrap_low', W1, s.m, .013, sharp=60); W2 = wrap(s.neck - .034, s.z(.275, .242), s.z(.175, .160), s.z(.140, .125), .058, [p for R in s.dense(W1, 2) for p in R]); shell('wrap_high', W2, s.under_, .013, sharp=60)
        for W, m in ((W1, s.m), (W2, s.under_)): tube('double_fold', W[-1], .0125, m, 8)
        C2, C1 = on_rings(W2), on_rings(W1); s.marks(lambda d, h: outw(C2(d, .90 - h * 7), .010), 50, 128, 6.5, .026); s.marks(lambda d, h: outw(C2(d, .90 - h * 7), .010), 232, 306, 6.5, .026)
        shell('neck_roll', [[Vector((nk * k * math.cos(a), ny - nk * k * math.sin(a), z - .018 * max(0, math.sin(a)))) for a in [j * TAU / 48 for j in range(48)]] for z, k in ((s.neck - .044, 1.62), (s.neck - .030, 1.70), (s.neck - .008, 1.56), (s.neck, 1.30))], s.m, .010, sharp=80)
        for side, sg in SIDES: shell('sleeve', [s.armring(side, k, o, 2.3, 32) for k, o in ((.05, .017), (.30, .020), (.60, .024), (.92, .034))], s.m, .008, sharp=80); tube('sleeve_fold', s.armring(side, .92, .034, 2.3, 32), .0105, s.m, 8)
    def gloves(s):
        for side, q in SIDES:
            s.gloveskin(side)
            for k0, k1, o, m in ((.42, .66, .027, s.under_), (.62, .97, .018, s.m)): shell('cuff_step', [s.fore(side, k0, o, 2.4, 28), s.fore(side, k1, o - .004, 2.4, 28)], m, .008, sharp=60)
    def legs(s):
        s.legskin(); w0 = s.waist; shell('waistband', [s.hipring(w0 + .012, .013), s.hipring(w0 - .040, .014)], s.m, .005, sharp=60); lo = s.z(.115, .112); H = w0 - .030 - lo
        for i, (z1, o, m) in enumerate(((lo, .018, s.m), (lo + H * .30, .034, s.under_), (lo + H * .62, .050, s.m))):   # three tiers, the longest one innermost and each one wider at its hem
            A = drape(s, w0 - .030, z1, o, .22 - .05 * i, .030 - .008 * i); A = [[outw(p, 0) for p in R] for R in A]
            for n_, a, e in (('tier_front', 8, 172), ('tier_back', 188, 352)): paint(shell(n_, [arc(R, a, e, 1) for R in A], m, .010, closed=False, sharp=70), lambda v, z1=z1: -.24 * max(0, 1 - (v.z - z1) / .12)); tube('tier_fold', arc(A[-1], a, e, 1), .0110, m, 8, False)
            if i == 2: T = on_rings(A); [s.marks(lambda d, h: outw(T(d, .90 - h * 4.2), .009), a, e, 6.5, .030) for a, e in ((40, 142), (222, 322))]
    def boots(s):
        for side, q in SIDES:
            top = s.z(.230, .220); s.bootskin(side, top); cross, D, S_, d0, d1 = s.foot(side)
            e = [cross(d1 - .115, .010, .015), cross(d1 - .070, .010, .015), cross(d1 - .034, .010, .015)]; c = s.toe(e[2]); e += [[p.lerp(c, k) + D * d for p in e[2]] for k, d in ((.12, .026), (.45, .040), (.94, .045))]; shell('toe', e, s.m, .007, closed=False, sharp=70)

SETS.update(fellstag=Fellstag, memorywarden=Memorywarden)
if __name__ == '__main__': run()
