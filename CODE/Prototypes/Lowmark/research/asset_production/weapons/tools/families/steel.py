# Steel: exact work. True ridges, straight guards, turned sockets with langets, one blue chevron and dark blue leather.
from families.common import *
from families.ashsteel import strap as leather, studs
S_, SH, SD, BL, BH, WD, TW, LE, LH, BS = '#969aa3', '#c4c7cd', '#6c7079', '#26345a', '#3a4a76', '#563727', '#8a5a36', '#392f35', '#51444c', '#c79b5c'
M, W_, L_ = 'steel', 'dark wood', 'blue leather'
def cord(it, name, r, a, b, turns, col=BH, mat=L_, w=.0036):
    """Raised seam of a spiral wrap."""
    for i in range(turns): h = (b - a) / turns; leather(it, f'{name}_{i}', r - .0009, a + w + (h * i), a - w + h * (i + 1), w, .5 + 0 * i); it.parts[-1].update(mat=mat, col=col)
def chev(q, cx, w, y, drop, th, hc, hw, k=1):
    """Blue V across a ridge: its lines and its color region. hc, hw: height at the ridge and at the ends, in mm."""
    P = [f'{cx - w},{y}:{hw}', f'{cx},{y + drop}:{hc}', f'{cx + w},{y}:{hw}', f'{cx + w},{y + th}:{hw}', f'{cx},{y + drop + th}:{hc}', f'{cx - w},{y + th}:{hw}']; L = q.pts(' '.join(P)); return L + L[:1], ([p[:2] for p in L], BL)
def blade(it, q, cx, rim, ridge, v=None, w=.0042, h=.0030, extra=()):
    V = [chev(q, cx, *v)] if v else []; return it.plate('blade', M, S_, sym(ax([(*p[:3], w if p[2] == 0 else 0) for p in q.pts(rim)])), lines=[ax(q.pts(ridge))] + [c[0] for c in V] + [l for t in extra for l in both(q.pts(t))], inset=(0., h), edge=SH, regions=[c[1] for c in V], smooth=10)
def guard(it, z, k, kz=.00100, s=1.):
    q = Px(622, 686, z, kz, k); it.plate('guard', M, S_, sym(ax([(x, zz, h * s) for x, zz, h in q.pts('622,690:14 634,688:13 646,677:9 692,678:7 702,667:0 692,656:7 642,658:9 632,654:14 622,654:15')])), lines=[[(x, zz, h * s) for x, zz, h in l] for l in both(q.pts('622,667:19 644,667:13 690,667:10 702,667:0'))] + [[(x, zz, h * s) for x, zz, h in q.pts('622,690:14 622,667:19 622,654:15')]], smooth=10)
def pommel(it, zb, r, k=1.): it.turned('pommel', M, S_, [(zb, .004), (zb + .021 * k, r * 1.42 * k), (zb + .038 * k, r * .92), (zb + .041 * k, r * 1.10), (zb + .055 * k, r * 1.10)], n=8, smooth=12, fcol=[SH] * 8 + [S_] * 24 + [SD, S_])
def hilt(it, zt, zb, r=.0186, k=1.):
    pommel(it, zb, r, k); a = zb + .054 * k; tube(it, 'grip', L_, BL, [(a, r * .92), ((a + zt) / 2, r * 1.06), (zt, r * .92)]); it.turned('collar', M, S_, [(zt - .002, r * 1.14), (zt + .010, r * 1.14), (zt + .013, r * 1.30), (zt + .019, r * 1.30)], n=8, smooth=12); cord(it, 'cord', r * 1.0, a, zt, 2)

def steel_dagger():
    it = Item('steel_dagger', 'Steel Dagger'); q = Px(314, 690, .082, .00160, .00165); blade(it, q, 314, '314,692:9.5 333,692:0 330,610:0 326,562:0 321,535:0 314,516:0', '314,692:9.5 314,665:9.2 314,653:9.1 314,565:7.5 314,516:0', (12, 640, 13, 12, 9.1, 4.2), w=.0032, h=.0026); guard(it, .056, .00098, .00086, .9); hilt(it, .048, -.09, .0180, .80); it.empties['tip'] = (0, 0, q(0, 516)[1]); return it
