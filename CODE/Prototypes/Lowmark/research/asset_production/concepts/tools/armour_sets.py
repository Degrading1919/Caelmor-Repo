"""Metal armour sets after Iron. Each metal has its own outline; shoulder caps and hip plates are separate rigid pieces with wide overlap."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from armour import *
RAMPS.update({'mosscloth': ('#1d2a22', '#3a4f3f', '#55705a', '#86a088'), 'naturalwool': ('#4a4030', '#85765a', '#b0a07c', '#d9ccaa'), 'navycloth': ('#10151e', '#222c3d', '#33415a', '#5f7190'), 'slate': ('#161b23', '#2c343f', '#434d5a', '#6d7885'), 'tanhide': ('#2c1b10', '#5e3f27', '#855c3a', '#b3875c')})
UP = Vector((0, 0, 1)); XX = Vector((1, 0, 0)); FR = Vector((0, -1, 0))
def tube(name, P, r, m, n=8, closed=True):
    """Rolled rim or cord along a 3D line."""
    k = len(P); R = []
    for i, p in enumerate(P):
        a, b = P[(i - 1) % k] if closed or i else p, P[(i + 1) % k] if closed or i < k - 1 else p; d = (b - a).normalized(); u = d.orthogonal().normalized() if abs(d.z) > .9 else d.cross(UP).normalized(); w = d.cross(u); R.append([p + (u * math.cos(q) + w * math.sin(q)) * r for q in [j * TAU / n for j in range(n)]])
    return loft(name, R, m, 60, closed=closed)
def fin3(name, P, W, w, th, m, n=14, k=.5, ridge=False):
    """Swept, tapering fin along a 3D curve. W is the width direction; w(t) and th(t) are half sizes."""
    R = []; W = Vector(W).normalized(); f = lambda t: sum((Vector(p) * c for p, c in zip(P, ((1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t ** 3))), Vector())
    for i in range(n):
        t = i / (n - 1); c = f(t); d = (f(min(1, t + .01)) - f(max(0, t - .01))).normalized(); q = (W - d * W.dot(d)).normalized(); N_ = d.cross(q); a, b = max(w(t), .0009), max(th(t), .0009); e = min(.0014, b * .6)
        S = [(a, -e), (0, -b), (-a, -e), (-a, e), (0, b), (a, e)] if ridge else [(a, -e), (a * k, -b), (-a * k, -b), (-a, -e), (-a, e), (-a * k, b), (a * k, b), (a, e)]; R.append([c + q * x + N_ * y for x, y in S])
    return loft(name, R, m, 24)
def dome(name, O, N_, U, ru, rv, h, m, th=.006, n=22, steps=5, a0=0., a1=TAU, low=0., sq=2.):
    """Rounded cap: rim radii ru (along U) and rv, height h along N_."""
    N_ = Vector(N_).normalized(); U = (Vector(U) - N_ * Vector(U).dot(N_)).normalized(); V_ = N_.cross(U); full = a1 - a0 > TAU - 1e-6; R = []
    for i in range(steps):
        q = low + (math.pi / 2 * .9995 - low) * i / (steps - 1); R.append([O + N_ * h * math.sin(q) + (U * ru * math.copysign(abs(math.cos(a)) ** (2 / sq), math.cos(a)) + V_ * rv * math.copysign(abs(math.sin(a)) ** (2 / sq), math.sin(a))) * math.cos(q) for a in [a0 + (a1 - a0) * j / (n if full else n - 1) for j in range(n)]])
    return shell(name, R, m, th, closed=full, sharp=50)

class Worn(Iron):
    """Shared measuring and cloth for the later sets."""
    shirt, glove, trousers, boot = 'naturalwool', 'softhide', 'darkhide', 'darkhide'
    def clear(s, R, o, cap=.045):
        """Push ring points out until they stand at least o metres off the skin, measured from the ring's own centre."""
        if not hasattr(s.b, 'tree'): from mathutils.bvhtree import BVHTree; s.b.tree = BVHTree.FromPolygons(s.b.V, s.b.F)
        shut = (R[0] - R[-1]).length < .08; C = sum(R, Vector()) / len(R) if shut else (R[0] + R[-1]) / 2; n = len(R); D = [(p - C).normalized() for p in R]; need = []
        for p, d in zip(R, D):
            hit = s.b.tree.ray_cast(C, d); g = (hit[3] or 0) + o - (p - C).length; need.append(max(0., min(g, 2 * cap - g)))   # fades out past the cap, so an arm or leg in the way leaves no crease
        raw = need[:]; at = lambda q, i: q[i % n] if shut else q[max(0, min(n - 1, i))]
        for _ in range(4): need = [max(raw[i], (at(need, i - 1) + need[i] + at(need, i + 1)) / 3) for i in range(n)]   # ease the push into its neighbours, so no single point spikes
        return [p + d * g for p, d, g in zip(R, D, need)]
    def band(s, zs, o, sq=2.8, n=32, lim=.2):
        """One outline that clears the waist at every height in zs. Bands stacked on it cannot cut through each other."""
        L = [s.clear(boxy(s.W(z, lim), o, sq, n), o) for z in zs]; cx = sum((sum((Vector((p.x, p.y, 0)) for p in R), Vector()) / n for R in L), Vector()) / len(L)
        return cx, [max(((Vector((R[i].x, R[i].y, 0)) - cx) for R in L), key=lambda v: v.length) for i in range(n)]
    def ridge(s, R, amt, w): return [p + FR * amt * max(0, 1 - abs(p.x) / w) if p.y < sum(v.y for v in R) / len(R) else p for p in R]
    def plates(s, name, zs, os, m, sq=2.6, amt=(0,), w=.085, th=.007, lim=None, n=32):
        """Fitted torso plate: neighbouring sections are averaged so the profile runs in one sweep."""
        q = [s.W(z, lim) for z in zs]; q = [(*c[:3], tuple((q[max(0, i - 1)][3][j] + 2 * c[3][j] + q[min(len(q) - 1, i + 1)][3][j]) / 4 for j in range(4))) for i, c in enumerate(q)]
        return shell(name, [s.ridge(s.clear(boxy(c, o, sq, n), max(o, .019)), a, w) for c, o, a in zip(q, os, list(amt) + [amt[-1]] * len(q))], m, th, sharp=38)
    def head(s):
        b = s.b; top = b.H; Q = [b.V[i] for i in b.group('Head') if b.V[i].z > top - .10]; ya, yb = min(v.y for v in Q), max(v.y for v in Q); s.top, s.cy = top, (ya + yb) / 2; s.rx, s.ry = max(abs(v.x) for v in Q) + .010, (yb - ya) / 2 + .011
        return lambda z, k=1., o=0., sq=2.2, n=26, a0=0., a1=TAU, dy=0.: boxy((Vector((0, s.cy + dy, z)), XX, FR, (-s.rx * k, s.rx * k, -s.ry * k, s.ry * k)), o, sq, n, a0, a1)
    def chest(s):
        b = s.b; s.waist, s.neck = s.z(1.014, 1.061), s.z(1.521, 1.439); s.arm = b.B['LeftArm'][0].z; ids = b.group('Hips', 'Spine', 'LeftShoulder', 'RightShoulder', 'Neck'); s.lim = s.z(.172, .140); s.hi = s.arm + .022
        def W(z, lim=None): c = b.section(Vector((0, .03, z)), Vector((0, .03, z + 1)), 0, ids, .018); l = lim or s.lim; return (c[0], c[1], c[2], (max(c[3][0], -l), min(c[3][1], l), c[3][2], c[3][3]))
        s.W = W; return W
    def toe(s, R): e = sum(R, Vector()) / len(R); return Vector((e.x, e.y, R[0].z))   # toes close toward the sole, not toward mid height
    def under(s, name, m, off, reach=.085, low=None, high=-.020, grow=None):
        """Body-shaped layer over the trunk and shoulder tops, so no shirt shows through the plates above it."""
        b = s.b; lo = s.waist - .10 if low is None else low
        b.skin(name, m, lambda v, g: lo < v.z < s.neck + high and 'ForeArm' not in g and 'Hand' not in g and g != 'Head' and not ('Arm' in g and any((v - b.B[S_ + 'Arm'][0]).dot((b.B[S_ + 'Arm'][1] - b.B[S_ + 'Arm'][0]).normalized()) > reach for S_ in ('Left', 'Right') if g.startswith(S_))), off, grow=grow)
    def cloth(s, low=0.):
        b = s.b; b.skin('shirt', s.shirt, lambda v, g: v.z > s.waist - .10 and v.z < s.neck - .004 and 'Hand' not in g and g != 'Head' and not ('ForeArm' in g and v.z < s.z(.985, .985)), .007)
    def yoke(s, m, sq=2.6, o=.015, th=.006, collar=True, wd=None, name='yoke', n=28, sharp=40):
        q = s.W(s.hi); wid, d0, d1 = wd or q[3][1], q[3][2], q[3][3]; ny = .052 if not s.f else .034; nk = s.z(.072, .062)
        L = [(s.hi - .004, .99, .97, 0.), (s.hi + .030, .82, .86, .3), (s.neck - .058, .56, .74, .7), (s.neck - .034, .42, .62, 1.)]
        L = [tuple(p + (q - p) * k / 3 for p, q in zip(a, b)) for a, b in zip(L, L[1:]) for k in range(3)] + [L[-1]]   # close rings follow the slope of the shoulder
        shell(name, [s.clear(boxy((Vector((0, .03 + (ny - .03) * u, z)), XX, FR, (-wid * a, wid * a, d0 * d, d1 * d)), o, sq, n), .017, .05) for z, a, d, u in L], m, th, sharp=sharp)
        s.ny, s.nk = ny, nk
        for side, sg in SIDES:   # a fitted strip over the shoulder slope, tucked under yoke and cap
            h_ = s.b.B[side + 'Arm'][0]; R = []
            for i in range(6):
                x = nk * 1.28 + (abs(h_.x) + .030 - nk * 1.28) * i / 5; row = []
                for j in range(13):
                    a = math.radians(-62 + 124 * j / 12); d = Vector((0, math.sin(a), math.cos(a))); c = Vector((sg * x, h_.y + (ny - h_.y) * (1 - i / 5) * .6, h_.z - .02)); q = s.b.tree.ray_cast(c + d * .22, -d)[0]; row.append((q or c + d * .07) + d * .0165)
                R.append(row)
            for _ in range(1): R = [[(R[max(0, i - 1)][j] + R[i][j] * 2 + R[min(5, i + 1)][j]) / 4 for j in range(13)] for i in range(6)]
            shell('shoulder_strip', R, m, .004, closed=False, sharp=50)
        if collar: shell('collar', [boxy((Vector((0, ny - .012 * (z > s.neck - .02), z)), XX, FR, (-nk * k, nk * k, -nk * k * .95, nk * k * .95)), .012, 2.2, 24) for z, k in ((s.neck - .044, 1.10), (s.neck + s.z(-.018, .012), s.z(.96, 1.0)))], m, .006)
    def shoulder(s, side, q): h, t = s.b.B[side + 'Arm']; return h, t, (t - h).normalized(), Vector((q, 0, 0))
    def armring(s, side, t, o, sq=2.3, n=22): h, e = s.b.B[side + 'Arm']; return s.clear(boxy(s.b.section(h, e, t, s.b.group(side + 'Arm'), .02), o, sq, n), max(o, .012))
    def belt(s, m='softhide', buckle=None):
        cx, O_ = s.band([s.waist + .014 - .012 * i for i in range(5)], .023); shell('belt', [[cx + v + UP * z for v in O_] for z in (s.waist + .010, s.waist - .032)], m, .008); return min((cx + v).y for v in O_) - .006
    def fore(s, side, k, o, sq=2.3, n=22, a0=0., a1=TAU): h, t = s.b.B[side + 'ForeArm']; return s.clear(boxy(s.b.section(h, t, k, s.b.group(side + 'ForeArm'), .018), o, sq, n, a0, a1), max(o, .011))
    def handframe(s, side, q, k=.52):
        b = s.b; hh, ht = b.B[side + 'Hand']; ax = (hh - ht).normalized(); hs = b.section(hh, ht, k, b.group(side + 'Hand'), .02); n = (Vector((q, 0, 0)) - ax * q * ax.x).normalized(); r = max([(v - hs[0]).dot(n) for v in [b.V[i] for i in b.group(side + 'Hand')] if abs((v - hs[0]).dot(ax)) < .02] + [0]); return hs[0] + n * r, n, ax
    def gloveskin(s, side): s.b.skin('glove', s.glove, lambda v, g: g.startswith(side + 'Hand') or (g == side + 'ForeArm' and v.z < s.z(1.0, 1.02)), .004)
    def legskin(s): s.waist = s.z(1.014, 1.061); s.b.skin('trousers', s.trousers, lambda v, g: ('Leg' in g or g in ('Hips', 'Spine')) and v.z < s.waist + .012 and v.z > .15, .008); s.hid = s.b.group('Hips', 'Spine', 'LeftUpLeg', 'RightUpLeg')
    def hipring(s, z, o, sq=2.8, a0=0., a1=TAU, n=30): return s.clear(boxy(s.b.section(Vector((0, .02, z)), Vector((0, .02, z + 1)), 0, s.hid, .015), o, sq, n, a0, a1), max(o, .014))
    def leg(s, side, k, o, sq=2.4, a=(-34, 214), n=22):
        h, t = s.b.B[side + 'UpLeg']; c = s.b.section(h, t, k, s.b.group(side + 'UpLeg'), .02); full = s.clear(boxy(c, o, sq, 72), max(o, .013), .03); F = [boxy(c, o, sq, n, math.radians(a[0]), math.radians(a[1])), boxy(c, o, sq, 72)]
        return [p + (min(zip(F[1], full), key=lambda q: (q[0] - p).length)[1] - min(F[1], key=lambda q: (q - p).length)) for p in F[0]]
    def level(s, side, z, *names):
        b = s.b; h, t = b.B[side + 'Leg']; p = h.lerp(t, (h.z - z) / (h.z - t.z)); p = Vector((p.x, p.y, z)); return b.section(p, p + UP, 0, b.group(*[side + n for n in names or ('Leg', 'UpLeg')]), .016)
    def knee(s, side): kn = s.b.B[side + 'Leg'][0]; c = s.level(side, kn.z); return Vector((c[0].x + (c[3][0] + c[3][1]) / 2, c[0].y - c[3][3], kn.z)), (c[3][1] - c[3][0]) / 2, kn
    def outer(s, sg, w=112): return (-34, w) if sg > 0 else (180 - w, 214)
    def straps(s, side, ks, m='softhide', o=.0088):
        for k in ks: shell('strap', [s.leg(side, k + e, o, 3, (200, 340), 14) for e in (0, .06)], m, .003, closed=False)
    def shinring(s, side, z, o, sq=2.4, a=(-10, 190), n=20, ridge=0.):
        c = s.level(side, z, 'Leg', 'Foot'); P = s.clear(boxy(c, o, sq, n, math.radians(a[0]), math.radians(a[1])), max(o, .0125), .02); mx = c[0].x + (c[3][0] + c[3][1]) / 2; w = (c[3][1] - c[3][0]) / 2; return [p + FR * ridge * max(0, 1 - abs(p.x - mx) / (w * .55)) if p.y < c[0].y else p for p in P]
    def foot(s, side):
        b = s.b; fid = b.group(side + 'Foot', side + 'Toe'); pts = [b.V[i] for i in fid]; ft, tt = b.B[side + 'Foot'][0], b.B[side + 'ToeBase'][1]; D = Vector((tt.x - ft.x, tt.y - ft.y, 0)).normalized(); S_ = Vector((-D.y, D.x, 0)); d1, d0 = max(p.dot(D) for p in pts), min(p.dot(D) for p in pts)
        def cross(dd, o, zlow, n=9, k=1., lift=0.):
            P = [p for p in pts if abs(p.dot(D) - dd) < .02] or pts; a, e = min(p.dot(S_) for p in P), max(p.dot(S_) for p in P); zt = min(max(p.z for p in P), .125) + o + lift; m_, r = (a + e) / 2, ((e - a) / 2 + o) * k; return [D * dd + S_ * (m_ - r * math.copysign(abs(math.cos(q)) ** .62, math.cos(q))) + UP * (zlow + (zt - zlow) * abs(math.sin(q)) ** .62) for q in [math.pi * j / (n - 1) for j in range(n)]]
        sole = []
        for dd in (d0 - .003, d0 + .03, d0 + .10, d1 - .08, d1 - .02, d1 + .006):
            P = [p for p in pts if abs(p.dot(D) - max(d0 + .01, min(d1 - .015, dd))) < .025 and p.z < .06] or pts; a, e = min(p.dot(S_) for p in P) - .006, max(p.dot(S_) for p in P) + .006; k = .72 if dd > d1 else 1; m_ = (a + e) / 2; a, e = m_ + (a - m_) * k, m_ + (e - m_) * k; sole.append([D * dd + S_ * a, D * dd + S_ * e, D * dd + S_ * e + UP * .016, D * dd + S_ * a + UP * .016])
        loft('sole', sole, s.boot, 30); return cross, D, S_, d0, d1
    def bootskin(s, side, top): s.b.skin('boot', s.boot, lambda v, g: g.startswith((side + 'Foot', side + 'Toe')) or (g == side + 'Leg' and v.z < top), .007)

