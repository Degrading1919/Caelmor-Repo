# Skirl: slotted slate-blue plates with worn pale edges, swept bone horns, everything that joins is laced with wool.
from families.common import *
BL, DK, ED, BO, WO, GR, SH, HD = '#6f86ad', '#44557a', '#d5c9ba', '#dccba9', '#cdbd99', '#54423d', '#8e8f9b', '#7a4e34'
M = 'skirl'
def ribs(q, *t): return [q.pts(x) for x in t]
def lace(it, z, h, r, n=8, x=0, oval=1.):
    for i, s in enumerate((-1, 1)): band(it, f'cord_{"ab"[i]}', 'wool cord', WO, z + s * h, .0042, r * 1.04, n=n, x=x, oval=oval)
    cross(it, 'lace', 'wool cord', WO, z - h, z + h, r * 1.06, x=x)
def split_pommel(it, z0, z1, w):
    """Blue core between two bone prongs that part at the foot."""
    h = z1 - z0; it.loft('pommel', M, BL, [[(x * w * a, y * w * b, z) for x, y in circle(6, 1, turn=0)] for z, a, b in ((z1 + .004, .58, .66), (z0 + h * .62, .70, .70), (z0 + h * .40, .16, .34))], smooth=30)
    for sx in (-1, 1): horn(it, 'prong_' + 'lxr'[sx + 1], 'bone', BO, [(sx * w * .56, 0, z1 - h * .02), (sx * w * .98, 0, z0 + h * .60), (sx * w * .76, 0, z0 + h * .28), (sx * w * .34, 0, z0 - h * .10)], [w * .18, w * .38, w * .30, 0], [w * .32, w * .58, w * .42, 0])
def hilt(it, zt, zb, r=.0190):
    lace(it, zt - .010, .0085, r); tube(it, 'grip', 'dark grained wood', GR, [(zb + .046, r * .95), (zb + .060, r), (zt - .020, r)]); band(it, 'cord_low', 'wool cord', WO, zb + .046, .0085, r * 1.02, bulge=1.12); split_pommel(it, zb, zb + .042, r * 1.45)

def straight(it, q, rim, slot, ridge, veins, w, th):
    r = ax(q.pts(rim)); s = q.pts(slot); it.plate('blade', M, BL, sym(r), holes=[s, mir(s)], lines=[ax(q.pts(ridge))] + [l for v in veins for l in both(q.pts(v))], inset=(w, th), edge=ED, smooth=20)
def skirl_dagger():
    it = Item('skirl_dagger', 'Skirl Dagger'); q = Px(273, 690, .066, .00125, .00150)
    straight(it, q, '273,690:9 283,686:9 288,672:7:0 292,664:4:0 296,652:4:0 294,642:3 297,634:0 292,568:0 282,498:0 273,456:0', '277,556:6 281,592:6 278,599:6 275,594:6', '273,690:9 273,620:9 273,540:8 273,480:5 273,456:0', (), .0052, .0060)
    for n, sx in (('l', -1), ('r', 1)): it.plate('horn_' + n, 'bone', BO, [(sx * p[0], *p[1:]) for p in q.pts('274,683:10 294,679:9 302,662:7 322,639:0 304,644:7 288,658:10')], lines=[[(sx * p[0], *p[1:]) for p in q.pts('274,683:10 290,668:12 322,639:0')]], smooth=24)
    hilt(it, .066, -.09, .0180); it.empties['tip'] = (0, 0, .36); return it
def skirl_sword():
    it = Item('skirl_sword', 'Skirl Sword'); q = Px(609, 655, .068, .00139, .00150)
    straight(it, q, '609,655:11 622,652:11 628,640:8:0 636,624:5:0 640,606:4:0 636,592:3 643,576:0 637,507:0 634,313:0 624,208:0 609,115:0', '614,292:7 621,340:7 618,363:7 613,358:7', '609,655:11 609,560:11 609,400:10 609,270:8 609,180:5 609,115:0', ('617,606:9 615,520:8 614,440:7', ), .0064, .0070)
    for n, sx in (('l', -1), ('r', 1)): it.plate('horn_' + n, 'bone', BO, [(sx * p[0], *p[1:]) for p in q.pts('610,648:12 634,650:10 648,624:8 683,594:0 655,599:8 632,616:12')], lines=[[(sx * p[0], *p[1:]) for p in q.pts('610,648:12 636,630:14 655,610:10 683,594:0')]], smooth=24)
    hilt(it, .066, -.115); it.empties['tip'] = (0, 0, .82); return it
