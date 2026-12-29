# Iron: practical forge work. Square bars, flat plates riveted on, chamfered blocks over round ash wood, straps of brown leather.
from families.common import *
from families.ashsteel import strap as leather
I_, IH, ID, RV, WD, WB, LE, LH = '#5d5853', '#9a8676', '#46423f', '#a18872', '#80502f', '#6b412a', '#5b3423', '#7a4a33'
M, W_, L_ = 'iron', 'ash wood', 'brown leather'
def blk(it, name, x0, x1, z0, z1, y, c=.004, col=I_, y0=None, light=IH, mat=M):
    """Forged block with a chamfered front and back; the chamfers carry the worn edge."""
    y0 = -y if y0 is None else y0; R = lambda d, yy: [(x0 + d, yy, z0 + d), (x1 - d, yy, z0 + d), (x1 - d, yy, z1 - d), (x0 + d, yy, z1 - d)]; it.loft(name, mat, col, [R(c, y0), R(0, y0 + c), R(0, y - c), R(c, y)], smooth=10, fcol=[light] * 4 + [col] * 4 + [light] * 4 + [col, col])
def riv(it, name, P, y, s=.0050, sides=(-1, 1)):
    """Domed rivets on front and back, at half depth y."""
    for sy in sides:
        for i, (x, z) in enumerate(P): it.part(f'{name}_{"fxb"[sy + 1]}{i}', M, RV, [(x + s * math.cos(a), sy * (y - .001), z + s * math.sin(a)) for a in [(j + .5) / 5 * TAU for j in range(5)]] + [(x, sy * (y + s * .62), z)], [(j, (j + 1) % 5, 5) for j in range(5)] + [(4, 3, 2, 1, 0)], smooth=60)
def wrap(it, r, spans, w=.0062):
    for i, (a, b) in enumerate(spans): leather(it, f'strap_{i}', r, a, b, w, .5 + 3 * (i % 2)); it.parts[-1].update(mat=L_, col=LH)
def cuff(it, name, z, r, h=.012, two=False, rivet=True): blk(it, name, -r, r, z - h, z + h, r * .96, .0035); rivet and riv(it, name + '_rivet', [(s * .0085, z) for s in (-1, 1)] if two else [(0, z)], r * .96, .0044)
def pommel(it, z0, z1, x=.028, y=.024): blk(it, 'pommel', -x, x, z0, z1, y, .0060); riv(it, 'pommel_rivet', [(s * x * .38, (z0 + z1) / 2) for s in (-1, 1)], y, .0048)
def guard(it, z, w, h, e, m, y, rivet=True):
    """Bar with square ends and a riveted block in the middle; e: width of the ends, m: half width of the middle."""
    blk(it, 'guard_bar', -w + e * .6, w - e * .6, z - h * .68, z + h * .68, y * .66, .0025); [blk(it, 'guard_end_' + n, min(a, b), max(a, b), z - h, z + h, y * .92, .0035) for n, a, b in (('l', -w, -w + e), ('r', w, w - e))]; blk(it, 'guard_block', -m, m, z - h * 1.02, z + h * 1.02, y, .0040); rivet and riv(it, 'guard_rivet', [(s * m * .42, z) for s in (-1, 1)], y, .0046)
def grip(it, z0, z1, r=.0184): tube(it, 'grip', W_, WD, [(z0, r * .96), (z1, r * .96)])
def blade(it, q, rim, w, h): it.plate('blade', M, I_, q.pts(rim), inset=(w, h), edge=IH, smooth=10)

def iron_dagger():
    it = Item('iron_dagger', 'Iron Dagger'); q = Px(275, 622, .072, .001665, .00165); blade(it, q, '275,449:0 295,486:0 299,628:0 251,628:0 255,486:0', .0110, .0068); blk(it, 'plate', *q(264, 0)[:1], *q(287, 0)[:1], .080, q(0, 556)[1], .0105, .0025); riv(it, 'plate_rivet', [(0, q(0, y)[1]) for y in (567, 588)], .0105, .0044)
    guard(it, .061, .082, .0115, .024, .024, .0200); grip(it, -.070, .048, .0176); wrap(it, .0176, [(-.040, -.022), (-.012, .006)]); blk(it, 'collar', -.0205, .0205, .030, .050, .0196, .003); pommel(it, -.092, -.062, .026, .022); it.empties['tip'] = (0, 0, .36); return it
