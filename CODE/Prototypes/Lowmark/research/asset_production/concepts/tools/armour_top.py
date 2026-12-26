"""Second pass on the four top metals: Ashsteel, Hollowglass, Deepwrought and Dawnmetal. Thick shaped plates laid over a plain fitted base."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from armour_sets3 import *

OldGlass = Hollowglass
class Surf:
    """A smooth surface through a stack of closed rings, read by angle (degrees, 0 = the character's left, 90 = front) and by row height v."""
    def __init__(s, rows, vs): s.R = [r[:-1] if (r[0] - r[-1]).length < 1e-6 else r for r in rows]; s.v = vs; s.c = [sum(r, Vector()) / len(r) for r in s.R]
    def smooth(s, k=2):
        for _ in range(k):   # ease each point toward its neighbours, keeping its height
            n, m = len(s.R[0]), len(s.R); Q = []
            for i, R in enumerate(s.R):
                row = []
                for j in range(n): p = (s.R[max(0, i - 1)][j] + s.R[min(m - 1, i + 1)][j] + R[(j - 1) % n] + R[(j + 1) % n] + R[j] * 2) / 6; p.z = R[j].z; row.append(p)
                Q.append(row)
            s.R = Q
        return s
    def P(s, u, v):
        v = max(min(v, max(s.v)), min(s.v)); i = next((i for i in range(len(s.v) - 1) if min(s.v[i], s.v[i + 1]) <= v <= max(s.v[i], s.v[i + 1])), len(s.v) - 2); k = (v - s.v[i]) / ((s.v[i + 1] - s.v[i]) or 1)
        def at(R): x = (u % 360) / 360 * len(R); j = int(x); return R[j % len(R)].lerp(R[(j + 1) % len(R)], x - j)
        s._c = s.c[i].lerp(s.c[i + 1], k); return at(s.R[i]).lerp(at(s.R[i + 1]), k)
    def N(s, u, v):
        e = (max(s.v) - min(s.v)) * .03; n = (s.P(u + 4, v) - s.P(u - 4, v)).cross(s.P(u, v + e) - s.P(u, v - e)).normalized(); p = s.P(u, v); return n if n.dot(p - s._c) > 0 else -n
    def u_of(s, d, v): return max(range(0, 360, 3), key=lambda u: s.N(u, v).dot(d))
    def scale(s, u, v): e = (max(s.v) - min(s.v)) * .05; return (s.P(u + 5, v) - s.P(u - 5, v)).length / 10, (s.P(u, v + e) - s.P(u, v - e)).length / max(1e-9, abs(min(v + e, max(s.v)) - max(v - e, min(s.v))))
class Flat:
    def __init__(s, C, X, Y): s.C, s.X = Vector(C), Vector(X).normalized(); s.Y = (Vector(Y) - s.X * Vector(Y).dot(s.X)).normalized(); s.n = s.X.cross(s.Y)
    def P(s, u, v): return s.C + s.X * u + s.Y * v
    def N(s, u, v): return s.n
    def scale(s, u, v): return 1., 1.

def mesh(name, rings, m, cap=True, back=False, sharp=22, out=None):
    bm = bmesh.new(); R = [[bm.verts.new(p) for p in r] for r in rings]; n = len(R[0])
    for a, b in zip(R, R[1:]):
        for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    if cap: c = bm.verts.new(sum(rings[-1], Vector()) / n); [bm.faces.new((R[-1][i], R[-1][(i + 1) % n], c)) for i in range(n)]
    if back: bm.faces.new(R[0][::-1])
    return finish(bm, name, m, sharp)

def pane(name, S, poly, h, ch, m, edge=None, sub=4, flat=.4, sink=.004, back=False, gap=0., sharp=22, drop=.75):
    """Thick plate cut to a polygon on a surface. ch is the chamfer width in metres; flat pulls the face toward one plane."""
    cu, cv = sum(p[0] for p in poly) / len(poly), sum(p[1] for p in poly) / len(poly); su, sv = S.scale(cu, cv); Q = [Vector((p[0] * su, p[1] * sv)) for p in poly]
    if sum(a.x * b.y - b.x * a.y for a, b in zip(Q, Q[1:] + Q[:1])) < 0: Q = Q[::-1]
    def inset(Q, d):
        out = []
        for a, b, c in zip(Q[-1:] + Q[:-1], Q, Q[1:] + Q[:1]):
            e, f = (b - a).normalized(), (c - b).normalized(); n1, n2 = Vector((-e.y, e.x)), Vector((-f.y, f.x)); w = n1 + n2; out.append(b + w * (d / max(.35, w.dot(n1))))
        return out
    div = lambda Q: [a.lerp(b, k / sub) for a, b in zip(Q, Q[1:] + Q[:1]) for k in range(sub)]
    if gap: Q = inset(Q, gap)
    O, I = div(Q), div(inset(Q, ch)); c = sum(I, Vector((0, 0))) / len(I); at = lambda q, o: S.P(q.x / su, q.y / sv) + S.N(q.x / su, q.y / sv) * o
    lv = [I] + [[c + (q - c) * k for q in I] for k in (.66, .33)]; T = [[at(q, h) for q in L] for L in lv]; n0 = sum((S.N(q.x / su, q.y / sv) for q in I), Vector()).normalized(); top = max(p.dot(n0) for L in T for p in L)
    sh = [n0 * (top - p.dot(n0)) * flat for p in T[0]]; T = [[p + n0 * (top - p.dot(n0)) * flat for p in L] for L in T]; A = [at(q, -sink) for q in O]; B = [at(q, h - ch * drop) + d for q, d in zip(O, sh)]
    if not edge: return mesh(name, [A, B] + T, m, back=back, sharp=sharp)
    mesh(name, [A, B], m, cap=False, back=back, sharp=sharp); rim = [b.lerp(t, .72) for b, t in zip(B, T[0])]; mesh(name, [B, rim], m, cap=False, sharp=sharp); mesh(name + '_edge', [rim, T[0]], edge, cap=False, sharp=sharp); return mesh(name, T, m, sharp=sharp)   # a thin bright line where the broken edge catches the light

def shatter(poly, seeds, kx):
    """Split a convex outline into straight-sided pieces around the seeds. kx is metres per degree."""
    out = []; P = [Vector((x * kx, y)) for x, y in poly]; Z = [Vector((x * kx, y)) for x, y in seeds]
    for z in Z:
        C = P[:]
        for w in Z:
            if w is z: continue
            m_, d = (z + w) / 2, w - z; N_ = []
            for a, b in zip(C, C[1:] + C[:1]):
                fa, fb = (a - m_).dot(d), (b - m_).dot(d)
                if fa <= 0: N_.append(a)
                if fa * fb < 0: N_.append(a.lerp(b, fa / (fa - fb)))
            C = N_
        C = [a for a, b in zip(C, C[1:] + C[:1]) if (a - b).length > .030]
        if len(C) > 2: out.append([(p.x / kx, p.y) for p in C])
    return out

class Top(Late):
    def trunk(s, o, sq=2.6, extra=0.):
        zs = [s.waist - .05 + (s.hi + .008 - s.waist + .05) * k / 11 for k in range(12)]; q = [s.W(z) for z in zs]; q = [(*c[:3], tuple((q[max(0, i - 1)][3][j] + 2 * c[3][j] + q[min(11, i + 1)][3][j]) / 4 for j in range(4))) for i, c in enumerate(q)]; return Surf([s.clear(boxy(c, o, sq, 72), max(o, .019)) for c in q], zs)
    def thigh(s, side, o, sq=2.4): ks = [-.16, -.05, .08, .2, .32, .44, .56, .68, .80, .92]; return Surf([s.leg(side, k, o, sq, (0, 360), 73) for k in ks], ks)
    def shinS(s, side, top, low, o, sq=2.4): zs = [low + (top - low) * k / 6 for k in range(7)]; return Surf([s.shinring(side, z, o, sq, (0, 360), 73) for z in zs], zs)
    def kneeS(s, side, o, sq=2.3): kn = s.b.B[side + 'Leg'][0]; ds = (-.10, -.06, -.03, 0, .03, .06, .10); return Surf([boxy(s.level(side, kn.z + d), o, sq, 72) for d in ds], ds)
    def foreS(s, side, o, sq=2.3): ks = (.30, .45, .6, .75, .9, 1.); return Surf([s.fore(side, k, o, sq, 72) for k in ks], ks)
    def armS(s, side, o, sq=2.3): ks = (.05, .2, .35, .5, .65, .78); return Surf([s.armring(side, k, o, sq, 72) for k in ks], ks)
    def headS(s, R, o, sq=2.3, zs=None, ks=None): return Surf([R(z, k, o, sq, 72) for z, k in zip(zs, ks)], list(zs))
    def outU(s, S, q, v): return S.u_of(Vector((q, -.25, 0)).normalized(), v)
    def sheet(s, name, S, u0, u1, lo, hi, m, nu=40, nv=10, th=.006, off=0., puff=0., closed=False, sharp=80):
        """Curved plate whose top and bottom edges follow lo(u) and hi(u)."""
        G = []
        for i in range(nv):
            t = i / (nv - 1); row = []
            for j in range(nu): u = u0 + (u1 - u0) * j / (nu if closed else nu - 1); v = lo(u) + (hi(u) - lo(u)) * t; row.append(S.P(u, v) + S.N(u, v) * (off + puff * math.sin(math.pi * t)))
            G.append(row)
        return shell(name, G, m, th, closed=closed, sharp=sharp)
    def taper(s, name, C, X, Y, a, b, c, m, ch=.012, k=.74, lean=(0, 0)):
        """Block with sloping sides and deep chamfers. a, b half sizes, c height along X x Y, k top size, lean shifts the top."""
        X = Vector(X).normalized(); Y = (Vector(Y) - X * Vector(Y).dot(X)).normalized(); Z = X.cross(Y); C = Vector(C); cc = min(a, b) * .26
        def ring(f, z, i=0., l=0.): A_, B_ = a * f - i, b * f - i; return [C + X * (x + lean[0] * l) + Y * (y + lean[1] * l) + Z * z for x, y in ((A_, B_ - cc), (A_ - cc, B_), (-A_ + cc, B_), (-A_, B_ - cc), (-A_, -B_ + cc), (-A_ + cc, -B_), (A_ - cc, -B_), (A_, -B_ + cc))]
        return loft(name, [ring(1, 0, ch * .6), ring(1, ch * .6), ring(1, c * .42, 0, .2), ring(k, c - ch * .35, 0, 1), ring(k, c, ch, 1)], m, 16)
    def mir(s, sg, poly): return [(u if sg > 0 else 180 - u, v) for u, v in poly]

class Ashsteel(Top):
    """A few broad six-sided plates over a dark base. Stepped plates lean back on the shoulders. One bold ember seam splits the chest."""
    m = 'ashsteel'; shirt = glove = trousers = boot = 'charcloth'
    def helmet(s):
        R = s.head(); T_ = s.top; b_ = T_ - .074; O = lambda z, k, o=.012, dy=0.: R(z, k, o, 2.0, 6, math.radians(0), math.radians(360 - 60), dy=dy) if 0 else R(z, k, o, 2.3, 8, math.radians(22.5), math.radians(382.5), dy=dy)
        shell('skull', [O(b_, 1.05), O(T_ - .034, 1.05, .012, .002), O(T_ + .024, .66, .010, .010), O(T_ + .026, .002, 0, .010)], s.m, .007, sharp=8)
        A = (math.radians(136), math.radians(404)); shell('neck_guard', [R(z, k, .013, 2.4, 6, *A) for z, k in ((T_ - s.z(.192, .182), 1.08), (b_ + .004, 1.03))], s.m, .007, closed=False, sharp=8)
        E = lambda z, o, dy: R(z, 1., o, 2.3, 5, math.radians(0), math.radians(180), dy=dy); shell('brow_ledge', [E(b_ + .056, .020, .002), E(b_ + .002, .026, -.030), E(b_ - .014, .017, -.022)], s.m, .009, closed=False, sharp=8)
    def torso(s):
        s.chest(); s.cloth(); w0, a, t = s.waist, s.arm, s.hi - .004; d = s.m + '.dark'; s.plates('base', [w0 + .040 + (s.hi - w0 - .040) * k / 8 for k in range(9)], (.014,) * 9, d, 2.6); s.yoke(s.m, 2.6, o=.016, sharp=50); S = s.trunk(.014); b = w0 + .080; k = (t - b) / .30
        L = [(86, t), (97, t - .075 * k), (85, t - .160 * k), (95, b + .035), (91, b)]   # the seam line, shared by both halves
        g = lambda e: [(u + e, z) for u, z in L]; pane('chest_plate', S, g(-3.2) + [(48, b), (12, b + .10 * k), (22, t)], .026, .013, s.m, flat=.30); pane('chest_plate', S, g(3.2) + [(132, b), (168, b + .10 * k), (158, t)], .026, .013, s.m, flat=.30)
        P = [S.P(u0 + (u1 - u0) * i / 5, z0 + (z1 - z0) * i / 5) for (u0, z0), (u1, z1) in zip(L, L[1:]) for i in range(5)] + [S.P(*L[-1])]; tube('ember_seam', [p + FR * .006 for p in P], .0095, 'seam', 8, False)
        pane('back_plate', S, [(212, t - .01), (328, t - .01), (346, b + .13 * k), (312, b), (228, b), (194, b + .13 * k)], .022, .013, s.m, sub=6, flat=.35)
        cx, O_ = s.band([w0 + .066 - .02 * i for i in range(7)], .022, 2.8, 72); W = Surf([[cx + v * e + UP * z for v in O_] for z, e in ((w0 - .062, 1.03), (w0 + .01, 1.), (w0 + .074, 1.))], (w0 - .062, w0 + .01, w0 + .074)); s.sheet('waist', W, 0, 360, lambda u: w0 - .046, lambda u: w0 + .064, d, 72, 4, closed=True)
        for c, h_ in ((90, 46), (180, 36), (270, 46), (0, 36)): pane('waist_plate', W, [(c - h_ + 9, w0 + .066), (c + h_ - 9, w0 + .066), (c + h_, w0 + .010), (c + h_ - 9, w0 - .050), (c - h_ + 9, w0 - .050), (c - h_, w0 + .010)], .010, .009, s.m, sub=5, flat=.2)
        for side, sg in SIDES:
            h, tt, A, out = s.shoulder(side, sg); f = s.z(1., .88); s.cap(side, sg, 1.02, h=.050); D = (UP * .80 + out * .52 - FR * .30).normalized(); O = h + out * .020 * f + UP * .026 * f
            for i, (r, hh) in enumerate(((.108, .026), (.088, .026), (.066, .030))): c = O + (D * .025 * i + (UP * .5 - FR * .9 - out * .10) * .016 * i) * f; s.column('step_plate', c, c + D * hh * f, r * f, s.m, FR, 6, .011 * f)
            shell('arm_base', [s.armring(side, k_, .013) for k_ in (.12, .3, .48, .64)], d, .005, sharp=60); G = s.armS(side, .013); u = s.outU(G, sg, .4); pane('arm_plate', G, [(u - 62, .30), (u, .16), (u + 62, .30), (u + 62, .56), (u, .72), (u - 62, .56)], .012, .009, s.m, flat=.25)
    def gloves(s):
        for side, q in SIDES: s.gloveskin(side); shell('cuff', [s.fore(side, k, o, 2., 6) for k, o in ((.36, .026), (.42, .036), (.92, .028), (.97, .020))], s.m, .006, sharp=8); P_, n, ax = s.handframe(side, q, .42); pane('hand_plate', Flat(P_ + n * .002, ax.cross(n), ax), [(.028, .0), (.016, .032), (-.016, .032), (-.028, 0), (-.016, -.034), (.016, -.034)], .010, .008, s.m, sub=2)
    def legs(s):
        s.legskin(); w0 = s.waist; d = s.m + '.dark'; shell('hip_band', [s.hipring(w0 + .012, .014), s.hipring(w0 - .046, .016)], d, .006, sharp=60); pane('front_plate', Flat((0, s.front_y(w0) - .010, w0 - .115), XX, UP), [(-.052, .085), (.052, .085), (.076, .010), (.040, -.088), (-.040, -.088), (-.076, .010)], .010, .012, s.m, sub=2, sink=.006, back=True)
        for side, sg in SIDES:
            S = s.thigh(side, .016); shell('thigh_base', [s.leg(side, k, .010, 2.4, (-24, 204)) for k in (.2, .4, .6, .84)], d, .005, closed=False, sharp=60); pane('hip_plate', S, s.mir(sg, [(-38, -.12), (62, -.12), (84, .10), (62, .36), (-20, .36), (-48, .10)]), .026, .013, s.m, sub=5, flat=.3)
            pane('thigh_plate', S, s.mir(sg, [(48, .28), (132, .28), (158, .52), (128, .82), (52, .82), (22, .52)]), .014, .012, s.m, sub=5, flat=.25); K = s.kneeS(side, .016); pane('knee_plate', K, [(90, .080), (152, .036), (146, -.040), (90, -.080), (34, -.040), (28, .036)], .016, .012, s.m, sub=4, flat=.35); s.straps(side, (.44, .70), 'umberleather'); s.kneestrap(side, s.b.B[side + 'Leg'][0], 'umberleather')
    def boots(s):
        for side, q in SIDES:
            top = s.z(.335, .325); s.bootskin(side, top + .02); cross, D, S_, d0, d1 = s.foot(side); s.D_ = D; Z = s.shinS(side, top + .05, .120, .013); shell('shin_base', [s.shinring(side, z, .012, 2.4, (-24, 204)) for z in (top + .02, .27, .20, .135)], s.m + '.dark', .005, closed=False, sharp=60); pane('shin_plate', Z, [(90, top + .052), (160, top + .012), (150, .150), (112, .122), (68, .122), (30, .150), (20, top + .012)], .014, .012, s.m, sub=5, flat=.25)
            C = lambda d, o, z: cross(d, o, z, n=6); R = [C(d1 - .165, .020, .045), C(d1 - .085, .018, .0165), C(d1 - .030, .016, .0165)]; e = s.toe(R[2]); R += [[p.lerp(e, k) + D * d for p in R[2]] for k, d in ((.34, .050), (.95, .058))]; shell('wedge_toe', R, s.m, .006, closed=False, sharp=8)

class Hollowglass(Top):
    """One fractured pane of thick red glass runs over the chest and left shoulder and down the left side. The rest is plain blackened steel."""
    m = 'hollowglass'; shirt = glove = trousers = boot = 'sootcloth'
    def glass(s, S, poly, seeds, kx, h, ch=.011, flat=.45, gap=.0022, lit=(0, 2)):
        for i, c in enumerate(shatter(poly, seeds, kx)): pane('glass', S, c, h * (1 + (.36, -.12, .16, -.24, .28, 0, -.16, .20)[i % 8]), ch, 'glass', 'glassedge' if i in lit else None, sub=3, flat=flat, gap=gap, sharp=14)
    def helmet(s):
        R = s.head(); T_ = s.top; brow = T_ - .078; zs = (brow - .012, T_ - .042, T_ - .010, T_ + .012, T_ + .019, T_ + .020); ks = (1.0, .985, .85, .56, .22, .001); shell('skull', [R(z, k, 0., 2.3, 32) for z, k in zip(zs, ks)], s.m, .006, sharp=50); A = (math.radians(128), math.radians(412)); shell('neck_guard', [R(z, k, .003, 2.3, 26, *A) for z, k in ((T_ - s.z(.188, .178), 1.05), (T_ - .150, 1.0), (brow - .004, 1.0))], s.m, .006, closed=False)
        V = lambda z, k, o: R(z, k, o, 2.3, 23, math.radians(2), math.radians(178)); shell('visor_brow', [V(brow - .018, 1.0, .011), V(brow + .018, .99, .009)], s.m, .007, closed=False); shell('visor', [V(T_ - s.z(.202, .198), .78, .005), V(T_ - .165, 1.0, .010), V(brow - .036, 1.0, .013)], s.m, .006, closed=False); shell('visor_dark', [V(brow - .042, 1.0, .001), V(brow - .010, 1.0, .001)], 'hollowglass.dark', .002, closed=False)
        S = s.headS(R, .0, 2.3, zs[:5], ks[:5]); s.glass(S, [(112, brow + .004), (124, brow + .046), (92, T_ + .006), (20, T_ + .006), (-34, brow + .040), (-30, brow + .002)], [(78, brow + .036), (14, brow + .030)], .0016, .015, .007)
    def torso(s):
        s.chest(); s.cloth(); w0, a = s.waist, s.arm; s.plates('breast', [w0 + .046 + (s.hi - w0 - .046) * k / 8 for k in range(9)], (.014, .014, .015, .017, .018, .018, .016, .015, .014), s.m, 2.8, (.002, .004, .006, .008, .009, .008, .005), .05); s.yoke(s.m, 2.5); cx, O_ = s.low_waist(w0, .018, 2.8, s.m); tube('wire_belt', [cx + v * 1.04 + UP * (w0 + .008) for v in O_], .0085, 'greyhide', 8)
        S = s.trunk(.018); t = s.hi - .002; k = (t - w0 - .07) / .37; Z = lambda d: t - d * k
        s.glass(S, [(4, t), (118, t), (152, Z(.075)), (128, Z(.21)), (84, Z(.345)), (34, Z(.30)), (6, Z(.17))], [(58, Z(.085)), (118, Z(.075)), (92, Z(.235)), (22, Z(.215))], .0029, .024, .016, lit=(0,))
        s.glass(S, [(286, t), (354, t), (350, Z(.17)), (312, Z(.25)), (282, Z(.12))], [(306, Z(.05)), (338, Z(.12))], .0029, .020, .011, lit=())
        for side, sg in SIDES:
            O, N_, out, A, f = s.cap(side, sg, 1.10, h=.054); shell('arm_plate', [s.armring(side, k_, .015) for k_ in (.12, .24, .36, .48, .62)], s.m, .006, sharp=50)
            if sg > 0:   # thick slabs seated on the shoulder, broken off square at the top
                B = O + N_ * .046 * f; F_ = lambda C, X, Y, P, h: pane('glass_slab', Flat(C, X, Y), [(x * f, y * f) for x, y in P], h * f, .013 * f, 'glass', 'glassedge', sub=2, flat=0, sink=h * .8 * f, back=True, sharp=14)
                n1 = (FR * .80 + out * .55 + UP * .10).normalized(); y1 = (UP * .80 + out * .60 - FR * .10).normalized(); y1 = (y1 - n1 * y1.dot(n1)).normalized(); F_(B - (FR * .030 + out * .012) * f, y1.cross(n1), y1, [(-.082, -.060), (.074, -.066), (.090, .050), (.040, .128), (-.012, .100), (-.066, .112), (-.094, .020)], .022)
                n2 = (FR * .60 + out * .45 + UP * .66).normalized(); y2 = (out * .9 + UP * .1); y2 = (y2 - n2 * y2.dot(n2)).normalized(); F_(B + (FR * .034 + out * .004 - UP * .012) * f, y2.cross(n2), y2, [(-.074, -.050), (.080, -.054), (.092, .030), (.044, .060), (-.030, .084), (-.086, .034)], .021)
                G = s.armS(side, .018); u = s.outU(G, sg, .45); s.glass(G, [(u - 70, .24), (u + 66, .20), (u + 52, .62), (u - 10, .76), (u - 58, .58)], [(u - 30, .36), (u + 34, .40), (u - 4, .62)], .0013 * 3, .016, .009, gap=.0025) if 0 else [pane('glass', G, P, h, .008, 'glass', 'glassedge', sub=3, flat=.4, sharp=14) for P, h in (([(u - 68, .24), (u + 4, .20), (u - 6, .66), (u - 56, .56)], .018), ([(u + 10, .20), (u + 66, .24), (u + 52, .60), (u + 2, .74)], .013))]
    def gloves(s):
        for side, q in SIDES:
            s.gloveskin(side); shell('cuff', [s.fore(side, k, o, 2.4) for k, o in ((.40, .020), (.66, .015), (.97, .012))], s.m, .006, sharp=50); P_, n, ax = s.handframe(side, q, .42); slab('hand_plate', P_ + n * .006, ax.cross(n), ax, 'M -2.6,3.0 L 2.6,3.0 L 2.2,-2.8 L -2.2,-2.8', s.m, .005, curve=2.3)
            if q > 0: G = s.foreS(side, .018); u = s.outU(G, q, .6); [pane('glass', G, P, h, .008, 'glass', 'glassedge', sub=3, flat=.4, sharp=14) for P, h in (([(u - 74, .42), (u + 6, .34), (u + 14, .70), (u - 20, .92), (u - 62, .80)], .020), ([(u + 13, .36), (u + 70, .46), (u + 58, .74), (u + 21, .72)], .013))]
    def legs(s):
        s.legskin(); w0 = s.waist; shell('hip_band', [s.hipring(w0 + .012, .014), s.hipring(w0 - .046, .016)], s.m, .006, sharp=50); slab('front_plate', (0, s.front_y(w0) - .008, w0 - .115), XX, UP, 'M -6.8,8.2 L 6.8,8.2 L 7.2,-8.6 L 2.0,-10.4 L -7.2,-6.8', s.m, .006, curve=1.)
        for side, sg in SIDES:
            shell('hip_plate', [s.leg(side, k, o, 2.4, s.outer(sg, 104)) for k, o in ((-.16, .018), (.06, .024), (.28, .027))], s.m, .006, closed=False, sharp=40); shell('thigh_plate', [s.leg(side, k, .012, 2.4, (-14, 194)) for k in (.24, .40, .56, .72, .86)], s.m, .006, closed=False, sharp=40); s.straps(side, (.42, .70), 'greyhide'); K, w, kn = s.knee(side); shell('knee', [boxy(s.level(side, kn.z + d), o, 2.3, 19, math.radians(-8), math.radians(188)) for d, o in ((.066, .011), (.026, .019), (-.022, .019), (-.064, .011))], s.m, .006, closed=False, sharp=40); s.kneestrap(side, kn, 'greyhide')
            if sg > 0:
                S = s.thigh(side, .020); [pane('glass', S, P, h, .011, 'glass', 'glassedge', sub=3, flat=.4, sharp=14) for P, h in (([(-30, -.10), (30, -.13), (46, .14), (10, .30), (-34, .20)], .024), ([(36, -.13), (76, -.11), (84, .10), (52, .13)], .016), ([(30, .40), (92, .34), (112, .60), (76, .76), (26, .66)], .018))]
                pane('glass', s.kneeS(side, .020), [(48, .056), (118, .064), (142, .004), (104, -.066), (44, -.046), (30, .010)], .018, .011, 'glass', 'glassedge', sub=3, flat=.4, sharp=14)
    boots = OldGlass.boots

class Deepwrought(Top):
    """Heavy tapering blocks with deep chamfers, cut to lock into each other like masonry. One brass key sits in the chest keystone."""
    m = 'deepwrought'; shirt = glove = trousers = boot = 'stonecloth'; ch = .014
    def helmet(s):
        R = s.head(); T_ = s.top; sl = T_ - .098; F = lambda z, k, o=.012, dy=0.: R(z, k, o, 4.6, 48, dy=dy); lo = T_ - s.z(.206, .198)
        shell('jaw_block', [F(lo, .90, .006, .006), F(lo + .012, .97, .012, .004), F(sl - .026, 1.02, .016, -.006), F(sl - .014, .99, .010, -.004)], s.m, .008, sharp=20); shell('slot_dark', [F(z, 1., .004) for z in (sl - .030, sl + .020)], s.m + '.dark', .003); A = (math.radians(152), math.radians(388)); shell('slot_wall', [R(z, 1., .013, 4.6, 34, *A) for z in (sl - .020, sl + .016)], s.m, .005, closed=False, sharp=24)
        zs, P = (sl + .004, sl + .014, sl + .036, T_ + .008, T_ + .024, T_ + .0245), ((1.02, .014, -.016), (1.05, .018, -.020), (1.05, .018, -.014), (.84, .012, .004), (.68, .008, .008), (.001, 0, .008)); shell('crown_block', [F(z, *p) for z, p in zip(zs, P)], s.m, .008, sharp=20)
        S = Surf([F(z, *p) for z, p in zip(zs[:5], P[:5])], zs[:5]); pane('brow_key', S, [(68, sl + .012), (112, sl + .012), (106, T_ + .014), (74, T_ + .014)], .011, .009, s.m, sub=4, flat=.1); J = Surf([F(lo + .012, .97, .012, .004), F(sl - .026, 1.02, .016, -.006)], (lo + .012, sl - .026)); pane('chin_key', J, [(72, sl - .030), (108, sl - .030), (100, lo + .016), (80, lo + .016)], .009, .008, s.m, sub=3, flat=.1)
    def torso(s):
        s.chest(); s.cloth(); w0, a, t = s.waist, s.arm, s.hi - .004; d = s.m + '.dark'; c = s.ch; s.plates('base', [w0 + .040 + (s.hi - w0 - .040) * k / 8 for k in range(9)], (.014,) * 9, d, 3.0, n=40); s.yoke(s.m, 3.2, th=.008, n=36); S = s.trunk(.014, 3.0); b = w0 + .070; k = (t - b) / .31; Z = lambda q: t - q * k; B = lambda P, h=.025, f=.25: pane('block', S, P, h, c, s.m, sub=4, flat=f)
        B([(68, t), (112, t), (101, Z(.150)), (79, Z(.150))], .032, .15)
        for g in (lambda u: u, lambda u: 180 - u):
            B([(g(u), z) for u, z in ((6, t), (66, t), (76, Z(.150)), (54, Z(.150)), (54, Z(.200)), (12, Z(.200)), (-4, Z(.10)))]); B([(g(u), z) for u, z in ((12, Z(.207)), (52, Z(.207)), (52, b), (22, b))], .021)
        B([(56, Z(.158)), (124, Z(.158)), (124, Z(.23)), (112, b), (68, b), (56, Z(.23))], .024, .15)
        B([(250, t), (290, t), (283, Z(.17)), (257, Z(.17))], .028, .15); [B([(g(u), z) for u, z in ((292, t), (342, t), (352, Z(.12)), (338, Z(.20)), (300, Z(.20)), (300, Z(.177)), (286, Z(.177)))], .022) for g in (lambda u: u, lambda u: 540 - u)]; B([(242, Z(.184)), (298, Z(.184)), (298, Z(.207)), (326, Z(.207)), (318, b), (222, b), (214, Z(.207)), (242, Z(.207))], .020, .15)
        q = S.P(90, Z(.062)); y = q.y - .032; f = s.z(1., .88); s.taper('brass_key', (0, y + .001, q.z), XX, UP, .025 * f, .025 * f, .012, 'brass', .004, .8); s.taper('ember_core', (0, y - .010, q.z), XX, UP, .011 * f, .011 * f, .006, 'ember', .002, .8)
        cx, O_ = s.band([w0 + .066 - .02 * i for i in range(7)], .022, 3.6, 72); W = Surf([[cx + v * e + UP * z for v in O_] for z, e in ((w0 - .066, 1.04), (w0, 1.01), (w0 + .066, 1.))], (w0 - .066, w0, w0 + .066)); s.sheet('waist', W, 0, 360, lambda u: w0 - .050, lambda u: w0 + .060, d, 72, 4, closed=True)
        for u in range(0, 360, 60): pane('waist_block', W, [(u + 1, w0 + .062), (u + 59, w0 + .062), (u + 59, w0 + .004), (u + 1, w0 + .004)], .013, .010, s.m, sub=9, flat=0); pane('waist_block', W, [(u + 31, w0), (u + 89, w0), (u + 89, w0 - .056), (u + 31, w0 - .056)], .016, .010, s.m, sub=9, flat=0)
        for side, sg in SIDES:
            h, tt, A, out = s.shoulder(side, sg); D = (UP * .94 + out * .34).normalized(); X = FR if sg > 0 else -FR; Y = D.cross(X); X, Y = FR, D.cross(FR); o_ = Y.dot(out); O = h + out * .030 * f - UP * .002 * f
            s.taper('shoulder_block', O, X, Y, .112 * f, .098 * f, .070 * f, s.m, .016 * f, .66, (0, -.012 * f * math.copysign(1, o_))); s.taper('shoulder_key', O + D * .060 * f - out * .008 * f, X, Y, .050 * f, .046 * f, .026 * f, s.m, .009 * f, .74)
            [s.taper('shoulder_tooth', O + D * .012 * f + FR * e * .098 * f, X, Y, .026 * f, .036 * f, .040 * f, s.m, .009 * f, .74) for e in (1, -1)]; shell('arm_block', [s.armring(side, k_, o, 3.6, 40) for k_, o in ((.12, .014), (.18, .023), (.52, .023), (.60, .014))], s.m, .008, sharp=20)
    def gloves(s):
        for side, q in SIDES:
            s.gloveskin(side); shell('cuff', [s.fore(side, k, o, 3.8, 40) for k, o in ((.34, .018), (.42, .032), (.60, .028), (.64, .018))], s.m, .008, sharp=20); shell('cuff', [s.fore(side, k, o, 3.8, 40) for k, o in ((.64, .016), (.69, .025), (.91, .021), (.97, .012))], s.m, .008, sharp=20); P_, n, ax = s.handframe(side, q, .42); s.taper('hand_block', P_ + n * .002, ax.cross(n), ax, .030, .034, .016, s.m, .006, .72)
    def legs(s):
        s.legskin(); w0 = s.waist; d = s.m + '.dark'; shell('hip_band', [s.hipring(w0 + .012, .014, 3.4), s.hipring(w0 - .046, .016, 3.4)], d, .007, sharp=30); y = s.front_y(w0); s.taper('front_block', (0, y - .004, w0 - .108), XX, UP, .078, .086, .022, s.m, .010, .80)
        for side, sg in SIDES:
            S = s.thigh(side, .015, 2.9); shell('thigh_base', [s.leg(side, k, .010, 2.6, (-24, 204)) for k in (.2, .4, .6, .84)], d, .005, closed=False, sharp=60); pane('hip_block', S, s.mir(sg, [(-44, -.13), (68, -.13), (80, .12), (56, .12), (56, .30), (-36, .30)]), .030, .015, s.m, sub=5, flat=.2); pane('thigh_block', S, s.mir(sg, [(60, .16), (128, .16), (158, .36), (146, .80), (34, .80), (12, .36), (60, .335)]), .020, .013, s.m, sub=4, flat=.2)
            K = s.kneeS(side, .016, 2.8); pane('knee_block', K, [(34, .066), (146, .066), (128, -.076), (52, -.076)], .026, .015, s.m, sub=5, flat=.4); s.straps(side, (.46, .70), 'stonecloth'); s.kneestrap(side, s.b.B[side + 'Leg'][0], 'stonecloth')
    def boots(s):
        for side, q in SIDES:
            top = s.z(.335, .325); s.bootskin(side, top + .02); cross, D, S_, d0, d1 = s.foot(side); s.D_ = D; shell('shin_block', [s.shinring(side, z, o, 3.4, (0, 359), 40) for z, o in ((top + .034, .012), (top + .022, .024), (.262, .021), (.252, .012))], s.m, .008, sharp=20); shell('shin_block', [s.shinring(side, z, o, 3.4, (0, 359), 40) for z, o in ((.252, .011), (.240, .019), (.146, .022), (.134, .013))], s.m, .008, sharp=20); Z = s.shinS(side, top + .02, .14, .016, 3.4); pane('shin_key', Z, [(62, top + .012), (118, top + .012), (106, .170), (74, .170)], .017, .011, s.m, sub=4, flat=.2)
            shell('foot_block', [cross(d1 - .165, .018, .045), cross(d1 - .062, .017, .0165)], s.m, .006, closed=False, sharp=24); R = [cross(d1 - .088, .014, .0165), cross(d1 - .078, .024, .0165), cross(d1 - .016, .021, .0165)]; e = s.toe(R[2]); R += [[p.lerp(e, k) + D * d for p in R[2]] for k, d in ((.20, .024), (.42, .036), (.95, .038))]; shell('toe_block', R, s.m, .006, closed=False, sharp=20)

class Dawnmetal(Top):
    """Poured, not built. Long unbroken plates taper to points, and one arc runs from the helmet through the shoulders into the chest."""
    m = 'dawnmetal'; shirt = glove = trousers = boot = 'duskcloth'
    def leaf(s, name, path, W, w, drop, th=.007, n=26, k=17, m=None):
        """A long curved plate along a path, rounded across its width and drawn to a point where w falls to zero."""
        f = lambda t: bez(path, t); W = Vector(W).normalized(); G = []
        for i in range(n):
            t = i / (n - 1); d = (f(min(1, t + .01)) - f(max(0, t - .01))).normalized(); q = (W - d * W.dot(d)).normalized(); N_ = d.cross(q); N_ = N_ if N_.z > 0 or abs(N_.z) < .2 and N_.x * path[-1][0] > 0 else -N_; G.append([f(t) + q * max(w(t), .0012) * math.sin(e) - N_ * drop(t) * (1 - math.cos(e)) for e in [math.radians(-82 + 164 * j / (k - 1)) for j in range(k)]])
        return shell(name, G, m or s.m, th, closed=False, sharp=80)
    def helmet(s):
        R = s.head(); T_ = s.top; cy = s.cy; b_ = T_ - .066; H = [(T_ - .215, 1.05), (T_ - .15, 1.01), (T_ - .10, 1.0), (b_, 1.0)] + [(b_ + .090 * math.sin(q), max(.004, math.cos(q)) ** .80) for q in [j * math.pi / 2 / 9 for j in range(1, 10)]]; S = Surf([R(z, k, .003, 2.1, 72) for z, k in H], [z for z, k in H]); hi = H[-1][0]
        def low(u):   # one sweeping edge: a small point at the brow, long points at the jaw, a soft curve behind
            a = abs((u - 90 + 180) % 360 - 180); jaw = T_ - s.z(.196, .186)
            if a < 40: return b_ - .010 + .016 * (a / 40) ** .7
            if a < 64: x = (a - 40) / 24; return b_ + .006 + (jaw - b_ - .006) * (x * x * (3 - 2 * x))
            x = (a - 64) / 116; return jaw + .036 * math.sin(math.pi * x) ** 1.2 - .004 * x
        s.sheet('helm', S, 0, 360, low, lambda u: hi, s.m, 144, 20, closed=True)
        fin3('arc', [(0, cy - s.ry - .012, b_ - .014), (0, cy - s.ry * 1.10, T_ + .110), (0, cy + s.ry * 1.45, T_ + .125), (0, cy + s.ry + .058, T_ - .135)], (0, 0, 1), lambda t: .002 + .022 * math.sin(math.pi * t) ** .8, lambda t: .0025 + .009 * math.sin(math.pi * t), s.m, 40, .3)
    def torso(s):
        s.chest(); s.cloth(); w0, a = s.waist, s.arm; o = s.plates('breast', [w0 + .030 + (s.hi - w0 - .030) * k / 11 for k in range(12)], (.013, .013, .014, .015, .016, .017, .018, .018, .017, .016, .015, .014), s.m, 2.4, (.0, .002, .004, .007, .009, .010, .010, .008, .005, .002), .10); s.yoke(s.m, 2.3, sharp=80); S = s.trunk(.015, 2.4); f = s.z(1., .87)
        s.sheet('waist', S, 0, 360, lambda u: w0 - .046, lambda u: w0 + .060 + .070 * max(0, math.cos(math.radians(u - 90))) ** 5 + .060 * max(0, math.cos(math.radians(u - 270))) ** 5, s.m, 96, 8, off=.005, closed=True)
        for sg in (1, -1):
            C = [(sg * .150 * f, a + .016), (sg * .140 * f, a - .110 * f), (sg * .050 * f, a - .180 * f), (sg * .002, w0 + .098)]; s.ribbon('chest_arc', o, C, lambda t: .003 + .017 * (1 - t) ** .7, lambda t: .004 + .009 * (1 - t), s.m, .004, 34); P = [bez([(x, z, 0) for x, z in C], .04 + .94 * i / 40) for i in range(41)]; tube('inlaid_line', [p + FR * (.0065 + .0085 * (1 - i / 40)) for i, p in enumerate(s.surf(o, [(p.x, p.y) for p in P], .0))], .0030, 'innerlight', 6, False)
        for side, sg in SIDES:
            h, t, A, out = s.shoulder(side, sg); s.cap(side, sg, 1.16, h=.054, sq=2.); shell('arm_plate', [s.armring(side, k_, .013, 2.1, 30) for k_ in (.10, .22, .34, .46, .58, .68)], s.m, .005, sharp=80); g = lambda t: math.sin(math.pi * min(1, .16 + .84 * t)) ** .75
            s.leaf('shoulder_leaf', [h + A * .06 * f + out * .070 * f + UP * .012, h + out * .085 * f + A * .10 * f, h + A * .20 * f + out * .070 * f, h + A * .262 * f + out * .056 * f], FR, lambda t: .078 * f * (1 - t) ** .6, lambda t: .062 * f * (1 - t) ** .5)
            s.leaf('shoulder_arc', [h - out * .085 * f + UP * .060 * f, h - out * .010 * f + UP * .112 * f, h + out * .085 * f + UP * .092 * f, h + out * .160 * f + UP * .006 * f], FR, lambda t: .100 * f * g(t), lambda t: .070 * f * g(t))
    def gloves(s):
        for side, q in SIDES:
            s.gloveskin(side); S = s.foreS(side, .013, 2.1); u0 = s.outU(S, q, .6); s.sheet('cuff', S, 0, 360, lambda u: .44 - .12 * max(0, math.cos(math.radians(u - u0))) ** 3, lambda u: .98, s.m, 60, 9, closed=True, puff=.004); P_, n, ax = s.handframe(side, q, .42); slab('hand_plate', P_ + n * .006, ax.cross(n), ax, 'M 0,3.8 Q 2.8,3.0 2.4,0 Q 1.8,-2.8 0,-4.6 Q -1.8,-2.8 -2.4,0 Q -2.8,3.0 0,3.8', s.m, .0045, curve=2.2)
    def legs(s):
        s.legskin(); w0 = s.waist; b = s.b; zs = [w0 + .014 - .033 * i for i in range(10)]; H = Surf([s.hipring(z, .015 + .010 * i / 9, 2.3, n=72) for i, z in enumerate(zs)], zs); c = lambda u, m_: max(0, 1 - abs((u - m_ + 180) % 360 - 180) / 34); pt = lambda u, m_, w, L: w0 - .030 - L * max(0, 1 - (abs((u - m_ + 180) % 360 - 180) / w) ** 1.12)
        s.sheet('hip_band', H, 0, 360, lambda u: w0 - .060, lambda u: w0 + .012, s.m, 72, 5, closed=True)
        for m_, w, L, o in ((0, 78, .165, .010), (180, 78, .165, .010), (90, 56, .250, .018), (270, 62, .225, .016)): s.sheet('fauld', H, m_ - w, m_ + w, lambda u, m_=m_, w=w, L=L: pt(u, m_, w, L), lambda u: w0 - .020, s.m, 34, 9, off=o)
        for side, sg in SIDES:
            S = s.thigh(side, .012, 2.2); s.sheet('thigh', S, 0, 360, lambda u: .18, lambda u: .84 + .06 * math.cos(math.radians(u - 90)), s.m, 60, 12, closed=True)
    def boots(s):
        for side, q in SIDES:
            top = s.z(.335, .325); s.bootskin(side, top + .02); cross, D, S_, d0, d1 = s.foot(side); s.D_ = D; kz = s.b.B[side + 'Leg'][0].z; n = 12; zs = [.122 + (kz + .085 - .122) * i / n for i in range(n + 1)]; Z = Surf([s.clear(boxy(s.level(side, z, 'Leg', 'Foot', 'UpLeg'), .015 + .010 * max(0, 1 - abs(z - kz) / .10), 2.2, 72), .015, .02) for z in zs], zs).smooth(4)
            s.sheet('greave', Z, 0, 360, lambda u: .134 - .010 * math.cos(math.radians(u - 90)), lambda u: top + .020 + (kz + .080 - top - .020) * max(0, math.cos(math.radians(u - 90))) ** 2.0, s.m, 120, 18, closed=True); s.toecap(cross, d1, .070, .016, .165)

SETS.update(ashsteel=Ashsteel, hollowglass=Hollowglass, deepwrought=Deepwrought, dawnmetal=Dawnmetal)
if __name__ == '__main__': run()
