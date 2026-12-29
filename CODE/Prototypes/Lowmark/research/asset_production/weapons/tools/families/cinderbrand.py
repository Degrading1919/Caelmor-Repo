# Cinderbrand: dark burnt iron drawn into hooks, sunk panels between thin ribs, one square brand per piece, pale hide on charred wood.
from families.common import *
from families.ashsteel import strap as leather, studs
CI, CH, CD, BR, WD, HD, HL, WI = '#4b4449', '#8b7e80', '#2f2a2e', '#a4432e', '#45342a', '#a18b74', '#7c6753', '#5f565a'
M, W_, H_ = 'cinderbrand', 'charred wood', 'pale hide'
def strap(it, *a, **k): leather(it, *a, **k); it.parts[-1].update(mat=H_, col=HL)
def brand(it, name, x, z, s, y, inner=.48, h=.0028, sides=(-1, 1), warp=None):
    """The square brand: a raised frame of baked red round a dark hole."""
    for sy in sides:
        S = ((-1, -1), (1, -1), (1, 1), (-1, 1)); R = [[(x + a * s * k, sy * (y + d), z + b * s * k) for a, b in S] for k, d in ((1.06, -.003), (1, h), (inner, h), (inner, -.003))]; R = [[warp(*p) for p in q] for q in R] if warp else R
        v = [p for q in R for p in q] ; f = [(4 * k + i, 4 * k + (i + 1) % 4, 4 * k + 4 + (i + 1) % 4, 4 * k + 4 + i) for k in range(3) for i in range(4)] + [(12, 13, 14, 15), (3, 2, 1, 0)]; it.part(f'{name}_{"fxb"[sy + 1]}', 'baked brand', BR, v, f if sy < 0 else [g[::-1] for g in f], smooth=10, fcol=[BR] * 12 + [CD, CD])
def pan(q, text, h, d=.004, mirrored=False):
    """Sunk dark panel: its two lines and its color region; mirrored makes the whole from the right half."""
    P = q.pts(text); P = sym(ax(P)) if mirrored else P; return sunk(P, h, d, .0026), ([p[:2] for p in P], CD)
def head(it, name, q, rim, arc=None, light=None, pans=(), lines=(), col=CI, **k):
    N = [pan(q, *p) for p in pans]; return it.plate(name, M, col, q.pts(rim), lines=[l for n in N for l in n[0]] + ([q.pts(arc)] if arc else []) + [q.pts(l) for l in lines], regions=[n[1] for n in N] + ([([p[:2] for p in q.pts(light)], CH)] if light else []), smooth=k.pop('smooth', 18), **k)
def blade(it, q, rim, pans, lines=(), h=.0085, w=.0090):
    """Mirrored blade: bright ground edges, sunk fuller."""
    N = [pan(q, *p) for p in pans]; N += [([[(-a, *b) for a, *b in l] for l in n[0]], ([(-x, z) for x, z in n[1][0]], CD)) for n, p in zip(N, pans) if len(p) < 4]
    return it.plate('blade', M, CI, sym(ax([(*p[:3], 0 if p[2] else w) for p in q.pts(rim)])), lines=[l for n in N for l in n[0]] + [q.pts(l) for l in lines], inset=(0., h), edge=CH, regions=[n[1] for n in N], smooth=14)
def hook_pommel(it, z, r, k=1.):
    band(it, 'low_ring', M, WI, z, .0085 * k, r * 1.30, bulge=1.05); studs(it, 'low_stud', [(0, s * r * 1.30, z) for s in (-1, 1)], .0048); P = [(0, .002, .0165), (.004, -.010, .0155), (.013, -.022, .0125), (.025, -.029, .0095), (.036, -.026, .0065), (.042, -.016, .0038), (.039, -.006, 0)]; vine(it, 'pommel_hook', M, CI, [(x * k, 0, z - .006 + b * k, c * k) for x, b, c in P], flat=.95, n=6)