def skirl_curved_sword():
    it = Item('skirl_curved_sword', 'Skirl Curved Sword'); q = Px(940, 655, .068, .00147, .00152, mirror=True)
    rim = q.pts('932,656:10 948,656:10 956,640:7:0 964,622:4:0 962,606:3 966,569:0 983,519:0 1012,464:0 1038,387:0 1050,327:0 1053,261:0 1049,216:0 1040,176:0 1026,146:0 1031,185:0:0 1028,222:3:0 1020,185:0:0 1015,163:0 1010,240:0 996,311:0 967,412:0 940,486:0 912,588:0 919,604:3 924,620:5:0 926,640:8:0')
    it.plate('blade', M, BL, rim, holes=[q.pts('1008,322:6 1011,332:6 999,380:6 993,399:6 988,393:6'), q.pts('1026,325:6 1029,334:6 1023,366:6 1012,402:6 1006,397:6')], lines=[q.pts('940,656:11 942,600:10 960,520:9 990,440:9 1010,372:8 1019,310:7 1025,250:6 1028,222:3')], inset=(.0066, .0065), edge=ED, smooth=20)
    for n, sx, P in (('l', 1, '938,650:12 917,656:10 908,632:8 879,599:0 912,611:9 932,628:12'), ('r', 1, '938,650:12 963,654:10 976,630:8 1006,602:0 972,614:9 946,628:12')): it.plate('horn_' + n, 'bone', BO, q.pts(P), lines=[q.pts('938,650:12 918,630:13 879,599:0') if n == 'l' else q.pts('938,650:12 966,632:13 1006,602:0')], smooth=24)
    hilt(it, .066, -.115); it.empties['tip'] = (q(1026, 146)[0], 0, q(1026, 146)[1]); return it
def skirl_greatsword():
    it = Item('skirl_greatsword', 'Skirl Greatsword'); q = Px(1353, 537, .070, .00228, .00196)
    # three raised ribs with flutes between them run from the guard to the slots; a broad solid lower half; the two slots stay in the upper half and are longer than on the sheet, so that they show at 7.5 m
    r = ax(q.pts('1353,537:15 1366,536:15 1380,514:12 1396,498:10 1421,479:5 1400,463:8:0 1391,448:8:0 1392,436:6:0 1409,421:0 1403,398:0 1395,249:0 1384,165:0 1374,93:0 1362,30:0 1353,4:0')); s = q.pts('1364,140:8 1373,212:9 1375,262:10 1369,286:10 1361,270:10 1361,200:10')
    it.plate('blade', M, BL, sym(r), holes=[s, mir(s)], lines=[ax(q.pts('1353,537:16 1353,440:16 1353,300:14 1353,170:11 1353,90:7 1353,4:0')), *[l for t in ('1361,512:9 1361,400:8.5 1361,300:9', '1371,498:16 1371,400:15 1370,296:12', '1381,484:8.5 1381,400:8 1379,300:8.5') for l in both(q.pts(t))]], inset=(.0112, .0092), edge=ED, smooth=20)
    for n, sx in (('l', -1), ('r', 1)): it.plate('horn_' + n, 'bone', BO, [(sx * p[0], *p[1:]) for p in q.pts('1362,526:16 1388,541:13 1398,520:10 1430,501:7 1480,488:0 1432,484:8 1398,492:14')], lines=[[(sx * p[0], *p[1:]) for p in q.pts('1362,526:16 1396,506:19 1432,493:11 1480,488:0')]], smooth=24)
    r = .0198; tube(it, 'grip', 'dark grained wood', GR, [(-.232, r * .95), (-.215, r), (.045, r), (.070, r * 1.04)]); lace(it, .056, .0085, r); lace(it, -.090, .016, r * .98); band(it, 'cord_low', 'wool cord', WO, -.226, .0100, r * 1.02, bulge=1.12); split_pommel(it, -.285, -.222, .0310)
    it.empties.update(grip_L=(0, 0, -.18), tip=(0, 0, 1.28)); return it


