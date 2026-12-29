# Mirewrought: heavy bog-green slabs laid in steps over dark iron, broad collars and feet, slots in threes, brown wood under dark wraps.
from families.common import *
from families.ashsteel import strap
GR, GH, IR, IH, WD, LE, WR, ST, SK, BL = '#666a50', '#9a9d7e', '#4a403a', '#6f625a', '#74492f', '#5a3a29', '#3b302b', '#8d8178', '#a8a297', '#14130f'
M, I, W_, L_ = 'mirewrought', 'dark iron', 'brown wood', 'dark leather'
def slots(it, name, q, P, w=3.2, h=17, y=.012, lean=0, warp=None, back=True):
    """Three narrow slots, given as dark quads just over the surface. P: middles in pixels."""
    for sy in ((-1, 1) if back else (-1,)):
        v, f = [], []
        for x, z in P:
            i = len(v)
            for a, b in ((-w, h), (w, h), (w, -h), (-w, -h)): c = q(x + a - b * lean / h, z + b); d = y(c[0], c[1]) if callable(y) else y; p = (c[0], sy * (d + .0011), c[1]); v.append(warp(*p) if warp else p)
            f.append((i, i + 1, i + 2, i + 3))
        F = Vector((0, sy, 0)); a, b, c = (Vector(v[k]) for k in (0, 1, 2)); f = f if (b - a).cross(c - a).dot(F) > 0 else [g[::-1] for g in f]; m = it.part(f'{name}_{"fxb"[sy + 1]}', I, BL, v, f, smooth=60, closed=False)
def step(q, high, low): return [q.pts(high), q.pts(low)]
def slab(it, name, q, rim, lines=(), dark=(), light=(), mat=M, col=GR, **k): return it.plate(name, mat, col, q.pts(rim), lines=[q.pts(l) for l in lines], regions=[([p[:2] for p in q.pts(t)], IR) for t in dark] + [([p[:2] for p in q.pts(t)], GH) for t in light], smooth=k.pop('smooth', 14), **k)
def half(it, name, q, rim, high, low, lines=(), dark=(), mat=M, col=GR, **k):
    """Mirrored blade with a raised slab down the middle: high and low run up its right side to the axis."""
    H, L = q.pts(high), q.pts(low); return it.plate(name, mat, col, sym(ax(q.pts(rim))), lines=[*both(H), *both(L)] + [l for t in lines for l in (both(q.pts(t)) if q.pts(t)[0][0] > 1e-6 or q.pts(t)[-1][0] > 1e-6 else [q.pts(t)])], regions=[(p, IR) for t in dark for p in both([p[:2] for p in q.pts(t)])], smooth=14, **k)
def boss(it, q, rim, h): it.plate('boss', I, IR, q.pts(rim, h - .005), inset=(.0045, h), edge=IH, smooth=12)
def foot_block(it, zb, r, k=1., tall=1.): it.turned('pommel', M, GR, [(zb, r * 1.55 * k), (zb + .016 * tall, r * 2.10 * k), (zb + .030 * tall, r * 1.55 * k), (zb + .034 * tall, r * 1.12)], n=8, smooth=12, fcol=[GH] * 8 + [GR] * 8 + [IR] * 8 + [GR, IR]); band(it, 'pommel_ring', M, GR, zb + .041 * tall, .0065 * tall, r * 1.28, bulge=1.06)
def wraps(it, name, r, a, b, n, w=.0095):
    h = (b - a) / n; [strap(it, f'{name}_{i}', r, a + w + (h * i if i % 2 == 0 else h * (i + 1) - 2 * w), a + (h * (i + 1) - w if i % 2 == 0 else h * i + w), w, .5 + 3 * (i % 2)) for i in range(n)]
def hilt(it, zt, zb, r=.0188, k=1., tall=1.):
    foot_block(it, zb, r, k, tall); tube(it, 'grip', W_, WD, [(zb + .036 * tall, r * .97), (zt, r * .97)]); band(it, 'collar', M, GR, zt + .001, .0075, r * 1.32, bulge=1.05); a = zb + .047 * tall; wraps(it, 'wrap', r * .97, a + .012, zt - .009, 3)
