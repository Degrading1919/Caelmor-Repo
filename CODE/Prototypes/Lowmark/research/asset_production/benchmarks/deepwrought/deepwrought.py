# Deepwrought: armor put together like masonry, from blocks that key into each other. Reference: benchmarks/references/Plate/10 Deepwrought.png, build brief: benchmarks/briefs/plate/10_DEEPWROUGHT.md.
# What makes it its own: toothed joints like the top of a castle wall, level and upright edges, thick blocks with wide even chamfers, and the square within a square.
import armour as A, wear
from wear import Worn, shirt, trousers
from plates import *
from hide import shoe
from fur import local
from plate import Hull, Sweep, Limb, under, gore, plate, curve, line, soft, clamp, mix, seat
from slab import Flat, normal, slim, nape
DEEP = ('#35222e', '#5c3f50', '#84606f', '#b592a0'); BRASS = ('#4a3216', '#80592a', '#b08345', '#dcb87c'); CLOTH = ('#24121f', '#3d2035', '#57314b', '#7a5069'); MAIL = ('#141014', '#231c22', '#342b32', '#51464e'); HIDE = ('#1b1311', '#33241f', '#4a362e', '#6b5146'); DARK = ('#080608', '#0f0b0e', '#171216', '#211a1f'); SOLE = ('#2c1c26', '#4a3140', '#694a5a', '#8f6f7e')
new = lambda b, n, slot: Worn(b, 'x', 'Deepwrought ' + n, slot, 'steel', 9000, metal=DEEP); Z = lambda b, m, f: (m, f)[b.k]; CH, WB, HP, TH, KN, HD = {'Spine2': 1}, {'Spine1': 1}, {'Hips': 1}, {'LeftUpLeg': 1}, {'LeftLeg': 1}, {'Head': 1}
SP = lambda n: tuple(i / n for i in range(1, n)); PL = dict(rim='', smooth=30, bw=.006, bd=.004)

def block(it, S, X, Y, mask, o, bind, name='block', th=.011, c=.0075, both=True, ramp=DEEP, smooth=24, tone=0., role='metal', inner=True):
    """A thick slab of stone-like metal laid on S(x, y, out), cut on a grid: mask(i, j) says which cells are there, so any stepped or toothed outline is possible. All outer edges get the same wide chamfer."""
    O = o if callable(o) else (lambda x, y: o); n, m = len(X), len(Y); on = lambda i, j: 0 <= i < n - 1 and 0 <= j < m - 1 and bool(mask(i, j)); v = []; key = {}; f = []; tn = []; sy = 1 if Y[-1] > Y[0] else -1
    def vert(k, i, j):
        if (k, i, j) in key: return key[k, i, j]
        x, y = X[i], Y[j]; e = O(x, y)
        if k == 0:
            q = [(a, b_) for a in (-1, 0) for b_ in (-1, 0) if on(i + a, j + b_)]; dx = sum(2 * a + 1 for a, _ in q); dy = sum(2 * b_ + 1 for _, b_ in q)
            if len(q) < 4:
                hx, hy = (X[-1] - X[0]) * .002, (Y[-1] - Y[0]) * .002; sx = hx * 2 / max(1e-6, (S(x + hx, y, 0.) - S(x - hx, y, 0.)).length); s2 = hy * 2 / max(1e-6, (S(x, y + hy, 0.) - S(x, y - hy, 0.)).length); x += (dx > 0) * c * sx - (dx < 0) * c * sx; y += (dy > 0) * c * s2 - (dy < 0) * c * s2
            p = S(x, y, e)
        else: p = S(x, y, e - (c * .8 if k == 1 else th))
        v.append(p); key[k, i, j] = len(v) - 1; return key[k, i, j]
    for i in range(n - 1):
        for j in range(m - 1):
            if not on(i, j): continue
            f.append([vert(0, *q) for q in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]); tn.append(tone)
            if inner: f.append([vert(2, *q) for q in ((i, j + 1), (i + 1, j + 1), (i + 1, j), (i, j))]); tn.append(-.2)
            for di, dj, a, b_ in ((-1, 0, (i, j + 1), (i, j)), (1, 0, (i + 1, j), (i + 1, j + 1)), (0, -1, (i, j), (i + 1, j)), (0, 1, (i + 1, j + 1), (i, j + 1))):
                if on(i + di, j + dj): continue
                for k, t in ((0, .24), (1, -.04)): f.append([vert(k, *a), vert(k, *b_)][::-1] + [vert(k + 1, *a), vert(k + 1, *b_)]); tn.append(tone + t)
    i, j = next((i, j) for i in range(n - 1) for j in range(m - 1) if on(i, j)); q = [v[x] for x in f[0]]; nn = (q[1] - q[0]).cross(q[2] - q[0]); x, y = (X[i] + X[i + 1]) / 2, (Y[j] + Y[j + 1]) / 2
    if nn.dot(S(x, y, .02) - S(x, y, 0.)) < 0: f = [g[::-1] for g in f]
    return it.put(v, f, role, bind, None, both, tone=tn, ramp=ramp, closed=False, name=name, smooth=smooth)