# ---- hafted: a wrapped grip, a twisted gray shaft, bone collars with a point up ----
def star(it, name, z, r, h=.013):
    """Bone collar whose upper edge rises to a point in front and behind."""
    n = 8; R = [[(r * k * math.cos(a), r * k * math.sin(a), z + dz + (h * 1.1 * max(0, abs(math.sin(a)) - .5) if dz > 0 else -h * .5 * max(0, abs(math.sin(a)) - .5))) for a in [(j + 0) / n * TAU for j in range(n)]] for dz, k in ((-h, .82), (-h * .2, 1.12), (h, .80))]; it.loft(name, 'bone', BO, R, smooth=30)
def shaft(it, zb, grip, zt, r, foot, lz=None):
    a, b = grip; it.turned('sleeve', M, BL, [(zb + .018, r * 1.45), (zb + .045, r * 1.02), (a - .006, r * 1.0)], n=8, smooth=35); star(it, 'collar_low', a, r * 1.18); foot(it, zb, r)
    tube(it, 'grip', 'blue wrap', DK, [(a, r * 1.02), (b, r * 1.02)]); star(it, 'collar_high', b + .004, r * 1.18); tube(it, 'shaft', 'twisted gray wood', SH, [(b, r * .94), (zt, r * .94)]); lz = lz or zt; lace(it, lz - .024, .0190, r * .97)
def foot_cut(it, z, r): it.turned('foot', 'bone', BO, [(z, r * .95), (z + .012, r * 1.35), (z + .026, r * 1.62), (z + .036, r * 1.35)], n=8, smooth=20)
def foot_point(it, z, r): it.turned('foot', 'bone', BO, [(z - .016, 0), (z + .014, r * 1.55), (z + .028, r * 1.35)], n=8, smooth=20)
def socket(it, z0, z1, r, k=1.35, t=1.):
    it.turned('socket', M, BL, [(z0, r * 1.05), ((z0 + z1) / 2, r * 1.0), (z1, r * k)], n=8, oval=t, smooth=35); band(it, 'socket_rim', M, ED, z1 - .004, .0060, r * k * .98, bulge=1.10, oval=t); band(it, 'socket_foot', M, ED, z0 + .006, .0050, r * 1.07, bulge=1.12, oval=t)

def skirl_mace():
    it = Item('skirl_mace', 'Skirl Mace'); r = .0185; shaft(it, -.19, (-.110, .100), .400, r, foot_cut); socket(it, .392, .470, r, 1.55)
    it.turned('core', M, DK, [(.455, .020), (.520, .034), (.590, .040), (.650, .018)], n=6, smooth=35); it.turned('spike', 'bone', BO, [(.632, .026), (.660, .017), (.705, 0)], n=6, smooth=25)
    for i in range(6): it.plate(f'flange_{i}', M, BL, [(.010, .462, .005), (.034, .468, .004), (.052, .500, 0), (.058, .540, .001), (.094, .586, 0), (.062, .605, 0), (.048, .630, 0), (.030, .650, .003), (.010, .655, .004)], lines=[[(.020, .500, .0075), (.044, .580, .0085), (.094, .586, 0)]], inset=([0, 0, .007, .007, .008, .007, .006, 0, 0], .0062), edge=ED, warp=turnz(i / 6 * TAU), smooth=22)
    it.empties['tip'] = (0, 0, .70); return it
def two(it, zt, foot, **k): shaft(it, -.27, (-.115, .285), zt, .0190, foot, **k); it.empties['grip_L'] = (0, 0, .18)
def skirl_warhammer():
    it = Item('skirl_warhammer', 'Skirl Warhammer'); two(it, .470, foot_cut); q = Px(510, 398, .565, .00165); socket(it, .462, .568, .0190, 1.75)
    C = lambda x, k, h: [(x, y * .056 * k, .628 + z * h) for y, z in ((-.5, -1), (.5, -1), (1, -.55), (1, .55), (.5, 1), (-.5, 1), (-1, .55), (-1, -.55))]
    it.loft('face', 'pale hammered metal', ED, [C(-.222, .80, .080), C(-.206, 1.06, .103), C(-.146, 1.06, .103), C(-.128, .80, .078)], smooth=18)
    rim = q.pts('428,302:26 449,312:26 480,322:27 508,316:28 520,297:0 533,313:26 560,314:20 608,300:12 662,298:0 618,312:7 594,325:12 572,346:14 606,345:9 632,354:0 603,358:9 567,374:16 552,390:20 532,402:24 494,404:28 460,410:27 428,424:26')
    it.plate('body', M, BL, rim, holes=[q.pts('452,346:27 462,342:27 530,342:26 538,346:26 530,350:26 462,350:27'), q.pts('452,361:28 462,357:28 526,357:27 534,361:27 526,365:27 462,365:28'), q.pts('454,376:28 464,372:28 520,372:27 528,376:27 520,380:27 464,380:28')], lines=[q.pts('440,332:30 540,330:28 575,325:20 612,307:10'), q.pts('440,392:30 530,390:27 560,365:20')], inset=([0, .006, .007, .006, 0, .006, .006, .005, 0, .004, .005, .005, .004, 0, .005, .006, .007, .006, .007, .007, 0], .0290), edge=ED, smooth=22)
    it.empties['tip'] = (0, 0, .73); return it
