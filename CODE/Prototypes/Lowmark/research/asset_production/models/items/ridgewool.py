# Ridge Wool: heavy felt robe. Bell mantle held by a horn pin, thick rolls, one woven stripe near the hem (concepts/sheets/ridgewool_armor.png, revision 2). The skirt moves the way the Homespun one does.
import armour as A
from heavy import neckcloth
from plates import *
from wear import Worn, shirt, trousers
WOOL = ('#342d26', '#665b4f', '#8c7f70', '#bdb1a1'); NIGHT = ('#17181a', '#2b2d30', '#3d3f43', '#65686e'); SOFT = ('#1d130c', '#35220f', '#4f3521', '#80603f'); CORD = ('#1a100a', '#33200f', '#4a3120', '#7a5a40'); STRIPE = ('#4a2817', '#743f24', '#955835', '#c58a63'); HORN = ('#8a805f', '#bdb28f', '#e6dcc2', '#fffbe9')
CL = dict(ramp=WOOL, smooth=75)
new = lambda b, n, slot, t: Worn(b, 'x', 'Ridge Wool ' + n, slot, 'iron', t, metal=WOOL, wrap=WOOL, accent=STRIPE, dark=SOFT)
wave = lambda R, a, s=0.: [p + U * a * (math.sin(i * TAU / len(R) * 3 + s) + .6 * math.sin(i * TAU / len(R) * 5 + 2 * s)) for i, p in enumerate(R)]