def wire(it, name, r, a, b, turns): helix(it, name, 'dark wire', '#2a2423', r, a, b, math.pi, turns, .0026, .0026, n=max(6, round(9 * turns)))
def hilt(it, zt, zb, r=.0186, k=1., hide=False):
    hook_pommel(it, zb, r, k); tube(it, 'grip', H_ if hide else W_, HD if hide else WD, [(zb, r * .95), ((zb + zt) / 2, r * 1.02), (zt, r * .95)]); band(it, 'high_ring', M, WI, zt, .0085, r * 1.32, bulge=1.05); studs(it, 'high_stud', [(0, s * r * 1.32, zt) for s in (-1, 1)], .0048); wire(it, 'wire', r, zb + .014, zt - .012, 1.6)
GUARD = '600,656:15 617,651:14 632,626:12 652,614:9 664,622:6 670,655:0 684,632:4 686,612:5 679,598:4 660,586:0 667,600:5 655,606:8 638,603:10 625,592:15 622,577:17 600,577:18'
def guard(it, ox, k=.00140, z=.054):
    q = Px(600, 655, z, .00096, k); it.plate('guard', M, CI, sym(ax(q.pts(GUARD))), lines=[*both(q.pts('600,626:21 625,612:17 655,609:9')), *both(q.pts('655,609:9 676,612:7'))], smooth=20); brand(it, 'brand', 0, q(0, 600)[1], .0125, .0205)

def cinderbrand_dagger():
    it = Item('cinderbrand_dagger', 'Cinderbrand Dagger'); q = Px(279.5, 640, .108, .001178, .00140)
    blade(it, q, '279.5,642:11 296,642:11 297,623:8 308,615:0 301,577:0 298,512:0 279.5,426:0', [('279.5,626 289,618 288,580 288,520 279.5,496', .0085, .0038, True)], ['279.5,496:8.5 279.5,426:0'], h=.0072, w=.0072); guard(it, 0, .00110); hilt(it, .054, -.057, .0180, .82, True); it.empties['tip'] = (0, 0, q(0, 426)[1]); return it
def cinderbrand_sword():
    it = Item('cinderbrand_sword', 'Cinderbrand Sword'); q = Px(600, 592, .118, .001418, .00150)
    blade(it, q, '600,594:13 620,594:13 621,579:9 639,566:0 628,520:0 623,464:0 622,300:0 626,220:0 600,97:0', [('600,576 612,568 609.5,500 609.5,240 600,206', .0098, .0045, True)], ['600,206:9.8 600,97:0']); guard(it, 0); hilt(it, .054, -.080); it.empties['tip'] = (0, 0, q(0, 97)[1]); return it
def cinderbrand_curved_sword():
    it = Item('cinderbrand_curved_sword', 'Cinderbrand Curved Sword'); q = Px(962, 590, .118, .001415, .00145, mirror=True); S = pan(q, '1021,292 1030,318 1014,410 985,500 968,543 953,558 957,510 964,478 988,415 1008,345', .0095, .0045)
    it.plate('blade', M, CI, q.pts('932,592:12 934,570:11 940,545:9 937,516:6 923,503:0 944,476:4 966,436:4 992,372:4 1010,300:4 1018,230:4 1013,155:3 997,94:0 1024,130:0 1045,182:0 1057,245:0 1055,306:0 1042,400:0 1022,466:0 1000,535:0 992,592:10'), lines=[*S[0], q.pts('997,94:0 1022,145:6 1036,190:8 1044,245:8.5 1043,306:8.5 1030,398:8.5 1008,464:9 985,540:10 978,575:12')], regions=[S[1], ([p[:2] for p in q.pts('997,90 1022,145 1036,190 1044,245 1043,306 1030,398 1008,464 985,540 978,595 1010,595 1070,300 1050,150')], CH)], smooth=16)
    guard(it, 0); hilt(it, .054, -.080, hide=True); it.empties['tip'] = (q(997, 94)[0], 0, q(0, 94)[1]); return it