def key_(it, S, a, h, w, bind, o=.012, both=True, ramp=BRASS, dn=-1, tall=1., core=None, name='key'):
    """The square within a square."""
    c0 = S(a, h); n_ = normal(S, a, h); ux = (S(a + 2, h) - S(a - 2, h)).normalized(); uy = n_.cross(ux); F = lambda x, y, e=0.: c0 + ux * x + uy * y + n_ * e      # always one flat plane
    u = [-w, -w * .50, w * .50, w]; block(it, F, u, [q * tall for q in u], lambda i, j: not (i == 1 and j == 1), o, bind, name, th=o + .004, c=w * .17, both=both, ramp=ramp); u = [-w * .36, w * .36]; block(it, F, u, [q * tall for q in u], lambda i, j: True, o * .72, bind, name, th=o, c=w * .13, both=both, ramp=core or ramp)

def chest_hull(b):
    if b.k == 0: r = [(1.03, .148, .124, .120, 2.7), (1.09, .147, .127, .120, 2.7), (1.16, .160, .140, .138, 2.8), (1.24, .184, .154, .170, 2.9), (1.31, .192, .152, .188, 2.9), (1.37, .188, .126, .188, 2.8), (1.41, .173, .097, .177, 2.5), (1.445, .147, .076, .160, 2.3), (1.475, .114, .064, .140, 2.1)]
    else: r = [(1.075, .126, .107, .094, 2.6), (1.11, .121, .110, .089, 2.6), (1.16, .131, .123, .100, 2.7), (1.21, .152, .143, .124, 2.8), (1.255, .162, .150, .139, 2.8), (1.30, .162, .129, .142, 2.7), (1.34, .151, .093, .132, 2.5), (1.37, .132, .073, .122, 2.3), (1.40, .104, .065, .108, 2.2), (1.425, .088, .066, .098, 2.1)]
    return Hull(r)

def torso(b):
    it = new(b, 'Keyed Plate', 'torso'); shirt(it, ramp=MAIL, hem=.028, collar=.006); nape(it, b); H = chest_hull(b); f = (1., .88)[b.k]; HF = Flat(H, (-180, -146, -112, -70, -34, 34, 70, 112, 146, 180), Z(b, (1.03, 1.10, 1.17, 1.25, 1.36, 1.42, 1.475), (1.075, 1.12, 1.18, 1.245, 1.31, 1.36, 1.425)), True); top, hem, m0 = Z(b, 1.460, 1.394), Z(b, 1.044, 1.088), Z(b, 1.172, 1.186)
    SB = lambda v: (lambda w: {'Spine1': 1 - w, 'Spine2': w} if 0 < w < 1 else CH if w else WB)(soft((v.z - m0) / .08)); cut = Z(b, 1.375, 1.330)
    sideb = line((hem, 90), (Z(b, 1.13, 1.155), 86), (Z(b, 1.20, 1.21), 72), (Z(b, 1.30, 1.285), 65), (Z(b, 1.40, 1.35), 62), (top, 68))      # behind, the edge keeps well back at the top, or it shows on the shirt while casting
    side = line((hem, 90), (Z(b, 1.13, 1.155), 86), (Z(b, 1.20, 1.21), 72), (Z(b, 1.30, 1.285), 69), (Z(b, 1.40, 1.35), 76), (top, 84)); nk = [lambda q: top - .050 * f * (1 - soft(q / .7)) - .018 * soft((q - .7) / .3), lambda q: top - .006 - .022 * soft((q - .3) / .4)]
    for back in (0, 1):
        def U(x, z, o=0., back=back):      # x runs over the plate from side to side, -100 to 100; its upper edge follows the neck
            q = abs(x) / 100; z_ = z if z < cut else mix(cut, nk[back](q), (z - cut) / (top - cut)); a = x / 100 * (sideb if back else side)(z_); return HF(180 - a if back else a, z_, o)
        zj, d_ = (Z(b, 1.262, 1.262), .058 * f) if not back else (Z(b, 1.312, 1.294), .058 * f); X = [-100, -82, -54, -27, 27, 54, 82, 100]
        # lower block, then the upper one, which bites into it with square teeth
        low = Z(b, 1.15, 1.165); block(it, U, X, [zj + .034, zj + .004, zj - d_ * .5, zj - d_ - .012, mix(zj, low, .7), low - .03, hem], lambda i, j: True, lambda x, z: .004 - .012 * soft((z - zj - .004) / .03), lambda v: (lambda w: {'Spine1': 1 - w, 'Spine2': w} if 0 < w < 1 else CH if w else WB)(soft((v.z - m0) / .05)), 'lower_block', both=False)
        tooth = lambda i: i in (1, 3, 5)
        block(it, U, X, [top, cut + .02, cut - .025, zj, zj - d_], lambda i, j: j < 3 or tooth(i), .0125, CH, 'upper_block', both=False, th=.017, c=.0095)
    key_(it, U if False else (lambda a, z, o=0.: HF(a, z, o + .0115)), 0, Z(b, 1.322, 1.304), .034 * f, CH, o=.0085, both=False, core=DEEP)
    collar(it, b, f); shoulders(it, b, f)
    it.clear(A.covers(b, 'torso'), only=('shirt',)); under(it, 'shirt', H, hem - .11, hem - .012, lambda a, z: False, share=.70, wide=2., bind=HP); under(it, 'shirt', H, hem - .012, hem + .035, lambda a, z: False, share=.78, wide=2.)
    under(it, 'shirt', H, hem + .035, Z(b, 1.45, 1.385), lambda a, z: hem + .06 < z < Z(b, 1.42, 1.36) and (a < 45 or a > 138), bind=SB, share=.86); slim(it, b, 'shirt'); gore(it, b, H, SB, MAIL, m0 - .04, off=lambda s, t: -.022 + .015 * (1 - soft((s - .12) / .25)), keep_front=62, sink=.010); return it

