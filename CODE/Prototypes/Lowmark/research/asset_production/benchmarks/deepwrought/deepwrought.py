# Deepwrought, version 2: a few great stones, cut by a master, so closely locked that they need no fastening. Reference: benchmarks/references/Plate/10 Deepwrought.png, build brief: benchmarks/briefs/plate/10_DEEPWROUGHT.md.
# What makes it its own: pale outer stones with a broad worn 45 degree face, dark inner blocks that pass through them, one brass key over a dark slit, and one large keyed notch at each shoulder and at the back of the skirt.
import armour as A, wear
from wear import Worn, shirt, trousers
from plates import *
from hide import shoe
from fur import local
from plate import Hull, Sweep, Limb, under, gore, plate, curve, line, soft, clamp, mix, seat
from slab import Flat, normal, slim, nape
DEEP = ('#3f3642', '#6f6474', '#a093a4', '#d6ccd9'); CORE = ('#1c151d', '#35293a', '#514157', '#75627b'); BRASS = ('#4a3414', '#7f5f2b', '#b08a45', '#dcc07e'); CLOTH = ('#24121f', '#3d2035', '#57314b', '#7a5069'); MAIL = ('#2a1826', '#42263b', '#5b3851', '#7d566f'); HIDE = ('#19161a', '#312c33', '#48424a', '#69616b'); DARK = ('#080608', '#0f0b0e', '#171216', '#211a1f'); SOLE = ('#241c26', '#40343f', '#5e4e5e', '#837084')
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

def stone(it, S, X, Y, mask, o, bind, name, th=.022, w=.0125, e=.0035, r=.014, both=True, ramp=DEEP, tone=0., bulge=.0045, div=1, rows=1, smooth=19, back=True, skip=''):
    """A thick stone on S(x, y, out). Its outline is cut on a grid like `block`, but every outer edge has a broad 45 degree face between two narrow bevels, and free corners are worn round (r).
    Dressed stone: flat faces and hard edges, so the swell (bulge) and the narrow bevels (e) stay small.
    skip: sides ('l', 'r', 't', 'b' of the grid) that meet the mirrored half or lie hidden, and stay square."""
    e *= .30; bulge *= .25; r *= .6; O = o if callable(o) else (lambda x, y: o); on0 = lambda i, j: 0 <= i < len(X) - 1 and 0 <= j < len(Y) - 1 and bool(mask(i, j)); sy = 1 if Y[-1] > Y[0] else -1; sx = 1 if X[-1] > X[0] else -1
    ux = lambda x, y: (lambda h: h * 2 / max(1e-6, (S(x + h, y, 0.) - S(x - h, y, 0.)).length))((X[-1] - X[0]) * .002); uy = lambda x, y: (lambda h: h * 2 / max(1e-6, (S(x, y + h, 0.) - S(x, y - h, 0.)).length))((Y[-1] - Y[0]) * .002)      # units per metre, signed along the grid
    xm, ym = (X[0] + X[-1]) / 2, (Y[0] + Y[-1]) / 2; ax, ay = abs(ux(xm, ym)), abs(uy(xm, ym)); cor = {}; XX, YY = set(X), set(Y); XX |= {mix(p, q, k / div) for p, q in zip(X, X[1:]) for k in range(1, div)}; YY |= {mix(p, q, k / rows) for p, q in zip(Y, Y[1:]) for k in range(1, rows)}
    # free corners: where only one cell touches
    for i in range(len(X)):
        for j in range(len(Y)):
            q = [(a, b_) for a in (-1, 0) for b_ in (-1, 0) if on0(i + a, j + b_)]
            if len(q) != 1: continue
            if (i == 0 and 'l' in skip) or (i == len(X) - 1 and 'r' in skip) or (j == 0 and 't' in skip) or (j == len(Y) - 1 and 'b' in skip): continue
            a, b_ = q[0]; dx, dy = (1 if a == 0 else -1) * sx, (1 if b_ == 0 else -1) * sy; rx_, ry_ = min(r * abs(ux(X[i], Y[j])), .45 * abs(X[i + (1 if a == 0 else -1)] - X[i])), min(r * abs(uy(X[i], Y[j])), .45 * abs(Y[j + (1 if b_ == 0 else -1)] - Y[j])); cor[X[i], Y[j]] = (dx * rx_ * .30, dy * ry_ * .30); XX.add(X[i] + dx * rx_); YY.add(Y[j] + dy * ry_)
    def thin(V, keep, lim):      # leave out inserted lines that nearly coincide with a line already there
        V = sorted(V, reverse=V is None); out = []
        for v in V:
            if out and abs(v - out[-1]) < lim and v not in keep: continue
            if out and abs(v - out[-1]) < lim and out[-1] not in keep: out[-1] = v; continue
            out.append(v)
        return out
    gx, gy = thin(XX, X, .006 * ax), thin(YY, Y, .003 * ay); gx, gy = gx[::sx], gy[::sy]; n, m = len(gx), len(gy); ci = lambda V, v, s: next((k for k in range(len(V) - 1) if s * V[k] - 1e-9 <= s * v <= s * V[k + 1] + 1e-9), -1); on = lambda i, j: 0 <= i < n - 1 and 0 <= j < m - 1 and on0(ci(X, (gx[i] + gx[i + 1]) / 2, sx), ci(Y, (gy[j] + gy[j + 1]) / 2, sy))
    LV = [(e + w + .4 * e, 0.), (w + .4 * e, .4 * e), (.4 * e, .4 * e + w), (0., 1.4 * e + w), (0., th)]; v = []; key = {}; f = []; tn = []
    def vert(k, i, j):
        if (k, i, j) in key: return key[k, i, j]
        x, y = gx[i], gy[j]; q = [(a, b_) for a in (-1, 0) for b_ in (-1, 0) if on(i + a, j + b_)]; ins, drop = LV[k] if k < 5 else (0., th); b_o = bulge * max(0., 1 - ((x - xm) / (X[-1] - xm)) ** 2) * max(0., 1 - ((y - ym) / (Y[-1] - ym)) ** 2); c = cor.get((x, y), (0., 0.)); x += c[0]; y += c[1]
        if len(q) < 4:
            dx = sum(2 * a + 1 for a, _ in q); dy = sum(2 * b_ + 1 for _, b_ in q); hx, hy = (dx > 0) - (dx < 0), (dy > 0) - (dy < 0); k_ = .75 if c != (0., 0.) else 1.
            if (i == 0 and 'l' in skip) or (i == n - 1 and 'r' in skip): hx = 0
            if (j == 0 and 't' in skip) or (j == m - 1 and 'b' in skip): hy = 0
            x += hx * sx * ins * abs(ux(x, y)) * k_; y += hy * sy * ins * abs(uy(x, y)) * k_
        else: drop = 0. if k == 0 else th
        v.append(S(x, y, O(gx[i], gy[j]) + (b_o if k == 0 else 0.) - drop)); key[k, i, j] = len(v) - 1; return key[k, i, j]
    for i in range(n - 1):
        for j in range(m - 1):
            if not on(i, j): continue
            f.append([vert(0, *q) for q in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]); tn.append(tone)
            if back: f.append([vert(4, *q) for q in ((i, j + 1), (i + 1, j + 1), (i + 1, j), (i, j))]); tn.append(-.2)
            for di, dj, a, b_, s in ((-1, 0, (i, j + 1), (i, j), 'l'), (1, 0, (i + 1, j), (i + 1, j + 1), 'r'), (0, -1, (i, j), (i + 1, j), 't'), (0, 1, (i + 1, j + 1), (i, j + 1), 'b')):
                if on(i + di, j + dj) or (s in skip and ((s == 'l' and i == 0) or (s == 'r' and i == n - 2) or (s == 't' and j == 0) or (s == 'b' and j == m - 2))): continue
                for k, t in ((0, .04), (1, .09), (2, .03), (3, -.10)): f.append([vert(k, *a), vert(k, *b_)][::-1] + [vert(k + 1, *a), vert(k + 1, *b_)]); tn.append(tone + t)
    i, j = max(((i, j) for i in range(n - 1) for j in range(m - 1) if on(i, j)), key=lambda q: abs(gx[q[0] + 1] - gx[q[0]]) / ax * abs(gy[q[1] + 1] - gy[q[1]]) / ay); q = [S(gx[i], gy[j], 0.), S(gx[i + 1], gy[j], 0.), S(gx[i + 1], gy[j + 1], 0.)]; nn = (q[1] - q[0]).cross(q[2] - q[1])
    if nn.dot(S((gx[i] + gx[i + 1]) / 2, (gy[j] + gy[j + 1]) / 2, .02) - S((gx[i] + gx[i + 1]) / 2, (gy[j] + gy[j + 1]) / 2, 0.)) < 0: f = [g[::-1] for g in f]
    return it.put(v, f, 'metal', bind, None, both, tone=tn, ramp=ramp, closed=False, name=name, smooth=smooth)