def guard(it, cx, s=1., mirror=False, k=.00140):
    """Arched dark crossbar on green brackets, with a step collar above and a block in the middle. cx: its middle on the sheet; drawn from the sword."""
    q = Px(592, 648, .054, .00094, k); q2 = q
    it.plate('guard', I, IR, sym(ax(q.pts('592,642:18 616,642:18 622,628:17 640,620:14 688,618:6 674,592:12 660,588:14 668,581:11 648,560:12 592,556:15'))), lines=[*both(q.pts('592,612:20 632,608:18 688,618:6')), *both(q.pts('592,588:18 660,588:14')), *both(q.pts('592,570:18 648,560:12'))], regions=[([p[:2] for p in sym(ax(q.pts('592,660 630,660 645,622 632,608 592,612')))], GR)], smooth=12)
    boss(it, q, '570,614 566,601 577,568 607,568 618,601 614,614', .027)

def mirewrought_dagger():
    it = Item('mirewrought_dagger', 'Mirewrought Dagger'); q = Px(260, 605, .098, .00140, .00118)
    half(it, 'blade', q, '260,612:11 300,606:8 297,568:3 290,521:0 283,508:0 281,470:0 260,414:0', '284,606:12 276,540:11 268,456:9 260,440:8.5', '287,606:8 279.5,540:7.5 271.5,456:5.5 260,433:5.5', ['290,521:0 278.2,515:7', '260,433:5.5 260,414:0'], ['290,521 278,515 288,612 320,612'])
    slots(it, 'slots', q, [(251, 570), (260, 570), (269, 570)], 2.4, 14, y=.0123); guard(it, 0, k=.00088); hilt(it, .054, -.09, .0182, k=.92, tall=.72); it.empties['tip'] = (0, 0, q(0, 414)[1]); return it
def mirewrought_sword():
    it = Item('mirewrought_sword', 'Mirewrought Sword'); q = Px(592, 590, .112, .001686, .00118)
    half(it, 'blade', q, '592,590:13 654,582:9 649,530:4 644,474:0 638,460:0 633,343:0 627,329:0 622,229:0 592,170:0', '621,582:13.5 613,400:12 607,232:10 592,198:9.5', '625,582:9 617,400:8 611,231:6 592,191:6', ['633,343:0 614,336:7', '644,474:0 620.5,466:8.3', '592,191:6 592,170:0'], ['644,474 620,466 625,590 670,590'])
    slots(it, 'slots', q, [(577, 519), (592, 519), (607, 519)], 3.4, 15, y=.0137); guard(it, 0); hilt(it, .054, -.115); it.empties['tip'] = (0, 0, q(0, 170)[1]); return it
def mirewrought_curved_sword():
    it = Item('mirewrought_curved_sword', 'Mirewrought Curved Sword'); q = Px(912, 580, .112, .00148, .00132, mirror=True); from families.hollowglass import seam
    it.plate('blade', M, GR, q.pts('862,580:12 873,530:7 877,497:3 912,435:3 940,344:3 953,268:3 958,210:3 953,155:3 938,101:0 973,110:0 1027,144:0 1062,187:0 1061,250:0 1050,315:0 1029,378:0 1012,372:0 989,462:0 974,456:0 962,500:0 957,540:4 962,580:11'), lines=[*seam(q, '936,576:14 938,530:13 962,440:12 987,352:11 1004,270:10.5 1012,180:9.5 938,101:0', 6, (1040, 300), .0040), q.pts('1062,187:0 1015,181:6'), q.pts('1029,378:0 990,354:6.5'), q.pts('989,462:0 965,442:7'), q.pts('877,497:3 900,515:12 925,545:13.5')], regions=[([p[:2] for p in q.pts('938,95 1012,180 1062,187 1080,150')], GH), ([p[:2] for p in q.pts('989,462 965,442 938,530 936,590 980,590')], IR)], smooth=14)
    slots(it, 'slots', q, [(896, 535), (909, 535), (922, 535)], 3.2, 15, y=.0130); guard(it, 0, k=.00125); hilt(it, .054, -.115); it.empties['tip'] = (q(938, 101)[0], 0, .82); return it