def collar(it, b, f):
    """A thick upright wall with a square notch at the throat."""
    r = [(1.405, .148, .112, .160, 2.4), (1.448, .114, .099, .137, 2.5), (1.520, .110, .101, .134, 2.5)] if b.k == 0 else [(1.345, .130, .095, .130, 2.4), (1.390, .099, .091, .108, 2.5), (1.456, .095, .092, .105, 2.5)]
    N = Hull(r); t = r[2][0] - .010; low = r[0][0] + .004; X = [-180, -145, -112, -80, -48, -11, 11, 48, 80, 112, 145, 180]; S = lambda a, z, o=0.: N(a, z - .010 * f * math.cos(math.radians(a)) - .004, o)
    block(it, S, X, [t, t - .030 * f, r[1][0] - .002, low], lambda i, j: not (i == 5 and j == 0), .007, CH, 'collar', both=False, th=.010)

def shoulders(it, b, f):
    J = b.J; h, e = J['LeftArm'], b.E['LeftArm']; d = (e - h).normalized(); o = Vector((-d.z, 0, d.x)).normalized(); o = o if o.x > 0 else -o; q = lambda t, r: h + (e - h) * t + o * r; r0 = (.094, .088)[b.k]; LA = {'LeftArm': 1}
    P = [*Z(b, [(.112, 1.462), (.140, 1.474), (.168, 1.474)], [(.092, 1.402), (.114, 1.411), (.140, 1.412)]), (h.x + .042 * f, h.z + .090 * f), (h.x + .080 * f, h.z + .064 * f)] + [(p.x, p.z) for p in (q(.18, r0 * 1.08), q(.42, r0 * 1.03), q(.64, r0 * .99), q(.84, r0 * .97))]
    G = Sweep(P, ((0, .070), (.25, .096), (.5, .100), (1, .090)), ((0, .034 * f), (.12, .050 * f), (.30, .078 * f), (.5, .098 * f), (.75, .098 * f), (1, .086 * f)), ((0, h.y - .004), (.5, h.y - .006), (1, e.y + (h.y - e.y) * .3)))
    # the shoulder block: a level top, an upright outer face, front and back cut square
    top = h.z + .098 * f; x0, x1 = Z(b, .122, .100), h.x + .090 * f; ln = (q(.60, r0 * 1.10)); ye = .092 * f; yc = h.y - .006; zb = Z(b, 1.262, 1.278) - .012
    prof = [(x0, top - .004), (mix(x0, x1, .55), top), (x1 - .004, top), (x1 + .014, top - .020), (ln.x, ln.z)]
    def B(x, y, o=0.):      # x: 0 front edge, 1 front corner, 2 back corner, 3 back edge; y: 0 to 4 along the profile
        j = clamp(int(y), 0, 3); u = y - j; p0, p1 = prof[j], prof[j + 1]; px, pz = mix(p0[0], p1[0], u), mix(p0[1], p1[1], u); a = max(0, min(3, y)) ; dn = Vector((p1[0] - p0[0], 0, p1[1] - p0[1])).normalized(); up = Vector((-dn.z, 0, dn.x)); up = up if up.z + up.x > 0 else -up
        w = ye * mix(.72, 1., soft(y / 1.6)); i = clamp(int(x), 0, 2); s = x - i; c0 = [(-w * 1.02, 1.), (-w, 0.), (w, 0.), (w * 1.02, 1.)]; yy = mix(c0[i][0], c0[i + 1][0], s); dp = mix(c0[i][1], c0[i + 1][1], s) * .062 * f; nrm = up if i == 1 else Vector((0, -1 if i == 0 else 1, 0)); k = .5 if x in (1, 2) else 0.
        if i != 1:      # the front and back faces run straight down to one slanting lower edge
            zl = mix(top - .080 * f, ln.z - .010, clamp((px - x0) / (ln.x - x0))); return Vector((px - .045 * f * dp / (.062 * f) * soft((y - 1.5) / 2.5), yc + yy, mix(pz, min(zl, pz - .012), dp / (.062 * f)))) + nrm * o if x not in (1, 2) else Vector((px, yc + yy, pz)) + (up + nrm).normalized() * 1.25 * o
        nrm = (up + Vector((0, -1 if x <= 1 else 1, 0)) * 1.).normalized() * 1.25 if x in (1, 2) else nrm
        return Vector((px, yc + yy, pz)) - up * dp + nrm * o
    block(it, B, [0, 1, 1.5, 2, 3], [0, 1, 2, 3, 4], lambda i, j: True, .006, LA, 'shoulder_block', th=.012, c=.0095)
    # raised faces in front and behind, and the cloth sleeve as an even band along the lower edge
    for x_ in ([.24, .84], [2.16, 2.76]): block(it, B, x_, [.95, 1.45, 2, 3, 3.62], lambda i, j: True, .0140, LA, 'shoulder_face', th=.012, c=.0065)
    block(it, B, [-.30, .10, 1, 2, 2.90, 3.30], [2.3, 3, 3.75, 4.24], lambda i, j: i in (0, 4) or j == 2, -.004, LA, 'sleeve_band', th=.006, c=.003, ramp=CLOTH, role='wrap')
    # a second, higher face on top, the inner half of the block
    block(it, B, [1.10, 1.5, 1.90], [.35, 1, 1.72], lambda i, j: True, .017, LA, 'shoulder_top', th=.016, c=.008); block(it, B, [1.10, 1.36, 1.64, 1.90], [3.16, 3.46, 3.74], lambda i, j: j == 0 or i != 1, .0145, LA, 'shoulder_face', th=.012, c=.0065)

