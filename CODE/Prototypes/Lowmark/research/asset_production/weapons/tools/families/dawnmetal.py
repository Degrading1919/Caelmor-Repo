# Dawnmetal: nested leaves, one open eye where the metal takes the load, dark leather between gold swellings.
from families.common import *
from samples import DAWN as D
IV, GO, DP, BR, LE, WD = D['ivory'], D['gold'], D['deep'], D['bronze'], D['grip'], '#6b4028'
M = 'dawnmetal'


def blade(it, W, z0, eye, turn, th, bend=None, n_tip=3):
    """W: half width keys (last is the tip). eye (z bottom, z top, half width). turn: heights where the middle leaf leaves the edge, pinches, and meets the eye."""
    top = W[-1][0]; w = lambda z: interp(W, z); e0, e1, ew = eye; za, zb = turn; T = lambda z: interp(th, z)
    zs = [z for z, _ in W[:-1]]; right = [(w(z), z, 0) for z in zs]; rim = [(0, z0, T(z0))] + right + [(0, top, 0)] + mir(right)[::-1]
    E = [(0, e0), (ew * .72, e0 + (e1 - e0) * .22), (ew, e0 + (e1 - e0) * .45), (ew * .66, e0 + (e1 - e0) * .74), (0, e1)]; hole = [(x, z, T(z) * 1.02) for x, z in E] + [(-x, z, T(z) * 1.02) for x, z in E[1:-1]][::-1]
    b = .0062; band = [(b + x * 1.02 + (.001 if x else -b), z + (b * 1.5 if x == 0 and z == e1 else -b * 1.2 if x == 0 else 0), T(z)) for x, z in E]
    # the middle leaf: from the edge above, pinched over the eye, round it, out to the root
    P = [(w(za) * .985, za), (w(za) * .80, za * .72 + zb * .28), (w(zb) * .36, za * .30 + zb * .70), (max(.0095, w(zb) * .24), zb), (ew + b + .0045, e0 + (e1 - e0) * .52), (ew + b + .0075, e0 + (e1 - e0) * .22), (w(zs[0]) * .80, zs[0] + .004)]
    hi = [(x, z, T(z) * (.86 if 0 < i < 6 else .30)) for i, (x, z) in enumerate(P)]; lo = shift(hi, .0018, lambda i, p: T(p[1]) * (.46 if 0 < i < 6 else .28))
    ridge = [(0, e1 + b * 1.5, T(e1))] + [(0, z, T(z)) for z in (zb, (za + zb) / 2, za, (za + top) / 2) if z > e1 + .02] + [(0, top, 0)]
    leaf = [(0, e1, 0)] + [(x, z, 0) for x, z in P[3::-1]] + [(w(z) * 1.1, z, 0) for z in zs if z > za] + [(0, top + .01, 0)]; rnd = [(p[0], p[1]) for p in band]; ring = rnd + [(-x, z) for x, z in rnd[1:-1]][::-1]; fl = [(x, z) for x, z, _ in lo] + [(w(zs[0]) * 1.2, zs[0])] + [(w(z) * 1.2, z) for z in zs[1:] if z < za] + [(w(za) * 1.2, za)]
    warp = None
    if bend: C = lambda z: interp(bend, z); warp = lambda x, y, z: ((lambda c, s: (c + x * math.cos(s), y, z - x * math.sin(s)))(C(z), math.atan((C(z + .004) - C(z - .004)) / .008)))
    it.plate('blade', M, GO, rim, lines=[hi, mir(hi), lo, mir(lo), band, mir(band), ridge], holes=[hole], regions=[(ring, IV), (fl, BR), (mir(fl), BR)], smooth=22, warp=warp); return it


def guard(it, z, reach, rise, droop, t, h):
    for sx in (-1, 1):
        P = [(.004, z - h * 1.2), (reach * .20, z + rise * .55), (reach * .50, z + rise), (reach * .80, z + rise * .72), (reach, z + rise - droop)]; H = [h * .75, h, h * .85, h * .55, 0]; Y = [t * .85, t, t * .8, t * .5, 0]
        it.rod('guard_' + 'lxr'[sx + 1], M, GO, [(sx * a, 0, b) for a, b in P], lambda i, _: [(0, 0)] if i == 4 else [(H[i], 0), (H[i] * .1, Y[i]), (-H[i], 0), (H[i] * .1, -Y[i])], smooth=28)
