"""Worn metal sets on both fitting bodies. One class per family; every piece is its own collection so sheets can show it alone."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bodies import *
import bodies
SIDES = (('Left', 1), ('Right', -1))

class Iron:
    """Flat-topped helmet with a riveted cross band; boxy plates and square shoulders; square strapped cuffs; rectangular thigh plates; square toes."""
    m = 'iron'
    def __init__(s, b): s.b = b; s.k = b.H / 1.705; s.f = b.sex == 'female'
    def z(s, male, female): return female if s.f else male
    def helmet(s):
        b = s.b; top = b.H; Q = [b.V[i] for i in b.group('Head') if b.V[i].z > top - .10]; ya, yb = min(v.y for v in Q), max(v.y for v in Q); cy = (ya + yb) / 2; C = Vector((0, cy, 0)); X, Y = Vector((1, 0, 0)), Vector((0, -1, 0))
        rx, ry = max(abs(v.x) for v in Q) + .010, (yb - ya) / 2 + .011; R = lambda z, k=1., o=0.: boxy((Vector((0, cy, z)), X, Y, (-rx * k, rx * k, -ry * k, ry * k)), o, 3.4, 24)
        brow = top - .076; shell('skull', [R(brow, 1.0), R(top - .022, .985), R(top + .012, .90)], s.m, .005); shell('lid', [R(top + .008, .93), R(top + .016, .90), R(top + .017, .45), R(top + .0175, .02)], s.m, .004)
        shell('brow_band', [R(brow - .014, 1.0, .006), R(brow + .020, 1.0, .006)], s.m, .007)
        # cheek and neck guard: open at the face
        A = (math.radians(128), math.radians(412)); G = lambda z, k, o=0.: boxy((Vector((0, cy, z)), X, Y, (-rx * k, rx * k, -ry * k, ry * k)), o, 3.4, 22, *A)
        shell('guard', [G(top - s.z(.176, .216), 1.03, .004), G(top - .15, 1.0, .002), G(brow - .006, 1.0, .001)], s.m, .005, closed=False)
        slab('nasal', (0, cy - ry - .010, brow - .012), X, (0, 0, 1), 'M -1.2,1.6 L -1.0,-4.6 L 1.0,-4.6 L 1.2,1.6', s.m, .0055)
        for a, w in ((0, 'fore'), (1, 'side')):   # flat straps crossing over the crown
            L = ry if a == 0 else rx; D = Y if a == 0 else X; S = X if a == 0 else Y
            path_ = [(-L - .008, brow + .010), (-L * .985 - .008, top - .020), (-L * .90 - .004, top + .018), (0, top + .024), (L * .90 + .004, top + .018), (L * .985 + .008, top - .020), (L + .008, brow + .010)]
            shell('band_' + w, [[C + D * d + S * q + Vector((0, 0, z)) for d, z in path_] for q in (-.018, .018)], s.m, .005, closed=False)
            for d, z, n in ((L + .011, brow + .034, D), (-L - .011, brow + .034, -D)): stud(C + D * d + Vector((0, 0, z)), n, 'iron.edge')
        stud(C + Vector((0, 0, top + .0265)), Vector((0, 0, 1)), 'iron.edge', .010)
        for q in (-1, 1):
            for d in (-.045, .045): stud(C + Vector((q * (rx + .007), d, brow + .003)), Vector((q, 0, 0)), 'iron.edge', .0058)
    def torso(s):
        b = s.b; ids = b.group('Hips', 'Spine', 'LeftShoulder', 'RightShoulder', 'Neck'); X = Vector((1, 0, 0)); waist, neck = s.z(1.014, 1.061), s.z(1.521, 1.439); arm = b.B['LeftArm'][0].z
        b.skin('shirt', 'woad', lambda v, g: v.z > waist - .10 and v.z < neck - .004 and g.split('Hand')[0] not in ('Left', 'Right') and 'Leg' not in g and g != 'Head' and v.z > .93 * s.k and not ('ForeArm' in g and v.z < s.z(1.02, 1.0)), .007)
        up = Vector((0, 0, 1)); sec = lambda z, h=.018: b.section(Vector((0, .03, z)), Vector((0, .03, z + 1)), 0, ids, h); W = lambda z, lim: (lambda c: (c[0], c[1], c[2], (max(c[3][0], -lim), min(c[3][1], lim), c[3][2], c[3][3])))(sec(z))
        lim = s.z(.172, .140); lo, hi = waist + .105, arm + .022
        zs = [lo, lo + (hi - lo) * .35, lo + (hi - lo) * .68, hi]; S = [W(z, lim) for z in zs]; dep = (min(q[3][2] for q in S), max(q[3][3] for q in S)); wid = max(q[3][1] for q in S)
        for q, k in zip(S, (.90, .98, 1., .96)): pass
        bx = [(Vector((0, .03, z)), X, Vector((0, -1, 0)), (-wid * k, wid * k, dep[0] * d, dep[1] * d)) for z, k, d in zip(zs, (.93, 1., 1., .93), (.93, .99, 1., .90))]
        shell('breast', [boxy(q, .015, 4.6, 28) for q in bx], s.m, .007)
        fy = lambda i: bx[i][0].y - bx[i][3][3] - .015
        # upper and lower plate read as two overlapped sheets
        z0, z1 = zs[1], zs[3]; mid = (z0 + z1) / 2 - .012; lean = math.atan2(fy(3) - fy(1), z1 - z0)
        slab('chest_plate', (0, fy(2) - .0055, mid + .012), X, (0, math.sin(lean * .5), math.cos(lean * .5)), f'M {-wid * 78},{(z1 - z0) * 43} L {wid * 78},{(z1 - z0) * 43} L {wid * 84},{-(z1 - z0) * 48} L {-wid * 84},{-(z1 - z0) * 48}', s.m, .0065, curve=.15)
        w, h = wid * .80, (z1 - z0) * .5
        for q in (-1, 1):
            for dz in (h * .62, -h * .66): stud(Vector((q * w * .86, fy(2) - .0105 + .006 * (dz > 0) * 1.0, mid + .012 + dz)), Vector((0, -1, 0)), 'iron.edge', .0085)
        pk = s.z(1., .74)
        slab('patch', (wid * .34, fy(2) - .0125, mid - .018), X, up, ' '.join(w if ',' not in w else ','.join(str(round(float(v) * pk, 2)) for v in w.split(',')) for w in 'M -3.4,2.6 L 3.2,3.0 L 3.4,-2.8 L -3.2,-2.4'.split()), s.m, .004)
        for x, z in ((-.022, .016), (.021, .018), (.022, -.017)): stud(Vector((wid * .34 + x * pk, fy(2) - .0165, mid - .018 + z * pk)), Vector((0, -1, 0)), 'iron.edge', .0055 * pk)
        # belly lames and belt
        for i in range(2):
            za, zb = lo + .006 - .050 * i, lo - .052 - .050 * i; t = [W(z, lim + .02) for z in (za, zb)]; shell('lame', [boxy(q, .016 - .0025 * i, 4.2, 26) for q in t], s.m, .005)
        t = [W(z, .2) for z in (waist + .010, waist - .032)]; t = [(q[0], q[1], q[2], tuple((min if i in (0, 2) else max)(p[3][i] for p in t) for i in range(4))) for q in t]; shell('belt', [boxy(q, s.z(.022, .022), 3.6, 28) for q in t], 'softhide', .008); f = t[0][0].y - t[0][3][3] - .025
        slab('buckle', (0, f, waist - .011), X, up, 'M -3.0,2.3 L 3.0,2.3 L 3.0,-2.3 L -3.0,-2.3', s.m, .006); slab('buckle_in', (0, f - .0045, waist - .011), X, up, 'M -1.7,1.1 L 1.7,1.1 L 1.7,-1.1 L -1.7,-1.1', 'iron.dark', .003)
        c = [W(z, .10) for z in (hi - .004, hi + .034)]; nk = s.z(.072, .062); yk = bx[3]; ny = .052 if not s.f else .034
        yoke = [(hi - .004, .93, .90, 0.), (hi + .030, .80, .84, .3), (neck - .058, .56, .74, .7), (neck - .034, .40, .60, 1.)]
        shell('yoke', [boxy((Vector((0, .03 + (ny - .03) * u, z)), X, Vector((0, -1, 0)), (-wid * a, wid * a, dep[0] * d, dep[1] * d)), .015, 3.6, 28) for z, a, d, u in yoke], s.m, .006)
        shell('collar', [boxy((Vector((0, ny - .012 * (z > neck - .02), z)), X, Vector((0, -1, 0)), (-nk * k, nk * k, -nk * k * .95, nk * k * .95)), .012, 3.6, 22) for z, k in ((neck - .044, 1.10), (neck + s.z(-.018, .014), s.z(.96, 1.0)))], s.m, .006)
        # square shoulders: a box cap, one lame below
        for side, q in SIDES:
            h_, t_ = b.B[side + 'Arm']; A = (t_ - h_).normalized(); O = h_ + Vector((q * .004, -.004, .020)); out = Vector((q, 0, 0)); fr = Vector((0, -1, 0)); tilt = Vector((0, 0, 1))
            w_ = s.z(.078, .066); d_ = s.z(.084, .074)
            Rr = lambda x, zt, zb, k: [O + out * x + fr * (d_ * k) + tilt * zb, O + out * x + fr * (d_ * k) + tilt * (zt - .012), O + out * x + fr * (d_ * k * .82) + tilt * zt, O + out * x - fr * (d_ * k * .82) + tilt * zt, O + out * x - fr * (d_ * k) + tilt * (zt - .012), O + out * x - fr * (d_ * k) + tilt * zb]
            shell('pauldron', [Rr(-.092, .052, .004, .92), Rr(w_ * .50, .046, -.050, 1.05), Rr(w_ * 1.0, .034, -.074, 1.04), Rr(w_ * 1.08, -.060, -.084, 1.0)], s.m, .007, closed=False)
            ids_ = b.group(side + 'Arm'); s1, s2 = [b.section(h_, t_, t, ids_, .02) for t in (.16, .47)]
            shell('arm_lame', [boxy(s1, .020, 4.4, 20), boxy(s2, .013, 4.4, 20)], s.m, .005)
            for fd in (-1, 1): stud(O + out * (w_ * .50) + fr * (fd * (d_ * 1.05 + .001)) + tilt * -.014, fr * fd, 'iron.edge', .0075)
            stud(O + out * (w_ * 1.05) + tilt * -.018, out, 'iron.edge', .0075)
    def gloves(s):
        b = s.b
        for side, q in SIDES:
            b.skin('glove', 'softhide', lambda v, g: g.startswith(side + 'Hand') or (g == side + 'ForeArm' and v.z < s.z(1.0, 1.02)), .004)
            h, t = b.B[side + 'ForeArm']; ids = b.group(side + 'ForeArm'); S = [b.section(h, t, k, ids, .018) for k in (.42, .72, .97)]
            shell('cuff', [boxy(S[0], .020, 5, 20), boxy(S[1], .015, 5, 20), boxy(S[2], .013, 5, 20)], s.m, .006); shell('cuff_rim', [boxy(b.section(h, t, k, ids, .018), .025, 5, 20) for k in (.38, .47)], s.m, .006)
            shell('strap', [boxy(b.section(h, t, k, ids, .018), .0185, 5, 20) for k in (.66, .76)], 'softhide', .004)
            c = S[1]; fr = c[2]; P = c[0] + c[1] * ((c[3][0] + c[3][1]) / 2) + fr * (c[3][3] + .021); A = (h - t).normalized(); o = c[1] * q
            for k in (-.018, .018): stud(S[2][0] + S[2][1] * k + S[2][2] * (S[2][3][3] + .0145) + A * .016, S[2][2], 'iron.edge', .0058)
            slab('buckle', P, c[1] if fr.dot(c[1].cross(A)) > 0 else -c[1], A, 'M -1.4,1.3 L 1.4,1.3 L 1.4,-1.3 L -1.4,-1.3', s.m, .004)
            # back-of-hand plate, facing outward
            hh, ht = b.B[side + 'Hand']; ax = (hh - ht).normalized(); hs = b.section(hh, ht, .52, b.group(side + 'Hand'), .02); n = (out := Vector((q, 0, 0)) - ax * Vector((q, 0, 0)).dot(ax)).normalized(); r_ = max(abs((v - hs[0]).dot(n)) if (v - hs[0]).dot(n) > 0 else 0 for v in [b.V[i] for i in b.group(side + 'Hand')] if abs((v - hs[0]).dot(ax)) < .02)
            slab('hand_plate', hs[0] + n * (r_ + .007), ax.cross(n), ax, 'M -2.9,4.0 L 2.9,4.0 L 3.1,-3.6 L -3.1,-3.6', s.m, .005, curve=2.2)
    def legs(s):
        b = s.b; waist = s.z(1.014, 1.061); X = Vector((1, 0, 0)); hid = b.group('Hips', 'Spine', 'LeftUpLeg', 'RightUpLeg')
        b.skin('trousers', 'darkhide', lambda v, g: ('Leg' in g or g in ('Hips', 'Spine')) and v.z < waist + .012 and v.z > .15, .008)
        hip = b.B['LeftUpLeg'][0].z
        # riveted hip band and four square skirt plates
        S = [b.section(Vector((0, .02, z)), Vector((0, .02, z + 1)), 0, hid, .015) for z in (waist + .012, waist - .045, waist - .090)]; shell('hip_band', [boxy(q, .0155, 3.6, 28) for q in S], s.m, .006)
        q = b.section(Vector((0, .02, hip)), Vector((0, .02, hip + 1)), 0, hid, .03); fy, by = q[0].y - q[3][3], q[0].y - q[3][2]
        for d, y0 in ((-1, fy), (1, by)): slab('skirt_plate', (0, y0 + d * .018, waist - .135), (-d, 0, 0), (0, 0, 1), 'M -5.4,6.4 L 5.4,6.4 L 4.6,-7.4 L -4.6,-7.4', s.m, .006, curve=.9); stud(Vector((0, y0 + d * .024, waist - .085)), Vector((0, d, 0)), 'iron.edge')
        for side, sg in SIDES:
            h, t = b.B[side + 'UpLeg']; ids = b.group(side + 'UpLeg'); A = (h - t).normalized(); out = Vector((sg, 0, 0))
            wd = lambda k, o, a=(-34, 214): boxy(b.section(h, t, k, ids, .02), o, 4., 22, math.radians(a[0]), math.radians(a[1]))
            shell('thigh_plate', [wd(.16, .0115), wd(.46, .0125), wd(.74, .0115)], s.m, .007, closed=False)
            shell('hip_plate', [wd(-.12, .016, (-34, 112) if sg > 0 else (68, 214)), wd(.27, .0205, (-34, 112) if sg > 0 else (68, 214))], s.m, .006, closed=False)
            for k in (.30, .60): shell('strap', [boxy(b.section(h, t, k + e, ids, .02), .0088, 3, 14, math.radians(200), math.radians(340)) for e in (0, .06)], 'softhide', .003, closed=False)
            c = b.section(h, t, .48, ids); 
            for k, x in ((.30, -.6), (.30, .6), (.66, -.6), (.66, .6)):
                c = b.section(h, t, k, ids); rx = (c[3][1] - c[3][0]) / 2; stud(c[0] + c[1] * ((c[3][0] + c[3][1]) / 2 + x * rx) + c[2] * (c[3][3] + .0125), c[2], 'iron.edge', .0075)
            kn = b.B[side + 'Leg'][0]; h2, t2 = b.B[side + 'Leg']; ik = b.group(side + 'Leg', side + 'UpLeg'); ks = [b.section(kn + Vector((0, 0, dz)), kn + Vector((0, 0, dz + 1)), 0, ik, .015) for dz in (.074, .060, -.052, -.066)]
            R3 = lambda q, o: boxy(q, o, 5.2, 20, math.radians(-14), math.radians(194)); shell('knee', [R3(ks[0], .011), R3(ks[1], .020), R3(ks[2], .019), R3(ks[3], .011)], s.m, .006, closed=False)
            shell('knee_strap', [boxy(b.section(kn + Vector((0, 0, dz)), kn + Vector((0, 0, dz + 1)), 0, ik, .015), .0105, 3, 14, math.radians(185), math.radians(355)) for dz in (-.012, .018)], 'softhide', .003, closed=False)
            c = b.section(kn, kn + Vector((0, 0, 1)), 0, ik, .02); stud(c[0] + c[1] * ((c[3][0] + c[3][1]) / 2) + c[2] * (c[3][3] + .0215), c[2], 'iron.edge', .010)
    def boots(s):
        b = s.b
        for side, q in SIDES:
            h, t = b.B[side + 'Leg']; top = s.z(.335, .325); ids = b.group(side + 'Leg'); fid = b.group(side + 'Foot', side + 'Toe')
            b.skin('boot', 'darkhide', lambda v, g: g.startswith((side + 'Foot', side + 'Toe')) or (g == side + 'Leg' and v.z < top), .007)
            sec = lambda z: b.section(Vector((h.lerp(t, (h.z - z) / (h.z - t.z)).x, h.lerp(t, (h.z - z) / (h.z - t.z)).y, z)), Vector((h.lerp(t, (h.z - z) / (h.z - t.z)).x, h.lerp(t, (h.z - z) / (h.z - t.z)).y, z + 1)), 0, b.group(side + 'Leg', side + 'Foot'), .02)
            fp = lambda z, o: boxy(sec(z), o, 5, 20, math.radians(-10), math.radians(190))
            shell('shin', [fp(top + .055, .014), fp(top - .05, .011), fp(.150, .011)], s.m, .006, closed=False); shell('boot_cuff', [boxy(sec(z), .0105, 3.0, 22, *((math.radians(185), math.radians(355)))) for z in (top + .012, top - .022)], 'softhide', .005, closed=False)
            for z in (top + .030, .178): 
                c = sec(z)
                for x in (-.45, .45): stud(c[0] + c[1] * ((c[3][0] + c[3][1]) / 2 + x * (c[3][1] - c[3][0]) / 2) + c[2] * (c[3][3] + .0115), c[2], 'iron.edge', .0065)
            # square toe cap and sole, laid along the foot
            pts = [b.V[i] for i in fid]; ft, tt = b.B[side + 'Foot'][0], b.B[side + 'ToeBase'][1]; D = Vector((tt.x - ft.x, tt.y - ft.y, 0)).normalized(); S_ = Vector((-D.y, D.x, 0))
            d1 = max(p.dot(D) for p in pts); 
            def cross(dd, o, zlow, k=1.):
                P = [p for p in pts if abs(p.dot(D) - dd) < .02] or pts; a, e = min(p.dot(S_) for p in P), max(p.dot(S_) for p in P); zt = max(p.z for p in P); m_, r = (a + e) / 2, (e - a) / 2 + o; zt = min(zt, .12) + o; O = D * dd
                return [O + S_ * (m_ - r * k) + Vector((0, 0, zlow)), O + S_ * (m_ - r * k) + Vector((0, 0, zlow + (zt - zlow) * .72)), O + S_ * (m_ - r * k * .72) + Vector((0, 0, zt)), O + S_ * (m_ + r * k * .72) + Vector((0, 0, zt)), O + S_ * (m_ + r * k) + Vector((0, 0, zlow + (zt - zlow) * .72)), O + S_ * (m_ + r * k) + Vector((0, 0, zlow))]
            a_ = cross(d1 - .080, .0085, .0165); m_ = cross(d1 - .045, .0085, .0165); e_ = cross(d1 - .030, .0085, .0165); shift = lambda R, d: [p + D * d for p in R]
            loft('toe_cap', [a_, m_, shift(e_, .026), shift([p.lerp(sum(e_, Vector()) / 6, .12) for p in e_], .034)], s.m, 26)
            i_ = [cross(d1 - .135, .010, .052), cross(d1 - .104, .010, .034), cross(d1 - .074, .0115, .018)]; shell('instep', [r[:] for r in i_], s.m, .005, closed=False)
            d0 = min(p.dot(D) for p in pts); sole = []
            for dd in (d0 - .003, d0 + .03, d0 + .10, d1 - .08, d1 - .02, d1 + .006):
                P = [p for p in pts if abs(p.dot(D) - max(d0 + .01, min(d1 - .015, dd))) < .025 and p.z < .06] or pts; a, e = min(p.dot(S_) for p in P) - .006, max(p.dot(S_) for p in P) + .006; sole.append([D * dd + S_ * a, D * dd + S_ * e, D * dd + S_ * e + Vector((0, 0, .016)), D * dd + S_ * a + Vector((0, 0, .016))])
            loft('sole', sole, 'darkhide', 30)

SETS = dict(iron=Iron); PIECES = ('helmet', 'torso', 'gloves', 'legs', 'boots')
kit.VIEWS.update(wfront=(0, -1, 0), wside=(-1, 0, 0), wback=(0, -1, 0), wthree=(-.62, -.74, .26), wgame=(-.25, -.81, .53))
def run():   # -- out  families  sexes  ppm  views  samples  pieces(1/0)  [blend]
    import traceback
    A = sys.argv[sys.argv.index('--') + 1:]; reset(); every = []; alone = []
    for sex in A[2].split(','):
        body = Body(sex)
        for f in A[1].split(','):
            S = SETS[f](body); made = []
            for p in PIECES:
                col = start(f'{f}_{p}_{sex}')
                try: getattr(S, p)(); made.append(col)
                except Exception: print('FAIL', f, p, traceback.format_exc().replace('\n', ' | ')[-600:])
            whole = start(f'{f}_set_{sex}'); body.skin('mannequin', 'mannequin')
            for c in made:
                for o in c.objects: whole.objects.link(o)
            every.append(whole); alone += made
            print('TRIS', sex, {c.name: tri_count(c) for c in made})
    V = A[4].split(','); render(every, A[0], int(A[3]), [v for v in V if v != 'wback'], int(A[5]), pad=.02)
    if 'wback' in V:   # turn the figure, not the camera, so the painted light stays on the visible side
        T = Matrix.Rotation(math.pi, 4, 'Z'); O = {o for c in every for o in c.objects}
        for o in O: o.matrix_world = T
        bpy.context.view_layer.update(); render(every, A[0], int(A[3]), ['wback'], int(A[5]), pad=.02)
        for o in O: o.matrix_world = Matrix.Identity(4)
        bpy.context.view_layer.update()
    if A[6] == '1': render(alone, A[0], int(A[3]), ['wfront', 'wthree'], int(A[5]), pad=.02)
    if len(A) > 7:
        for c in every: bpy.data.collections.remove(c)     # never store the body meshes
        for o in [o for o in bpy.data.objects if o.name.startswith(('mannequin', 'body', 'Armature'))]: bpy.data.objects.remove(o)
        bpy.data.orphans_purge(do_recursive=True); save(os.path.abspath(A[7]))
if __name__ == '__main__': run()