def hands(b):
    it = new(b, 'Block Gauntlets', 'hands'); glove(it, b, CLOTH); J, e = b.J['LeftForeArm'], b.E['LeftForeArm']; d = (e - J).normalized(); L = (e - J).length; B = {'LeftForeArm': 1}; f = (1., .9)[b.k]
    V = Limb(b, ('LeftForeArm',), J, d, (1, 0, .3), ((.012, .013), (.05, .013), (.10, .012), (.15, .011), (L - .02, .010))); K = [-180, -128, -46, 46, 128, 180]; F = Flat(V, K, (-.05, .055, L - .055, L + .005), True)
    X = [-128, -46, -16, 16, 46, 128]; y0, y1 = .000, L - .046 * f; yj = .070
    block(it, F, X, [-.020 * f, .050, mix(yj, y1, .5), y1], lambda i, j: True, .002, B, 'forearm', th=.010); block(it, F, X, [-.026 * f, .0, yj - .014, yj + .016], lambda i, j: (j == 1) or (j == 0 and i in (1, 2, 3)) or (j == 2 and i in (1, 3)), .0105, B, 'elbow_block', th=.013)
    block(it, F, [-180, -128, -46, 46, 128, 180], [y1 - .004, L + .004], lambda i, j: True, .0085, B, 'wrist_block', th=.014, c=.007); key_(it, lambda a, h, o=0.: F(a, h, o + .006), 0, (y1 + L) / 2, .0215 * f, B, o=.010, dn=1, core=DEEP)
    p, x, nn, u = hand_frame(b); hh, ht = b.J['LeftHand'], b.E['LeftHand']; hl = (ht - hh).length; hb = tuple(q for q in set(b.dom) if q.startswith('LeftHand') and 'Thumb' not in q); HB_ = {'LeftHand': 1}
    M = Limb(b, hb, hh, ht - hh, nn, [(k * hl, .0085) for k in (.05, .3, .6, .85, 1.)], second=(0, 1, 0), half=.012); N_ = Flat(M, (-62, -30, 74, 106), (-.10 * hl, .32 * hl, .62 * hl, .98 * hl), True)
    block(it, N_, [-62, -30, 22, 74, 106], [-.08 * hl, .30 * hl, .60 * hl], lambda i, j: True, .0065, HB_, 'hand_slab', th=.010, c=.006)
    for a0, a1 in ((-34, 16), (26, 80)): block(it, N_, [a0, a1], [.63 * hl, .92 * hl], lambda i, j: True, .0085, HB_, 'knuckle', th=.012, c=.006)
    it.clear(A.covers(b, 'hands'), .002, only=('glove',)); M.tuck(it, 'glove', -.05 * hl, .95 * hl, .0050, lambda u: (u - hh).dot(nn) > .0)
    for g in it.parts:
        if g['name'] == 'glove': g.setdefault('over', {}).update({j: {('Left' if v.x > 0 else 'Right') + 'Hand': 1} for j, v in enumerate(g['v']) for q in [Vector((abs(v.x), v.y, v.z)) - hh] if -.02 * hl < q.dot((ht - hh).normalized()) < .92 * hl and q.dot(nn) > .008})
    V.tuck(it, 'glove', .0, L - .004, .006); return it

