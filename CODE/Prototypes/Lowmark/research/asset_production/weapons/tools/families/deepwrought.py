# Deepwrought: heavy cut stone-metal, a dark tenon let into every pale head, one brass key that locks it.
from families.common import *
from samples import DEEP as D
PA, ST, DK, BR, HI, WD = D['pale'], D['stone'], D['dark'], D['brass'], D['hide'], '#3d3230'
M = 'deepwrought pale'
def key(it, x, z, w0, w1, h, y, t=.012, lozenge=False):
    """Brass key on both faces: a wedge that narrows downward, or the swords' upright lozenge."""
    for sy in (-1, 1):
        P = [(0, -h), (w0, 0), (0, h), (-w0, 0)] if lozenge else [(-w1, -h), (w1, -h), (w0, h), (-w0, h)]; Q = [(a * .55, b * .72) for a, b in P]
        it.part('key_' + 'fxb'[sy + 1], 'old brass', BR, [(x + a, sy * (y - .006), z + b) for a, b in P] + [(x + a, sy * (y + t), z + b) for a, b in Q], [(i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4) for i in range(4)] + [(4, 5, 6, 7), (3, 2, 1, 0)], smooth=10)
def oct_(it, name, mat, col, secs, oval=1., **k): return it.turned(name, mat, col, secs, n=8, oval=oval, **{'smooth': 14, **k})
def hilt(it, zg, zp, r=.0195):
    oct_(it, 'collar', 'deepwrought dark', DK, [(zg - .030, r * 1.05), (zg - .024, r * 1.32), (zg - .010, r * 1.32), (zg + .002, r * 1.0)]); tube(it, 'grip', 'gray hide', HI, [(zp + .044, r * .97), (zp + .058, r * 1.03), (zg - .036, r * 1.05), (zg - .026, r * 1.0)]); oct_(it, 'neck', 'deepwrought dark', DK, [(zp + .034, r * .95), (zp + .046, r * .95)])
    oct_(it, 'pommel', M, PA, [(zp, r * .95), (zp + .009, r * 1.38), (zp + .028, r * 1.38), (zp + .037, r * 1.02)])
def guard(it, z, w, drop, h, y):
    G = [(-w, -drop), (-w * .95, -drop * .85), (-w * .5, -drop * .24), (0, 0), (w * .5, -drop * .24), (w * .95, -drop * .85), (w, -drop)]; R = []
    for i, (x, dz) in enumerate(G):
        k = .72 if i in (0, 6) else 1; a, b, c = h * k, y * k * (1.12 if i == 3 else 1), .0058; t = -x / w * .5; R.append([(x + q * math.sin(t), p, z + dz + q * math.cos(t)) for p, q in [(-b + c, -a), (b - c, -a), (b, -a + c), (b, a - c), (b - c, a), (-b + c, a), (-b, a - c), (-b, -a + c)]])
    it.loft('guard', M, PA, R, smooth=12)

def deepwrought_dagger():
    it = Item('deepwrought_dagger', 'Deepwrought Dagger'); q = Px(285, 655, .070, .00126, .00120); s = sym(ax(q.pts('285,655 306,655 306,636 294,606 291,575 285,545')))
    it.plate('blade', M, PA, sym(ax(q.pts('285,655:12 330,655:3:0 325,618:0 317,540:0 307,472:0 285,426:0'))), lines=[*sunk(s, .0105, .0040), ax(q.pts('285,543:10 285,480:8 285,426:0')), *both(q.pts('307,472:0 298,500:7 291,570:9'))], inset=(.0072, .0072), regions=[(s, DK)], smooth=12)
    guard(it, .068, .080, .010, .0105, .0165); key(it, 0, .073, .0092, 0, .021, .0165, .007, True); hilt(it, .064, -.09, .0185); it.empties['tip'] = (0, 0, .36); return it
def deepwrought_sword():
    it = Item('deepwrought_sword', 'Deepwrought Sword'); q = Px(610, 640, .080, .00170, .00136); s = sym(ax(q.pts('610,638 640,636 632,606 623,582 621,452 610,420')))
    it.plate('blade', M, PA, sym(ax(q.pts('610,642:14 656,642:3:0 650,612:0 645,440:0 641,274:0 610,204:0'))), lines=[*sunk(s, .0125, .0045), ax(q.pts('610,416:11 610,300:9 610,204:0')), *both(q.pts('641,274:0 628,300:7 626,440:9'))], inset=(.0110, .0090), regions=[(s, DK)], smooth=12)
    guard(it, .076, .115, .016, .0135, .0190); key(it, 0, .083, .0125, 0, .030, .0190, .009, True); hilt(it, .070, -.115); it.empties['tip'] = (0, 0, .82); return it