def cinderbrand_greatsword():
    it = Item('cinderbrand_greatsword', 'Cinderbrand Greatsword'); q = Px(1369, 455, .196, .002436, .00192)
    blade(it, q, '1369,457:19 1396,457:19 1397,442:15 1412,430:8 1434,426:0 1420,391:0 1410,334:0 1407,250:0 1407,104:0 1395,55:0 1369,10:0', [('1374,104 1388,124 1388,300 1404,406 1385,384 1374,352', .0125, .0055), ('1369,449 1387,443 1390,414 1369,384', .0145, .0055, True)], ['1369,352:15 1369,104:13.5 1369,10:0'], h=.0115, w=.0125)
    g = Px(1369, 550, .056, .00150, .00192); it.plate('guard', M, CI, sym(ax(g.pts('1369,538:21 1388,520:20 1408,504:17 1440,497:13 1460,501:10 1468,514:7 1466,547:0 1484,522:5 1490,498:6 1480,472:4 1452,451:0 1462,470:6 1455,478:9 1430,482:12 1405,474:18 1397,457:21 1369,457:22'))), lines=[*both(g.pts('1369,512:26 1405,492:21 1445,488:13 1476,494:8'))], smooth=20); brand(it, 'brand', 0, g(0, 486)[1], .0205, .0245, h=.0035)
    r = .0193; hook_pommel(it, -.236, r, 1.12); tube(it, 'grip', W_, WD, [(-.236, r * .97), (.056, r)]); [band(it, n, M, WI, z, h, r * 1.34, bulge=1.05) for n, z, h in (('collar', .062, .0100), ('mid_ring', -.092, .0115))]; studs(it, 'stud', [(0, s * r * 1.34, z) for s in (-1, 1) for z in (.062, -.092)], .0056); wire(it, 'wire_a', r, -.074, .046, 1.4); wire(it, 'wire_b', r, -.218, -.108, 1.4)
    it.empties.update(grip_L=(0, 0, -.18), tip=(0, 0, q(0, 10)[1])); return it


# ---- hafted: charred wood, hide bound where the hands sit, a branded collar between them, a shackle under the head, a clawed foot ----
def bind(it, name, r, a, b, n=1):
    tube(it, name, H_, HD, [(a, r * 1.05), (b, r * 1.05)]); h = (b - a) / n; [strap(it, f'{name}_{i}', r * 1.04, a + .012 + h * i, a + h * (i + 1) - .012, .0095, .5 + 4 * (i % 2)) for i in range(n)]; [strap_ring(it, f'{name}_cord{i}', r, z) for i, z in enumerate((a, b))]
def strap_ring(it, name, r, z): band(it, name, 'dark wire', '#2a2423', z, .0055, r * 1.08, bulge=1.10)
def haft(it, z, binds, mid, zt, r):
    """z: top of the foot. binds: hide spans. mid: height of the branded collar. zt: under side of the head."""
    it.turned('foot', M, CI, [(z - .062, 0), (z - .030, r * .62), (z - .026, r * 1.12), (z - .010, r * 1.30), (z + .002, r * 1.10)], n=8, smooth=20); vine(it, 'claw', M, CH, [(r * .55, 0, z - .014, .0110), (r * 1.25, 0, z - .017, .0095), (r * 1.62, 0, z - .030, .0055), (r * 1.50, 0, z - .046, 0)], n=5); band(it, 'foot_ring', M, WI, z + .008, .0095, r * 1.40, bulge=1.04)
    tube(it, 'wood', W_, WD, [(z, r * .95), (zt, r * .95)]); [bind(it, f'hide{i}', r, a, b) for i, (a, b) in enumerate(binds)]; band(it, 'mid_collar', M, CI, mid, .0165, r * 1.20, bulge=1.04); brand(it, 'mid_brand', 0, mid, .0082, r * 1.24 * .924, h=.0018)
    band(it, 'shackle_ring', M, WI, zt - .013, .0125, r * 1.62, bulge=1.05); y = -r * 1.70; it.rod('shackle', M, CH, [(-.0085, y, zt - .010), (-.0095, y - .005, zt - .030), (0, y - .005, zt - .042), (.0095, y - .005, zt - .030), (.0085, y, zt - .010)], lambda i, t: [(a * .0034, b * .0034) for a, b in circle(4, 1)], up=(0, -1, 0), smooth=50)