def mirewrought_greatsword():
    it = Item('mirewrought_greatsword', 'Mirewrought Greatsword'); q = Px(1356, 440, .206, .002490, .00158)
    half(it, 'blade', q, '1356,440:19 1462,428:7 1447,405:4 1436,370:0 1430,312:0 1419,295:0 1410,196:0 1402,181:0 1395,75:0 1356,9:0', '1410,430:18 1396,396:18 1387,300:16 1379,180:14 1374,69:12 1356,40:11.5', '1416,430:12 1401,396:11.5 1392,300:10.5 1384,180:9 1379,68:7 1356,33:7', ['1410,196:0 1385,190:9.2', '1430,312:0 1393,308:10.6', '1356,33:7 1356,9:0'], ['1430,312 1393,308 1401,396 1416,440 1480,440'])
    slots(it, 'slots', q, [(1339, 366), (1356, 366), (1373, 366)], 4.4, 19, y=.0182)
    g = Px(1356, 536, .056, .00150, .00178); it.plate('guard', I, IR, sym(ax(g.pts('1356,522:21 1379,522:21 1386,501:19 1412,489:16 1450,492:12 1488,514:4 1490,484:10 1504,462:7 1470,446:13 1420,437:17 1386,424:19 1356,420:21'))), lines=[*both(g.pts('1356,484:25 1400,470:21 1450,473:16 1490,484:10')), *both(g.pts('1356,450:25 1420,437:17'))], regions=[([p[:2] for p in sym(ax(g.pts('1356,540 1390,540 1500,520 1490,484 1450,473 1400,470 1356,484')))], GR)], smooth=12)
    boss(it, g, '1337,481 1332,466 1343,428 1369,428 1380,466 1375,481', .034)
    r = .0195; foot_block(it, -.288, r, 1.15); tube(it, 'grip', W_, WD, [(-.252, r), (.058, r)]); band(it, 'collar', M, GR, .062, .0095, r * 1.34, bulge=1.05); band(it, 'ring', M, GR, -.092, .0115, r * 1.32, bulge=1.05); wraps(it, 'wrap', r, -.034, .046, 2); wraps(it, 'low', r, -.230, -.112, 3)
    it.empties.update(grip_L=(0, 0, -.18), tip=(0, 0, 1.28)); return it


# ---- hafted: brown wood, a dark wrapped sleeve with its own rims, a stepped green socket; no two feet alike ----
def haft(it, zb, wrap, zt, r, n=3):
    a, b = wrap; tube(it, 'wood', W_, WD, [(zb, r * .95), (zt - .070, r * .95)]); tube(it, 'sleeve', L_, WR, [(a, r * 1.03), (b, r * 1.03)]); [band(it, f'rim_{i}', L_, LE, z, .0085, r * 1.10, bulge=1.04) for i, z in enumerate((a, b))]
    h = (b - a - .024) / n; [strap(it, f'strap_{i}', r * 1.03, a + .022 + h * i, a + .002 + h * (i + 1), .0085, 1.5) for i in range(n)]
    it.turned('socket', M, GR, [(zt - .074, r * 1.16), (zt - .022, r * 1.38), (zt - .019, r * 1.72), (zt - .003, r * 1.72), (zt + .003, r * 1.40)], n=8, smooth=12, fcol=[GR] * 8 + [IH] * 8 + [GR] * 8 + [IR] * 8 + [GR, IR])