def deepwrought_curved_sword():
    it = Item('deepwrought_curved_sword', 'Deepwrought Curved Sword'); q = Px(926, 640, .080, .00142, .00132); f = q.pts('897,636 958,636 944,598 937,540 936,470 943,398 922,440 908,500 906,570')
    rim = q.pts('880,642:3:0 972,642:3:0 958,590:0 949,520:0 951,430:0 960,340:0 981,250:0 1010,178:0 1046,118:0 1000,146:0 962,180:0 925,228:0 887,315:0 879,370:0 875,460:0 880,560:0')      # the inner side leads, as the sheet draws it; edge -X
    it.plate('blade', M, PA, rim, lines=[*sunk(f, .0125, .0045), q.pts('940,388:10 912,320:8 887,315:0'), q.pts('912,320:9 940,260:9 985,190:6 1046,118:0'), q.pts('912,320:9 894,440:10 896,560:11')], inset=(.0100, .0085), regions=[(f, DK)], smooth=12)
    guard(it, .076, .105, .016, .0135, .0190); key(it, 0, .083, .0125, 0, .030, .0190, .009, True); hilt(it, .070, -.115); it.empties['tip'] = (q(1046, 118)[0], 0, q(1046, 118)[1]); return it


# ---- hafted: dark shaft, hide wrap, a faceted foot heavy enough to stand on ----
def haft(it, zb, wrap, zt, r, foot, neck=None):
    a, b = wrap; oct_(it, 'foot', M, PA, [(zb + z * foot[2], r * k) for z, k in foot[0]] + [((neck or a - .010), r * 1.02)])
    if neck: tube(it, 'shaft_low', 'dark wood', WD, [(neck - .012, r * .93), (a, r * .93)])      # long shafts: wood shows again between the foot and the wrap
    oct_(it, 'ring', M, PA, [(a - .012, r * 1.05), (a - .008, r * 1.28), (a + .006, r * 1.28), (a + .010, r * 1.05)])
    tube(it, 'wrap', 'gray hide', HI, [(a, r * 1.0), (a + .012, r * 1.07), (b - .010, r * 1.07), (b, r * .98)]); tube(it, 'shaft', 'dark wood', WD, [(b - .012, r * .93), (zt, r * .93)])
BLOCK = [(0, .80), (.008, 2.25), (.040, 2.40), (.050, 2.40), (.075, 1.60), (.095, 1.02)], 0, 1
CONE = [(0, 1.0), (.040, 2.35), (.062, 2.35), (.082, 1.60), (.100, 1.02)], 0, 1
POINT = [(-.030, 0), (.034, 2.0), (.046, 1.95), (.085, 1.02)], 0, 1
def socket(it, z0, z1, r, k): oct_(it, 'socket', M, PA, [(z0, r * 1.02), (z0 + .004, r * 1.30), (z0 + .016, r * 1.30), (z0 + .024, r * 1.12), (z1 - .030, r * 1.25), (z1 - .008, r * k), (z1, r * k * .9)])
def cap(it, z, w, d, x=0): it.loft('cap', M, PA, [[(x + a * w * k, b * d * k, z + h) for a, b in ((-1, -.6), (-.6, -1), (.6, -1), (1, -.6), (1, .6), (.6, 1), (-.6, 1), (-1, .6))] for k, h in ((.82, -.004), (1, .012), (1, .024), (.62, .040))], smooth=14)
def deepwrought_mace():
    it = Item('deepwrought_mace', 'Deepwrought Mace'); r = .0190; haft(it, -.20, (-.095, .175), .400, r, CONE); socket(it, .375, .450, r, 1.75); q = Px(208, 495, .435, .00145)
    it.loft('core', 'deepwrought dark', DK, [[(x * a, y * a, z) for x, y in circle(8, 1)] for z, a in ((.440, .024), (.555, .066), (.615, .044))], smooth=14)
    for i in range(8):      # eight stone staves stand on the dark core
        a = (i + .5) / 8 * TAU; W = turnz(a); S = [(.020, .444, .0105, .012), (.082, .528, .0275, .018), (.091, .562, .0300, .018), (.052, .617, .0180, .015)]; it.loft(f'stave_{i}', M, PA, [[W(x - t * .9, -w * .8, z), W(x, -w, z), W(x + t * .25, 0, z + .002), W(x, w, z), W(x - t * .9, w * .8, z)] for x, z, w, t in S], smooth=12)
    cap(it, .612, .036, .036); it.empties['tip'] = (0, 0, .652)
    for i in (0, 4): a = i / 8 * TAU - math.pi / 2; W = turnz(a); it.part(f'key_{i}', 'old brass', BR, [W(x, y, z) for x, y, z in ((.064, -.005, .520), (.064, .005, .520), (.066, .011, .585), (.066, -.011, .585), (.090, -.003, .530), (.090, .003, .530), (.086, .006, .578), (.086, -.006, .578))], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)], smooth=10)
    return it