class Copper(Worn):
    """Round cap with a rolled brim; one dished disc strapped over a leather jerkin; round shoulder, hip and knee cups; curved cuffs; copper toes."""
    m = 'copper'; shirt = 'mosscloth'; glove = 'tanhide'; trousers = 'darkhide'; boot = 'softhide'
    def helmet(s):
        R = s.head(); brow = s.top - .066; shell('cap', [R(brow + .094 * math.sin(q), max(.03, math.cos(q)) ** .82) for q in [j * math.pi / 2 / 7 for j in range(8)]], s.m, .006, sharp=60)
        tube('rolled_brim', R(brow - .001, 1., .008, n=34), .0095, s.m, 8); dome('knob', Vector((0, s.cy, s.top + .024)), UP, XX, .021, .021, .016, s.m, .004, 14, 4)
        A = (math.radians(128), math.radians(412)); shell('hide_flap', [R(z, k, .004, 2.4, 24, *A) for z, k in ((s.top - s.z(.186, .176), .98), (s.top - .14, .985), (brow - .004, .985))], 'tanhide', .006, closed=False, sharp=60)
        for q in (-1, 1): stud(Vector((q * (s.rx + .007), s.cy - .015, s.top - .150)), Vector((q, 0, 0)), 'copper', .013, .007)
    def disc(s, C, N_, r, dish=.020, boss=.3, tilt=XX, rim=.0075):
        N_ = N_.normalized(); dome('disc', C, N_, tilt, r, r, dish, s.m, .005, 30, 5); U = N_.cross(tilt).normalized(); T_ = U.cross(N_); tube('rolled_rim', [C + (T_ * math.cos(a) + U * math.sin(a)) * r for a in [j * TAU / 30 for j in range(30)]], rim, s.m)
        if boss: dome('boss', C + N_ * dish * .86, N_, tilt, r * boss, r * boss, dish * .85, s.m, .004, 18, 5)
    def torso(s):
        W = s.chest(); b = s.b; s.cloth(); w0 = s.waist
        s.under('jerkin', 'tanhide', .013, grow=lambda v: .006 * max(0, (w0 + .02 - v.z) / .1))
        z = s.z(1.335, 1.268); c = W(z, .3); r = s.z(.112, .092); y = c[0].y - max(W(z + d, .3)[3][3] for d in (-.06, 0, .06)) - .017; C = Vector((0, y, z)); s.disc(C, Vector((0, -1, .06)), r, .024, .34)
        for q in (-1, 1):   # straps from the disc over the shoulders and round the ribs
            for h, dz in ((.74, .067), (.74, -.067)): 
                p = C + Vector((q * r * .74, .006, dz / .067 * r * .67)); e = Vector((q * s.z(.128, .112), c[0].y - .012, s.neck - .048)) if dz > 0 else Vector((q * s.z(.178, .140), c[0].y - .02, z - s.z(.135, .115)))
                mid = (p + e) / 2 + FR * (.030 if dz > 0 else .034); W_ = (e - p).cross(FR).normalized(); fin3('strap', [p, p.lerp(mid, .7), e.lerp(mid, .6), e], W_, lambda t: .0135, lambda t: .0035, 'rawhide', 10, .8)
            for a in (.9, -.9): P_ = C + Vector((q * math.cos(.74) * r * .84, -.012, a / .9 * math.sin(.74) * r * .84)); [tube('lash', [P_ + Vector((-.013, 0, -.013 * e_)), P_ + Vector((0, -.006, 0)), P_ + Vector((.013, 0, .013 * e_))], .0032, 'rawhide', 6, False) for e_ in (-1, 1)]
        f = s.belt('softhide'); s.disc(Vector((0, f, w0 - .011)), FR, .032, .009, 0, rim=.0045)
        for side, q in SIDES:
            h, t, A, out = s.shoulder(side, q); N_ = (out * .86 + UP * .62 + FR * .05).normalized(); s.capO = h + out * .010 + UP * .002; dome('shoulder_cup', s.capO, N_, FR, s.z(.088, .078), s.z(.100, .088), s.z(.070, .062), s.m, .006, 26, 6)
            U = (FR - N_ * FR.dot(N_)).normalized(); V_ = N_.cross(U); tube('cup_rim', [s.capO + U * s.z(.088, .078) * math.cos(a) + V_ * s.z(.100, .088) * math.sin(a) for a in [j * TAU / 28 for j in range(28)]], .0075, s.m)
            shell('arm_hide', [s.armring(side, .10, .019), s.armring(side, .52, .012)], 'tanhide', .006, sharp=60)
    def gloves(s):
        for side, q in SIDES:
            s.gloveskin(side); shell('cuff', [s.fore(side, .40, .024), s.fore(side, .60, .016), s.fore(side, .97, .011)], s.m, .006, sharp=60); tube('cuff_roll', s.fore(side, .40, .024, n=26), .0072, s.m)
            for k in (.62, .82): tube('cuff_tie', s.fore(side, k, .0155 if k < .7 else .0135, n=22), .0040, 'rawhide', 6)
            P_, n, ax = s.handframe(side, q); s.disc(P_ + n * .004, n, .028, .009, 0, ax, .0042)
    def legs(s):
        s.legskin(); b = s.b; w0 = s.waist; shell('hip_hide', [s.hipring(w0 + .012, .015), s.hipring(w0 - .045, .015), s.hipring(w0 - .10, .019)], 'tanhide', .006, sharp=60)
        for side, sg in SIDES:
            shell('hide_skirt', [s.leg(side, -.10, .020, a=(-70, 128) if sg > 0 else (52, 250)), s.leg(side, .34, .030, a=(-66, 122) if sg > 0 else (58, 246))], 'tanhide', .006, closed=False, sharp=60)
            c = s.leg(side, .10, .030, a=(18, 19) if sg > 0 else (161, 162), n=2)[0]; s.disc(c, Vector((sg, -.42, .10)), s.z(.070, .064), .020, .34, UP, .0065)
            for z in (.52, .66): tube('thigh_tie', s.leg(side, z, .012, a=(0, 359), n=22), .0042, 'rawhide', 6)
            K, w, kn = s.knee(side); N_ = Vector((0, -1, .05)).normalized(); dome('knee_cup', K + Vector((0, .024, .004)), N_, XX, w + .016, w + .026, .052, s.m, .006, 24, 6); tube('knee_rim', [K + Vector((0, .024, .004)) + XX * (w + .016) * math.cos(a) + N_.cross(XX) * (w + .026) * math.sin(a) for a in [j * TAU / 26 for j in range(26)]], .0065, s.m)
            for dz in (-.040, .040): shell('knee_strap', [boxy(s.level(side, kn.z + dz + e), .0105, 2.4, 16, math.radians(170), math.radians(370)) for e in (-.010, .010)], 'rawhide', .003, closed=False)
    def boots(s):
        for side, q in SIDES:
            top = s.z(.335, .325); s.bootskin(side, top); cross, D, S_, d0, d1 = s.foot(side)
            shell('boot_fold', [s.shinring(side, top + .012, .022, a=(0, 359)), s.shinring(side, top - .040, .017, a=(0, 359))], 'tanhide', .006, sharp=60)
            for z in (.225, .155): tube('boot_tie', s.shinring(side, z, .010, a=(0, 359)), .0040, 'rawhide', 6)
            R = [cross(d1 - .075, .010, .014), cross(d1 - .050, .011, .014), cross(d1 - .030, .010, .014)]; R += [[p.lerp(s.toe(R[2]), k) + D * d for p in R[2]] for k, d in ((.10, .030), (.40, .046), (.93, .052))]; shell('toe_cup', R, s.m, .005, closed=False, sharp=60); tube('toe_roll', cross(d1 - .076, .011, .014), .0058, s.m, 8, False)

