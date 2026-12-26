"""Everyday gathering and work tools in ordinary materials. One plain version each; only hatchets and pickaxes follow all eleven metals.

Same axes as weapons: origin at the grip, +Z to the working end, edge toward -X.
RuneScape reference (feel only): axes and pickaxes come in every metal, while knives, rods and nets stay single everyday items.
"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ranged import *
def knife():
    haft(-6, 6.4, 1.45, 'timber', n=8); wrap(-4.6, 4.2, 1.45, 'brownleather', 2.2, .22)
    plate('blade_edge', 'M -2.2,6.8 L -2.4,17 C -2.2,20.4 -.6,22.8 1.3,23.4 L 1.3,6.8', 'iron.edge', th=.0034, edge=.0008, bev=.006, r=.001); plate('blade_core', 'M -1.0,6.6 L -1.1,16.6 C -.9,18.6 -.2,20.2 1.25,21.4 L 1.25,6.6', 'iron', th=.0058, edge=.0036, bev=.003, r=.001)
    block('collar', [(5.8, 1.7, 1.5), (6.2, 2.2, 1.8), (8.2, 2.2, 1.8), (8.6, 1.7, 1.4)], 'iron', .3); rivet(.1, 7.2, 1.75, 'iron.edge', .6); block('butt', [(-7.6, 1.6, 1.4), (-7.0, 2.1, 1.8), (-5.6, 1.9, 1.6)], 'iron', .3)
def sickle():
    haft(-8, 10, 1.5, 'timber', n=10); wrap(-5.6, 5.6, 1.5, 'rawhide', 1.5, .24, 'cord'); block('collar', [(8.4, 1.8, 1.6), (8.9, 2.3, 2.0), (12, 2.0, 1.8), (12.6, 1.4, 1.2)], 'iron', .3)
    C = [(0, 11.5), (7.5, 21), (5, 41), (-17, 35)]; w = lambda t: .021 * (1 - t) ** .5 + .003
    fin('blade', C, w, lambda t: w(t) * .7, taper(.62, .5), 'iron', k=.4, n=24); fin('ground_edge', C, lambda t: w(t) + .0055 * (1 - t) ** .4, -.004, .0022, 'iron.edge', k=.6, n=24); rivet(0, 10.4, 1.95, 'iron.edge', .6); block('butt', [(-9.4, 1.5, 1.4), (-8.6, 2.0, 1.9), (-7, 1.8, 1.7)], 'timber', .4)
def rod():
    c = spl([(0, -30), (0, -14), (0, 0), (0, 14), (-.6, 45), (-3.0, 82), (-9.5, 116), (-19, 140)]); f = lambda t: 1.6 * (1 - t) ** .8 + .42; limb('rod', c, f, f, 'stave_riverash', n=60)
    wrap(-7, 7, 1.85, 'brownleather', 2.3, .22)
    for t in (.38, .56, .74, .90): tie(c, t, 1, f(t), 'twine', 1.1, pitch=.7)
    block('butt', [(-31.4, 1.6, 1.6), (-30.4, 2.2, 2.2), (-26.6, 2.1, 2.1), (-26, 1.7, 1.7)], 'horn', .4)
    for t in (.56, .74, .90): p = c(t); loft('eye', [[((p.x - f(t) - .7 + (.75 + .2 * math.cos(b)) * math.cos(a)) / 100, (.2 * math.sin(b)) / 100, (p.y + (.75 + .2 * math.cos(b)) * math.sin(a)) / 100) for b in [k * TAU / 5 for k in range(5)]] for a in [k * TAU / 10 for k in range(10)]], 'iron.edge', 60, closed=True)
    loft('spool', [ring(a / 100, a / 100, z / 100, -2.6 / 100, 14) for z, a in ((13.4, 2.8), (14.2, 2.8), (14.3, 1.7), (18.7, 1.7), (18.8, 2.8), (19.6, 2.8))], 'timber', 40); wrap(14.4, 18.6, 1.75, 'string', .7, .3, 'cord', x=-2.6)
    P = [(-4.4, 19), *[(c(t).x - f(t) - .7, c(t).y) for t in (.56, .74, .90, 1.)], (-21, 122), (-21.4, 96)]; q = poly(P); limb('line', q, .16, .16, 'string', n=43, sides=5)
    loft('float', [ring(a / 100, a / 100, z / 100, -21.4 / 100, 12) for z, a in ((99, .3), (100.4, 1.5), (102.4, 1.9), (104.6, 1.3), (107.6, .3))], 'bogrust', 60); fin('hook', [(-21.4, 97), (-21.4, 90.6), (-17.4, 90.6), (-17.8, 95)], .0024, .0024, .0022, 'iron.edge', n=12)
def net():
    c = spl([(0, -34), (0, -14), (0, 0), (0, 14), (0, 32)]); limb('handle', c, 1.55, 1.5, 'stave_timber', n=20); wrap(-7, 7, 1.5, 'rawhide', 1.5, .24, 'cord')
    Z0 = lambda a: 50 - 17 * math.cos(a) + 1.5 * math.cos(2 * a); H = lambda a: (15.5 * math.sin(a) * (1 - .30 * math.cos(a)), Z0(a)); n = 30   # pear-shaped hoop
    loft('hoop', [[((x * (1 + .06 * math.cos(b)) / 100), 1.05 * math.sin(b) / 100, (50 + (z - 50) * (1 + .06 * math.cos(b))) / 100) for b in [k * TAU / 8 for k in range(8)]] for x, z in [H(k * TAU / n) for k in range(n)]], 'stave_goatwillow', 60, closed=True); wrap(28, 36.4, 1.8, 'twine', 1.1, .3, 'cord')
    # deep bag: strands run from the hoop and gather in a drooping point
    def S(a, u): x, z = H(a); k = 1 - u ** 1.7 * .93; return (x * k / 100, -(1 + 25 * u) / 100, (47 + (z - 47) * k - 22 * u ** 1.6) / 100)
    def strand(P, r=.0022): loft('mesh', [[(p[0] + r * math.cos(b), p[1] + r * math.sin(b) * .7, p[2] + r * math.sin(b)) for b in [q * TAU / 5 for q in range(5)]] for p in P], 'string', 70)
    for q in (-1, 1):
        for k in range(12): strand([S(k * TAU / 12 + q * u * 1.5, u) for u in [j / 9 for j in range(10)]])
def prybar():
    loft('bar', [octa(.0125, .0115, z / 100, 0, .3) for z in (-22, -12, 0, 12, 24, 30)], 'iron', 24); wrap(-6.6, 6.6, 1.2, 'brownleather', 2.3, .30)
    fin('claw', [(0, 28), (.6, 40), (-5, 44), (-10.5, 38.6)], lambda t: .0125 + .001 * t, .0125, lambda t: .0125 + .012 * t if t < .92 else .0245, 'iron', k=.7, n=16); cl = list(kit.CUR.objects)[-1]
    for v in cl.data.vertices:
        if v.co.x < -.086: v.co.x += (-.086 - v.co.x) * .25
    fin('wedge', [(0, -20), (0, -27), (2.2, -33)], lambda t: .0125 * (1 - t * .8), lambda t: .0125 * (1 - t * .8), lambda t: .0115 + .011 * t, 'iron.edge', k=.7, n=8); decal('rust', 'M -1.1,13 L .9,13.4 L 1,18 L -.6,19.4', 'rust', .0117)
def hammer():
    haft(-14, 25, 1.55, 'timber', n=20); wrap(-6.4, 6.4, 1.5, 'brownleather', 2.3, .22)
    slab_x('head', [(-8.6, 1.9, 1.9), (-8, 2.4, 2.4), (-5.6, 2.4, 2.4), (-5, 1.8, 1.8), (-2.6, 2.0, 2.0), (-2.2, 2.7, 2.4), (2.2, 2.7, 2.4), (2.8, 1.9, 1.8), (9.6, .5, 2.3)], 'iron', 22.4, .32); block('wedge', [(25, .9, 1.2), (26, .8, 1.0)], 'iron.edge', .2); block('butt', [(-15.4, 1.7, 1.6), (-14.6, 2.1, 2.0), (-12.6, 1.9, 1.8)], 'timber', .4); rivet(0, 22.4, 2.35, 'iron.edge', .8)
ITEMS = dict(knife=knife, sickle=sickle, rod=rod, net=net, prybar=prybar, hammer=hammer)
if __name__ == '__main__':   # -- out ppm samples [blend]
    A = sys.argv[sys.argv.index('--') + 1:]; reset(); L = []
    for k, f in ITEMS.items(): c = start(f'{k}_gather'); f(); L.append(c); print('TRIS', k, tri_count(c))
    render(L, A[0], int(A[1]), ('side', 'three', 'back34'), int(A[2]))
    if len(A) > 3: save(os.path.abspath(A[3]))