def neck(it, z, r): band(it, 'foot_neck', M, GR, z, .0100, r * 1.26, bulge=1.06)
def mirewrought_mace():
    it = Item('mirewrought_mace', 'Mirewrought Mace'); r = .0188; haft(it, -.150, (-.058, .110), .486, r); neck(it, -.140, r); it.turned('foot', M, GR, [(-.196, r * 1.30), (-.172, r * 2.00), (-.150, r * 1.24)], n=8, smooth=12, fcol=[GH] * 8 + [GR] * 8 + [GR, GR])
    it.turned('core', I, IR, [(.484, .030), (.520, .058), (.600, .062), (.622, .050)], n=8, smooth=12); K = [(.496, .050, .0105), (.538, .086, .0145), (.576, .097, .0145), (.618, .070, .0105)]
    for i in range(8): t = turnz((i + .5) / 8 * TAU); it.loft(f'rib_{i}', M, GR, [[t(*p) for p in ((.030, -w, z), (R - .006, -w, z), (R, -w * .55, z), (R, w * .55, z), (R - .006, w, z), (.030, w, z))] for z, R, w in K], smooth=12, fcol=[GH if j == 2 and k == 2 else GR for k in range(3) for j in range(6)] + [IR, GH])
    it.turned('dome', M, GR, [(.612, .060), (.618, .074), (.630, .072), (.644, .052)], n=8, smooth=12, fcol=[IR] * 8 + [GH] * 8 + [GR] * 8 + [IR, GR]); it.turned('cap', M, GR, [(.640, .038), (.658, .036), (.670, .024)], n=8, smooth=12); it.empties['tip'] = (0, 0, .670); return it
def two(it, zt, zb=-.225): haft(it, zb, (-.115, .280), zt, .0193, 4); neck(it, zb + .008, .0193); it.empties['grip_L'] = (0, 0, .18)
def mirewrought_warhammer():
    it = Item('mirewrought_warhammer', 'Mirewrought Warhammer'); two(it, .578); r = .0193; it.turned('foot', M, GR, [(-.288, r * 1.95), (-.278, r * 2.20), (-.244, r * 2.20), (-.228, r * 1.30)], n=8, smooth=12, fcol=[GH] * 8 + [GR] * 16 + [GR, GR]); Z = .646; X = lambda x: (x - 510) * .00152
    box(it, 'face', M, GR, X(366), X(421), .078, Z - .112, Z + .112, .016); box(it, 'band_front', I, IR, X(414), X(455), .068, Z - .094, Z + .094, .013); box(it, 'body', M, GR, X(450), X(568), .056, Z - .070, Z + .070, .015)
    box(it, 'band_back', I, IR, X(563), X(600), .064, Z - .082, Z + .082, .012); box(it, 'face_back', M, GR, X(594), X(630), .072, Z - .098, Z + .098, .012); box(it, 'cap_low', I, IR, X(464), X(552), .042, Z + .066, Z + .102, .010); box(it, 'cap', M, GR, X(478), X(538), .030, Z + .098, Z + .126, .008)
    it.empties['tip'] = (0, 0, Z + .126); return it
def mirewrought_battleaxe():
    it = Item('mirewrought_battleaxe', 'Mirewrought Battleaxe'); two(it, .604); r = .0193; it.turned('foot', M, GR, [(-.290, r * 1.75), (-.282, r * 1.95), (-.270, r * 1.88), (-.228, r * 1.22)], n=8, smooth=12, fcol=[GR] * 8 + [GH] * 8 + [GR] * 8 + [GR, GR]); q = Px(886, 325, .656, .00172, .00166); from families.hollowglass import seam
    it.plate('head', M, GR, q.pts('731,237:0 768,268:9 808,287:15 856,293:20 856,368:20 815,378:14 785,400:10 769,431:6 762,489:0 743,472:0 721,439:0 706,405:0 699,345:0 703,300:0 715,262:0'), lines=[*seam(q, '731,237:0 748,274:12 733,310:13 728,345:13 734,385:13 750,420:11 762,489:0', 7.5, (708, 345), .0040), q.pts('768,268:9 800,300:18 856,318:23'), *step(q, '856,352:21 815,355:17 782,373:14 760,404:12', '856,356:16 815,359:12 785,377:9 764,406:7')], regions=[([p[:2] for p in q.pts('731,230 748,274 733,310 728,345 734,385 750,420 762,500 680,480 680,250')], SK), ([p[:2] for p in q.pts('870,354 815,357 783,375 762,405 755,440 765,470 800,420 870,380')], IR)], smooth=14)
    X = lambda x: q(x, 0)[0]; Z = lambda y: q(0, y)[1]; box(it, 'block', I, IR, X(848), X(922), .034, Z(354), Z(291), .009); box(it, 'band_back', M, GR, X(914), X(938), .040, Z(366), Z(284), .010); box(it, 'poll', M, GH, X(934), X(954), .030, Z(350), Z(296), .009); box(it, 'cap_low', I, IR, X(852), X(917), .029, Z(294), Z(276), .007); box(it, 'cap', M, GR, X(864), X(905), .021, Z(278), Z(258), .006)
    it.empties['tip'] = (0, 0, Z(258)); return it