def cinderbrand_mace():
    it = Item('cinderbrand_mace', 'Cinderbrand Mace'); r = .0188; haft(it, -.133, [(-.056, .056), (.200, .295)], .128, .476, r)
    it.loft('core', M, CD, [[(x, y, z) for x, y in circle(6, k, turn=0)] for z, k in ((.456, .027), (.500, .040), (.552, .076), (.602, .078), (.644, .038))], smooth=12)
    for i in range(6): it.plate(f'claw_{i}', M, CI, [(.012, .455, .013), (.032, .457, .013), (.046, .500, .012), (.068, .537, .011), (.090, .540, .008), (.110, .498, 0), (.130, .548, 0), (.131, .588, 0), (.119, .632, 0), (.102, .618, .005), (.074, .638, .009), (.040, .650, .012), (.012, .652, .013)], lines=[[(.032, .457, .013), (.074, .582, .0165), (.040, .650, .012)], [(.074, .582, .0165), (.108, .580, .0100), (.110, .498, 0)], [(.108, .580, .0100), (.119, .632, 0)]], regions=[([(.108, .580), (.110, .490), (.14, .53), (.14, .60), (.119, .640)], CH)], warp=turnz(i / 6 * TAU), smooth=18)      # the claws swing outward before they turn down
    brand(it, 'brand', 0, .578, .0155, .077 * .866 + .001); it.turned('spike', M, CI, [(.640, .040), (.650, .032), (.658, .018), (.666, .0135), (.712, 0)], n=8, smooth=30, fcol=[CI] * 24 + [CH] * 8 + [CI]); it.empties['tip'] = (0, 0, .712); return it
def two(it, zt): haft(it, -.215, [(-.056, .052), (.128, .236)], .090, zt, .0193); it.empties['grip_L'] = (0, 0, .18)
def column(it, z0, z1, tip, k=1.): it.turned('column', M, CI, [(z0, .034 * k), (z0 + .012, .030 * k), (z1 - .014, .030 * k), (z1, .035 * k), (z1 + .008, .024 * k), (z1 + .018, .0145 * k), (tip, 0)], n=8, smooth=24, fcol=[CI] * 40 + [CH] * 8 + [CI])
def cinderbrand_warhammer():
    it = Item('cinderbrand_warhammer', 'Cinderbrand Warhammer'); two(it, .588); q = Px(518, 360, .650, .00160, .00160); X = lambda x: q(x, 0)[0]; Z = lambda y: q(0, y)[1]
    O = lambda x, y, a, b, c: [(x, u, v) for u, v in ((-y + c, a), (y - c, a), (y, a + c), (y, b - c), (y - c, b), (-y + c, b), (-y, b - c), (-y, a + c))]
    it.loft('face', M, CI, [O(X(389), .064, Z(410), Z(312), .012), O(X(398), .078, Z(420), Z(302), .012), O(X(456), .066, Z(406), Z(314), .010), O(X(470), .050, Z(396), Z(324), .010)], smooth=12, fcol=[CH] * 8 + [CI] * 16 + [CH, CI]); brand(it, 'brand', X(430), Z(360), .0235, .0705, h=.0035)
    box(it, 'neck', M, CI, X(464), X(520), .036, Z(388), Z(330), .009); column(it, Z(402), Z(322), Z(266), 1.15)
    head(it, 'hook', q, '520,394:26 520,326:26 556,326:18 570,320:12 563,305:0 598,312:5 622,340:4 634,380:0 622,416:0 617,388:4 603,370:8 580,364:13 560,382:18 545,394:22', lines=['520,358:32 575,342:19 610,350:11 622,416:0'])
    it.empties['tip'] = (0, 0, Z(266)); return it