def skirl_battleaxe():
    it = Item('skirl_battleaxe', 'Skirl Battleaxe'); two(it, .440, foot_point); q = Px(857, 415, .545, .00180); socket(it, .432, .552, .0190, 1.40)
    rim = q.pts('819,202:0 800,232:4 790,262:5 792,284:6 804,304:8 822,317:11 842,316:15 861,297:4 874,314:15 896,324:11 930,335:6 960,353:0 926,356:6 898,366:9 884,380:11 877,400:13 878,416:15 836,416:15 837,393:13 826,375:11 811,368:9 788,373:7 767,390:5 754,412:4 748,442:4 756,494:0 736,466:0 719,428:0 709,392:0 707,345:0 714,310:0 731,276:0 771,231:0')
    it.plate('head', M, BL, rim, holes=[q.pts('767,297:9 770,306:9 754,372:9 746,374:9 745,362:9 757,312:9'), q.pts('780,314:10 783,322:10 773,357:10 766,360:10 765,346:10 774,318:10')], lines=[q.pts('740,290:9 734,345:9 744,408:8'), q.pts('792,340:12 842,350:18 857,345:20 900,345:12 960,353:0'), q.pts('857,297:4 857,345:20 857,416:16')], inset=([0, .006, .006, .006, .006, .006, 0, 0, 0, .006, .005, 0, .005, .006, .006, .006, 0, 0, .006, .006, .006, .006, .006, .005, .004, 0, .018, .021, .022, .023, .022, .020, .014], .0088), edge=ED, smooth=22)
    it.empties['tip'] = (0, 0, q(0, 202)[1]); return it
def long(it, zt): shaft(it, -.88, (-.13, .48), zt, .0185, foot_cut); it.empties['grip_L'] = (0, 0, .35)
def skirl_spear():
    it = Item('skirl_spear', 'Skirl Spear'); long(it, .700); q = Px(1122, 300, .765, .00178, .00200); socket(it, .690, .775, .0185, 1.40)
    r = ax(q.pts('1122,302:13 1136,298:13 1139,270:12 1141,240:10 1150,216:9 1159,198:0 1150,150:0 1137,85:0 1129,39:0 1122,18:0')); s = q.pts('1134,156:7 1139,186:7 1137,201:7 1131,199:7')
    it.plate('head', M, BL, sym(r), holes=[s, mir(s)], lines=[ax(q.pts('1122,302:14 1122,240:16 1122,150:12 1122,80:7 1122,18:0'))], inset=([0, 0, .004, .005, .006] + [.0085] * 4 + [.0085] + [.0085] * 4 + [.006, .005, .004, 0], .0075), edge=ED, smooth=20)
    for n, sx in (('l', -1), ('r', 1)): horn(it, 'barb_' + n, 'bone', BO, [(sx * p[0], 0, p[1]) for p in q.pts('1132,298 1141,266 1148,236 1165,210')], [.0075, .0078, .0062, 0], [.0140, .0130, .0095, 0])
    it.empties['tip'] = (0, 0, q(0, 18)[1]); return it
