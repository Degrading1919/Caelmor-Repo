"""First modeling prototypes: combined Skirl Warhammer, iron sword, steel greatsword, bow, shield."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

def skirl_warhammer(name='skirl_warhammer'):
    """Sol's face, solid neck, laced collar and straight haft; swept tails and paired tapering openings; no crest."""
    c = start(name); m = 'skirl'; H = 62.5   # head centre height above grip centre
    haft(-18, 72.0, 2.3, 'stormwood', twist=.17, gr=1.5, straight=(-14, 24.5))
    # striking face: tall chamfered block, straight in front
    slab_x('face', [(-22.2, 6.6, 3.5), (-21.2, 7.9, 4.6), (-17.6, 7.9, 4.6), (-16.4, 6.6, 3.5)], m, H, .42)
    # solid neck, pierced by two tapering openings that narrow toward the haft
    nk = plate('neck', 'M -16.9,67.8 L -13.6,66.9 L -4.0,67.8 L -4.0,57.2 L -13.6,58.1 L -16.9,57.2', m, th=.030, edge=.017, bev=.013, r=.004)
    cut(nk, 'M -14.6,65.6 L -5.4,64.2 L -5.4,63.7 L -14.6,63.3', .0035); cut(nk, 'M -14.6,61.7 L -5.4,61.3 L -5.4,60.8 L -14.6,59.4', .0035)
    # split collar: two cheeks either side of the haft, laced in cream wool
    for s in (-1, 1):
        plate('cheek', [(s * x / 100, z / 100) for x, z in ((1.35, 71.6), (3.6, 72.6), (5.2, 69.4), (5.2, 56.2), (3.9, 51.6), (1.9, 47.0), (1.35, 51.6))], m, th=.0375, edge=.027, bev=.009, r=.006)
    for z in (66.6, 61.0, 55.6): cross_lace(0, z, 2.0, 1.55, 3.75, 'wool', .42)
    # swept split tail: the upper fin is longer and rises back; the lower follows it
    U = [(3.6, 66.2), (11.5, 66.0), (19.5, 68.6), (26.8, 74.6)]; D = [(3.6, 58.8), (9.5, 57.6), (15.0, 58.2), (20.2, 61.4)]
    fin('tail_upper', U, lambda t: .043 * (1 - t) ** .95, lambda t: .040 * (1 - t) ** .95, lambda t: .027 * (1 - t) ** .8 + .001, m, n=14)
    fin('tail_lower', D, lambda t: .030 * (1 - t) ** .95, lambda t: .029 * (1 - t) ** .95, lambda t: .023 * (1 - t) ** .8 + .001, m, n=12)
    for o, a, b in ((1.25, .10, .56), (0, .08, .66), (-1.25, .10, .56)):
        Q = []
        for i in range(4):
            t = a + (b - a) * i / 3; p = bez(U, t); d = (bez(U, t + .01) - bez(U, t - .01)).normalized(); Q.append(p + Vector((-d.y, d.x)) * o * (1 - t))
        stroke('flute', Q, .0050, 'skirl.dark', lambda s, a=a, b=b: .027 * (1 - (a + (b - a) * s)) ** .8 + .0012)
    block('mid_band', [(29.4, 2.5, 2.3), (30.0, 3.1, 2.8), (32.8, 3.1, 2.8), (33.4, 2.5, 2.3)], m, .42)
    wrap(-13.5, 24.0, 1.5, 'wool', 2.1, .34, 'cord')
    block('butt_cap', [(-13.8, 2.2, 2.0), (-15.2, 3.1, 2.8), (-19.6, 2.9, 2.6), (-21.6, 2.2, 1.9)][::-1], m, .42)
    fin('butt_long', [(-.6, -20.6), (.2, -23.6), (2.6, -26.9)], lambda t: .019 * (1 - t) ** .9, lambda t: .015 * (1 - t) ** .9, lambda t: .015 * (1 - t) + .001, m, n=7)
    fin('butt_short', [(1.2, -20.2), (3.2, -21.8), (5.0, -24.0)], lambda t: .010 * (1 - t), lambda t: .011 * (1 - t), lambda t: .012 * (1 - t) + .001, m, n=6)
    return c