SM = dict(w=.0075, e=.0026, r=.008, th=.016)      # smaller stones: hands, feet, helmet
AL = lambda i, j: True

def key_(it, S, a, h, w, bind, o=.012, both=True, ramp=BRASS, dn=-1, tall=1., core=None, name='key'):
    """The square within a square."""
    c0 = S(a, h); n_ = normal(S, a, h); ux = (S(a + 2, h) - S(a - 2, h)).normalized(); uy = n_.cross(ux); F = lambda x, y, e=0.: c0 + ux * x + uy * y + n_ * e      # always one flat plane
    u = [-w, -w * .50, w * .50, w]; block(it, F, u, [q * tall for q in u], lambda i, j: not (i == 1 and j == 1), o, bind, name, th=o + .004, c=w * .17, both=both, ramp=ramp); u = [-w * .36, w * .36]; block(it, F, u, [q * tall for q in u], lambda i, j: True, o * .72, bind, name, th=o, c=w * .13, both=both, ramp=core or ramp)

def chest_hull(b):
    if b.k == 0: r = [(1.03, .140, .116, .114, 2.45), (1.09, .138, .119, .113, 2.45), (1.16, .150, .131, .129, 2.5), (1.24, .175, .148, .162, 2.6), (1.31, .186, .148, .182, 2.65), (1.37, .185, .126, .184, 2.6), (1.41, .173, .097, .177, 2.5), (1.445, .147, .076, .160, 2.3), (1.475, .114, .064, .140, 2.1)]
    else: r = [(1.075, .120, .101, .089, 2.35), (1.11, .114, .104, .083, 2.35), (1.16, .124, .122, .094, 2.4), (1.21, .145, .135, .118, 2.5), (1.255, .156, .141, .134, 2.5), (1.30, .158, .133, .138, 2.5), (1.34, .150, .108, .131, 2.45), (1.37, .132, .081, .122, 2.3), (1.40, .104, .065, .108, 2.2), (1.425, .088, .066, .098, 2.1)]
    return Hull(r)