def steel_sword():
    it = Item('steel_sword', 'Steel Sword'); q = Px(622, 655, .094, .001582, .00165); blade(it, q, 622, '622,657:11.5 646,657:0 642,470:0 638,276:0 632,228:0 622,196:0', '622,657:11.5 622,630:11.3 622,614:11.2 622,280:8.5 622,196:0', (18, 597, 17, 16, 11.2, 5)); guard(it, .066, .00140); hilt(it, .050, -.115); it.empties['tip'] = (0, 0, .82); return it
def steel_curved_sword():
    it = Item('steel_curved_sword', 'Steel Curved Sword'); q = Px(948, 655, .094, .001582, .00170); c = '981,196:0 947,262:6.5 926,325:9 917,390:10.5 917,450:11 923,520:11.2 936,600:11.3 940,615:11.4 944,632:11.5 951,657:11.5'
    V = q.pts('924,599:4.8 940,615:11.4 954,600:4.8 958,616:4.8 944,632:11.5 928,616:4.8'); V += V[:1]
    it.plate('blade', M, S_, [(*p[:3], .0042 if p[2] == 0 else 0) for p in q.pts('928,657:0 912,590:0 899,510:0 894,440:0 895,379:0 907,319:0 926,271:0 953,227:0 981,196:0 957,271:0 944,347:0 939,420:0 943,510:0 955,593:0 972,657:0 951,657:11.5')], lines=[q.pts(c), V], inset=(0., .0030), edge=SH, regions=[([p[:2] for p in V[:-1]], BL)], smooth=10)
    guard(it, .066, .00132); hilt(it, .050, -.115); it.empties['tip'] = (q(981, 196)[0], 0, .82); return it
def steel_greatsword():
    it = Item('steel_greatsword', 'Steel Greatsword'); q = Px(1309, 532, .116, .002247, .00215)
    blade(it, q, 1309, '1309,534:18 1384,534:9 1372,523:7 1358,512:6 1367,501:0 1354,489:0 1347,470:0 1336,270:0 1325,71:0 1309,14:0', '1309,534:18 1309,476:17.6 1309,458:17.5 1309,250:14.5 1309,75:10.5 1309,14:0', (27, 434, 24, 18, 17.5, 6.5), w=.0060, h=.0044, extra=['1309,520:18 1330,484:13 1354,489:0', '1330,484:13 1340,512:12 1358,512:6', '1340,512:12 1350,534:12'])
    g = Px(1309, 560, .070, .00125, .00200); it.plate('guard', M, S_, sym(ax(g.pts('1309,562:20 1340,561:18 1362,556:15 1374,551:12 1426,551:9 1438,540:0 1426,530:9 1340,531:14 1328,526:20 1309,526:21'))), lines=[ax(g.pts('1309,562:20 1309,541:27 1309,526:21')), *both(g.pts('1309,541:27 1340,541:18 1424,540:12 1438,540:0'))], smooth=10)
    r = .0194; pommel(it, -.288, r, 1.18); tube(it, 'grip', L_, BL, [(-.226, r * .96), (.060, r * .98)]); it.turned('collar', M, S_, [(.048, r * 1.14), (.064, r * 1.14), (.067, r * 1.32), (.076, r * 1.32)], n=8, smooth=12); it.turned('ring', M, S_, [(-.106, r * 1.12), (-.102, r * 1.26), (-.082, r * 1.26), (-.078, r * 1.12)], n=8, smooth=12); cord(it, 'cord_a', r * .98, -.076, .048, 2); cord(it, 'cord_b', r * .98, -.222, -.106, 2)
    it.empties.update(grip_L=(0, 0, -.18), tip=(0, 0, 1.28)); return it