def torso(b):
    it = new(b, 'Tunic', 'torso', 3500); shirt(it, ramp=NIGHT, hem=.028, collar=.012); J = b.J; w0, hi = b.cut['waist'], J['LeftArm'].z + .022; sp = b.spine(); S = trunk(b); Z = [mix(w0 + .070, hi, k) for k in (0, .33, .68, 1.)]; ax = lambda p: Vector((p.x, p.y - .03, 0)); up = lambda p: Vector((p.x, p.y - .03, max(0, (p.z - hi + .01) * 2.2))); q = [S(z) for z in Z]; sb = skirt_bind(b, w0, .03, .10, .5)
    W = waist_ring(b, [w0 + z for z in (.030, .010, -.01, -.03, -.06, -.09, -.125)], 2.7); R = [wave(W(w0 - .125, .0420), .004, 1.), W(w0 - .070, .0330), W(w0 - .022, .0215), W(w0 + .004, .0165), W(w0 + .026, .0215)] + [ring(s, o, 3, g) for s, o, g in zip(q, (.0250, .0230, .0210, .0160), (2.7, 2.8, 3.4, 3.8))] + yoke_rings(b, hi, q[-1], .010); R[-3] = [p.lerp(r, .5) for p, r in zip(R[-3], R[-4])]
    it.grid(R, 'wrap', up, sb, True, .006, False, sides='b', tone=[t for t in (.02, -.04, -.12, -.14, -.05, 0, .03, .04, .04, .05, .05) for _ in R[0]], name='breast', **CL)
    [it.grid([W(w0 + z - .0075, .0175), W(w0 + z - .003, .0265), W(w0 + z + .003, .0265), W(w0 + z + .0075, .0175)], 'wrap', ax, sp, True, 0, False, ramp=CORD, tone=[t for t in (-.1, .12, .05) for _ in R[0]], name='rope', smooth=80) for z in (.0125, -.0045)]
    y = min(p.y for p in W(w0, .0265)); c = Vector((.020, y - .003, w0 + .004)); lathe(it, c, F, [(.016, 0), (.014, .008), (0, .013)], 7, 'wrap', sp, False, tone=[0, .15], ramp=CORD, smooth=80, name='knot')
    for x, l in ((-.012, .115), (.014, .148)): fin(it, [c + Vector((0, -.004, -.004)), c + Vector((x, -.012, -.05)), c + Vector((x * 1.4, -.018, -l * .8)), c + Vector((x * 1.5, -.020, -l))], X, lambda t: .0065 + .003 * (t > .8), lambda t: .0065 + .003 * (t > .8), sb, False, 5, 'wrap', 'rope_end', ramp=CORD)
    h, t = J['LeftArm'], b.E['LeftArm']; d = (t - h).normalized(); at = lambda k, o: wear.box_ring(b.sect(('LeftArm',), h.lerp(t, k), d, .02), o, 3, 2.3); al = axis(b, 'LeftArm'); L = {'LeftArm': 1}; f = (1, .9)[b.k]
    dress(it, b, w0, low=(), top=None)
    # the bell mantle: one closed sheet over chest, back and arms, weighted like the skin under it, so raised arms lift it
    neck = b.cut['neck']; nk = (.072, .062)[b.k]; ny = J['Neck'].y - .010; m = 20; an = [i * TAU / m for i in range(m)]; AB = wear.TORSO + ('LeftArm', 'RightArm', 'LeftShoulder', 'RightShoulder'); zb = mix(h.z, t.z, .66); E = None
    M = [[Vector((nk * k * math.cos(a), ny - nk * k * math.sin(a), neck + z)) for a in an] for k, z in ((1.24, -.012), (1.60, -.034))]
    for i, z in enumerate((h.z + .030, h.z - .015, mix(h.z, zb, .55), zb)):
        c, x, y, e = b.sect(AB, (0, .02, z), (0, 0, 1), .022); E = e if E is None else tuple((min, max, min, max)[j_](E[j_], e[j_]) for j_ in range(4)); M.append([boxed((c, x, y, E), (.020, .024, .027, .030)[i], math.degrees(a), (2.3, 2.3, 2.4, 2.5)[i]) for a in an])
    IN = [A.BVH(it, q) for q in ('breast', 'shirt')]; ce = Vector((0, .02, 0))
    for i in range(1, len(M)):      # stand clear of everything underneath
        for j_, p in enumerate(M[i]):
            o = Vector((p.x, p.y - .02, 0)); l = o.length; o.normalize(); g = [T.ray_cast(p + o * .15, -o, .15)[0] for T in IN]; g = [(q - Vector((0, .02, p.z))).dot(o) for q in g if q]
            if g and max(g) + .014 > l: M[i][j_] = p + o * (max(g) + .014 - l)
    mx = lambda p: Vector((p.x, p.y - .02, max(.01, (p.z - h.z + .03) * 1.4))); mb = lambda p: b.weights(p) if p.z < neck - .030 else {'Spine2': 1}
    it.grid(M, 'wrap', mx, mb, True, .008, False, back=True, tone=[v for v in (.06, .05, .04, .02, 0) for _ in an], name='mantle', **CL); roll(it, M[-1], .0085, ax, mb, 'wrap', False, n=5, name='mantle_hem', ramp=WOOL)
    c = onto(it, 'mantle')(.0, neck - .058); r_ = Vector((.93, 0, .36)).normalized(); fin(it, [c - r_ * .052 + F * .009, c - r_ * .010 + F * .015, c + r_ * .030 + F * .014, c + r_ * .058 + F * .007], U, lambda t: .0078 * (1 - t * .45), lambda t: .0070 * (1 - t * .45), {'Spine2': 1}, False, 6, 'accent', 'pin', ramp=HORN); [it.block(c + r_ * k + F * .013, (.0045, .0110, .0120), (r_, F, r_.cross(F) * -1), 'wrap', .3, {'Spine2': 1}, False, ramp=CORD, name='pin_tie') for k in (-.020, .022)]
    roll(it, M[0], .0110, lambda p: Vector((p.x, p.y - ny, .02)), {'Spine2': 1}, 'wrap', False, n=5, name='collar', ramp=WOOL); [it.tuck(q, ('mantle',), .012, .08) for q in ('shirt', 'breast')]; it.cull('breast', ('mantle',), .09, 1); it.cull('shirt', ('mantle',), .09, 1); neckcloth(it, b, NIGHT); return it