def torso(b):
    """In front a shield-shaped stone sits between two rib stones; a dark block runs through all three and carries the brass key. Behind, one monolith is held by the same dark block."""
    it = new(b, 'Keyed Plate', 'torso'); shirt(it, ramp=MAIL, hem=.028, collar=.006); nape(it, b); H = chest_hull(b); f = (1., .88)[b.k]; top, hem, m0 = Z(b, 1.456, 1.391), Z(b, 1.046, 1.090), Z(b, 1.172, 1.186)
    SB = lambda v: (lambda w: {'Spine1': 1 - w, 'Spine2': w} if 0 < w < 1 else CH if w else WB)(soft((v.z - hem) / .24)); z = lambda m, w: Z(b, m, w)
    sh = curve((z(1.17, 1.178), 50), (z(1.21, 1.21), 55), (z(1.27, 1.255), 63), (z(1.33, 1.31), 69), (z(1.40, 1.35), 77), (top, 84)); rb = curve((hem, 95), (z(1.13, 1.155), 95), (z(1.20, 1.21), 88), (z(1.27, 1.255), 76)); nk = lambda q: top - .048 * f * (1 - soft(q / .72)) - .010 * soft((q - .72) / .28); cz = z(1.385, 1.338)
    G_ = .0026      # half a joint
    def U(x, h, o=0.): h_ = h if h < cz else mix(cz, nk(abs(x) / 100), (h - cz) / (top - cz)); return H(x / 100 * sh(h_), h_, o)
    kz, kh = z(1.310, 1.292), .029 * f; z1, z2 = z(1.222, 1.216), z(1.176, 1.180); sw = 14      # the slot for the stem of the dark block
    zl = z(1.176, 1.180); zq = kz + kh * 1.45 + .020; sd = lambda x, h: .0275 if h > zq - .004 else .0185
    stone(it, U, [-100, -sw, sw, 100], [top, cz, zq, zq - .008, kz + kh * 1.45, z(1.250, 1.242), zl], lambda i, j: j < 4 or i != 1, sd, SB, 'shield', both=False, th=.030, w=.0115, bulge=.0055, div=3)
    # rib stones: they rise under the shield, and a square notch in each takes the foot of the dark block
    za = z(1.112, 1.134); stone(it, lambda x, h, o=0.: H(mix(4.6, mix(rb(h), 97, soft((h - z1) / .05)), x), h, o), [0, .30, .62, 1.], [z(1.262, 1.250), z1, za, hem], lambda i, j: i > 0 or j != 2, lambda x, h: .0060 - .004 * soft((hem + .02 - h) / .02), SB, 'rib', th=.022, bulge=.003)
    # the dark block: a bar through ribs and shield, with a stem up to the key
    stone(it, U, [-10.5, 10.5], [kz + kh * 1.33, z(1.24, 1.235), zl - .03], AL, .0158, SB, 'core', both=False, ramp=CORE, th=.030, w=.005, e=.002, r=.006, bulge=0.)
    ft = lambda h: mix(4.0, rb(h), .30) - 1.6; stone(it, lambda x, h, o=0.: H(x / 100 * ft(h), h, o), [-100, -24, 24, 100], [zl + .02, za - .003, hem + .002], lambda i, j: j == 1 or i == 1, lambda x, h: .0042 - .003 * soft((hem + .02 - h) / .02), SB, 'core', both=False, ramp=CORE, th=.018, w=.005, e=.002, r=.006, bulge=0.)
    K_ = lambda o_: (lambda x, h, o=0.: H(0, kz, o + o_) + (H(2, kz) - H(-2, kz)).normalized() * x + U_ * (h - kz)); n_ = normal(H, 0, kz); U_ = (Vector((0, 0, 1)) - n_ * n_.z * .35).normalized()
    kw = .043 * f; kt, kb = kh * 1.55, -kh * 1.75; KW = lambda x, h, o=0.: K_(0)(x * mix(.60, 1., (h - kz - kb) / (kt - kb)), h, o)
    stone(it, KW, [-kw, 0, kw], [kz + kt, kz + kb], AL, .0330, lambda v: SB(Vector((0, 0, kz))), 'key', both=False, ramp=BRASS, th=.030, w=.0105, e=.0028, r=.006, bulge=.002)
    # behind
    mb = curve((hem, 47), (z(1.13, 1.155), 47), (z(1.24, 1.235), 55), (z(1.34, 1.315), 57), (z(1.40, 1.35), 58), (top, 64)); b1, b2 = z(1.352, 1.322), z(1.300, 1.278)
    def V_(x, h, o=0.): h_ = h if h < cz else mix(cz, top - .010 - .016 * soft((abs(x) / 100 - .3) / .4), (h - cz) / (top - cz)); return H(180 - x / 100 * mb(h_), h_, o)
    for s in (1, -1): stone(it, V_, [s * 22, s * 60, s * 100], [top, b1, z(1.20, 1.205), hem], AL, lambda x, h: .0135 - .006 * soft((hem + .02 - h) / .02), SB, 'monolith', both=False, th=.026, w=.0135, bulge=.0045)
    stone(it, V_, [-27, 27], [top - .014, b1, z(1.20, 1.205), hem + .002], AL, lambda x, h: .0175 - .010 * soft((hem + .02 - h) / .02), SB, 'core', both=False, ramp=CORE, th=.030, w=.0070, e=.002, r=.004, bulge=0.)
    sa = curve((hem, 101), (z(1.13, 1.155), 101), (z(1.20, 1.21), 104), (z(1.26, 1.25), 110), (z(1.30, 1.28), 114)); stone(it, lambda x, h, o=0.: H(mix(sa(h) - 3.5, 180 - mb(h) - 3.5, x), h, o), [0, .5, 1.], [z(1.296, 1.276), z(1.18, 1.19), hem], AL, lambda x, h: .0075 - .005 * soft((hem + .02 - h) / .02), SB, 'side_stone', th=.022, w=.010, bulge=.002)
    collar(it, b, f); shoulders(it, b, f)
    it.clear(A.covers(b, 'torso'), only=('shirt',)); under(it, 'shirt', H, hem - .11, hem - .012, lambda a, z: False, share=.70, wide=2., bind=HP); under(it, 'shirt', H, hem - .012, hem + .035, lambda a, z: False, share=.76, wide=2.)
    under(it, 'shirt', H, hem + .035, Z(b, 1.45, 1.385), lambda a, z: hem + .06 < z < Z(b, 1.42, 1.36) and (a < 40 or a > 140), bind=SB, share=.86); slim(it, b, 'shirt'); gore(it, b, H, SB, MAIL, m0 - .04, off=lambda s, t: -.012 + .008 * (1 - soft((s - .12) / .25)), keep_front=82, sink=.0); return it