# ---- hafted: turned sockets, four langets down the wood, blue leather between ringed collars, a different turned foot each ----
def foot(it, z, r, P, n=8): it.turned('foot', M, S_, [(z + h, r * k) for h, k in P], n=n, smooth=12); it.turned('foot_rings', M, SH, [(z + P[-1][0] - .002, r * 1.18), (z + P[-1][0] + .008, r * 1.24), (z + P[-1][0] + .014, r * 1.06), (z + P[-1][0] + .022, r * 1.22), (z + P[-1][0] + .030, r * 1.18)], n=8, cap=(False, False), closed=False, smooth=12); return z + P[-1][0] + .026
def grip(it, name, r, a, b, n): tube(it, name, L_, BL, [(a, r * 1.03), (b, r * 1.03)]); cord(it, name + '_cord', r * 1.03, a, b, n); it.turned(name + '_ring', M, S_, [(b - .003, r * 1.12), (b + .003, r * 1.26), (b + .012, r * 1.12), (b + .021, r * 1.26), (b + .027, r * 1.12)], n=8, cap=(False, False), closed=False, smooth=12)
def langets(it, r, a, b):
    for i in range(4):
        t = turnz(TAU * (i + .5) / 4 * 1.0); w = .0052; it.part(f'langet_{i}', M, S_, [t(r * k, y * w, z) for k, d in ((.93, 0), (1.15, 1)) for y, z in ((-1, b), (1, b), (1, a + .010), (0, a), (-1, a + .010))], [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5)] + [(j, j + 5, (j + 1) % 5 + 5, (j + 1) % 5) for j in range(5)], smooth=10)
def haft(it, z0, zt, r, socket, la=.075):
    """socket: heights below the head and radii."""
    tube(it, 'wood', W_, WD, [(z0, r * .94), (zt - .010, r * .94)]); it.turned('socket', M, S_, [(zt + h, r * k) for h, k in socket], n=8, smooth=12); langets(it, r, zt + socket[0][0] - la, zt + socket[0][0] + .010)
SOCK = [(-.060, 1.20), (-.056, 1.36), (-.048, 1.36), (-.045, 1.22), (-.012, 1.26), (-.008, 1.46), (.004, 1.46)]
def steel_mace():
    it = Item('steel_mace', 'Steel Mace'); r = .0185; z = foot(it, -.190, r, [(0, 0), (.010, .55), (.013, .45), (.034, 1.62), (.044, 1.62), (.070, 1.05)]); grip(it, 'grip', r, z, .115, 3); haft(it, .10, .494, r, SOCK)
    it.turned('core', M, SD, [(.492, .024), (.540, .036), (.640, .036), (.664, .026)], n=6, smooth=12)
    for i in range(6): it.plate(f'flange_{i}', M, S_, [(.010, .492, .011), (.024, .492, .011), (.046, .520, .008), (.090, .545, 0), (.077, .594, 0), (.090, .632, 0), (.060, .650, .005), (.032, .662, .009), (.010, .662, .010)], lines=[[(.024, .492, .011), (.050, .594, .0125), (.032, .662, .009)], [(.050, .594, .0125), (.077, .594, 0)]], regions=[([(.050, .594), (.095, .53), (.10, .594)], SH), ([(.050, .594), (.10, .594), (.095, .65)], SH)], warp=turnz((i + .5) / 6 * TAU), smooth=10)
    it.turned('finial', M, S_, [(.656, .034), (.666, .034), (.670, .018), (.678, .018), (.684, .024), (.708, 0)], n=8, smooth=12); it.empties['tip'] = (0, 0, .708); return it
def two(it, zt, P): r = .0190; z = foot(it, -.268, r, P); grip(it, 'grip', r, z, .240, 4); haft(it, .22, zt, r, SOCK); it.empties['grip_L'] = (0, 0, .18)
def block(it, q, cx, Z0, y, stamp=True):
    """Octagonal eye of the head with the chevron on its face."""
    V = chev(q, cx, 24, 366, 18, 15, y + 5, y); it.plate('eye', M, S_, q.pts(f'{cx - 28},332:{y - 6} {cx - 20},316:{y - 8} {cx + 20},316:{y - 8} {cx + 28},332:{y - 6} {cx + 28},388:{y - 6} {cx + 16},408:{y - 10} {cx - 16},408:{y - 10} {cx - 28},388:{y - 6}'), lines=[V[0], q.pts(f'{cx},322:{y - 1} {cx},340:{y + 4} {cx},384:{y + 5}'), q.pts(f'{cx},399:{y + 5} {cx},404:{y - 4}')], regions=[V[1]], smooth=10)
