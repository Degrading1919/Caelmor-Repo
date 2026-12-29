# Hollowglass: a chipped iron frame holds a slab of red glass on one side only. Where the iron ends, the glass carries the edge.
from families.common import *
IR, IH, GL, GW, WD, CO, ST = '#3f383b', '#5d5356', '#a82636', '#e0606a', '#6b4029', '#2b2424', '#a39d9b'
M, G = 'black iron', 'red glass'
def seam(q, text, hg, inner, d=.0022):
    """Edge of the iron against the glass: a step up of the glass. inner: a pixel on the glass side."""
    A = q.pts(text); c = Vector(q(*inner)); B = min((shift(A, s * d, hg / 1000) for s in (1, -1)), key=lambda L: sum((Vector(p[:2]) - c).length for p in L)); return [A, [A[0]] + B[1:-1] + [A[-1]]]
def shard(it, name, q, text, y, t, col=GL, mat=G):
    """Cut splinter set into the iron, on both faces: flat sides that meet off its middle."""
    P = [p[:2] for p in q.pts(text)]; A = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1])); P = P if A > 0 else P[::-1]; n = len(P); cx, cz = sum(p[0] for p in P) / n, sum(p[1] for p in P) / n; a = max(P, key=lambda p: math.hypot(p[0] - cx, p[1] - cz)); cx, cz = cx + (a[0] - cx) * .15, cz + (a[1] - cz) * .15
    for sy in (-1, 1): 
        F = lambda x, z: y(x, z) if callable(y) else y
        it.part(f'{name}_{"fxb"[sy + 1]}', mat, col, [(x, sy * (F(x, z) - .004), z) for x, z in P] + [(cx, sy * (F(cx, cz) + t), cz)], [((i, (i + 1) % n, n) if sy < 0 else ((i + 1) % n, i, n)) for i in range(n)] + [tuple(range(n))[::-1] if sy < 0 else tuple(range(n))], smooth=8)