def two(it, zt, foot): haft(it, -.285, (-.180, .300), zt, .0195, foot); it.empties['grip_L'] = (0, 0, .18)
def deepwrought_warhammer():
    it = Item('deepwrought_warhammer', 'Deepwrought Warhammer'); two(it, .520, BLOCK); socket(it, .495, .588, .0195, 1.75); Z = .655
    O = lambda x, y, h, c: [(x, a, Z + b) for a, b in ((-y + c, -h), (y - c, -h), (y, -h + c), (y, h - c), (y - c, h), (-y + c, h), (-y, h - c), (-y, -h + c))]
    it.loft('face', M, PA, [O(-.232, .058, .076, .020), O(-.212, .078, .098, .028), O(-.106, .078, .098, .028), O(-.096, .066, .084, .024)], smooth=12); it.loft('rear', M, PA, [O(.076, .060, .078, .022), O(.086, .072, .092, .026), O(.158, .072, .092, .026), O(.176, .054, .072, .018)], smooth=12)
    it.loft('tenon', 'deepwrought dark', DK, [O(-.100, .046, .046, .008), O(.080, .046, .046, .008)], smooth=12)      # the dark core runs through, held between two pale rails
    for n, z0, z1 in (('low', -.066, -.030), ('high', .030, .066)): it.loft('rail_' + n, M, PA, [[(x, a, Z + b) for a, b in ((-.058, z0 + .006), (-.050, z0), (.050, z0), (.058, z0 + .006), (.058, z1 - .006), (.050, z1), (-.050, z1), (-.058, z1 - .006))] for x in (-.100, .080)], smooth=12)
    cap(it, Z + .064, .050, .044, -.008); key(it, -.008, Z + .006, .0200, .0085, .050, .0540, .016); it.empties['tip'] = (0, 0, Z + .104); return it
def deepwrought_battleaxe():
    it = Item('deepwrought_battleaxe', 'Deepwrought Battleaxe'); two(it, .500, CONE); socket(it, .480, .575, .0195, 1.65); q = Px(873, 412, .562, .00180)
    f = q.pts('798,361 922,361 922,392 798,392'); rim = q.pts('750,284:0 768,302:6 800,326:10 835,340:16 880,342:20 926,342:20 926,412:20 880,414:20 846,416:16 816,430:11 790,452:8 776,480:5 772,537:0 748,508:0 727,470:0 715,430:0 712,395:0 716,350:0 730,312:0')
    it.plate('head', M, PA, rim, lines=[*sunk(f, .0215, .0080), q.pts('768,302:6 745,350:10 741,400:10 750,445:9 776,480:5'), q.pts('798,361:20 745,350:10'), q.pts('798,392:20 741,400:10')], regions=[(f, DK), (q.pts('700,280 750,280 768,302 745,350 741,400 750,445 776,480 772,545 700,540'), '#b3a5b4')], smooth=12)
    B = lambda x, h, y: [(x, a, q(0, 377)[1] + b) for a, b in ((-y + .006, -h), (y - .006, -h), (y, -h + .008), (y, h - .008), (y - .006, h), (-y + .006, h), (-y, h - .008), (-y, -h + .008))]
    it.loft('rear', M, PA, [B(.088, .072, .028), B(.094, .080, .034), B(.146, .080, .034), B(.158, .062, .024)], smooth=12); cap(it, q(0, 342)[1] - .004, .044, .032); key(it, 0, q(0, 372)[1], .0170, .0065, .040, .0170, .017); it.empties['tip'] = (0, 0, q(0, 284)[1]); return it
def long(it, zt): haft(it, -.86, (-.13, .47), zt, .0190, POINT, neck=-.640); it.empties['grip_L'] = (0, 0, .35)
def deepwrought_spear():
    it = Item('deepwrought_spear', 'Deepwrought Spear'); long(it, .730); socket(it, .705, .795, .0190, 1.60); q = Px(1122, 286, .782, .00172); s = sym(ax(q.pts('1122,284 1139,284 1141,248 1131,205 1122,165')))
    it.plate('head', M, PA, sym(ax(q.pts('1122,288:16 1146,288:13:0 1149,268:9:4 1165,241:0 1150,155:0 1135,83:0 1122,32:0'))), lines=[*sunk(s, .0170, .0060), ax(q.pts('1122,162:15 1122,100:9 1122,32:0'))], inset=(.0085, .0095), regions=[(s, DK)], smooth=12)
    key(it, 0, q(0, 263)[1], .0140, .0070, .034, .0110, .011); it.empties['tip'] = (0, 0, q(0, 32)[1]); return it
