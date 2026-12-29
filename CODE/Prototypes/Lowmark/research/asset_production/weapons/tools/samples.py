# The five benchmark samples: Dawnmetal and Deepwrought greatsword and shield, Firstwood staff.
import math
from mathutils import Vector
from wkit import Item, interp, TAU
DAWN = dict(gold='#f3e2ae', deep='#d3b46c', bronze='#8c7040', ivory='#fffaf0', grip='#5f4229')
DEEP = dict(pale='#a093a4', stone='#7a5069', dark='#3f2a39', brass='#b08a45', hide='#8b8378')
WOOD = dict(wood='#b48c5a', gold='#f3e2ae', leaf='#839a55')
GRIP_L = (0, 0, -.18)
BROAD, ARMS = 1.22, 1.12     # greatsword blade and guard: broader than the standard's provisional range, chosen in hand at the default camera (see NOTES.md)
def broaden(it):
    for p in it.parts:
        k = dict(blade=BROAD, tenon=BROAD, guard=ARMS).get(p['name'].split('_')[0], 1); p['v'] = [Vector((v.x * k, v.y, v.z)) for v in p['v']]


def dawnmetal_greatsword():
    it = Item('dawnmetal_greatsword', 'Dawnmetal Greatsword'); D = DAWN; TOP = 1.28
    # Blade: half width; the step where the middle leaf lies over the flank leaves; the eye; the pale line round the eye and up the ridge.
    W = [(.150, .060), (.172, .117), (.215, .100), (.30, .078), (.42, .066), (.58, .063), (.78, .0665), (.92, .066), (1.04, .057), (1.15, .040), (1.23, .019), (TOP, 0)]
    S = [(.150, .020), (.215, .044), (.29, .0520), (.36, .036), (.42, .022), (.52, .024), (.64, .036), (.78, .054), (.90, .0655)]       # hugs the eye, pinches above it, then opens like a leaf
    EYE = [(.180, 0), (.205, .017), (.245, .0325), (.275, .0350), (.31, .0305), (.355, .0145), (.390, 0)]
    TH = [(.15, .0135), (.25, .0165), (.40, .0150), (.70, .0115), (1.0, .0080), (1.2, .0040), (TOP, 0)]
    rows = []
    for z in (.126, .172, .180, .207, .245, .285, .335, .390, .45, .56, .68, .80, .90, 1.04, 1.15, 1.23, TOP):
        if z == .126: rows.append((z, [(0, .010), (.004, .0098), (.010, .009), (.0105, .006), (.014, 0)])); continue      # root of the blade, sunk between the guard arms
        if z == TOP: rows.append((z, [(0, 0)] * 5)); continue
        w, t = interp(W, z), interp(TH, z); e = interp(EYE, z) if .18 < z < .390 else 0; s = min(interp(S, z) if z < .9 else 9, w - .0012) if z < .9 else w - .0012
        band = .0065 if .18 <= z <= .390 else interp([(.390, .0055), (.6, .0032), (1.23, .0018)], z); s = max(s, e + band + .003)
        step = .0065 * max(0, min(1, (.88 - z) / .25)) if z < .88 else 0; hs = t * (1 - .55 * (s / w) ** 1.5) if e == 0 else t * .93
        fl = max(.0015, min(hs - step, t * .62 * (1 - s / w) + .002)); rows.append((z, [(e, t + (.0015 if e else 0)), (e + band, t * (1.0 if e else .97)), (s, hs), (s + .0012, fl), (w, 0, z - (.012 if z == .172 else 0))]))
    it.grid('blade', 'dawnmetal', rows, [D['ivory'], D['gold'], D['bronze'], D['deep']], smooth=24)
    # Guard: two long arcs that rise out of the socket and hold the blade.
    for sx in (-1, 1):
        P = [(0, .080), (.016, .110), (.050, .137), (.100, .146), (.150, .150), (.186, .164), (.209, .190), (.219, .238)]; H = [.013, .0195, .0205, .0180, .0165, .0140, .0095, 0]; Y = [.017, .0225, .0210, .0170, .0140, .0110, .0070, 0]
        it.rod('guard_' + 'lxr'[sx + 1], 'dawnmetal', D['gold'], [(sx * x, 0, z) for x, z in P], lambda i, t: [(0, 0)] if i == 7 else [(H[i], 0), (H[i] * .15, Y[i]), (-H[i], Y[i] * .35), (-H[i], -Y[i] * .35), (H[i] * .15, -Y[i])], smooth=28)
    it.turned('socket', 'dawnmetal', D['deep'], [(.060, .0205), (.068, .0235), (.090, .0245), (.118, .016)], n=8)
    for sy in (-1, 1): it.part('inlay_' + 'fxb'[sy + 1], 'ivory line', D['ivory'], [(0, sy * .0215, .066), (.0065, sy * .0245, .092), (0, sy * .0265, .092), (-.0065, sy * .0245, .092), (0, sy * .0215, .124), (0, sy * .012, .092)], [(0, 1, 2), (0, 2, 3), (1, 4, 2), (2, 4, 3), (1, 0, 5), (0, 3, 5), (3, 4, 5), (4, 1, 5)], smooth=20)
    it.turned('grip_upper', 'bronze leather', D['grip'], [(-.058, .0178), (-.040, .0200), (.040, .0200), (.064, .0205)], n=8, cap=(False, False), closed=False, smooth=60)
    it.turned('grip_lower', 'bronze leather', D['grip'], [(-.238, .0182), (-.18, .0200), (-.121, .0180)], n=8, cap=(False, False), closed=False, smooth=60)
    it.turned('swelling', 'dawnmetal', D['gold'], [(-.129, .0165), (-.112, .0235), (-.090, .0275), (-.068, .0235), (-.051, .0165)], n=8, smooth=70)
    it.turned('pommel', 'dawnmetal', D['gold'], [(-.222, .0185), (-.234, .0290), (-.243, .0305), (-.259, .0190), (-.273, 0)], n=8, smooth=50)
    it.empties.update(grip_L=GRIP_L, tip=(0, 0, TOP)); broaden(it); return it