def cap(it, z, r): it.turned('finial', M, S_, [(z, r * 1.7), (z + .008, r * 1.7), (z + .011, r * .8), (z + .016, r * .8), (z + .022, r * 1.15), (z + .042, 0)], n=8, smooth=12)
def steel_warhammer():
    it = Item('steel_warhammer', 'Steel Warhammer'); two(it, .560, [(-.012, 1.10), (0, 1.48), (.036, 1.48), (.046, 1.0), (.060, 1.05)]); q = Px(545, 358, .642, .00164, .00160); X = lambda x: q(x, 0)[0]; Z = lambda y: q(0, y)[1]
    O = lambda x, y, h, c: [(x, a, Z(361) + b) for a, b in ((-y + c, -h), (y - c, -h), (y, -h + c), (y, h - c), (y - c, h), (-y + c, h), (-y, h - c), (-y, -h + c))]
    it.loft('face', M, S_, [O(X(420), .066, .090, .030), O(X(428), .076, .102, .034), O(X(478), .076, .102, .034), O(X(490), .062, .086, .028)], smooth=10, fcol=[SH] * 8 + [S_] * 16 + [S_, SD]); it.loft('neck', M, S_, [O(X(486), .044, .064, .014), O(X(500), .034, .054, .012), O(X(520), .034, .054, .012)], smooth=12)
    block(it, q, 545, 0, 46); cap(it, Z(318), .0165); z = Z(356); it.ring_x('spike', M, S_, [(X(570), .044, .034, z), (X(584), .044, .034, z), (X(590), .026, .022, z), (X(600), .0135, .0135, z), (X(603), .021, .021, z), (X(632), 0, 0, z)], smooth=12); it.empties['tip'] = (0, 0, Z(318) + .042); return it
def steel_battleaxe():
    it = Item('steel_battleaxe', 'Steel Battleaxe'); two(it, .560, [(-.022, 0), (-.012, .60), (-.008, .45), (.012, 1.72), (.018, 1.66), (.058, .98)]); q = Px(875, 358, .642, .00164, .00176); Z = lambda y: q(0, y)[1]; from families.hollowglass import seam
    it.plate('blade', M, S_, q.pts('746,242:0 770,283:6 803,312:11 856,328:19 856,394:19 820,394:12 792,411:9 772,445:6 765,475:4 772,506:0 741,466:0 722,410:0 717,350:0 727,290:0'), lines=[*seam(q, '746,242:0 754,288:10 742,332:12.5 739,375:13 746,420:11 758,464:7 772,506:0', 8.0, (800, 360), .0030)], regions=[([p[:2] for p in q.pts('746,235 754,288 742,332 739,375 746,420 758,464 772,512 700,480 700,280')], SH)], smooth=12)
    block(it, q, 875, 0, 36); cap(it, Z(318), .0165); z = Z(353); it.ring_x('spike', M, S_, [(q(900, 0)[0], .024, .020, z), (q(914, 0)[0], .0135, .0135, z), (q(918, 0)[0], .024, .022, z), (q(956, 0)[0], 0, 0, z)], smooth=12); it.empties['tip'] = (0, 0, Z(318) + .042); return it
def long(it, zt, P, sock, la=.075): r = .0185; z = foot(it, -.862, r, P); it.turned('low_ring', M, S_, [(-.155, r), (-.150, r * 1.24), (-.140, r * 1.10), (-.130, r * 1.24), (-.125, r * 1.0)], n=8, cap=(False, False), closed=False, smooth=12); grip(it, 'grip', r, -.127, .130, 4); haft(it, z - .02, zt, r, sock, la); it.empties['grip_L'] = (0, 0, .35)
def steel_spear():
    it = Item('steel_spear', 'Steel Spear'); long(it, .770, [(-.024, 0), (.032, 1.45), (.056, .95)], [(-.130, 1.20), (-.126, 1.42), (-.116, 1.42), (-.112, 1.22), (-.090, 1.22), (-.088, 1.24), (-.072, 1.24), (-.070, 1.26), (-.030, 1.32), (-.016, 1.05), (-.010, 1.36), (.002, 1.30)]); it.parts[[p['name'] for p in it.parts].index('socket')]['fcol'] = [BL if k == 5 else S_ for k in range(11) for _ in range(8)] + [S_, S_]
    q = Px(1139, 242, .768, .00190, .00190); it.plate('head', M, S_, sym(ax(q.pts('1139,243:18 1153,243:18 1156,222:14 1162,204:8 1173,185:0 1139,26:0'))), lines=[ax(q.pts('1139,243:21 1139,188:19 1139,26:0')), *both(q.pts('1173,185:0 1139,188:19'))], regions=[(p, SH) for p in both([p[:2] for p in q.pts('1139,188 1173,185 1190,200 1160,243 1139,243')])], smooth=10); it.empties['tip'] = (0, 0, q(0, 26)[1]); return it