class Steel(Worn):
    """Fitted, straight and exact: ridged visor helm, tapered breastplate, three even shoulder lames, slim plates with ridged shins."""
    m = 'steel'; shirt = 'navycloth'; glove = 'navyleather'; trousers = 'navycloth'; boot = 'darkhide'
    def helmet(s):
        R = s.head(); T_ = s.top; brow = T_ - .078; rg = lambda P_, a=.010: [p + (p - Vector((0, s.cy, p.z))).normalized() * a * max(0, 1 - abs(p.x) / .020) for p in P_]
        shell('skull', [rg(R(z, k, 0., 2.3, 32)) for z, k in ((brow - .012, 1.0), (T_ - .045, .985), (T_ - .014, .85), (T_ + .010, .58), (T_ + .021, .24), (T_ + .023, .002))], s.m, .006, sharp=34)
        A = (math.radians(122), math.radians(418)); shell('neck_guard', [R(z, k, .003, 2.3, 26, *A) for z, k in ((T_ - s.z(.186, .176), 1.06), (T_ - .150, .99), (brow - .004, 1.0))], s.m, .006, closed=False)
        stud(Vector((0, s.cy, T_ + .0215)), UP, s.m, .011, .005)
        # visor: two smooth plates meeting at the ridge, a straight eye slit between
        V = lambda z, k, o, a=(8, 172), rd=.014: s.ridge(R(z, k, o, 2.2, 21, math.radians(a[0]), math.radians(a[1])), rd, .055)
        shell('visor_brow', [V(brow - .014, 1.0, .008), V(brow + .012, 1.0, .008), V(brow + .022, .975, .006)], s.m, .006, closed=False); shell('visor', [V(T_ - s.z(.196, .194), .80, .004, rd=.010), V(T_ - .156, .97, .008, rd=.018), V(brow - .034, 1.0, .010, rd=.018)], s.m, .006, closed=False)
        shell('visor_dark', [V(brow - .040, 1.0, .001), V(brow - .008, 1.0, .001)], 'steel.dark', .002, closed=False)
        for q in (-1, 1): stud(Vector((q * (s.rx + .010), s.cy - .012, brow - .018)), Vector((q, 0, 0)), 'brass', .010); [slab('breath', (q * .026, s.cy - s.ry - s.z(.016, .016) + .003, T_ - .150 - i * .014), (1, q * .30, 0), UP, 'M -1.1,.22 L 1.1,.22 L 1.1,-.22 L -1.1,-.22', 'steel.dark', .003) for i in range(2)]
    def torso(s):
        W = s.chest(); s.cloth(); w0 = s.waist; s.plates('breast', [w0 + .052 + (s.hi - w0 - .052) * k for k in (0, .17, .34, .51, .67, .84, 1.)], (.013, .013, .015, .017, .018, .017, .013), s.m, 3.0, (.006, .010, .015, .019, .020, .014, .004))
        cx, O_ = s.band([w0 + .066 - .02 * i for i in range(7)], .017)
        for i in range(3): shell('fauld', [s.ridge([cx + v + v.normalized() * (.0045 * i + d) + UP * z for v in O_], .006, .07) for z, d in ((w0 + .066 - .032 * i, 0), (w0 + .026 - .032 * i, .003))], s.m, .004, sharp=36)
        z = s.arm - .055; c = W(z); y = c[0].y - c[3][3] - .040
        for sg in (-1, 1): slab('chevron', (sg * .034, y + .010, z), (1, sg * .16, 0), (0, .10, 1), f'M {-sg * 3.4},-1.6 L {sg * 3.4},1.6 L {sg * 3.4},3.4 L {-sg * 3.4},.2', 'enamel', .0022, bev=.0006)
        s.yoke(s.m, 2.5); 
        for side, sg in SIDES:
            h, t, A, out = s.shoulder(side, sg); L = (t - h).length
            f = s.z(1., .88); N0 = (out * .74 + UP * .66).normalized(); dome('shoulder_cap', h + out * .008 + UP * .006, N0, FR, .088 * f, .098 * f, .064 * f, s.m, .006, 26, 6, sq=2.4)
            for i, (k, ru, rv, hh) in ((1, (.20, .083, .072, .054)), (2, (.36, .078, .066, .044))):
                f = s.z(1., .88); N_ = (out * (.72 + .10 * i) + UP * (.68 - .16 * i)).normalized(); O = h + A * L * k + UP * .012 * (1 - i) + out * (.002 + .004 * i); U = (FR - N_ * FR.dot(N_)).normalized(); V_ = N_.cross(U) * sg; R = []
                for a in [math.radians(-8 + 196 * j / 20) for j in range(21)]:   # each lame is an arched band over the arm
                    e = U * ru * f * math.cos(a) + N_ * (hh * f * math.sin(a) + .008); R.append(e)
                w = rv * f; shell('lame', [[O + e * (.90 if i == 0 else .97) - A * w * .52 for e in R], [O + e * 1.0 - A * w * .1 for e in R], [O + e * 1.03 + A * w * .56 for e in R]][::1], s.m, .006, closed=False, sharp=36)
            stud(h + out * .008 + UP * .006 + N0 * .066 * f, N0, 'brass', .009); shell('arm_plate', [s.armring(side, k, .015) for k in (.34, .45, .56, .67, .78)], s.m, .005, sharp=40)
    def gloves(s):
        for side, q in SIDES:
            s.gloveskin(side)
            for i, (a, b_) in enumerate(((.36, .62), (.56, .80), (.74, .98))): shell('band', [s.fore(side, a, .021 - .003 * i), s.fore(side, b_, .0165 - .003 * i)], s.m, .005, sharp=40)
            for k in (.16, .50): P_, n, ax = s.handframe(side, q, k); slab('hand_plate', P_ + n * (.007 - .002 * (k > .3)), ax.cross(n), ax, 'M -2.9,2.6 L 2.9,2.6 L 2.7,-1.6 L 0,-3.0 L -2.7,-1.6', s.m, .0045, curve=2.4)
    def legs(s):
        s.legskin(); w0 = s.waist; shell('hip_band', [s.hipring(w0 + .012, .015), s.hipring(w0 - .048, .016)], s.m, .006, sharp=40); fy = min(p.y for z in (w0 - .06, w0 - .12) for p in s.hipring(z, .014)); slab('front_plate', (0, fy - .010, w0 - .115), XX, UP, 'M -5.6,8.0 L 5.6,8.0 L 5.0,-3.2 L 0,-9.0 L -5.0,-3.2', s.m, .0055, curve=1.1); slab('front_chevron', (0, fy - .0165, w0 - .112), XX, UP, 'M -3.0,-.4 L 0,-3.8 L 3.0,-.4 L 3.0,1.4 L 0,-2.0 L -3.0,1.4', 'enamel', .0015, bev=.0004)
        for side, sg in SIDES:
            a = s.outer(sg, 104); shell('hip_plate', [s.leg(side, -.16, .018, 2.4, a), s.leg(side, .10, .024, 2.4, a)], s.m, .006, closed=False, sharp=36); a = s.outer(sg, 98); shell('hip_plate_low', [s.leg(side, .04, .0195, 2.4, a), s.leg(side, .28, .024, 2.4, a)], s.m, .006, closed=False, sharp=36)
            def TR(k, o, rd):
                P_ = s.leg(side, k, o, 2.4, (-20, 200), 23); mx = sum(p.x for p in P_) / len(P_); w = (max(p.x for p in P_) - min(p.x for p in P_)) / 2; return [p + FR * rd * max(0, 1 - abs(p.x - mx) / (w * .5)) for p in P_]
            shell('thigh_plate', [TR(.20, .011, .004), TR(.32, .012, .006), TR(.44, .012, .008), TR(.58, .012, .008), TR(.72, .011, .007), TR(.86, .010, .006)], s.m, .006, closed=False, sharp=34); s.straps(side, (.36, .66), 'navyleather')
            K, w, kn = s.knee(side); O = lambda dz, o, rd: (lambda P_, c: [p + FR * rd * max(0, 1 - abs(p.x - c) / (w * .8)) for p in P_])(boxy(s.level(side, kn.z + dz), o, 2.3, 19, math.radians(-12), math.radians(192)), K.x)
            shell('knee', [O(.070, .010, .002), O(.034, .017, .012), O(.0, .020, .020), O(-.034, .017, .012), O(-.066, .010, .002)], s.m, .006, closed=False, sharp=34)
            wing = Vector((K.x + sg * (w + .022), kn.y - .004, kn.z)); slab('knee_wing', wing, (0, -sg, 0), UP, 'M 0,3.6 L 3.0,0 L 0,-3.6 L -3.0,0', s.m, .005); shell('knee_strap', [boxy(s.level(side, kn.z + e), .0105, 3, 14, math.radians(185), math.radians(355)) for e in (-.012, .012)], 'navyleather', .003, closed=False)
    def boots(s):
        for side, q in SIDES:
            top = s.z(.335, .325); s.bootskin(side, top); cross, D, S_, d0, d1 = s.foot(side)
            shell('shin', [s.shinring(side, z, o, 2.3, (-16, 196), 23, r) for z, o, r in ((top + .058, .013, .010), (top - .03, .010, .014), (.215, .010, .012), (.135, .012, .006))], s.m, .006, closed=False, sharp=34); shell('calf', [boxy(s.level(side, z, 'Leg', 'Foot'), .0095, 2.3, 18, math.radians(172), math.radians(368)) for z in (top + .020, .20)], s.m, .005, closed=False, sharp=40)
            for i, (a, b_, z0) in enumerate(((d1 - .172, d1 - .118, .055), (d1 - .132, d1 - .078, .030), (d1 - .092, d1 - .040, .0165))): shell('foot_lame', [cross(a, .0125 - .001 * i, z0), cross(b_, .0105 - .001 * i, max(.0165, z0 - .012))], s.m, .0045, closed=False, sharp=40)
            R = [cross(d1 - .052, .0088, .0165), cross(d1 - .030, .0086, .0165)]; e = s.toe(R[1]); R += [[p.lerp(e, k) + D * d for p in R[1]] for k, d in ((.14, .032), (.50, .048), (.95, .054))]; shell('toe', R, s.m, .0045, closed=False, sharp=40)