def deepwrought_greatsword():
    it = Item('deepwrought_greatsword', 'Deepwrought Greatsword'); D = DEEP; TOP = 1.28
    # Pale blade with a real opening; a dark tenon stands in it, 10 mm below the pale faces, and runs down through the guard.
    W = lambda z: interp([(.150, .106), (.208, .103), (.232, .088), (.56, .076), (1.06, .055), (TOP, 0)], z) if z <= 1.06 else .055 * (TOP - z) / (TOP - 1.06)
    O = [(.150, .062), (.208, .060), (.232, .055), (.290, .036), (.475, .0285), (.560, 0)]
    def op(z):
        for (a, p), (b, q) in zip(O, O[1:]):
            if a <= z <= b: return p + (q - p) * (z - a) / (b - a)
        return 0
    rows = []
    for z in (.150, .208, .232, .290, .475, .560, 1.06, TOP):
        if z == TOP: rows.append((z, [(0, 0)] * 5)); continue
        w, e = W(z), op(z); t = interp([(.15, .0310), (.56, .0255), (1.06, .0165)], z); m = max(w * .56, e + .013) if e else w * .44
        rows.append((z, [(e, t - (.0055 if e else 0)), (e + .0060 if e else .0, t + (.0035 if e else 0)), (m, t * .97), (w - .0080, .0050), (w, 0)]))
    it.grid('blade', 'deepwrought pale', rows, [D['pale']] * 4 + [D['stone']], smooth=9)
    T = [(.100, .030), (.150, .066), (.208, .064), (.232, .059), (.290, .040), (.475, .0325), (.572, .005)]; R = []
    for z, x in T: y, q = (.0160, .0115) if z > .12 else (.0170, .0120); R.append([(-x, -q, z), (0, -y, z), (x, -q, z), (x, q, z), (0, y, z), (-x, q, z)])
    it.loft('tenon', 'deepwrought dark', D['dark'], R, smooth=14)
    # Guard: one arched stone, broad chamfers, ends falling.
    G = [(-.222, .076), (-.212, .084), (-.115, .118), (0, .130), (.115, .118), (.212, .084), (.222, .076)]; R = []
    for i, (x, z) in enumerate(G):
        k = .74 if i in (0, 6) else 1; h, y, c = .0265 * k, .0370 * k * (1.1 if i == 3 else 1), .0100; tilt = -x * 1.3; ca, sa = math.cos(tilt), math.sin(tilt)
        R.append([(x + b * sa, a, z + b * ca) for a, b in [(-y + c, -h), (y - c, -h), (y, -h + c), (y, h - c), (y - c, h), (-y + c, h), (-y, h - c), (-y, -h + c)]])
    it.loft('guard', 'deepwrought pale', D['pale'], R, smooth=12)
    it.turned('collar', 'deepwrought dark', D['dark'], [(.062, .024), (.068, .029), (.112, .029)], n=8, smooth=12)      # foot of the tenon, seen below the guard
    for sy in (-1, 1):      # one brass key, a lozenge standing proud of both faces
        y = lambda d: sy * d; v = [(0, y(.024), .056), (.033, y(.024), .124), (0, y(.024), .204), (-.033, y(.024), .124), (0, y(.047), .076), (.0215, y(.050), .124), (0, y(.047), .180), (-.0215, y(.050), .124)]
        it.part('key_' + 'fxb'[sy + 1], 'old brass', D['brass'], v, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)], smooth=10)
    it.turned('grip', 'gray hide', D['hide'], [(-.226, .0195), (-.215, .0205), (-.18, .0203), (-.090, .0215), (0, .0203), (.045, .0203), (.066, .0212)], n=8, smooth=60)
    it.turned('neck', 'deepwrought dark', D['dark'], [(-.238, .0215), (-.222, .0215)], n=8, smooth=12)
    it.turned('pommel', 'deepwrought pale', D['pale'], [(-.272, .0215), (-.263, .0305), (-.243, .0305), (-.234, .0230)], n=8, smooth=12)
    it.empties.update(grip_L=GRIP_L, tip=(0, 0, TOP)); broaden(it); return it