def steel_polearm():
    it = Item('steel_polearm', 'Steel Polearm'); r = .0185; long(it, .735, [(-.026, 0), (.030, 1.72), (.036, 1.66), (.066, .95)], [(-.095, 1.16), (-.090, 1.36), (-.080, 1.36), (-.076, 1.18), (-.066, 1.18), (-.062, 1.40), (-.010, 1.50), (.002, 1.36)], .010); tube(it, 'grip_high', L_, BL, [(.420, r * 1.03), (.645, r * 1.03)]); cord(it, 'high_cord', r * 1.03, .440, .640, 2); it.turned('high_ring', M, S_, [(.408, r), (.414, r * 1.24), (.424, r * 1.10), (.434, r * 1.24), (.440, r)], n=8, cap=(False, False), closed=False, smooth=12)
    it.parts = [p for p in it.parts if not p['name'].startswith('langet')]; q = Px(1433, 318, .728, .00157, .00205)
    it.plate('blade', M, S_, q.pts('1461,11:0 1457,60:3 1457,262:5 1450,280:9 1450,318:15 1414,318:15 1408,306:0 1412,200:0 1423,112:0 1440,52:0'), lines=[q.pts('1461,11:0 1444,95:10 1436,200:12 1432,290:14 1432,318:19'), q.pts('1408,306:0 1432,290:14')], regions=[([p[:2] for p in q.pts('1461,5 1444,95 1436,200 1432,290 1408,310 1390,300 1390,100')], SH)], smooth=10)
    it.plate('hook', M, S_, q.pts('1440,300:14 1452,284:11 1468,277:8 1489,278:4 1505,289:0 1512,304:0 1493,293:4 1474,294:7 1460,304:10 1448,316:14'), lines=[q.pts('1444,308:17 1464,289:12 1489,285:7 1512,304:0')], smooth=10); it.empties['tip'] = (q(1461, 11)[0], 0, q(0, 11)[1]); return it


