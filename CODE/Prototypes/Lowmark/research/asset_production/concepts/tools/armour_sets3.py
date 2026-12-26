"""Ashsteel, Hollowglass, Deepwrought and Dawnmetal armour. One signature shape per set."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from armour_sets2 import *
RAMPS.update({'charcloth': ('#141211', '#282423', '#3d3836', '#6b6460'), 'sootcloth': ('#100e11', '#221f24', '#343036', '#5f5a63'), 'stonecloth': ('#18171a', '#302e33', '#47444b', '#77737c'), 'duskcloth': ('#1f2432', '#3b435a', '#56607a', '#8e98b0')})

class Late(Plate):
    def surf(s, obj, pts, off=.006):
        """Points on the front of a plate at the given (x, z) places."""
        T = BVHTree.FromPolygons([v.co.copy() for v in obj.data.vertices], [tuple(p.vertices) for p in obj.data.polygons]); out = []
        for x, z in pts:
            q = T.ray_cast(Vector((x, -1, z)), Vector((0, 1, 0)))
            if q[0]: out.append(q[0] + (q[1] if q[1].y < 0 else -q[1]) * off)
        return out
    def block(s, name, C, X, Y, a, b, c, m, ch=.010):
        """Chamfered block. a, b, c are half sizes along X, Y and their cross product."""
        X = Vector(X).normalized(); Y = (Vector(Y) - X * Vector(Y).dot(X)).normalized(); Z = X.cross(Y); C = Vector(C); ch = min(ch, a * .45, b * .45, c * .45); ring = lambda k, z: [C + X * x + Y * y + Z * z for x, y in ((a - k, b - k - ch), (a - k - ch, b - k), (-a + k + ch, b - k), (-a + k, b - k - ch), (-a + k, -b + k + ch), (-a + k + ch, -b + k), (a - k - ch, -b + k), (a - k, -b + k + ch))]
        return loft(name, [ring(ch, -c), ring(0, -c + ch), ring(0, c - ch), ring(ch, c)], m, 20)
    def column(s, name, P0, P1, r, m, U=FR, n=6, ch=.007):
        D = (P1 - P0).normalized(); U = (U - D * U.dot(D)).normalized(); W = D.cross(U); ring = lambda p, k: [p + (U * math.cos(j * TAU / n) + W * math.sin(j * TAU / n)) * k for j in range(n)]; return loft(name, [ring(P0, r), ring(P1 - D * ch, r), ring(P1, r - ch)], m, 20)
    def shard(s, name, P0, D, W, L, w, th, m='glass', skew=.25, seed=0):
        """Irregular broken blade of glass with large flat chips; no two edges match."""
        D = Vector(D).normalized(); W = (Vector(W) - D * Vector(W).dot(D)).normalized(); N_ = D.cross(W); R = []; P0 = Vector(P0); v = lambda i: .5 + .5 * math.sin(seed * 2.3 + i * 4.1)
        for i, (t, k, h) in enumerate(((0, .62, .7), (.22 + .10 * v(0), 1., 1.), (.55 + .12 * v(1), .74 + .16 * v(2), .85), (.82, .36 + .14 * v(3), .5), (1., .03, .05))):
            c = P0 + D * L * t + W * w * skew * math.sin(3. * t + seed); a = w * k; b = th * h; R.append([c + W * a, c + W * a * (.25 + .2 * v(i)) + N_ * b, c - W * a * (.35 - .2 * v(i)) + N_ * b * .8, c - W * a * (.9 + .1 * v(i + 2)), c - W * a * .2 - N_ * b * .7, c + W * a * .5 - N_ * b * .6])
        return loft(name, R, m, 8)
    def low_waist(s, w0, o, sq, m, n=32, th=.006, zs=(.064, .010, -.050), grow=(0, .001, .006), sharp=40):
        cx, O_ = s.band([w0 + .066 - .02 * i for i in range(7)], o, sq, n); shell('waist', [[cx + v + v.normalized() * d + UP * (w0 + z) for v in O_] for z, d in zip(zs, grow)], m, th, sharp=sharp); return cx, O_
    def front_y(s, w0): return min(p.y for z in (w0 - .06, w0 - .12) for p in s.hipring(z, .014))
    def kneestrap(s, side, kn, m): shell('knee_strap', [boxy(s.level(side, kn.z + e), .0105, 3, 14, math.radians(182), math.radians(358)) for e in (-.012, .012)], m, .003, closed=False)

class Ashsteel(Late):
    """Broad flat facets that lean forward; stepped six-sided columns on the shoulders; one ember seam on the chest."""
    m = 'ashsteel'; shirt = glove = trousers = boot = 'charcloth'
    def helmet(s):
        R = s.head(); T_ = s.top; b_ = T_ - .076; F = lambda z, k, o=.007, dy=0.: R(z, k, o, 2.6, 10, math.radians(18), math.radians(378), dy=dy); shell('skull', [F(z, k, .010, d) for z, k, d in ((b_, 1.0, 0), (T_ - .040, 1.0, 0), (T_ + .002, .84, -.004), (T_ + .020, .50, -.010), (T_ + .022, .02, -.012))], s.m, .006, sharp=8)
        A = (math.radians(126), math.radians(414)); shell('neck_guard', [R(z, k, .012, 2.6, 9, *A) for z, k in ((T_ - s.z(.188, .178), 1.07), (T_ - .140, 1.0), (b_ + .004, 1.0))], s.m, .006, closed=False, sharp=8)
        E = lambda z, o, dy: R(z, 1., o, 2.6, 7, math.radians(-12), math.radians(192), dy=dy); shell('brow_ledge', [E(b_ + .046, .012, 0), E(b_ + .018, .020, -.022), E(b_ - .004, .020, -.034), E(b_ - .012, .014, -.026)], s.m, .008, closed=False, sharp=8)
    def torso(s):
        W = s.chest(); s.cloth(); w0 = s.waist; o = s.plates('breast', [w0 + .046 + (s.hi - w0 - .046) * k / 3 for k in range(4)], (.027, .029, .031, .026), s.m, 2.9, (.0, .006, .018, .006), .09, n=12)
        o.data.set_sharp_from_angle(angle=math.radians(8)); s.yoke(s.m, 2.8, o=.018, n=12, sharp=20); s.low_waist(w0, .027, 3.0, s.m, 12, zs=(.064, -.050), grow=(0, .008), sharp=8)
        P = [(-.012, s.arm + .010), (.020, s.arm - .035), (.002, s.arm - .075), (.030, s.arm - .120), (.014, w0 + .075)]; P = [(a[0] + (b[0] - a[0]) * k / 4, a[1] + (b[1] - a[1]) * k / 4) for a, b in zip(P, P[1:]) for k in range(4)] + [P[-1]]; tube('seam_char', s.surf(o, P, .0005), .0088, 'ashsteel.dark', 6, False); tube('ember_seam', s.surf(o, P, .0062), .0052, 'seam', 6, False)
        for side, sg in SIDES:
            h, t, A, out = s.shoulder(side, sg); f = s.z(1., .88); N_ = (out * .72 + UP * .70).normalized(); O = h + out * .012 + UP * .004; dome('shoulder_base', O, N_, FR, .100 * f, .108 * f, .056 * f, s.m, .007, 8, 4).data.set_sharp_from_angle(angle=math.radians(8)); D = (UP * .92 + out * .30 + FR * .16).normalized()
            for dx, dy, L in ((-.026, .034, .058), (-.030, -.040, .078), (.034, -.008, .118), (.044, -.082, .088), (.040, .066, .072)): b_ = O + (out * dx + FR * dy) * f + UP * .012 * f; s.column('column', b_, b_ + D * L * f, .043 * f, s.m, ch=.010)
            shell('arm_plate', [s.armring(side, k, .023, 2., 8) for k in (.14, .64)], s.m, .006, sharp=8)
    def gloves(s):
        for side, q in SIDES:
            s.gloveskin(side); shell('cuff', [s.fore(side, k, o, 2., 6) for k, o in ((.40, .030), (.97, .022))], s.m, .006, sharp=8); P_, n, ax = s.handframe(side, q, .42); slab('hand_plate', P_ + n * .006, ax.cross(n), ax, 'M -2.6,3.2 L 2.6,3.2 L 2.0,-2.6 L -.4,-3.8 L -2.2,-2.0', s.m, .006, curve=1.5)
    def legs(s):
        s.legskin(); w0 = s.waist; shell('hip_band', [s.hipring(w0 + .012, .020, 2.8, n=14), s.hipring(w0 - .046, .022, 2.8, n=14)], s.m, .006, sharp=8); fy = s.front_y(w0); slab('front_wedge', (0, fy - .014, w0 - .115), XX, UP, 'M -6.8,8.2 L 6.8,8.2 L 7.2,-5.4 L 1.4,-11.0 L -7.2,-7.0', s.m, .007, curve=1.)
        for side, sg in SIDES:
            shell('hip_plate', [s.leg(side, k, o, 2.4, s.outer(sg, 104), 6) for k, o in ((-.16, .030), (.32, .038))], s.m, .007, closed=False, sharp=8); shell('thigh_plate', [s.leg(side, k, .024, 2.4, (-14, 194), 7) for k in (.26, .55, .86)], s.m, .006, closed=False, sharp=8); s.straps(side, (.44, .70), 'umberleather')
            K, w, kn = s.knee(side); Z = lambda d, o, r=0.: [p + FR * r * max(0, 1 - abs(p.x - K.x) / (w * .9)) for p in boxy(s.level(side, kn.z + d), o, 2.4, 7, math.radians(-6), math.radians(186))]; shell('knee', [Z(.068, .016), Z(.004, .023, .018), Z(-.064, .016)], s.m, .007, closed=False, sharp=8); s.kneestrap(side, kn, 'umberleather')
    def boots(s):
        for side, q in SIDES:
            top = s.z(.335, .325); s.bootskin(side, top); cross, D, S_, d0, d1 = s.foot(side); s.D_ = D; shell('shin', [s.shinring(side, z, o, 2.4, (-10, 190), 7, .010) for z, o in ((top + .046, .024), (.130, .024))], s.m, .006, closed=False, sharp=8)
            C = lambda d, o, z: cross(d, o, z, n=6); R = [C(d1 - .165, .020, .045), C(d1 - .085, .018, .0165), C(d1 - .030, .016, .0165)]; e = s.toe(R[2]); R += [[p.lerp(e, k) + D * d for p in R[2]] for k, d in ((.34, .050), (.95, .058))]; shell('wedge_toe', R, s.m, .006, closed=False, sharp=8)

class Hollowglass(Late):
    """Plain blackened plate, uneven by design: the left shoulder is broken red glass, with one shard on the helm and splinters on the left cuff."""
    m = 'hollowglass'; shirt = glove = trousers = boot = 'sootcloth'
    def helmet(s):
        R = s.head(); T_ = s.top; brow = T_ - .078; cy = s.cy; shell('skull', [R(z, k, 0., 2.3, 32) for z, k in ((brow - .012, 1.0), (T_ - .042, .985), (T_ - .010, .85), (T_ + .012, .56), (T_ + .019, .22), (T_ + .020, .002))], s.m, .006, sharp=50); A = (math.radians(128), math.radians(412)); shell('neck_guard', [R(z, k, .003, 2.3, 26, *A) for z, k in ((T_ - s.z(.188, .178), 1.05), (T_ - .150, 1.0), (brow - .004, 1.0))], s.m, .006, closed=False)
        V = lambda z, k, o: R(z, k, o, 2.3, 23, math.radians(2), math.radians(178)); shell('visor_brow', [V(brow - .018, 1.0, .011), V(brow + .018, .99, .009)], s.m, .007, closed=False); shell('visor', [V(T_ - s.z(.202, .198), .78, .005), V(T_ - .165, 1.0, .010), V(brow - .036, 1.0, .013)], s.m, .006, closed=False); shell('visor_dark', [V(brow - .042, 1.0, .001), V(brow - .010, 1.0, .001)], 'hollowglass.dark', .002, closed=False)
        s.shard('helm_shard', (-s.rx * .15, cy - s.ry * .98, brow + .004), (.62, .34, .62), (-.55, -.25, .75), .175, .036, .017, seed=1); s.shard('helm_splinter', (s.rx * .72, cy - s.ry * .62, brow - .010), (.35, .75, .45), (0, -.4, 1), .105, .021, .012, seed=3)
    def torso(s):
        W = s.chest(); s.cloth(); w0 = s.waist; s.plates('breast', [w0 + .046 + (s.hi - w0 - .046) * k / 8 for k in range(9)], (.014, .014, .015, .017, .018, .018, .016, .015, .014), s.m, 2.8, (.002, .004, .006, .008, .009, .008, .005), .05); s.yoke(s.m, 2.5); cx, O_ = s.low_waist(w0, .018, 2.8, s.m); tube('wire_belt', [cx + v * 1.04 + UP * (w0 + .008) for v in O_], .0085, 'greyhide', 8)
        for side, sg in SIDES:
            O, N_, out, A, f = s.cap(side, sg, 1.12, h=.056); shell('arm_plate', [s.armring(side, k, .015) for k in (.12, .24, .36, .48, .62)], s.m, .006, sharp=50)
            if sg > 0:   # one glass shoulder: a large shard, two smaller, and the sagging metal lip that holds them
                B = O + N_ * .028 * f; s.shard('great_shard', B + (FR * .052 - out * .020) * f, out * .62 + UP * .62 - FR * .42, FR * .7 + UP * .5, .265 * f, .112 * f, .042 * f, skew=.15, seed=2); s.shard('shard', B + (FR * .060 + out * .034 - UP * .030) * f, out * .80 + UP * .10 + FR * .16, FR * .7 - UP * .5, .125 * f, .062 * f, .026 * f, seed=5); s.shard('shard', B + (FR * -.050 + out * .010) * f, out * .52 + UP * .30 - FR * .80, UP, .135 * f, .060 * f, .024 * f, seed=8)
                U = (FR - N_ * FR.dot(N_)).normalized(); V_ = N_.cross(U); tube('sagging_lip', [B + N_ * (.012 - .012 * math.sin(3 * a)) * f + (U * .070 * math.cos(a) + V_ * (.058 + .010 * math.sin(2 * a)) * math.sin(a)) * f for a in [j * TAU / 26 for j in range(26)]], .0105 * f, s.m, 7)
    def gloves(s):
        for side, q in SIDES:
            s.gloveskin(side); shell('cuff', [s.fore(side, k, o, 2.4) for k, o in ((.40, .020), (.66, .015), (.97, .012))], s.m, .006, sharp=50); P_, n, ax = s.handframe(side, q, .42); slab('hand_plate', P_ + n * .006, ax.cross(n), ax, 'M -2.6,3.0 L 2.6,3.0 L 2.2,-2.8 L -2.2,-2.8', s.m, .005, curve=2.3)
            if q > 0: h, t = s.b.B[side + 'ForeArm']; A = (t - h).normalized(); out = (Vector((q, 0, 0)) - A * q * A.x).normalized(); P0 = h.lerp(t, .92) + out * (max((p - h.lerp(t, .92)).dot(out) for p in s.fore(side, .92, .012)) - .004); s.shard('cuff_shard', P0, -A + out * .22, FR, .165, .038, .018, seed=4); s.shard('cuff_splinter', P0 + FR * .030 - out * .008 - A * .02, -A + out * .30 + FR * .25, FR * .4 + out, .100, .022, .012, seed=7)
    def legs(s):
        s.legskin(); w0 = s.waist; shell('hip_band', [s.hipring(w0 + .012, .014), s.hipring(w0 - .046, .016)], s.m, .006, sharp=50); slab('front_plate', (0, s.front_y(w0) - .008, w0 - .115), XX, UP, 'M -6.8,8.2 L 6.8,8.2 L 7.2,-8.6 L 2.0,-10.4 L -7.2,-6.8', s.m, .006, curve=1.)
        for side, sg in SIDES:
            shell('hip_plate', [s.leg(side, k, o, 2.4, s.outer(sg, 104)) for k, o in ((-.16, .018), (.06, .024), (.28, .027))], s.m, .006, closed=False, sharp=40); shell('thigh_plate', [s.leg(side, k, .012, 2.4, (-14, 194)) for k in (.24, .40, .56, .72, .86)], s.m, .006, closed=False, sharp=40); s.straps(side, (.42, .70), 'greyhide'); K, w, kn = s.knee(side); shell('knee', [boxy(s.level(side, kn.z + d), o, 2.3, 19, math.radians(-8), math.radians(188)) for d, o in ((.066, .011), (.026, .019), (-.022, .019), (-.064, .011))], s.m, .006, closed=False, sharp=40); s.kneestrap(side, kn, 'greyhide')
    def boots(s):
        for side, q in SIDES:
            top = s.z(.335, .325); s.bootskin(side, top); cross, D, S_, d0, d1 = s.foot(side); s.D_ = D; shell('shin', [s.shinring(side, z, o, 2.4, (-10, 190), 23) for z, o in ((top + .046, .015), (top - .04, .012), (.215, .011), (.130, .014))], s.m, .006, closed=False, sharp=40); s.toecap(cross, d1, .050, .013, .130)

class Deepwrought(Late):
    """Square blocks locked together, level and closed. The level shoulder blocks are the signature; one brass key sits on the chest."""
    m = 'deepwrought'; shirt = glove = trousers = boot = 'stonecloth'
    def helmet(s):
        R = s.head(); T_ = s.top; sl = T_ - .100; F = lambda z, k=1., o=.013, a=None: R(z, k, o, 7, 44) if a is None else R(z, k, o, 7, 33, math.radians(a[0]), math.radians(a[1])); shell('upper_block', [F(sl + .010), F(sl + .012, 1., .015), F(T_ + .006, 1., .015), F(T_ + .022, .90, .010), F(T_ + .024, .02, .0)], s.m, .008, sharp=24); shell('lower_block', [F(T_ - s.z(.202, .194), 1., .010), F(T_ - s.z(.196, .188), 1., .015), F(sl - .014, 1., .015), F(sl - .016)], s.m, .008, sharp=24)
        shell('slot_wall', [F(z, 1., .0125, (150, 390)) for z in (sl - .020, sl + .016)], s.m, .005, closed=False, sharp=24); shell('slot_dark', [F(z, 1., .003) for z in (sl - .024, sl + .020)], 'deepwrought.dark', .003)
        y = s.cy - s.ry - .015; s.block('lock', (0, y - .002, T_ - .032), XX, UP, .020, .038, .009, s.m, .005)
    def torso(s):
        W = s.chest(); s.cloth(); w0 = s.waist; o = s.plates('breast', [w0 + .046 + (s.hi - w0 - .046) * k / 7 for k in range(8)], (.021, .021, .021, .021, .021, .020, .018, .016), s.m, 4.2, th=.009, n=40); s.yoke(s.m, 3.6, th=.008, n=36); y = min(p.y for p in s.surf(o, [(x, s.arm - d) for x in (-.05, 0, .05) for d in (.03, .07, .11)], .0)); z = s.arm - .070; k = s.z(1., .86)
        slab('block_left', (0, y - .006, z), XX, UP, ' '.join(('M' if i == 0 else 'L') + f' {a*k},{b*k}' for i, (a, b) in enumerate(((.3, 6.6), (10.6, 6.6), (10.6, -6.6), (3.6, -6.6), (3.6, -2.4), (-3.2, -2.4), (-3.2, 2.2), (.3, 2.2)))), s.m, .011, bev=.006); slab('block_right', (0, y - .006, z), XX, UP, ' '.join(('M' if i == 0 else 'L') + f' {a*k},{b*k}' for i, (a, b) in enumerate(((-.3, 6.6), (-.3, 2.8), (-3.8, 2.8), (-3.8, -3.0), (3.0, -3.0), (3.0, -6.6), (-10.6, -6.6), (-10.6, 6.6)))), s.m, .011, bev=.006)
        s.block('brass_key', (.2 * k / 100, y - .018, z - .001), XX, UP, .0165 * k, .0165 * k, .007, 'brass', .004); s.block('ember_core', (.2 * k / 100, y - .025, z - .001), XX, UP, .0075 * k, .0075 * k, .003, 'ember', .0015)
        cx, O_ = s.band([w0 + .066 - .02 * i for i in range(7)], .025, 4.5, 40); at = lambda z, d: [cx + v + v.normalized() * d + UP * z for v in O_]; shell('waist_block', [at(w0 + .064, -.003), at(w0 + .058, .002), at(w0 + .010, .002), at(w0 + .004, -.003)], s.m, .008, sharp=24); shell('waist_block', [at(w0 + .002, -.001), at(w0 - .004, .005), at(w0 - .050, .005), at(w0 - .056, 0)], s.m, .008, sharp=24)
        for side, sg in SIDES:
            h, t, A, out = s.shoulder(side, sg); f = s.z(1., .88); O = h + out * .036 * f + UP * .030 * f; s.block('shoulder_block', O, XX, FR, .098 * f, .104 * f, .040 * f, s.m, .015); s.block('shoulder_lock', O + UP * .040 * f + out * .020 * f, XX, FR, .050 * f, .058 * f, .013 * f, s.m, .008); C = h.lerp(t, .30) + out * .006; shell('arm_block', [s.armring(side, k, o, 4.2, 28) for k, o in ((.12, .019), (.40, .019), (.62, .020))], s.m, .008, sharp=24)
    def gloves(s):
        for side, q in SIDES: s.gloveskin(side); shell('cuff', [s.fore(side, k, o, 5, 32) for k, o in ((.38, .017), (.41, .022), (.92, .020), (.96, .015))], s.m, .008, sharp=24); P_, n, ax = s.handframe(side, q, .42); s.block('hand_block', P_ + n * .008, ax.cross(n), ax, .028, .030, .006, s.m, .005)
    def legs(s):
        s.legskin(); w0 = s.waist; shell('hip_band', [s.hipring(w0 + .012, .016, 4), s.hipring(w0 - .046, .018, 4)], s.m, .007, sharp=30); s.block('front_block', (0, s.front_y(w0) - .012, w0 - .118), XX, UP, .072, .092, .008, s.m, .008)
        for side, sg in SIDES:
            shell('hip_block', [s.leg(side, k, o, 4.2, s.outer(sg, 98), 28) for k, o in ((-.15, .022), (-.13, .028), (.30, .032), (.32, .026))], s.m, .009, closed=False, sharp=24); shell('thigh_block', [s.leg(side, k, o, 4.2, (-8, 188), 28) for k, o in ((.35, .013), (.37, .019), (.84, .019), (.86, .013))], s.m, .008, closed=False, sharp=24); s.straps(side, (.46, .70), 'stonecloth'); K, w, kn = s.knee(side); s.block('knee_block', K + Vector((0, .006, 0)), XX, UP, w + .012, .062, .022, s.m, .012); s.kneestrap(side, kn, 'stonecloth')
    def boots(s):
        for side, q in SIDES:
            top = s.z(.335, .325); s.bootskin(side, top); cross, D, S_, d0, d1 = s.foot(side); s.D_ = D; shell('shin_block', [s.shinring(side, z, o, 4.4, (0, 359), 36) for z, o in ((top + .040, .014), (top + .034, .020), (.140, .020), (.134, .014))], s.m, .008, sharp=24); shell('foot_block', [cross(d1 - .165, .018, .045), cross(d1 - .062, .017, .0165)], s.m, .006, closed=False, sharp=24); R = [cross(d1 - .080, .021, .0165), cross(d1 - .010, .020, .0165)]; e = s.toe(R[1]); R += [[p.lerp(e, k) + D * d for p in R[1]] for k, d in ((.14, .030), (.95, .032))]; shell('toe_block', R, s.m, .006, closed=False, sharp=24)

class Dawnmetal(Late):
    """One continuous arc over a plain crown. Everything else is smooth, slim and quiet."""
    m = 'dawnmetal'; shirt = glove = trousers = boot = 'duskcloth'
    def helmet(s):
        R = s.head(); T_ = s.top; b_ = T_ - .066; cy = s.cy; shell('crown', [R(b_ + .088 * math.sin(q), max(.004, math.cos(q)) ** .80, .001, 2.1, 34) for q in [j * math.pi / 2 / 10 for j in range(11)]], s.m, .006, sharp=80); A = lambda w: (math.radians(90 + w), math.radians(450 - w)); shell('side_guard', [R(z, k, .0012, 2.1, 30, *A(w)) for z, k, w in ((T_ - s.z(.192, .180), 1.02, 56), (T_ - .150, 1.0, 46), (T_ - .110, 1.0, 40), (b_ + .003, 1.0, 34))], s.m, .006, closed=False, sharp=80)
        fin3('arc', [(0, cy - s.ry - .010, b_ - .004), (0, cy - s.ry * 1.05, T_ + .098), (0, cy + s.ry * 1.30, T_ + .110), (0, cy + s.ry + .030, T_ - .110)], (0, 0, 1), lambda t: .003 + .021 * math.sin(math.pi * t) ** .8, lambda t: .0035 + .008 * math.sin(math.pi * t), s.m, 34, .3)
    def torso(s):
        W = s.chest(); s.cloth(); w0 = s.waist; o = s.plates('breast', [w0 + .040 + (s.hi - w0 - .040) * k / 9 for k in range(10)], (.014, .014, .015, .016, .017, .018, .018, .017, .015, .014), s.m, 2.4, (.0, .002, .005, .008, .010, .010, .007, .003), .10); s.yoke(s.m, 2.3); s.low_waist(w0, .018, 2.4, s.m, sharp=80); k = s.z(1., .84)
        P = [(.115 * k * math.sin(a), s.arm - .165 * k + .150 * k * math.cos(a)) for a in [math.radians(-78 + 156 * j / 24) for j in range(25)]]; tube('inlaid_line', s.surf(o, P, .0012), .0036, 'innerlight', 6, False)
        for side, sg in SIDES: s.cap(side, sg, 1.10, h=.060, sq=2.); shell('arm_plate', [s.armring(side, k_, .014, 2.1) for k_ in (.10, .22, .34, .46, .58, .68)], s.m, .005, sharp=80)
    def gloves(s):
        for side, q in SIDES: s.gloveskin(side); shell('cuff', [s.fore(side, k, o, 2.1, 26) for k, o in ((.34, .017), (.50, .014), (.72, .012), (.97, .012))], s.m, .006, sharp=80); P_, n, ax = s.handframe(side, q, .42); slab('hand_plate', P_ + n * .006, ax.cross(n), ax, 'M 0,3.8 Q 2.8,3.0 2.4,0 Q 1.8,-2.8 0,-4.2 Q -1.8,-2.8 -2.4,0 Q -2.8,3.0 0,3.8', s.m, .0045, curve=2.2)
    def legs(s):
        s.legskin(); w0 = s.waist; shell('hip_band', [s.hipring(w0 + .012, .014), s.hipring(w0 - .046, .016)], s.m, .006, sharp=80); slab('front_panel', (0, s.front_y(w0) - .008, w0 - .125), XX, UP, 'M -6.8,9.0 L 6.8,9.0 L 7.4,-5.0 Q 4.6,-10.5 0,-11.0 Q -4.6,-10.5 -7.4,-5.0', s.m, .006, curve=1.)
        for side, sg in SIDES:
            shell('hip_plate', [s.leg(side, k, o, 2.2, s.outer(sg, 112), 24) for k, o in ((-.16, .017), (.02, .023), (.20, .026), (.40, .026))], s.m, .006, closed=False, sharp=80); shell('thigh_plate', [s.leg(side, k, .012, 2.2, (-14, 194)) for k in (.24, .38, .52, .66, .78, .88)], s.m, .006, closed=False, sharp=80); s.straps(side, (.46, .70), 'ivory'); K, w, kn = s.knee(side); shell('knee', [boxy(s.level(side, kn.z + d), o, 2.1, 21, math.radians(-10), math.radians(190)) for d, o in ((.070, .010), (.040, .016), (0, .019), (-.040, .016), (-.070, .010))], s.m, .006, closed=False, sharp=80); s.kneestrap(side, kn, 'ivory')
    def boots(s):
        for side, q in SIDES: top = s.z(.335, .325); s.bootskin(side, top); cross, D, S_, d0, d1 = s.foot(side); s.D_ = D; shell('shin', [s.shinring(side, z, o, 2.2, (-10, 190), 25) for z, o in ((top + .070, .014), (top, .012), (.240, .011), (.180, .011), (.125, .014))], s.m, .006, closed=False, sharp=80); s.toecap(cross, d1, .058, .016, .150)

SETS.update(ashsteel=Ashsteel, hollowglass=Hollowglass, deepwrought=Deepwrought, dawnmetal=Dawnmetal)
if __name__ == '__main__': run()