def hilt(it, z0, zp, r=.0190, inlay=True):
    """Grip of one hand; the gold swelling closes the hand's lower side, since a fist would cover it in the middle."""
    it.turned('socket', M, DP, [(z0 - .034, r * 1.02), (z0 - .024, r * 1.16), (z0 - .004, r * 1.12), (z0 + .012, r * .75)], n=8)
    if inlay:
        for sy in (-1, 1): y = r * 1.10; it.part('inlay_' + 'fxb'[sy + 1], 'ivory line', IV, [(0, sy * (y - .002), z0 - .036), (.0058, sy * (y + .0004), z0 - .014), (0, sy * (y + .0045), z0 - .014), (-.0058, sy * (y + .0004), z0 - .014), (0, sy * (y - .002), z0 + .010), (0, 0, z0 - .014)], [(0, 1, 2), (0, 2, 3), (1, 4, 2), (2, 4, 3), (1, 0, 5), (0, 3, 5), (3, 4, 5), (4, 1, 5)], smooth=20)
    it.turned('grip', 'bronze leather', LE, [(zp + .038, r * .93), (zp + .052, r * 1.0), (z0 - .045, r * 1.02), (z0 - .030, r * 1.0)], n=8, cap=(False, False), closed=False, smooth=60)
    it.turned('pommel', M, GO, [(zp + .044, r * .96), (zp + .030, r * 1.34), (zp + .019, r * 1.34), (zp + .008, r * .70), (zp, 0)], n=8, smooth=50)

def dawnmetal_dagger():
    it = Item('dawnmetal_dagger', 'Dawnmetal Dagger'); th = [(.07, .0095), (.16, .0095), (.28, .0062), (.36, .002)]
    blade(it, [(.086, .0350), (.120, .0300), (.18, .0318), (.235, .0280), (.30, .0150), (.36, 0)], .072, (.092, .152, .0095), (.225, .172), th)
    guard(it, .066, .086, .014, .016, .0125, .0105); hilt(it, .062, -.09, .0182); it.empties['tip'] = (0, 0, .36); return it
def dawnmetal_sword():
    it = Item('dawnmetal_sword', 'Dawnmetal Sword'); th = [(.08, .0120), (.25, .0115), (.60, .0075), (.82, .002)]
    blade(it, [(.098, .0455), (.135, .0385), (.24, .0375), (.42, .0385), (.56, .0395), (.66, .0345), (.75, .0205), (.82, 0)], .080, (.104, .208, .0150), (.520, .265), th)
    guard(it, .074, .118, .020, .024, .0150, .0130); hilt(it, .068, -.115); it.empties['tip'] = (0, 0, .82); return it
def dawnmetal_curved_sword():
    it = Item('dawnmetal_curved_sword', 'Dawnmetal Curved Sword'); th = [(.08, .0120), (.25, .0115), (.60, .0075), (.82, .002)]
    # the sheet's curve, turned over so that the long outer edge leads the cut
    blade(it, [(.098, .0400), (.135, .0355), (.24, .0385), (.36, .0425), (.48, .0410), (.60, .0330), (.72, .0195), (.82, 0)], .080, (.104, .200, .0140), (.480, .255), th, bend=[(.05, .006), (.10, 0), (.20, -.026), (.32, -.054), (.44, -.064), (.56, -.050), (.70, -.006), (.82, .054)])
    guard(it, .074, .112, .020, .024, .0150, .0130); hilt(it, .068, -.115); it.empties['tip'] = (.054, 0, .82); return it


# ---- hafted ----
def eye_neck(it, z0, z1, w, r=.0125, foot=.019):
    """Two stems part and close again: the open eye of the sword, carried round a haft."""
    for sx in (-1, 1):
        P = [(.35, 0), (.72, .16), (1, .42), (.80, .70), (.30, 1)]; K = [1.15, .95, .85, .95, 1.2]; it.rod('neck_' + 'lxr'[sx + 1], M, GO, [(sx * w * a, 0, z0 + (z1 - z0) * b) for a, b in P], lambda i, _: [(r * K[i] * x, r * K[i] * 1.15 * y) for x, y in circle(6, 1, turn=0)], smooth=50)
