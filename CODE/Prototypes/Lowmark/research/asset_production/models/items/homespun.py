# Homespun: loose oatmeal cloth. Rope belt, rolled sleeves, hood with a cowl, front and back robe panels (concepts/sheets/homespun_armor.png, revision 2).
import armour as A
from plates import *
from wear import Worn, shirt, trousers
OAT = ('#5f5239', '#a39472', '#cbbd9e', '#e9dfc6'); MOSS = ('#1a2018', '#333d2e', '#4b5742', '#77846a'); SOFT = ('#1d130c', '#3a2618', '#553a26', '#86603f'); ROPE = ('#4f3f26', '#8a7046', '#b89a66', '#e0c898'); DYE = ('#2f3722', '#566340', '#7c8a5c', '#aab788'); THREAD = ('#6b5636', '#a78a5c', '#c9ab7c', '#ead4aa')
CL = dict(ramp=OAT, smooth=75)
new = lambda b, n, slot, t: Worn(b, 'x', 'Homespun ' + n, slot, 'iron', t, metal=OAT, wrap=OAT, accent=DYE, dark=SOFT)
wave = lambda R, a, s=0.: [p + U * a * (math.sin(i * TAU / len(R) * 3 + s) + .6 * math.sin(i * TAU / len(R) * 5 + 2 * s)) for i, p in enumerate(R)]

def patch(it, P, N, up, w, bind, ramp=DYE, **k):
    """Square dyed patch held by eight short stitches."""
    N = Vector(N).normalized(); u = Vector(up); u = (u - N * u.dot(N)).normalized(); r = u.cross(N); P = Vector(P); plaque(it, [(-w, w * .92), (w * .94, w), (w, -w * .94), (-w * .95, -w)], P, (r, N, u), .0045, 'accent', bind, False, ramp=ramp, name='patch', **k)
    for a, c in ((r, u), (u, r)):
        for s in (-1, 1):
            for e in (-.5, .5): m = P + (a * s + c * e) * w / 100 + N * .0052; it.grid([[m - a * .007 + c * q, m + a * .007 + c * q] for q in (-.0018, .0018)], 'wrap', lambda p: N, bind, False, 0, False, ramp=THREAD, tone=.1, name='stitch')