def iron_sword():
    it = Item('iron_sword', 'Iron Sword'); q = Px(606, 589, .092, .001513, .00142); blade(it, q, '606,108:0 636,164:0 637,592:0 575,592:0 576,164:0', .0165, .0082); blk(it, 'root', *q(573, 0)[:1], *q(641, 0)[:1], .080, q(0, 561)[1], .0105, .0025); blk(it, 'plate', *q(591, 0)[:1], *q(626, 0)[:1], .120, q(0, 497)[1], .0128, .0028); riv(it, 'plate_rivet', [q(600, 510), q(616, 510), q(608, 544)], .0128, .0048)
    guard(it, .072, .112, .0150, .031, .034, .0230); grip(it, -.086, .056); wrap(it, .0184, [(-.056, -.036), (-.030, -.010), (-.004, .016)]); cuff(it, 'collar', .046, .0215, .0110); pommel(it, -.117, -.080); it.empties['tip'] = (0, 0, .82); return it
def iron_curved_sword():
    it = Item('iron_curved_sword', 'Iron Curved Sword'); q = Px(952, 589, .092, .001490, .00142, mirror=True)
    it.plate('blade', M, I_, q.pts('980,592:0:9 977,490:0:12 983,440:0:14 995,391:0:15 1028,298:0:16 1054,219:0:16 1062,162:0:15 1060,101:0:8 999,127:0:9 975,200:7:0 950,265:7:0 932,340:7:0 922,420:7:0 921,468:7:0 922,592:7:0'), inset=(0., .0078), edge=IH, smooth=10)
    it.plate('back_plate', M, I_, q.pts('963,207:11 991,212:11 975,290:11 958,370:11 950,420:11 945,467:11 917,466:11 924,391:11 938,310:11'), inset=(.0030, .0128), edge=IH, smooth=12); riv(it, 'back_rivet', [q(976, 221), q(931, 453)], .0128, .0042)
    blk(it, 'root', *sorted((q(919, 0)[0], q(985, 0)[0])), .080, q(0, 565)[1], .0105, .0025); blk(it, 'plate', *sorted((q(935, 0)[0], q(964, 0)[0])), .124, q(0, 503)[1], .0128, .0028); riv(it, 'plate_rivet', [q(949, 517), q(949, 550)], .0128, .0048)
    guard(it, .072, .108, .0150, .031, .033, .0230); grip(it, -.086, .056); wrap(it, .0184, [(-.056, -.036), (-.030, -.010), (-.004, .016)]); cuff(it, 'collar', .046, .0215, .0110); pommel(it, -.117, -.080); it.empties['tip'] = (*q(1060, 101)[:1], 0, .82); return it
def iron_greatsword():
    it = Item('iron_greatsword', 'Iron Greatsword'); q = Px(1358, 520, .105, .002345, .00160); X = lambda x: q(x, 0)[0]; Z = lambda y: q(0, y)[1]; blade(it, q, '1358,19:0 1404,66:0 1404,522:0 1312,522:0 1312,66:0', .0260, .0110)
    it.plate('shoulder', M, I_, sym(ax(q.pts('1358,524:14 1434,524:14 1434,499:14 1424,496:14 1417,481:14 1410,479:14 1410,427:14 1358,427:14'))), inset=(.0032, .0165), edge=IH, smooth=10); blk(it, 'cross', X(1319), X(1398), Z(476), Z(450), .0205, .0030); riv(it, 'cross_rivet', [(X(x), Z(462)) for x in (1330, 1386)], .0205, .0052); blk(it, 'plate', X(1340), X(1377), .110, Z(372), .0230, .0035); riv(it, 'plate_rivet', [q(1350, 384), q(1367, 384), q(1358, 418)], .0230, .0056)
    guard(it, .086, .200, .0215, .050, .050, .0300); r = .0194; grip(it, -.250, .072, r); wrap(it, r, [(.004, .026), (-.030, -.008), (-.170, -.148), (-.206, -.184)]); cuff(it, 'collar', .057, .0235, .0120); cuff(it, 'ring', -.092, .0235, .0120, True); pommel(it, -.290, -.236, .034, .029); it.empties.update(grip_L=(0, 0, -.18), tip=(0, 0, 1.28)); return it