class Skirl(Worn):
    """Long, pierced, swept back: tall split crest, slotted cheeks, one swept fin per shoulder, a small cuff fin, split hip plates, laced in wool."""
    m = 'skirl'; shirt = 'slate'; glove = 'slate'; trousers = 'slate'; boot = 'slate'
    def helmet(s):
        R = s.head(); T_ = s.top; brow = T_ - .074; cy = s.cy
        shell('skull', [R(z, k, 0., 2.1, 30, dy=d) for z, k, d in ((brow - .006, 1.0, 0), (T_ - .042, .985, .002), (T_ - .010, .84, .008), (T_ + .016, .56, .018), (T_ + .030, .22, .030), (T_ + .032, .002, .034))], s.m, .006, sharp=50)
        for x, k in ((0, 1.), ): fin3('crest', [(0, cy - s.ry - .004, brow + .028), (0, cy - s.ry * .7, T_ + .085), (0, cy + s.ry * .7, T_ + .085), (0, cy + s.ry + .110, T_ + .135)], (0, .5, 1), lambda t: .030 * math.sin(math.pi * min(1, t * .9 + .06)) ** .7 * (1 - .55 * t) + .002, lambda t: .0075 * (1 - t) + .001, s.m, 20)
        fin3('crest_low', [(0, cy + s.ry * .55, T_ + .020), (0, cy + s.ry + .02, T_ + .040), (0, cy + s.ry + .055, T_ + .020), (0, cy + s.ry + .100, T_ + .040)], (0, .4, 1), lambda t: .024 * (1 - t) ** .9 + .001, lambda t: .007 * (1 - t) + .001, s.m, 12)
        shell('brow', [s.ridge(R(z, 1., o, 2.1, 27, math.radians(-20), math.radians(200)), .010, .03) for z, o in ((brow - .016, .008), (brow + .014, .007))], s.m, .006, closed=False, sharp=40)
        A = (math.radians(132), math.radians(408)); shell('neck_guard', [R(z, k, .003, 2.2, 24, *A) for z, k in ((T_ - s.z(.170, .196), 1.03), (brow - .004, 1.0))], s.m, .006, closed=False, sharp=50)
        for q in (-1, 1):   # long cheek plates, pierced by two slots
            X_ = Vector((0, -1, 0)) if q > 0 else Vector((0, 1, 0)); C = Vector((q * (s.rx + .001), cy - s.ry * .42, T_ - .140)); g = 1 if q > 0 else -1
            O_ = [(-3.4, 5.4), (3.6, 5.8), (4.4, 1.6), (3.9, -3.4), (4.6, -8.2), (.4, -5.2), (-2.6, -1.4)]; pl = plate('cheek', [(x * g / 100, z / 100) for x, z in O_], s.m, th=.0048, edge=.002, bev=.004, r=.002)
            for z0 in (2.6, -.6): cut(pl, [(x * g / 100, z / 100) for x, z in ((-1.8, z0 + .5), (2.8, z0 + .9), (2.8, z0 - .1), (-1.6, z0 - .5))], .001)
            for v in pl.data.vertices: x, y, z = v.co.x, v.co.z, -v.co.y; v.co = C + X_ * x + UP * y + X_.cross(UP) * z + Vector((-q * max(0, x * g) * .42 - q * max(0, -y - .01) * .25, 0, 0))
            pl.data.update()
    def torso(s):
        W = s.chest(); s.cloth(); w0 = s.waist; zs = [w0 + .060, w0 + .12, s.arm - .11, s.arm - .035, s.hi]; q = [W(z) for z in zs]
        s.plates('breast', [zs[0] + (s.hi - zs[0]) * k / 8 for k in range(9)], (.014, .014, .015, .016, .017, .017, .016, .015, .014), s.m, 2.9, (.004, .006, .008, .011, .014, .013, .011, .008, .004), .045); s.yoke(s.m, 2.4)
        # split waist: two long pointed plates sweep back round the ribs, laced at the front
        cx, O_ = s.band([w0 + .078 - .018 * i for i in range(6)], .014); at = lambda z, d: [cx + v + v.normalized() * d + UP * z for v in O_]; shell('waist_wool', [at(w0 + .078, 0), at(w0 + .03, 0), at(w0 - .012, .002)], 'wool', .005, sharp=60)
        for z in (w0 + .062, w0 + .044, w0 + .026, w0 + .008): tube('wool_wrap', at(z, .003), .0068, 'wool', 6)
        c = W(s.arm - .075); y = lambda x, z: W(z)[0].y - W(z)[3][3] - .026
        for sg in (-1, 1):
            z1 = s.arm - .050; P_ = [Vector((sg * .016, y(0, z1) - .006, z1 - .075)), Vector((sg * .070, y(0, z1) - .012, z1 - .060)), Vector((sg * s.z(.130, .108), y(0, z1) + .012, z1 + .004)), Vector((sg * s.z(.176, .148), y(0, z1) + .060, z1 + .058))]; fin3('chest_fin', P_, (0, 0, 1), lambda t: .024 * (1 - t) ** .8 + .001, lambda t: .0065 * (1 - t) + .0012, s.m, 14)
            P_ = [p + Vector((0, .004, -.056)) for p in P_]; P_[3] += Vector((0, .02, -.01)); fin3('chest_fin', P_, (0, 0, 1), lambda t: .019 * (1 - t) ** .8 + .001, lambda t: .006 * (1 - t) + .0012, s.m, 14)
        for dz in (0, .034, .068):
            z = s.arm - .160 + dz; p = Vector((0, y(0, z) - .013, z)); [tube('lace', [p + Vector((-.018, .006, -.012 * e)), p + Vector((0, -.003, 0)), p + Vector((.018, .006, .012 * e))], .0036, 'wool', 6, False) for e in (-1, 1)]
        for side, sg in SIDES:
            h, t, A, out = s.shoulder(side, sg); f = s.z(1., .88); N_ = (out * .78 + UP * .62).normalized(); O = h + out * .006 + UP * .004; dome('shoulder_cap', O, N_, FR, .080 * f, .092 * f, .056 * f, s.m, .006, 24, 6)
            B0 = O + FR * .050 * f + UP * .030 * f + out * .040 * f; P_ = [B0, B0 + (FR * -.030 + UP * .022 + out * .040) * f, B0 + (FR * -.120 + UP * .050 + out * .062) * f, B0 + (FR * -.215 + UP * .115 + out * .092) * f]   # back and out, clear of the face
            fin3('shoulder_fin', P_, UP * .8 + out * -.45, lambda t: .036 * f * math.sin(math.pi * min(1, .28 + t * .72)) ** .8 + .001, lambda t: .0080 * (1 - t) + .0012, s.m, 16)
            shell('arm_plate', [s.armring(side, k, .015) for k in (.20, .30, .39, .49, .58)], s.m, .005, sharp=50); [tube('arm_tie', s.armring(side, k, .010), .0050, 'wool', 6) for k in (.63, .67)]
    def gloves(s):
        for side, q in SIDES:
            s.gloveskin(side); shell('cuff', [s.fore(side, .40, .017), s.fore(side, .66, .015), s.fore(side, .97, .011)], s.m, .006, sharp=50); [tube('cuff_tie', s.fore(side, k, .0145, n=22), .0046, 'wool', 6) for k in (.78, .83)]
            h, t = s.b.B[side + 'ForeArm']; A = (t - h).normalized(); out = (Vector((q, 0, 0)) - A * q * A.x).normalized(); r = lambda k: max((p - h.lerp(t, k)).dot(out) for p in s.fore(side, k, .015)); P0, P1 = h.lerp(t, .97) + out * r(.97), h.lerp(t, .45) + out * r(.45)
            fin3('cuff_fin', [P0 - out * .004, P0.lerp(P1, .5) + out * .002, P1 + out * .008, h.lerp(t, .26) + out * (r(.4) + .024) + Vector((0, .022, 0))], out, lambda t_: .017 * math.sin(math.pi * min(1, .2 + t_ * .8)) ** .8 + .001, lambda t_: .006 * (1 - t_) + .0012, s.m, 16)
            P_, n, ax = s.handframe(side, q, .42); slab('hand_plate', P_ + n * .006, ax.cross(n), ax, 'M -2.6,3.6 L 2.6,3.6 L 1.4,-2.4 L 0,-4.6 L -1.4,-2.4', s.m, .0045, curve=2.2)
    def legs(s):
        s.legskin(); w0 = s.waist; shell('hip_band', [s.hipring(w0 + .012, .014), s.hipring(w0 - .040, .015)], s.m, .006, sharp=50)
        for side, sg in SIDES:
            # split hip plates: a front and a rear blade with a clear gap between them
            for a, k1, k in (((62, 104), .34, 1.), ((-4, 48), .52, 1.), ((-52, -10), .40, 1.)):
                b_ = a if sg > 0 else (180 - a[1], 180 - a[0]); m0, m1 = b_; mid = (m0 + m1) / 2; R = [s.leg(side, u, o, 2.3, (mid + (m0 - mid) * w, mid + (m1 - mid) * w), 9) for u, o, w in ((-.16, .019, 1.), (.06, .026, 1.04), (k1 * .72, .031, .72), (k1, .034, .10))]; shell('hip_blade', R, s.m, .006, closed=False, sharp=40)
            shell('thigh_plate', [s.leg(side, k, .012, 2.3, (a, 180 - a), 20) for k, a in ((.22, 0), (.34, 1), (.46, 4), (.58, 9), (.70, 18), (.82, 32))], s.m, .006, closed=False, sharp=40)
            K, w, kn = s.knee(side); fin3('knee', [K + Vector((0, .010, -.090)), K + Vector((0, -.034, -.020)), K + Vector((0, -.034, .040)), K + Vector((0, -.006, .118))], XX, lambda t, w=w: (w + .012) * math.sin(math.pi * min(1, .10 + t * .88)) ** .9, lambda t: .012 * math.sin(math.pi * min(1, .1 + t * .85)) + .002, s.m, 16, ridge=True)
            shell('knee_strap', [boxy(s.level(side, kn.z + e), .0105, 2.4, 18, math.radians(165), math.radians(375)) for e in (-.012, .012)], 'wool', .003, closed=False)
    def boots(s):
        for side, q in SIDES:
            top = s.z(.335, .325); s.bootskin(side, top); cross, D, S_, d0, d1 = s.foot(side)
            shell('shin', [s.shinring(side, z, o, 2.2, a, 21, .008) for z, o, a in ((top + .066, .012, (52, 128)), (top + .010, .011, (4, 176)), (.215, .010, (8, 172)), (.145, .011, (34, 146)))], s.m, .006, closed=False, sharp=40); [tube('boot_tie', s.shinring(side, z, .0150, a=(0, 359)), .0048, 'wool', 6) for z in (.262, .250)]
            R = [cross(d1 - .118, .0105, .030), cross(d1 - .070, .0095, .0165), cross(d1 - .034, .0088, .0165)]; e = s.toe(R[2]); R += [[p.lerp(e, k) + D * d for p in R[2]] for k, d in ((.16, .032), (.56, .056), (.96, .070))]; shell('toe', R, s.m, .0045, closed=False, sharp=44)

SETS.update(copper=Copper, steel=Steel, skirl=Skirl)
if __name__ == '__main__': run()