def skirl_polearm():
    it = Item('skirl_polearm', 'Skirl Polearm'); long(it, .640); q = Px(1421, 392, .715, .00140); socket(it, .630, .725, .0185, 1.45)
    q = Px(1421, 392, .715, .00132)
    rim = q.pts('1450,6:0 1439,106:4 1440,186:5 1444,214:4 1433,240:7 1433,275:9 1442,287:9 1456,281:8 1448,256:0 1474,266:6 1510,281:4 1530,304:3 1540,346:0 1524,318:4 1498,300:6 1481,298:7 1466,306:9 1448,324:12 1437,350:13 1436,394:14 1406,394:14 1405,352:13 1394,326:12 1378,316:10 1365,320:7 1356,340:4 1347,396:0 1342,360:0 1343,310:0 1350,250:0 1370,175:0 1400,96:0')
    it.plate('head', M, BL, rim, holes=[q.pts('1416,142:8 1417,162:8 1404,208:8 1393,221:8 1395,186:8 1404,160:8'), q.pts('1408,240:10 1406,278:10 1396,291:10 1383,290:10 1385,272:10 1396,252:10')], lines=[q.pts('1450,6:0 1424,130:10 1412,226:13 1420,300:17 1421,394:16'), q.pts('1450,6:0 1398,140:8 1376,222:9 1366,300:7'), q.pts('1420,300:17 1470,284:9 1512,292:5')], inset=([0, .005, .005, .004, .005, .005, .005, .004, 0, .005, .004, .004, 0, .004, .004, .005, .005, .005, .005, 0, 0, .005, .005, .005, .005, .004, 0, .010, .013, .015, .015, .012], .0078), edge=ED, smooth=22)
    it.empties['tip'] = (q(1450, 6)[0], 0, q(1450, 6)[1]); return it


# ---- crossbow, shield, tools ----
def skirl_crossbow():
    it = Item('skirl_crossbow', 'Skirl Crossbow'); Z = .076; S = lambda x, w, a, b: [(x, y * w, a + (b - a) * v) for y, v in ((-.6, 0), (.6, 0), (1, .25), (1, 1), (-1, 1), (-1, .25))]
    it.loft('stock', 'brown wood', HD, [S(-.500, .015, .045, .086), S(-.30, .019, .032, .086), S(-.12, .021, .022, .088), S(-.045, .021, .018, .080), S(.012, .0185, .026, .074), S(.050, .0185, .020, .076), S(.092, .0195, -.006, .078)], smooth=32)
    it.loft('rail', M, BL, [[(x, y * w, .085 + v * h) for y, v in ((-1, 0), (1, 0), (.55, 1), (-.55, 1))] for x, w, h in ((-.560, .010, .010), (-.34, .0165, .013), (-.10, .0190, .015), (-.055, .015, .004))], smooth=20)
    it.plate('butt', M, BL, [(.038, .078, .021), (.050, .030, .021), (.092, -.012, .021), (.100, .010, .020), (.094, .056, .019), (.108, .108, 0), (.074, .086, .019)], lines=[[(.050, .055, .024), (.094, .056, .019)]], inset=([0, .004, .004, .004, .004, 0, .004], .0235), edge=ED, smooth=22); pistol(it, 'brown wood', HD)
    it.rod('trigger', 'bone', BO, [(-.060, 0, .030), (-.056, 0, -.004), (-.036, 0, -.024), (-.018, 0, -.012)], lambda i, t: [(a * .0048, b * .0052) for a, b in ((1, 0), (0, 1), (-1, 0), (0, -1))], smooth=60); it.plate('lock', 'bone', BO, [(-.150, .096, .009), (-.120, .096, .009), (-.116, .116, .005), (-.130, .106, .009), (-.152, .113, .005)], smooth=20)
    for i, x in enumerate((-.440, .022)): it.loft(f'cord_{i}', 'wool cord', WO, [[(x + d, y * (.0235 if i else .0205) * k, (.050 if i else .062) + z * (.034 if i else .030) * k) for y, z in circle(8, 1.12)] for d, k in ((-.014, .95), (0, 1.06), (.014, .95))], cap=(False, False), closed=False, smooth=30)
    X = -.505
    for sy in (-1, 1):
        n = 'lxr'[sy + 1]; it.rod('limb_' + n, M, BL, [(x, sy * y, Z) for x, y in ((X, .008), (X - .006, .090), (X + .004, .180), (X + .030, .258), (X + .062, .312))], lambda i, t: [((.034, .031, .025, .018, .011)[i], 0), (.004, (.015, .014, .012, .010, .007)[i]), (-(.026, .024, .018, .012, .008)[i], 0), (.004, -(.015, .014, .012, .010, .007)[i])], up=(0, 0, 1), smooth=22)
        horn(it, 'tip_' + n, 'bone', BO, [(X + .056, sy * .304, Z), (X + .070, sy * .328, Z), (X + .082, sy * .362, Z)], [.0125, .010, 0], [.0085, .007, 0], up=(0, 0, 1)); it.rod('lash_' + n, 'wool cord', WO, [(X - .001, sy * .026, Z), (X - .003, sy * .044, Z), (X - .005, sy * .062, Z)], lambda i, t: [(a * (.0335, .036, .0325)[i], b * (.0155, .0185, .0155)[i]) for a, b in circle(6, 1, turn=0)], up=(0, 0, 1), cap=(False, False), closed=False, smooth=30)
        it.rod('knot_' + n, 'wool cord', WO, [(X + .058, sy * .306, Z), (X + .064, sy * .317, Z), (X + .070, sy * .328, Z)], lambda i, t: [(a * (.0125, .0155, .0115)[i], b * (.0095, .012, .009)[i]) for a, b in circle(6, 1, turn=0)], up=(0, 0, 1), cap=(False, False), closed=False, smooth=30)
    it.loft('nose', 'bone', BO, [[(-.665, 0, Z)], [(-.575, y, Z + z) for y, z in circle(4, .017, turn=0)], [(-.500, y, Z + z) for y, z in circle(4, .022, turn=0)]], smooth=20)
    string(it, X + .068, .318, Z); it.empties.update(grip_L=(-.27, 0, .055), tip=(-.665, 0, Z)); return it