def hands(b):
    it = new(b, 'Wraps', 'hands', 1000); glove(it, b, SOFT); at = fore(b, 2.3); L = {'LeftForeArm': 1}; al = axis(b, 'LeftForeArm'); A_ = b.E['LeftForeArm'] - b.J['LeftForeArm']; tilt = lambda k, o: [p + A_.normalized() * .006 * math.sin(i * TAU / 8) for i, p in enumerate(at(k, o))]
    it.grid([at(.38, .0270), at(.66, .0235), at(.92, .0200)], 'wrap', al, L, True, .007, True, deep=(.03, .02), name='cuff', **CL); roll(it, at(.92, .0205), .0080, al, L, 'wrap', n=5, name='cuff_roll', ramp=WOOL); it.clear(A.covers(b, 'hands'), .002, only=('glove',)); return it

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
    roll(it, C[3], .0085, cx, B, 'wrap', False, n=4, name='cowl_roll', ramp=WOOL); roll(it, low, .0095, H.ax, B, 'wrap', False, n=4, name='hood_roll', ramp=WOOL); return it

def legs(b):
    it = new(b, 'Robe skirt', 'legs', 2500); trousers(it, low=-.004, ramp=NIGHT); w0 = b.cut['waist']; hip_band(it, b, 'wrap', 2.7, .0125, 0., ramp=WOOL); lo = (.360, .345)[b.k]; zt = w0 - .030; bones = HB + ('LeftLeg', 'RightLeg'); m = 13; Z = [mix(zt, lo, t) for t in (0, .12, .28, .46, .64, .82, 1.)]; E = None; F_, K_ = [], []; bd = panel_bind(b, w0 - .06, b.J['LeftUpLeg'].z - .20)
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
    zr = lambda P, z: next([p.lerp(q, (p.z - z) / (p.z - q.z)) for p, q in zip(P[i], P[i + 1])] for i in range(6) if Z[i] >= z >= Z[i + 1]); [it.grid([[p + ax(p).normalized() * .0035 for p in zr(P, mix(zt, lo, k))] for k in (.76, .82, .845)], 'accent', ax, bd, False, .003, False, ramp=STRIPE, sides='tb', name='stripe', smooth=75) for P in (F_, K_)]
    it.clear(A.covers(b, 'legs'), only=('trousers',)); it.tuck('trousers', ('hip_band',), .009); 
    for nm, d in (('front_panel', F), ('back_panel', -F)):      # trousers behind a panel move with it and stay 3 cm inside, so a raised knee cannot come through
        T = A.BVH(it, nm); p = next(q for q in it.parts if q['name'] == 'trousers')
        for i, v in enumerate(p['v']):
            h = T.ray_cast(Vector((v.x, .02, v.z)), d)[0]
            if h and (v.y - .02) * d.y > .012: p.setdefault('over', {})[i] = bd; g = (h.y - v.y) * d.y; p['v'][i] = v - d * max(0, .030 - g)
    return it

def feet(b):
    it = new(b, 'Boots', 'feet', 1200); f = Foot(it, b, SOFT, b.cut['shin'] + .050); S = lambda z, o: wear.box_ring(A.level(b, f.leg, z, .016), o, 3, 2.3); ax = f.ax(); cu = f.top + .004; [roll(it, S(cu - z, .0190), .0145, ax, f.LG, 'wrap', n=6, name='fold', ramp=WOOL) for z in (0, .027)]
    f.toe(.108, ((.024, .10), (.040, .42), (.046, .80)), 'wrap', .0125, sq=2.4, n=7, smooth=70, tone=(.02, .02, .05, .10, .15), ramp=WOOL); f.sole(SOFT); it.tuck('boot', ('toe_cap',), .012, .055); return it
A.SETS['ridgewool'] = dict(head=head, torso=torso, hands=hands, legs=legs, feet=feet)