def hip_hull(b):
    if b.k == 0: r = [(.58, .230, .180, .210, 2.7), (.68, .226, .174, .206, 2.7), (.78, .216, .164, .197, 2.7), (.88, .194, .150, .182, 2.6), (.96, .164, .134, .156, 2.5), (1.02, .149, .126, .129, 2.5), (1.06, .143, .123, .117, 2.5)]
    else: r = [(.60, .228, .170, .201, 2.6), (.70, .224, .164, .197, 2.6), (.80, .214, .153, .188, 2.6), (.90, .191, .137, .173, 2.5), (.98, .162, .122, .150, 2.5), (1.04, .139, .113, .117, 2.5), (1.08, .127, .110, .096, 2.5), (1.11, .121, .109, .090, 2.5)]
    return Hull(r)

def legs(b):
    it = new(b, 'Coursed Leg Armor', 'legs'); trousers(it, low=-.004, ramp=CLOTH); H = hip_hull(b); f = (1., .97)[b.k]; belt = Z(b, 1.076, 1.118); bb = belt - .052; q0 = Z(b, 0., .028); z = lambda m: m + q0; BT = lambda v: (lambda w: {'Spine': w, 'Hips': 1 - w} if 0 < w < 1 else {'Spine': 1} if w else HP)(1 - soft((v.y + .03) / .12))
    fw = lambda v: soft((-v.y - .01) / .07); mid = lambda k_: lambda v: (lambda w, x: {'LeftUpLeg': w * x, 'RightUpLeg': w * (1 - x), 'Hips': 1 - w} if w > 0 else HP)(mix(k_, 1., fw(v)) * soft((bb - mix(.02, -.01, fw(v)) - v.z) / mix(.22, .14, fw(v))), clamp(.5 + v.x / mix(.16, .12, fw(v)))); B = mid(.86)
    plate(it, H, 0, 180, belt, bb, cols=(.12, .26, .38, .5, .62, .74, .88), rows=(.5,), off=lambda s, t: .020 + .002 * t, bevel='tb', edges='tb', lip=.014, th=.007, bind=BT, center=True, role='wrap', ramp=HIDE, name='belt', **PL)
    key_(it, lambda a, h, o=0.: H(a, h, o + .021), 0, (belt + bb) / 2, .036 * f, {'Spine': 1}, o=.010, both=False, ramp=DEEP)
    # cloth panels under the blocks
    k = dict(role='wrap', ramp=CLOTH, bevel='b', edges='b', lip=.012, both=False, **{**PL, 'smooth': 60}); plate(it, H, -46, 46, bb - .01, z(.625), cols=SP(9), rows=(.18, .36, .54, .72, .88), off=lambda s, t: -.012 + .004 * math.cos(s * math.tau * 3) * soft((t - .1) / .5), bind=B, name='cloth', **k)
    k['both'] = True; plate(it, H, 42, 160, bb - .01, z(.650), cols=SP(9), rows=(.25, .5, .75), off=-.016, bind=B, name='cloth', **k)
    S = lambda a, h, o=0.: H(a, h, o - .012 * soft((h - bb + .05) / .05))
    # lowest first: outer side slab, second course, first course. Every free corner is cut in one square step
    block(it, S, [66, 78, 95, 112, 122], [z(.82), z(.74), z(.700), z(.648)], lambda i, j: True, -.001, B, 'side_slab')
    block(it, S, [20, 36, 52, 68, 84, 102], [z(.95), z(.86), z(.800), z(.740)], lambda i, j: j < 2 or i > 0, .009, B, 'second_course')
    block(it, S, [13, 29, 46, 64, 84, 104], [bb + .012, z(.975), z(.942), z(.888)], lambda i, j: j < 2 or i > 0, .020, B, 'first_course')
    # behind: a full wall, the upper course keyed into the lower, with a square gap in the middle
    X = [101, 116, 134, 160, 169, 191, 200, 226, 244, 259]; block(it, S, X, [z(.950), z(.888), z(.840), z(.805), z(.750)], lambda i, j: j < 3 or i != 4, .009, B, 'rear_wall', both=False); block(it, S, X, [bb + .012, z(.950), z(.888), z(.840)], lambda i, j: j < 2 or i not in (2, 6), .021, B, 'rear_course', both=False)
    knees(it, b, f)
    for p in it.parts:
        if p['name'] == 'trousers': p.setdefault('over', {}).update({i: HP for i, v in enumerate(p['v']) if v.y > .045 and v.z > Z(b, .86, .885)})
    it.clear(A.covers(b, 'legs'), only=('trousers',)); under(it, 'trousers', H, Z(b, .60, .62), Z(b, .80, .82), lambda a, z: False, share=.88, wide=1.5); under(it, 'trousers', H, Z(b, .80, .82), 1.2, lambda a, z: False, share=.80, wide=1.5); under(it, 'trousers', H, bb - .004, 1.2, lambda a, z: False, share=.74, wide=1.5, bind=HP); under(it, 'trousers', H, Z(b, .89, .93), bb - .004, lambda a, z: False, share=.72, wide=1.5, bind=HP); seat(it, H, Z(b, .770, .795), bb - .004, B, share=.64); it.shin.tuck(it, 'trousers', .030, .60, .010); it.kneecap.tuck(it, 'trousers', -.09, .10, .012); return it

