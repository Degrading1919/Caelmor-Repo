"""Hide and cloth sets, on the same five pieces as the metal armour. Reference for the slots: pre-Evolution of Combat RuneScape gives
ranged and magic users the same head, body, legs, hands and feet slots in leather and cloth (https://oldschool.runescape.wiki/w/Leather_armour)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from armour_sets import *
RAMPS.update({'boaredge': ('#4e3221', '#75513a', '#946a49', '#bd9468'), 'thread': ('#6b5636', '#a78a5c', '#c9ab7c', '#ead4aa'), 'bristle': ('#0d0805', '#1d120b', '#2f1f14', '#6f5238'), 'pondcloth': ('#1a2628', '#30464a', '#48656a', '#7c9a9d'),
 'mossdye': ('#2f3722', '#566340', '#7c8a5c', '#aab788'), 'rope': ('#4f3f26', '#8a7046', '#b89a66', '#e0c898'), 'undermoss': ('#1a2018', '#333d2e', '#4b5742', '#77846a')})
N72 = 72
def arc(R, a0, a1, step=2): k = [int(round(a / 5)) for a in (a0, a1)]; return [R[j % N72] for j in range(k[0], k[1] + 1, step)] if (k[1] - k[0]) % step == 0 else [R[j % N72] for j in range(k[0], k[1], step)] + [R[k[1] % N72]]

class Soft(Worn):
    def neckcloth(s):
        """Shirt cloth up the neck and the back of the head, so no bare neck shows under the head piece."""
        cy = s.b.B['Head'][0].y; s.b.skin('neckcloth', s.shirt, lambda v, g: s.neck - .05 < v.z < s.neck + .004 + .058 * max(0, min(1, (v.y - cy + .020) / .045)) and (g == 'Neck' or 'Spine' in g or g == 'Head' and v.y > cy - .005), .006)
    def lay(s, C, Y, gap=.012, keep=0):
        """Push a draped layer out until it lies over the points Y of the layers below it."""
        pol = lambda p: math.atan2(p.y - .03, p.x); rad = lambda p: math.hypot(p.x, p.y - .03); Y = [(p.z, pol(p), rad(p)) for p in Y]
        def over(p): a = pol(p); m = max([q[2] for q in Y if abs(q[0] - p.z) < .014 and abs((q[1] - a + math.pi) % TAU - math.pi) < .10] or [0]) + gap; f = rad(p); return Vector((p.x * m / f, .03 + (p.y - .03) * m / f, p.z)) if m > max(f, gap + .001) else p
        C = C[:keep] + [[over(p) for p in R] for R in C[keep:]]
        for _ in range(2): C = C[:keep] + [[max((R[j - 1] + 2 * R[j] + R[(j + 1) % len(R)]) / 4, R[j], key=rad) for j in range(len(R))] for R in C[keep:]]
        return C
    def rest(s, C, objs, gap=.012, cap=.06):
        """Lift a draped layer until it lies on top of objs. lay() and clear() only push sideways, which does nothing on the flat top of a shoulder."""
        from mathutils.bvhtree import BVHTree
        bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); V, F = [], []
        for o in objs: e = o.evaluated_get(dg); m = e.to_mesh(); k = len(V); V += [o.matrix_world @ v.co for v in m.vertices]; F += [[k + i for i in p.vertices] for p in m.polygons]; e.to_mesh_clear()
        T = BVHTree.FromPolygons(V, F); need = []
        for R in C:
            q = []
            for p in R:
                h = [T.ray_cast(p + Vector((dx, dy, .30)), -UP)[0] for dx, dy in ((0, 0), (.008, 0), (-.008, 0), (0, .008), (0, -.008))]; g = max([v.z for v in h if v] or [-9]) + gap - p.z; q.append(g if 0 < g < cap else 0.)
            need.append(q)
        n, w = len(C), len(C[0]); raw = need
        for _ in range(24): need = [[max(raw[i][j], (need[max(0, i - 1)][j] + need[min(n - 1, i + 1)][j] + need[i][(j - 1) % w] + need[i][(j + 1) % w]) / 4) for j in range(w)] for i in range(n)]
        return [[p + UP * g for p, g in zip(R, q)] for R, q in zip(C, need)]
    def edged(s, name, rings, m, em, th=.009, r=.0036, bev=.002):
        """Thick open slab with a lighter rim all the way round."""
        o = shell(name, rings, m, th, closed=False, sharp=50, bev=bev); B = list(rings[0]) + [q[-1] for q in rings[1:-1]] + list(rings[-1])[::-1] + [q[0] for q in rings[1:-1]][::-1]
        tube(name + '_rim', B, r, em, 6); return o
    def cross(s, P, N_, U, w=.016, h=.013, m='thread', r=.0034):
        N_ = Vector(N_).normalized(); U = (Vector(U) - N_ * Vector(U).dot(N_)).normalized(); V_ = N_.cross(U)
        for e in (-1, 1): tube('stitch', [P + U * -w + V_ * -h * e - N_ * .003, P + U * -w * .5 + V_ * -h * .5 * e + N_ * .004, P + N_ * .006, P + U * w * .5 + V_ * h * .5 * e + N_ * .004, P + U * w + V_ * h * e - N_ * .003], r, m, 6, False)
    def body_ring(s, z, o, sq=2.8, lim=None): return s.clear(boxy(s.W(z, lim), o, sq, N72), o)
    def out(s, R, j): P = R[j % N72]; C = sum(R, Vector()) / len(R); d = P - C; d.z = 0; return P, d.normalized()
    def loose(s, zs, os, lim=None, sq=2.6):
        """Straight-hanging cloth: every ring is at least as wide as the ring above it."""
        out = []; C = None
        for z, o in zip(zs, os):
            R = s.body_ring(z, o, sq, lim); c = Vector((0, sum(p.y for p in R) / N72, z))
            if out:
                P = out[-1]; R = [max((p, Vector((q.x, q.y, z))), key=lambda v: (Vector((v.x, v.y, z)) - c).length) for p, q in zip(R, P)]
            out.append(R)
        return out

    def smooth(s, G, o, it=8):
        """Relax a stack of rings round and down, so loose cloth has no hard fold lines, then keep it off the skin."""
        for _ in range(it): n = len(G[0]); G = [[(G[i][j - 1] + G[i][j] * 2 + G[i][(j + 1) % n]) / 4 for j in range(n)] for i in range(len(G))]; G = [G[0]] + [[Vector(((a.x + 2 * p.x + c.x) / 4, (a.y + 2 * p.y + c.y) / 4, p.z)) for a, p, c in zip(G[i - 1], G[i], G[i + 1])] for i in range(1, len(G) - 1)] + [G[-1]]
        return [s.clear(R, o[min(i, len(o) - 1)] if isinstance(o, tuple) else o, .03) for i, R in enumerate(G)]

class Boarhide(Soft):
    """Few large slabs with raw pale edges, wide cross stitches, wooden toggles, and a low bristle ridge on each shoulder."""
    m = 'boarhide'; shirt = 'pondcloth'; glove = 'softhide'; trousers = 'softhide'; boot = 'darkhide'
    def helmet(s):
        R = s.head(); T_ = s.top; brow = T_ - .066; full = lambda z, k, o=0.: R(z, k, o, 2.5, N72)
        L = [full(z, k, .003) for z, k in ((brow, 1.0), (T_ - .040, .985), (T_ - .008, .84), (T_ + .010, .56), (T_ + .017, .22))]; shell('lining', [full(z, k, -.004) for z, k in ((brow + .004, 1.), (T_ - .040, .985), (T_ - .008, .84), (T_ + .008, .5), (T_ + .010, .02))], 'softhide', .003, sharp=60)
        for a, b in ((-85, 85), (95, 265)): s.edged('cap_slab', [arc(q, a, b) for q in L], s.m, 'boaredge', .008)
        for z, k, j in ((brow + .020, 1., 18), (T_ - .028, .95, 18), (brow + .020, 1., 54), (T_ - .028, .95, 54)): P, d = s.out(full(z, k, .006), j); s.cross(P, d, XX)
        s.cross(Vector((0, s.cy, T_ + .021)), UP, XX)
        for a, b in ((-85, 35), (145, 265)):   # ear and neck flaps, open at the face
            s.edged('flap', [arc(R(z, k, .006, 2.5, N72), a, b) for z, k in ((T_ - s.z(.170, .166), 1.0), (T_ - .115, .99), (brow - .002, 1.0))], s.m, 'boaredge', .007)
        for z in (T_ - .100, T_ - .145): P, d = s.out(R(z, 1., .010, 2.5, N72), 54); s.cross(P, d, XX)
    def torso(s):
        s.chest(); s.cloth(); w0 = s.waist; s.under('jerkin', 'softhide', .009, .03, w0 - .006, grow=lambda v: .006 * max(0, (w0 + .02 - v.z) / .1))
        zs = [w0 + .014 + (s.hi - w0 - .014) * k / 7 for k in range(8)]; R = [s.body_ring(z, .020, 3.0) for z in zs]
        for a, b in ((10, 85), (95, 170)): s.edged('front_slab', [arc(q, a, b, 1) for q in R], s.m, 'boaredge')
        s.edged('back_slab', [arc(q, 190, 350, 2) for q in R], s.m, 'boaredge')
        for i in (1, 3, 5):   # side lacing
            for j in (0, 36): P, d = s.out(R[i], j); s.cross(P + d * .002, d, FR, .024, .017)
        for i in (1, 3, 5):   # wooden toggles on the front opening
            P, d = s.out(R[i], 18); P = P + d * .009; tube('toggle', [P + XX * x for x in (-.030, -.022, 0, .022, .030)], .0072, 'timber', 8, False); tube('loop', [P + XX * -.036 - d * .006, P + XX * -.012 + d * .005, P + XX * .012 + d * .005, P + XX * .036 - d * .006], .0030, 'thread', 6, False)
        ny, nk = (.034 if s.f else .052), s.z(.072, .062)
        top = R[-1]; ring = lambda z, k, dy: [Vector((0, ny - dy, z)) + XX * nk * k * math.cos(math.radians(5 * j)) + FR * nk * k * .95 * math.sin(math.radians(5 * j)) for j in range(N72)]; Y = [top, s.clear([a.lerp(b, .5) + UP * .008 for a, b in zip(top, ring(s.neck - .050, 1.28, 0))], .018, .05), s.clear(ring(s.neck - .044, 1.30, 0), .014)]
        for a, b in ((10, 85), (95, 170)): s.edged('yoke_front', [arc(q, a, b, 1) for q in Y], s.m, 'boaredge', .007)
        s.edged('yoke_back', [arc(q, 190, 350, 2) for q in Y], s.m, 'boaredge', .007)
        cx, O2 = s.band([w0 - .02 * i for i in range(8)], .030, 3.0, N72); low = [[cx + v * k + UP * z for v in O2] for z, k in ((w0 - .012, .97), (w0 - .070, 1.03), (w0 - .135, 1.09))]   # the vest hangs past the belt as a short split skirt
        for a, b in ((12, 85), (95, 168)): s.edged('front_skirt', [arc(q, a, b, 1) for q in low], s.m, 'boaredge', .007)
        s.edged('back_skirt', [arc(q, 192, 348, 2) for q in low], s.m, 'boaredge', .007)
        for j in (0, 36): P, d = s.out(low[1], j); s.cross(P + d * .002, d, FR, .024, .017)
        f = s.belt('softhide'); slab('buckle', (0, f - .002, w0 - .011), XX, UP, 'M -3.0,2.4 L 3.0,2.4 L 3.0,-2.4 L -3.0,-2.4', 'copper', .006); slab('buckle_in', (0, f - .0065, w0 - .011), XX, UP, 'M -1.7,1.2 L 1.7,1.2 L 1.7,-1.2 L -1.7,-1.2', 'copper.dark', .003)
        for side, sg in SIDES:
            h, t, A, out = s.shoulder(side, sg); f = s.z(1., .88); N_ = (out * .72 + UP * .70).normalized(); O = h + out * .012 + UP * .004; dome('shoulder_slab', O, N_, FR, .092 * f, .104 * f, .058 * f, s.m, .009, 28, 6, sq=3.2)
            U = (FR - N_ * FR.dot(N_)).normalized(); V_ = N_.cross(U); se = lambda a: U * .092 * f * math.copysign(abs(math.cos(a)) ** (2 / 3.2), math.cos(a)) + V_ * .104 * f * math.copysign(abs(math.sin(a)) ** (2 / 3.2), math.sin(a)); tube('slab_rim', [O + se(j * TAU / 32) for j in range(32)], .0050, 'boaredge', 6)
            for i, side_ in [(i, e) for i in range(7) for e in (-1, 1)]:   # bristles: solid wedges in one low strip, front to back over the cap
                q = -1 + 2 * i / 6; b0 = O + U * q * .062 * f + N_ * (.058 * f * math.sqrt(max(.05, 1 - (q * .70) ** 2)) - .009) + V_ * .017 * side_; g = .024 + .005 * (i % 2); fin3('bristle', [b0 - N_ * .004, b0 + N_ * g * .5 - U * .006 + V_ * .004 * side_, b0 + N_ * g * .9 - U * .018 + V_ * .012 * side_, b0 + N_ * g - U * .034 + V_ * .014 * side_], U, lambda t: .0185 * (1 - t) ** .55 + .001, lambda t: .015 * (1 - t) ** .6 + .001, 'bristle', 7, .5)
            s.edged('sleeve', [arc(s.armring(side, k, .018, 2.6, N72), 0, 355, 3) for k in (.16, .34, .52)], s.m, 'boaredge', .007)
    def gloves(s):
        for side, q in SIDES:
            s.gloveskin(side); s.edged('cuff', [s.fore(side, k, o, 2.8, 26, math.radians(-150), math.radians(168)) for k, o in ((.36, .021), (.64, .016), (.95, .012))], s.m, 'boaredge', .007)
            h, t = s.b.B[side + 'ForeArm']; A = (t - h).normalized()
            for k in (.62,): R = s.fore(side, k, .019, 2.8, N72); P, d = s.out(R, 18); d = (P - h.lerp(t, k)); d = (d - A * d.dot(A)).normalized(); s.cross(P, d, A.cross(d), .017, .013)
            P_, n, ax = s.handframe(side, q); slab('hand_slab', P_ + n * .006, ax.cross(n), ax, 'M -2.7,2.7 L 2.7,2.7 L 2.5,-2.7 L -2.5,-2.7', s.m, .006, curve=2.4)
    def legs(s):
        s.legskin(); w0 = s.waist; shell('hip_band', [s.hipring(w0 + .012, .014), s.hipring(w0 - .050, .016)], 'softhide', .006, sharp=60)
        for side, sg in SIDES:   # laced hide leggings with one thigh slab; no knee plates, so the set stays light
            s.edged('thigh_slab', [s.leg(side, k, .014, 2.6, (22, 158), 21) for k in (.36, .50, .64, .74)], s.m, 'boaredge', .007); s.straps(side, (.42, .62), 'darkhide', .010)
            a = 0 if sg > 0 else 180
            for k in (.46, .60, .74, .88): P = s.leg(side, k, .012, 2.4, (a, a + 1), 2)[0]; s.cross(P, Vector((sg, 0, 0)), FR, .020, .015)
            for z in (.43, .37): c = s.level(side, z, 'Leg'); P = boxy(c, .012, 2.4, 2, math.radians(a), math.radians(a + 1))[0]; s.cross(P, Vector((sg, 0, 0)), FR, .018, .014)
    def boots(s):
        for side, q in SIDES:
            top = s.z(.335, .325); s.bootskin(side, top); cross, D, S_, d0, d1 = s.foot(side)
            s.edged('shin_slab', [s.shinring(side, z, o, 2.6, (-28, 208), 25) for z, o in ((top + .030, .021), (top - .04, .016), (.215, .014), (.150, .014))], s.m, 'boaredge', .007)
            shell('boot_back', [boxy(s.level(side, z, 'Leg', 'Foot'), .010, 2.4, 14, math.radians(200), math.radians(340)) for z in (top + .012, .160)], 'softhide', .004, closed=False)
            for z in (.270,): R = s.shinring(side, z, .019, 2.6, (89, 91), 3); s.cross(R[1], FR, XX, .018, .014)
            e = [cross(d1 - .100, .011, .015), cross(d1 - .060, .011, .015), cross(d1 - .034, .010, .015)]; c = s.toe(e[2]); e += [[p.lerp(c, k) + D * d for p in e[2]] for k, d in ((.10, .028), (.38, .043), (.94, .049))]; shell('toe_slab', e, s.m, .006, closed=False, sharp=60); tube('toe_rim', e[0], .0048, 'boaredge', 6, False)

class Homespun(Soft):
    """Loose oatmeal cloth: a straight tunic with a rope belt, front and back panels with an uneven hem, one square patch, a slack hood."""
    m = 'homespun'; shirt = 'undermoss'; glove = 'softhide'; trousers = 'undermoss'; boot = 'softhide'
    cord = 'rope'; roll = .0100; flare = 1.; drop = 0.
    def hem(s, R, a=.012, seed=0.): return [p + UP * a * (math.sin(j * TAU / len(R) * 3 + seed) + .6 * math.sin(j * TAU / len(R) * 7 + 2 * seed)) for j, p in enumerate(R)]
    def patch(s, P, N_, U, w=3.0, m='mossdye'):
        N_ = Vector(N_).normalized(); U = (Vector(U) - N_ * Vector(U).dot(N_)).normalized(); V_ = N_.cross(U); slab('patch', P + N_ * .002, U, V_, f'M {-w},{w * .92} L {w * .94},{w} L {w},{-w * .94} L {-w * .95},{-w}', m, .005)
        for x, y, d in ((0, 1, V_), (0, -1, V_), (1, 0, U), (-1, 0, U)):
            for e in (-.5, .5): c = P + N_ * .006 + (U * (x or e) + V_ * (y or e)) * w / 100; tube('stitch', [c - d * .008, c + N_ * .003, c + d * .008], .0024, 'thread', 6, False)
    def helmet(s):
        R = s.head(); T_ = s.top; brow = T_ - .040; F = lambda z, k, o, dy=0.: R(z, k, o, 2.0, N72, dy=dy); neck = s.z(1.521, 1.439); ny, nk = (.034 if s.f else .052), s.z(.072, .062); s.b.section
        low = [Vector((p.x, p.y, brow - .120 * (.5 - .5 * math.sin(math.radians(5 * j))) ** 1.5)) for j, p in enumerate(F(brow, 1.17, .019, -.002))]   # the crown cloth falls to the nape in one piece
        arch = lambda P: [p + UP * (.010 - .026 * min(1, abs(p.x) / (s.rx * .95)) ** 2) if p.y < s.cy else p for p in P]; low = arch(low)   # soft arched brow, not a straight rim
        shell('hood_top', [low] + [F(z, k, o, dy) for z, k, dy, o in ((brow + .012, 1.10, -.004, .016), (T_ - .012, 1.05, .006, .016), (T_ + .014, .88, .024, .014), (T_ + .034, .60, .048, .010), (T_ + .041, .34, .074, .006), (T_ + .034, .15, .098, .002), (T_ + .018, .01, .114, 0.))], s.m, .006, sharp=80)
        dome('hood_tip', Vector((0, s.cy + .110, T_ + .017)), Vector((0, .5, .86)), XX, .020, .020, .012, s.m, .004, 16, 5)
        L = ((neck + .004, 1.16, .020), (neck + .034, 1.04, .016), ((neck + T_ - .140) / 2 + .02, 1.05, .012), (T_ - .140, 1.05, .004), (T_ - .090, 1.06, -.002), (brow + .003, 1.06, -.006)); G = [arc(F(z, k, .016, dy), 136, 404, 2) for z, k, dy in L]; shell('hood_side', G, s.m, .006, closed=False, sharp=80)
        E = [q[0] for q in G] + arch(arc(F(brow, 1.12, .020, -.004), 48, 132, 2))[::-1] + [q[-1] for q in G][::-1]; tube('hood_edge', E, s.roll, s.m, 8, False)
        if not hasattr(s.b, 'tree'): s.clear(G[0], .001)
        def drape(z, kx, ky, up, o, fold):   # cowl: a loose ring that settles on the shoulders
            P = []
            for j in range(N72):
                a = math.radians(5 * j); w = 1 + fold * math.cos(a * 5 + .6); p = Vector((nk * kx * w * math.cos(a), ny - nk * ky * w * math.sin(a), z + up * math.cos(a) ** 2)); h = s.b.tree.ray_cast(p + UP * .055, -UP); p.z -= .030 * max(0, math.sin(a)); P.append(Vector((p.x, p.y, max(p.z, h[0].z + o))) if h[0] and math.sin(a) < .3 and h[0].z < neck + .02 else p)
            return s.clear(P, o * .8, .05) if z < neck - .015 else P
        C = [drape(neck + .040, 1.42, 1.42, 0, .02, .0), drape(neck + .012, 1.72, 1.66, 0, .032, .02), drape(neck - .024, 2.02, 1.82, .006, .034, .03), drape(neck - .064, 2.34, 1.98, .024, .034, .035), drape(neck - .104, 2.62, 2.10, .046, .034, .04)]; C = [[(R_[j - 1] + 2 * R_[j] + R_[(j + 1) % N72]) / 4 for j in range(N72)] for R_ in C]
        shell('cowl', C, s.m, .007, sharp=80); tube('cowl_hem', C[-1], s.roll * .75, s.m, 8); tube('cowl_roll', C[0], .0130, s.m, 8)
        P, d = s.out(C[3], 28); s.patch(P, (d + UP * .8), UP.cross(d), 2.3)
    def torso(s):
        W = s.chest(); s.cloth(); w0 = s.waist; b = s.b
        s.under('tunic_top', s.m, .015, .10, s.arm - .10, -.016); zs = [s.hi + .004, s.arm - .035, s.arm - .09, s.arm - .14]; U = s.loose(zs, (.018, .020, .022, .022))
        cx, O_ = s.band([w0 + .012 - .012 * i for i in range(4)], .024, 2.6, N72); at = lambda z, k: [cx + v * k + UP * z for v in O_]
        z0 = zs[-1]; low = [[p.lerp(q, e) + UP * (z0 + (w0 + .020 - z0) * k - p.lerp(q, e).z) for p, q in zip(U[-1], at(w0 + .020, 1.0))] for k, e in ((.35, .22), (.65, .50), (.88, .78), (1., 1.))]; G = s.smooth(U + low + [at(w0 - .004, 1.0)], (.026, .026, .025, .024, .018, .014)); shell('tunic', G, s.m, .006, sharp=80)
        cy, O2 = s.band([w0 - .02 - .02 * i for i in range(6)], .046, 2.6, N72); lower = lambda z, k, e: [(cx + v).lerp(cy + u * k, e) + UP * z for v, u in zip(O_, O2)]
        K_ = s.smooth([at(w0 - .006, 1.0), lower(w0 - .030, 1.02, .85), lower(w0 - .080, 1.09, 1.), s.hem(lower(w0 - .125, 1.16, 1.), .007, 1.)], .020); shell('tunic_skirt', K_, s.m, .006, sharp=80)
        for z in (w0 + .013, w0 - .003): tube(s.cord, at(z, 1.035), .0085, s.cord, 8)
        f = min(p.y for p in at(w0, 1.035)); c = Vector((.020, f - .010, w0 + .004)); dome('knot', c, FR, XX, .018, .015, .014, s.cord, .004, 14, 4)
        for x, l in ((-.012, .120), (.014, .155)): tube('rope_end', [c + Vector((x * .3, -.004, -.006)), c + Vector((x, -.016, -.05)), c + Vector((x * 1.5, -.024, -l))], .0068, s.cord, 7, False); dome('end_knot', c + Vector((x * 1.5, -.024, -l + .004)), -UP, XX, .0105, .0105, .016, s.cord, .003, 10, 4)
        j = 22; P, d = s.out(U[3], j); s.patch(P + d * .001, d, UP.cross(d), s.z(3.4, 2.9))
        ny, nk = (.034 if s.f else .052), s.z(.072, .062); tube('neck_roll', [Vector((0, ny, s.neck - .030 - .020 * max(0, math.sin(j * TAU / 32)))) + XX * nk * 1.20 * math.cos(j * TAU / 32) + FR * nk * 1.22 * math.sin(j * TAU / 32) for j in range(32)], .0125, s.m, 8)
        for side, sg in SIDES: shell('sleeve', [s.armring(side, k, o, 2.2, 30) for k, o in ((.06, .022), (.22, .026), (.42, .030), (.62, .034), (.80, .038))], s.m, .006, sharp=70); tube('sleeve_roll', s.armring(side, .80, .039, 2.2, 30), .0115, s.m, 8); tube('sleeve_roll', s.armring(side, .73, .036, 2.2, 30), .0085, s.m, 8)
    def gloves(s):
        for side, q in SIDES:
            s.gloveskin(side)
            for i in range(5): k = .42 + .115 * i; o = .013 - .0008 * i; R0, R1 = s.fore(side, k, o, 2.2, 24), s.fore(side, k + .135, o + .0015, 2.2, 24); tl = lambda R, e: [p + UP * e * math.sin(j * TAU / 24) for j, p in enumerate(R)]; shell('wrap', [tl(R0, .008), tl(R1, .008)], s.m, .004, sharp=70)
            tube('wrap_tie', s.fore(side, .50, .017, 2.2, 24), .0048, s.cord, 6)
    def legs(s):
        s.legskin(); w0 = s.waist; b = s.b; ids = b.group('Hips', 'Spine', 'LeftUpLeg', 'RightUpLeg', 'LeftLeg', 'RightLeg'); lo = s.z(.36, .345) - s.drop; out = []
        shell('waistband', [s.hipring(w0 + .012, .013), s.hipring(w0 - .040, .014)], s.m, .005, sharp=60)
        for i, z in enumerate([w0 - .030 + (lo - w0 + .030) * k / 12 for k in range(13)]):   # panels hang straight from the widest point
            R = s.clear(boxy(b.section(Vector((0, .02, z)), Vector((0, .02, z + 1)), 0, ids, .02), .016, 2.6, N72), .022, .06)
            if out: R = [Vector((p.x if abs(p.x) > abs(q.x) else q.x, p.y if abs(p.y - .02) > abs(q.y - .02) else q.y, z)) for p, q in zip(R, out[-1])]
            out.append(R)
        out = s.smooth(out, .018, 5); n = len(out)
        for i, R in enumerate(out):   # three broad folds per panel, opening toward a slight flare at the hem
            t = (i / (n - 1)) ** 1.2; out[i] = [Vector((p.x * (1 + .10 * t * s.flare), .02 + (p.y - .02) * (1 + .16 * t * s.flare), p.z)) + Vector((p.x, p.y - .02, 0)).normalized() * (.050 * t * abs(math.cos(math.radians(5 * j - 90) * 3.375)) ** .8) for j, p in enumerate(R)]
        out[-1] = s.hem(out[-1], .009, .7)
        for n_, a, e in (('front_panel', 10, 170), ('back_panel', 190, 350)):
            me = shell(n_, [arc(R, a, e, 1) for R in out], s.m, .006, closed=False, sharp=70).data; tn = me.attributes.get('tone') or me.attributes.new('tone', 'FLOAT', 'POINT'); zt, zb = out[0][0].z, lo
            for i, v in enumerate(me.vertices): q = math.atan2(-(v.co.y - .02), v.co.x); tn.data[i].value = -.30 * max(0, min(1, (zt - v.co.z) / (zt - zb))) * (1 - abs(math.cos((q - math.pi / 2) * 3.375))) ** 2   # painted shade in the fold valleys
        s.panels = out
        for n_, a, e in (('front_hem', 10, 170), ('back_hem', 190, 350)): tube(n_, arc(out[-1], a, e, 2), .0065, s.m, 6, False)
        P, d = s.out(out[9], 23); s.patch(P + d * .001, d, UP.cross(d), 3.8, 'undermoss')
    def boots(s):
        for side, q in SIDES:
            top = s.z(.300, .290); s.bootskin(side, top); cross, D, S_, d0, d1 = s.foot(side)
            shell('boot_cuff', [s.hem(s.shinring(side, top + .012, .024, 2.2, (0, 355), 30), .004, .5), s.shinring(side, top - .045, .019, 2.2, (0, 355), 30), s.hem(s.shinring(side, top - .085, .021, 2.2, (0, 355), 30), .006, 1.4)], s.m, .005, sharp=70)
            for z in (top - .030, top - .046): tube('boot_rope', s.shinring(side, z, .025, 2.2, (0, 355), 30), .0056, s.cord, 6)
            e = [cross(d1 - .115, .009, .015), cross(d1 - .070, .009, .015), cross(d1 - .034, .009, .015)]; c = s.toe(e[2]); e += [[p.lerp(c, k) + D * d for p in e[2]] for k, d in ((.12, .026), (.45, .040), (.94, .045))]; shell('toe_cloth', e, s.boot, .005, closed=False, sharp=70); tube('toe_seam', e[0], .0040, s.cord, 6, False)

SETS.update(boarhide=Boarhide, homespun=Homespun)
if __name__ == '__main__': run()