def haft(it, zb, zt, r, swell, collars=(), butt=None, n=8):
    """Leather from butt to collar, broken by one long gold swelling."""
    a, b = swell; it.turned('haft_low', 'bronze leather', LE, [(zb, r * .96), (a + .008, r)], n=n, cap=(False, False), closed=False, smooth=60); it.turned('haft_high', 'bronze leather', LE, [(b - .008, r), (zt, r * .96)], n=n, cap=(False, False), closed=False, smooth=60)
    m = (a + b) / 2; it.turned('swelling', M, GO, [(a - .004, r * 1.10), (a + .006, r * 1.12), (m - (b - a) * .10, r * 1.42), (m + (b - a) * .10, r * 1.42), (b - .006, r * 1.12), (b + .004, r * 1.10)], n=n, smooth=70)
    if collars: (z0, k0, h0), (z1, k1, h1) = collars; it.turned('collar', M, DP, [(z0 - h0, r * k0 * .86), (z0, r * k0), (z0 + h0, r * 1.15), (z1 - h1, r * 1.12), (z1 + h1 * .2, r * k1), (z1 + h1, r * k1 * .84)], n=n, smooth=30)

def lobes(n, rows, dent):
    """Fluted round body: rows of (z, radius, depth of the flutes)."""
    R = []
    for z, r, d in rows: R.append([(0, 0, z)] if r < 1e-4 else [(r * (1 - d * dent * (j % 2)) * math.cos(a), r * (1 - d * dent * (j % 2)) * math.sin(a), z) for j, a in enumerate([j / (2 * n) * TAU - math.pi / 2 for j in range(2 * n)])])
    return R