def long(it, zt): haft(it, -.800, (-.130, .470), zt, .0187, 5); neck(it, -.792, .0187); it.empties['grip_L'] = (0, 0, .35)
def spike(it, q, x, rim, ridge, wing): it.plate('head', M, GR, sym(ax(q.pts(rim))), lines=[ax(q.pts(ridge)), *both(q.pts(wing))], smooth=14)
def mirewrought_spear():
    it = Item('mirewrought_spear', 'Mirewrought Spear'); long(it, .748); r = .0187; q = Px(1115, 288, .742, .00190, .00190)
    spike(it, q, 1115, '1115,288:18 1132,288:18 1131,252:16 1139,231:9 1149,218:0 1138,130:0 1115,58:0', '1115,288:22 1115,210:20 1115,130:13 1115,58:0', '1149,218:0 1115,210:20'); band(it, 'neck_ring', I, IR, .764, .0100, .038, bulge=1.05)
    it.turned('ferrule', M, GR, [(-.842, r * .80), (-.830, r * 1.18), (-.798, r * 1.18)], n=8, smooth=12); c = -.868; it.rod('ring', M, GR, [(.026 * math.sin(a), 0, c + .030 * math.cos(a)) for a in [math.radians(18 + 324 * i / 9) for i in range(10)]], lambda i, t: [(a * .0070, b * .0075) for a, b in circle(6, 1)], smooth=40); it.empties['tip'] = (0, 0, q(0, 58)[1]); return it
def mirewrought_polearm():
    it = Item('mirewrought_polearm', 'Mirewrought Polearm'); long(it, .708); r = .0187; q = Px(1414, 300, .702, .00180, .00180)
    spike(it, q, 1414, '1414,300:19 1433,300:19 1433,268:17 1440,247:9 1451,233:0 1434,95:0 1414,15:0', '1414,300:23 1414,226:21 1414,110:13 1414,15:0', '1451,233:0 1414,226:21')
    slab(it, 'hook', q, '1428,262:16 1450,262:15 1464,263:10 1476,256:6 1470,243:3 1503,248:0 1530,264:0 1548,287:0 1557,313:0 1530,288:0 1505,280:0 1480,286:6 1464,302:10 1428,304:16', ['1450,282:18 1490,264:10 1530,274:6 1557,313:0']); box(it, 'clamp', I, IR, q(1434, 0)[0], q(1462, 0)[0], .024, q(0, 312)[1], q(0, 262)[1], .006); band(it, 'neck_ring', I, IR, .722, .0100, .038, bulge=1.05)
    it.turned('foot', M, GR, [(-.880, r * 1.45), (-.872, r * 1.62), (-.862, r * 1.58), (-.800, r * 1.16)], n=8, smooth=12); it.part('foot_slot', I, BL, [(x * .0125, s * r * 1.40, -.846 + z * .008) for s in (-1, 1) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3), (7, 6, 5, 4)], closed=False); it.empties['tip'] = (0, 0, q(0, 15)[1]); return it