def collar(it, b, f):
    """Two thick curved walls that lock into a dark block at the throat."""
    r = [(1.385, .146, .092, .158, 2.3), (1.440, .118, .094, .141, 2.4), (1.520, .112, .104, .136, 2.4)] if b.k == 0 else [(1.325, .128, .078, .128, 2.3), (1.385, .102, .086, .110, 2.4), (1.456, .098, .096, .107, 2.4)]
    N = Hull(r); t = Z(b, 1.512, 1.448); S = lambda a, h, o=0.: N(a, h - .016 * f * soft((math.cos(math.radians(a)) + .2) / 1.2), o)
    stone(it, S, [12, 60, 110, 168], [t, t - .045 * f, r[0][0]], AL, .0095, CH, 'collar', th=.018, w=.0085, e=.003, r=.010, bulge=0.)
    stone(it, S, [-17, 17], [t - .014, r[0][0]], AL, .0030, CH, 'core', both=False, ramp=CORE, th=.012, w=.004, e=.002, r=.004, bulge=0.); stone(it, S, [163, 197], [t - .010, r[0][0]], AL, .0035, CH, 'core', both=False, ramp=CORE, th=.012, w=.004, e=.002, r=.004, bulge=0.)

def shoulders(it, b, f):
    """A long worn lintel over the shoulder. A dark tongue fills the large notch in its lower edge and runs down into the arm stone."""
    J = b.J; h, e = J['LeftArm'], b.E['LeftArm']; d = (e - h).normalized(); o = Vector((-d.z, 0, d.x)).normalized(); o = o if o.x > 0 else -o; q = lambda t, r: h + (e - h) * t + o * r; r0 = (.090, .084)[b.k]; LA = lambda v: (lambda w, S_: {S_ + 'Arm': w, S_ + 'Shoulder': 1 - w} if w < 1 else {S_ + 'Arm': 1})(mix(.15, 1., soft((abs(v.x) - h.x + .050 * f) / (.085 * f))), 'Left' if v.x > 0 else 'Right')
    P = [*Z(b, [(.116, 1.462), (.140, 1.470), (.166, 1.468)], [(.096, 1.402), (.116, 1.410), (.140, 1.408)]), (h.x + .044 * f, h.z + .092 * f), (h.x + .098 * f, h.z + .068 * f), (h.x + .130 * f, h.z + .032 * f)] + [(p.x, p.z) for p in (q(.24, r0 * 1.24), q(.42, r0 * 1.08), q(.62, r0 * .95), q(.86, r0 * .82))]
    C2 = lambda a: math.radians(a)
    class Box(Sweep):      # like Sweep, but squarer round the arm
        def __call__(s, a, h_, o_=0.):
            e_ = .02; x = Vector((s.x(h_ + e_) - s.x(h_ - e_), 0, s.z(h_ + e_) - s.z(h_ - e_))).normalized(); n = Vector((-x.z, 0, x.x)); r = C2(a); c = Vector((s.x(h_), s.y(h_), s.z(h_))); k = 2 / 2.45; sn, cs = math.sin(r), math.cos(r); sq = math.copysign(abs(sn) ** k, sn); cq = abs(cs) ** k * (1 if cs > 0 else -1); g = Vector((0, sn * abs(sn) ** .5, 0)) + n * cs * abs(cs) ** .5
            return c + Vector((0, 1, 0)) * s.d(h_) * sq - n * (s.r(h_) * (1 - cq)) + g.normalized() * o_
    G = Box(P, ((0, .074), (.25, .090), (.5, .089), (1, .070)), ((0, .040 * f), (.12, .056 * f), (.30, .076 * f), (.5, .086 * f), (1, .070 * f)), ((0, h.y - .004), (.5, h.y - .006), (1, e.y + (h.y - e.y) * .25))); Lh = G.len
    zt = lambda zz: next((i / 200 for i in range(60, 200) if G.z(i / 200) < zz), 1.); hs, ha = zt(Z(b, 1.196, 1.214)), zt(Z(b, 1.155, 1.176)); nt = .046 * f / Lh
    hc = zt(h.z + .066 * f); hk = mix(.20, hc, .52); h1, h2 = mix(hc, hs, .22), mix(hc, hs, .66)
    def GT(a, h_, o_=0.): k_ = soft((h_ - h1) / (hs - h1)); return G(a * mix(1., .74, k_), h_ - .085 * k_ * (abs(a) / 86) ** 1.4, o_)      # the lower end narrows to a blunt shield
    stone(it, GT, [-86, -58, -24, 24, 58, 86], [.0, .20, hk, hk + .022, hc, h1, h2, hs], lambda i, j: j != 5 or i != 2, lambda x, y: mix(.0215, .0245, soft(y / .2)) if y < hk + .01 else .0145, LA, 'lintel', th=.030, w=.0150, r=.002, bulge=.004)
    stone(it, G, [-25.5, 0, 25.5], [h1 - .006, h2 + .006], AL, .0330, LA, 'core', ramp=CORE, th=.044, w=.0080, e=.002, r=.002, bulge=0.)
    plate(it, G, -116, 116, .0, .62, cols=SP(11), rows=(.25, .5, .75), off=-.018, rim='', edges='', bind=LA, role='wrap', ramp=MAIL, name='pad', smooth=60)