# ---- hafted ----
def haft(it, zb, zt, r, L, C, foot=.056):
    """Round wood, a square foot, a leather wrap L with three slanting straps, square collars at C."""
    tube(it, 'haft', W_, WD, [(zb + .02, r * .97), (zt, r * .97)]); blk(it, 'foot', -r * 1.5, r * 1.5, zb, zb + foot, r * 1.42, .0060); riv(it, 'foot_rivet', [(s * .010, zb + foot * .48) for s in (-1, 1)], r * 1.42, .0048)
    a, b = L; tube(it, 'leather', L_, LE, [(a, r * 1.06), (b, r * 1.06)]); n = max(3, round((b - a) / .085)); s = (b - a) / n; wrap(it, r * 1.06, [(a + s * i + .010, a + s * (i + 1) - .008) for i in range(n)], .0085)
    for i, z in enumerate(C): cuff(it, f'collar_{i}', z, r * 1.36, .0140)
def iron_mace():
    it = Item('iron_mace', 'Iron Mace'); r = .0186; haft(it, -.190, .52, r, (-.110, .150), (-.122, .163, .400)); z = .576; blk(it, 'core', -.040, .040, z - .058, z + .056, .040, .007)
    for i in range(6):
        t = turnz(i * TAU / 6 - math.pi / 2); up = .020 if i % 2 == 0 else -.024      # three blocks sit high and three low, the front one high
        R = lambda x, w, h, d: [t(x, -w, z + d - h), t(x, w, z + d - h), t(x, w, z + d + h), t(x, -w, z + d + h)]; it.loft(f'block_{i}', M, I_, [R(.024, .016, .024, up * .4), R(.076, .027, .038, up), R(.098, .027, .038, up), R(.107, .019, .030, up)], smooth=10, fcol=[I_] * 8 + [IH] * 4 + [I_, I_])
    riv(it, 'face_rivet', [(s * .0095, z + .020) for s in (-1, 1)], .107, .0050, (-1,)); riv(it, 'back_rivet', [(s * .0095, z - .024) for s in (-1, 1)], .107, .0050, (1,)); blk(it, 'crown', -.032, .032, z + .052, z + .084, .032, .006); blk(it, 'cap', -.019, .019, z + .080, z + .104, .019, .004); it.empties['tip'] = (0, 0, z + .104); return it
def two(it, zt): haft(it, -.270, zt, .0192, (-.130, .236), (-.144, .250, .452), .062); it.empties['grip_L'] = (0, 0, .18)
def iron_warhammer():
    it = Item('iron_warhammer', 'Iron Warhammer'); two(it, .56); q = Px(533, 372, .630, .00164, .00170); X = lambda x: q(x, 0)[0]; Z = lambda y: q(0, y)[1]
    box(it, 'face', M, I_, X(400), X(500), .076, Z(436), Z(313), .017, fcol=[IH] * 8 + [I_] * 8 + [ID] * 8 + [I_, ID]); riv(it, 'face_rivet', [q(x, y) for x in (437, 477) for y in (342, 401)], .076, .0066); blk(it, 'eye', X(498), X(568), Z(428), Z(325), .050, .007); blk(it, 'plate', X(512), X(567), Z(391), Z(361), .058, .004); riv(it, 'plate_rivet', [q(523, 376), q(555, 376)], .058, .0052)
    N = lambda x, y, z0, z1: [(X(x), a, b) for a, b in ((-y, z0), (y, z0), (y, z1), (-y, z1))]; it.loft('neck', M, ID, [N(562, .040, Z(414), Z(338)), N(596, .026, Z(398), Z(350))], smooth=10); blk(it, 'counterweight', X(592), X(628), Z(413), Z(336), .040, .006); riv(it, 'weight_rivet', [q(610, 361), q(610, 387)], .040, .0052); blk(it, 'cap', X(510), X(556), Z(328), Z(293), .034, .006); it.empties['tip'] = (0, 0, Z(293)); return it
