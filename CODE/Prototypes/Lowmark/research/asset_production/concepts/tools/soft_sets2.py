"""Goat leather (ranged) and Ridge wool (magic). One signature per set: a fleece collar, and a bell-shaped mantle."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from soft_sets import *

class Goatleather(Soft):
    """A broadly quilted coat with a full fleece collar, horn toggles, and fleece at cuffs, hem and boots."""
    m = 'goatleather'; shirt = trousers = 'nightwool'; glove = 'darkhide'; boot = 'darkhide'
    def quilt(s, G, amt=.008, cols=6, step=.150, shut=True):
        """Broad lozenges: a soft swell between stitched seams that cross on the diagonal."""
        out = []; n = len(G[0]); N = n if shut else n - 1; zs = [sum(p.z for p in R) / n for R in G]
        for R, z in zip(G, zs):
            c = sum(R, Vector()) / n if shut else (R[0] + R[-1]) / 2; Q_ = []
            for j, p in enumerate(R): u, v = math.pi * cols * j / N, math.pi * z / step; d = p - c; d.z = 0; Q_.append(p + d.normalized() * amt * (abs(math.sin(u + v)) * abs(math.sin(u - v))) ** .5)
            out.append(Q_)
        for sg in (1, -1):
            for m in range(-60, 60):
                P = []
                for R, z in zip(out, zs):
                    x = (m - sg * z / step) / cols * N
                    if 0 <= x < N: q = int(x); p = R[q].lerp(R[(q + 1) % n], x - q); c = sum(R, Vector()) / n; e = p - c; e.z = 0; P.append(p + e.normalized() * .0008)
                    elif len(P) > 2: break
                    else: P = []
                if len(P) > 2: tube('stitched_seam', P, .0030, 'goatleather.dark', 6, False)
        return out
    def dense(s, G, k=4): return [[a.lerp(b, i / k) for a, b in zip(P, Q_)] for P, Q_ in zip(G, G[1:]) for i in range(k)] + [G[-1]]
    def fleece(s, P, r, closed=True, name='fleece'):
        """Thick fleece roll with broad, solid clumps."""
        n = 10; k = len(P); R = []; q = max(3, round(sum((P[(i + 1) % k] - P[i]).length for i in range(k if closed else k - 1)) / (r * 2.6)))
        for i, p in enumerate(P):
            a, b = P[(i - 1) % k] if closed or i else p, P[(i + 1) % k] if closed or i < k - 1 else p; d = (b - a).normalized(); u = d.orthogonal().normalized() if abs(d.z) > .9 else d.cross(UP).normalized(); w = d.cross(u); t = TAU * i / k * q; R.append([p + (u * math.cos(e) + w * math.sin(e)) * r * (.90 + .16 * math.sin(t + 2 * e) * math.cos(3 * e + .5 * t)) for e in [j * TAU / n for j in range(n)]])
        return loft(name, R, 'fleece', 80, closed=closed)
    def toggle(s, P): tube('toggle', [P + XX * x for x in (-.032, -.022, 0, .022, .032)], .0078, 'horn', 8, False); tube('loop', [P + XX * -.042 + UP * .002 - FR * .008, P + XX * -.014 + FR * .005, P + XX * .014 + FR * .005, P + XX * .042 + UP * .002 - FR * .008], .0034, 'darkhide', 6, False)
    def helmet(s):
        R = s.head(); T_ = s.top; b_ = T_ - .058; F = lambda z, k, o=.006: R(z, k, o, 2.2, N72); shell('cap', s.dense([F(z, k) for z, k in ((b_, 1.03), (T_ - .028, 1.03), (T_ - .004, .90), (T_ + .014, .66), (T_ + .022, .36), (T_ + .024, .001))], 3), s.m, .006, sharp=80)
        shell('ear_flap', [arc(R(z, k, .007, 2.2, N72), 128, 412, 2) for z, k in ((T_ - s.z(.172, .166), 1.02), (T_ - .120, 1.02), (b_ + .004, 1.03))], s.m, .008, closed=False, sharp=80); s.fleece([p + UP * .010 for p in F(b_, 1.03, .010)][::2], .0165)
    def torso(s):
        s.chest(); s.cloth(); s.neckcloth(); w0 = s.waist; b = s.b; s.under('coat_top', s.m, .015, .10, s.arm - .10, -.016)
        cx, O_ = s.band([w0 - .02 * i for i in range(8)], .036, 2.6, N72); at = lambda z, k: [cx + v * k + UP * z for v in O_]; zs = [s.hi + .004, s.arm - .035, s.arm - .09, s.arm - .14]; U = s.loose(zs, (.018, .020, .022, .022)); mid = [[p.lerp(q, e) + UP * (zs[-1] + (w0 + .030 - zs[-1]) * k - p.lerp(q, e).z) for p, q in zip(U[-1], at(w0, .97))] for k, e in ((.33, .25), (.66, .6), (1., 1.))]
        G = s.smooth(U + mid, (.026, .025, .024, .023, .018, .016, .014)); shell('coat', s.quilt(s.dense(G)), s.m, .007, sharp=80); low = s.dense([at(w0 + .034, .99), at(w0 - .050, 1.03), at(w0 - .115, 1.10), at(w0 - .165, 1.13)])
        low = s.quilt(low); shell('coat_skirt', low, s.m, .007, sharp=80); s.fleece(low[-1][::2], .0150); f = s.belt('darkhide') - .010; shell('wide_belt', [[cx + v * k + UP * (w0 + z) for v in O_] for z, k in ((.030, 1.13), (-.010, 1.14), (-.032, 1.15))], 'darkhide', .007, sharp=60); slab('buckle', (0, min((cx + v * 1.14).y for v in O_) - .008, w0 - .001), XX, UP, 'M -2.8,2.4 L 2.8,2.4 L 2.8,-2.4 L -2.8,-2.4', 'iron', .006)
        for z in (s.arm - .075, s.arm - .140, s.arm - .205): R = min(G, key=lambda q: abs(q[0].z - z)); i = min(range(len(G) - 1), key=lambda i: abs((G[i][18].z + G[i + 1][18].z) / 2 - z)); a, c = G[i][18], G[i + 1][18]; p = a.lerp(c, max(0, min(1, (z - a.z) / (c.z - a.z)))); s.toggle(p + FR * .018)
        ny, nk = (.034 if s.f else .052), s.z(.072, .062); ring = lambda k, z, dip: [Vector((nk * k * math.cos(a), ny - nk * k * 1.0 * math.sin(a), z - dip * max(0, math.sin(a)))) for a in [j * TAU / 40 for j in range(40)]]; s.fleece(ring(1.42, s.neck - .040, .030), .034); s.fleece(ring(1.24, s.neck - .008, .026), .024)
        for side, sg in SIDES: G = s.dense([s.armring(side, k, o, 2.2, 48) for k, o in ((.04, .010), (.12, .020), (.28, .023), (.50, .021), (.75, .019), (.92, .017))]); shell('sleeve', s.quilt(G, .006, 4, .15), s.m, .006, sharp=80)
    def gloves(s):
        for side, q in SIDES: s.gloveskin(side); shell('cuff', [s.fore(side, k, o, 2.2, 28) for k, o in ((.40, .018), (.68, .014), (.97, .012))], s.m, .006, sharp=80); s.fleece(s.fore(side, .40, .020, 2.2, 32), .0135)
    def legs(s):
        s.legskin(); w0 = s.waist; shell('waistband', [s.hipring(w0 + .012, .013), s.hipring(w0 - .046, .014)], 'darkhide', .005, sharp=60)
        for side, sg in SIDES:
            P = s.quilt(s.dense([s.leg(side, k, .014, 2.3, (4, 176), 30) for k in (.10, .28, .46, .64, .82, .96)], 4), .007, 3, .15, False)
            shell('leg_panel', P, s.m, .007, closed=False, sharp=80); s.straps(side, (.34, .62), 'darkhide', .010)
    def boots(s):
        for side, q in SIDES:
            top = s.z(.325, .315); s.bootskin(side, top); cross, D, S_, d0, d1 = s.foot(side); s.D_ = D; shell('boot_shaft', [s.shinring(side, z, o, 2.2, (0, 355), 32) for z, o in ((top, .018), (.24, .014), (.150, .013))], s.m, .006, sharp=80); s.fleece(s.shinring(side, top + .004, .021, 2.2, (0, 351), 32), .0165)
            e = [cross(d1 - .115, .010, .015), cross(d1 - .070, .010, .015), cross(d1 - .034, .010, .015)]; c = s.toe(e[2]); e += [[p.lerp(c, k) + D * d for p in e[2]] for k, d in ((.12, .026), (.45, .040), (.94, .045))]; shell('toe', e, s.m, .006, closed=False, sharp=70)

class Ridgewool(Homespun):
    """Thick felt in one heavy bell: a mantle over the shoulders, one horn pin, wide panels and a single stripe near the hem."""
    m = 'ridgewool'; shirt = glove = trousers = 'nightwool'; boot = 'darkhide'; cord = 'darkhide'; roll = .0155; flare = 1.9
    def patch(s, *a, **k): pass   # no patches; the mantle and stripe carry the set
    def torso(s):
        Homespun.torso(s); s.neckcloth(); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name.startswith('sleeve')]; nk, ny = s.z(.072, .062), (.034 if s.f else .052); G = []
        for i in range(8):
            t = i / 7; z = s.neck - .040 - (s.neck - .040 - (s.arm - .165)) * t; rx, ry = nk * 1.3 + (s.z(.330, .290) - nk * 1.3) * t ** .62, nk * 1.25 + (s.z(.205, .185) - nk * 1.25) * t ** .75; G.append(s.clear([Vector((rx * math.cos(a), ny + (.02 - ny) * t - ry * math.sin(a), z - .050 * t * t * abs(math.sin(a)) ** 1.5)) for a in [j * TAU / N72 for j in range(N72)]], .052, .16))
        G = s.smooth(G, .036, 5); shell('mantle', G, s.m, .010, sharp=80); tube('mantle_roll', G[-1], .0150, s.m, 8); P = min(G[1:4], key=lambda q: abs(q[0].z - (s.neck - .085)))[18] + FR * .010; U_ = (XX + UP * .32).normalized()
        tube('horn_pin', [P + U_ * x + FR * (.012 - 5 * x * x) for x in (-.070, -.045, -.015, .015, .045, .062)], .0085, 'horn', 8, False); dome('pin_head', P + U_ * .066, U_, UP, .015, .015, .012, 'horn', .004, 14, 4); [tube('pin_loop', [P + U_ * x + UP * .020 - FR * .004, P + U_ * x + FR * .016 + UP * .008, P + U_ * x + FR * .016 - UP * .008, P + U_ * x - UP * .020 - FR * .004], .0048, 'darkhide', 6, False) for x in (-.026, .026)]
    def gloves(s):
        for side, q in SIDES: s.gloveskin(side); shell('cuff', [s.fore(side, k, o, 2.1, 28) for k, o in ((.38, .020), (.66, .019), (.97, .026))], s.m, .008, sharp=80); tube('cuff_roll', s.fore(side, .96, .027, 2.1, 28), .0105, s.m, 8)
    def legs(s):
        Homespun.legs(s); A, B = s.panels[-4], s.panels[-3]; o = lambda R: [p + Vector((p.x, p.y - .02, 0)).normalized() * .0045 for p in R]
        for a, e in ((10, 170), (190, 350)): shell('stripe', [arc(o(A), a, e, 1), arc(o(B), a, e, 1)], 'wovenstripe', .004, closed=False, sharp=80)
    def boots(s):
        for side, q in SIDES:
            top = s.z(.285, .275); s.bootskin(side, top); cross, D, S_, d0, d1 = s.foot(side)
            for z, r in ((top, .020), (top - .034, .017)): tube('boot_roll', s.shinring(side, z, .020, 2.2, (0, 351), 32), r, s.m, 10)
            e = [cross(d1 - .115, .009, .015), cross(d1 - .070, .009, .015), cross(d1 - .034, .009, .015)]; c = s.toe(e[2]); e += [[p.lerp(c, k) + D * d for p in e[2]] for k, d in ((.12, .026), (.45, .040), (.94, .045))]; shell('toe', e, s.m, .005, closed=False, sharp=70)

SETS.update(goatleather=Goatleather, ridgewool=Ridgewool)
if __name__ == '__main__': run()