# ---- crossbow, shield, tools ----
def steel_crossbow():
    it = Item('steel_crossbow', 'Steel Crossbow'); Z = .076; X = -.500; B = lambda x, w, a, b: [(x, y * w, a + (b - a) * v) for y, v in ((-.6, 0), (.6, 0), (1, .22), (1, .82), (.7, 1), (-.7, 1), (-1, .82), (-1, .22))]
    it.loft('stock', 'oiled wood', TW, [B(-.480, .017, .048, .086), B(-.34, .020, .036, .088), B(-.16, .023, .032, .088), B(-.03, .019, .036, .082), B(.030, .021, .016, .080), B(.072, .023, .000, .082)], smooth=24); pistol(it, 'oiled wood', TW)
    q = Px(0, 0, 0, .001); it.loft('butt', M, S_, [[(x + (.012 if abs(z - .040) < .020 else 0) * -1, y, z) for x, y, z in B(x, w, a, b)] for x, w, a, b in ((.056, .0245, .000, .084), (.066, .0265, -.004, .085), (.086, .0275, -.008, .088), (.102, .0275, -.010, .090))], smooth=14, fcol=[S_] * 8 + [BL] * 8 + [S_] * 8 + [S_, SH])
    it.plate('lock', M, S_, q.pts('-330,-66:25 -314,-78:25 -238,-80:26 -222,-100:26 -196,-112:20 -132,-112:20 -104,-92:26 -20,-74:23 -6,-62:23 -22,-52:23 -110,-52:26 -230,-50:26 -314,-54:25'), smooth=10); studs(it, 'pin', [(x, s * .0255, z) for s in (-1, 1) for x, z in ((-.300, .066), (-.040, .063))], .0040); [p.update(col=BS, mat='brass') for p in it.parts[-4:]]
    box(it, 'rail', M, SH, -.560, -.120, .0110, .082, .098, .003); it.rod('trigger_guard', M, S_, [(-.118, 0, .036), (-.128, 0, .012), (-.106, 0, -.016), (-.056, 0, -.016), (-.030, 0, .012), (-.040, 0, .036)], lambda i, t: [(a * .0050, b * .0080) for a, b in ((1, 0), (0, 1), (-1, 0), (0, -1))], smooth=10)
    box(it, 'bow_block', M, S_, X - .034, X + .030, .031, .046, .106, .008); it.loft('nose', M, S_, [[(x, a, .076 + b) for a, b in circle(4, k, turn=0)] for x, k in ((-.528, .034), (-.565, .024), (-.645, .007))], smooth=10)
    for sy in (-1, 1):
        n = 'lxr'[sy + 1]; P = [(X, .020), (X - .012, .080), (X - .004, .150), (X + .012, .200), (X + .022, .222), (X + .072, .300)]; H = (.027, .029, .025, .021, .019, .0115); T = (.0145, .0155, .0140, .0125, .0118, .0085)
        it.rod('limb_' + n, M, S_, [(x, sy * y, Z) for x, y in P], lambda i, t: [(a * H[i], b * T[i]) for a, b in ((1, 0), (0, 1), (-1, 0), (0, -1))], up=(0, 0, 1), smooth=10, fcol=[(BL if k == 3 else c) for k in range(5) for c in (S_, S_, S_, S_)] + [S_, S_]); it.rod('root_' + n, M, SH, [(X - .003, sy * y, Z) for y in (.030, .036, .052, .058)], lambda i, t: [(a * (.029, .034, .034, .030)[i], b * (.018, .022, .022, .018)[i]) for a, b in ((1, .5), (.6, 1), (-.6, 1), (-1, .5), (-1, -.5), (-.6, -1), (.6, -1), (1, -.5))], up=(0, 0, 1), smooth=12)
        it.turned('nock_' + n, M, SH, [(Z - .016, .011), (Z - .011, .0155), (Z + .011, .0155), (Z + .016, .011)], n=6, smooth=12); it.parts[-1]['v'] = [v + Vector((X + .076, sy * .303, 0)) for v in it.parts[-1]['v']]
    string(it, X + .080, .300, Z); it.empties.update(grip_L=(-.27, 0, .055), tip=(-.645, 0, Z)); return it
def steel_shield():
    it = Item('steel_shield', 'Steel Shield'); q = Px(482, 600, 0, .00150, .00178); W = dish(.062, .32, .55); G = sym(ax(q.pts('482,866 535,800 582,710 608,610 618,500 619,392 482,331')))
    it.plate('body', M, S_, sym(ax(q.pts('482,897:9 542,822:9 592,726:9 621,612:9 634,490:9 635,384:9 482,312:9'))), lines=[*sunk([p[:2] for p in G], .0165, .0065, .004), q.pts('482,850:14 482,700:21 482,450:23 482,345:16'), *both(q.pts('494,838:10.5 494,700:12.5 494,450:13 494,350:11'))], regions=[([p[:2] for p in q.pts('494,838 494,350 482,345 470,350 470,838 482,850')], SH), ([p[:2] for p in G], S_)] , warp=W, smooth=12); b = it.parts[-1]; b['fcol'] = [SH if c == S_ and not _in(f, b, G) else c for c, f in zip(b['fcol'], b['f'])]
    it.plate('band', M, BL, [(x, z, .0165) for x, z in [p[:2] for p in q.pts('352,456 352,506 482,580 612,506 612,456 482,530')]], inset=(.0050, .0205), edge=SH, lines=[q.pts('482,541:27 482,568:27')], warp=W, smooth=12); it.arm_fittings('dark leather', '#33261f', wider=.018); return it
def _in(f, b, G):
    c = sum((b['v'][i] for i in f), Vector()) / len(f); x, y = c.x, c.z; return sum((a[1] > y) != (d[1] > y) and x < (d[0] - a[0]) * (y - a[1]) / (d[1] - a[1]) + a[0] for a, d in zip(G, G[1:] + G[:1])) % 2 == 1