def cinderbrand_battleaxe():
    it = Item('cinderbrand_battleaxe', 'Cinderbrand Battleaxe'); two(it, .588); q = Px(862, 362, .655, .00168, .00176); Z = lambda y: q(0, y)[1]
    head(it, 'blade', q, '776,270:0 772,300:5 792,325:9 846,332:16 862,332:16 862,394:16 820,394:13 790,402:9 766,426:6 760,462:4 773,514:0 743,480:0 722,440:0 716,385:0 725,340:0 747,300:0', '776,270:0 760,305:7 747,340:9 742,385:10 746,425:8 756,466:5 773,514:0', '776,270 760,305 747,340 742,385 746,425 756,466 773,514 700,500 700,270', [('838,342 838,384 800,386 770,404 757,418 754,385 758,345 772,318 800,336', .0125)])
    brand(it, 'brand', q(804, 0)[0], Z(364), .0195, .0095, h=.0040); column(it, Z(404), Z(322), Z(276), 1.1); head(it, 'hook', q, '866,392:18 866,338:18 896,342:13 908,335:8 901,321:0 926,328:4 942,352:3 946,398:0 936,377:3 918,367:7 900,372:12 888,388:16', lines=['866,364:24 905,352:13 930,356:7 946,398:0'])
    it.empties['tip'] = (0, 0, Z(276)); return it
def long(it, zt): haft(it, -.815, [(-.058, .058), (.292, .408)], .175, zt, .0187); it.empties['grip_L'] = (0, 0, .35)
def cinderbrand_spear():
    it = Item('cinderbrand_spear', 'Cinderbrand Spear'); long(it, .742); q = Px(1130, 292, .738, .00180, .00185)
    it.plate('head', M, CI, sym(ax(q.pts('1130,293:18 1143,293:18 1147,272:15 1158,277:8 1171,298:0 1168,275:0 1155,257:9 1152,243:12 1160,229:8 1175,219:0 1160,150:0 1130,47:0'))), lines=[ax(q.pts('1130,293:21 1130,212:20 1130,120:13 1130,47:0')), *both(q.pts('1175,219:0 1151,205:12 1138,125:8.5 1130,47:0'))], regions=[(p, CH) for p in both([p[:2] for p in q.pts('1175,219 1151,205 1138,125 1130,47 1190,100')])], smooth=16); brand(it, 'brand', 0, q(0, 238)[1], .0125, .0200); it.empties['tip'] = (0, 0, q(0, 47)[1]); return it
def cinderbrand_polearm():
    it = Item('cinderbrand_polearm', 'Cinderbrand Polearm'); long(it, .728); q = Px(1461, 265, .724, .00186, .00178); Z = lambda y: q(0, y)[1]
    head(it, 'blade', q, '1369,96:0 1366,130:5 1385,155:9 1422,167:13 1461,167:17 1461,232:17 1435,233:14 1395,240:10 1365,262:7 1351,295:4 1352,362:0 1328,325:0 1311,270:0 1306,215:0 1313,165:0 1335,122:0', '1369,96:0 1350,140:6 1337,180:8.5 1333,220:9 1336,270:8 1342,315:5 1352,362:0', '1369,96 1350,140 1337,180 1333,220 1336,270 1342,315 1352,362 1290,340 1290,100', [('1410,176 1410,226 1370,240 1349,262 1345,220 1350,184 1363,152 1378,170', .0115)])
    head(it, 'hook', q, '1461,230:18 1461,186:18 1500,188:13 1513,180:8 1508,157:0 1540,170:4 1562,197:3 1572,245:0 1560,221:3 1537,209:7 1515,209:11 1497,221:14', lines=['1461,208:23 1512,194:13 1546,195:7 1572,245:0'])
    it.turned('column', M, CI, [(Z(268), .029), (Z(262), .026), (Z(166), .025), (Z(160), .029), (Z(152), .020)], n=8, smooth=24); brand(it, 'brand', q(1446, 0)[0], Z(203), .0240, .0240, h=.0035)
    it.plate('spike', M, CI, sym(ax(q.pts('1461,162:14 1473,162:14 1474,130:10 1480,116:8 1494,125:0 1478,88:0 1461,5:0'))), lines=[ax(q.pts('1461,162:17 1461,100:14 1461,5:0')), *both(q.pts('1494,125:0 1461,100:14'))], smooth=16); it.empties['tip'] = (0, 0, Z(5)); return it


