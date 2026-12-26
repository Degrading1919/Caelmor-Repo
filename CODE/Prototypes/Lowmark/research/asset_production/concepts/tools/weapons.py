"""Remaining weapon categories for the eleven metal families, added to the classes in families.py.

Blade outlines are normalised: x = 1 is the half width at the base, z runs 0 to 100 along the blade. Edge to the front (negative x).
Every family gives: blade, guard, curve, hammer, macehead, pick. The skeletons at the top fix length and grip.
"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from families import *
from mathutils import Matrix

def N(s, z0, L, w): return [Vector((p.x * w, (z0 + p.y * L) / 100)) for p in path(s)]          # normalised blade outline
def NP(pts, z0, L, w): return [(x * w, z0 + z * L / 100) for x, z in pts]                       # normalised curve points, cm
def G(s, z, g, h=1.): return [Vector((p.x * g / 10, z / 100 + p.y * h)) for p in path(s)]       # guard outline: x = 10 is the guard's half width
def drum_x(name, st, m, z=0, n=14, sharp=50):
    """Rounded solid along X from stations (x, half z, half y[, z offset])."""
    return loft(name, [[(q[0] / 100, q[2] / 100 * math.cos(a), (z + (q[3] if len(q) > 3 else 0) + q[1] * math.sin(a)) / 100) for a in [j / n * TAU for j in range(n)]] for q in st], m, sharp)
def around(n, build, ph=0.):
    """Repeat a part around the haft."""
    for k in range(n):
        before = set(CUR_objects()); build()
        for o in CUR_objects():
            if o not in before: o.data.transform(Matrix.Rotation(k * TAU / n + ph, 4, 'Z'))
def CUR_objects():
    import kit; return list(kit.CUR.objects)
taper = lambda a, e=.95: (lambda t: a / 100 * (1 - t) ** e + .0004)

# --- skeletons shared by every family ---
SW = dict(dagger=(6.2, 36, 2.5, 6.2, -9, (-5.4, 5.4), .62), sword=(8, 82, 3.6, 9.6, -13, (-7.6, 7.2), .74), greatsword=(15.5, 128, 5.0, 17.5, -27, (-22.6, 14), .9))
def _sword(s, c):
    z0, z1, w, g, b, gr, k = SW[c]
    s.shaft(gr[0] - 1, z0 + 1, 1.5, gr)
    if c == 'greatsword':
        s.wrap(-6.4, gr[1] - .6); s.wrap(gr[0], -8.6)
        if s.m != 'dawnmetal': block('ring', [(-8.6, 1.8, 1.7), (-8.2, 2.2, 2.05), (-6.8, 2.2, 2.05), (-6.4, 1.8, 1.7)], s.m, .4)
    else: s.wrap(gr[0], gr[1])
    s.cap(gr[0], b, k); s.blade(z0, z1 - z0, w, c); s.guard(z0, g, {'dagger': .72, 'sword': 1., 'greatsword': 1.45}[c])
def _curved(s):
    s.shaft(-8.6, 9, 1.5, (-7.6, 7.2)); s.wrap(-7.6, 7.2); s.cap(-7.6, -13, .74); s.curve(8, 74, 3.4); s.guard(8, 7.6, .9)
def _hatchet(s): s.hafted(-14, 38 + s.crown * .56, 1.75, (-9, 9), .62); s.collar(38, .56); s.axe(38, .56, False)
def _hammer(s): s.hafted(-27, 62.5 + s.crown * .85, s.r, (-14, 24.5)); s.collar(62.5, .9); s.hammer(62.5); s.fitting(33)
def _mace(s): s.hafted(-19, 60, 2.05, (-10, 10), .82); s.macehead(56); s.fit_small(24)
def _pick(s): s.hafted(-22, 53 + s.crown * .5, 2.0, (-10, 10), .8); s.collar(52, .62); s.pick(52)
def _pole(s, butt, top):
    s.shaft(-12, top, 1.95, (-10, 45)); haft(butt + 5, -11, 1.95, s.wood if s.wood in WOODS else 'ivory') if s.m not in ('deepwrought', 'dawnmetal') else s.lower(butt)
    s.wrap(-9, 9); s.wrap(26, 44); s.butt(butt + 11, butt, .85)
def _spear(s): _pole(s, -90, 74); s.spear_collar(70); s.blade(76, 34, 5.2, 'spear'); s.spear_extra(76)
def _polearm(s): _pole(s, -88, 66); s.spear_collar(62); s.polehead()
def _lower(s, butt): block('lower', [(butt + 9, 1.9, 1.9), (-12, 1.9, 1.9), (-9.5, 1.3, 1.3)], s.m, .34) if s.m == 'deepwrought' else loft('lower', [ring(q * 1.08 / 100, q * .96 / 100, z / 100, 0, 16) for z, q in ((butt + 9, 1.75), (-12, 1.7), (-9.5, 1.55))], s.m, 60)
def _polehead(s): s.curve(68, 54, 6.6)
def _spear_collar(s, z): block('collar', [(z - 5, 2.1, 2.1), (z - 4, 2.8, 2.7), (z + 5, 2.6, 2.4), (z + 8, 1.9, 1.5)], s.m, .4)
for c in SW: setattr(Fam, c, lambda s, c=c: _sword(s, c))
Fam.curved_sword = _curved; Fam.hatchet = _hatchet; Fam.warhammer = _hammer; Fam.mace = _mace; Fam.pickaxe = _pick; Fam.spear = _spear; Fam.polearm = _polearm
Fam.lower = _lower; Fam.polehead = _polehead; Fam.spear_collar = _spear_collar; Fam.spear_extra = lambda s, z: None; Fam.fit_small = lambda s, z: None
def add(cls):
    def deco(src):
        for k, v in vars(src).items():
            if not k.startswith('__'): setattr(cls, k, v)
        return cls
    return deco

@add(Copper)
class _:
    def blade(s, z, L, w, c):
        plate('blade', N('M -.85,-3 C -.9,14 -.72,24 -.82,38 C -1.1,52 -1.32,64 -1.12,76 C -.9,88 -.35,97 .1,102 C .5,96 1.0,87 1.18,75 C 1.32,62 1.05,50 .8,38 C .7,24 .9,14 .85,-3' if c != 'spear' else 'M -.42,-3 C -.5,6 -1.25,12 -1.28,28 C -1.25,50 -.5,80 .05,102 C .6,80 1.2,50 1.2,28 C 1.2,12 .5,6 .42,-3', z, L, w), s.m, th=w * .0026 + .002, edge=.0012, bev=w * .0052, r=0, sharp=34)
        for y, x in ((64, -.15), (50, .12), (28, 0)) if c != 'spear' else ((40, 0), (22, .1)): decal('dimple', P('M 1,0 C 1,1.6 -1,1.6 -1,0 C -1,-1.6 1,-1.6 1,0', z + y * L / 100, w * .22, x * w), s.m, w * .0026 + .0021, tone=lambda c: -.05)
    def guard(s, z, g, k):
        plate('guard', G('M -8.8,-1.5 C -11,-.8 -10.4,1.9 -8,1.7 C -4,1.0 4,1.2 8,1.9 C 10.6,1.8 10.8,-.7 8.6,-1.2 C 4,-1.7 -4,-1.9 -8.8,-1.5', z, g, .95 * k), s.m, th=.020 * k, edge=.012 * k, bev=.008 * k, r=0, sharp=50); cross_lace(0, z, 1.9 * k, 1.5 * k, 2.1 * k, 'rawhide', .34 * k)
    def curve(s, z, L, w): plate('blade', N('M -.75,-3 C -.8,16 -1.6,34 -2.0,58 C -2.15,80 -1.0,97 1.5,100 C 1.9,98 1.7,95 1.2,90 C .5,80 .4,68 .5,56 C .8,38 .8,16 .8,-3', z, L, w), s.m, th=w * .0024 + .002, edge=.0012, bev=w * .0056, r=0, sharp=34); [decal('dimple', P('M 1,0 C 1,1.5 -1,1.5 -1,0 C -1,-1.5 1,-1.5 1,0', z + y * L / 100, w * .24, x * w), s.m, w * .0024 + .0021, tone=lambda c: -.05) for y, x in ((62, -.8), (78, -.6), (42, -.4))]
    def hammer(s, z): drum_x('drum', [(-22, 4.6, 4.2), (-21, 6.4, 5.8), (-17, 7.4, 6.6), (-10, 6.8, 6), (-3, 5.0, 4.4), (5, 5.0, 4.4), (12, 6.2, 5.4), (19, 6.3, 5.5), (22, 5.2, 4.6), (23, 3.6, 3.2)], s.m, z); [decal('dimple', P('M 1,0 C 1,1.25 -1,1.25 -1,0 C -1,-1.25 1,-1.25 1,0', z + y, 1.8, x), s.m, t, tone=lambda c: -.06) for x, y, t in ((-15, 1.5, .0665), (-9, -1.6, .058), (15, .8, .0545))]
    def macehead(s, z):
        loft('ball', [[((7.6 * math.cos(a) * math.sin(p) * (1 + .07 * math.sin(a * 5 + p * 3))) / 100, (7.6 * math.sin(a) * math.sin(p) * (1 + .07 * math.sin(a * 5 + p * 3))) / 100, (z + 1 - 8.6 * math.cos(p)) / 100) for a in [j / 16 * TAU for j in range(16)]] for p in [.35 + i * 2.45 / 9 for i in range(10)]], s.m, 60)
        for dz in (-11, -14.5): wrap(z + dz - 1.6, z + dz + 1.6, 2.05, 'rawhide', 1.0, .42, 'cord')
        cross_lace(0, z - 10, 2.6, 2.6, 2.5, 'rawhide', .4)
    def pick(s, z):
        fin('front', T([(1, 1), (-10, 3), (-18, 1), (-24, -5)], z), lambda t: .040 * (1 - t * .72), lambda t: .036 * (1 - t * .72), lambda t: .026 * (1 - t * .6), s.m, n=10); fin('rear', T([(-1, 1), (9, 3), (17, 2), (23, -3)], z), lambda t: .036 * (1 - t * .6), lambda t: .040 * (1 - t * .6), lambda t: .026 * (1 - t * .55), s.m, n=10)
    def spear_collar(s, z): wrap(z - 5, z - 1, 1.9, 'rawhide', 1.0, .42, 'cord'); loft('socket', [ring(a / 100, a * .85 / 100, (z + y) / 100) for y, a in ((-1, 2.4), (2, 2.9), (8, 2.4), (12, 1.4))], s.m, 60); cross_lace(0, z + 2.5, 2.1, 1.7, 2.35, 'rawhide', .34)

@add(Iron)
class _:
    def slab(s, edge, core, z, L, w):
        plate('blade_edge', N(edge, z, L, w), 'iron.edge', th=.0045, edge=.0010, bev=w * .0024, r=.002); plate('blade_core', N(core, z, L, w), s.m, th=w * .0017 + .0026, edge=w * .0010 + .0015, bev=.004, r=.002)
    def lower_plate(s, z, h, w, k):
        t = w * .0017 + .0070; plate('lower_plate', N('M -1.22,-3 L -1.22,82 L -.9,92 L -.1,92 L -.1,112 L .8,112 L 1.16,102 L 1.16,-3', z, h, w), s.m, th=t, edge=t * .74, bev=.004, r=.003)
        for x, y in ((-.55, 74), (.55, 92), (0, 26)): rivet(x * w, z + y * h / 100, t * 100 - .1, 'iron.edge', w * .27)
    def blade(s, z, L, w, c):
        s.slab(*(('M -1,-2 L -1,86 L -.35,100 L .6,95 L .95,87 L .95,-2', 'M -.73,-2 L -.73,84 L -.24,93 L .68,86 L .68,-2') if c != 'spear' else ('M -.8,-2 L -1.25,18 L -1.25,38 L .1,100 L 1.2,42 L 1.2,18 L .8,-2', 'M -.58,-2 L -.88,20 L -.88,39 L .06,82 L .84,42 L .84,20 L .58,-2')), z, L, w); s.lower_plate(z, {'spear': 9, 'dagger': 8, 'sword': 17, 'greatsword': 26}[c], w, 1)
    def guard(s, z, g, k): plate('guard', G('M -10,-1.9 L -10,2 L -3.5,2 L -3.5,2.8 L 3.7,2.8 L 3.7,2 L 9.3,2 L 9.3,-2.3 L 3.7,-2.3 L 3.7,-1.7 L -3.5,-1.7', z, g, .95 * k), s.m, th=.0225 * k, edge=.0165 * k, bev=.005 * k, r=.003); decal('rust', G('M -9.2,-1.1 L -6.5,-1.3 L -7.2,0 L -9.3,.4', z, g, .95 * k), 'rust', .0225 * k)
    def curve(s, z, L, w): s.slab('M -1,-2 L -1,20 L -1.7,24 L -1.95,88 L -.3,98 L .9,84 L .9,52 L .35,50 L .35,22 L .95,19 L .95,-2', 'M -.7,-2 L -.7,22 L -1.15,27 L -1.35,85 L -.35,91 L .7,81 L .7,54 L .15,52 L .15,21 L .72,17 L .72,-2', z, L, w); s.lower_plate(z, 14, w, 1)
    def hammer(s, z):
        slab_x('face', [(-22, 6.6, 5.4), (-21, 7.6, 6.4), (-12.4, 7.6, 6.4), (-11.4, 6.6, 5.4)], s.m, z, .16); slab_x('neck', [(-12, 4.6, 4.2), (13, 4.6, 4.2)], s.m, z, .16); slab_x('poll', [(12, 5, 4.4), (12.8, 6, 5.2), (22, 6, 5.2), (23, 5, 4.2)], s.m, z, .16)
        plate('strap', P('M -19.4,1.9 L 20,1.9 L 20,-1.9 L -19.4,-1.9', z), s.m, th=.0700, edge=.066, bev=.004, r=.002)
        for x in (-17, -13.6, 15.4, 18): rivet(x, z, 6.9, 'iron.edge', .95)
    def macehead(s, z):
        around(4, lambda: plate('flange', P('M 1.5,7.5 L 8.2,7.5 L 8.2,-7.5 L 1.5,-7.5', z), s.m, th=.014, edge=.010, bev=.005, r=.003)); block('cap', [(z - 10, 2.6, 2.6), (z - 9.2, 3.4, 3.4), (z + 9, 3.4, 3.4), (z + 10, 2.6, 2.6)], s.m, .2); rivet(5.6, z + 4, 1.4, 'iron.edge', .9); rivet(5.6, z - 4, 1.4, 'iron.edge', .9); rivet(-5.6, z + 4, 1.4, 'iron.edge', .9); rivet(-5.6, z - 4, 1.4, 'iron.edge', .9)
    def pick(s, z): slab_x('bar', [(-27, .5, 1.6, -3.4), (-19, 2.7, 2.2, -.6), (-9, 3.2, 2.6), (9, 3.2, 2.6), (19, 2.7, 2.2, -.6), (26, 1.5, .5, -2.4)], s.m, z, .16)

@add(Steel)
class _:
    def blade(s, z, L, w, c):
        hw = lambda t: w / 100 * ((1 - .40 * t) if t < .88 else (1 - .352) * (1 - (t - .88) / .12) ** .82)
        if c == 'spear': hw = lambda t: w / 100 * (min(1, .45 + t * 3.6) * (1 - max(0, t - .16) / .84) ** .9)
        fin('blade', [(0, z - 2), (0, z + L)], hw, hw, lambda t: (w * .0026 + .0016) * (1 - .5 * t), s.m, ridge=True, n=26)
        if c == 'greatsword': plate('ricasso', N('M -1.17,0 L -1.17,12 L -.7,16 L 0,23 L .7,16 L 1.17,12 L 1.17,0', z, L, w), s.m, th=.0165, edge=.0105, bev=.006, r=.002); decal('chevron', N('M -.86,8 L 0,13 L .86,8 L .86,10 L 0,15 L -.86,10', z, L, w), 'enamel', .0163)
    def guard(s, z, g, k): plate('guard', G('M -10,-1 L -9.4,1.9 L -3.2,1.3 L 0,3 L 3.2,1.3 L 9.4,1.9 L 10,-1 L 3.2,-1.7 L 0,-3 L -3.2,-1.7', z, g, k), s.m, th=.022 * k, edge=.0135 * k, bev=.0075 * k, r=.002); decal('stamp', G('M -1.2,0 L 0,1.7 L 1.2,0 L 0,-1.7', z, 10, k), 'enamel', .0218 * k)
    def curve(s, z, L, w): fin('blade', NP([(0, -2), (-1.0, 38), (-.9, 72), (1.5, 100)], z, L, w), lambda t: w / 100 * (.85 if t < .8 else .85 * (1 - (t - .8) / .2) ** .7), lambda t: w / 100 * (.95 if t < .72 else .95 * (1 - (t - .72) / .28) ** .75), lambda t: (w * .0024 + .0016) * (1 - .5 * t), s.m, ridge=True, n=24)
    def polehead(s):
        s.collar(72, .8); s.axe(72, .82, False); fin('beak', [(3, 73), (10, 73.4), (17, 71)], taper(3), taper(3), taper(1.8), s.m, n=9); s.blade(80, 42, 3.4, 'spear')
    def hammer(s, z):
        slab_x('face', [(-22.4, 5.4, 4.4), (-20.6, 7.2, 6), (-15.4, 7.2, 6), (-12.8, 4.4, 3.8), (-4, 4.0, 3.6)], s.m, z, .36); slab_x('spike', [(3, 3.8, 3.4), (10, 4.4, 3.6), (11, 3.6, 3), (23, .25, .25)], s.m, z, .36); decal('chevron', P('M -11.8,3 L -8,0 L -11.8,-3 L -9.8,-3 L -6,0 L -9.8,3', z), 'enamel', .0372)
    def macehead(s, z): around(6, lambda: plate('flange', P('M 1.5,8.6 L 4.2,7.4 L 7.8,2.4 L 7.8,-2.4 L 4.2,-7.4 L 1.5,-8.6', z), s.m, th=.0085, edge=.0025, bev=.014, r=.001), TAU / 12); block('core', [(z - 11, 2.2, 2.2), (z - 9, 3.2, 3.2), (z + 8, 3.0, 3.0), (z + 12, .3, .3)], s.m, .36)
    def pick(s, z):
        for q in (-1, 1): fin('arm', T([(q * 2, 1.4), (q * 11, 2.8), (q * 20, .6), (q * 27, -5)], z), taper(2.9, .8), taper(2.9, .8), taper(2.3, .7), s.m, ridge=True, n=12)

@add(Cinderbrand)
class _:
    def brand(s, x, z, r, y):
        for m, k, d in (('cinderbrand.dark', 1, 0), ('brand', .66, .0012)): decal('brand', [((x + a * r * k) / 100, (z + b * r * k) / 100) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], m, y + d)
    def blade(s, z, L, w, c):
        plate('blade', N('M -1.05,-2 L -1.15,9 C -.45,32 -.5,60 -1.3,85 L -.35,100 C .7,94 1.35,85 1.55,74 L .6,71 C .72,50 .72,28 1.1,10 L 1.1,-2' if c != 'spear' else 'M -.45,-2 L -.5,20 L -1.5,4 C -1.5,34 -1,66 0,100 C 1,66 1.5,34 1.5,4 L .5,20 L .45,-2', z, L, w), s.m, th=w * .0030 + .001, edge=.0012, bev=w * .0030, r=.001)
        if c != 'spear': stroke('edge_light', NP([(-1.02, 11), (-.42, 34), (-.5, 60), (-1.16, 84)], z, L, w), w * .0011, 'steel', w * .0011 + .001); s.brand(0, z + (7 if c == 'greatsword' else 5.6 if c == 'sword' else 4), w * .42, w * .0030 + .0012)
    def guard(s, z, g, k):
        block('guard', [(z - 2 * k, 2.4 * k, 2.1 * k), (z - 1.3 * k, 3.4 * k, 2.6 * k), (z + 1.3 * k, 3.4 * k, 2.6 * k), (z + 2 * k, 2.4 * k, 2.1 * k)], s.m, .4)
        for q in (-1, 1): fin('hook', T([(q * 2, .2), (q * .72 * g, 2.0 * k), (q * 1.05 * g, -.4 * k), (q * .86 * g, -5.2 * k)], z), taper(1.7 * k), taper(1.7 * k), taper(1.5 * k), s.m, n=11)
    def curve(s, z, L, w): plate('blade', N('M -.85,-2 C -.1,22 .1,50 -.6,72 C -1.0,85 -1.8,93 -2.7,98 C -1.2,102 .8,98 1.4,85 L 2.6,77 L 1.45,71 C 1.75,50 1.3,22 .95,-2', z, L, w), s.m, th=w * .0030 + .001, edge=.0012, bev=w * .0032, r=.001); s.brand(.35 * w, z + L * .13, w * .42, w * .0030 + .0012)
    def hammer(s, z):
        slab_x('face', [(-22, 6.4, 5.4), (-21, 7.4, 6.2), (-14, 6.8, 5.6), (-10, 4.6, 4.2), (-3, 4.6, 4.2)], s.m, z, .24); s.brand(-17.4, z, 2.9, .0605)
        loft('face_brand', [[(-.2202, y * .036, z / 100 + q * .042) for y, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(-.2212, y * .036, z / 100 + q * .042) for y, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))]], 'brand')
        fin('rear_hook', T([(2, 2.5), (16, 7.5), (25.5, 0), (21, -14)], z), taper(4, .85), taper(3.4, .85), taper(3, .8), s.m, n=14)
    def macehead(s, z):
        block('core', [(z - 9, 2.6, 2.6), (z - 8, 3.6, 3.6), (z + 7, 4.0, 4.0), (z + 10, 2.2, 2.2)], s.m, .4); around(4, lambda: fin('hook', T([(2.4, 4.5), (8.5, 7), (10.4, 1.5), (7.6, -6)], z), taper(2.4), taper(2.1), taper(1.7), s.m, n=10)); s.brand(0, z - .5, 1.7, .0402); s.shackle(z - 13, 1.6, .92)
    def pick(s, z):
        fin('front', T([(1, 1), (-13, 5), (-24, 1), (-26, -11)], z), taper(3.2, .8), taper(3.2, .8), taper(2.4, .7), s.m, n=13); fin('rear', T([(-1, 1), (12, 5), (22, 1), (22, -9)], z), taper(3.2, .8), taper(3.2, .8), taper(2.4, .7), s.m, n=13)
    def fit_small(s, z): s.shackle(z, 1.6, .9)

@add(Stillsilver)
class _:
    def wave(s, nm, C, wu, wd, th, n=26, end=.5):
        p = lambda a: (lambda t: a / 100 * (min(1, .55 + t * 2) * (1 - t) ** end) + .0004); return fin(nm, C, p(wu), p(wd), lambda t: th * (1 - t) ** .5 + .001, s.m, k=.28, n=n)
    def blade(s, z, L, w, c):
        s.wave('blade', NP([(0, -3), (-1.9, 30), (1.9, 66), (-.5, 100)], z, L, w), w * 1.06, w * 1.3, w * .0027 + .001); stroke('ripple', NP([(-.1, 8), (-1.5, 32), (1.5, 62), (.1, 84)], z, L, w), w * .0016, 'stillsilver.dark', lambda t: (w * .0027 + .001) * (1 - (.1 + .75 * t)) ** .5 + .0016, 16)
    def guard(s, z, g, k):
        fin('guard', T([(.95 * g, 3.4 * k), (.45 * g, -2.8 * k), (-.5 * g, 2.6 * k), (-1.12 * g, -2.6 * k)], z), lambda t: .017 * k * (.35 + math.sin(math.pi * t) ** .7), lambda t: .017 * k * (.35 + math.sin(math.pi * t) ** .7), lambda t: .020 * k * (.4 + .6 * math.sin(math.pi * t)), s.m, k=.3, n=18); s.bead(0, z, 1.35 * k, 1.95 * k)
    def curve(s, z, L, w): s.wave('blade', NP([(0, -3), (-3.4, 34), (1.2, 62), (2.0, 100)], z, L, w), w * 1.0, w * 1.5, w * .0027 + .001); stroke('ripple', NP([(-.1, 8), (-2.7, 34), (.7, 60), (1.4, 84)], z, L, w), w * .0016, 'stillsilver.dark', lambda t: (w * .0027 + .001) * (1 - (.1 + .75 * t)) ** .5 + .0016, 16)
    def hammer(s, z):
        drum_x('face', [(-22.4, 5.2, 4.2, 2.6), (-21.4, 7.4, 5.8, 2.2), (-17.6, 7.0, 5.6, 1.4), (-13, 4.8, 4.4, .2), (-6, 4.2, 4.0, -.4), (0, 4.4, 4.0, 0)], s.m, z, 16); stroke('ripple', T([(-20, 8), (-17, 2), (-19, -1), (-18, -4)], z), .006, 'stillsilver.dark', .0572)
        fin('rear_curl', T([(0, 1), (16, 8), (30, -1), (21, -14), (13, -5)], z), lambda t: .042 * (1 - t) ** .75, lambda t: .038 * (1 - t) ** .75, lambda t: .034 * (1 - t) ** .7 + .001, s.m, k=.3, n=20); s.bead(-1, z, 1.75, 3.7)
    def macehead(s, z):
        loft('drop', [ring(a / 100, a * .95 / 100, (z + y) / 100, x / 100, 18) for y, a, x in ((-11, 2.4, 0), (-8, 4.8, 0), (-4, 7.0, 0), (0, 7.4, 0), (4, 6.0, .3), (8, 3.6, 1), (12, 1.6, 2.2), (14.6, .3, 3.8))], s.m, 60); s.swirl(z - 22, z - 10, 2.0)
        for q in (0, 1): stroke('ripple', T([(-5.5 + 3.4 * q, -4), (-1 + 3 * q, 0), (-3 + 3 * q, 5), (1.4 + q, 9)], z), .006, 'stillsilver.dark', lambda t: .068 - .046 * t ** 1.6)
    def pick(s, z): fin('wave', T([(-27, -5), (-14, 9), (6, -3), (25, 4)], z), lambda t: .034 * math.sin(math.pi * t) ** .75 + .0008, lambda t: .034 * math.sin(math.pi * t) ** .75 + .0008, lambda t: .027 * math.sin(math.pi * t) ** .7 + .001, s.m, k=.3, n=24); loft('hub', [ring(a / 100, a * .95 / 100, (z + y) / 100) for y, a in ((-3, 2.4), (0, 3.1), (3.4, 3.0), (6, 1.9), (7.4, .3))], s.m, 60); s.bead(0, z + 1.4, 1.3, 2.9)
    def spear_collar(s, z): loft('socket', [ring(a / 100, a * .9 / 100, (z + y) / 100) for y, a in ((-4, 2.0), (-1, 2.6), (5, 2.5), (11, 1.4))], s.m, 60); s.swirl(z - 14, z - 3, 1.95)

@add(Skirl)
class _:
    def blade(s, z, L, w, c):
        o = plate('blade', N('M -1.3,-2 L -1.25,8 L .1,100 L .28,99 L .95,34 L 1.75,20 L 1.05,8 L 1.0,-2' if c != 'spear' else 'M -.5,-2 L -.5,14 L -1.35,6 L -1.1,30 L 0,100 L 1.1,30 L 1.35,6 L .5,14 L .5,-2', z, L, w), s.m, th=w * .0025 + .0012, edge=.0010, bev=w * .0024, r=.001)
        if c in ('sword', 'greatsword'): cut(o, N('M -.55,12 L -.4,30 L .32,30 L .5,12', z, L, w), .0022); cut(o, N('M -.38,34 L -.16,54 L .22,54 L .36,34', z, L, w), .0022)
        else: cut(o, N('M -.42,18 L -.16,48 L .16,48 L .42,18', z, L, w), .002)
    def guard(s, z, g, k):
        block('guard', [(z - 2.4 * k, 2.1 * k, 1.9 * k), (z - 1.4 * k, 3.0 * k, 2.5 * k), (z + 1.4 * k, 3.0 * k, 2.5 * k), (z + 2.4 * k, 2.1 * k, 1.9 * k)], s.m, .42)
        fin('front', T([(-1, -.2), (-.5 * g, -.6 * k), (-.92 * g, 2.2 * k)], z), taper(1.7 * k), taper(1.7 * k), taper(1.6 * k), s.m, n=9); fin('rear', T([(1, .2), (.6 * g, -.4 * k), (1.18 * g, 4.6 * k)], z), taper(2 * k), taper(2 * k), taper(1.6 * k), s.m, n=10); cross_lace(0, z, 1.3 * k, 1.0 * k, 2.6 * k, 'wool', .28 * k)
    def curve(s, z, L, w):
        o = plate('blade', N('M -.9,-2 L -1.1,8 C -1.9,34 -1.7,66 .2,84 C 1.0,92 2.0,97 3.3,100 C 2.2,91 1.5,83 1.25,75 L 2.6,80 C 1.5,64 .95,36 1.0,-2', z, L, w), s.m, th=w * .0025 + .0012, edge=.001, bev=w * .0024, r=.001)
        cut(o, N('M -.75,14 L -.95,34 L -.1,34 L .3,14', z, L, w), .0022); cut(o, N('M -.98,38 L -.85,56 L -.15,56 L .0,38', z, L, w), .0022)
    def hammer(s, z):
        slab_x('face', [(-22.2, 6.6, 3.5), (-21.2, 7.9, 4.6), (-17.6, 7.9, 4.6), (-16.4, 6.6, 3.5)], s.m, z, .42)
        nk = plate('neck', P('M -16.9,5.3 L -13.6,4.4 L -4,5.3 L -4,-5.3 L -13.6,-4.4 L -16.9,-5.3', z), s.m, th=.030, edge=.017, bev=.013, r=.004); cut(nk, P('M -14.6,3.1 L -5.4,1.7 L -5.4,1.2 L -14.6,.8', z), .0035); cut(nk, P('M -14.6,-.8 L -5.4,-1.2 L -5.4,-1.7 L -14.6,-3.1', z), .0035)
        U = T([(3.6, 3.7), (11.5, 3.5), (19.5, 6.1), (26.8, 12.1)], z); fin('tail_upper', U, taper(4.3), taper(4), lambda t: .027 * (1 - t) ** .8 + .001, s.m, n=14); fin('tail_lower', T([(3.6, -3.7), (9.5, -4.9), (15, -4.3), (20.2, -1.1)], z), taper(3), taper(2.9), lambda t: .023 * (1 - t) ** .8 + .001, s.m, n=12)
    def macehead(s, z):
        block('core', [(z - 11, 2.3, 2.3), (z - 9, 3.2, 3.2), (z + 7, 3.2, 3.2), (z + 11, 1.6, 1.6), (z + 12.6, .4, .4)], s.m, .42)
        def f():
            o = plate('fin', P('M 1,8.4 L 4.6,10.6 C 7.6,9 9.2,5.4 8.8,1.2 C 8.2,-3 5.8,-7 2.4,-9.6 L 1,-9.6', z), s.m, th=.0105, edge=.0014, bev=.009, r=.001); cut(o, P('M 3.7,6.6 L 6.0,6.0 L 6.4,2.2 L 3.7,2.6', z), .002); cut(o, P('M 3.7,.8 L 6.2,.4 L 5.0,-3.2 L 3.7,-4.6', z), .002)
        around(6, f, math.pi)
    def pick(s, z):
        for q, e in ((-1, 28), (1, 26)): fin('arm', T([(q * 2, .8), (q * 12, 0), (q * 21, 2.6), (q * e, 8.5)], z), taper(2.7, .85), taper(2.7, .85), taper(2, .8), s.m, n=12)
    def spear_collar(s, z):
        for q in (-1, 1): plate('cheek', [(q * a, b) for a, b in P('M .9,12 L 2.6,10 L 3.2,4 L 2.8,-3 L 1.5,-9 L .9,-5', z)], s.m, th=.026, edge=.018, bev=.006, r=.003)
        for y in (6, 1): cross_lace(0, z + y, 1.3, 1.1, 2.65, 'wool', .3)
    def spear_extra(s, z): fin('fin_rear', T([(1, 2), (6, 1.5), (11, 7)], z), taper(1.6), taper(1.6), taper(1.1), s.m, n=8); fin('fin_front', T([(-1, 2), (-6, 1.5), (-9, 5.5)], z), taper(1.4), taper(1.4), taper(1.1), s.m, n=8)

@add(Mirewrought)
class _:
    def tiers(s, outs, z, L, w, base):
        for i, o in enumerate(outs): plate('terrace', N(o, z, L, w), s.m, th=base + i * w * .0011, edge=base * .5 + i * w * .0011, bev=w * .0016, r=w * .0011)
    def marks(s, x, z, h, y, n=3, d=1.1):
        for i in range(n): stroke('cut_mark', [(x + i * d + .3, z + h), (x + i * d, z), (x + i * d - .3, z - h)], .0042, 'mirewrought.dark', y, 6)
    def blade(s, z, L, w, c):
        s.tiers(('M -1.0,-2 L -1.0,86 L 0,100 L 1.0,86 L 1.0,-2', 'M -1.3,-2 L -1.3,56 L -1.1,60 L 1.1,60 L 1.3,56 L 1.3,-2', 'M -1.6,-2 L -1.6,26 L -1.35,30 L 1.35,30 L 1.6,26 L 1.6,-2') if c != 'spear' else ('M -.9,-2 L -1.25,60 L 0,100 L 1.25,60 L .9,-2', 'M -1.15,-2 L -1.4,42 L 0,62 L 1.4,42 L 1.15,-2', 'M -1.3,-2 L -1.5,20 L 0,34 L 1.5,20 L 1.3,-2'), z, L, w, w * .0017 + .001)
        for y in (60, 30): stroke('rust', NP([(-.95, y + .6), (0, y + 1.0), (.95, y + .6)], z, L, w), w * .0021 + .0008, 'bogrust', w * .0017 + .001 + (y < 40) * w * .0011 + .0003, 8) if c != 'spear' else None
        if c != 'dagger': s.marks(-1.1, z + L * (.13 if c != 'spear' else .10), w * .5, w * .0039 + .0014)
    def guard(s, z, g, k): plate('guard', G('M -10,-2.2 L -10,.2 L -7.4,.2 L -7.4,1.6 L 7.4,1.6 L 7.4,.2 L 10,.2 L 10,-2.2', z, g, k), s.m, th=.026 * k, edge=.020 * k, bev=.005 * k, r=.004 * k)
    def curve(s, z, L, w):
        s.tiers(('M -.95,-2 L -1.1,30 L -1.7,62 L -2.6,93 L .9,99 L 1.0,62 L .85,30 L .95,-2', 'M -.95,-2 L -1.05,30 L -1.5,58 L -2.0,82 L .95,87 L .95,40 L 1.0,-2', 'M -1.1,-2 L -1.15,34 L -1.45,60 L 1.0,64 L 1.0,30 L 1.1,-2'), z, L, w, w * .0017 + .001)
        stroke('rust', NP([(-1.9, 83.5), (-.6, 85.4), (.8, 88)], z, L, w), w * .0021 + .0008, 'bogrust', w * .0017 + .0013, 8); s.marks(-1.4, z + L * .3, w * .5, w * .0039 + .0014)
    def hammer(s, z):
        for st in ([(-22.5, 6.0, 5.4, -1.4), (-21.6, 7.0, 6.4, -1.4), (-15, 7.0, 6.4, -1.4), (-14.4, 6.4, 5.8, -1.4)], [(-15.5, 5.8, 5.3, -.6), (-9.4, 5.8, 5.3, -.6), (-8.8, 5.2, 4.7, -.6)], [(-10, 4.8, 4.3), (12, 4.8, 4.3)], [(11, 5.8, 5.2, -.6), (11.8, 6.4, 5.8, -.6), (20.5, 6.4, 5.8, -.6), (21.6, 5.4, 4.8, -.6)]): slab_x('step', st, s.m, z, .22)
        s.marks(-20, z - 1.2, 2.4, .0645, 4, 1.4); s.stone(16, z - .6, 2.6, 2.6, 5.8)
    def macehead(s, z):
        for a, b, r in ((-9, -2.6, 7.4), (-2.8, 3.4, 5.8), (3.2, 8.6, 4.2)): block('tier', [(z + a, r - .8, r - .8), (z + a + .8, r, r), (z + b - .8, r, r), (z + b, r - .8, r - .8)], s.m, .3)
        s.marks(-1.6, z + .3, 1.8, .0585, 3, 1.5); block('neck', [(z - 13, 2.6, 2.5), (z - 9, 3.2, 3.1)], s.m, .3)
    def pick(s, z):
        slab_x('arms', [(-23, 2.0, 1.8, -2.4), (-22, 2.8, 2.4, -2.2), (-12, 3.6, 3.0, -.6), (12, 3.6, 3.0, -.6), (21, 2.8, 2.4, -2), (22, 2.0, 1.8, -2.2)], s.m, z, .24); s.stone(0, z, 3.0, 2.8, 3.7)

@add(Ashsteel)
class _:
    def seam(s, C, z, L, w, y, n=9): stroke('charcoal', NP(C, z, L, w), w * .0040, 'ashsteel.dark', y, n, False); stroke('seam', NP(C, z, L, w), w * .0019, 'seam', y + .0012, n)
    def blade(s, z, L, w, c):
        plate('blade', N('M -1.0,-2 L -1.0,30 L -1.25,33 L -1.25,64 L -1.55,67 L -1.6,100 L .35,86 L .35,68 L .75,65 L .75,34 L 1.05,31 L 1.05,-2' if c != 'spear' else 'M -.55,-2 L -1.3,22 L -1.5,46 L -.9,100 L .4,66 L 1.0,40 L 1.0,16 L .55,-2', z, L, w), s.m, th=w * .0030 + .001, edge=.0014, bev=w * .0050, r=0)
        s.seam([(.15, 4), (.05, 36), (-.35, 64), (-.6, 82)] if c != 'spear' else [(0, 6), (-.1, 30), (-.3, 50), (-.6, 74)], z, L, w, w * .0030 + .0005)
    def guard(s, z, g, k): plate('guard', G('M -10,.4 L -8.6,3 L -2.4,1.6 L 2.4,1.6 L 7.2,1.6 L 9,-.4 L 7.2,-2.4 L -3,-2.4 L -8,-1.4', z, g, k), s.m, th=.024 * k, edge=.012 * k, bev=.009 * k, r=0)
    def curve(s, z, L, w): plate('blade', N('M -.9,-2 L -.9,32 L -1.8,46 L -2.9,88 L -1.3,100 L .1,91 L .1,74 L .7,70 L .7,42 L 1.1,38 L 1.1,-2', z, L, w), s.m, th=w * .0030 + .001, edge=.0014, bev=lambda p: w * (.0090 if p.x < -1.3 * w / 100 else .0030), r=0); s.seam([(.25, 4), (.2, 40), (-.7, 60), (-1.2, 86)], z, L, w, w * .0030 + .0005)
    def hammer(s, z):
        plate('face', P('M 0,5.4 L -7,5.4 L -7,8.4 L -13,8.4 L -13,11 L -23.4,11 L -19.4,-9.4 L -12,-6.4 L 0,-5.4', z), s.m, th=.056, edge=.040, bev=.016, r=0); stroke('charcoal', T([(-15.4, 8), (-13.4, 0), (-13.6, -4.6)], z), .015, 'ashsteel.dark', .0556, 7, False); stroke('seam', T([(-15.2, 7.4), (-13.4, 0), (-13.6, -4)], z), .0075, 'seam', .057, 7)
        loft('rear_column', [[(x / 100, r * math.cos(a) / 100, (z + dz + r * math.sin(a)) / 100) for a in [j * TAU / 6 for j in range(6)]] for x, r, dz in ((3, 4.4, 0), (16, 4.8, .8), (20, 4.8, 1.2), (23, 2.6, 1.6))], s.m, 20)
    def macehead(s, z): s.hexa('column', [(z - 10, 3.4, 3.2), (z - 8, 6.0, 5.7), (z + 6, 7.2, 6.8), (z + 10, 4.6, 4.3)], tilt=-.30); stroke('charcoal', T([(-1.6, 7.4), (.6, 1), (-1, -6)], z), .013, 'ashsteel.dark', lambda t: .0595 - .009 * t, 7, False); stroke('seam', T([(-1.6, 7), (.6, 1), (-1, -5.6)], z), .0065, 'seam', lambda t: .061 - .009 * t, 7)
    def pick(s, z):
        for q, e, b in ((-1, 27, 4.5), (1, 24, 2.5)): loft('point', [[((q * x) / 100, r * math.cos(a) / 100, (z + dz + r * math.sin(a)) / 100) for a in [j * TAU / 6 for j in range(6)]] for x, r, dz in ((1, 3.2, 0), (14, 2.9, b * .35), (18, 2.6, b * .5), (e, .3, b))], s.m, 20)
        stroke('seam', T([(-13, 1.8), (-9, .9), (-5, .5)], z), .006, 'seam', .0268, 6)

@add(Hollowglass)
class _:
    def blade(s, z, L, w, c):
        plate('spine', N('M -.55,-2 L -.5,24 L -.25,58 L .55,86 L 1.15,56 L 1.15,-2' if c != 'spear' else 'M -.55,-2 L -.8,22 L 0,34 L .8,26 L .55,-2', z, L, w), s.m, th=w * .0036 + .001, edge=w * .0020, bev=w * .0020, r=.001)
        plate('glass', N('M .1,-1 L -1.0,3 L -1.35,20 L -.85,28 L -1.6,45 L -1.05,58 L -1.4,73 L -.25,100 L .5,80 L .25,58' if c != 'spear' else 'M .2,6 L -1.3,20 L -.9,42 L -1.2,58 L -.1,100 L .5,64 L 1.15,48 L .5,30', z, L, w), 'glass', th=w * .0030 + .001, edge=.0016, bev=w * .0042, r=0)
        stroke('glint', NP([(-.95, 46), (-.75, 60), (-.45, 78)] if c != 'spear' else [(-.6, 40), (-.5, 56), (-.2, 76)], z, L, w), w * .0016, 'glassedge.edge', w * .0030 + .0012, 7)
    def guard(s, z, g, k): plate('guard', G('M -9.4,-1.0 L -9,1.6 L -2.8,1.4 L 0,2.4 L 3,1.4 L 7.4,2.6 L 8.4,-1.4 L 2.6,-1.6 C 1.4,-3.6 -.8,-3 -2.4,-1.6 C -4,-1.4 -5.4,-2.8 -6.6,-1.4', z, g, k), s.m, th=.022 * k, edge=.015 * k, bev=.006 * k, r=.002)
    def curve(s, z, L, w):
        plate('spine', N('M -.75,-2 L -1.0,16 L -.75,32 L -.2,50 L .8,68 L 1.05,34 L .95,-2', z, L, w), s.m, th=w * .0036 + .001, edge=w * .0020, bev=w * .0020, r=.001)
        plate('glass', N('M -.1,4 L -1.3,14 L -1.8,32 L -1.4,44 L -2.0,62 L -1.0,82 L 2.0,100 L 1.0,78 L 1.0,56 L .6,40 L .7,22', z, L, w), 'glass', th=w * .0030 + .001, edge=.0016, bev=w * .0062, r=0); stroke('glint', NP([(-1.2, 60), (-.6, 76), (.6, 88)], z, L, w), w * .0016, 'glassedge.edge', w * .0030 + .0012, 7)
    def hammer(s, z):
        slab_x('block', [(-14, 6.2, 5.4), (-13, 7, 6), (-7, 6.4, 5.6), (-5, 4.6, 4.2), (4, 4.6, 4.2), (5, 4, 3.6)], s.m, z, .24); plate('glass', P('M -11.5,8.4 L -19.6,9.6 L -23.4,3 L -21.6,-2.6 L -23.8,-8.6 L -15.4,-10.2 L -11.5,-7.6', z), 'glass', th=.050, edge=.034, bev=.022, r=0); stroke('glint', T([(-20, 6.4), (-21, 1), (-19.8, -4)], z), .008, 'glassedge.edge', .0508, 7)
        s.shard('M 3,5 L 13,11.5 L 15.4,5.4 L 24,3.4 L 13,-1 L 3,-.6', z, 1, .026, .02); s.shard('M 3,-1.6 L 12,-3.6 L 14.8,-10 L 7,-7.6 L 3,-6.4', z, 1, .022, .016)
    def macehead(s, z):
        block('core', [(z - 13, 2.6, 2.6), (z - 11, 3.2, 3.2), (z + 3, 3.2, 3.2), (z + 6, 1.6, 1.6)], s.m, .3)
        for o, a, t in (('M 0,-7 L -7.6,-2 L -6.4,4 L -8.8,9 L -1.6,15 L 2,6', 0, .030), ('M 0,-6 L 7.4,-3.6 L 6,1.6 L 8.6,6 L 2,9.4 L -1,4', .7, .026), ('M 0,-8 L 5.4,-6 L 7.4,1 L 3,5.4 L -1,2', 2.3, .024)):
            b = set(CUR_objects()); plate('glass', P(o, z), 'glass', th=t, edge=.004, bev=.030, r=0); [q.data.transform(Matrix.Rotation(a, 4, 'Z')) for q in CUR_objects() if q not in b]
        around(3, lambda: fin('claw', T([(2.2, -8), (7.6, -4), (8.4, 3), (4.6, 9)], z), taper(2.1), taper(2.1), taper(1.8), s.m, n=9), .5)
    def pick(s, z): plate('shard', P('M 0,3.4 L -11,5 L -17,2.4 L -28,-3.6 L -16,-2.6 L -10,-1.4 L 0,-3.6', z), 'glass', th=.022, edge=.0024, bev=.022, r=0); slab_x('stump', [(0, 3.6, 2.8), (10, 3.2, 2.5), (14, 2.6, 2.1)], s.m, z, .3); plate('chip', P('M 12,2.6 L 18,3.4 L 22.5,-.6 L 17,-2.8 L 12,-2.2', z), 'glass', th=.018, edge=.003, bev=.018, r=0); stroke('glint', T([(-9, 2.6), (-15, 1), (-20, -1.2)], z), .006, 'glassedge.edge', .0228, 7)
    def spear_collar(s, z): block('spine', [(z - 14, 2.1, 2.1), (z - 12, 2.5, 2.4), (z + 5, 2.7, 2.5), (z + 12, 1.6, 1.3)], s.m, .3)

@add(Deepwrought)
class _:
    def blade(s, z, L, w, c):
        t = w * .0036 + .002; plate('slab', N('M -1.15,-1 L -1.15,84 L .30,100 L 1.15,92 L 1.15,-1' if c != 'spear' else 'M -.8,-1 L -1.2,8 L -1.2,56 L 0,100 L 1.2,56 L 1.2,8 L .8,-1', z, L, w), s.m, th=t, edge=.0024, bev=w * .0048, r=0)
        h = {'dagger': 6, 'sword': 12, 'greatsword': 20, 'spear': 7}[c]; plate('base', N('M -1.45,-4 L -1.45,100 L -.5,100 L -.5,62 L .5,62 L .5,100 L 1.45,100 L 1.45,-4', z, h, w), s.m, th=t + .005, edge=t + .001, bev=.004, r=0); s.key(0, z + h * .3, w * .32, (t + .0055) * 100)
        if c in ('sword', 'greatsword'): s.key(0, z + h * .3, w * .14, (t + .0068) * 100, 'ember')
    def guard(s, z, g, k): plate('guard', G('M -10,-2 L -10,2 L -5.6,2 L -5.6,1.0 L 5.6,1.0 L 5.6,2 L 10,2 L 10,-2', z, g, k), s.m, th=.027 * k, edge=.021 * k, bev=.006 * k, r=0)
    def curve(s, z, L, w):
        t = w * .0036 + .002; plate('slab', N('M -1.05,-1 L -1.5,23 L -1.95,25 L -1.95,49 L -1.55,51 L -1.0,73 L -.45,75 L .9,91 L 2.7,100 L 2.25,79 L 1.65,77 L 1.15,54 L .6,52 L .35,28 L .75,26 L .95,-1', z, L, w), s.m, th=t, edge=.0024, bev=w * .0050, r=0)
        plate('base', N('M -1.3,-4 L -1.65,100 L -.8,100 L -.75,60 L .2,60 L .15,100 L .98,100 L 1.2,-4', z, L * .17, w), s.m, th=t + .005, edge=t + .001, bev=.004, r=0); s.key(-.12 * w, z + L * .05, w * .34, (t + .0055) * 100)
    def hammer(s, z):
        slab_x('great_block', [(-23, 7.4, 6.2), (-21.6, 8.8, 7.6), (-10.6, 8.8, 7.6), (-9.2, 7.4, 6.2)], s.m, z, .14); slab_x('neck', [(-10, 5.4, 4.8), (10, 5.4, 4.8)], s.m, z, .14); slab_x('rear_block', [(7.6, 5.8, 5.2), (8.8, 7, 6.4), (22, 7, 6.4), (23.4, 5.8, 5.2)], s.m, z, .14)
        plate('lock', P('M -13.4,2.4 L -4.6,2.4 L -4.6,-2.4 L -13.4,-2.4', z), s.m, th=.081, edge=.077, bev=.004, r=0); s.key(-16.6, z, 2.0, 7.65); s.key(-16.6, z, .9, 7.78, 'ember')
    def macehead(s, z):
        block('cube', [(z - 9, 5, 5), (z - 7.8, 6.2, 6.2), (z + 7.8, 6.2, 6.2), (z + 9, 5, 5)], s.m, .14); slab_x('cross', [(-8.4, 2.6, 2.6), (-7.8, 3.2, 3.2), (7.8, 3.2, 3.2), (8.4, 2.6, 2.6)], s.m, z, .14); block('cross_y', [(z - 3.2, 3.2, 8), (z + 3.2, 3.2, 8)], s.m, .14); s.key(0, z, 1.4, 8.05)
    def pick(s, z): slab_x('arms', [(-26, .4, 2.6), (-22, 2.6, 2.6), (22, 2.6, 2.6), (26, 2.6, .4)], s.m, z, .1); slab_x('lock', [(-7.4, 4, 4), (-6.6, 4.6, 4.6), (6.6, 4.6, 4.6), (7.4, 4, 4)], s.m, z, .14); s.key(0, z, 1.3, 4.65)

@add(Dawnmetal)
class _:
    def blade(s, z, L, w, c):
        e = lambda t: w * .92 / 100 * (.42 + .58 * math.sin(math.pi * min(1, t * .9 + .1)) if t < .44 else math.cos((t - .44) / .56 * math.pi / 2) ** .8) + .0003
        fin('blade', [(0, z - 4), (0, z + L)], e, e, lambda t: (w * .0026 + .0012) * (1 - t) ** .5 + .0006, s.m, k=.12, n=30); stroke('inlay', [(0, z + L * .06), (0, z + L * .4), (0, z + L * .8)], .0034, 'innerlight', lambda t: (w * .0026 + .0012) * (1 - (.08 + .72 * t)) ** .5 + .0012, 16)
    def guard(s, z, g, k): fin('guard', T([(-g, 3.4 * k), (-.45 * g, -2.4 * k), (.45 * g, -2.4 * k), (g, 3.4 * k)], z), lambda t: .015 * k * math.sin(math.pi * t) ** .7 + .0008, lambda t: .015 * k * math.sin(math.pi * t) ** .7 + .0008, lambda t: .019 * k * math.sin(math.pi * t) ** .6 + .001, s.m, k=.15, n=20)
    def curve(s, z, L, w): C = NP([(0, -3), (-2.6, 42), (-1.6, 80), (3.0, 100)], z, L, w); e = lambda a: (lambda t: a * w / 100 * (.6 + t * .8 if t < .5 else 1 * math.cos((t - .5) * math.pi) ** .75) + .0003); fin('blade', C, e(.75), e(.95), lambda t: (w * .0026 + .0012) * (1 - t) ** .5 + .0006, s.m, k=.12, n=30); stroke('inlay', NP([(-.5, 10), (-2.5, 44), (-1.7, 74), (.6, 88)], z, L, w), .0036, 'innerlight', lambda t: (w * .0026 + .0012) * (1 - (.1 + .72 * t)) ** .5 + .0010, 18)
    def hammer(s, z): drum_x('head', [(-22, 5.4, 4.8), (-21, 6.6, 5.8), (-18, 6.4, 5.6), (-10, 4.2, 3.8), (-2, 3.4, 3.1), (6, 3.2, 2.9), (14, 2.4, 2.1), (20, 1.3, 1.1), (24.6, .12, .12)], s.m, z, 18, 70); stroke('inlay', T([(-16, 0), (-6, 0), (8, 0)], z), .0045, 'innerlight', lambda t: .0525 - .024 * min(1, t * 1.6), 14)
    def macehead(s, z): loft('drop', [ring(a / 100, a / 100, (z + y) / 100, 0, 18) for y, a in ((-14, 1.9), (-9, 3.4), (-4, 5.6), (1, 6.6), (5, 5.8), (9, 3.6), (12, .5))], s.m, 70); stroke('inlay', T([(0, -9), (0, 0), (0, 7)], z), .0045, 'innerlight', lambda t: .034 + .036 * math.sin(math.pi * min(1, t * .98 + .02) * .93) , 14)
    def pick(s, z): fin('arc', T([(-27, -6), (-11, 5.5), (11, 5.5), (27, -6)], z), lambda t: .029 * math.sin(math.pi * t) ** .8 + .0008, lambda t: .029 * math.sin(math.pi * t) ** .8 + .0008, lambda t: .026 * math.sin(math.pi * t) ** .7 + .001, s.m, k=.15, n=26)
    def spear_collar(s, z): loft('swell', [ring(q / 100, q * .8 / 100, (z + y) / 100, 0, 16) for y, q in ((-8, 1.6), (0, 2.2), (8, 2.3), (14, 1.6))], s.m, 70)

CATS = ('hatchet', 'dagger', 'sword', 'curved_sword', 'mace', 'warhammer', 'battleaxe', 'pickaxe', 'greatsword', 'spear', 'polearm')
if __name__ == '__main__':   # -- out  families  categories  ppm  views  samples  [blend]
    import traceback
    A = sys.argv[sys.argv.index('--') + 1:]; reset(); items = []
    for f in (ALL if A[1] == 'all' else A[1].split(',')):
        F = ALL[f]()
        for c in (CATS if A[2] == 'all' else A[2].split(',')):
            col = start(f'{f}_{c}')
            try: getattr(F, c)(); items.append(col)
            except Exception: print('FAIL', f, c, traceback.format_exc().replace('\n', ' | ')[-420:])
    render(items, A[0], int(A[3]), A[4].split(','), int(A[5]))
    print('ITEMS', len(items), 'tris', sum(tri_count(i) for i in items))
    if len(A) > 6: save(os.path.abspath(A[6]))