def tool(it, zb, zt, r, top, n):
    it.turned('foot', M, S_, [(zb, 0), (zb + .018, r * 1.46), (zb + .030, r * 1.48), (zb + .040, r * 1.42), (zb + .058, r * 1.20)], n=8, smooth=12, fcol=[SH] * 8 + [S_] * 8 + [BL] * 8 + [S_] * 8 + [S_, S_]); [it.turned(k, M, SH, [(z - .008, r * 1.12), (z - .006, r * 1.26), (z + .006, r * 1.26), (z + .008, r * 1.12)], n=8, smooth=12) for k, z in (('ring_low', zb + .062), ('ring_high', top))]
    tube(it, 'grip', 'dark leather', LE, [(zb + .060, r * 1.0), (top, r * 1.0)]); cord(it, 'cord', r * 1.0, zb + .072, top - .010, n, LH, 'dark leather', .0040); tube(it, 'haft', 'oiled wood', TW, [(top, r * .96), (zt - .10, r * 1.0), (zt - .006, r * 1.06)]); it.turned('haft_end', 'oiled wood', TW, [(zt - .008, r * 1.10), (zt, r * 1.06), (zt + .004, r * .90)], n=8, smooth=30)
def langet(it, q, cx, y0, y1, h):
    it.plate('langets', M, S_, q.pts(f'{cx - 12},{y0}:{h} {cx + 12},{y0}:{h} {cx + 12},{y1 - 12}:{h - 2} {cx},{y1}:{h - 2} {cx - 12},{y1 - 12}:{h - 2}'), smooth=10); studs(it, 'rivet', [(0, s * (h - 1) / 1000, q(0, y)[1]) for s in (-1, 1) for y in (y1 - 22, y1 - 56)], .0045); [p.update(col=BS, mat='brass') for p in it.parts[-4:]]
def steel_hatchet():
    it = Item('steel_hatchet', 'Steel Hatchet'); q = Px(1056, 270, .448, .00108, .00118); Z = lambda y: q(0, y)[1]; tool(it, -.140, Z(222), .0190, .118, 3)
    it.plate('blade', M, S_, q.pts('893,226:0 912,229:5 970,240:11 1026,244:18 1026,304:18 968,322:12 925,344:6 898,363:0 889,295:0'), lines=[q.pts('893,226:0 912,240:8 907,292:9.5 920,338:7 898,363:0'), q.pts('912,240:8 970,262:15 1026,272:20'), q.pts('920,338:7 970,302:15 1026,290:20')], regions=[([p[:2] for p in q.pts('893,220 912,240 907,292 920,338 898,370 870,300')], SH)], smooth=10)
    V = chev(q, 1057, 30, 257, 18, 17, 31, 31); it.plate('eye', M, S_, q.pts('1018,244:28 1026,236:26 1090,236:26 1098,244:28 1098,282:28 1086,302:25 1028,302:25 1018,282:28'), lines=[V[0]], regions=[V[1]], smooth=10); langet(it, q, 1056, 292, 442, 23); it.empties['tip'] = (0, 0, Z(222) + .004); return it
def steel_pickaxe():
    it = Item('steel_pickaxe', 'Steel Pickaxe'); q = Px(1377, 95, .500, .00104, .00098); Z = lambda y: q(0, y)[1]; tool(it, -.225, Z(50), .0195, .140, 4)
    H = '1410,64:19 1500,77:13 1575,99:8 1627,125:0 1525,118:9 1410,120:19'
    for n, s in (('r', 1), ('l', -1)): P = lambda t: [(s * p[0], *p[1:]) for p in q.pts(t)]; it.plate('point_' + n, M, S_, P(H), lines=[P('1410,92:25 1510,98:17 1580,110:10 1627,125:0')], regions=[([p[:2] for p in P('1400,92 1510,98 1580,110 1640,130 1575,80 1400,50')], SH)], smooth=10)
    V = chev(q, 1377, 34, 100, 18, 17, 34, 34); it.plate('eye', M, S_, q.pts('1333,66:31 1341,57:29 1413,57:29 1421,66:31 1421,108:31 1404,138:27 1350,138:27 1333,108:31'), lines=[V[0]], regions=[V[1]], smooth=10); langet(it, q, 1377, 130, 298, 24); it.empties['tip'] = (0, 0, Z(50) + .004); return it
ITEMS = [steel_dagger, steel_sword, steel_curved_sword, steel_greatsword, steel_mace, steel_warhammer, steel_battleaxe, steel_spear, steel_polearm, steel_crossbow, steel_shield, steel_hatchet, steel_pickaxe]