def hands(b):
    """Two half shells locked along the outside by one dark bar, a worn cuff, one hand slab and two knuckles."""
    it = new(b, 'Block Gauntlets', 'hands'); glove(it, b, CLOTH); J, e = b.J['LeftForeArm'], b.E['LeftForeArm']; d = (e - J).normalized(); L = (e - J).length; B = {'LeftForeArm': 1}; f = (1., .9)[b.k]
    V = Limb(b, ('LeftForeArm',), J, d, (1, 0, .3), ((.012, .012), (.05, .012), (.10, .0095), (.15, .0075), (L - .02, .0075))); y1 = L - .040 * f; sm = dict(th=.013, w=.0085, e=.0028, r=.010)
    for s in (1, -1): stone(it, V, [s * 24, s * 66, s * 114, s * 180], [-.014 * f, .055, y1], AL, lambda a, h: .0085, B, 'forearm', bulge=.002, div=2, skip='r', **sm)
    stone(it, V, [-27, 0, 27], [-.004 * f, .06, y1], AL, .0060, B, 'core', ramp=CORE, th=.012, w=.004, e=.002, r=.004, bulge=0.)
    stone(it, V, [-180, -130, -84, -40, 40, 84, 130, 180], [y1 - .004, L + .006], AL, .0110, B, 'cuff', th=.015, w=.0080, e=.0028, r=0., bulge=0., skip='lr')
    p, x, nn, u = hand_frame(b); hh, ht = b.J['LeftHand'], b.E['LeftHand']; hl = (ht - hh).length; hb = tuple(q for q in set(b.dom) if q.startswith('LeftHand') and 'Thumb' not in q); HB_ = {'LeftHand': 1}
    M = Limb(b, hb, hh, ht - hh, nn, [(k * hl, .0085) for k in (.05, .3, .6, .85, 1.)], second=(0, 1, 0), half=.012); hs = dict(th=.012, w=.0055, e=.0022, r=.007)
    stone(it, M, [-50, 22, 94], [-.08 * hl, .28 * hl, .60 * hl], AL, .0065, HB_, 'hand_slab', bulge=.002, **hs)
    for a0, a1 in ((-38, 19), (25, 82)): stone(it, M, [a0, a1], [.64 * hl, .93 * hl], AL, .0080, HB_, 'knuckle', bulge=.001, **hs)
    it.clear(A.covers(b, 'hands'), .002, only=('glove',)); M.tuck(it, 'glove', -.05 * hl, .95 * hl, .0050, lambda u: (u - hh).dot(nn) > .0)
    for g in it.parts:
        if g['name'] == 'glove': g.setdefault('over', {}).update({j: {('Left' if v.x > 0 else 'Right') + 'Hand': 1} for j, v in enumerate(g['v']) for q in [Vector((abs(v.x), v.y, v.z)) - hh] if -.02 * hl < q.dot((ht - hh).normalized()) < .92 * hl and q.dot(nn) > .008})
    V.tuck(it, 'glove', .0, L - .004, .013); return it

def hip_hull(b):
    if b.k == 0: r = [(.58, .276, .200, .236, 2.7), (.68, .262, .190, .226, 2.7), (.78, .238, .174, .210, 2.7), (.88, .200, .153, .186, 2.6), (.96, .164, .134, .156, 2.5), (1.02, .149, .126, .129, 2.5), (1.06, .143, .123, .117, 2.5)]
    else: r = [(.60, .268, .190, .226, 2.6), (.70, .255, .180, .216, 2.6), (.80, .232, .163, .200, 2.6), (.90, .196, .140, .177, 2.5), (.98, .162, .122, .150, 2.5), (1.04, .139, .113, .117, 2.5), (1.08, .127, .110, .096, 2.5), (1.11, .121, .109, .090, 2.5)]
    return Hull(r)