# ---- crossbow, shield, tools ----
def cinderbrand_crossbow():
    it = Item('cinderbrand_crossbow', 'Cinderbrand Crossbow'); Z = .076; X = -.500; B = lambda x, w, a, b: [(x, y * w, a + (b - a) * v) for y, v in ((-.6, 0), (.6, 0), (1, .22), (1, .82), (.7, 1), (-.7, 1), (-1, .82), (-1, .22))]
    it.loft('stock', W_, '#5d3c29', [B(-.480, .018, .046, .086), B(-.24, .021, .040, .088), B(-.08, .023, .032, .088), B(-.02, .019, .040, .082), B(.040, .020, .020, .078), B(.086, .022, -.004, .080)], smooth=24); pistol(it, H_, HD); box(it, 'grip_foot', M, CI, -.010, .034, .0185, -.094, -.080, .004); strap(it, 'grip_wrap', .0182, -.062, -.018, .009, .5); it.parts[-1]['v'] = [v + Vector((.004 - v.z * .09, 0, 0)) for v in it.parts[-1]['v']]
    box(it, 'butt', M, CI, .080, .102, .028, -.014, .090, .006); studs(it, 'butt_stud', [(.091, s * .028, z) for s in (-1, 1) for z in (.010, .066)], .0042)
    for v in it.parts[-4:]: v['v'] = [Vector((.091 + (p.x - .091) * .5, p.y, p.z)) for p in v['v']]
    q = Px(0, 0, 0, .001); P = '-262,-66:26 -224,-96:26 -90,-98:26 -62,-84:26 -96,-34:26 -204,-28:26'; it.plate('lock', M, CI, q.pts(P), inset=(.006, .029), edge=CH, smooth=12); brand(it, 'brand', -.150, .062, .0165, .0288, h=.0032)
    box(it, 'rail', M, WI, -.560, -.090, .0120, .082, .099, .003); it.plate('sight', M, CH, [(-.168, .098, .006), (-.108, .098, .006), (-.108, .106, .005), (-.116, .134, 0), (-.134, .114, .005), (-.166, .108, .006)], smooth=20)
    it.rod('trigger_guard', M, WI, [(-.094, 0, .036), (-.092, 0, .002), (-.070, 0, -.014), (-.040, 0, -.010), (-.022, 0, .014)], lambda i, t: [(a * .0048, b * .0075) for a, b in ((1, 0), (0, 1), (-1, 0), (0, -1))], smooth=40)
    box(it, 'bow_block', M, CI, X - .040, X + .030, .034, .044, .108, .007); it.loft('nose', M, CH, [[(-.538, a, .076 + b) for a, b in circle(6, .026)], [(-.572, a, .076 + b) for a, b in circle(6, .017)], [(-.655, 0, .076)]], smooth=14); studs(it, 'block_stud', [(X - .005, s * .034, z) for s in (-1, 1) for z in (.058, .094)], .0045)
    for sy in (-1, 1):
        n = 'lxr'[sy + 1]; P = [(X, .022), (X - .014, .095), (X - .002, .175), (X + .030, .245), (X + .076, .305), (X + .090, .326)]; H = (.030, .034, .030, .021, .013, .010); T = (.016, .0175, .0155, .0125, .010, .009)
        it.rod('limb_' + n, M, CI, [(x, sy * y, Z) for x, y in P], lambda i, t: [(a * H[i], b * T[i]) for a, b in ((1, 0), (.35, 1), (-.75, .7), (-1, 0), (-.75, -.7), (.35, -1))], up=(0, 0, 1), smooth=16, fcol=[c for k in range(5) for c in ([CH, CI, CI, CI, CI, CH] if k < 4 else [CI] * 6)] + [CI, CI])
        it.rod('tie_' + n, H_, HD, [(x, sy * y, Z) for x, y in ((X + .036, .253), (X + .052, .273), (X + .068, .295))], lambda i, t: [(u * (.0225, .0205, .0175)[i], v * (.0150, .0145, .0128)[i]) for u, v in circle(6, 1, turn=0)], up=(0, 0, 1), cap=(False, False), closed=False, smooth=40)
    string(it, X + .084, .312, Z); it.empties.update(grip_L=(-.27, 0, .055), tip=(-.655, 0, Z)); return it