def skirl_shield():
    it = Item('skirl_shield', 'Skirl Shield'); q = Px(454, 552, 0, .00140, .00158); W = dish(.085, .30, .62)
    r = q.pts('454,752:5:0 460,742:5 474,908:0 535,752:0 562,672:0 578,600:0 585,540:2 582,470:2 577,418:3 556,398:2 528,383:0 490,345:0 470,308:0'); r = [(max(p[0], .0), *p[1:]) for p in r]; rim = sym(r + [(0, q(0, 250)[1], 0)]); s1, s2 = q.pts('507,428:6 515,432:6 501,508:6 489,576:6 496,494:6'), q.pts('529,442:5 535,447:5 527,494:5 513,545:5 519,488:5')
    ridge = ax(q.pts('454,752:5 454,660:15 454,520:18 454,380:15 454,250:0')); wing = q.pts('466,752:8 484,672:9 512,625:8 560,590:5'); wl = shift(wing, -.0040, .0045)
    it.plate('field', M, BL, rim, holes=[s1, mir(s1), s2, mir(s2)], lines=[ridge, *both(wing), *both(wl), *both(q.pts('474,640:12 472,500:11 474,380:9')), *both(q.pts('484,672:9 540,520:6 545,440:6'))], inset=(.0105, .0065), edge=ED, regions=[(q.pts('466,752 484,672 512,625 560,590 600,590 570,680 474,920 460,900'), DK), (mir(q.pts('466,752 484,672 512,625 560,590 600,590 570,680 474,920 460,900')), DK)], warp=W, smooth=20)
    for n, sx in (('l', -1), ('r', 1)):
        P = [(sx * p[0], p[1]) for p in q.pts('560,672 580,590 588,520 584,450 592,405 618,356')]; horn(it, 'horn_' + n, 'bone', BO, [W(x, -.002, z) for x, z in P], [.006, .013, .014, .016, .015, 0], [.006, .012, .013, .013, .011, 0])
        c = W(sx * q(587, 0)[0], -.002, q(0, 553)[1]); [it.turned(f'cord_{n}{i}', 'wool cord', WO, [(c[2] + d - .008, .0175, c[0], c[1]), (c[2] + d, .0215, c[0], c[1]), (c[2] + d + .008, .0175, c[0], c[1])], n=6, cap=(False, False), closed=False, smooth=30) for i, d in enumerate((-.030, .030))]
    it.arm_fittings('brown leather', GR, wider=.018); return it
def split_butt(it, z0, z1, r, x=0):
    """Long blue sleeve ending in two points."""
    for sx in (-1, 1): it.plate('butt_' + 'lxr'[sx + 1], M, BL, [(x + sx * a, z, h) for a, z, h in ((.0008, z1 + .030, .010), (.0008, z0 + .042, .012), (.010, z0, 0), (.032, z0 + .058, .001), (.0225, z1, .002))], lines=[[(x + sx * .0008, z1 + .030, .010), (x + sx * .013, z0 + .060, .0205), (x + sx * .010, z0, 0)]], inset=([0, 0, 0, .0050, .0050], .0150), edge=ED, smooth=25)