def torso(b):
    it = new(b, 'Tunic', 'torso', 3500); shirt(it, ramp=MOSS, hem=.028, collar=.012); J = b.J; w0, hi = b.cut['waist'], J['LeftArm'].z + .022; sp = b.spine(); S = trunk(b); Z = [mix(w0 + .070, hi, k) for k in (0, .33, .68, 1.)]; ax = lambda p: Vector((p.x, p.y - .03, 0)); up = lambda p: Vector((p.x, p.y - .03, max(0, (p.z - hi + .01) * 2.2))); q = [S(z) for z in Z]; sb = skirt_bind(b, w0, .03, .10, .5)
    W = waist_ring(b, [w0 + z for z in (.030, .010, -.01, -.03, -.06, -.09, -.125)], 2.7); R = [wave(W(w0 - .125, .0420), .004, 1.), W(w0 - .070, .0330), W(w0 - .022, .0215), W(w0 + .004, .0165), W(w0 + .026, .0215)] + [ring(s, o, 3, g) for s, o, g in zip(q, (.0250, .0230, .0210, .0160), (2.7, 2.8, 3.4, 3.8))] + yoke_rings(b, hi, q[-1], .010); R[-3] = [p.lerp(r, .5) for p, r in zip(R[-3], R[-4])]
    it.grid(R, 'wrap', up, sb, True, .006, False, sides='b', tone=[t for t in (.02, -.04, -.12, -.14, -.05, 0, .03, .04, .04, .05, .05) for _ in R[0]], name='breast', **CL)
    [it.grid([W(w0 + z - .0075, .0175), W(w0 + z - .003, .0265), W(w0 + z + .003, .0265), W(w0 + z + .0075, .0175)], 'wrap', ax, sp, True, 0, False, ramp=ROPE, tone=[t for t in (-.1, .12, .05) for _ in R[0]], name='rope', smooth=80) for z in (.0125, -.0045)]
    y = min(p.y for p in W(w0, .0265)); c = Vector((.020, y - .003, w0 + .004)); lathe(it, c, F, [(.016, 0), (.014, .008), (0, .013)], 7, 'wrap', sp, False, tone=[0, .15], ramp=ROPE, smooth=80, name='knot')
    for x, l in ((-.012, .115), (.014, .148)): fin(it, [c + Vector((0, -.004, -.004)), c + Vector((x, -.012, -.05)), c + Vector((x * 1.4, -.018, -l * .8)), c + Vector((x * 1.5, -.020, -l))], X, lambda t: .0065 + .003 * (t > .8), lambda t: .0065 + .003 * (t > .8), sb, False, 5, 'wrap', 'rope_end', ramp=ROPE)
    h, t = J['LeftArm'], b.E['LeftArm']; d = (t - h).normalized(); at = lambda k, o: wear.box_ring(b.sect(('LeftArm',), h.lerp(t, k), d, .02), o, 3, 2.3); al = axis(b, 'LeftArm'); L = {'LeftArm': 1}; f = (1, .9)[b.k]
    it.grid([at(.17, .0175), at(.38, .0215 * f), at(.60, .0270 * f), at(.76, .0310 * f), at(.765, .0370 * f), at(.80, .0390 * f), at(.83, .0350 * f)], 'wrap', al, L, True, .006, True, back=True, tone=[t for t in (.02, 0, -.03, -.25, .12, .02) for _ in R[0]], name='arm_band', **CL)
    n = Vector((.36, -.93, .04)).normalized(); T = A.BVH(it, 'breast'); o = Vector((-.055 * f, 0, J['LeftArm'].z - .085)); g = T.ray_cast(o - Vector((0, .6, 0)), Vector((0, 1, 0))); m = g[1] if g[1].y < 0 else -g[1]; patch(it, g[0] + m * .001, m, U, (3.2, 2.7)[b.k], sp)
    dress(it, b, w0, low=(), top=dict(role='wrap', ramp=OAT, arm=.10, low=.062, lift=.005)); 
    nk = (.072, .062)[b.k]; neck = b.cut['neck']; ny = b.J['Neck'].y - .010; roll(it, [Vector((nk * 1.18 * math.cos(a), ny - nk * 1.18 * math.sin(a), neck - .026 - .016 * max(0, math.sin(a)))) for a in [i * TAU / 14 for i in range(14)]], .0125, lambda p: Vector((p.x, p.y - ny, .02)), {'Spine2': 1}, 'wrap', False, n=5, name='collar', ramp=OAT); return it

def hands(b):
    it = new(b, 'Wraps', 'hands', 1000); glove(it, b, SOFT); at = fore(b, 2.3); L = {'LeftForeArm': 1}; al = axis(b, 'LeftForeArm'); A_ = b.E['LeftForeArm'] - b.J['LeftForeArm']; tilt = lambda k, o: [p + A_.normalized() * .006 * math.sin(i * TAU / 8) for i, p in enumerate(at(k, o))]
    lames(it, tilt, (.42, .56, .70, .84, .97), 'wrap', al, L, o=(.0205, .0225), e=.018, lip=.005, step=-.0016, deep=(.03, .016), name='cuff', **CL); tie(it, tilt, .50, .026, 'wrap', al, L, .005, .0205, ramp=ROPE); it.clear(A.covers(b, 'hands'), .002, only=('glove',)); return it