# ---- crossbow, shield, tools ----
def mirewrought_crossbow():
    it = Item('mirewrought_crossbow', 'Mirewrought Crossbow'); Z = .076; X = -.500; B = lambda x, w, a, b: [(x, y * w, a + (b - a) * v) for y, v in ((-.6, 0), (.6, 0), (1, .22), (1, .82), (.7, 1), (-.7, 1), (-1, .82), (-1, .22))]
    it.loft('stock', W_, WD, [B(-.480, .020, .046, .086), B(-.30, .022, .038, .088), B(-.12, .024, .028, .088), B(-.03, .022, .030, .084), B(.030, .023, .012, .084), B(.074, .026, -.004, .088)], smooth=20); pistol(it, W_, WD)
    box(it, 'butt_a', I, IR, .062, .084, .033, -.014, .098, .007); box(it, 'butt', M, GR, .080, .104, .036, -.020, .102, .008); box(it, 'rail', I, IR, -.640, -.140, .0135, .080, .099, .004)
    it.loft('cover', M, GR, [[(x, a, b) for a, b in ((-.030, .058), (-.030, .092), (-.018, .110 - d), (.018, .110 - d), (.030, .092), (.030, .058))] for x, d in ((-.170, .006), (-.160, 0), (-.090, 0), (-.080, .006))], smooth=14)
    it.part('cover_slots', I, BL, [(-.125 + i * .014 + a, b, .1112) for i in (-1, 0, 1) for a, b in ((-.003, -.011), (.003, -.011), (.003, .011), (-.003, .011))], [(j, j + 1, j + 2, j + 3) for j in (0, 4, 8)], closed=False)
    it.loft('wrap', L_, LE, [[(x, y * 1.10, .051 + (z - .051) * k) for x, y, z in B(x, w, a, b)] for x, w, a, b, k in ((-.034, .0225, .030, .085, 1.10), (.034, .0235, .012, .085, 1.10))], cap=(False, False), closed=False, smooth=20); [cross(it, f'stitch_{i}', 'pale cord', '#b28a5c', .040, .062, .0270, w=.0022, x=x) for i, x in enumerate((-.016, .014))]
    it.rod('trigger_guard', I, IH, [(-.104, 0, .036), (-.098, 0, -.006), (-.070, 0, -.020), (-.036, 0, -.014), (-.018, 0, .012)], lambda i, t: [(a * .0055, b * .0085) for a, b in ((1, 0), (0, 1), (-1, 0), (0, -1))], smooth=20)
    box(it, 'bow_block', I, IR, X - .046, X + .036, .036, .040, .112, .010); it.loft('bow_strap', L_, LE, [B(X - .020, .0385, .036, .116), B(X + .010, .0385, .036, .116)], cap=(False, False), closed=False, smooth=20)
    for sy in (-1, 1):      # a green slab laid on a dark iron spring
        n = 'lxr'[sy + 1]; P = [(X, .026), (X - .012, .105), (X + .006, .190), (X + .038, .255), (X + .072, .312)]; H = (.037, .039, .032, .021, .014); T = (.016, .017, .0145, .0115, .010)
        it.rod('spring_' + n, I, IR, [(x, sy * y, Z) for x, y in P], lambda i, t: [(a * H[i], b * T[i]) for a, b in ((1, .6), (.6, 1), (-.7, 1), (-1, .5), (-1, -.5), (-.7, -1), (.6, -1), (1, -.6))], up=(0, 0, 1), smooth=14)
        it.rod('slab_' + n, M, GR, [(x, sy * y, Z) for x, y in [(X - .006, .062), *P[1:3], (X + .032, .243)]], lambda i, t: [(a * (.029, .031, .025, .014)[i], b * (.0225, .0245, .0205, .015)[i]) for a, b in ((1, .72), (.7, 1), (-.8, 1), (-1, .72), (-1, -.72), (-.8, -1), (.7, -1), (1, -.72))], up=(0, 0, 1), smooth=14)
        it.rod('tie_' + n, L_, LE, [(x, sy * y, Z) for x, y in ((X + .044, .264), (X + .062, .294))], lambda i, t: [(a * (.0245, .021)[i], b * (.0165, .0145)[i]) for a, b in circle(6, 1, turn=0)], up=(0, 0, 1), cap=(False, False), closed=False, smooth=30)
    string(it, X + .080, .306, Z); it.empties.update(grip_L=(-.27, 0, .055), tip=(-.640, 0, Z)); return it