def skirl_hatchet():
    it = Item('skirl_hatchet', 'Skirl Hatchet'); q = Px(1019, 320, .395, .00110, .00118); it.loft('haft', 'brown wood', HD, [[(ox + x * a, y * b, z) for x, y in circle(8, 1)] for z, a, b, ox in ((-.095, .0200, .0180, -.004), (-.02, .0205, .0190, -.002), (.10, .0190, .0180, -.002), (.24, .0180, .0170, 0), (.385, .0195, .0180, .001))], smooth=60)
    split_butt(it, -.165, -.055, .02, -.004); lace(it, .356, .0135, .0195); band(it, 'cord_grip', 'wool cord', WO, .150, .026, .0195, bulge=1.10, x=-.001)
    rim = q.pts('863,190:0 893,212:5 928,220:6 973,214:9 1012,198:12 1050,194:9 1099,208:0 1062,228:8 1048,248:13 1041,276:16 1041,299:18 1044,324:19 995,324:19 994,290:16 983,278:12 965,279:9 946,290:6 927,307:5 906,338:4 891,406:0 868,350:0 856,300:0 852,240:0')
    it.plate('head', M, BL, rim, holes=[q.pts('921,235:9 928,238:9 911,292:9 898,310:9 904,280:9'), q.pts('947,234:10 954,238:10 937,274:10 925,284:10 931,262:10')], lines=[q.pts('884,226:7 878,290:7 890,350:6'), q.pts('960,250:14 1019,245:22 1060,212:8'), q.pts('1019,200:10 1019,245:22 1019,324:21')], inset=([0, .005, .005, .005, .005, .005, 0, .005, .005, .005, .005, 0, 0, .005, .005, .005, .005, .005, .004, 0, .018, .020, .019], .0072), edge=ED, regions=[(q.pts('840,180 864,190 884,226 880,290 893,345 912,335 891,420 840,360'), ED)], smooth=22); it.empties['tip'] = (0, 0, .53); return it
def skirl_pickaxe():
    it = Item('skirl_pickaxe', 'Skirl Pickaxe'); it.turned('haft', 'brown wood', HD, [(-.150, .0195), (-.05, .0202), (.10, .0198), (.30, .0190), (.440, .0195)], n=8, smooth=60); split_butt(it, -.245, -.115, .02); lace(it, .400, .0150, .0195); band(it, 'cord_low', 'wool cord', WO, .368, .0080, .0198, bulge=1.12); band(it, 'cord_grip', 'wool cord', WO, .115, .030, .0200, bulge=1.08)
    q = Px(1372, 210, .425, .00098, .00104); s = q.pts('1387,82:26 1391,92:26 1384,142:26 1380,138:26'); r = q.pts('1372,212:22 1391,212:22 1394,190:22 1397,163:24 1408,156:22 1409,138:20 1421,124:17 1446,113:14 1480,108:11 1520,108:9 1562,114:6 1640,142:0 1590,109:4 1540,88:7 1475,74:11 1421,60:17 1406,52:20 1392,40:14 1372,24:6'); r = ax(r)
    it.plate('head', M, BL, sym(r), holes=[s, mir(s)], lines=[ax(q.pts('1372,212:26 1372,165:28 1372,100:32 1372,60:28 1372,24:6')), *both(q.pts('1372,60:28 1406,90:25 1460,90:16 1540,98:9'))], inset=([0, 0, .005, .005, .005, .005, .005, .005, .005, .005, .004, 0, .004, .005, .005, .005, 0, 0, 0] + [0, 0, .005, .005, .005, .004, 0, .004, .005, .005, .005, .005, .005, .005, .005, .005, 0], .0125 and (lambda x, z: .024 - min(.017, abs(x) * .085))), edge=ED, regions=[(q.pts('1530,60 1530,130 1660,160 1660,100'), BO), (mir(q.pts('1530,60 1530,130 1660,160 1660,100')), BO), (sym(q.pts('1372,62 1400,54 1372,10')), BO)], smooth=22)
    it.empties['tip'] = (0, 0, q(0, 24)[1]); return it
ITEMS = [skirl_dagger, skirl_sword, skirl_curved_sword, skirl_greatsword, skirl_mace, skirl_warhammer, skirl_battleaxe, skirl_spear, skirl_polearm, skirl_crossbow, skirl_shield, skirl_hatchet, skirl_pickaxe]
