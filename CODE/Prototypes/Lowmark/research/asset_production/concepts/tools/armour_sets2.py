"""Cinderbrand, Stillsilver and Mirewrought armour. One signature shape per set, not one on every limb."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from armour_sets import *
from mathutils.bvhtree import BVHTree
RAMPS.update({'cindercloth': ('#17141a', '#2d2831', '#453e49', '#726a76'), 'poolcloth': ('#142c33', '#24474f', '#386670', '#76a0a6'), 'bogcloth': ('#15171a', '#2a2e33', '#40464d', '#6b737b')})

class Plate(Worn):
    def cap(s, side, sg, k=1., lift=.62, h=.058, sq=2.2):
        hd, t, A, out = s.shoulder(side, sg); f = s.z(1., .88) * k; N_ = (out * .78 + UP * lift).normalized(); O = hd + out * .008 + UP * .004; dome('shoulder_cap', O, N_, FR, .084 * f, .096 * f, h * f, s.m, .006, 26, 6, sq=sq); return O, N_, out, A, f
    def stepped(s, name, O, N_, U, ru, rv, prof, sq=3., n=36, seam=None):
        """One terraced piece. prof holds (radius factor, height) pairs from the rim inward."""
        N_ = N_.normalized(); U = (U - N_ * U.dot(N_)).normalized(); V_ = N_.cross(U); se = lambda a, e: math.copysign(abs(e) ** (2 / sq), e); R = [[O + N_ * h + (U * ru * se(a, math.cos(a)) + V_ * rv * se(a, math.sin(a))) * k for a in [j * TAU / n for j in range(n)]] for k, h in prof]; shell(name, R, s.m, .006, sharp=30)
        for i in seam or (): tube('seam_rust', [p + N_ * .001 for p in R[i]], .0034, 'bogrust', 6)
    def ribbon(s, name, obj, path, w, th, m, off=.010, n=26):
        """A band laid on the surface of a plate, following an (x, z) curve seen from the front."""
        T = BVHTree.FromPolygons([v.co.copy() for v in obj.data.vertices], [tuple(p.vertices) for p in obj.data.polygons]); f = lambda t: sum((Vector(p) * c for p, c in zip(path, ((1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t ** 3))), Vector((0, 0))); P = []
        for i in range(n): c = f(i / (n - 1)); q = T.ray_cast(Vector((c.x, -1, c.y)), Vector((0, 1, 0))); P.append((q[0], q[1] if q[1].y < 0 else -q[1]) if q[0] else P[-1])
        R = []
        for i, (p, N_) in enumerate(P):
            t = i / (n - 1); d = (P[min(n - 1, i + 1)][0] - P[max(0, i - 1)][0]).normalized(); q = N_.cross(d).normalized(); a, b = w(t), th(t); c = p + N_ * off; R.append([c + q * a, c + q * a * .35 + N_ * b, c - q * a * .5 + N_ * b * .75, c - q * a, c - q * a * .5 - N_ * .012, c + q * a * .5 - N_ * .012])
        return loft(name, R, m, 50)
    def toecap(s, cross, d1, long=.05, a=.010, back=.090):
        R = [cross(d1 - back, a + .001, .0165), cross(d1 - .055, a, .0165), cross(d1 - .032, a - .001, .0165)]; e = s.toe(R[2]); D = s.D_; R += [[p.lerp(e, k) + D * d for p in R[2]] for k, d in ((.14, long * .62), (.50, long * .92), (.95, long))]; shell('toe', R, s.m, .005, closed=False, sharp=44)

class Cinderbrand(Plate):
    """Black one-piece plates; a hook over each shoulder that turns down and back; one square brand on the chest; shackle cuffs."""
    m = 'cinderbrand'; shirt = 'cindercloth'; glove = 'darkhide'; trousers = 'cindercloth'; boot = 'darkhide'
    def helmet(s):
        R = s.head(); T_ = s.top; brow = T_ - .078; cy = s.cy
        shell('skull', [R(z, k, 0., 2.4, 32) for z, k in ((brow - .012, 1.0), (T_ - .042, .985), (T_ - .010, .85), (T_ + .012, .56), (T_ + .020, .22), (T_ + .021, .002))], s.m, .006, sharp=44)
        A = (math.radians(128), math.radians(412)); shell('neck_guard', [R(z, k, .003, 2.4, 26, *A) for z, k in ((T_ - s.z(.190, .180), 1.07), (T_ - .150, 1.0), (brow - .004, 1.0))], s.m, .006, closed=False)
        V = lambda z, k, o, rd=.012: s.ridge(R(z, k, o, 2.4, 23, math.radians(2), math.radians(178)), rd, .05)
        shell('visor_brow', [V(brow - .018, 1.0, .012, .016), V(brow + .004, 1.0, .013, .016), V(brow + .026, .97, .008, .010)], s.m, .007, closed=False, sharp=40); shell('visor', [V(T_ - s.z(.204, .200), .74, .004, .008), V(T_ - .165, .95, .008), V(brow - .036, 1.0, .011)], s.m, .006, closed=False, sharp=40); shell('visor_dark', [V(brow - .042, 1.0, .001), V(brow - .010, 1.0, .001)], 'cinderbrand.dark', .002, closed=False)
        for q in (-1, 1): X_ = q * (s.rx + .008); fin3('brow_hook', [(X_, cy - s.ry * .62, brow + .004), (X_ + q * .014, cy - s.ry * .1, brow + .038), (X_ + q * .018, cy + s.ry * .7, brow + .046), (X_ + q * .010, cy + s.ry + .050, brow + .004)], UP, lambda t: .020 * (1 - t) ** .75 + .001, lambda t: .0085 * (1 - t) + .0012, s.m, 16)
    def torso(s):
        W = s.chest(); s.cloth(); w0 = s.waist; o = s.plates('breast', [w0 + .050 + (s.hi - w0 - .050) * k / 7 for k in range(8)], (.014, .014, .016, .018, .019, .018, .016, .014), s.m, 3.0, (.002, .004, .006, .008, .008, .006, .003), .07)
        cx, O_ = s.band([w0 + .066 - .02 * i for i in range(7)], .018)
        for i in range(2): shell('fauld', [[cx + v + v.normalized() * (.006 * i + d) + UP * z for v in O_] for z, d in ((w0 + .066 - .048 * i, 0), (w0 + .012 - .048 * i, .004))], s.m, .006, sharp=40)
        s.yoke(s.m, 2.6); z = s.arm - .070; T = BVHTree.FromPolygons([v.co.copy() for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons]); y = min(T.ray_cast(Vector((x, -1, z + d)), Vector((0, 1, 0)))[0].y for x in (-.03, 0, .03) for d in (-.03, .03)) - .009; r = s.z(.036, .032)
        slab('brand', (0, y, z), XX, UP, f'M {-r*100},{r*100} L {r*100},{r*100} L {r*100},{-r*100} L {-r*100},{-r*100}', 'brand', .004); C = [Vector((a * r, y - .003, z + b * r)) for a, b in ((-1, -1), (0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0))]; tube('brand_frame', C, .0085, s.m, 6)
        [slab('brand_mark', (0, y - .003, z + d), XX, UP, 'M -1.9,.42 L 1.9,.42 L 1.9,-.42 L -1.9,-.42', 'brand.dark', .003) for d in (.010, -.010)]
        tube('shackle_collar', [Vector((s.nk * 1.24 * math.cos(a), s.ny - s.nk * 1.18 * math.sin(a), s.neck - .038)) for a in [j * TAU / 30 for j in range(30)]], .0125, s.m, 8); slab('collar_pin', (0, s.ny - s.nk * 1.18 - .012, s.neck - .038), XX, UP, 'M -1.3,1.8 L 1.3,1.8 L 1.3,-1.8 L -1.3,-1.8', s.m, .008)
        for side, sg in SIDES:
            O, N_, out, A, f = s.cap(side, sg, 1.06); B = O + N_ * .030 * f
            fin3('shoulder_hook', [B + FR * .030 * f, B + (N_ * .050 + out * .034 - FR * .010) * f, B + (out * .112 + UP * .040 - FR * .070) * f, B + (out * .100 - UP * .070 - FR * .120) * f], FR, lambda t: .052 * f * (1 - t) ** .7 + .0012, lambda t: .020 * f * (1 - t) ** .7 + .0014, s.m, 20, .45)
            shell('arm_plate', [s.armring(side, k, .016) for k in (.22, .34, .46, .58, .68)], s.m, .006, sharp=50); tube('arm_strap', s.armring(side, .76, .010), .0065, 'bonehide', 6)
    def gloves(s):
        for side, q in SIDES:
            s.gloveskin(side); shell('cuff', [s.fore(side, k, o, 2.6) for k, o in ((.42, .017), (.68, .014), (.95, .013))], s.m, .006, sharp=50)
            for k in (.46, .90): tube('shackle', s.fore(side, k, .019 if k < .6 else .016, 2.6, 28), .0100, s.m, 8)
            tube('cuff_strap', s.fore(side, .68, .0175, 2.6, 24), .0060, 'bonehide', 6); P_, n, ax = s.handframe(side, q, .42); slab('hand_plate', P_ + n * .006, ax.cross(n), ax, 'M -2.7,3.2 L 2.7,3.2 L 2.3,-2.4 L 0,-3.6 L -2.3,-2.4', s.m, .006, curve=2.3)
    def legs(s):
        s.legskin(); w0 = s.waist; shell('hip_band', [s.hipring(w0 + .012, .014), s.hipring(w0 - .046, .016)], s.m, .006, sharp=50); fy = min(p.y for z in (w0 - .06, w0 - .12) for p in s.hipring(z, .014)); slab('front_plate', (0, fy - .008, w0 - .105), XX, UP, 'M -4.6,7.0 L 4.6,7.0 L 4.2,-2.0 Q 2.0,-4.0 0,-10.5 Q -2.0,-4.0 -4.2,-2.0', s.m, .006, curve=1.)
        for side, sg in SIDES:
            shell('hip_plate', [s.leg(side, k, o, 2.4, s.outer(sg, 106)) for k, o in ((-.16, .018), (.06, .024), (.24, .026))], s.m, .007, closed=False, sharp=40)
            shell('thigh_plate', [s.leg(side, k, .013, 2.4, (-16, 196)) for k in (.22, .38, .54, .70, .86)], s.m, .006, closed=False, sharp=40); s.straps(side, (.40, .68), 'bonehide')
            K, w, kn = s.knee(side); shell('knee', [boxy(s.level(side, kn.z + d), o, 2.3, 19, math.radians(-8), math.radians(188)) for d, o in ((.066, .012), (.026, .021), (-.018, .022), (-.062, .012))], s.m, .006, closed=False, sharp=40); shell('knee_strap', [boxy(s.level(side, kn.z + e), .0105, 3, 14, math.radians(185), math.radians(355)) for e in (-.012, .012)], 'bonehide', .003, closed=False)
    def boots(s):
        for side, q in SIDES:
            top = s.z(.335, .325); s.bootskin(side, top); cross, D, S_, d0, d1 = s.foot(side); s.D_ = D
            shell('shin', [s.shinring(side, z, o, 2.4, (0, 359), 28) for z, o in ((top + .040, .018), (top - .04, .015), (.210, .013), (.130, .016))], s.m, .006, sharp=40); shell('foot_plate', [cross(d1 - .165, .0145, .040), cross(d1 - .075, .0125, .0165)], s.m, .005, closed=False); s.toecap(cross, d1, .046, .012)

class Stillsilver(Plate):
    """Smooth pearl plates with one wave that crosses the chest and breaks over the left shoulder. The right side stays quiet."""
    m = 'stillsilver'; shirt = 'poolcloth'; glove = 'poolcloth'; trousers = 'poolcloth'; boot = 'poolcloth'
    def helmet(s):
        R = s.head(); T_ = s.top; brow = T_ - .070; cy = s.cy
        shell('skull', [R(brow + (.092) * math.sin(q), max(.004, math.cos(q)) ** .80) for q in [j * math.pi / 2 / 9 for j in range(10)]], s.m, .006, sharp=70); A = (math.radians(130), math.radians(410)); shell('neck_guard', [R(z, k, .003, 2.2, 26, *A) for z, k in ((T_ - s.z(.188, .178), 1.10), (T_ - .150, 1.0), (brow - .004, 1.0))], s.m, .006, closed=False, sharp=70)
        x = s.rx * .30
        fin3('wave_crest', [(x * .5, cy - s.ry * .66, brow + .052), (x * 1.3, cy - s.ry * .72, T_ + .056), (x * 1.3, cy + s.ry * .5, T_ + .068), (x * .7, cy + s.ry + .034, T_ - .020)], (.15, .5, 1), lambda t: .026 * math.sin(math.pi * min(1, .12 + t * .86)) ** .8 + .002, lambda t: .015 * (1 - t) ** .6 + .0015, s.m, 24, .3)
        dome('bead', Vector((x * .4, cy - s.ry - .012, brow + .004)), FR, XX, .010, .012, .008, 'riverglass', .003, 14, 4)
    def torso(s):
        W = s.chest(); s.cloth(); w0 = s.waist; o = s.plates('breast', [w0 + .046 + (s.hi - w0 - .046) * k / 8 for k in range(9)], (.014, .014, .015, .016, .017, .017, .016, .015, .014), s.m, 2.5); s.yoke(s.m, 2.3)
        x = s.z(.125, .105); s.ribbon('wave', o, [(-x, w0 + .085), (x * .25, w0 + .06), (-x * .15, s.arm - .02), (x * 1.16, s.arm - .034)], lambda t: .012 + .032 * t ** 1.2, lambda t: .005 + .006 * t, s.m)
        cx, O_ = s.band([w0 + .060 - .02 * i for i in range(7)], .017); n = len(O_); shell('waist', [[cx + v + v.normalized() * d + UP * (z + e * math.sin(j * TAU / n + .8)) for j, v in enumerate(O_)] for z, d, e in ((w0 + .062, 0, 0), (w0 + .010, .001, .004), (w0 - .048, .006, .016))], s.m, .006, sharp=60); tube('reed_belt', [cx + v * 1.05 + UP * (w0 + .012) for v in O_], .0105, 'reed', 8)
        dome('bead', Vector((.030, min((cx + v * 1.05).y for v in O_) - .010, w0 + .012)), FR, XX, .015, .017, .010, 'riverglass', .004, 16, 4)
        for side, sg in SIDES:
            O, N_, out, A, f = s.cap(side, sg, 1.20 if sg > 0 else 1.14, h=.062, sq=2.)
            if sg > 0:   # the wave rises over this shoulder only and curls at the back
                B = O + N_ * .050 * f; fin3('breaking_wave', [B + (FR * .085 - out * .050 - N_ * .030) * f, B + (FR * .050 + N_ * .034) * f, B + (FR * -.075 + N_ * .056 + out * .014) * f, B + (FR * -.120 - N_ * .030 + out * .040) * f], N_ + out * .2, lambda t: .032 * f * math.sin(math.pi * min(1, .14 + t * .84)) ** .8 + .002, lambda t: .020 * f * (1 - t) ** .6 + .0015, s.m, 24, .3)
            shell('arm_plate', [s.armring(side, k, .015, 2.1) for k in (.12, .24, .36, .48, .58, .66)], s.m, .005, sharp=70)
    def gloves(s):
        for side, q in SIDES:
            s.gloveskin(side); shell('cuff', [s.fore(side, k, o, 2.1, 26) for k, o in ((.38, .022), (.52, .017), (.74, .013), (.97, .012))], s.m, .006, sharp=70)
            K = [i / 40 for i in range(41)]; P = []
            for t in K: R = s.fore(side, .92 - .46 * t, .017 + .003 * t, 2.1, 40); P.append(R[int(t * 50 + (0 if q > 0 else 0)) % 40])
            tube('cuff_curl', P, .0062, s.m, 8, False); P_, n, ax = s.handframe(side, q, .42); slab('hand_plate', P_ + n * .006, ax.cross(n), ax, 'M -2.4,3.0 Q 0,3.9 2.4,2.6 Q 2.6,-.6 .8,-3.4 Q -2.4,-1.8 -2.4,3.0', s.m, .005, curve=2.2)
    def legs(s):
        s.legskin(); w0 = s.waist; shell('hip_band', [s.hipring(w0 + .012, .014), s.hipring(w0 - .046, .016)], s.m, .006, sharp=60)
        for side, sg in SIDES:
            a = s.outer(sg, 116); R = [s.leg(side, k, o, 2.2, a, 24) for k, o in ((-.15, .018), (.04, .024), (.20, .028), (.34, .030))]; n = len(R[0]); R[-1] = [p + UP * .034 * math.sin((j if sg > 0 else n - 1 - j) / (n - 1) * math.pi * 1.5 + .4) for j, p in enumerate(R[-1])]; shell('hip_plate', R, s.m, .006, closed=False, sharp=60); tube('hip_edge', R[-1], .0050, s.m, 6, False)
            shell('thigh_plate', [s.leg(side, k, .012, 2.2, (-14, 194)) for k in (.22, .36, .50, .64, .76, .87)], s.m, .006, closed=False, sharp=60); s.straps(side, (.44, .70), 'reed')
            K, w, kn = s.knee(side); shell('knee', [boxy(s.level(side, kn.z + d), o, 2.1, 21, math.radians(-10), math.radians(190)) for d, o in ((.068, .010), (.040, .017), (.0, .021), (-.040, .017), (-.066, .010))], s.m, .006, closed=False, sharp=60); shell('knee_strap', [boxy(s.level(side, kn.z + e), .0105, 2.4, 16, math.radians(170), math.radians(370)) for e in (-.011, .011)], 'reed', .003, closed=False)
    def boots(s):
        for side, q in SIDES:
            top = s.z(.335, .325); s.bootskin(side, top); cross, D, S_, d0, d1 = s.foot(side); s.D_ = D
            shell('shin', [s.shinring(side, z, o, 2.2, (-6, 186), 25) for z, o in ((top + .050, .015), (top - .02, .012), (.230, .011), (.140, .014))], s.m, .006, closed=False, sharp=60); s.toecap(cross, d1, .068, .013, .120); [tube('boot_reed', s.shinring(side, z, .0150, a=(0, 359)), .0050, 'reed', 6) for z in (.222, .209)]

class Mirewrought(Plate):
    """Low, broad and heavy: wide terraced shoulders are the signature. The brow, cuffs and skirt widen downward in the same thick steps."""
    m = 'mirewrought'; shirt = 'bogcloth'; glove = 'peathide'; trousers = 'bogcloth'; boot = 'peathide'
    def helmet(s):
        R = s.head(); T_ = s.top; b_ = T_ - .076; F = lambda z, k, o=0.: R(z, k, o, 2.7, 34); L = [F(b_, 1.0, .017), F(b_ + .026, 1.0, .015), F(b_ + .028, 1.0, .007), F(b_ + .050, .985, .005), F(b_ + .052, .95, .002), F(T_ + .004, .84), F(T_ + .013, .62), F(T_ + .015, .02)]; shell('stepped_helm', L, s.m, .007, sharp=34); [tube('seam_rust', L[i], .0034, 'bogrust', 6) for i in (2, 4)]
        A = (math.radians(124), math.radians(416)); G = [R(z, 1.0, o, 2.7, 30, *A) for z, o in ((T_ - s.z(.186, .176), .024), (T_ - .150, .016), (b_ + .004, .006))]; shell('neck_guard', G, s.m, .008, closed=False, sharp=40)
    def torso(s):
        W = s.chest(); s.cloth(); w0 = s.waist; s.plates('breast', [w0 + .050 + (s.hi - w0 - .050) * k / 7 for k in range(8)], (.022, .021, .020, .020, .020, .019, .017, .015), s.m, 3.3, th=.009); s.yoke(s.m, 3.0, th=.008)
        cx, O_ = s.band([w0 + .070 - .02 * i for i in range(8)], .024, 3.2, 40); at = lambda z, d: [cx + v + v.normalized() * d + UP * z for v in O_]; B = [at(w0 + .070, 0), at(w0 + .036, .001), at(w0 + .034, .009), at(w0 - .004, .010), at(w0 - .006, .018), at(w0 - .052, .020)]; shell('stepped_belt', B, s.m, .007, sharp=30); [tube('seam_rust', B[i], .0034, 'bogrust', 6) for i in (1, 3)]
        f = min(p.y for p in B[3]); dome('mudstone', Vector((0, f - .006, w0 + .012)), FR, XX, .034, .030, .018, 'mudstone', .006, 20, 5, sq=2.6); tube('stone_band', [Vector((.036 * math.cos(a), f - .007, w0 + .012 + .032 * math.sin(a))) for a in [j * TAU / 24 for j in range(24)]], .0058, s.m, 6)
        for side, sg in SIDES:
            h, t, A, out = s.shoulder(side, sg); g = s.z(1., .88); N_ = (out * .52 + UP * .86).normalized(); s.stepped('terraced_shoulder', h + out * .026 * g - UP * .004, N_, FR, .108 * g, .112 * g, ((1., -.012), (.98, .018), (.80, .020), (.78, .044), (.58, .046), (.55, .064), (.30, .070), (.01, .071)), 3.2, seam=(2, 4))
            shell('arm_plate', [s.armring(side, k, o, 2.7) for k, o in ((.20, .015), (.40, .017), (.41, .024), (.62, .026))], s.m, .006, sharp=34)
    def gloves(s):
        for side, q in SIDES:
            s.gloveskin(side); L = [s.fore(side, k, o, 2.8, 28) for k, o in ((.38, .013), (.58, .014), (.59, .021), (.77, .022), (.78, .029), (.98, .031))]; shell('stepped_cuff', L, s.m, .007, sharp=34); [tube('seam_rust', L[i], .0032, 'bogrust', 6) for i in (1, 3)]
            P_, n, ax = s.handframe(side, q); slab('hand_plate', P_ + n * .006, ax.cross(n), ax, 'M -2.4,2.8 L 2.4,2.8 L 3.1,-2.6 L -3.1,-2.6', s.m, .007, curve=2.4)
    def legs(s):
        s.legskin(); w0 = s.waist; shell('hip_band', [s.hipring(w0 + .012, .014, 3.), s.hipring(w0 - .046, .016, 3.)], s.m, .007, sharp=50); fy = min(p.y for z in (w0 - .06, w0 - .12) for p in s.hipring(z, .014))
        for i, (z, w) in enumerate(((w0 - .070, 4.2), (w0 - .135, 5.2))): slab('front_plate', (0, fy - .014 + .006 * i, z), XX, UP, f'M {-w},4.4 L {w},4.4 L {w+.8},-3.6 L {-w-.8},-3.6', s.m, .007, curve=1.)
        for side, sg in SIDES:
            L = [s.leg(side, k, o, 2.8, s.outer(sg, 100), 24) for k, o in ((-.15, .018), (.03, .021), (.035, .029), (.19, .032), (.195, .040), (.37, .044))]; shell('skirt_plate', L, s.m, .008, closed=False, sharp=34); [tube('seam_rust', L[i], .0034, 'bogrust', 6, False) for i in (1, 3)]
            shell('thigh_plate', [s.leg(side, k, .013, 2.8, (-10, 190)) for k in (.30, .46, .62, .76, .87)], s.m, .007, closed=False, sharp=40); s.straps(side, (.50, .72), 'peathide')
            K, w, kn = s.knee(side); shell('knee', [boxy(s.level(side, kn.z + d), o, 3.0, 19, math.radians(0), math.radians(180)) for d, o in ((.064, .013), (.004, .017), (.002, .025), (-.060, .026))], s.m, .007, closed=False, sharp=34); shell('knee_strap', [boxy(s.level(side, kn.z + e), .0105, 3, 14, math.radians(178), math.radians(362)) for e in (-.013, .013)], 'peathide', .003, closed=False)
    def boots(s):
        for side, q in SIDES:
            top = s.z(.335, .325); s.bootskin(side, top); cross, D, S_, d0, d1 = s.foot(side); s.D_ = D
            shell('shin', [s.shinring(side, z, o, 2.8, (-8, 188), 25) for z, o in ((top + .040, .014), (.245, .016), (.243, .023), (.130, .027))], s.m, .007, closed=False, sharp=34); shell('foot_plate', [cross(d1 - .165, .016, .045), cross(d1 - .075, .016, .0165)], s.m, .006, closed=False); s.toecap(cross, d1, .048, .018)

SETS.update(cinderbrand=Cinderbrand, stillsilver=Stillsilver, mirewrought=Mirewrought)
if __name__ == '__main__': run()