def mirewrought_shield():
    it = Item('mirewrought_shield', 'Mirewrought Shield'); q = Px(437, 615, 0, .00158, .00098); W = dish(.055, .33, .55); S = lambda t, **k: sym(ax(q.pts(t, **k))); w4 = lambda a, b: sym(ax(q.pts(b)[::1] + q.pts(a)[::-1]))
    it.plate('body', M, GR, S('437,888:9 742,888:9 734,845:9 716,762:9 676,645:9 656,572:9 630,495:9 597,395:9 588,372:9 536,345:9 437,345:9'), lines=[*both(q.pts('734,845:9 690,800:14 640,640:14 600,560:14 560,420:14 588,372:9')), *both(q.pts('690,800:14 437,810:15')), *both(q.pts('560,420:14 437,410:15'))], warp=W, smooth=12)
    def lay(name, mat, col, low, up, h, hi=None): it.plate(name, mat, col, [(x, z, h - .004) for x, z in [p[:2] for p in w4(up, low)]], inset=(.0055, h), edge=hi or IH, warp=W, smooth=12)
    lay('top', I, IR, '437,377 536,377 600,407', '437,357 543,357 595,384', .0165); lay('band_high', I, IR, '437,461 484,461 500,480 566,480 635,506', '437,440 494,440 508,458 570,458 628,482', .0195); lay('band_low', I, IR, '437,763 642,763 660,792 723,792', '437,737 708,737', .0195); lay('sill', I, IR, '437,890 746,890', '437,844 736,844', .0210); lay('belt', L_, LE, '437,642 681,648', '437,572 658,570', .0180, '#7a5238')
    it.plate('frame', I, IR, S('437,728:20 512,728:20 548,690:20 542,560:20 494,470:20 437,470:20'), inset=(.0065, .0255), edge=IH, warp=W, smooth=12); it.plate('stone', 'pale stone', ST, S('437,694:25 494,694:25 516,662:25 506,570:25 478,490:25 437,490:25'), lines=[q.pts('400,520:33 455,515:34 480,580:33 420,600:36 400,520:33'), q.pts('420,600:36 380,660:33 440,672:35 497,650:33 480,580:33'), q.pts('420,600:36 440,672:35')], warp=W, smooth=8)
    for n, s in (('l', 1), ('r', -1)): c = [(s * p[0], *p[1:]) for p in q.pts('322,636:25 326,562:25 368,562:25 362,636:25')]; it.plate('clip_' + n, I, IR, c, inset=(.0050, .0300), edge=IH, warp=W, smooth=12)
    y = lambda x, z: .0140 if abs(x) < .13 else .0126
    for n, cx, cy, l in (('a', 437, 409, 0), ('b', 296, 530, 5), ('c', 578, 530, -5), ('d', 270, 684, 5), ('e', 604, 684, -5), ('f', 437, 805, 0)): slots(it, 'slots_' + n, q, [(cx + d, cy) for d in (-22, 0, 22)], 4.6, 17, y=y, lean=l, warp=W, back=False)
    for n, x in (('l', 290), ('r', 584)):
        v, f = [], []
        for s in (-1, 1): i = len(v); a, b = q(x - 13 * s, 588), q(x + 13 * s, 624); v += [W(p[0] + d, -.0192, p[1]) for p, d in ((a, -.003), (a, .003), (b, .003), (b, -.003))]; f.append((i, i + 1, i + 2, i + 3) if (v[i + 1][0] - v[i][0]) * (v[i + 2][2] - v[i][2]) > 0 else (i + 3, i + 2, i + 1, i))
        it.part('stitch_' + n, 'pale cord', '#b28a5c', v, f, closed=False)
    it.arm_fittings('dark leather', '#33261f', wider=.018); return it
def tool(it, zb, zt, r, wrap, high):
    it.turned('sill', I, IR, [(zb, r * 2.30), (zb + .016, r * 2.38), (zb + .020, r * 2.10)], n=8, smooth=12); it.turned('foot', M, GR, [(zb + .017, r * 2.12), (zb + .040, r * 1.72), (zb + .043, r * 1.52), (zb + .064, r * 1.22)], n=8, smooth=12, fcol=[GR] * 8 + [GH] * 8 + [GR] * 8 + [GR, GR])
    tube(it, 'haft', W_, WD, [(zb + .060, r * 1.02), (zb + .10, r * .96), (zt, r * .96)]); a, b = wrap; [band(it, f'ring_{i}', M, GR, z, h, r * 1.20, bulge=1.06) for i, (z, h) in enumerate(((a - .008, .0095), (b + .008, .0095), (high, .0120)))]; wraps(it, 'wrap', r * .97, a + .008, b - .004, 3, .0100)