def iron_sword(name='iron_sword'):
    """Boxy slab blade with a separate ground edge strip, square guard, riveted lower plate."""
    c = start(name); m = 'iron'
    plate('blade_edge', 'M -3.5,10 L -3.5,72.6 L -1.2,82 L 2.0,78.6 L 3.3,73.0 L 3.3,10', 'iron.edge', th=.0045, edge=.0010, bev=.008, r=.002)
    plate('blade_core', 'M -2.55,10 L -2.55,71.4 L -.8,77.6 L 2.35,72.0 L 2.35,10', m, th=.0085, edge=.0050, bev=.004, r=.002)
    plate('lower_plate', 'M -4.1,9.6 L -4.1,23.2 L -2.9,24.6 L -.3,24.6 L -.3,27.4 L 2.6,27.4 L 3.9,26.0 L 3.9,9.6', m, th=.0135, edge=.0100, bev=.004, r=.003)
    for x, z in ((-1.9, 21.4), (1.8, 23.6), (0, 13.6)): rivet(x, z, 1.3, 'iron.edge', .95)
    plate('guard', 'M -9.2,6.6 L -9.2,10.4 L -3.2,10.4 L -3.2,11.2 L 3.4,11.2 L 3.4,10.4 L 8.6,10.4 L 8.6,6.2 L 3.4,6.2 L 3.4,6.8 L -3.2,6.8', m, th=.0225, edge=.0165, bev=.005, r=.003)
    decal('rust', 'M -8.4,7.4 L -6.0,7.2 L -6.6,8.4 L -8.5,8.8', 'rust', .0225)
    haft(-9, 7, 1.45, 'timber', n=8); wrap(-8.4, 6.4, 1.45, 'brownleather', 2.5, .32)
    block('pommel', [(-8.2, 2.0, 1.7), (-8.8, 2.9, 2.3), (-12.2, 2.9, 2.3), (-13.0, 2.3, 1.8)][::-1], m, .3)
    rivet(0, -10.5, 2.25, 'iron.edge', .9); return c

def steel_greatsword(name='steel_greatsword'):
    """Long narrow taper, clean centre ridge, straight stepped guard, slim chevrons, enamel stamp."""
    c = start(name); m = 'steel'
    hw = lambda t: .043 * (1 - .42 * t) if t < .90 else .043 * (1 - .42 * .9) * (1 - (t - .9) / .1) ** .82
    P = [(0, 17), (0, 128)]
    fin('blade', P, hw, hw, lambda t: .0125 * (1 - .45 * t) if t < .93 else .0125 * .58 * (1 - (t - .93) / .07 * .85), m, ridge=True, n=26)
    plate('ricasso', 'M -5.0,16.4 L -5.0,29.6 L -3.0,33.2 L 0,40.4 L 3.0,33.2 L 5.0,29.6 L 5.0,16.4', m, th=.0165, edge=.0105, bev=.006, r=.002)
    decal('chevron', 'M -3.6,24.6 L 0,29.4 L 3.6,24.6 L 3.6,26.6 L 0,31.4 L -3.6,26.6', 'enamel', .0163)
    plate('guard', 'M -17.6,14.2 L -16.6,17.6 L -5.6,16.9 L 0,19.2 L 5.6,16.9 L 16.6,17.6 L 17.6,14.2 L 5.6,13.0 L 0,11.6 L -5.6,13.0', m, th=.024, edge=.0135, bev=.009, r=.003)
    decal('stamp', 'M -1.5,15.2 L 0,17.2 L 1.5,15.2 L 0,13.2', 'enamel', .0238)
    haft(-24, 13, 1.65, 'riverash', n=8, straight=(-26, 14)); wrap(-10.8, 12.0, 1.65, 'navyleather', 3.0, .30); wrap(-22.6, -13.2, 1.65, 'navyleather', 3.0, .30)
    block('mid_ring', [(-13.2, 1.9, 1.8), (-12.7, 2.3, 2.1), (-11.3, 2.3, 2.1), (-10.8, 1.9, 1.8)], m, .4)
    block('pommel', [(-22.4, 1.9, 1.8), (-23.2, 2.9, 2.4), (-25.6, 2.5, 2.1), (-27.0, .8, .7)][::-1], m, .4); return c

def timber_bow(name='timber_bow'):
    """Strung bow: straight middle, bend in the outer limbs, bark-dark back, horn tips."""
    c = start(name); w = 'timber'; pts = lambda t: bez([(0, 0), (0, 22), (-1.0, 40), (9.5, 50), (12.0, 64.5)], t)
    for s in (-1, 1):
        rings = []; n = 26
        for i in range(n):
            t = i / (n - 1); p = pts(t); d = (pts(min(1, t + .01)) - pts(max(0, t - .01))).normalized(); q = Vector((-d.y, d.x)); a = 1.60 * (1 - t) ** .8 + .62 + .35 * math.sin(math.pi * min(1, t * 1.3)) ** 2; a = min(a, 1.55) if t < .12 else a; b = (1.45 + 1.35 * math.sin(math.pi * min(1, t * 1.15 + .02)) ** 2 * (t < .87)) * (1 - .62 * t)
            rings.append([((p.x + q.x * u) / 100, v, s * (p.y + q.y * u) / 100) for u, v in [(a * math.cos(k * TAU / 10), b / 100 * math.sin(k * TAU / 10)) for k in range(10)]])
        loft('limb', rings, w, 40)
        T = [(10.6, 61.5 ), (12.2, 64.6), (14.6, 66.6), (17.6, 66.2)]
        fin('horn_tip', [(x, s * z) for x, z in T], lambda t: .0088 * (1 - t) ** .7 + .0008, lambda t: .0088 * (1 - t) ** .7 + .0008, lambda t: .0092 * (1 - t) ** .7 + .001, 'horn', n=9)
        for k in (0, 1): z = 17.5 + k * 21; p = bez([(0, 0), (0, 22), (-1.0, 40), (9.5, 50), (12.0, 64.5)], .27 + k * .27); wrap_at(p, s)
    loft('string', [[((13.0 + .16 * math.cos(a)) / 100, .16 / 100 * math.sin(a), z / 100) for a in [k * TAU / 6 for k in range(6)]] for z in (-65.0, 65.0)], 'string')
    wrap(-7.6, 7.6, 1.62, 'brownleather', 2.3, .26); return c