def iron_battleaxe():
    it = Item('iron_battleaxe', 'Iron Battleaxe'); two(it, .56); q = Px(882, 372, .640, .00172, .00184); X = lambda x: q(x, 0)[0]; Z = lambda y: q(0, y)[1]
    it.plate('blade', M, I_, q.pts('741,304:0:22 824,320:9:0 876,326:13:0 876,411:13:0 812,412:11:0 809,461:8:0 741,477:0:22 736,390:0:24'), inset=(0., .0088), edge=IH, smooth=10); blk(it, 'plate', X(805), X(868), Z(388), Z(349), .0215, .004); riv(it, 'plate_rivet', [q(820, 368), q(851, 368)], .0215, .0056)
    blk(it, 'eye', X(862), X(908), Z(427), Z(322), .036, .005); blk(it, 'clamp', X(873), X(907), Z(419), Z(320), .044, .004); riv(it, 'clamp_rivet', [q(890, 336), q(890, 404)], .044, .0056); blk(it, 'neck', X(900), X(922), Z(392), Z(343), .024, .003, ID); blk(it, 'counterweight', X(919), X(955), Z(403), Z(332), .036, .006); riv(it, 'weight_rivet', [q(937, 350), q(937, 383)], .036, .0056); blk(it, 'cap', X(863), X(901), Z(326), Z(296), .030, .005); it.empties['tip'] = (0, 0, Z(296)); return it
def iron_spear():
    it = Item('iron_spear', 'Iron Spear'); haft(it, -.880, .74, .0184, (-.135, .150), (.163, .460, .705)); q = Px(1146, 255, .772, .00212, .00184)
    it.plate('head', M, I_, sym(ax(q.pts('1146,257:16 1158,257:15 1160,236:13 1184,211:0 1146,63:0'))), lines=[ax(q.pts('1146,257:19 1146,207:25 1146,63:0')), *both(q.pts('1184,211:0 1146,207:25'))], regions=[([p[:2] for p in q.pts('1146,207 1200,209 1146,40')], '#6c665f')], smooth=10); blk(it, 'socket', -.026, .026, .716, .780, .025, .004); riv(it, 'socket_rivet', [(0, .752)], .025, .0048); it.empties['tip'] = (0, 0, q(0, 63)[1]); return it
def iron_polearm():
    it = Item('iron_polearm', 'Iron Polearm'); haft(it, -.880, .90, .0184, (-.135, .150), (.163, .460, .690)); q = Px(1478, 192, .846, .00196, .00178); X = lambda x: q(x, 0)[0]; Z = lambda y: q(0, y)[1]
    it.plate('cleaver', M, I_, q.pts('1328,118:0:26 1351,119:5:0 1380,132:8:0 1384,147:9:0 1412,157:9:0 1470,162:10:0 1470,218:10:0 1408,228:9:0 1405,270:7:0 1329,308:0:26 1326,212:0:28'), inset=(0., .0080), edge=IH, smooth=10); it.plate('strap_plate', M, I_, q.pts('1384,157:15 1462,157:15 1462,222:15 1441,222:15 1441,186:15 1384,186:15'), inset=(.0028, .0175), edge=IH, smooth=10); riv(it, 'strap_rivet', [q(1395, 172), q(1452, 206)], .0175, .0052)
    blk(it, 'clamp', X(1464), X(1497), Z(230), Z(154), .0320, .004); riv(it, 'clamp_rivet', [q(1480, 169), q(1480, 214)], .0320, .0054); blk(it, 'counterweight', X(1492), X(1538), Z(212), Z(179), .024, .005)
    it.plate('spike', M, I_, sym(ax([(x - q(1471, 0)[0], *p) for x, *p in q.pts('1471,162:13 1484,162:13 1484,134:11 1496,113:0 1471,5:0')])), lines=[ax([(x - q(1471, 0)[0], *p) for x, *p in q.pts('1471,162:16 1471,111:18 1471,5:0')]), *both([(x - q(1471, 0)[0], *p) for x, *p in q.pts('1496,113:0 1471,111:18')])], smooth=10); it.empties['tip'] = (0, 0, q(0, 5)[1]); return it