def legs(b):
    it = new(b, 'Coursed Leg Armor', 'legs'); trousers(it, low=-.004, ramp=CLOTH); H = hip_hull(b); f = (1., .97)[b.k]; belt = Z(b, 1.076, 1.118); bb = belt - .052; q0 = Z(b, 0., .028); z = lambda m: m + q0; BT = lambda v: (lambda w: {'Spine': w, 'Hips': 1 - w} if 0 < w < 1 else {'Spine': 1} if w else HP)(1 - soft((v.y + .03) / .12))
    fw = lambda v: soft((-v.y - .01) / .07); mid = lambda k_, wd=.12: lambda v: (lambda w, x: {'LeftUpLeg': w * x, 'RightUpLeg': w * (1 - x), 'Hips': 1 - w} if w > 0 else HP)(mix(k_, 1., fw(v)) * soft((bb - mix(.02, -.01, fw(v)) - v.z) / mix(.22, .14, fw(v))), clamp(.5 + v.x / mix(.16, wd, fw(v)))); B = mid(.86); BC = mid(.86, .24)
    plate(it, H, 0, 180, belt, bb, cols=(.12, .26, .38, .5, .62, .74, .88), rows=(.5,), off=.007, bevel='tb', edges='tb', lip=.014, th=.007, bind=BT, center=True, role='wrap', ramp=HIDE, name='belt', **PL)
    # cloth panels under the blocks
    k = dict(role='wrap', ramp=CLOTH, bevel='b', edges='b', lip=.012, both=False, **{**PL, 'smooth': 60}); plate(it, H, -46, 46, bb - .01, z(.672), cols=SP(9), rows=(.18, .36, .54, .72, .88), off=lambda s, t: -.010 - .004 * soft(t / .4) + .003 * math.cos(s * math.tau * 3) * soft((t - .1) / .5), bind=BC, name='cloth', **k)
    k['both'] = True; plate(it, H, 42, 160, bb - .01, z(.650), cols=SP(9), rows=(.25, .5, .75), off=-.026, bind=B, name='cloth', **k)
    S = lambda a, h, o=0.: H(a, h, o); Y = [bb + .036, z(.900), z(.805), z(.742)]
    # two overlapping stones on each hip over a dark one; the front stone has one large worn step
    stone(it, S, [41, 78, 118], [z(.830), z(.730), z(.632)], AL, -.002, B, 'core', ramp=CORE, th=.016, w=.0095, bulge=.002)
    # two levels all round: a short upper course laps the lower one, and each ends in one deep worn step
    Y1 = [z(.945), z(.840), z(.742)]; T1 = [bb + .036, z(.925), z(.868)]
    stone(it, S, [60, 92, 124], Y1, AL, .0080, B, 'side_stone', th=.018, w=.0110, bulge=.004, div=2)
    stone(it, S, [12, 42, 76], Y1, lambda i, j: j < 1 or i > 0, .0190, B, 'hip_stone', th=.020, w=.0130, bulge=.004, div=2)
    stone(it, S, [62, 94, 126], T1, AL, .0290, B, 'side_cap', th=.022, w=.0130, bulge=.003)
    stone(it, S, [11, 42, 76], T1, lambda i, j: j < 1 or i > 0, .0400, B, 'hip_cap', th=.024, w=.0150, bulge=.003)
    stone(it, S, [-26, -13, 0, 13, 26], [bb - .002, z(.852), z(.745), z(.655)], lambda i, j: j == 1 or i in (1, 2), lambda x, h: .0060 + .021 * soft((bb - .05 - h) / .20), BC, 'center_stone', both=False, ramp=CORE, th=.010, w=.0095, bulge=.002, div=2, rows=3, back=False)
    # behind, two tall stones and the dark tongue that locks them, with one large notch in the lower edge
    stone(it, S, [121.5, 146, 162, 173.5], [z(.945), z(.840), z(.762), z(.702)], lambda i, j: j < 2 or i < 2, .0120, B, 'rear_stone', th=.020, w=.0120, bulge=.004, div=2)
    stone(it, S, [122, 148, 173], [bb + .036, z(.925), z(.868)], AL, .0320, B, 'rear_cap', th=.022, w=.0140, bulge=.003)
    stone(it, S, [169, 191], [bb + .034, z(.880), z(.738)], AL, .0110, B, 'core', both=False, ramp=CORE, th=.018, w=.005, e=.002, r=.006, bulge=0.)
    knees(it, b, f)
    for p in it.parts:
        if p['name'] == 'trousers': p.setdefault('over', {}).update({i: HP for i, v in enumerate(p['v']) if v.y > .045 and v.z > Z(b, .86, .885)})
    it.clear(A.covers(b, 'legs'), only=('trousers',)); under(it, 'trousers', H, Z(b, .60, .62), Z(b, .80, .82), lambda a, z: False, share=.88, wide=1.5); under(it, 'trousers', H, Z(b, .775, .803), Z(b, .985, 1.02), lambda a, z: min(abs(a), 360 - abs(a)) > 118, share=.80, wide=1.5); under(it, 'trousers', H, Z(b, .80, .82), 1.2, lambda a, z: False, share=.80, wide=1.5); under(it, 'trousers', H, bb - .004, 1.2, lambda a, z: False, share=.74, wide=1.5, bind=HP); under(it, 'trousers', H, Z(b, .89, .93), bb - .004, lambda a, z: False, share=.72, wide=1.5, bind=HP); seat(it, H, Z(b, .770, .795), bb - .004, B, share=.64); it.shin.tuck(it, 'trousers', .030, .60, .010); it.kneecap.tuck(it, 'trousers', -.09, .10, .012); return it