def cinderbrand_shield():
    it = Item('cinderbrand_shield', 'Cinderbrand Shield'); q = Px(474, 600, 0, .00152, .00164); W = dish(.060, .32, .55)
    rim = '474,812:9 506,812:9 514,788:9 565,690:9 594,605:9 606,545:9 609,485:9 615,455:8 626,460:6 638,488:0 642,440:3 625,402:5 604,378:4 580,362:0 589,385:5 588,402:7 577,414:8 553,416:9 530,398:9 528,372:9 474,372:9'
    A, B_ = ('574,444 574,510 540,486 524,452 516,424 546,434', .0215, .0110), ('491,776 512,612 524,566 545,546 588,536 578,600 552,682', .0215, .0110); N = [pan(q, *t) for t in (A, B_)]; N += [([mir(l) for l in n[0]], (mir(n[1][0]), CD)) for n in N]
    it.plate('body', M, CI, sym(ax(q.pts(rim))), lines=[l for n in N for l in n[0]] + [ax(q.pts('474,800:24 474,520:30 474,390:26')), *both(q.pts('578,524:21.5 606,545:9')), *both(q.pts('553,416:9 604,424:13 638,488:0'))], inset=None, regions=[n[1] for n in N], warp=W, smooth=16)
    c = lambda x, y, d=0: W(q(x, 0)[0], -d, q(0, y)[1]); y0 = c(474, 370)[1]
    def wbox(n, x0, x1, za, zb, d, col, cut=.006):
        p = it.plate(n, M, col, [(q(x, 0)[0], q(0, y)[1], d - .004) for x, y in ((x0 + 4, zb), (x1 - 4, zb), (x1, zb - 5), (x1, za + 5), (x1 - 4, za), (x0 + 4, za), (x0, za + 5), (x0, zb - 5))], inset=(.0045, d), edge=CH, warp=W, smooth=12); return p
    wbox('crown', 417, 531, 346, 394, .031, WI); wbox('low_collar', 440, 510, 786, 816, .029, WI); s = lambda x, y, d: c(x, y, d)
    for i, (x, y, d) in enumerate(((430, 376, .031), (518, 376, .031), (453, 801, .029), (495, 801, .029))): ball(it, f'stud_{i}', M, CH, c(x, y, d - .001), .0085, n=6, rows=2, squash=(1, .8, 1))
    z = q(0, 350)[1]; it.loft('spike', M, CI, [[(a, y0 + b * .6, z + h) for a, b in circle(6, k, turn=0)] for h, k in ((-.004, .044), (.010, .036), (.022, .016))] + [[(0, y0, z + .072)]], smooth=20, fcol=[CI] * 12 + [CH] * 6 + [CI])
    brand(it, 'brand', 0, q(0, 498)[1], .0420, .0285, h=.0060, sides=(-1,), warp=W); R = lambda k, n, x, zc, d, t: it.rod(k, M, WI, [(x + n * math.sin(a), c(474, 400, d)[1], zc + n * math.cos(a)) for a in [math.radians(6 + 348 * i / 8) for i in range(9)]], lambda i, u: [(a * t, b * t) for a, b in circle(5, 1)], smooth=50)
    it.rod('hanger', M, CH, [(0, c(474, 372, .029)[1], q(0, 372)[1]), (0, c(474, 380, .041)[1], q(0, 384)[1]), (0, c(474, 400, .040)[1], q(0, 404)[1])], lambda i, u: [(a * .008, b * .005) for a, b in circle(5, 1)], smooth=50); R('ring', .026, 0, q(0, 418)[1], .036, .0062)
    y1 = c(474, 812)[1]; vine(it, 'foot_hook', M, CI, [(.004, y1, q(0, 806)[1], .024), (.012, y1, q(0, 826)[1], .020), (.018, y1, q(0, 850)[1], .0165), (.004, y1, q(0, 874)[1], .0135), (-.024, y1, q(0, 880)[1], .010), (-.046, y1, q(0, 866)[1], .0065), (-.050, y1, q(0, 848)[1], 0)], flat=.75, n=6)
    it.arm_fittings('dark leather', '#33261f', wider=.018); return it