def mirewrought_hatchet():
    it = Item('mirewrought_hatchet', 'Mirewrought Hatchet'); tool(it, -.140, .400, .0190, (-.052, .092), .305); q = Px(1032, 252, .432, .00108, .00108); from families.hollowglass import seam; X = lambda x: q(x, 0)[0]; Z = lambda y: q(0, y)[1]
    it.plate('head', M, GR, q.pts('862,171:0 902,194:8 957,202:15 990,206:19 990,293:19 962,294:16 934,309:12 910,344:7 882,388:0 852,336:0 839,284:0 840,230:0'), lines=[*seam(q, '862,171:0 886,204:12 876,245:13 878,290:13 893,330:11 882,388:0', 7, (850, 280), .0032), *step(q, '990,266:20 928,266:16 924,296:14 906,326:11', '990,270:16 932,270:12 928,298:10 911,328:7')], regions=[([p[:2] for p in q.pts('862,160 886,204 876,245 878,290 893,330 882,400 810,360 820,210')], SK), ([p[:2] for p in q.pts('1000,268 930,268 926,297 908,327 905,360 940,320 1000,300')], IR)], smooth=14)
    box(it, 'clamp', I, IR, X(955), X(982), .025, Z(300), Z(200), .006); box(it, 'block', M, GR, X(977), X(1092), .031, Z(300), Z(203), .010); slots(it, 'slots', q, [(1025, 249), (1039, 249), (1053, 249)], 3.0, 15, y=.031); box(it, 'cap', I, IR, X(996), X(1088), .025, Z(208), Z(186), .006); box(it, 'cap_top', I, IH, X(1008), X(1076), .019, Z(190), Z(168), .006); it.empties['tip'] = (0, 0, Z(168)); return it
def mirewrought_pickaxe():
    it = Item('mirewrought_pickaxe', 'Mirewrought Pickaxe'); tool(it, -.220, .430, .0195, (-.140, .110), .290); q = Px(1398, 105, .488, .00108, .00098); X = lambda x: q(x, 0)[0]; Z = lambda y: q(0, y)[1]; from families.hollowglass import seam
    for n, s in (('r', 1), ('l', -1)):
        P = lambda t: [(s * p[0], *p[1:]) for p in q.pts(t)]; it.plate('point_' + n, M, GR, P('1494,76:15 1545,83:10 1594,104:6 1647,144:0 1572,127:7 1494,126:15'), lines=[P('1494,101:20 1560,104:13 1604,120:8 1647,144:0'), P('1604,120:8 1594,104:6'), P('1604,120:8 1590,131:4')], regions=[([p[:2] for p in P('1594,95 1604,120 1590,140 1660,150')], SK)], smooth=14)
        for k, (a, b, h, u, v) in enumerate(((1440, 1484, .028, 142, 66), (1480, 1505, .023, 133, 68))): x0, x1 = sorted((s * X(a), s * X(b))); box(it, f'clamp_{n}{k}', I, IR, x0, x1, h, Z(u), Z(v), .006)
    box(it, 'block', M, GR, X(1342), X(1454), .034, Z(152), Z(62), .010); slots(it, 'slots', q, [(1384, 102), (1398, 102), (1412, 102)], 3.0, 15, y=.034); box(it, 'neck', I, IR, X(1358), X(1438), .029, Z(170), Z(148), .006); box(it, 'cap', I, IR, X(1350), X(1446), .029, Z(66), Z(42), .007); box(it, 'cap_top', I, IH, X(1366), X(1430), .021, Z(46), Z(25), .006); it.empties['tip'] = (0, 0, Z(25)); return it
ITEMS = [mirewrought_dagger, mirewrought_sword, mirewrought_curved_sword, mirewrought_greatsword, mirewrought_mace, mirewrought_warhammer, mirewrought_battleaxe, mirewrought_spear, mirewrought_polearm, mirewrought_crossbow, mirewrought_shield, mirewrought_hatchet, mirewrought_pickaxe]