def head(b):
    it = new(b, 'Hood', 'head', 1500); H = Head(b, .010); B = H.B; k = b.k; neck = b.cut['neck']; ny, nk = (.052, .034)[k], (.072, .062)[k]; br = .040; n = 16; an = [i * TAU / n for i in range(n)]
    ov = lambda d, q, o, dy=0.: [Vector(((H.rx * q + o) * math.cos(a), H.cy + dy - (H.ry * q + o) * math.sin(a), H.top - d)) for a in an]
    low = [p - U * (.120 * (.5 - .5 * math.sin(a)) ** 1.5) + U * ((.010 - .026 * min(1, abs(p.x) / (H.rx * .95)) ** 2) if p.y < H.cy else 0) for p, a in zip(ov(br, 1.17, .017, -.002), an)]
    H.dome(it, [low, ov(br - .012, 1.10, .015, -.004), ov(.008, 1.03, .015, .008), ov(-.018, .84, .013, .028), ov(-.034, .52, .008, .056), ov(-.034, .24, .004, .084)], -.022, 'wrap', dy=.108, tone=[.10, .06, .05, .02, 0, -.02], name='hood', **CL)
    it.grid([low, [p.lerp(Vector((0, H.cy, p.z)), .10) + U * .010 for p in low]], 'wrap', lambda p: Vector((0, 0, -1)), B, True, 0, False, tone=-.35, name='hood_in', **CL)
    # side cloth from the crown to the neck, open at the face
    rows = ((br + .010, 1.06, -.004), (.090, 1.06, -.001), (.142, 1.04, .004), (mix(.142, H.top - neck, .62), 1.0, .012), (H.top - neck - .006, 1.02, .018)); a0 = (136, 404); G = lambda o: [H.r(d, q, .014 + o, 4, 2.1, a0, dy=y) for d, q, y in rows]; it.grid(G(0), 'wrap', H.ax, B, False, .008, False, sides='blr', name='side', **CL); it.grid(G(-.008), 'wrap', lambda p: -H.ax(p), B, False, 0, False, tone=-.45, name='side_in', **CL)
    # the cowl settles on the shoulders
    C = []; f = lambda z, kx, ky, up, o, fd: [(lambda p, h: Vector((p.x, p.y, max(p.z, h[0].z + o) if h[0] and math.sin(a) < .5 and h[0].z < neck + .02 else p.z)))(p, b.tree.ray_cast(p + U * .055, -U)) for a in an for w in [1 + fd * math.cos(a * 5 + .6)] for p in [Vector((nk * kx * w * math.cos(a), ny - nk * ky * w * math.sin(a) * (.86 if math.sin(a) < -.3 else 1), z + up * math.cos(a) ** 2 - .030 * max(0, math.sin(a)) - (.022 if z < neck - .01 else 0) * max(0, -math.sin(a))))]]
    C = [f(neck + .034, 1.40, 1.42, 0, .02, 0), f(neck + .006, 1.72, 1.70, 0, .030, .02), f(neck - .032, 2.08, 1.90, .010, .032, .03), f(neck - .078, 2.42, 2.06, .034, .032, .035)]; C = [[(r[i - 1] + r[i] * 2 + r[(i + 1) % n]) / 4 for i in range(n)] for r in C]; cx = lambda p: Vector((p.x, p.y - ny, .05)); it.grid(C, 'wrap', cx, B, True, .008, False, back=False, deep=(.03, .012), tone=[t for t in (.06, .03, 0) for _ in an], name='cowl', **CL); it.grid([[p - Vector((0, 0, .006)) for p in r] for r in C[1:]], 'wrap', lambda p: -cx(p), B, True, 0, False, tone=-.45, name='cowl_in', **CL)
    p = (C[2][6] + C[3][6] + C[2][5] + C[3][5]) / 4; m = (C[3][6] - C[2][6]).cross(C[2][5] - C[2][6]); m = m if m.dot(cx(p)) > 0 else -m; patch(it, p + m.normalized() * .002, m, U, 2.1, B); return it