def leaf(it, name, mat, col, pts, width, lift, dish, thick=.005, ridge=.35):
    """A raised leaf lying on a curved face. pts: centre line in XZ; width(t); its ridge is off-centre and it thins to both ends."""
    n = len(pts); R = []
    for i, p in enumerate(pts):
        t = i / (n - 1); p = Vector(p); d = (Vector(pts[min(i + 1, n - 1)]) - Vector(pts[max(i - 1, 0)])).normalized(); s = Vector((d.y, -d.x)); w = width(t); h = lift * math.sin(math.pi * (.12 + .80 * t)) ** .7
        if abs(w) < 1e-4: x, z = p; R.append([(x, dish(x, z) - .0015, z)]); continue
        row = []
        for a, b in ((-1, -.004), (-1, thick * .6), (ridge, h), (1, thick * .45), (1, -.004)): q = p + s * (a * w); row.append((q.x, dish(q.x, q.y) - b, q.y))
        R.append(row)
    it.loft(name, mat, col, R, smooth=24)


def dawnmetal_shield():
    it = Item('dawnmetal_shield', 'Dawnmetal Shield'); D = DAWN; A, B = .252, .45; N = 32
    dish = lambda x, z: -.098 * max(0, 1 - (x / A) ** 2 * .92 - (z / B) ** 2 * .92) ** .8           # height of the outer shell, front is -Y
    pt = lambda k, a, b, q=1.26: (a * math.copysign(abs(math.sin(k)) ** q, math.sin(k)), b * math.cos(k)); K = [i / N * TAU for i in range(N)]
    a0, b0 = .144, .318; dz = .000; ring = lambda a, b, off, z0=0, q=1.26: [(x, dish(x, z) - off, z) for x, z in [(p[0], p[1] + z0) for p in (pt(k, a, b, q) for k in K)]]
    body = [ring(A, B, -.007), ring(A, B, .001), ring(A - .013, B - .017, .0075), ring(A - .021, B - .027, .0015), ring(a0 - .006, b0 - .008, -.001, dz)]
    v, f = [], []
    for r in body: v += r
    for j in range(len(body) - 1):
        for i in range(N): f.append((j * N + i, j * N + (i + 1) % N, (j + 1) * N + (i + 1) % N, (j + 1) * N + i))
    c = len(v); v.append((0, dish(0, 0) + .012, 0)); f += [(c, (i + 1) % N, i) for i in range(N)]
    it.part('shell', 'dawnmetal rim, bronze field', D['deep'], v, f, fcol=[D['deep'] if k < 3 * N else D['bronze'] if k < 4 * N else D['deep'] for k in range(len(f))], smooth=30, closed=False)
    # The inner oval: a separate, deeper leaf with a crease down its middle and the pale line round it.
    R = [ring(a0, b0, -.004, dz), ring(a0, b0, .010, dz), ring(a0 - .007, b0 - .010, .013, dz), ring(a0 - .013, b0 - .018, .0125, dz)]; v, f, fc = [], [], []
    for r in R: v += r
    for j, h in ((0, D['gold']), (1, D['gold']), (2, D['ivory'])):
        for i in range(N): f.append((j * N + i, j * N + (i + 1) % N, (j + 1) * N + (i + 1) % N, (j + 1) * N + i)); fc.append(h)
    top = 3 * N; Z = [v[top + i][2] for i in range(N)]; mid = {}
    for i in range(1, N // 2): mid[i] = len(v); z = Z[i]; v.append((0, dish(0, z) - .0125 - .030 * max(0, 1 - ((z - dz) / b0) ** 2), z))
    for i in range(N):
        j = (i + 1) % N; a, b = (mid.get(q if q < N // 2 else N - q) for q in (i, j)); f.append([top + i, top + j] + [q for q in (b, a) if q is not None]); fc.append(D['gold'])
    it.part('inner_oval', 'dawnmetal', D['gold'], v, f, fcol=fc, smooth=15, closed=False)
    # Leaves: two large nested pairs from the foot, one long side leaf, a small crown. Different sizes, open gaps: no wreath.
    prof = lambda w, tail=.25: (lambda t: 0 if t <= 0 or t >= 1 else w * (math.sin(math.pi / 2 * min(1, t / tail)) if t < tail else (1 - ((t - tail) / (1 - tail)) ** 1.8)))
    def arc(k0, k1, r0, r1, n=6, c=1.6): return [pt(k0 + (k1 - k0) * i / (n - 1), A * (r0 + (r1 - r0) * (i / (n - 1)) ** c), B * (r0 + (r1 - r0) * (i / (n - 1)) ** c)) for i in range(n)]
    for sx in (1, -1):
        s = 'r' if sx > 0 else 'l'; mir = lambda P: [(sx * x, z) for x, z in P]; up = lambda k: (lambda x, z: dish(x, z) - k)
        leaf(it, 'leaf_low_' + s, 'dawnmetal', D['gold'], mir(arc(3.06, 1.78, .745, 1.10, 8, 1.15)), prof(.0310 * sx, .42), .024, dish, ridge=.1)
        leaf(it, 'leaf_side_' + s, 'dawnmetal', D['gold'], mir(arc(2.36, 1.16, .690, 1.09, 7, 1.15)), prof(.0255 * sx, .5), .022, up(.002), ridge=.1)
        leaf(it, 'leaf_crown_' + s, 'dawnmetal', D['gold'], mir(arc(.10, .98, .790, .940, 7, 1)), prof(-.0250 * sx, .4), .022, up(.004), ridge=.1)
    leaf(it, 'leaf_crown', 'dawnmetal', D['gold'], [(0, .305), (0, .352), (0, .410), (0, .484)], prof(.0470, .40), .030, up(.004), ridge=0)
    it.arm_fittings('bronze leather', D['grip']); return it


def offset_loop(P, W):
    """Inset a closed counter-clockwise loop; W: inset of the edge leaving each point."""
    n = len(P); out = []
    for i in range(n):
        p, a, b = Vector(P[i]), Vector(P[i - 1]), Vector(P[(i + 1) % n]); d0, d1 = (p - a).normalized(), (b - p).normalized(); n0, n1 = Vector((-d0.y, d0.x)), Vector((-d1.y, d1.x)); w0, w1 = W[i - 1], W[i]; det = n0.x * n1.y - n0.y * n1.x
        out.append(p + (n0 * w1 if abs(det) < .2 and 0 else (n0 + n1).normalized() * max(w0, w1) if abs(det) < .2 else Vector((w0 * n1.y - w1 * n0.y, n0.x * w1 - n1.x * w0)) / det))
    return out


def deepwrought_shield():
    it = Item('deepwrought_shield', 'Deepwrought Shield'); D = DEEP; g = .0055; zc = -.018
    dish = lambda x, z: -.100 + 1.02 * x * x + .42 * z * z
    # Each stone as a loop from the joint corner outward. Tongues: the pale rim turns in along the joints for a hand's breadth.
    q, h = .050, .070; J, T, O = (.003, .006, .011), (.001, .024, .032), (.034, .053, .061)
    up = [((g, zc + h), J), ((q, zc + h), J), ((q, zc + g), J), ((.186, zc + g), J), ((.192, zc + g), T), ((.244, zc), O), ((.283, .080), O), ((.300, .205), O), ((.282, .238), O), ((.222, .312), O), ((.200, .323), O), ((0, .370), T), ((g, .262), J), ((g, .256), J)]
    lo = [((g, zc - h), J), ((g, -.199), J), ((g, -.205), T), ((0, -.372), O), ((.030, -.352), O), ((.108, -.262), O), ((.186, -.142), O), ((.244, zc), T), ((.192, zc - g), J), ((.186, zc - g), J), ((q, zc - g), J), ((q, zc - h), J)]
    IN = {}; IN['up'], IN['lo'] = [w for _, w in up], [w for _, w in lo]; up, lo = [p for p, _ in up], [p for p, _ in lo]
    for nm, P, W in (('upper', up, IN['up']), ('lower', lo, IN['lo'])):
        for sx in (1, -1):
            n = len(P); L = [[Vector(p) for p in P]] + [offset_loop(P, [w[k] for w in W]) for k in range(3)]; rim = [min(1, w[1] / .053) for w in W]; rv = [max(rim[i], rim[i - 1]) for i in range(n)]
            H = [[-.012] * n, [.0] * n, [.005 + .021 * r for r in rv], [.005 + .019 * r for r in rv], [.004 + .006 * r for r in rv]]; loops = [L[0], L[0], L[1], L[2], L[3]]; v, f, fc = [], [], []
            for l, h in zip(loops, H): v += [(sx * p.x, dish(p.x, p.y) - q, p.y) for p, q in zip(l, h)]
            for j in range(4):
                for i in range(n): f.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i)); fc.append(D['pale'] if j < 3 else D['stone'])
            c = len(v); q = sum((p for p in L[3]), Vector((0, 0))) / n; v.append((sx * q.x, dish(q.x, q.y) - .0135, q.y)); f += [(4 * n + i, 4 * n + (i + 1) % n, c) for i in range(n)]; fc += [D['stone']] * n
            f.append(list(range(n))[::-1]); fc.append(D['stone']); it.part(f'stone_{nm}_' + ('r' if sx > 0 else 'l'), 'deepwrought pale rim, plum face', D['stone'], v, f, fcol=fc, smooth=14)
    # The dark block behind, one piece, seen in the joints. It passes through and shows on the back.
    O = [(-.03, .340), (.03, .340), (.055, zc + .05), (.225, zc + .033), (.225, zc - .033), (.055, zc - .05), (.022, -.335), (-.022, -.335), (-.055, zc - .05), (-.225, zc - .033), (-.225, zc + .033), (-.055, zc + .05)]; O = [(math.copysign(.058, x), zc + math.copysign(.078, z - zc)) if abs(x) == .055 else (x, z) for x, z in O]; v = [(x, dish(x, z) + .0085, z) for x, z in O] + [(x, dish(x, z) + .026, z) for x, z in [((math.copysign(.034, x), zc + math.copysign(.034, z - zc)) if abs(x) == .058 else (math.copysign(.034, x), z) if abs(x) < .04 else (x, zc + math.copysign(.034, z - zc))) for x, z in O]]; n = len(O)
    M = [(0, dish(0, zc) + .0085, zc), (0, dish(0, zc) + .026, zc)]; v += M; f = [(i, (i + 1) % n, 2 * n) for i in range(n)] + [((i + 1) % n + n, i + n, 2 * n + 1) for i in range(n)] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    it.part('dark_block', 'deepwrought dark', D['dark'], v, f, smooth=14)
    y = dish(0, zc); K = [(zc - .078, .0155, .017), (zc - .068, .0205, .030), (zc + .050, .0465, .030), (zc + .062, .0390, .017)]      # one brass key where the four meet
    it.loft('key', 'old brass', D['brass'], [[(-x, y - h, z), (x, y - h, z), (x, y + .012, z), (-x, y + .012, z)] for z, x, h in K], smooth=10)
    it.arm_fittings('gray hide', D['hide']); return it


def firstwood_staff():
    it = Item('firstwood_staff', 'Firstwood Staff'); C = WOOD; TOP = .75; SPLIT, APEX = .215, .655
    # Shaft: one stem below the hand, an oval that turns as it goes down, a gentle bend, a blunt foot.
    secs = [(-.95, .010, .016, .0), (-.944, .019, .017, .0), (-.86, .0225, .0195, .4), (-.72, .0190, .0190, 1.2), (-.56, .0175, .0175, 2.1), (-.40, .0175, .0175, 3.0), (-.24, .0175, .0175, 3.9), (-.12, .0190, .0190, 4.6), (-.06, .0200, .0200, 4.9), (.055, .0200, .0200, 4.9), (.085, .0185, .0185, 5.0), (.150, .0120, .0120, 5.0)]
    bend = lambda z: (.017 * math.sin((z + .10) * 5.2) * min(1, max(0, (-z - .10) / .2)), .006 * math.sin((z + .10) * 7) * min(1, max(0, (-z - .10) / .2))); R = []
    for z, a, b, w in secs: ox, oy = bend(z); R.append([(ox + a * math.cos(q) * math.cos(w) - b * math.sin(q) * math.sin(w), oy + a * math.cos(q) * math.sin(w) + b * math.sin(q) * math.cos(w), z) for q in [(j + .5) / 8 * TAU for j in range(8)]])
    it.loft('shaft', 'firstwood', C['wood'], R, smooth=50)
    # Two stems wind once round each other, part, and close over a tall empty almond.
    HW = [(SPLIT, .0175), (.27, .045), (.34, .088), (.41, .112), (.465, .117), (.53, .094), (.59, .050), (.632, .016), (APEX, .0045)]; RAD = [(.045, .0100), (.075, .0150), (.10, .0165), (.16, .0195), (SPLIT, .0220), (.34, .0275), (.44, .0285), (.54, .0165), (.62, .0085), (APEX, .0050)]
    Z = [.045, .075, .11, .145, .18, SPLIT, .26, .31, .37, .42, .47, .52, .57, .62, APEX]; paths = {}
    for sx in (1, -1):
        P = []
        for z in Z:
            if z <= SPLIT: k = (z - .045) / (SPLIT - .045); a = math.pi * (1 - k); r = .0070 + .0105 * k ** .7; P.append((sx * r * math.cos(a), -sx * r * math.sin(a) * 1.0, z))
            else: P.append((sx * interp(HW, z), 0, z))
        paths[sx] = P; it.rod('stem_' + ('r' if sx > 0 else 'l'), 'firstwood', C['wood'], P, lambda i, t: [(interp(RAD, Z[i]) * 1.08 * math.cos(q), interp(RAD, Z[i]) * .95 * math.sin(q)) for q in [(j + .5) / 7 * TAU for j in range(7)]], smooth=50)
    # Dawnmetal line, wide enough to see at 3.3 m, set into the inner side of the opening.
    for sx in (1, -1):
        P = []
        for z in Z[5:]: r = interp(RAD, z); P.append((sx * max(.0, interp(HW, z) - r * 1.0 if z > SPLIT else 0), 0, z + (.012 if z == SPLIT else 0)))
        it.rod('line_' + ('r' if sx > 0 else 'l'), 'dawnmetal', C['gold'], P, lambda i, t: [(a * (.0036 + .0084 * k), b * (.0055 + .0095 * k)) for k in [min(1, max(0, interp(HW, Z[5 + i]) - .02) / .04)] for a, b in ((1, 0), (0, 1), (-1, 0), (0, -1))], smooth=30)
    # A slimmer stem winds down the shaft below the hand and sinks back into it.
    P = []; q = [(-.080, .010, .0080), (-.118, .0190, .0125), (-.18, .0225, .0145), (-.25, .0225, .0150), (-.32, .0225, .0150), (-.39, .0225, .0150), (-.46, .0225, .0150), (-.53, .0225, .0145), (-.60, .0225, .0140), (-.67, .0215, .0130), (-.74, .0180, .0110), (-.79, .0100, .0080)]
    for z, r, _ in q: ox, oy = bend(z); a = .6 + (z + .085) * 11.5; P.append((ox + r * math.cos(a), oy + r * math.sin(a), z))
    it.rod('vine', 'firstwood', C['wood'], P, lambda i, t: [(q[i][2] * math.cos(u), q[i][2] * math.sin(u)) for u in [(j + .5) / 5 * TAU for j in range(5)]], smooth=60)
    for nm, a, l, w in (('leaf_mid', 0, .103, .0255), ('leaf_r', 1.05, .100, .0235), ('leaf_l', -1.05, .100, .0235)):
        d = Vector((math.sin(a), 0, math.cos(a))); s = Vector((d.z, 0, -d.x)); o = Vector((0, 0, APEX - .008)); y = Vector((0, 1, 0)); b = y * (.010 if a else 0)
        m, n = o + d * l * .34, o + d * l * .68; e = o + d * l - b; v = [o, m + s * w * .92, n + s * w * .72 - b * .5, e, n - s * w * .72 - b * .5, m - s * w * .92, m - y * .0045 + y * .003, n - y * .0030 + y * .003 - b * .5, m + y * .0070, n + y * .0055 - b * .5]
        it.part(nm, 'leaf', C['leaf'], v, [(0, 1, 6), (1, 2, 7, 6), (2, 3, 7), (0, 6, 5), (6, 7, 4, 5), (7, 3, 4), (0, 8, 1), (1, 8, 9, 2), (2, 9, 3), (0, 5, 8), (8, 5, 4, 9), (9, 4, 3)], smooth=20)
    # The head is flat. Turned 55 degrees in the hand, its opening reads from in front and behind as well as from the side.
    c, d = math.cos(math.radians(55)), math.sin(math.radians(55))
    for p in it.parts: p['v'] = [Vector((v.x * c - v.y * d, v.x * d + v.y * c, v.z)) for v in p['v']]
    it.empties['tip'] = (0, 0, TOP); return it
ITEMS = [dawnmetal_greatsword, dawnmetal_shield, deepwrought_greatsword, deepwrought_shield, firstwood_staff]