def stud(it, name, x, z, y, s=.0065, both_=True):
    for sy in ((-1, 1) if both_ else (-1,)): it.part(f'{name}_{"fxb"[sy + 1]}', M, IH, [(x + a * s, sy * (y - .003), z + b * s) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [(x, sy * (y + .0055), z)], [((i, (i + 1) % 4, 4) if sy < 0 else ((i + 1) % 4, i, 4)) for i in range(4)] + [(3, 2, 1, 0) if sy < 0 else (0, 1, 2, 3)], smooth=8)
def blade(it, name, q, rim, seams, glass, lines=(), h=.0060): return it.plate(name, M, IR, q.pts(rim), lines=[l for s in seams for l in seam(q, *s)] + [q.pts(l) for l in lines], inset=(0., h), edge=GW, regions=[([p[:2] for p in q.pts(g)], GL) for g in glass], smooth=14)
def cords(it, z, r, w=.020): 
    for i in (0, 1): helix(it, f'cord_{round(z * 1000)}_{i}', 'black cord', CO, r, z - w, z + w, i * math.pi, .9 if i else -.9, .0032, .0026, n=6)
def pommel(it, zb, r):
    it.turned('pommel', M, IR, [(zb, 0), (zb + .032, r * 1.52), (zb + .046, r * 1.40), (zb + .056, r * .95)], n=6, smooth=14, oval=.80); band(it, 'pommel_ring', M, IH, zb + .056, .0060, r * 1.10, bulge=1.10)
    q = Px(0, 0, zb, .001); shard(it, 'pommel_glass', q, '0,-7 14,-28 9,-43 -9,-43 -15,-30', lambda x, z: r * (.10 + 1.02 * min(1, (z - zb) / .032)), .0045)
def hilt(it, zt, zb, r=.0190):
    pommel(it, zb, r); tube(it, 'grip', 'red wood', WD, [(zb + .050, r * .95), ((zb + zt) / 2, r * 1.02), (zt, r * .97)]); band(it, 'collar', M, IH, zt - .002, .0070, r * 1.08, bulge=1.10); cords(it, (zb + .056 + zt) / 2, r * 1.0, (zt - zb - .066) / 2 * .85)
def guard(it, z, s):
    g = Px(562, 661, z, s, mirror=True); it.plate('guard', M, IR, g.pts('484,640:4 497,615:5 522,622:13 545,628:20 562,632:22 582,627:20 602,621:13 626,612:5 629,634:4 612,633:12 594,641:19 574,661:22 550,661:22 536,643:19 517,636:12'), lines=[g.pts('490,628:7 525,630:18 562,646:26 602,628:18 627,623:7')], smooth=14)

def hollowglass_dagger():
    it = Item('hollowglass_dagger', 'Hollowglass Dagger'); q = Px(221, 640, .080, .00136, .00172, mirror=True)
    blade(it, 'blade', q, '192,640:9 200,600:4 206,558:3 209,505:3 221,478:3 235,434:0 241,480:0:5 250,536:0:6 246,566:0 246,600:3 248,640:9', [('235,434:0 224,478:7 216,505:7 215,560:7 218,592:7 233,571:7 246,566:0', 9, (236, 520))], ['236,425 224,478 216,505 215,560 218,592 233,571 250,564 262,530'], ['234,470:7 231,520:11 223,570:9.5', '231,520:11 250,536:0'])
    shard(it, 'shard', q, '222,614 238,582 240,602 227,619', .0075, .0045); guard(it, .050, .00102); hilt(it, .050, -.09, .0182); it.empties['tip'] = (q(235, 434)[0], 0, .36); return it
def hollowglass_sword():
    it = Item('hollowglass_sword', 'Hollowglass Sword'); q = Px(562, 628, .096, .00158, .00158, mirror=True)
    blade(it, 'blade', q, '532,628:10 534,560:4 534,446:3 530,438:3 536,400:3 537,296:3 532,283:3 546,254:3 558,200:3 570,170:0 580,215:0:5 597,262:0:6 597,304:0:7 594,345:0:7 598,437:0:7 591,487:0 592,560:4 594,628:10', [('570,170:0 561,212:8 552,250:8 549,330:8 551,420:8 555,503:8 571,497:8 591,487:0', 10.5, (576, 350))], ['571,160 561,212 552,250 549,330 551,420 555,503 571,497 596,486 612,430 612,260'], ['570,205:8 575,270:11 570,350:12.5 574,430:12.5 565,488:11', '570,350:12.5 597,304:0', '574,430:12.5 598,437:0', '575,270:11 597,262:0'])
    shard(it, 'shard_a', q, '558,548 579,514 581,534 564,562', .0085, .0050); shard(it, 'shard_b', q, '566,587 579,564 580,576 570,594', .0085, .0040); guard(it, .046, .00145); hilt(it, .046, -.115); it.empties['tip'] = (q(570, 170)[0], 0, .82); return it
def hollowglass_curved_sword():
    it = Item('hollowglass_curved_sword', 'Hollowglass Curved Sword'); q = Px(911, 634, .096, .00145, .00160, mirror=True)
    blade(it, 'blade', q, '878,634:10 884,575:4 900,520:4 900,501:3 915,480:3 930,440:3 942,369:3 942,291:3 934,235:3 918,178:3 898,135:0 935,158:0:5 965,186:0:6 991,224:0:6 1007,268:0:7 1007,354:0:7 998,405:0:7 978,442:0:6 965,480:0:5 951,545:0 942,590:4 938,634:10', [('898,135:0 928,180:6 948,230:8 956,300:8 954,380:8 943,440:8 928,486:8 945,480:8 944,520:7 951,545:0', 10.5, (985, 310))], ['895,128 928,180 948,230 956,300 954,380 943,440 928,486 945,480 944,520 952,550 1010,440 1030,300 990,190 930,140'], ['930,162:5 965,215:10 981,290:12.5 976,370:12.5 960,430:12', '965,215:10 991,224:0', '976,370:12.5 998,405:0', '960,430:12 954,480:9.5'])
    shard(it, 'shard_a', q, '912,543 936,507 937,528 918,550', .0085, .0050); shard(it, 'shard_b', q, '908,588 928,553 930,570 913,596', .0085, .0045)
    g = Px(911, 670, .046, .00145, mirror=True); it.plate('guard', M, IR, g.pts('856,684:3 848,664:5 858,641:9 874,628:16 900,624:21 938,621:20 956,615:12 973,605:3 973,624:5 954,637:13 932,650:21 930,670:21 893,670:21 888,648:17 868,660:8'), lines=[g.pts('853,665:7 872,642:17 911,640:25 950,628:15 971,614:5')], smooth=14)
    hilt(it, .046, -.115); it.empties['tip'] = (q(898, 135)[0], 0, .82); return it
def hollowglass_greatsword():
    it = Item('hollowglass_greatsword', 'Hollowglass Greatsword'); q = Px(1349, 520, .165, .00219, .00190, mirror=True)
    blade(it, 'blade', q, '1286,520:14 1300,478:6 1293,426:4 1298,390:4 1292,310:4 1300,230:4 1295,150:4 1309,117:4 1335,62:4 1367,10:0 1378,18:0:7 1389,66:0:9 1404,120:0:10 1401,190:0:10 1408,284:0:10 1396,312:0:10 1395,390:0:10 1403,474:0 1402,496:7 1414,520:14', [('1367,10:0 1353,48:8 1329,110:10 1323,180:10 1316,250:10 1315,325:10 1331,346:10 1324,403:10 1353,376:10 1381,373:10 1366,420:10 1367,468:10 1380,487:9 1403,474:0', 9.5, (1375, 230))], ['1366,0 1353,48 1329,110 1323,180 1316,250 1315,325 1331,346 1324,403 1353,376 1381,373 1366,420 1367,468 1380,487 1406,476 1430,280 1420,100 1385,0'])
    glass = '1367,10:0 1381,20:0 1389,66:0 1404,120:0 1401,190:0 1408,284:0 1396,312:0 1395,390:0 1403,474:0 1384,484:10 1372,466:13 1371,420:14 1386,369:14 1351,371:13 1330,395:12 1336,345:14 1320,323:14 1321,250:14 1328,181:14 1334,111:14 1357,49:12'      # the glass stands proud of the iron in a few large cuts
    it.plate('glass', G, GL, q.pts(glass), lines=[q.pts(l) for l in ('1367,10:0 1366,95:17 1360,205:26 1376,325:26 1392,372:18 1388,425:16 1403,474:0', '1360,205:26 1334,111:14', '1366,95:17 1404,120:0', '1360,205:26 1401,190:0', '1360,205:26 1320,323:14', '1376,325:26 1336,345:14', '1376,325:26 1408,284:0', '1392,372:18 1395,390:0')], smooth=5)
    shard(it, 'shard', q, '1335,443 1362,401 1364,424 1341,451', .0115, .0070)
    g = Px(1346, 592, .056, .00205, mirror=True); it.plate('guard', M, IR, g.pts('1205,569:2 1231,532:4 1275,522:8 1318,510:13 1350,504:18 1384,510:13 1430,524:7 1470,532:4 1487,573:2 1448,551:5 1404,549:9 1376,566:17 1367,592:22 1325,592:22 1318,566:17 1303,550:9 1248,550:5'), lines=[g.pts('1205,569:2 1238,540:9 1290,535:19 1346,540:34 1404,535:18 1462,541:9 1487,573:2'), g.pts('1346,540:34 1346,585:26')], smooth=12)
    f = lambda x, z: interp([(0, .028), (.08, .0170), (.13, .0125), (.21, .0070)], abs(x)); shard(it, 'guard_glass_l', g, '1230,526 1304,540 1238,547', f, .0050); shard(it, 'guard_glass_r', g, '1398,539 1460,529 1477,560', f, .0050)
    r = .0197; pommel(it, -.288, r * 1.15); tube(it, 'grip', 'red wood', WD, [(-.238, r * .95), (-.14, r), (.054, r)]); band(it, 'collar', M, IH, .050, .0080, r * 1.08, bulge=1.10); band(it, 'ring', M, IH, -.090, .0130, r * 1.10, bulge=1.06); cords(it, .010, r, .024); cords(it, -.175, r, .030)
    it.empties.update(grip_L=(0, 0, -.18), tip=(q(1370, 10)[0], 0, 1.28)); return it


# ---- hafted: red wood, an iron grip laced over, cages of iron with glass in them ----
def cage(it, name, secs, glass, n=8, odd=True, oval=1.):
    """Turned iron whose middle rows show glass on every second face. secs start or end in a point, or stay open inside a ring."""
    m = len(secs) - 1; P = [k for k in secs]; F = []
    for i in range(m):
        for j in range(n): F.append(GL if i in glass and (j % 2 == odd or n < 7) else IR)
    it.turned(name, M, IR, P, n=n, cap=(False, False), closed=False, smooth=12, fcol=F, oval=oval)
def haft(it, zb, wrap, zt, r, foot):
    a, b = wrap; foot(it, zb, r, a); tube(it, 'wood', 'red wood', WD, [(zb + .110, r * .94), (zt, r * .94)]); tube(it, 'sleeve', M, IR, [(a, r * 1.04), (b, r * 1.04)]); band(it, 'ring_low', M, IH, a, .0100, r * 1.10, bulge=1.06); band(it, 'ring_high', M, IH, b, .0100, r * 1.10, bulge=1.06)
    m = max(2, round((b - a) / .13)); [cross(it, f'lace_{i}', 'black cord', CO, a + (b - a) * (i + .18) / m, a + (b - a) * (i + .82) / m, r * 1.05, w=.0032) for i in range(m)]
def ringed(it, z, r): band(it, f'foot_ring', M, IH, z, .0110, r * 1.12, bulge=1.10)
def foot_point(it, z, r, a): cage(it, 'foot', [(z - .020, r * .02), (z + .030, r * 1.45), (z + .052, r * 1.95), (z + .085, r * 1.40), (z + .116, r * .98)], (1, 2), n=6); ringed(it, z + .118, r)
def foot_lantern(it, z, r, a): it.turned('nub', M, IH, [(z - .012, r * .45), (z - .002, r * .85), (z + .010, r * .75)], n=8, smooth=20); cage(it, 'foot', [(z + .006, r * .8), (z + .012, r * 1.70), (z + .022, r * 1.82), (z + .070, r * 1.82), (z + .082, r * 1.55), (z + .104, r * 1.0)], (2,)); ringed(it, z + .112, r)
def foot_flare(it, z, r, a): cage(it, 'foot', [(z - .024, r * .02), (z + .004, r * .95), (z + .026, r * 2.45), (z + .040, r * 2.20), (z + .078, r * 1.30), (z + .104, r * 1.0)], (3,)); ringed(it, z + .112, r)
def hollowglass_mace():
    it = Item('hollowglass_mace', 'Hollowglass Mace'); r = .0188; haft(it, -.195, (-.058, .110), .430, r, foot_point); band(it, 'neck_a', M, IH, .420, .0110, r * 1.18, bulge=1.10); band(it, 'neck_b', M, IR, .444, .0130, r * 1.35, bulge=1.10)
    it.loft('core', G, GL, [[(x, y, z) for x, y in circle(6, k, turn=.5)] for z, k in ((.450, .022), (.512, .054), (.560, .068), (.612, .050), (.655, .014))], smooth=10)
    for i in range(6): it.plate(f'rib_{i}', M, IR, [(.012, .448, .007), (.030, .456, .007), (.046, .492, .007), (.066, .520, .006), (.068, .536, .006), (.094, .560, 0), (.070, .585, .006), (.066, .602, .006), (.044, .628, .006), (.024, .656, .007), (.008, .660, .007)], lines=[[(.030, .456, .007), (.056, .560, .0095), (.024, .656, .007)]], warp=turnz(i / 6 * TAU), smooth=14)
    it.turned('finial', M, IH, [(.652, .024), (.662, .026), (.670, .017), (.712, 0)], n=6, smooth=14); it.empties['tip'] = (0, 0, .712); return it
def two(it, zt, foot): haft(it, -.285, (-.115, .290), zt, .0193, foot); it.empties['grip_L'] = (0, 0, .18)
def hollowglass_warhammer():
    it = Item('hollowglass_warhammer', 'Hollowglass Warhammer'); two(it, .520, foot_lantern); r = .0193; cage(it, 'neck', [(.484, r * 1.05), (.488, r * 1.45), (.506, r * 1.45), (.512, r * 1.25), (.560, r * 1.75), (.572, r * 1.95), (.590, r * 1.6)], (3,)); q = Px(522, 315, .655, .00160)
    O = lambda x, y, h, c: [(x, a, .655 + b) for a, b in ((-y + c, -h), (y - c, -h), (y, -h + c), (y, h - c), (y - c, h), (-y + c, h), (-y, h - c), (-y, -h + c))]
    it.loft('face', M, IR, [O(-.222, .060, .086, .026), O(-.206, .076, .106, .032), O(-.116, .076, .106, .032), O(-.100, .062, .090, .028)], smooth=12)
    a, b = '464,352 480,319 510,305 552,301 590,281 616,277 611,298 570,318 546,337 500,346', '580,337 608,315 612,337'; A, B = q.pts(a), q.pts(b)
    it.plate('body', M, IR, q.pts('450,262:36 500,267:36 560,268:36 624,264:36 624,360:36 585,349:36 526,352:36 486,362:36 450,374:36'), lines=[*sunk(A, .046, .009, .003), *sunk(B, .046, .009, .003)], inset=(.0085, .046), regions=[([p[:2] for p in A], GL), ([p[:2] for p in B], GL)], smooth=12)
    it.turned('cap', M, IR, [(.722, .040), (.738, .046), (.750, .046), (.758, .036), (.768, .038), (.776, .028)], n=8, smooth=14); it.empties['tip'] = (0, 0, .776); return it
def hollowglass_battleaxe():
    it = Item('hollowglass_battleaxe', 'Hollowglass Battleaxe'); two(it, .560, foot_flare); q = Px(884, 330, .700, .00162, .00170); r = .0193; band(it, 'neck_a', M, IH, .572, .0120, r * 1.42, bulge=1.08); band(it, 'neck_b', M, IR, .548, .0140, r * 1.20, bulge=1.10)
    it.plate('crescent', G, GL, q.pts('807,189:0 803,213:3 805,236:6 830,272:10 872,300:10 872,330:10 846,338:10 809,344:10 782,360:8 768,378:5 771,410:3 774,477:0 743,447:0:8 716,399:0:9 704,347:0:9 705,309:0:9 713,278:0:9 731,244:0:8 760,215:0:7'), lines=[q.pts('791,226:6 758,272:12 748,335:14 758,392:10 769,436:4'), q.pts('758,272:12 713,278:0'), q.pts('748,335:14 704,347:0'), q.pts('758,272:12 800,308:14 862,314:13'), q.pts('748,335:14 800,308:14')], inset=(0., .0075), edge=GW, smooth=10)
    it.plate('frame', M, IR, q.pts('800,230:5 816,254:12 838,267:18 876,270:24 945,270:22 958,276:12 984,286:0 955,299:11 936,326:14 925,362:20 922,396:24 860,396:24 862,372:22 850,352:18 835,343:16 812,348:13 792,360:11 777,378:8 768,400:0 766,374:8 782,353:12 810,337:16 846,326:19 860,326:22 864,306:22 845,297:18 822,284:15 805,262:10'), lines=[q.pts('876,270:24 890,300:28 890,396:27')], regions=[([p[:2] for p in q.pts('956,265 956,310 1000,310 1000,265')], GL)], smooth=14)
    shard(it, 'rear_glass', q, '908,308 942,299 926,334 913,376', .0200, .0070); it.turned('cap', M, IR, [(.790, .026), (.798, .036), (.808, .036), (.816, .027), (.826, .029), (.834, .020)], n=8, smooth=14); it.empties['tip'] = (0, 0, q(0, 189)[1]); return it
def long(it, zt, foot): haft(it, -.880, (-.130, .480), zt, .0187, foot); it.empties['grip_L'] = (0, 0, .35)
def hollowglass_spear():
    it = Item('hollowglass_spear', 'Hollowglass Spear'); long(it, .745, foot_point); q = Px(1148, 338, .735, .00160, .00200); band(it, 'neck', M, IH, .722, .0130, .0187 * 1.30, bulge=1.08)
    it.plate('glass', G, GL, sym(ax(q.pts('1148,300:14 1160,262:13 1170,238:8 1181,226:0 1174,165:0:6 1161,92:0:6 1148,41:0'))), lines=[ax(q.pts('1148,300:14 1148,225:17 1148,120:11 1148,41:0')), *both(q.pts('1181,226:0 1165,205:10 1148,225:17')), q.pts('1148,170:14 1174,165:0')], inset=(0., .0065), edge=GW, smooth=10)
    it.plate('fork', M, IR, sym(ax(q.pts('1148,338:19 1172,338:19 1176,312:18 1168,290:18 1173,258:15 1188,229:6 1168,240:16 1148,270:21'))), lines=[ax(q.pts('1148,338:23 1148,310:22 1148,270:21'))], smooth=14); shard(it, 'fork_l', q, '1130,312 1138,278 1142,306 1138,316', .0190, .0040); shard(it, 'fork_r', q, '1166,312 1158,278 1154,306 1158,316', .0190, .0040)
    it.empties['tip'] = (0, 0, q(0, 41)[1]); return it
def hollowglass_polearm():
    it = Item('hollowglass_polearm', 'Hollowglass Polearm'); long(it, .715, foot_point); q = Px(1433, 340, .700, .00156, .00172); band(it, 'neck_a', M, IH, .690, .0130, .0187 * 1.42, bulge=1.08); band(it, 'neck_b', M, IR, .664, .0140, .0187 * 1.18, bulge=1.10)
    blade(it, 'head', q, '1444,14:0 1452,110:4 1459,203:9 1472,214:12 1484,213:10 1498,207:8 1490,190:0 1513,194:0:5 1538,209:0:5 1553,227:0:5 1562,246:0 1563,278:0 1549,252:4 1534,243:7 1517,238:9 1487,243:14 1467,262:18 1458,282:20 1457,340:21 1409,340:21 1404,300:20 1403,284:14 1389,283:6 1367,298:0 1381,247:0:7 1388,200:0:8 1394,153:0:8 1419,75:0:6', [('1444,14:0 1442,90:6 1438,180:9 1434,225:12 1412,244:11 1399,262:9 1389,283:6', 12.5, (1405, 190))], ['1446,0 1442,90 1438,180 1434,225 1412,244 1399,262 1388,284 1362,305 1370,200 1410,60', '1484,180 1498,207 1520,216 1538,230 1549,252 1564,290 1580,280 1560,200'], ['1438,62:7 1420,150:13 1410,215:13.5 1388,270:8', '1420,150:13 1394,153:0', '1498,207:8 1520,216:9 1538,230:7 1549,252:4', '1434,340:26 1434,268:23 1452,232:17'])
    shard(it, 'neck_l', q, '1409,288 1419,282 1422,330 1413,332', .0205, .0045); shard(it, 'neck_r', q, '1441,268 1455,254 1449,300 1441,328', .0205, .0045); it.empties['tip'] = (q(1444, 14)[0], 0, q(0, 14)[1]); return it


# ---- crossbow, shield, tools ----
def hollowglass_crossbow():
    it = Item('hollowglass_crossbow', 'Hollowglass Crossbow'); Z = .076; X = -.500; B = lambda x, w, a, b: [(x, y * w, a + (b - a) * v) for y, v in ((-.6, 0), (.6, 0), (1, .22), (1, .82), (.7, 1), (-.7, 1), (-1, .82), (-1, .22))]
    it.loft('stock', 'red wood', WD, [B(-.480, .018, .044, .086), B(-.30, .021, .036, .088), B(-.15, .024, .026, .088), B(-.04, .021, .026, .082), B(.030, .018, .034, .078), B(.080, .021, .002, .080), B(.100, .020, -.002, .074)], smooth=20); pistol(it, 'red wood', WD)
    box(it, 'rail', M, IR, -.560, -.070, .0125, .082, .098, .003); box(it, 'lock', M, IH, -.150, -.092, .021, .088, .110, .005); it.plate('lever', M, IH, [(-.088, .094, .005), (-.020, .102, .004), (-.018, .110, .004), (-.088, .104, .005)], smooth=20)
    q = Px(0, 0, 0, .001)
    for sy in (-1, 1): P = [(-.262, .040), (-.236, .078), (-.096, .080), (-.074, .062), (-.100, .034), (-.226, .026)]; F = [(i, (i + 1) % 6, (i + 1) % 6 + 6, i + 6) for i in range(6)] + [tuple(range(6, 12)), tuple(range(5, -1, -1))]; it.part('plate_' + 'fxb'[sy + 1], M, IR, [(x, sy * .018, z) for x, z in P] + [(-.168 + (x + .168) * .94, sy * .0285, .054 + (z - .054) * .86) for x, z in P], F if sy < 0 else [f[::-1] for f in F], smooth=12)
    shard(it, 'side_glass', q, '-238,-46 -214,-70 -112,-72 -94,-60 -128,-42 -208,-36', .0275, .0085)
    it.rod('trigger_guard', M, IR, [(-.096, 0, .036), (-.086, 0, -.006), (-.046, 0, -.014), (-.022, 0, .010)], lambda i, t: [(a * .005, b * .0075) for a, b in ((1, 0), (0, 1), (-1, 0), (0, -1))], smooth=20); it.loft('cord_stock', 'black cord', CO, [[(x, a, b + .047 - (x - .04) * .3) for a, b in circle(8, .0225 * k, .0375 * k)] for x, k in ((.020, .92), (.038, 1.04), (.056, .94))], cap=(False, False), closed=False, smooth=30)
    box(it, 'bow_block', M, IH, X - .036, X + .032, .034, .046, .108, .007); it.loft('nose', M, IR, [[(x, a, .076 + b) for a, b in circle(6, k)] for x, k in ((-.652, .010), (-.646, .014), (-.580, .024), (-.528, .028))], smooth=14)
    for sy in (-1, 1):      # one limb is glass, the other iron
        n = 'lxr'[sy + 1]; g = sy > 0; P = [(X - .002, .020), (X - .010, .100), (X + .010, .185), (X + .038, .250), (X + .070, .318)]; H = (.031, .033, .026, .018, .009); T = (.017, .018, .015, .0115, .007)
        it.rod('limb_' + n, G if g else M, GL if g else IR, [(x, sy * y, Z) for x, y in P], lambda i, t: [(a * H[i], b * T[i]) for a, b in ((1, 0), (.3, 1), (-.8, .55), (-.8, -.55), (.3, -1))], up=(0, 0, 1), smooth=10)
        for j, (x, y, a, b) in enumerate(((X - .004, .052, .0355, .0215), (X + .062, .302, .0165, .0125))): it.rod(f'cord_{n}{j}', 'black cord', CO, [(x, sy * (y + d), Z) for d in (-.016, 0, .016)], lambda i, t: [(u * (a, a * 1.08, a)[i], v * (b, b * 1.12, b)[i]) for u, v in circle(6, 1, turn=0)], up=(0, 0, 1), cap=(False, False), closed=False, smooth=40)
    string(it, X + .078, .302, Z); it.empties.update(grip_L=(-.27, 0, .055), tip=(-.652, 0, Z)); return it
def hollowglass_shield():
    it = Item('hollowglass_shield', 'Hollowglass Shield'); q = Px(420, 610, 0, .00160, .00138); W = dish(.060, .30, .50); g = q.pts('284,516 338,492 350,476 410,464 440,420 480,388 522,394 572,420 566,480 597,545 575,592 528,705 440,775 413,850 392,800 376,705 328,662 291,625')
    it.plate('frame', M, IR, q.pts('484,331:4 534,375:4 596,401:4 594,466:4 607,520:4 628,548:0 606,591:4 577,667:4 549,761:4 499,779:4 468,827:4 438,864:4 413,908:0 385,875:4 343,812:4 326,800:4 320,784:4 286,741:4 256,675:4 232,627:4 236,606:4 234,546:4 212,509:0 238,468:4 259,405:4 333,407:4 381,397:4 431,371:4'), lines=[*sunk(g, .0145, -.0070, .004), q.pts('500,424:24 436,520:31 402,640:30 412,790:23'), q.pts('436,520:31 545,556:28'), q.pts('402,640:30 505,672:26'), q.pts('436,520:31 316,540:24')], inset=(.0110, .0130), edge=IH, regions=[([p[:2] for p in g], GL)], warp=W, smooth=12)
    it.plate('glass', G, GL, [(x, z, .0225) for x, z in (p[:2] for p in g)], lines=[q.pts(l) for l in ('480,388:22.5 486,470:44 462,575:62 500,650:46 440,775:22.5', '350,476:22.5 486,470:44 572,420:22.5', '462,575:62 597,545:22.5', '500,650:46 528,705:22.5', '500,650:46 575,592:22.5', '462,575:62 400,610:50 404,700:40 413,850:22.5', '404,700:40 440,775:22.5', '350,476:22.5 384,530:48 400,610:50', '384,530:48 486,470:44', '350,476:22.5 372,535:30 384,612:32 390,700:28 392,800:22.5', '372,535:30 284,516:22.5', '384,612:32 291,625:22.5', '390,700:28 376,705:22.5')], warp=W, smooth=5)
    for n, t in (('a', '284,664 310,674 347,716 343,762 300,718'), ('b', '360,750 376,772 378,806 362,784')):
        P = [p[:2] for p in q.pts(t)][::-1]; A = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1])); P = P if A > 0 else P[::-1]; k = len(P); cx, cz = sum(p[0] for p in P) / k, sum(p[1] for p in P) / k; it.part('shard_' + n, G, GL, [W(x, -.010, z) for x, z in P] + [W(cx, -.026, cz)], [(i, (i + 1) % k, k) for i in range(k)] + [tuple(range(k))[::-1]], smooth=8)
    for i, (x, y) in enumerate(((478, 366), (250, 524), (594, 512), (560, 674), (414, 872))): c = W(q(x, y)[0], -.013, q(x, y)[1]); s = .009; it.part(f'stud_{i}', M, IH, [(c[0] + a * s, c[1] + .004, c[2] + b * s) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [(c[0] + a * s * .6, c[1] - .008, c[2] + b * s * .6) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(j, (j + 1) % 4, (j + 1) % 4 + 4, j + 4) for j in range(4)] + [(4, 5, 6, 7), (3, 2, 1, 0)], smooth=8)
    it.arm_fittings('dark leather', '#33261f', wider=.018); return it
def tool(it, zb, zt, r, sway, ring, laces):
    X = lambda z: sway * math.sin((z / (zt - zb)) * math.pi * 1.5); it.loft('haft', 'red wood', WD, [[(X(z) + a, b, z) for a, b in circle(8, r * k, r * k * .95)] for z, k in [(zb + .02 + (zt - zb - .02) * i / 6, 1.03 - .07 * math.sin(math.pi * i / 6)) for i in range(7)]], smooth=60)
    c = X(zb + .03); it.turned('foot', M, IR, [(zb - .006, r * .9, c), (zb + .014, r * 1.62, c), (zb + .044, r * 1.42, c), (zb + .050, r * 1.05, c)], n=7, smooth=12); band(it, 'ring', M, IH, ring, .0150, r * 1.10, bulge=1.05, x=X(ring)); stud(it, 'ring_stud', X(ring), ring, r * 1.16)
    for z in laces: 
        for i in (0, 1): helix(it, f'cord_{round(z * 1000)}_{i}', 'black cord', CO, r * .98, z - .018, z + .018, i * math.pi, .85 if i else -.85, .0034, .0028, n=6, x=X)
def hollowglass_hatchet():
    it = Item('hollowglass_hatchet', 'Hollowglass Hatchet'); tool(it, -.150, .400, .0193, .006, .285, (.205, .085, -.075)); q = Px(1031, 290, .455, .00112, .00108); g = q.pts('878,208 902,215 966,225 1006,240 998,275 962,300 942,328 905,342 882,351 866,310 865,260')
    it.plate('head', M, IR, q.pts('863,176:0 902,203:6 940,214:9 980,214:17 1015,211:23 1075,213:23 1111,232:22 1111,318:22 1086,330:22 1066,352:21 1060,370:21 987,368:21 984,344:19 966,337:12 940,344:9 899,357:6 857,395:0 836,336:0 832,269:0 841,225:0'), lines=sunk(g, lambda x, z: interp([(-.19, .0080), (-.10, .0110), (-.02, .0190)], x), -.0050, .003) + [q.pts('863,176:0 878,208:8'), q.pts('857,395:0 882,351:8'), q.pts('905,240:15 925,285:17 965,262:20')], regions=[([p[:2] for p in g], GL), ([p[:2] for p in q.pts('863,170 878,208 865,260 866,310 882,351 857,402 815,340 815,240')], ST)], smooth=12)
    shard(it, 'shard_a', q, '1048,278 1066,250 1103,238 1088,272', .0220, .0060); shard(it, 'shard_b', q, '1018,335 1038,296 1078,288 1062,314', .0215, .0060); it.turned('cap', 'red wood', WD, [(q(0, 216)[1], .021), (q(0, 200)[1], .022), (q(0, 192)[1], .017)], n=8, smooth=30); it.empties['tip'] = (0, 0, q(0, 192)[1]); return it
def hollowglass_pickaxe():
    it = Item('hollowglass_pickaxe', 'Hollowglass Pickaxe'); tool(it, -.230, .420, .0197, .004, .215, (.300, .120, -.080)); q = Px(1392, 122, .480, .00100, .00098); H = '1450,90:18 1466,122:19 1480,155:14'; L = seam(q, '1452,91:16 1468,122:17 1480,155:14', 20, (1540, 125))
    it.plate('head', M, IR, sym(ax(q.pts('1392,222:23 1434,222:23 1436,182:23 1448,166:20 1480,155:14 1515,156:9:0 1560,161:6 1643,181:0 1600,142:3 1560,117:5 1520,101:10 1452,91:16 1440,86:21 1392,83:23'))), lines=[l for m in L for l in both(m)] + [ax(q.pts('1392,222:27 1392,150:29 1392,83:23')), *both(q.pts('1520,120:15 1580,143:8 1643,181:0')), *both(q.pts('1520,120:15 1520,101:10'))], regions=[([p[:2] for p in q.pts('1452,80 1468,122 1480,170 1660,200 1660,60')], GL), (mir([p[:2] for p in q.pts('1452,80 1468,122 1480,170 1660,200 1660,60')]), GL)], smooth=12)
    stud(it, 'stud_a', 0, q(0, 120)[1], .0270, .0100); stud(it, 'stud_b', 0, q(0, 178)[1], .0270, .0095); it.turned('cap', 'red wood', WD, [(q(0, 90)[1], .0220), (q(0, 62)[1], .0245), (q(0, 53)[1], .0190)], n=8, smooth=30); it.empties['tip'] = (0, 0, q(0, 53)[1]); return it
ITEMS = [hollowglass_dagger, hollowglass_sword, hollowglass_curved_sword, hollowglass_greatsword, hollowglass_mace, hollowglass_warhammer, hollowglass_battleaxe, hollowglass_spear, hollowglass_polearm, hollowglass_crossbow, hollowglass_shield, hollowglass_hatchet, hollowglass_pickaxe]