def knees(it, b, f):
    J, hip, ank = b.J['LeftLeg'], b.J['LeftUpLeg'], b.J['LeftFoot']; up = (J - hip).normalized(); dn = (ank - J).normalized(); FR, O = (0, -1, 0), (1, 0, 0); hz = lambda z: J.z - z; L = (ank - J).length
    K = Limb(b, ('LeftUpLeg', 'LeftLeg'), J, up, FR, ((-.12, .014), (-.08, .015), (-.03, .017), (.0, .018), (.04, .018)), O); zt, zb = hz(Z(b, .612, .622)), hz(Z(b, .468, .480)); zm = (zt + zb) / 2
    plate(it, K, 40, 320, zm - .016, zm + .016, cols=SP(9), rows=(), off=.004, bevel='tb', edges='tb', lip=.006, th=.006, bind=TH, name='knee_band', role='wrap', ramp=HIDE, **PL)
    kw = curve((0, 0), (.5, .010), (1, 0)); KF = Flat(lambda a, h, o=0.: K(a * (1 - .26 * abs(2 * clamp((h - zt) / (zb - zt)) - 1) ** 1.5), h, o + kw(clamp((h - zt) / (zb - zt)))), (-54, -27, 33, 62), (zt, mix(zt, zb, .30), mix(zt, zb, .70), zb), True)
    block(it, KF, [-54, -27, 33, 62], [zt, mix(zt, zb, .30), mix(zt, zb, .70), zb], lambda i, j: True, .012, KN, 'knee_block', th=.016, c=.010); key_(it, lambda a, h, o=0.: KF(a, h, o + .010), 3, zm, .0265 * f, KN, o=.010, dn=1, ramp=DEEP, tall=1.15)
    G = Limb(b, ('LeftLeg',), J, dn, FR, ((.02, .004), (.09, .006), (.15, .009), (.22, .010), (.29, .010), (L - .085, .012)), O, half=.024); it.shin, it.kneecap = G, K; top, bt = hz(Z(b, .452, .464)), hz(Z(b, .142, .140)); KA = (-180, -142, -100, -40, 40, 100, 142, 180); F = Flat(G, KA, (top - .01, hz(.33), bt), True); C = tuple((a + 180) / 360 for a in KA[1:-1])
    plate(it, F, -180, 180, top, bt - .004, cols=C, rows=((hz(.33) - top) / (bt - top),), off=.0, bevel='t', edges='t', bind=KN, name='greave', lip=.02, **{**PL, 'smooth': 12})
    X = [-180, -142, -100, -40, -16, 16, 40, 100, 142, 180]; block(it, F, X, [top - .008, top + .030 * f, top + .058 * f], lambda i, j: j == 0 or i in (3, 5, 1, 7), .0095, KN, 'shin_band', th=.013, both=True, c=.0075)
    block(it, F, X, [bt - .040, bt - .010, bt + .006], lambda i, j: j == 1 or i in (3, 4, 5), .009, KN, 'ankle_band', th=.012, c=.0065)