def tool(it, zb, zt, r, wrap, high, n):
    it.turned('foot', M, CI, [(zb, 0), (zb + .046, r * 1.12), (zb + .050, r * 1.02)], n=6, smooth=12); [(band(it, k, M, WI, z, .0145, r * 1.30, bulge=1.04), studs(it, k + '_stud', [(s * r * .75, t * r * 1.08, z) for s in (-1, 1) for t in (-1, 1)], .0045)) for k, z in (('foot_ring', zb + .064), ('high_ring', high))]
    tube(it, 'haft', W_, WD, [(zb + .050, r * .97), (zt, r * .97)]); a, b = wrap; h = (b - a) / n; [strap(it, f'hide_{i}', r * .97, a + .012 + h * i, a + .012 + h * (i + .75), .0125, .5 + 3 * (i % 2)) for i in range(n)]
def cinderbrand_hatchet():
    it = Item('cinderbrand_hatchet', 'Cinderbrand Hatchet'); tool(it, -.150, .400, .0190, (-.062, .110), .358, 4); q = Px(1032, 290, .442, .00112, .00110); X = lambda x: q(x, 0)[0]; Z = lambda y: q(0, y)[1]
    head(it, 'blade', q, '901,243:0 914,262:6 940,266:10 1010,256:18 1062,256:18 1062,322:18 1010,322:18 988,317:12 964,323:9 940,346:7 923,380:4 919,434:0 895,398:0 880,360:0 876,310:0 884,275:0', '901,243:0 919,270:9 909,305:10 906,345:9 910,388:6 919,434:0', '901,243 919,270 909,305 906,345 910,388 919,434 850,430 850,240', [('994,270 994,308 964,313 938,332 920,352 921,308 930,278', .0135)])
    box(it, 'block', M, CI, X(1003), X(1069), .029, Z(329), Z(252), .008); brand(it, 'brand', X(1033), Z(290), .0180, .0290, h=.0034); head(it, 'hook', q, '1040,258:15 1046,242:11 1040,228:7 1016,217:0 1048,211:4 1076,224:4 1093,263:0 1077,252:8 1068,264:14', lines=['1052,256:18 1062,234:11 1093,263:0']); it.empties['tip'] = (0, 0, Z(212)); return it
def cinderbrand_pickaxe():
    it = Item('cinderbrand_pickaxe', 'Cinderbrand Pickaxe'); tool(it, -.225, .440, .0195, (-.075, .125), .398, 4); q = Px(1400, 112, .490, .00104, .00100); X = lambda x: q(x, 0)[0]; Z = lambda y: q(0, y)[1]
    for n, s in (('r', 1), ('l', -1)):
        P = lambda t: [(s * p[0], *p[1:]) for p in q.pts(t)]; it.plate('point_' + n, M, CI, P('1436,80:19 1489,87:14 1562,110:8 1640,158:0 1580,145:7 1498,141:13 1436,150:19'), lines=[P('1436,114:25 1512,115:19 1575,127:10 1640,158:0'), P('1489,87:14 1512,115:19 1498,141:13')], regions=[([p[:2] for p in P('1489,80 1512,115 1575,127 1640,158 1660,120')], CH)], smooth=10)
    box(it, 'block', M, CI, X(1358), X(1443), .033, Z(158), Z(68), .009); brand(it, 'brand', 0, Z(109), .0195, .0330, h=.0036); it.turned('cap', M, WI, [(Z(70), .036), (Z(60), .034), (Z(58), .020), (Z(38), 0)], n=8, smooth=14); it.empties['tip'] = (0, 0, Z(38)); return it
ITEMS = [cinderbrand_dagger, cinderbrand_sword, cinderbrand_curved_sword, cinderbrand_greatsword, cinderbrand_mace, cinderbrand_warhammer, cinderbrand_battleaxe, cinderbrand_spear, cinderbrand_polearm, cinderbrand_crossbow, cinderbrand_shield, cinderbrand_hatchet, cinderbrand_pickaxe]