# ---- crossbow, shield, tools ----
def iron_crossbow():
    it = Item('iron_crossbow', 'Iron Crossbow'); Z = .076; X = -.500; B = lambda x, w, a, b: [(x, -w, a), (x, w, a), (x, w, b), (x, -w, b)]
    it.loft('stock', W_, WD, [B(-.500, .0180, .046, .086), B(-.300, .0195, .042, .087), B(-.050, .0195, .038, .086), B(.020, .0190, .022, .082), B(.080, .0215, .002, .084)], smooth=20); pistol(it, W_, WD)
    blk(it, 'fore_iron', -.470, -.365, .042, .090, .0230, .003, ID); blk(it, 'band_front', -.372, -.330, .036, .092, .0262, .004); riv(it, 'band_rivet', [(-.351, .064)], .0262, .0052); blk(it, 'lock', -.205, -.062, .038, .098, .0275, .004); blk(it, 'lock_lid', -.222, -.075, .096, .120, .0220, .005); blk(it, 'lock_band', -.212, -.172, .032, .101, .0305, .004); blk(it, 'band_rear', -.050, -.012, .030, .092, .0265, .004); riv(it, 'rear_rivet', [(-.031, .062)], .0265, .0050); blk(it, 'butt', .064, .102, -.008, .092, .0280, .005); riv(it, 'butt_rivet', [(.083, .026), (.083, .060)], .0280, .0050)
    blk(it, 'rail', -.560, -.200, .084, .096, .0100, .002, IH); it.rod('trigger_guard', M, I_, [(-.108, 0, .042), (-.098, 0, -.008), (-.046, 0, -.012), (-.036, 0, .040)], lambda i, t: [(a * .0055, b * .0085) for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))], smooth=10); blk(it, 'bow_block', X - .034, X + .034, .040, .108, .032, .006); blk(it, 'nose', -.640, -.520, .058, .090, .0130, .005)
    for sy in (-1, 1):
        n = 'lxr'[sy + 1]; P = [(X, .024), (X - .014, .125), (X - .006, .150), (X + .072, .300)]; H = (.026, .026, .025, .018); T = (.0140, .0140, .0140, .0105)
        it.rod('limb_' + n, M, I_, [(x, sy * y, Z) for x, y in P], lambda i, t: [(a * H[i], b * T[i]) for a, b in ((1, .72), (.80, 1), (-.80, 1), (-1, .72), (-1, -.72), (-.80, -1), (.80, -1), (1, -.72))], up=(0, 0, 1), smooth=10, fcol=[c for _ in range(3) for c in (IH, I_, IH, I_, IH, I_, IH, I_)] + [I_, I_])
        blk(it, 'end_' + n, X + .058, X + .092, Z - .024, Z + .024, sy * .303 + .017, .004, y0=sy * .303 - .017)
    string(it, X + .080, .300, Z); it.empties.update(grip_L=(-.27, 0, .055), tip=(-.640, 0, Z)); return it
def iron_shield():
    it = Item('iron_shield', 'Iron Shield'); q = Px(442, 645, 0, .00122, .00112); X = lambda x: q(x, 0)[0]; Z = lambda y: q(0, y)[1]
    for i, (a, b) in enumerate(((232, 373), (377, 497), (501, 652))): blk(it, f'board_{i}', X(a), X(b), Z(868), Z(422), .0110, .0035, (WD, WB, WD)[i], light=WB, mat=W_)      # three separate boards
    F = .0200; bar = lambda n, a, b, c, d: blk(it, n, X(a), X(b), Z(d), Z(c), F, .0045)
    bar('bar_top', 262, 624, 406, 463); bar('bar_low', 262, 624, 827, 884); bar('bar_left', 211, 268, 460, 830); bar('bar_right', 618, 674, 460, 830); blk(it, 'bar_middle', X(262), X(624), Z(671), Z(614), .0180, .004, y0=-.0180)
    for n, x, y in ((a + b, x, y) for a, x in (('l', 237), ('r', 648)) for b, y in (('t', 435), ('m', 642), ('b', 853))): blk(it, 'corner_' + n, X(x - 32), X(x + 32), Z(y + 33), Z(y - 33), .0265, .0050); riv(it, 'corner_rivet_' + n, [(X(x), Z(y + d)) for d in (-11, 11)], .0265, .0066, (-1,))
    blk(it, 'middle_plate', X(415), X(475), Z(676), Z(608), .0165, .0045, y0=-.0245); riv(it, 'middle_rivet', [q(445, 632), q(445, 656)], .0245, .0066, (-1,)); blk(it, 'patch', X(485), X(568), Z(549), Z(477), .0040, .0035, y0=-.0170); riv(it, 'patch_rivet', [q(502, 495), q(550, 495), q(527, 528)], .0170, .0066, (-1,)); it.arm_fittings('dark leather', '#33261f', wider=.018); return it