def feet(b):
    it = new(b, 'Block Boots', 'feet'); f = (1., .94)[b.k]; FT = {'LeftFoot': 1}; top = Z(b, .178, .176)
    F, Q, hq, arch0 = shoe(it, b, DEEP, SOLE, top, finish=True, snug=.004, grow=.0060); D, d0, d1 = F.D, F.d0, F.d1; toe = d1 - .080 * f; u_ = lambda s: abs(2 * s - 1)
    def low(a, d, o=0.): p = arch0(a, d, o + .0065); p.z = max(p.z, .0172); return p
    xb, dE = toe - .012, d1 + .010; WD = low(90, xb) - low(-90, xb); hw = WD.length / 2; WD.normalize(); cb = (low(90, xb) + low(-90, xb)) / 2; cb.z = .017; zT = low(0, xb).z - .017; nar, hi = .98, .060 * f
    def arch(a, d, o=0.):
        p = low(a, min(d, xb), o)
        if d <= xb: return p
        k_ = (d - xb) / (dE - xb); q = p - cb; q = q - D * q.dot(D); e = cb + D * (dE - xb) + WD * q.dot(WD) * nar + U * q.z * (hi / zT); return (cb + D * (p - cb).dot(D) + q).lerp(e, k_)
    # a blunt block for a toe
    KT = [-120, -84, -46, 46, 84, 120]; it.parts = [p for p in it.parts if p['name'] != 'toe']; TF = Flat(lambda a, d, o=0.: (lambda p: p + U * .009 * soft((p.z - .03) / .02))(arch(a, d, .0075)), KT, (xb - .016, dE)); TB = {'LeftToeBase': 1}; low_ = lambda p: Vector((p.x, p.y, max(.017, p.z - .010)))
    v = [TF(a, d) for d in (xb - .016, dE - .012) for a in KT] + [low_(TF(a, dE)) for a in KT]; it.put(v, [[r * 6 + i, r * 6 + i + 1, r * 6 + i + 7, r * 6 + i + 6] for r in (0, 1) for i in range(5)] + [list(range(12, 18))], 'wrap', TB, lambda p: p - cb - D * .03 - U * .01, True, ramp=DEEP, tone=[0.] * 5 + [.22] * 5 + [.02], closed=False, name='toe', smooth=10)
    S = Flat(arch, (-88, -46, 46, 88), (d0 + .08 * f, d0 + .125 * f, xb, dE)); X = [-86, -46, -15, 15, 46, 86]
    sk = lambda a, d: .004 - .016 * soft((abs(a) - 60) / 26); block(it, S, X, [xb - .046 * f, xb - .002], lambda i, j: True, lambda a, d: .0045 + sk(a, d), FT, 'foot_block', th=.012, c=.006)
    for p in it.parts:
        if p['name'] == 'sole':
            for i, v in enumerate(p['v']):      # a thick sole, ending square under the toe
                if v.z > .008: v.z = .017 + (v.z - .017) + .009
                u = Vector((abs(v.x), v.y, v.z)); d = u.dot(D)
                if d < toe: continue
                q = u - cb; s_ = 1 if q.dot(WD) > 0 else -1; dn_, cut = (dE + .007, .007) if d > d1 + .0065 else (dE, 0.) if d > d1 - .003 else (d, 0.); w_ = hw * (1 - (1 - nar) * (dn_ - xb) / (dE - xb)) + .006 - cut; m = cb + D * (dn_ - cb.dot(D)) + WD * s_ * w_; p['v'][i] = Vector((m.x if v.x > 0 else -m.x, m.y, v.z))
            p.setdefault('over', {}).update({i: {('Left' if v.x > 0 else 'Right') + 'Foot': 1} for i, v in enumerate(p['v']) if Vector((abs(v.x), v.y, v.z)).dot(D) < d0 + .10})
        if p['name'] != 'quarter': continue
        LR = 'Left' if sum(v.x for v in p['v']) > 0 else 'Right'; w = lambda v: soft((v.z - .108) / (top - .118)); p.setdefault('over', {}).update({i: {LR + 'Foot': 1 - w(v), LR + 'Leg': w(v)} if 0 < w(v) < 1 else {LR + ('Leg' if w(v) else 'Foot'): 1} for i, v in enumerate(p['v'])})
    return it