def deepwrought_polearm():
    it = Item('deepwrought_polearm', 'Deepwrought Polearm'); long(it, .660); socket(it, .620, .745, .0190, 1.85); q = Px(1444, 326, .735, .00156); s = q.pts('1428,322 1462,322 1458,290 1460,222 1444,200 1430,222 1432,285')
    rim = q.pts('1444,10:0 1452,50:0 1461,110:0 1472,205:2 1482,270:3 1498,296:0 1480,310:9 1472,326:13 1416,326:13 1412,312:9 1394,309:0 1392,293:4 1381,284:5 1361,280:5 1342,287:4 1322,304:3 1299,342:0 1302,285:0 1318,248:0 1342,222:0 1379,208:0 1375,226:4 1384,240:6 1398,246:7 1413,243:8 1416,222:4 1413,214:0 1427,100:0')
    it.plate('head', M, PA, rim, lines=[*sunk(s, .0165, .0060), q.pts('1444,196:14 1444,110:9 1444,10:0'), q.pts('1372,216:3 1340,242:7 1318,270:6 1299,342:0'), q.pts('1340,242:7 1380,262:9 1424,266:14')], regions=[(s, DK)], smooth=12)
    key(it, 0, q(0, 297)[1], .0135, .0070, .032, .0105, .011); it.empties['tip'] = (0, 0, q(0, 10)[1]); return it


# ---- crossbow and tools ----
def block(it, name, mat, col, x0, x1, y0, y1, z0, z1, c=.004): it.loft(name, mat, col, [[(x, a, b) for a, b in ((y0 + e, z0 + e), (y1 - e, z0 + e), (y1 - e, z1 - e), (y0 + e, z1 - e))] for x, e in ((x0, c), (x0 + c, 0), (x1 - c, 0), (x1, c))], smooth=12)
def deepwrought_crossbow():
    it = Item('deepwrought_crossbow', 'Deepwrought Crossbow'); Z = .076; X = -.500
    B = lambda x, w, a, b: [(x, -w, a), (x, w, a), (x, w, b), (x, -w, b)]; it.loft('stock', 'dark wood', WD, [B(-.490, .019, .038, .088), B(-.120, .022, .030, .088), B(-.040, .021, .024, .082), B(.020, .019, .030, .078), B(.080, .020, .004, .078)], smooth=12)
    for sy in (-1, 1): block(it, 'rail_' + 'lxr'[sy + 1], M, PA, -.560, .070, *sorted((sy * .009, sy * .023)), .078, .096, .003)
    block(it, 'channel', 'deepwrought stone', ST, -.555, .066, -.010, .010, .074, .088, .002); it.loft('butt', M, PA, [B(.060, .022, .052, .098), B(.072, .026, -.004, .102), B(.096, .026, -.014, .104), B(.104, .020, -.004, .094)], smooth=12); pistol(it, 'dark wood', WD)
    it.rod('trigger_guard', M, PA, [(-.092, 0, .034), (-.078, 0, -.012), (-.040, 0, -.014), (-.022, 0, .010)], lambda i, t: [(a * .005, b * .0085) for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))], smooth=12)
    block(it, 'lock', M, PA, -.165, -.105, -.029, .029, .040, .103, .006); K = [(-.0165, -.168), (.0165, -.168), (.007, -.108), (-.007, -.108)]; it.part('key', 'old brass', BR, [(x, y, .098) for y, x in K] + [(-.135 + (x + .135) * .72, y * .6, .117) for y, x in K], [(i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4) for i in range(4)] + [(4, 5, 6, 7), (3, 2, 1, 0)], smooth=10)
    block(it, 'collar', M, PA, X - .034, X + .030, -.036, .036, .044, .110, .006); block(it, 'nose', M, PA, X - .110, X - .028, -.019, .019, .052, .098, .006)
    for sy in (-1, 1):      # limbs cut in straight lengths, ending in blocks
        P = [(X - .004, .030), (X - .002, .130), (X + .018, .222), (X + .058, .306)]; H = (.034, .031, .025, .018); T = (.0190, .0180, .0155, .0125); n = 'lxr'[sy + 1]; it.rod('limb_' + n, M, PA, [(x, sy * y, Z) for x, y in P], lambda i, t: [(a * H[i], b * T[i]) for a, b in ((1, .55), (.55, 1), (-.55, 1), (-1, .55), (-1, -.55), (-.55, -1), (.55, -1), (1, -.55))], up=(0, 0, 1), smooth=12)
        block(it, 'end_' + n, M, PA, X + .042, X + .088, *sorted((sy * .292, sy * .336)), Z - .020, Z + .020, .005)
    string(it, X + .076, .322, Z, r=.0022); it.empties.update(grip_L=(-.27, 0, .055), tip=(X - .110, 0, Z)); return it