def tool(it, zb, zt, r, a, b, foot=.058):
    tube(it, 'haft', W_, WD, [(zb + .02, r * .98), (zt - .006, r * 1.04)]); it.turned('haft_end', W_, WD, [(zt - .010, r * 1.06), (zt, r * 1.02), (zt + .003, r * .86)], n=8, smooth=30); blk(it, 'foot', -r * 1.40, r * 1.40, zb, zb + foot, r * 1.34, .0055); riv(it, 'foot_rivet', [(s * .010, zb + foot * .5) for s in (-1, 1)], r * 1.34, .0048)
    n = round((b - a) / .062); s = (b - a) / n; wrap(it, r, [(a + s * i, a + s * (i + 1) - .004) for i in range(n)], .0120); it.turned('leather_top', L_, LE, [(b + .004, r * 1.0), (b + .006, r * 1.14), (b + .026, r * 1.14), (b + .028, r * 1.0)], n=8, smooth=30, cap=(False, False), closed=False); riv(it, 'leather_rivet', [(0, b + .016)], r * 1.06, .0045, (-1,))
def iron_hatchet():
    it = Item('iron_hatchet', 'Iron Hatchet'); q = Px(1090, 305, .420, .00116, .00116); X = lambda x: q(x, 0)[0]; Z = lambda y: q(0, y)[1]; tool(it, -.140, Z(249), .0192, -.074, .098)
    it.plate('blade', M, I_, q.pts('915,250:0:27 1022,265:8:0 1054,264:12:0 1054,342:12:0 1019,344:10:0 1004,400:7:0 1002,421:0:16 917,429:0:24 911,340:0:27'), inset=(0., .0075), edge=IH, smooth=10); blk(it, 'poll', X(1048), X(1157), Z(343), Z(264), .0235, .004); blk(it, 'plate', X(1051), X(1130), Z(347), Z(262), .0290, .004); riv(it, 'plate_rivet', [q(1068, 290), q(1111, 290), q(1089, 324)], .0290, .0056)
    blk(it, 'sleeve', X(1059), X(1116), Z(396), Z(338), .0215, .003, ID); blk(it, 'ferrule', X(1051), X(1124), Z(427), Z(391), .0260, .004); riv(it, 'ferrule_rivet', [q(1070, 409), q(1106, 409)], .0260, .0048); it.empties['tip'] = (0, 0, Z(249)); return it
def iron_pickaxe():
    it = Item('iron_pickaxe', 'Iron Pickaxe'); q = Px(1375, 98, .505, .00106, .00100); X = lambda x: q(x, 0)[0]; Z = lambda y: q(0, y)[1]; tool(it, -.225, Z(35), .0196, -.150, .120, .062); D = lambda x, y, z0, z1: [(x, -y, Z(z1)), (x, y, Z(z1)), (x, y, Z(z0)), (x, -y, Z(z0))]
    for n, s in (('r', 1), ('l', -1)): it.loft('point_' + n, M, I_, [D(s * q(1375 + d, 0)[0], y, a, b) for d, y, a, b in ((84, .0190, 63, 115), (150, .0165, 73, 119), (202, .0125, 92, 127), (258, .0040, 118, 133))], smooth=10, fcol=[c for k in range(3) for c in ((IH if k == 2 else I_),) * 4] + [I_, IH]); a, b = sorted((s * X(1412), s * X(1463))); blk(it, 'arm_' + n, a, b, Z(122), Z(57), .0235, .004)
    blk(it, 'block', X(1331), X(1422), Z(147), Z(51), .0320, .005); riv(it, 'block_rivet', [q(1352, 81), q(1399, 81), q(1376, 118)], .0320, .0064); blk(it, 'sleeve', X(1340), X(1410), Z(178), Z(140), .0225, .003, ID); blk(it, 'ferrule', X(1331), X(1418), Z(213), Z(175), .0275, .004); riv(it, 'ferrule_rivet', [q(1353, 194), q(1396, 194)], .0275, .0052); it.empties['tip'] = (0, 0, Z(35)); return it
ITEMS = [iron_dagger, iron_sword, iron_curved_sword, iron_greatsword, iron_mace, iron_warhammer, iron_battleaxe, iron_spear, iron_polearm, iron_crossbow, iron_shield, iron_hatchet, iron_pickaxe]