def petals(n, rows, dent):
    """Soft round lobes with a sharp groove between them: three points for each lobe."""
    return [[(0, 0, z)] if r < 1e-4 else [(r * (1 - d * dent if j % 3 == 0 else 1) * math.cos(a), r * (1 - d * dent if j % 3 == 0 else 1) * math.sin(a), z) for j, a in enumerate([((j // 3) + (0, .30, .70)[j % 3]) / n * TAU for j in range(3 * n)])] for z, r, d in rows]
def dawnmetal_mace():
    it = Item('dawnmetal_mace', 'Dawnmetal Mace'); haft(it, -.165, .425, .0185, (.085, .195), [(.427, 1.5, .012), (.462, 1.45, .010)])
    it.turned('butt', M, GO, [(-.166, .0215), (-.160, .0250), (-.148, .0200)], n=8, smooth=40); it.loft('drop', M, GO, lobes(4, [(-.205, 0, 0), (-.190, .013, .3), (-.176, .0235, 1), (-.163, .017, .2)], .2), smooth=35)
    eye_neck(it, .455, .545, .0255); it.loft('head', M, GO, petals(7, [(.515, .021, 0), (.533, .036, .5), (.556, .072, 1), (.590, .097, 1), (.625, .094, 1), (.658, .066, 1), (.682, .026, .5), (.702, 0, 0)], .30), smooth=52)
    it.empties['tip'] = (0, 0, .69); return it
def two_hand(it, zt): haft(it, -.235, zt, .0190, (.052, .128), [(zt + .004, 1.45, .010), (zt + .034, 1.55, .013)]); it.empties['grip_L'] = (0, 0, .18)
def dawnmetal_warhammer():
    it = Item('dawnmetal_warhammer', 'Dawnmetal Warhammer'); two_hand(it, .475)
    it.turned('butt', M, GO, [(-.27, .024), (-.262, .034), (-.250, .036), (-.222, .0225), (-.205, .0205)], n=8, smooth=30); eye_neck(it, .505, .600, .0270, .0135)
    it.loft('saddle', M, DP, [[(x * a, y * b, z) for x, y in circle(8, 1)] for z, a, b in ((.580, .018, .020), (.605, .036, .030), (.640, .080, .042), (.690, .090, .040))], smooth=50)
    # one grown shape: a broad flat face, the body drawn in over the neck by three raised folds, then swelling again into the rounded rear
    N = 14; S = [(-.205, .078, 0, 0), (-.200, .087, 0, 0), (-.178, .085, .15, 0), (-.110, .070, 1, .003), (-.030, .054, 1.7, .006), (.045, .042, 1.6, .010), (.092, .0395, .7, .012), (.128, .0470, .1, .012), (.156, .0440, 0, .012), (.174, .0270, 0, .012), (.182, 0, 0, .012)]; R = []
    for x, r, d, dz in S: R.append([(x, 0, .672 + dz)] if r < 1e-4 else [(x, r * (1 - .13 * d * (j % 2)) * math.sin(a + x * 2.2), .672 + dz + r * (1 - .13 * d * (j % 2)) * math.cos(a + x * 2.2)) for j, a in enumerate([j / N * TAU for j in range(N)])])
    it.loft('head', M, GO, R, smooth=36, fcol=[DP if 1 < i < 6 and (j // 2) % 2 else GO for i in range(len(R) - 1) for j in range(N)] + [IV])
    it.empties['tip'] = (0, 0, .75); return it
def dawnmetal_battleaxe():
    it = Item('dawnmetal_battleaxe', 'Dawnmetal Battleaxe'); two_hand(it, .455); q = Px(850, 480, .487, .00172)
    it.loft('butt', M, GO, lobes(4, [(-.285, 0, 0), (-.245, .020, 1), (-.222, .0275, 1), (-.198, .0195, .2)], .16), smooth=35); eye_neck(it, .485, .590, .0260, .0130)
    rim = q.pts('828,235:0 811,252:3 804,274:5 808,296:7 822,311:10 842,322:13 872,331:16 896,330:16 898,370:16 885,378:15 872,390:14 864,408:13 850,418:14 836,408:13 827,393:12 812,381:10 795,378:8 778,384:6 764,398:5 753,418:4 750,440:3 760,486:0 737,462 720,428 710,386 711,345 722,307 744,277 776,253')
    fold = q.pts('818,248:4 780,275:9 752,312:10 740,352:10 742,395:8 750,436:4'); belly = q.pts('752,312:10 790,322:13 835,345:19 880,352:20'); low = q.pts('740,352:10 772,350:11 812,360:14 850,392:18')
    it.plate('head', M, GO, rim, lines=[fold, belly, low], regions=[(q.pts('808,262 780,280 752,312 790,322 835,345 872,340 842,322 822,311 808,296'), DP), (q.pts('740,352 772,350 812,360 850,392 836,408 827,393 812,381 795,378 778,384 764,398 753,418 745,410'), BR)], smooth=26)
    it.ring_x('rear', M, GO, [(-.030, .030, .012, .702), (.012, .044, .0215, .703), (.055, .036, .0250, .707), (.090, .036, .0300, .710), (.120, .0445, .0400, .711), (.145, .0445, .0400, .711), (.164, .028, .0265, .711), (.172, 0, 0, .711)], n=10, smooth=60)
    it.empties['tip'] = (0, 0, .91); return it
def long_haft(it, zb, zt): haft(it, zb, zt, .0185, (.095, .245), [(zt + .004, 1.45, .012), (zt + .046, 1.5, .013)]); it.empties['grip_L'] = (0, 0, .35)
def dawnmetal_spear():
    it = Item('dawnmetal_spear', 'Dawnmetal Spear'); long_haft(it, -.84, .660); q = Px(1143, 320, .706, .00174)
    it.loft('butt', M, GO, lobes(4, [(-.915, 0, 0), (-.900, .013, 0), (-.885, .026, 1), (-.862, .030, 1), (-.840, .021, .3)], .18), smooth=35); eye_neck(it, .690, .815, .0240)
    r = q.pts('1155,262:9 1164,238:7 1184,209:3 1184,170:0 1176,136 1165,98 1154,66'); rim = [(0, q(0, 268)[1], .011)] + r + [(0, q(0, 40)[1], 0)] + mir(r)[::-1]
    leaf = q.pts('1181,206:4 1170,190:9 1156,218:12 1143,245:13'); up = q.pts('1170,190:9 1172,150:7 1164,110:4'); ridge = q.pts('1143,245:13 1143,200:15 1143,130:11 1143,80:6 1143,40:0')
    it.plate('head', M, GO, rim, lines=[leaf, mir(leaf), up, mir(up), ridge], regions=[(q.pts('1190,215 1190,140 1166,98 1164,110 1172,150 1170,190'), DP), (mir(q.pts('1190,215 1190,140 1166,98 1164,110 1172,150 1170,190')), DP), (q.pts('1181,206 1170,190 1156,218 1143,245 1143,270 1156,264 1164,238'), BR), (mir(q.pts('1181,206 1170,190 1156,218 1143,245 1143,270 1156,264 1164,238')), BR)], smooth=24)
    it.empties['tip'] = (0, 0, q(0, 40)[1]); return it
def dawnmetal_polearm():
    it = Item('dawnmetal_polearm', 'Dawnmetal Polearm'); long_haft(it, -.82, .640); q = Px(1475, 320, .686, .00174)
    it.loft('butt', M, GO, [[(-.0, 0, -.885)]] + [[(x, y, z) for x, y in circle(4, r, turn=0)] for z, r in ((-.878, .013), (-.862, .0165), (-.815, .044), (-.826, .026), (-.800, .0195))], smooth=20); eye_neck(it, .670, .795, .0240)
    rim = q.pts('1480,16:0 1490,75 1502,150 1515,217:0 1502,238:7 1490,262:12 1475,268:12 1461,262:12 1453,250:11 1440,239:9 1425,232:8 1405,231:7 1386,236:6 1369,246:5 1354,262:4 1342,285:3 1334,322:0 1326,300 1325,268 1332,236 1348,206 1374,179 1400,163 1427,155:0 1410,176:4 1409,190:6 1420,199:8 1434,197:9 1448,185:8 1456,155:3 1464,90:0 1472,40')
    spine = q.pts('1481,60:6 1481,120:11 1481,190:14 1479,235:15'); hook = q.pts('1412,166:3 1380,190:8 1356,218:8 1340,255:6 1334,295:3'); arch = q.pts('1380,190:8 1405,212:11 1440,214:13 1479,235:15')
    it.plate('head', M, GO, rim, lines=[spine, hook, arch], regions=[(q.pts('1380,190 1405,212 1440,214 1479,235 1475,275 1461,264 1453,250 1440,239 1425,232 1405,231 1386,236 1369,246 1356,262 1356,218'), BR), (q.pts('1481,60 1481,120 1481,190 1479,235 1502,238 1520,217 1502,140'), DP)], smooth=24)
    it.empties['tip'] = (0, 0, q(0, 16)[1]); return it


# ---- tools and crossbow ----
def eye_block(it, z, h, w, d, dark='#33211a'):
    """Closed eye on a tool head: a pale rim round a dark almond, front and back. An opening here would weaken a working head."""
    for sy in (-1, 1):
        P = [(0, -h), (w * .72, -h * .5), (w, 0), (w * .72, h * .5), (0, h), (-w * .72, h * .5), (-w, 0), (-w * .72, -h * .5)]; v = [(x, sy * (d - .004), z + a) for x, a in P] + [(x * .80, sy * (d + .0045), z + a * .86) for x, a in P] + [(x * .52, sy * (d + .0010), z + a * .64) for x, a in P]; f = [(i + 8 * j, (i + 1) % 8 + 8 * j, (i + 1) % 8 + 8 * j + 8, i + 8 * j + 8) for j in (0, 1) for i in range(8)] + [tuple(range(16, 24))]
        f.append(tuple(range(8))[::-1]); it.part('eye_' + 'fxb'[sy + 1], 'gold rim round dark', GO, v, f, fcol=[GO] * 16 + [dark, dark], smooth=25)
def wood_haft(it, secs): it.loft('haft', 'red brown wood', WD, [[(ox + a * x, b * y, z) for x, y in circle(8, 1)] for z, a, b, ox in secs], smooth=60)
def dawnmetal_hatchet():
    it = Item('dawnmetal_hatchet', 'Dawnmetal Hatchet'); q = Px(1055, 340, .385, .00098); wood_haft(it, [(-.115, .0200, .0175, 0), (-.06, .0215, .0190, 0), (.02, .0205, .0185, 0), (.12, .0175, .0165, 0), (.24, .0172, .0160, 0), (.37, .0190, .0170, 0)])
    it.turned('butt', M, GO, [(-.152, 0), (-.147, .010), (-.128, .0215), (-.112, .0235), (-.098, .0225)], n=8, oval=.9, smooth=50); it.turned('collar', M, DP, [(.355, .0205), (.360, .0245), (.374, .0245), (.380, .0215)], n=8, oval=.92, smooth=30)
    rim = q.pts('898,207:0 936,225:4 972,233:7 1015,236:12 1040,230:19 1060,228:20 1078,238:19 1090,262:18 1089,284:18 1079,316:19 1078,345:19 1033,345:19 1031,322:18 1016,305:14 996,303:11 966,313:8 934,333:4 897,369:0 885,338 878,300 879,262 887,231'); rim = [(x * 1.28 if x < 0 else x, .455 + (z - .455) * 1.22 if x < -.02 else z, h) for x, z, h in rim]
    L = lambda t: [(x * 1.28 if x < 0 else x, .455 + (z - .455) * 1.22 if x < -.02 else z, h) for x, z, h in q.pts(t)]
    it.plate('head', M, GO, rim, lines=[L('932,228:5 914,262:8 908,300:8 928,330:5'), L('914,262:8 970,258:12 1020,262:20 1055,262:22'), L('908,300:8 965,288:12 1020,290:19 1055,300:21')], regions=[(L('914,262 970,258 1020,262 1020,290 965,288 908,300'), DP), (L('936,222 1016,234 1020,262 970,258 914,262'), DP), (L('908,300 965,288 1020,290 1016,307 966,314 934,336'), BR)], smooth=30); eye_block(it, .457, .043, .0145, .0228)
    it.empties['tip'] = (0, 0, .51); return it
def dawnmetal_pickaxe():
    it = Item('dawnmetal_pickaxe', 'Dawnmetal Pickaxe'); wood_haft(it, [(-.190, .0195, .0180, 0), (-.10, .0200, .0185, 0), (.05, .0198, .0185, 0), (.25, .0185, .0175, 0), (.45, .0195, .0180, 0)]); q = Px(1370, 185, .455, .00112)
    it.turned('butt', M, GO, [(-.232, 0), (-.227, .011), (-.206, .0225), (-.190, .0250), (-.174, .0240)], n=8, smooth=50); it.turned('collar', M, DP, [(.428, .0215), (.433, .0265), (.450, .0265), (.457, .0235)], n=8, smooth=30)
    r = q.pts('1398,170:24 1401,150:24 1408,133:21 1424,121:16 1455,114:12 1500,117:9 1550,126:5 1618,146:0 1575,117:4 1530,97:8 1480,83:12 1411,73:19 1394,58:23'); c = 1370; rim = [(0, q(0, 185)[1], .026)] + r + [(0, q(0, 51)[1], .024)] + mir(r)[::-1]; ridge = q.pts('1390,105:30 1430,96:21 1490,99:15 1550,115:8')
    it.plate('head', M, GO, rim, lines=[ridge, mir(ridge), q.pts('1390,105:30 1370,105:31 1350,105:30')], regions=[(q.pts('1398,170 1390,105 1430,96 1490,99 1550,115 1560,130 1500,119 1455,116 1424,123 1410,135'), DP), (mir(q.pts('1398,170 1390,105 1430,96 1490,99 1550,115 1560,130 1500,119 1455,116 1424,123 1410,135')), DP)], smooth=26); eye_block(it, q(0, 107)[1], .046, .0155, .0318)
    it.empties['tip'] = (0, 0, q(0, 51)[1]); return it
def dawnmetal_crossbow():
    it = Item('dawnmetal_crossbow', 'Dawnmetal Crossbow'); ZL = .076
    # stock: slim under the bow, a hump at the lock, then the drop to the butt
    S = [(-.500, .017, .066, .030), (-.40, .0185, .066, .026), (-.24, .0205, .065, .026), (-.115, .0220, .064, .030), (-.060, .0225, .062, .034), (-.005, .0205, .052, .026), (.050, .0205, .046, .028), (.088, .0215, .042, .036)]
    it.loft('stock', 'red brown wood', WD, [[(x, y * w, z + v * h) for y, v in ((-.62, -1), (.62, -1), (1, -.45), (1, .55), (.55, 1), (-.55, 1), (-1, .55), (-1, -.45))] for x, w, z, h in S], smooth=32)
    it.loft('butt_plate', M, GO, [[(x, y * w, .042 + v * h) for y, v in ((-.62, -1), (.62, -1), (1, -.45), (1, .55), (.55, 1), (-.55, 1), (-1, .55), (-1, -.45))] for x, w, h in ((.078, .0232, .0385), (.096, .0232, .0385), (.100, .018, .033))], smooth=30)
    it.loft('hand_grip', 'red brown wood', WD, [[(ox + .0195 * k * x, .0165 * k * y, z) for x, y in circle(8, 1)] for z, k, ox in ((-.086, .92, .012), (-.078, 1.06, .010), (-.045, 1.0, .003), (0, 1.0, 0), (.030, 1.0, -.002))], smooth=60)
    it.rod('trigger', M, GO, [(-.060, 0, .034), (-.052, 0, .006), (-.040, 0, -.018), (-.046, 0, -.046)], lambda i, t: [(a * (.0065 - .003 * t), b * .0055) for a, b in ((1, 0), (0, 1), (-1, 0), (0, -1))], smooth=60)
    it.plate('lock', M, GO, [(-.154, .088, .0105), (-.112, .088, .0105), (-.108, .108, .006), (-.120, .114, .005), (-.131, .101, .0095), (-.146, .112, .005), (-.158, .104, .006)], smooth=20)
    # bow: two swept horns from one open collar
    X = -.520
    for sy in (-1, 1):
        P = [(X - .012, .012, ZL), (X - .010, .075, ZL + .002), (X + .004, .165, ZL + .003), (X + .032, .250, ZL + .002), (X + .078, .330, ZL)]; A = [.031, .027, .021, .0145, .0075]; B = [.0190, .0165, .0130, .0095, .0060]
        it.rod('limb_' + 'lxr'[sy + 1], M, GO, [(x, sy * y, z) for x, y, z in P], lambda i, t: [(A[i], 0), (A[i] * .25, B[i]), (-A[i] * .8, B[i] * .45), (-A[i] * .8, -B[i] * .45), (A[i] * .25, -B[i])], up=(0, 0, 1), smooth=30); ball(it, 'tip_' + 'lxr'[sy + 1], M, GO, (X + .079, sy * .331, ZL), .0115, n=6, rows=3)
    R = lambda k, z: [(X - .008 + a * k, b * k, z) for a, b in ((-.062, 0), (-.022, .026), (.030, .026), (.070, 0), (.030, -.026), (-.022, -.026))]; it.loft('collar', M, GO, [R(.92, ZL - .026), R(1, ZL - .018), R(1, ZL + .018), R(.92, ZL + .026)], smooth=25)
    E = [(-.036, 0), (-.012, .0125), (.020, .0125), (.044, 0), (.020, -.0125), (-.012, -.0125)]; it.loft('eye_line', 'ivory line', IV, [[(X - .008 + a * k, b * k * 1.06, ZL + z) for a, b in E] for k, z in ((1.38, .024), (1.24, .0268), (1.0, .0264))], cap=(True, False), closed=False, smooth=20)
    it.part('eye', 'dark almond', '#33211a', [(X - .008 + a, b, ZL + .0268) for a, b in ((-.036, 0), (-.012, .0125), (.020, .0125), (.044, 0), (.020, -.0125), (-.012, -.0125))], [(0, 5, 4, 3, 2, 1)], closed=False)
    F = [(X - .040, .028), (X - .128, .040), (X - .138, .030)]; P = [(x, -y, ZL) for x, y in F] + [(x, y, ZL) for x, y in F[::-1]]; it.rod('stirrup', M, DP, P, lambda i, t: [(a * .0075, b * .0075) for a, b in circle(4, 1)], up=(0, 0, 1), smooth=35)
    string(it, X + .079, .331, ZL); it.empties.update(grip_L=(-.27, 0, .055), tip=(X - .14, 0, ZL)); return it
ITEMS = [dawnmetal_dagger, dawnmetal_sword, dawnmetal_curved_sword, dawnmetal_mace, dawnmetal_warhammer, dawnmetal_battleaxe, dawnmetal_spear, dawnmetal_polearm, dawnmetal_crossbow, dawnmetal_hatchet, dawnmetal_pickaxe]