def legs(b):
    it = new(b, 'Robe skirt', 'legs', 2500); trousers(it, low=-.004, ramp=MOSS); w0 = b.cut['waist']; hip_band(it, b, 'wrap', 2.7, .0125, 0., ramp=OAT); lo = (.360, .345)[b.k]; zt = w0 - .030; bones = HB + ('LeftLeg', 'RightLeg'); m = 13; Z = [mix(zt, lo, t) for t in (0, .12, .28, .46, .64, .82, 1.)]; E = None; F_, K_ = [], []; bd = panel_bind(b, w0 - .06, b.J['LeftUpLeg'].z - .20)
    for i, z in enumerate(Z):                            # panels hang straight from the widest point, with three broad folds opening toward the hem
        c, x, y, e = b.sect(bones, (0, .02, z), (0, 0, 1), .025); e = solid(b, c, e) if i < 2 else e; E = e if E is None else tuple((min, max, min, max)[j](E[j], e[j]) for j in range(4)); t = (i / 6) ** 1.2
        for P, s0 in ((F_, 8), (K_, 188)):
            r = []
            for j in range(m):
                g = s0 + 164 * j / (m - 1); p = boxed((c, x, y, E), (.0125, .0165, .033, .036, .032, .026, .023)[i], g, 2.6); q = Vector((p.x * (1 + .10 * t), .02 + (p.y - .02) * (1 + .16 * t), z)); q += Vector((p.x, p.y - .02, 0)).normalized() * .040 * t * abs(math.cos(math.radians((g - 90 if s0 < 90 else g - 270) * 3.29))) ** .8
                if i == 6: q.z += .009 * math.sin(j * 1.3 + s0)
                r.append(q)
            P.append(r)
    ax = lambda p: Vector((p.x, p.y - .02, 0)); sh = [-.16 * (i / 5) * (1 - abs(math.cos(math.radians((8 + 164 * (j + .5) / (m - 1) - 90) * 3.29)))) ** 1 + .03 for i in range(6) for j in range(m - 1)]
    for P, nm in ((F_, 'front_panel'), (K_, 'back_panel')): it.grid(P, 'wrap', ax, bd, False, .006, False, back=True, tone=sh, name=nm, **CL)
    T = A.BVH(it, 'front_panel'); g = T.ray_cast(Vector((-.095, -.8, mix(zt, lo, .74))), Vector((0, 1, 0))); n = g[1] if g[1].y < 0 else -g[1]; patch(it, g[0] + n * .003, n, U, 3.4, bd, MOSS); it.clear(A.covers(b, 'legs'), only=('trousers',)); it.tuck('trousers', ('hip_band',), .009); 
    for nm, d in (('front_panel', F), ('back_panel', -F)):      # trousers behind a panel move with it and stay 3 cm inside, so a raised knee cannot come through
        T = A.BVH(it, nm); p = next(q for q in it.parts if q['name'] == 'trousers')
        for i, v in enumerate(p['v']):
            h = T.ray_cast(Vector((v.x, .02, v.z)), d)[0]
            if h and (v.y - .02) * d.y > .012: p.setdefault('over', {})[i] = bd; g = (h.y - v.y) * d.y; p['v'][i] = v - d * max(0, .030 - g)
    return it

def feet(b):
    it = new(b, 'Shoes', 'feet', 1200); t0 = (.300, .290)[b.k]; f = Foot(it, b, SOFT, b.cut['shin'] + .050); S = lambda z, o: wear.box_ring(A.level(b, f.leg, z, .016), o, 3, 2.3); ax = f.ax(); cu = f.top + .012; it.grid([wave(S(cu, .0245), .004, .5), S(cu - .030, .0170), S(cu - .052, .0165), wave(S(cu - .124, .0225), .005, 1.4)], 'wrap', ax, f.LG, True, .006, True, back=True, tone=[t for t in (.05, -.12, -.02) for _ in range(12)], name='fold', **CL)
    [tie(it, S, z, .0065, 'wrap', ax, f.LG, .008, .0185, ramp=ROPE) for z in (cu - .040,)]; f.toe(.112, ((.022, .10), (.036, .42), (.040, .78)), 'wrap', .0115, sq=2.4, n=7, smooth=70, tone=(.02, .02, .05, .10, .15), ramp=SOFT); roll(it, f.cross(f.d1 - .113, .0118, .010, sq=2.4, n=7), .0042, f.over, f.TOE, 'wrap', loop=False, n=3, ramp=ROPE); f.sole(SOFT); it.tuck('boot', ('toe_cap',), .007, .04); return it
A.SETS['homespun'] = dict(head=head, torso=torso, hands=hands, legs=legs, feet=feet)