def tool(it, zb, zt, wrap, ring, r=.0195):
    it.turned('haft', 'dark wood', WD, [(zb + .02, r * .98), (zt, r * .94)], n=8, smooth=60, cap=(False, False), closed=False); oct_(it, 'foot', M, PA, [(zb, r * .95), (zb + .010, r * 1.42), (zb + .034, r * 1.48), (zb + .046, r * 1.10)]); tube(it, 'wrap', 'gray hide', HI, [(wrap[0], r * 1.0), (wrap[0] + .010, r * 1.08), (wrap[1] - .010, r * 1.08), (wrap[1], r * 1.0)]); oct_(it, 'ring', M, PA, [(ring - .013, r * 1.05), (ring - .008, r * 1.36), (ring + .008, r * 1.36), (ring + .013, r * 1.05)])
def deepwrought_hatchet():
    it = Item('deepwrought_hatchet', 'Deepwrought Hatchet'); tool(it, -.155, .400, (-.080, .110), .122); q = Px(1088, 320, .452, .00106, .00100)
    f = q.pts('981,298 1112,298 1112,348 1030,348 1004,374 984,374'); rim = q.pts('912,232:0 938,243:5 975,255:9 1010,265:14 1047,266:21 1053,250:19 1072,236:15 1122,236:15 1136,250:19 1138,265:21 1150,275:22 1150,368:22 1135,381:22 1135,398:23 1126,408:21 1050,408:21 1043,400:22 1044,378:21 1026,376:16 1005,392:12 968,410:8 930,437:3 919,440:0 899,386:0 891,335:0 896,276:0')
    it.plate('head', M, PA, rim, lines=[*sunk(f, lambda x, z: .0235 if x > -.045 else .0170, .0070), q.pts('938,243:5 926,300:9 926,370:9 930,437:3')], regions=[(f, DK), (q.pts('880,215 938,243 926,300 926,370 930,450 880,450'), '#cdc3cb')], smooth=12); key(it, q(1113, 0)[0], q(0, 320)[1], .0185, .0075, .031, .0200, .013); it.empties['tip'] = (0, 0, q(0, 236)[1]); return it
def deepwrought_pickaxe():
    it = Item('deepwrought_pickaxe', 'Deepwrought Pickaxe'); tool(it, -.235, .500, (-.110, .270), .300, .0200); q = Px(1377, 212, .455, .00098, .00100)
    f = q.pts('1436,104 1512,121 1530,126 1450,140 1423,162'); c = [(1377, 212, 25), (1414, 212, 25), (1427, 200, 26), (1429, 182, 25), (1454, 162, 20), (1503, 153, 14), (1645, 142, 0), (1600, 119, 4), (1530, 93, 11), (1448, 76, 20), (1428, 66, 24), (1422, 46, 22), (1410, 37, 16), (1377, 37, 16)]; r = [(*q(x, y), h / 1000) for x, y, h in c]
    it.plate('head', M, PA, sym(ax(r)), lines=[*sunk(f, lambda x, z: .027 - .075 * max(0, abs(x) - .05), .0060), *sunk(mir([(*p[:2], 0) for p in f]), lambda x, z: .027 - .075 * max(0, abs(x) - .05), .0060), *both(q.pts('1530,126:14 1645,142:0')), ax(q.pts('1377,212:27 1377,120:29 1377,37:16'))], regions=[(f, DK), (mir(f), DK)], smooth=12)
    key(it, 0, q(0, 111)[1], .0260, .0105, .041, .0270, .014); it.empties['tip'] = (0, 0, q(0, 37)[1]); return it
ITEMS = [deepwrought_dagger, deepwrought_sword, deepwrought_curved_sword, deepwrought_mace, deepwrought_warhammer, deepwrought_battleaxe, deepwrought_spear, deepwrought_polearm, deepwrought_crossbow, deepwrought_hatchet, deepwrought_pickaxe]