def head(b):
    it = new(b, 'Keyed Helm', 'head'); M = Head(b, .011); f = (1., .95)[b.k]; eye, chin, ap = Z(b, 1.592, 1.552), Z(b, 1.488, 1.438), Z(b, 1.712, 1.668); rx, rf, cy = M.rx * 1.03, M.ry * 1.02, M.cy; fr = lambda x, y, h: Vector((x, cy - y, h)); z0 = eye + .045 * f; nb = chin + Z(b, .040, .022)
    dome = [(z0 + (ap - z0) * u, w, w * 1.05, w * 1.07, 2.9) for u, w in ((0., 1.), (.45, .97), (.72, .87), (.90, .68), (.985, .42))]
    H = Hull([(z, w * rx, a * rf, c * rf, k) for z, w, a, c, k in sorted([(chin - .03, .93, .97, .98, 2.7), (chin + .035, .97, 1.03, 1.02, 2.8), (eye - .02, 1.0, 1.05, 1.06, 2.9), (ap, .001, .001, .001, 2.)] + dome)], fr); C = (.10, .20, .28, .36, .47, .58, .66, .74, .86)
    sl = eye + .010 * f; plate(it, H, 0, 180, ap, lambda s: mix(sl, nb, soft((s - .46) / .06)), cols=C, rows=(.10, .22, .40, .60, .80), off=0., bevel='b', edges='b', bind=HD, center=True, name='skull', lip=.014, th=.009, **{**PL, 'smooth': 38})
    plate(it, lambda a, h, o=0.: H(a, h, o - .004), 0, 100, eye + .030, chin + .004, cols=(.12, .28, .42, .56, .72, .88), rows=(.25, .6), off=0., rim='', edges='', bind=HD, center=True, name='slit', role='dark', ramp=DARK, smooth=60)
    # face: one level slot, a plain block below it, and the raised T
    s0 = eye - .006 * f; bt = chin - .016 * f; X = [-92, -68, -46, -27, -11, 11, 27, 46, 68, 92]; block(it, H, X, [s0, mix(s0, bt, .5), bt], lambda i, j: True, lambda a, h: .0045 + .006 * soft((s0 - h) / (s0 - bt)), HD, 'face_block', both=False, th=.012, c=.006)
    block(it, H, X, [sl + .030 * f, sl - .001], lambda i, j: True, .0085, HD, 'brow_block', both=False, th=.012, c=.006); block(it, H, [-27, -11, 11, 27], [s0 + .001, s0 - .024 * f, bt + .010], lambda i, j: j == 0 or i == 1, lambda a, h: .0115 + .006 * soft((s0 - h) / (s0 - bt)), HD, 'face_T', both=False, th=.012, c=.005)
    # the bar from brow to nape, with a square key at each end
    zz = [sl + .026 * f, eye + .062 * f, eye + .092 * f, ap - .016, ap - .003]; ln_ = [H(0, q, 0.) for q in zz] + [H(180, q, 0.) for q in zz[::-1]] + [H(180, nb + .034 * f, 0.)]; n = len(ln_); c = Vector((0, cy, eye + .02))
    def bar(x, y, o=0.):
        i = clamp(int(y), 0, n - 2); p = ln_[i].lerp(ln_[i + 1], y - i); g = (ln_[min(n - 1, int(round(y)) + 1)] - ln_[max(0, int(round(y)) - 1)]).normalized(); nr = Vector((0, g.z, -g.y)); nr = nr if nr.dot(p - c) > 0 else -nr; return Vector((x, p.y, p.z)) + nr * o
    block(it, bar, [-.0165 * f, .0165 * f], list(range(n)), lambda i, j: True, .0115, HD, 'bar', both=False, th=.028, c=.006)
    key_(it, lambda a, h, o=0.: H(a, h, o + .010), 0, eye + .045 * f, .0185 * f, HD, o=.009, both=False, ramp=DEEP); key_(it, lambda a, h, o=0.: H(a, h, o + .009), 180, eye + .040 * f, .030 * f, HD, o=.011, both=False, ramp=DEEP)
    # square bosses at the temples and a thick skirt round the neck
    block(it, local(H, 90, eye + .004, -1), [-.020 * f, .020 * f], [-.022 * f, .022 * f], lambda i, j: True, .015, HD, 'boss', th=.020, c=.006)
    X = [88, 110, 135, 158, 180, 202, 225, 250, 272]; block(it, H, X, [nb + .040 * f, nb + .012, nb - .012 * f], lambda i, j: True, lambda a, h: .006 + .012 * f * soft((nb + .040 * f - h) / (.05 * f)), HD, 'neck_block', both=False, th=.013, c=.007)
    aventail(it, b, H, chin, f); return it

def aventail(it, b, H, chin, f):
    """Mail from the helmet's rim down into the collar."""
    z1, z0 = chin + .055, Z(b, 1.452, 1.398); wn = (.086, .074)[b.k]; N = Hull([(z0, wn * 1.02, .066 * f, (.106, .094)[b.k], 2.1), (chin, wn, .074 * f, (.104, .092)[b.k], 2.1)]); zi = chin + .030; chn = lambda a, z: .016 * b.k * soft(1 - abs(a) / 45) * soft((z - chin + .025) / .02); drape = lambda a, z, o=0.: N(a, z, o + chn(a, z)).lerp(H(a, z, o - .0075), soft((z - chin + .004) / (zi - chin + .004)))
    plate(it, drape, 0, 180, z1, curve((0, z0), (.32, z0 + .006), (.52, mix(z0, chin, .8)), (.70, chin - .034), (1, chin - .042)), cols=(.08, .18, .30, .42, .55, .68, .84), rows=(.27, .44, .58, .76), off=0., rim='', bevel='b', edges='b', th=.005, lip=.01, bind=lambda v: (lambda w: {'Head': w, 'Neck': 1 - w} if w > 0 else {'Neck': 1})(clamp((v.z - chin + .01) / .04)), center=True, role='wrap', ramp=MAIL, name='aventail', smooth=60)

A.SETS['deepwrought'] = dict(torso=torso, hands=hands, legs=legs, feet=feet, head=head)