def wrap_at(p, s):
    z = s * p.y; wrap(z - 1.9, z + 1.9, 2.05 if p.y < 30 else 1.85, 'rawhide', .95, .30, 'cord', x=p.x)

def iron_shield(name='iron_shield'):
    """Square oak planks under riveted iron bands. Shown flat to the viewer (front faces -Y); origin is the hand grip."""
    c = start(name); m = 'iron'; dome = lambda x: .030 * (1 - (x / .27) ** 2)
    W = [(-24.5, -12.4), (-12.1, .1), (.4, 12.3), (12.6, 24.5)]; tops = ((27.4, -30.0), (29.0, -33.4), (28.4, -33.0), (27.0, -29.4))
    for (a, b), (t, l) in zip(W, tops):
        y = -(dome((a + b) / 200) + .004); plate('plank', f'M {a},{l} L {a},{t} L {b},{t} L {b},{l}', 'timber', th=.012, edge=.009, bev=.004, y=y, r=.002)
    def band(nm, z0, z1, x0=-26, x1=26):
        rings = [];
        for i in range(9):
            x = (x0 + (x1 - x0) * i / 8) / 100; y = -dome(max(-.26, min(.26, x))) - .018
            rings.append([(x, y - .006, z0 / 100 + .006), (x, y - .006, z1 / 100 - .006), (x, y, z1 / 100), (x, y + .012, z1 / 100), (x, y + .012, z0 / 100), (x, y, z0 / 100)])
        return loft(nm, rings, m, 24)
    band('band_top', 15.6, 21.6); band('band_low', -21.6, -15.6)
    for x, z0, z1 in ((-25.2, -31.6, 28.8), (25.2, -31.0, 28.4)):
        plate('rim_side', f'M {x-2.2},{z0} L {x-2.2},{z1} L {x+2.2},{z1} L {x+2.2},{z0}', m, th=.022, edge=.017, bev=.006, y=-.014, r=.004)
    # square centre block instead of a round boss, plus one off-centre patch
    loft('centre_block', [[(x, y, z) for x, z in ((-a, -a), (a, -a), (a, a), (-a, a))] for a, y in ((.088, -.030), (.088, -.052), (.066, -.066), (.030, -.070))], m, 24)
    plate('patch', 'M 8.6,-13.0 L 21.4,-11.6 L 22.4,-3.4 L 10.2,-4.4', m, th=.006, edge=.004, bev=.004, y=-.036, r=.003)
    for x, z, y in [(sx * a, z, b) for sx in (-1, 1) for z in (18.6, -18.6) for a, b in ((8.0, 5.0), (19.5, 3.9))] + [(-25.2, z, 3.5) for z in (0, 27, -29.6)] + [(25.2, z, 3.5) for z in (0, 26.6, -29)] + [(-6.6, 6.6, 5.0), (6.6, 6.6, 5.0), (-6.6, -6.6, 5.0), (6.6, -6.6, 5.0), (11.6, -11.2, 4.1), (20.4, -5.2, 4.0)]:
        loft('rivet', [[((x + 1.15 * f * math.cos(a)) / 100, -(y + h) / 100, (z + 1.15 * f * math.sin(a)) / 100) for a in [k * TAU / 8 for k in range(8)]] for f, h in ((1.05, -.4), (1, .2), (.62, .6), (.15, .72))], 'iron.edge', 50)
    for o in c.objects: o.data.transform(__import__('mathutils').Matrix.Translation((0, -.068, 0)))   # origin at the fist, 5 cm of clearance
    for z in (0,): loft('hand_grip', [[(x / 100, (.9 * math.cos(a) * 1.5) / 100 if abs(x) < 6 else (-5.6 + .9 * math.cos(a)) / 100, (z + 1.5 * math.sin(a)) / 100) for a in [k * TAU / 8 for k in range(8)]] for x in (-7.5, -5.5, 5.5, 7.5)], 'brownleather', 40)
    return c

if __name__ == '__main__':
    A = sys.argv[sys.argv.index('--') + 1:]; out, which = A[0], A[1].split(','); ppm = int(A[2]); views = A[3].split(','); reset()
    items = [globals()[w]() for w in which]
    render(items, out, ppm, views, int(A[4]) if len(A) > 4 else 16)
    for i in items: print('ITEM', i.name, tri_count(i))
    if len(A) > 5: save(os.path.abspath(A[5]))