def knees(it, b, f):
    J, hip, ank = b.J['LeftLeg'], b.J['LeftUpLeg'], b.J['LeftFoot']; up = (J - hip).normalized(); dn = (ank - J).normalized(); FR, O = (0, -1, 0), (1, 0, 0); hz = lambda z: J.z - z; L = (ank - J).length
    K = Limb(b, ('LeftUpLeg', 'LeftLeg'), J, up, FR, ((-.12, .014), (-.08, .015), (-.03, .017), (.0, .018), (.04, .018)), O); zt, zb = hz(Z(b, .612, .622)), hz(Z(b, .456, .468)); zm = (zt + zb) / 2
    plate(it, K, 40, 320, zm - .016, zm + .016, cols=SP(9), rows=(), off=.004, bevel='tb', edges='tb', lip=.006, th=.006, bind=TH, name='knee_band', role='wrap', ramp=HIDE, **PL)
    stone(it, lambda a, h, o=0.: K(a * (1 - .22 * abs(2 * clamp((h - zt) / (zb - zt)) - 1) ** 1.6), h, o + .006 * math.sin(math.pi * clamp((h - zt) / (zb - zt)))), [-52, 5, 62], [zt, zm, zb], AL, .013, KN, 'knee', th=.022, w=.012, r=.018, bulge=.004)
    G = Limb(b, ('LeftUpLeg', 'LeftLeg'), J, dn, FR, ((-.03, .019), (.02, .017), (.09, .015), (.15, .012), (.22, .007), (.29, .005), (L - .085, .0065)), O, half=.024); it.shin, it.kneecap = G, K; top, bt = hz(Z(b, .456, .468)), hz(Z(b, .138, .136)); k = dict(th=.014, w=.0100, e=.0030, r=.012, bulge=.002)
    for s in (1, -1): stone(it, G, [s * 22, s * 62, s * 116, s * 180], [top - .016, hz(.37), hz(.25), bt], AL, lambda a, h: .0065, KN, 'shin', div=2, skip='r', **k)
    # a cuff stone round the top, with the dark bar let into its middle
    for s in (1, -1): stone(it, G, [s * 20, s * 44, s * 76, s * 124], [top - .020, top + .030, top + .064], lambda i, j: j < 1 or i > 0, lambda a, h: .0205, KN, 'shin_cuff', **{**k, 'th': .018, 'w': .0090})
    stone(it, G, [-23, 0, 23], [top - .008, hz(.37), hz(.25), bt], AL, .0060, KN, 'core', ramp=CORE, th=.012, w=.004, e=.002, r=.004, bulge=0.)

