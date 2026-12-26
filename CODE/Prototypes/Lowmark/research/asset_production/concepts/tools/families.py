"""The eleven metal families. Each class holds one family's shape language; the skeletons below fix size and grip for every family.

Head outlines are in centimetres: x = 0 at the haft (front is negative), z = 0 at the head centre, at battleaxe size.
"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

def P(s, z=0, k=1., x=0):
    """Outline text to points in metres, scaled about the haft and lifted to height z (cm)."""
    return [Vector((p.x * k + x / 100, p.y * k + z / 100)) for p in path(s)]
def T(pts, z=0, k=1., x=0): return [(a * k + x, b * k + z) for a, b in pts]

class Fam:
    m = grip = wood = None; r = 2.25; wood_kw = {}; style = 'strap'; pitch = 2.5
    crown = 13   # how far the haft stands above the head centre
    def __init__(s): s.grip, s.wood = METALS[s.m][5:7]
    def shaft(s, z0, z1, r, g): haft(z0, z1, r, s.wood, gr=min(1.5, r), straight=g, **s.wood_kw)
    def wrap(s, a, b, r=1.5): wrap(a, b, min(r, 1.5), s.grip, s.pitch, .30, s.style)
    def hafted(s, butt, top, r, g, bs=1.):
        s.shaft(g[0] - 2, top, r, g); s.wrap(g[0] + .5, g[1] - .5, r); s.cap(g[0], butt, bs * r / 2.25)
    # --- categories ---
    def cap(s, z, b, k):
        """Butt cap; short ones are built at 11 cm and scaled so their parts keep their order."""
        if z - b >= 11: return s.butt(z, b, k)
        import kit; before = set(kit.CUR.objects); s.butt(z, z - 11, 1.); fit_z(before, z, k, (z - b) / 11)
    def battleaxe(s): s.hafted(-27, 66 + s.crown, s.r, (-14, 24.5)); s.collar(66, 1.); s.axe(66, 1., True); s.fitting(34)
    def fitting(s, z): pass

class Copper(Fam):
    m = 'copper'; wood_kw = dict(knots=1, bend=1.4); style = 'cord'; pitch = 2.0
    def butt(s, z, b, k):
        loft('butt', [ring(a * k / 100, a * k * .92 / 100, y / 100) for y, a in ((b, 1.6), (b + 1.2, 2.7), (b + 4, 3.1), (z - 2.5, 2.9), (z, 2.1))], s.m, 60)
        rivet(0, (b + z) / 2, 2.55 * k, 'copper.dark', .8 * k)
    def collar(s, z, k):
        for dz in (2.6, -2.8): cross_lace(0, z + dz * k, 3.3 * k, 2.4 * k, 3.35 * k, 'rawhide', .5 * k)
        for dz in (7.4, -8.0): wrap(z + dz * k - 1.6, z + dz * k + 1.6, s.r, 'rawhide', 1.0, .42, 'cord')
    def axe(s, z, k, rear):
        plate('head', P('M 3,6.5 C -4,7.5 -10,10 -15,15 C -22,13.5 -25.5,6 -24.5,-3 C -23.5,-11 -19,-15.5 -13.5,-15 C -10.5,-9 -4,-6.5 3,-6.5' + (' C 11.5,-7 12,7 3,6.5' if rear else ' C 6,-5 6,5 3,6.5'), z, k), s.m, th=.031 * k, edge=.008 * k, bev=.030 * k, r=.01, sharp=40)
        for x, y, q in ((-12.5, 6, 2.4), (-17, -1.5, 2.6), (-12, -7.5, 2.2), (-8, .5, 2.0)):
            for d, tn in ((0, -.13), (-.55, .16)): decal('dimple', P('M 1,0 C 1,1.25 -1,1.25 -1,0 C -1,-1.25 1,-1.25 1,0' if not d else 'M .8,-.35 C .5,-1.15 -.5,-1.15 -.8,-.35 C -.4,-.8 .4,-.8 .8,-.35', z + y * k, k * q, x * k), 'copper', (.0312 if not d else .0322) * k, tone=lambda c, t=tn: t)
        decal('verdigris', P('M -3.2,6.4 C -5.6,5.6 -5.4,2.8 -3.4,3.2 C -2.4,4 -2.2,5.6 -3.2,6.4', z, k), 'verdigris', .0313 * k)

class Iron(Fam):
    m = 'iron'; crown = 10.5
    def butt(s, z, b, k): block('butt', [(b, 2.3 * k, 2.0 * k), (b + .7, 3.0 * k, 2.7 * k), (z - .6, 3.0 * k, 2.7 * k), (z, 2.5 * k, 2.2 * k)], s.m, .22); rivet(0, (b + z) / 2, 2.6 * k, 'iron.edge', .9 * k)
    def collar(s, z, k): block('socket', [(z - 9 * k, 2.9 * k, 2.9 * k), (z - 8 * k, 3.6 * k, 3.5 * k), (z + 8 * k, 3.6 * k, 3.5 * k), (z + 9 * k, 2.9 * k, 2.9 * k)], s.m, .22)
    def axe(s, z, k, rear):
        plate('blade_edge', P('M -14,13.5 L -21.5,14.5 L -24.5,-18 L -13,-17 L -12,-7', z, k), 'iron.edge', th=.009 * k, edge=.0015, bev=.022 * k, r=.004)
        plate('blade', P('M 0,8 L -8.5,8 L -8.5,11.6 L -18.5,12.6 L -20.8,-15.6 L -11.6,-14.8 L -10.6,-6.6 L 0,-6.6', z, k), s.m, th=.017 * k, edge=.012 * k, bev=.006, r=.004)
        plate('patch', P('M -7.5,6 L -16,7 L -16.8,-3.6 L -7.5,-3.0', z, k), s.m, th=.0225 * k, edge=.018 * k, bev=.005, r=.003)
        for x, y in ((-9.4, 3.8), (-14.2, 4.4), (-14.6, -1.4)): rivet(x * k, z + y * k, 2.2 * k, 'iron.edge', 1.05 * k)
        for y in (4.6, -4.6): rivet(0, z + y * k, 3.45 * k, 'iron.edge', 1.1 * k)
        decal('rust', P('M -8.6,-6 L -7,-2.8 L -4.2,-4 L -4,-6.4', z, k), 'rust', .0172 * k)
        if rear: slab_x('poll', [(3, 4.6, 3.0), (8.4, 4.6, 3.0), (8.8, 5.8, 3.9), (13.2, 5.8, 3.9), (14.0, 5.0, 3.2)], s.m, z, .22)
        else: slab_x('poll', [(2, 4 * k, 2.6 * k), (6.6 * k, 4 * k, 2.6 * k), (7.2 * k, 3.4 * k, 2 * k)], s.m, z, .22)

class Steel(Fam):
    m = 'steel'; crown = 8
    def butt(s, z, b, k): block('butt', [(b, .9 * k, .8 * k), (b + 1.8, 2.8 * k, 2.4 * k), (z - 1.2, 3.1 * k, 2.7 * k), (z, 2.3 * k, 2.1 * k)], s.m, .36)
    def collar(s, z, k):
        block('socket', [(z - 7.5 * k, 2.9 * k, 2.9 * k), (z - 6.8 * k, 3.4 * k, 3.4 * k), (z + 7 * k, 3.4 * k, 3.4 * k), (z + 9.6 * k, 1.8 * k, 1.8 * k)], s.m, .36)
        plate('strap', P('M -1.15,-6 L -1.15,-21 L 0,-24 L 1.15,-21 L 1.15,-6', z, k), s.m, th=(s.r + .35) / 100, edge=(s.r + .1) / 100, bev=.004, r=.001)
        for y in (-12, -19): rivet(0, z + y * k, s.r + .2, 'brass', .5 * k)
    def axe(s, z, k, rear):
        plate('blade', P('M 0,5.4 L -8,5.4 L -17.5,16.6 L -21.5,17.6 L -23.6,0 L -21.5,-17.6 L -17.5,-16.6 L -8,-5.4 L 0,-5.4', z, k), s.m, th=.015 * k, edge=.0012, bev=.038 * k, r=.002)
        decal('chevron', P('M -14.6,6.2 L -9.6,0 L -14.6,-6.2 L -12.6,-6.2 L -7.6,0 L -12.6,6.2', z, k), 'enamel', .0152 * k)
        if rear: slab_x('poll', [(3, 3.6, 2.6), (8.2, 3.6, 2.6), (8.8, 4.5, 3.3), (11.6, 4.5, 3.3), (12.4, 3.7, 2.6)], s.m, z, .36)
        else: slab_x('poll', [(2, 3.4 * k, 2.4 * k), (6 * k, 3.4 * k, 2.4 * k), (6.8 * k, 2.6 * k, 1.7 * k)], s.m, z, .36)

class Cinderbrand(Fam):
    m = 'cinderbrand'; crown = 8
    def shackle(s, z, h, k, y=0):
        block('shackle', [(z - h, 2.8 * k, 2.6 * k), (z - h + .6, 3.4 * k, 3.1 * k), (z + h - .6, 3.4 * k, 3.1 * k), (z + h, 2.8 * k, 2.6 * k)], s.m, .4)
        slab_x('hasp', [(2.6 * k, h * .8, 1.1 * k), (4.6 * k, h * .8, 1.1 * k), (5.0 * k, h * .5, .7 * k)], s.m, z, .3)
    def butt(s, z, b, k):
        s.shackle(z - 1.8, 1.8, .92 * k); block('butt', [(b + 2.4, 1.5 * k, 1.4 * k), (b + 4, 2.7 * k, 2.4 * k), (z - 3, 2.4 * k, 2.2 * k)], s.m, .4)
        fin('butt_hook', T([(-.5, 4), (.2, .6), (5.6, .2), (7, 4.4)], b, 1), lambda t: .017 * k * (1 - t) ** .9, lambda t: .017 * k * (1 - t) ** .9, lambda t: .014 * k * (1 - t) + .001, s.m, n=10)
    def collar(s, z, k): block('socket', [(z - 10 * k, 2.7 * k, 2.7 * k), (z - 9 * k, 3.4 * k, 3.3 * k), (z + 7 * k, 3.7 * k, 3.5 * k), (z + 9 * k, 2.6 * k, 2.4 * k)], s.m, .4); s.shackle(z - 13 * k, 1.7 * k, k * s.r / 2.25)
    def axe(s, z, k, rear):
        plate('blade', P('M 1,8 C -6,8.4 -12,12 -20,18.5 C -17.4,9 -17.6,0 -22,-8.5 C -20.5,-16 -13.5,-23 -3.6,-25.5 C -9.5,-19.5 -11.4,-12.5 -8.4,-7 L 1,-7', z, k), s.m, th=.019 * k, edge=.0014, bev=.013 * k, r=.002)
        stroke('edge_light', T([(-19.0, 16.6), (-16.4, 6), (-17.4, 0), (-20.8, -8.2)], z, k), .0062 * k, 'steel', .0085 * k)
        plate('frame', P('M -4.4,4.6 L -4.4,-3.8 L -12.6,-4.4 L -13,4.8', z, k), s.m, th=.0215 * k, edge=.018 * k, bev=.006, r=.002)
        decal('brand', P('M -6,3 L -6,-2.4 L -11.4,-2.8 L -11.6,3.2', z, k), 'cinderbrand.dark', .0216 * k); decal('brand', P('M -6.8,2.1 L -6.8,-1.6 L -10.6,-1.9 L -10.8,2.3', z, k), 'brand', .0228 * k)
        if rear: fin('rear_hook', T([(2, 3.5), (15, 8.5), (22.5, 0), (19, -15)], z, k), lambda t: .040 * (1 - t) ** .85, lambda t: .034 * (1 - t) ** .85, lambda t: .024 * (1 - t) ** .8 + .001, s.m, n=14)
        else: slab_x('poll', [(2, 3.2 * k, 2.3 * k), (6 * k, 3.0 * k, 2.2 * k), (7 * k, 2 * k, 1.5 * k, -.6)], s.m, z, .4)

class Stillsilver(Fam):
    m = 'stillsilver'; crown = 8; wood_kw = {}; style = 'cord'; pitch = 1.5
    def swirl(s, z0, z1, r):
        n = 40; rings = []   # collar wraps the haft like water round a stone
        for i in range(n):
            t = i / (n - 1); a0 = t * TAU * 1.35 + 2.4; z = z0 + (z1 - z0) * t; w = .5 + 1.3 * math.sin(math.pi * t) ** .7
            c = lambda rr, dz: (rr * 1.1 * math.cos(a0) / 100, rr * math.sin(a0) / 100, (z + dz) / 100); rings.append([c(r - .2, -w), c(r + .55, -w * .5), c(r + .75, 0), c(r + .55, w * .5), c(r - .2, w)])
        loft('swirl', rings, s.m, 60)
    def butt(s, z, b, k):
        loft('butt', [ring(a * k / 100, a * k * .94 / 100, y / 100, x / 100) for y, a, x in ((z, 2.0, 0), (z - 2, 2.7, 0), (z - 5, 2.7, .1), (z - 7.5, 1.9, .5), (b + 3, 1.3, 1.0))], s.m, 60)
        fin('curl', T([(.6, 4.6), (1.4, -.6), (7.6, -.6), (6.6, 5.4), (3.8, 3.4)], b, 1), lambda t: .013 * k * (1 - t) ** .7, lambda t: .013 * k * (1 - t) ** .7, lambda t: .012 * k * (1 - t) ** .7 + .001, s.m, k=.3, n=16)
    def bead(s, x, z, r, y):
        for q in (-1, 1): loft('bead', [[((x + r * f * math.cos(a)) / 100, q * (y + h * r) / 100, (z + r * f * math.sin(a)) / 100) for a in [j * TAU / 10 for j in range(10)]] for f, h in ((1, -.4), (.95, .25), (.62, .7), (.12, .92))], 'riverglass', 60)
    def collar(s, z, k): loft('socket', [ring(a * k / 100, a * k * .95 / 100, (z + y * k) / 100) for y, a in ((-10, 2.5), (-8, 3.0), (0, 3.7), (6, 3.3), (9, 2.4))], s.m, 60); s.swirl(z - 24 * k, z - 9 * k, s.r)
    def axe(s, z, k, rear):
        w = lambda p: (.018 + .034 * max(0, min(1, (16 - abs((p.y * 100 - z) / k - 3)) / 16))) * k if p.x < -.10 * k else .010 * k
        plate('blade', P('M 2,6 C -3,7 -7.5,12 -6.5,24.5 C -19,22.5 -28.5,8 -26,-5 C -24.4,-13 -17.5,-16.5 -11.6,-13 C -15.2,-10.6 -13,-6 -7,-5.6 C -3,-5.4 0,-6 2,-6', z, k), s.m, th=.017 * k, edge=.0014, bev=w, r=.002, sharp=40)
        for a, y in (((-9.6, 17), 0), ((-6.4, 10), 1)): stroke('ripple', T([(a[0], a[1]), (-20 + 5 * y, 9 - 2 * y), (-20 + 5 * y, -3), (-14.5 + 4 * y, -7.4 + 2.4 * y)], z, k), .0065 * k, 'stillsilver.dark', .0166 * k)
        if rear: fin('rear_curl', T([(2, 2.4), (13, 7.5), (24, -.5), (17, -12), (10.5, -5.5)], z, k), lambda t: .033 * (1 - t) ** .75, lambda t: .030 * (1 - t) ** .75, lambda t: .022 * (1 - t) ** .7 + .001, s.m, k=.3, n=18)
        s.bead(-1.2 * k, z + .4 * k, 1.75 * k, 3.4 * k)

class Skirl(Fam):
    m = 'skirl'; crown = 9.5; wood_kw = dict(twist=.17); style = 'cord'; pitch = 2.1
    def butt(s, z, b, k):
        block('butt_cap', [(b + 5.4, 2.1 * k, 1.8 * k), (b + 7.4, 2.9 * k, 2.6 * k), (z - 1.2, 3.1 * k, 2.8 * k), (z, 2.2 * k, 2.0 * k)], s.m, .42)
        fin('butt_point', T([(0, 6.2), (.3, 3.0), (3, 0)], b, 1), lambda t: .021 * k * (1 - t) ** .9, lambda t: .019 * k * (1 - t) ** .9, lambda t: .017 * k * (1 - t) + .001, s.m, n=7)
    def collar(s, z, k, lace=(4.6, -1.0, -6.6)):
        for q in (-1, 1): plate('cheek', [(q * a, b) for a, b in P('M 1.35,9.1 L 3.6,10.1 L 5.2,6.9 L 5.2,-6.3 L 3.9,-10.9 L 1.9,-15.5 L 1.35,-10.9', z, k)], s.m, th=.0375 * k, edge=.027 * k, bev=.009 * k, r=.006 * k)
        for y in lace: cross_lace(0, z + y * k, 2.0 * k, 1.55 * k, 3.75 * k, 'wool', .42 * k)
    def fitting(s, z): block('mid_band', [(z - 2, 2.5, 2.3), (z - 1.4, 3.1, 2.8), (z + 1.4, 3.1, 2.8), (z + 2, 2.5, 2.3)], s.m, .42)
    def tail(s, z, k):
        for nm, C, a, y in (('tail_upper', [(3.6, 3.7), (11, 3.4), (17, 5.4), (22.5, 10.5)], 4.0, .026), ('tail_lower', [(3.6, -3.6), (8.6, -4.8), (13, -4.4), (17, -1.6)], 2.8, .022)):
            fin(nm, T(C, z, k), lambda t: a / 100 * k * (1 - t) ** .95, lambda t: a * .95 / 100 * k * (1 - t) ** .95, lambda t: y * k * (1 - t) ** .8 + .001, s.m, n=12)
    def axe(s, z, k, rear):
        o = plate('blade', P('M -3,5.4 L -9.5,8 C -9.8,15 -3,22.6 10,26.5 C -4,28.2 -15.5,24 -20.4,15 L -24.5,-18.5 C -17.5,-14.6 -12.5,-10.6 -9.5,-7 L -3,-6', z, k), s.m, th=.014 * k, edge=.0010, bev=.013 * k, r=.001)
        if rear: cut(o, P('M -18.6,8.6 L -8,4.4 L -8,3.4 L -19.2,4.0', z, k), .0035); cut(o, P('M -19.6,-.4 L -8,.0 L -8,-1.1 L -20.2,-5.6', z, k), .0035); s.tail(z, k)
        else: cut(o, P('M -19,5 L -8,1.6 L -8,.0 L -19.6,-1.6', z, k), .003); slab_x('poll', [(4 * k, 3.4 * k, 2.4 * k), (7 * k, 2.6 * k, 1.9 * k, .8 * k), (8.6 * k, 1.2 * k, 1.0 * k, 1.6 * k)], s.m, z, .4)
        for y, e in ((13.4, 1.5), (16.0, 3.8), (18.6, 6)): stroke('flute', T([(-16.4 + (y - 13) * .6, y - 1), (-12, y + 2.6), (e - 7.5, y + 4.4)], z, k), .0048 * k, 'skirl.dark', .0135 * k)

class Mirewrought(Fam):
    m = 'mirewrought'; r = 2.4; pitch = 3.0; crown = 9.6
    def stone(s, x, z, a, b, y):
        for q in (-1, 1): loft('stone', [[((x + a * f * math.cos(t)) / 100, q * (y + h) / 100, (z + b * f * math.sin(t)) / 100) for t in [j * TAU / 9 + .3 for j in range(9)]] for f, h in ((1, -.6), (.96, .3), (.66, .9), (.15, 1.1))], 'mudstone', 60)
    def butt(s, z, b, k):
        for i, (a, h) in enumerate(((2.5, 0), (3.1, 2.4), (3.7, 4.8))): block('step', [(max(b, z - h - 3.0 - 2 * (i == 2)), a * k, a * .9 * k), (z - h - .5, a * k, a * .9 * k), (z - h, (a - .4) * k, (a * .9 - .4) * k)], s.m, .3)
        s.stone(0, b + 4.0, 2.2 * k, 2.4 * k, 3.1 * k)
    def collar(s, z, k):
        for a, b, w in ((-14, -8, 3.9), (-9, 5, 3.5), (4, 8.5, 3.0)): block('collar', [(z + a * k, w * k, w * .95 * k), (z + (b - .7) * k, w * k, w * .95 * k), (z + b * k, (w - .5) * k, (w * .95 - .5) * k)], s.m, .3)
    def fitting(s, z): block('mid_band', [(z - 2.8, 3.2, 3.0), (z + 1.6, 3.2, 3.0), (z + 2.4, 2.7, 2.5)], s.m, .3)
    def axe(s, z, k, rear):
        for i, o in enumerate(('M 0,6 L -11,8 L -17,7.6 L -25.5,-20.5 L -5,-18.5 L 0,-8', 'M 0,6.6 L -10,8.4 L -14.4,8 L -20.6,-15.4 L -5,-14.6 L 0,-7.6', 'M 0,7 L -9,8.6 L -11.6,8.4 L -15.6,-9.8 L -4.6,-10 L 0,-7')):
            plate('terrace', P(o, z, k), s.m, th=(.011 + .009 * i) * k, edge=(.0055 + .0088 * i) * k, bev=.007 * k, r=.007 * k)
        for a, b in (((-16.2, 2), (-21.6, -16.6)), ((-12.6, 3), (-16.8, -11.4))): stroke('rust', T([a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), b], z, k), .0135 * k, 'bogrust', (.0112 if a[0] < -14 else .0202) * k, 8)
        for i in range(4): stroke('cut_mark', T([(-7 - i * 1.7, 4.2 - i * .1), (-7.5 - i * 1.7, 1.8), (-7.9 - i * 1.7, -.6)], z, k), .006 * k, 'mirewrought.dark', .0292 * k, 6)
        slab_x('poll', [(2.6 * k, 5.4 * k, 3.1 * k), (7 * k, 5.4 * k, 3.1 * k), (7.2 * k, 6.8 * k, 3.7 * k, -.8 * k), (11.6 * k, 6.8 * k, 3.7 * k, -.8 * k), (12.4 * k, 6.0 * k, 3.0 * k, -.8 * k)] if rear else [(2 * k, 4 * k, 2.6 * k), (6.6 * k, 4 * k, 2.6 * k), (7.2 * k, 3.4 * k, 2 * k)], s.m, z, .3)

class Ashsteel(Fam):
    m = 'ashsteel'; r = 2.35; crown = 10
    def hexa(s, nm, st, m=None, x=0, tilt=0): return loft(nm, [ring(a / 100, b / 100, z / 100, x / 100, 6, 2, tilt, 0) for z, a, b in st], m or s.m, 20)
    def butt(s, z, b, k): s.hexa('butt', [(b, 1.4 * k, 1.3 * k), (b + 2.4, 3.5 * k, 3.2 * k), (z - 1, 3.2 * k, 2.9 * k), (z, 2.4 * k, 2.2 * k)])
    def collar(s, z, k): s.hexa('collar', [(z - 15 * k, 2.9 * k, 2.9 * k), (z - 14 * k, 3.6 * k, 3.5 * k), (z + 9 * k, 4.2 * k, 4.0 * k), (z + 12 * k, 2.2 * k, 2.0 * k)])
    def fitting(s, z): s.hexa('mid_band', [(z - 2.2, 2.7, 2.5), (z - 1.4, 3.3, 3.1), (z + 1.6, 3.3, 3.1), (z + 2.4, 2.7, 2.5)])
    def axe(s, z, k, rear):
        plate('blade', P('M 0,8 L -5,8 L -5,12.5 L -10.5,12.5 L -10.5,17 L -16.5,17 L -16.5,21.5 L -26.5,19 L -29,5 L -18.5,-14.5 L -9.5,-8 L 0,-8', z, k), s.m, th=.024 * k, edge=.0016, bev=lambda p: (.066 if p.x < -.17 * k else .010) * k, r=0)
        stroke('charcoal', T([(-18.4, 16), (-19.4, 6), (-13.4, -6.4)], z, k), .017 * k, 'ashsteel.dark', .0232 * k, 7, False); stroke('seam', T([(-18.0, 14.8), (-19.0, 6), (-13.6, -5.2)], z, k), .0085 * k, 'seam', .0246 * k, 7)
        slab_x('poll', [(2.8 * k, 5.4 * k, 3.4 * k), (8.4 * k, 4.6 * k, 3.0 * k, 1.0 * k), (10 * k, 3.2 * k, 2.0 * k, 1.4 * k)] if rear else [(2 * k, 4 * k, 2.8 * k), (6 * k, 3.4 * k, 2.4 * k, .6 * k)], s.m, z, .5)

class Hollowglass(Fam):
    m = 'hollowglass'; style = 'cord'; pitch = 1.1; wood_kw = dict(knots=1)
    def shard(s, o, z, k, th, bev=.03):
        plate('glass', P(o, z, k), 'glass', th=th * k, edge=.0035 * k, bev=bev * k, r=0)
    def glint(s, a, b, z, k, y): stroke('glint', T([a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), b], z, k), .008 * k, 'glassedge.edge', y * k, 7)
    def butt(s, z, b, k): block('butt', [(b + 1.6, 1.9 * k, 1.7 * k), (b + 3.4, 2.9 * k, 2.6 * k), (z - 2, 2.6 * k, 2.4 * k), (z, 2.1 * k, 1.9 * k)], s.m, .3); s.shard('M -2.0,5.4 L -.6,-.2 L 1.2,1.8 L 2.6,.6 L 2.4,5.4', b, k, .019, .008)
    def collar(s, z, k):
        block('spine', [(z - 26 * k, 2.6 * k, 2.6 * k), (z - 24 * k, 3.0 * k, 2.9 * k), (z - 6 * k, 3.4 * k, 3.2 * k), (z + 9 * k, 3.0 * k, 2.8 * k), (z + 15 * k, 1.5 * k, 1.4 * k)], s.m, .3)
        plate('sag', P('M 2.6,9 L -6,10.5 C -7.6,7 -5.6,5.6 -7.4,2.6 C -8.6,-1 -5.8,-2.4 -7.6,-6 C -8.6,-9.6 -6,-11 -4.4,-13.5 L 2.6,-10', z, k), s.m, th=.031 * k, edge=.021 * k, bev=.008 * k, r=.004)
    def axe(s, z, k, rear):
        s.shard('M -3,9 L -10.5,25.5 L -16,14 L -26.5,8.6 L -22.4,-3.2 L -27.4,-12.4 L -14.4,-21.5 L -8.6,-10.6 L -3,-11', z, k, .021, .036)
        s.glint((-15, 13.6), (-23.6, 8.4), z, k, .0195); s.glint((-21.6, 2), (-20.6, -5), z, k, .0195)
        plate('frame', P('M 2.6,12 L -7,17.5 L -9.5,20 C -8,14 -13.6,12.5 -12,7.5 C -16.5,4.5 -11,.5 -14,-4 C -16.8,-9 -10.6,-10 -11,-17 L -7,-12.6 L 2.6,-11', z, k), s.m, th=.032 * k, edge=.023 * k, bev=.012 * k, r=.002)
        if rear: plate('rear_frame', P('M 0,10.5 L 7.6,12.6 L 8.6,6.4 L 11.4,4.6 L 7,.4 L 9.4,-3.4 L 6,-10.5 L 0,-11', z, k), s.m, th=.028 * k, edge=.019 * k, bev=.010 * k, r=.002)
        if rear: s.shard('M 2,8 L 9.6,17.5 L 13.4,8.5 L 20.5,6.4 L 11,1.6 L 2,2', z, k, .018, .02); s.shard('M 2,-1.6 L 9.4,-3.2 L 12.6,-11.4 L 5,-8.6 L 2,-8.6', z, k, .016, .016)

class Deepwrought(Fam):
    m = 'deepwrought'; pitch = 3.4; crown = 12
    def shaft(s, z0, z1, r, g):
        block('column', [(g[1] - .5, 1.6, 1.6), (g[1] + 2.5, r, r), (z1, r, r)], s.m, .34); block('core', [(z0, 1.2, 1.2), (g[1], 1.2, 1.2)], s.m, .4)
    def butt(s, z, b, k): block('butt', [(b, 2.8 * k, 2.6 * k), (b + .9, 3.7 * k, 3.4 * k), (z - 3.6, 3.7 * k, 3.4 * k), (z - 3.2, 3.0 * k, 2.7 * k), (z, 2.6 * k, 2.3 * k)], s.m, .18); s.key(0, (b + z) / 2 - 1.4, 1.5 * k, 3.45 * k)
    def key(s, x, z, r, y, m='brass'): decal('key', [((x + a * r) / 100, (z + b * r) / 100) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], m, y / 100)
    def collar(s, z, k): block('eye', [(z - 11 * k, 3.2 * k, 3.2 * k), (z - 10 * k, 4.2 * k, 4.2 * k), (z + 10 * k, 4.2 * k, 4.2 * k), (z + 11 * k, 3.2 * k, 3.2 * k)], s.m, .2)
    def fitting(s, z): block('mid_block', [(z - 3, 2.6, 2.6), (z - 2.4, 3.2, 3.2), (z + 2.4, 3.2, 3.2), (z + 3, 2.6, 2.6)], s.m, .2)
    def axe(s, z, k, rear):
        plate('front_block', P('M 1.6,8.4 L -10,8.4 L -10,12.6 L -17,12.6 L -17,-12.6 L -10,-12.6 L -10,-8.4 L 1.6,-8.4 L 1.6,-3 L -3.6,-3 L -3.6,3 L 1.6,3', z, k), s.m, th=.046 * k, edge=.034 * k, bev=.012 * k, r=0)
        plate('edge', P('M -15.5,12.6 L -20,20.5 L -27,22.5 L -27,-22.5 L -20,-20.5 L -15.5,-12.6', z, k), s.m, th=.032 * k, edge=.0012, bev=lambda p: (.085 if p.x < -.24 * k else .010) * k, r=0)
        decal('ground_edge', P('M -25.2,21.6 L -26.6,22.1 L -26.6,-22.1 L -25.2,-21.6', z, k), 'deepwrought.edge', .0075 * k)
        plate('rear_block', P('M 2.0,8.4 L 11.8,8.4 L 11.8,-8.4 L 2.0,-8.4 L 2.0,-2.6 L -3.2,-2.6 L -3.2,2.6 L 2.0,2.6' if rear else 'M 2,5.4 L 7,5.4 L 7,-5.4 L 2,-5.4 L 2,-2.6 L -3.2,-2.6 L -3.2,2.6 L 2,2.6', z, k), s.m, th=.046 * k, edge=.034 * k, bev=.012 * k, r=0)
        s.key(-8.0 * k, z, 1.9 * k, 4.65 * k); s.key(-8.0 * k, z, .85 * k, 4.78 * k, 'ember')
        for y in (8.6, -8.6): stroke('joint', T([(-10.6, y), (-13, y), (-16, y)], z, k), .006 * k, 'deepwrought.dark', .0462 * k, 4, False)

class Dawnmetal(Fam):
    m = 'dawnmetal'; r = 1.9; crown = 14
    def __init__(s): super().__init__(); s.z0 = 0
    def shaft(s, z0, z1, r, g):
        n = 40; rings = []
        for i in range(n):
            t = i / (n - 1); z = z0 + (z1 - z0) * t; q = (1.62 + .42 * max(0, min(1, (z - g[1]) / 18))) * (1 - max(0, min(1, (z - z1 + 22) / 22)) ** 2) + .1; rings.append(ring(q * 1.08 / 100, q * .96 / 100, z / 100, 0, 16))
        loft('haft', rings, s.m, 60)
    def wrap(s, a, b, r=1.5): loft('ivory', [ring(q * 1.08 / 100, q * .96 / 100, z / 100, 0, 16) for z, q in ((a, 1.62), (a + 1.5, 1.80), ((a + b) / 2, 1.90), (b - 1.5, 1.80), (b, 1.62))], 'ivory', 60)
    def butt(s, z, b, k): loft('butt', [ring(q * k / 100, q * k * .92 / 100, y / 100, 0, 16) for y, q in ((b, .15), (b + 2.4, 1.1), (b + 6, 2.2), (z - 3, 2.35), (z, 1.8))], s.m, 60)
    def collar(s, z, k): pass
    def axe(s, z, k, rear):
        w = lambda t: .052 * k * math.sin(math.pi * min(1, max(0, t))) ** .8 + .0006
        fin('crescent', T([(-11.0, 25), (-28.5, 13), (-28.5, -12), (-13.0, -22.5)], z, k), w, w, lambda t: .0135 * k * math.sin(math.pi * t) ** .6 + .001, s.m, k=.18, n=24)
        plate('neck', P('M 1.4,-30 C 1,-17 -2,-8.6 -8,-8 C -13,-7.6 -17,-9.6 -19,-13 L -20.4,13 C -17,9.4 -12,7.6 -7.4,8.2 C -3,8.8 .2,10.6 1.4,14', z, k), s.m, th=.0125 * k, edge=.0062 * k, bev=.012 * k, r=0, sharp=80)
        stroke('inlay', T([(-14.2, 18.6), (-25.4, 9.5), (-25.4, -8.5), (-15.6, -16.6)], z, k), .0052 * k, 'innerlight', .0142 * k, 18)
        if rear: fin('rear_taper', T([(0, 2.4), (6, 1.8), (12, .6), (18, -2.2)], z, k), lambda t: .040 * (1 - t) ** 1.1, lambda t: .040 * (1 - t) ** 1.1, lambda t: .018 * (1 - t) + .001, s.m, k=.2, n=14)

ALL = dict(copper=Copper, iron=Iron, steel=Steel, cinderbrand=Cinderbrand, stillsilver=Stillsilver, skirl=Skirl, mirewrought=Mirewrought, ashsteel=Ashsteel, hollowglass=Hollowglass, deepwrought=Deepwrought, dawnmetal=Dawnmetal)

if __name__ == '__main__':   # -- out  families  categories  ppm  views  samples  [blend]
    import traceback
    A = sys.argv[sys.argv.index('--') + 1:]; reset(); items = []
    for f in (ALL if A[1] == 'all' else A[1].split(',')):
        F = ALL[f]()
        for c in A[2].split(','):
            col = start(f'{f}_{c}')
            try: getattr(F, c)(); items.append(col)
            except Exception: print('FAIL', f, c, traceback.format_exc().replace('\n', ' | ')[-500:])
    render(items, A[0], int(A[3]), A[4].split(','), int(A[5]))
    print('ITEMS', {i.name: tri_count(i) for i in items})
    if len(A) > 6: save(os.path.abspath(A[6]))