def feet(b):
    it = new(b, 'Block Boots', 'feet'); f = (1., .94)[b.k]; FT = {'LeftFoot': 1}; top = Z(b, .178, .176)
    F, Q, hq, arch0 = shoe(it, b, DEEP, SOLE, top, finish=True, snug=.002, grow=.0045); D, d0, d1 = F.D, F.d0, F.d1; toe = d1 - .080 * f; u_ = lambda s: abs(2 * s - 1)
    def low(a, d, o=0.): p = arch0(a, d, o + .0065); p.z = max(p.z, .0172); return p
    xb, dE = toe - .012, d1 + .010; WD = low(90, xb) - low(-90, xb); hw = WD.length / 2; WD.normalize(); cb = (low(90, xb) + low(-90, xb)) / 2; cb.z = .017; zT = low(0, xb).z - .017; nar, hi = 1.0, .072 * f
    def arch(a, d, o=0.):
        p = low(a, min(d, xb), o)
        if d <= xb: return p
        k_ = (d - xb) / (dE - xb); q = p - cb; q = q - D * q.dot(D); e = cb + D * (dE - xb) + WD * q.dot(WD) * nar + U * q.z * (hi / zT); return (cb + D * (p - cb).dot(D) + q).lerp(e, k_)
    # a blunt, slightly domed toe stone, and a separate stone on the instep
    it.parts = [p for p in it.parts if p['name'] != 'toe']; TB = {'LeftToeBase': 1}
    def dm(a, d, o=0.):
        p = arch(a, min(d, dE), .0065 + o * (1 if d <= dE else .5)) 
        if d > dE: k_ = min(1., (d - dE) / .03); p.z = mix(p.z, .0165, k_); p = p + D * (.010 * math.sin(math.pi / 2 * min(1., k_ * 1.6)) + o * .8)
        return p
    stone(it, dm, [-112, -82, -46, 46, 82, 112], [xb - .014, mix(xb, dE, .6), dE, dE + .012, dE + .03], AL, .002, TB, 'toe', th=.020, w=.0095, e=.0030, r=.004, bulge=.002, skip='b')
    for d_, e_, o_ in ((d0 + .075 * f, xb - .006, .0190),): stone(it, arch, [-84, -46, 0, 46, 84], [d_, e_], AL, o_, FT, 'instep', th=.018, w=.0120, e=.0028, r=.012, bulge=.002)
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
    it = new(b, 'Keyed Helm', 'head'); M = Head(b, .011); f = (1., .95)[b.k]; eye, chin, ap = Z(b, 1.592, 1.552), Z(b, 1.488, 1.438), Z(b, 1.718, 1.674); rx, rf, cy = M.rx * 1.03, M.ry * 1.02, M.cy; fr = lambda x, y, h: Vector((x, cy - y, h)); z0 = eye + .045 * f; nb = chin + Z(b, .040, .022)
    H = Hull([(z, w * rx, a * rf, c * rf, k) for z, w, a, c, k in ((chin - .03, .57, .97, .92, 2.05), (chin + .035, .74, 1.04, 1.0, 2.15), (eye - .02, .955, 1.06, 1.05, 2.4), (eye + .034, 1.0, 1.05, 1.07, 2.45), (ap, .97, 1.02, 1.05, 2.4))], fr); zc = eye + .030; rz = ap - zc; pw, pc = 2 / 2.75, 2 / 4.2; se = lambda v, k=pw: math.copysign(abs(v) ** k, v)
    zr, zt = zc + .50 * rz, ap + .004; ryr = rf * .60; xr = .020 * f; u_ = zr - zc
    def base(a, s):      # s: below 1 the upright wall, 1 to 2 the slab that leans in to the ridge
        w = H(a, zc + min(s, 1.) * u_, -.013 * f * soft((min(s, 1.) - .44) / .56))
        if s <= 1: return w
        q = min(a, 180 - a); return w.lerp(Vector((xr * soft(q / 13) if a else 0., cy + rf * .02 - ryr * se(math.cos(math.radians(a)), .8), zt)), s - 1) + Vector((math.sin(math.radians(a)) * .5, -math.cos(math.radians(a)) * .5, .8)) * (.017 * f * math.sin(math.pi * (s - 1)))
    def D(a, s, o=0.):
        s0, s1 = (s - .08, s + .08) if s != 1 else (.92, 1.08); s1 = min(s1, 2.); n = (base(a + 2, min(s, 1.98)) - base(a - 2, min(s, 1.98))).cross(base(a, s1) - base(a, s0)).normalized(); P = base(a, s); n = n if n.dot(P - Vector((0, cy, zc - .02))) > 0 else -n; return P + n * o
    RD = lambda y, z_: Vector((0, cy + rf * .02 + y * ryr, zt + (z_ - .008) * f)); CL = [(-.52, H(0, zc - .52 * u_)), (0, H(0, zc)), (1, H(0, zr, -.013 * f)), (2, RD(-.86, -.004)), (2.5, RD(-.30, .008)), (3, RD(.45, .006)), (3.5, RD(1.0, -.010)), (4, H(180, zr, -.013 * f)), (5, H(180, zc)), (6, H(180, nb - .004))]
    def W(x, q, o=0.):      # the wedge along the middle, from the brow over the ridge to the nape
        c = lambda v: next(A_.lerp(B__, (v - p) / (r_ - p)) for (p, A_), (r_, B__) in zip(CL, CL[1:]) if v <= r_ + 1e-9); q = min(6., max(-.52, q)); d = c(min(6., q + .12)) - c(max(-.52, q - .12)); n = Vector((0, d.z, -d.y)).normalized() * (1 if d.z * -1 <= 0 else 1); m = c(q) - Vector((0, cy, zc - .03)); n = n if n.dot(m) > 0 else -n; return c(q) + Vector((x, 0, 0)) + n * o
    hs = dict(th=.014, w=.0085, e=.0028, r=.010); dk = dict(rim='', edges='', bind=HD, role='dark', ramp=DARK, name='slit', smooth=60)
    plate(it, lambda a, h, o=0.: H(a, h, o - .004 + .0065 * soft(1 - abs(a) / 16)), 0, 180, zc + .002, lambda s: mix(chin + .004, nb + .004, soft((s - .4) / .3)), cols=SP(9), rows=(.25, .6), off=0., center=True, **dk); plate(it, lambda a, h, o=0.: D(a, h, o - .003), 0, 180, 0, 2, cols=SP(12), rows=(.25, .5, .75), off=0., center=True, **dk)
    # each crown half is one stone: an upright wall that ends in a thick lintel over the eyes, and a slab that leans in to the wedge
    ea = lambda a: 12 + 0 * a; stone(it, D, [12, 46, 76, 112, 138, 168], [-.52, .30, .44, 1., 1.42, 2.], AL, lambda a, s: .0160 + .0085 * soft((78 - a) / 26) * soft((.44 - s) / .12), HD, 'crown', bulge=0., skip='b', **{**hs, 'th': .020, 'w': .0080})
    stone(it, lambda x, q, o=0.: W(x * curve((-.52, 1.18), (1, 1.10), (2, 1.08), (3, 1.10), (4, 1.08), (6, .92))(q), q, o), [-.0300 * f, .0300 * f], [-.52, .30, 1., 2., 2.5, 3., 3.5, 4., 5., 6.], AL, .0285, HD, 'capstone', both=False, ramp=CORE, th=.051, w=.0080, e=.0026, r=.006, bulge=0.)
    # each cheek is one slab from the narrow slit in front, up over the temple and round to the nape
    JW = lambda a, h, o=0.: H(a, h - .015 * f * (1 - soft(a / 62)) * soft((nb + .035 - h) / .05), o); stone(it, JW, [0, 34, 64, 104, 140, 171], [zc + .012, eye - .012, nb, chin - .016 * f], lambda i, j: (j == 0 and i > 1) or j == 1 or (j == 2 and i < 3), lambda a, h: .0100 + .009 * f * (1 - soft(a / 34)) + .004 * f * soft((nb + .03 - h) / .04) * soft((a - 104) / 30), HD, 'cheek', bulge=.003, div=2, skip='l', **{**hs, 'th': .018, 'w': .0090, 'r': .012})
    aventail(it, b, H, chin, f); return it

def aventail(it, b, H, chin, f):
    """Mail from the helmet's rim down into the collar."""
    z1, z0 = chin + .055, Z(b, 1.452, 1.398); wn = (.086, .074)[b.k]; N = Hull([(z0, wn * 1.02, .066 * f, (.106, .094)[b.k], 2.1), (chin, wn, .074 * f, (.104, .092)[b.k], 2.1)]); zi = chin + .030; chn = lambda a, z: .016 * b.k * soft(1 - abs(a) / 45) * soft((z - chin + .025) / .02); drape = lambda a, z, o=0.: N(a, z, o + chn(a, z)).lerp(H(a, z, o - .0075), soft((z - chin + .004) / (zi - chin + .004)))
    plate(it, drape, 0, 180, z1, curve((0, z0), (.32, z0 + .006), (.52, mix(z0, chin, .8)), (.70, chin - .034), (1, chin - .042)), cols=(.08, .18, .30, .42, .55, .68, .84), rows=(.27, .44, .58, .76), off=0., rim='', bevel='b', edges='b', th=.005, lip=.01, bind=lambda v: (lambda w: {'Head': w, 'Neck': 1 - w} if w > 0 else {'Neck': 1})(clamp((v.z - chin + .01) / .04)), center=True, role='wrap', ramp=MAIL, name='aventail', smooth=60)

A.SETS['deepwrought'] = dict(torso=torso, hands=hands, legs=legs, feet=feet, head=head)
