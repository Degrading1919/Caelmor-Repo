"""Bows, staves, shields and crossbows. Bows and staves follow the woods; shields and crossbow fittings follow the metals.

Bow: origin at the grip, arrow toward -X, string at x = +0.15. Staff: origin at the main grip, foot at -0.95, top at +0.75.
Shield: origin at the fist, face toward -Y, elbow toward +X. Crossbow: origin at the trigger grip, bolt toward -X, limbs along Y.
RuneScape reference (feel only): one bow frame recoloured per wood, one crossbow frame with metal limbs. Here every wood and metal also changes the outline.
"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from weapons import *
import kit
W9 = {'timber': ('#3f2b1a', '#6b4b2e', '#8a6440', '#b98f63'), 'goatwillow': ('#6a5434', '#a58a5c', '#cdb282', '#ead8b0'), 'riverash': ('#55391b', '#8d6536', '#b3874f', '#dcb57e'), 'stillwillow': ('#34463c', '#5f7462', '#83957c', '#bccab0'), 'stormwood': ('#353d47', '#757f88', '#a3abb0', '#dde3e6'),
      'bogoak': ('#14100e', '#2f2723', '#46392f', '#7d6a58'), 'ventpine': ('#28100b', '#5c2416', '#84351f', '#c9704a'), 'glasswood': ('#1c100a', '#4a2d1c', '#6a4430', '#a87a54'), 'firstwood': ('#857450', '#c9b98f', '#ece3cb', '#fffdf4')}
for k_, v_ in W9.items(): RAMPS['stave_' + k_] = v_; WOODS.add('stave_' + k_)
RAMPS.update({'bark': ('#2c2118', '#4b3b2c', '#6e5a44', '#97806a'), 'glassamber': ('#6b3110', '#b5641a', '#e58a24', '#fff0d2'), 'leaf': ('#4f6130', '#839a55', '#a9bf7a', '#d8e6b4'), 'twine': ('#5b4826', '#94794e', '#b99a6b', '#ddc79c'), 'goathide': ('#33231a', '#5f4532', '#86664b', '#b8967a'), 'emberglass': ('#8d3a2c', '#d9684f', '#ff9a7a', '#ffe2d6'), 'plankwood': ('#3a2415', '#6e4a2c', '#8a6440', '#b98f63')}); WOODS.add('plankwood')
bump = lambda t, c, w: math.exp(-((t - c) / w) ** 2)
def spl(P):
    """Smooth curve through points, t 0 to 1."""
    k = len(P) - 1; Q = [Vector(p) for p in P]
    def f(t):
        u = max(0, min(1, t)) * k; j = min(int(u), k - 1); f_ = u - j; a, b, c, d = (Q[max(0, min(k, i))] for i in (j - 1, j, j + 1, j + 2))
        return (2 * b + (c - a) * f_ + (2 * a - 5 * b + 4 * c - d) * f_ ** 2 + (3 * b - a - 3 * c + d) * f_ ** 3) / 2
    return f
def poly(P):
    k = len(P) - 1; Q = [Vector(p) for p in P]
    def f(t): u = max(0, min(1, t)) * k; j = min(int(u), k - 1); return Q[j].lerp(Q[j + 1], u - j)
    return f
def limb(name, c, a, b, m, s=1, t0=0., t1=1., n=30, sides=14, sq=2., tw=0., rib=0., tone=None, off=0., sharp=50):
    """Rounded bar along a curve in the XZ plane. a: half depth in plane, b: half width across, in cm. s=-1 mirrors downward."""
    R = []; T_ = {}; G_ = {}; g = lambda q: q if callable(q) else (lambda t: q); a, b = g(a), g(b); bow = kit.CUR.name.endswith('_bow'); wood = m.split('.')[0] in WOODS; ln = 0; last = None
    if bow:
        c0 = c; c = lambda t: (lambda p: Vector((p.x * min(1, max(0, (p.y - 7.5) / 9)), p.y)))(c0(t))
    for i in range(n):
        t = t0 + (t1 - t0) * i / (n - 1); p = c(t); d = (c(min(1, t + .01)) - c(max(0, t - .01))).normalized(); q = Vector((-d.y, d.x)) * -1; r = []; ln += (p - last).length if last else 0; last = p; hold = max(0, min(1, (11 - p.y) / 3)) if bow else 0; ua = a(t) + (min(a(t), 1.36) - a(t)) * hold; ub = b(t) + (min(b(t), 1.36) - b(t)) * hold
        for j in range(sides):
            w = j / sides * TAU; C, S = math.cos(w), math.sin(w); u = ua * math.copysign(abs(C) ** (2 / sq), C); v = ub * math.copysign(abs(S) ** (2 / sq), S); k = 1 + rib * max(0, math.cos(w + t * tw)) ** 5
            x = p + q * (u * k + off); P_ = (x.x / 100, v * k / 100, s * x.y / 100); r.append(P_); G_[tuple(round(e, 5) for e in P_)] = (C * .016 + s * .1, S * .016, ln / 100)
            if tone: T_[tuple(round(e, 5) for e in P_)] = tone(t, w)
        R.append(r if s > 0 else r[::-1])
    o = loft(name, R, m + '.g' if wood else m, sharp, tone=(lambda c_: T_.get(tuple(round(e, 5) for e in c_), 0)) if tone else None)
    if wood: grain(o, lambda c_: G_.get(tuple(round(e, 5) for e in c_), (0, 0, 0)))
    return o
def grain(o, f):
    """Store which way the wood runs, so painted grain follows the part and never crosses it."""
    A = o.data.attributes.new('grain', 'FLOAT_VECTOR', 'POINT')
    for i, v in enumerate(o.data.vertices): A.data[i].vector = f(v.co)
def tie(c, t, s, r, m, h=1.6, st='cord', pitch=.9):
    """Binding round a limb at curve position t, tilted with the limb."""
    before = set(kit.CUR.objects); p = c(t); d = (c(min(1, t + .01)) - c(max(0, t - .01))).normalized(); wrap(-h, h, r, m, pitch, .28, st)
    A = Matrix.Translation((p.x / 100, 0, s * p.y / 100)) @ Matrix.Rotation(math.atan2(d.x, d.y) * s, 4, 'Y')
    for o in kit.CUR.objects:
        if o not in before: o.data.transform(A)
def string(z0, z1, x=15.): loft('string', [[((x + .17 * math.cos(a)) / 100, .17 / 100 * math.sin(a), z / 100) for a in [k * TAU / 6 for k in range(6)]] for z in (z0, z1)], 'string')
def ell(cx, cz, rx, rz, n=16, rot=0): return [((cx + rx * math.cos(a) * math.cos(rot) - rz * math.sin(a) * math.sin(rot)) / 100, (cz + rx * math.cos(a) * math.sin(rot) + rz * math.sin(a) * math.cos(rot)) / 100) for a in [k * TAU / n for k in range(n)]]

# ---------------------------------------------------------------- bows
class Bow:
    def timber(s):
        m = 'stave_timber'; c = spl([(0, 0), (0, 12), (-.6, 30), (4.5, 49), (15.6, 65)])
        for q in (1, -1): limb('limb', c, lambda t: 1.6 - .75 * t, lambda t: 1.5 + 1.0 * math.sin(math.pi * min(1, t * 1.2)) - .7 * t, m, q, sq=2.6, tone=lambda t, w: .06 * math.sin(3 * w)); tie(c, .93, q, 1.25, 'twine', 1.5); tie(c, .42, q, 2.1, 'twine', 1.6); plate('notch', [(x / 100, q * z / 100) for x, z in ((12.9, 62.6), (15.2, 63.6), (14.4, 61.6))], m + '.dark', th=.0125, edge=.012, bev=.001, r=0)
        wrap(-7.4, 7.4, 1.5, 'twine', 1.1, .3, 'cord'); string(-63, 63, 14.6)
    def goatwillow(s):
        m = 'stave_goatwillow'; K = (.22, .47, .68)
        for q in (1, -1):
            c = spl([(0, 0), (0, 10), (-3.4, 28), (1.5 + .8 * q, 48), (15.4, 65)]); f = lambda t, q=q: 1.45 - .55 * t + .55 * sum(bump(t, k + .04 * q, .022) for k in K)
            limb('limb', c, f, f, m, q, n=60, tone=lambda t, w, q=q: -.42 * sum(bump(t, k + .04 * q, .013) * max(0, math.sin(w + k * 9)) ** 1 for k in K) - .30 * sum(bump(t, k + .04 * q, .013) * max(0, -math.sin(w + k * 9)) for k in K)); limb('bark', c, lambda t: 1.22 + .10 * math.sin(t * 90), lambda t: 1.18 + .1 * math.cos(t * 70), 'bark', q, .82, 1., 14)
            fin('ragged', [(c(.83).x + .9, q * c(.83).y), (c(.77).x + .8, q * c(.77).y), (c(.74).x + .9, q * c(.74).y)], taper(.7), taper(.7), taper(1.15), 'bark', n=6)
        wrap(-7, 7, 1.45, 'goathide', 2.4, .26); string(-62.4, 62.4, 14.2)
    def riverash(s):
        m = 'stave_riverash'; c = spl([(0, 0), (0, 12), (-1.2, 30), (3.6, 48), (15.2, 63.4)])
        for q in (1, -1):
            limb('limb', c, lambda t: 1.0 - .35 * t, lambda t: 1.6 + 1.5 * math.sin(math.pi * min(1, t * 1.25 + .05)) - .7 * t, m, q, sq=3.2); fin('horn_cap', [(14.0, q * 61.9), (15.8, q * 64.2), (17.6, q * 65.4), (19.4, q * 64.6)], taper(1.05, .6), taper(1.05, .6), taper(1.15, .6), 'horn', n=10)
            for t in (.24, .27): limb('scribed_ring', c, 1.25, lambda t: 1.6 + 1.5 * math.sin(math.pi * min(1, t * 1.25 + .05)) - .7 * t + .06, m + '.dark', q, t - .004, t + .004, 3, sq=3.2)
            block('grip_block', [(q * z, a, b) for z, a, b in ((7.2, 1.8, 1.9), (9.5, 2.0, 2.2), (12.4, 1.25, 2.3))][::q], m, .4)
        wrap(-7.4, 7.4, 1.55, 'navyleather', 2.4, .22); string(-61.6, 61.6, 14.4)
    def stillwillow(s):
        m = 'stave_stillwillow'; wv = lambda t, w: .13 * math.sin(w * 2 + 9 * math.sin(t * 7))
        for q, C, L in ((1, [(0, 0), (.6, 11), (-6.2, 26), (2.4, 42), (9.4, 50), (14.4, 58)], [(13.8, 57), (17, 63), (22, 64.6), (22.4, 58.4), (18.8, 58.6)]), (-1, [(0, 0), (.6, 11), (-6.2, 26), (2.4, 42), (9.4, 50), (14.4, 57)], [(13.8, -56), (16.6, -65), (17.6, -74), (27, -71), (22.6, -61.6)])):
            c = spl(C); limb('limb', c, lambda t: 1.6 - .5 * t, lambda t: 1.6 + .5 * math.sin(math.pi * t) - .5 * t, m, q, n=44, tone=wv); fin('curl', L, taper(1.15, .6), taper(1.15, .6), taper(1.15, .6), m, k=.5, n=20)
            tie(c, .36, q, 1.75, 'reed', 2.6, pitch=1.2)
        wrap(-7, 7, 1.5, 'reed', 1.4, .28, 'cord'); string(-57.5, 57.5, 15.4)
        for q in (-1, 1): loft('bead', [[((15.4 + 1.5 * f * math.cos(a)) / 100, q * (.5 + 1.2 * h) / 100, (58.6 + 1.5 * f * math.sin(a)) / 100) for a in [j * TAU / 10 for j in range(10)]] for f, h in ((1, -.4), (.95, .4), (.6, .9), (.1, 1.1))], 'riverglass', 60)
    def stormwood(s):
        m = 'stave_stormwood'; c = spl([(0, 0), (-.6, 11), (-6.0, 27), (-1.6, 43), (9.4, 53), (15.6, 60)]); tn = lambda t, w: .20 * math.sin(3 * w + t * 34) + .06 * math.sin(5 * w + t * 50)
        for q in (1, -1):
            limb('limb', c, lambda t: 1.65 - .5 * t, lambda t: 1.65 + .75 * math.sin(math.pi * t) - .5 * t, m, q, n=64, sides=20, tw=13, rib=.22, tone=tn)
            fin('split_outer', [(14.6, q * 59), (17.4, q * 61.6), (18.4, q * 64), (16.6, q * 67.4)], taper(1.0, .8), taper(1.0, .8), taper(1.1, .7), m, n=10); fin('split_inner', [(14.6, q * 59), (18.6, q * 61), (22, q * 60.6), (25.4, q * 57.8)], taper(.95, .8), taper(.95, .8), taper(1.0, .7), m, n=10); tie(c, .90, q, 1.35, 'wool', 1.8); tie(c, .34, q, 1.85, 'wool', 2.4)
        wrap(-7.2, 7.2, 1.5, 'wool', 2.0, .32, 'cord'); string(-58.6, 58.6, 14.4)
    def bogoak(s):
        m = 'stave_bogoak'; c = spl([(0, 0), (0, 14), (.4, 32), (6, 50), (15.4, 65)]); st = lambda t: 2.7 if .14 < t < .40 else 2.15 if t < .62 and t > .14 else 1.7 if t > .14 else 1.6
        for q in (1, -1):
            for a, b, r in ((0, .14, 1.55), (.13, .42, 2.7), (.41, .68, 2.15), (.67, 1.0, 1.65)): limb('step', c, lambda t: r, lambda t: r * 1.05, m, q, a, b, 10, 8, 3.4, sharp=30)
            for t, r in ((.42, 2.9), (.68, 2.35)): limb('rust_band', c, r, r * 1.05, 'bogrust', q, t - .028, t + .028, 4, 8, 3.4, sharp=30)
            limb('blunt_tip', c, 1.95, 2.0, m, q, .955, 1., 3, 8, 3.4, sharp=30)
            for i in range(3): stroke('cut_mark', [(-1.8, q * (15.5 + i * 1.7)), (0, q * (15.9 + i * 1.7)), (1.6, q * (15.6 + i * 1.7))], .0045, m + '.dark', .0286, 6)
        wrap(-7.4, 7.4, 1.6, 'peathide', 2.8, .26); string(-62.4, 62.4, 14.4)
    def ventpine(s):
        m = 'stave_ventpine'; c = poly([(0, 0), (-1.2, 10), (-5.0, 24), (-9.0, 38), (3.0, 51.6), (15, 65)]); ch = lambda t, w: -.55 * max(0, (t - .72) / .28)
        for q in (1, -1):
            limb('limb', c, lambda t: 1.75 - 1.05 * t, lambda t: 2.0 - .9 * t, m, q, n=26, sides=6, tone=ch, sharp=20); fin('char_point', [(14.2, q * 64), (16.4, q * 66.4), (18.8, q * 67.4)], taper(.85), taper(.85), taper(.9), 'charwood', n=6)
            limb('heartwood', c, .32, .55, 'seam', q, .16, .84, 26, 6, off=1.05)
        block('joint', [(-9.6, 1.6, 1.7), (-8.4, 2.1, 2.2), (-7.4, 1.8, 1.9)], 'ashsteel', .5); block('joint', [(7.4, 1.8, 1.9), (8.4, 2.1, 2.2), (9.6, 1.6, 1.7)], 'ashsteel', .5)
        wrap(-7.2, 7.2, 1.5, 'umberleather', 2.6, .26); string(-62.6, 62.6, 13.4)
    def glasswood(s):
        m = 'stave_glasswood'; c = spl([(0, 0), (0, 12), (-2.0, 30), (3.4, 48), (15.0, 65)]); limb('limb', c, lambda t: 1.6 - .5 * t, lambda t: 1.7 + .5 * math.sin(math.pi * t) - .6 * t, m, 1, n=34)
        fin('glass_tip', [(9.8, 57.4), (12.4, 60.4), (15.2, 64.4), (17.8, 68.6)], taper(1.5, .8), taper(1.5, .8), taper(1.5, .7), 'glassamber', ridge=True, n=7)
        limb('limb', c, lambda t: 1.6 - .3 * t, lambda t: 1.7 - .3 * t, m, -1, 0, .44, 16)
        plate('glass_limb', P('M -2.4,-20 L .6,-22 L 1.2,-31 L 3.6,-37.4 L 5.4,-45 L 10.4,-52.4 L 12.6,-59 L 18.4,-67.2 L 13.4,-65.6 L 8.4,-60.6 L 5.8,-53 L -.6,-47 L -1.0,-40.6 L -5.4,-35.6 L -3.8,-28'), 'glassamber', th=.0165, edge=.0022, bev=.020, r=0)
        for A_ in ([(-2.0, -27), (-2.6, -23), (-1.6, -18), (-.6, -13)], [(.4, -27), (1.4, -22), (.9, -18), (.7, -15)]): fin('fused_drip', A_, taper(1.0, .8), taper(1.0, .8), taper(1.95, .18), 'glassamber', n=9)
        stroke('bubble', [(-1.6, -37), (-.4, -39.6), (1.4, -42)], .009, 'glassamber.edge', .0172, 7); wrap(-7.2, 7.2, 1.5, 'charwire', 1.1, .26, 'cord'); string(-61.4, 61.4, 13.2)
    def firstwood(s):
        m = 'stave_firstwood'; c = lambda t: Vector((15.6 * t ** 2.1, 65 * math.sin(t * 1.34) / math.sin(1.34)))
        for q in (1, -1): limb('limb', c, lambda t: 1.75 * (1 - t ** 2.4) + .28, lambda t: 1.75 * (1 - t ** 2.4) + .28, m, q, n=40, sides=16)
        for q in (1, -1): limb('gold_line', c, .30, lambda t: 1.75 * (1 - t ** 2.4) + .36, 'dawnmetal.dark', q, .12, .90, 36, 8)
        for a, b, r in ((13.4, 60, .5), (15.0, 63.4, 1.2), (12.4, 57, -.2)): plate('leaf', P('M 0,0 C 1.6,1.4 2.0,4.2 .2,6.6 C -1.8,4.4 -1.4,1.4 0,0', b, 1, a), 'leaf', th=.0028, edge=.0008, bev=.006, r=0, sharp=60); lf = list(kit.CUR.objects)[-1]; lf.data.transform(Matrix.Translation((a / 100, 0, b / 100)) @ Matrix.Rotation(-r, 4, 'Y') @ Matrix.Translation((-a / 100, 0, -b / 100)))
        string(-62.4, 62.4, 14.4)

# -------------------------------------------------------------- staves
class Staff:
    """Foot at -95 cm, grip zone -14 to 14 straight, focus between 41 and 75 cm."""
    def shaft(s, w, P, r, foot=-95, end=None, **k):
        """One unbroken shaft from the foot to the focus. The hand zone is straight and slim; end(t) can taper the top."""
        c = spl([(P[2], foot), (P[1], -74), (P[0], -52), (0, -32), (0, -16), (0, 0), (0, 16), *P[3:]])
        def f(t):
            z = c(t).y; d = max(0, min(1, (abs(z) - 9) / 9)); return (1.45 + (r(z) if callable(r) else r) * d - 1.45 * d) * (end(t) if end else 1)
        s.R = f; limb('shaft', c, f, f, 'stave_' + w, n=k.pop('n', 84), **k); return c
    def timber(s):
        s.shaft('timber', (0, .2, .1, (.3, 34), (0, 52), (0, 63)), 2.0); m = 'stave_timber'
        loft('knob', [ring(a / 100, a * .96 / 100, z / 100, 0, 9) for z, a in ((58, 2.0), (60, 2.9), (63, 4.2), (67.5, 4.8), (71.5, 4.0), (74, 2.4), (75, .6))], m, 24); wrap(53, 57.6, 2.0, 'twine', 1.1, .3, 'cord'); block('foot', [(-95, 1.8, 1.8), (-94, 2.3, 2.3), (-89, 2.3, 2.3), (-88, 2.0, 2.0)], m, .4)
    def goatwillow(s):
        m = 'stave_goatwillow'; KZ = (-74, -50, 23, 38, 52)
        Y = lambda t: s.c(t).y; s.c = spl([(0, -95), (-.9, -74), (.9, -52), (0, -32), (0, -16), (0, 0), (0, 16), (1.0, 30), (-1.0, 46), (.6, 60)])
        s.shaft('goatwillow', (.9, -.9, 0, (1.0, 30), (-1.0, 46), (.6, 60)), lambda z: 1.7 + .65 * sum(bump(z, k, 1.9) for k in KZ), n=150, tone=lambda t, w: -.4 * sum(bump(Y(t), k, 1.1) for k in KZ) * abs(math.sin(w + .4)))
        limb('burl', spl([(.6, 57), (-.4, 63), (-1.6, 69), (.6, 75)]), lambda t: 1.9 + 2.5 * math.sin(math.pi * min(1, t * .95 + .05)) ** 1.4, lambda t: 1.9 + 2.0 * math.sin(math.pi * min(1, t * .95 + .05)) ** 1.4, 'bark', n=16, sides=9, sharp=30); fin('stub', [(1.8, 62), (5.4, 64.6), (7.6, 69)], taper(1.4, .5), taper(1.4, .5), taper(1.4, .5), 'bark', n=7); limb('bark_foot', spl([(-.3, -82), (-.1, -89), (0, -95)]), 1.95, 1.9, 'bark', n=6); wrap(-7, 7, 1.62, 'goathide', 2.4, .24)
    def riverash(s):
        s.shaft('riverash', (0, 0, 0, (0, 34), (0, 52), (0, 64)), 1.95); m = 'stave_riverash'
        for z in (42, 44.4): block('scribed_ring', [(z - .4, 2.02, 2.02), (z + .4, 2.02, 2.02)], m + '.dark', .5)
        loft('collar', [ring(a / 100, a / 100, z / 100, 0, 16) for z, a in ((57, 2.0), (58, 2.7), (60.6, 2.7), (62, 2.1))], m, 40); loft('horn_cap', [ring(a / 100, a / 100, z / 100, x / 100, 16) for z, a, x in ((61.6, 2.3, 0), (65, 3.2, -.2), (68.6, 3.0, -.7), (71.6, 2.1, -1.8), (73.6, 1.2, -3.2), (75, .3, -5.0))], 'horn', 60); loft('foot', [ring(a / 100, a / 100, z / 100) for z, a in ((-95.4, 2.0), (-93, 2.35), (-88, 2.2), (-87, 1.9))], 'horn', 50); wrap(-7.4, 7.4, 1.62, 'navyleather', 2.4, .22)
    def stillwillow(s):
        wv = lambda t, w: .13 * math.sin(w * 2 + 9 * math.sin(t * 7)); s.shaft('stillwillow', (.6, -1.2, .4, (1.6, 28), (-1.6, 42), (1.8, 55), (2.6, 66), (-3.4, 74), (-11.0, 71), (-12.0, 63), (-7.4, 59.4), (-4.4, 61.4)), 1.9, end=lambda t: 1 - .86 * max(0, (t - .70) / .30) ** 1.3, n=130, tone=wv); m = 'stave_stillwillow'
        loft('drop', [ring(a / 100, a / 100, z / 100, -4.3 / 100, 16) for z, a in ((61.4, .5), (62.2, 2.2), (64, 3.1), (66, 2.8), (68, 1.6), (70, .3))], 'riverglass', 70); s_ = Stillsilver(); tie(spl([(0, 47), (.2, 49), (1.0, 52), (1.8, 55)]), .5, 1, 1.95, 'reed', 2.8, pitch=1.3); wrap(-7, 7, 1.62, 'reed', 1.4, .28, 'cord')
    def stormwood(s):
        tn = lambda t, w: .20 * math.sin(3 * w + t * 26) + .06 * math.sin(5 * w + t * 40); s.shaft('stormwood', (-.8, .8, -.4, (.8, 28), (-.8, 41), (0, 51)), 2.1, tw=11, rib=.2, tone=tn, sides=20); m = 'stave_stormwood'
        fin('fork_front', [(0, 49), (-6.4, 55), (-9, 66), (-3.4, 77)], taper(2.0, .75), taper(2.0, .75), taper(2.0, .7), m, n=16); fin('fork_rear', [(0, 49), (7, 54), (12, 62), (11.6, 72)], taper(1.9, .75), taper(1.9, .75), taper(1.9, .7), m, n=16); wrap(45.6, 50.4, 2.05, 'wool', 1.8, .34, 'cord')
        loft('disc', [[((1.2 + r * math.cos(a)) / 100, y / 100, (62.6 + r * math.sin(a)) / 100) for r, y in ((4.6, 0), (4.2, .55), (2.2, .75), (1.7, 0), (2.2, -.75), (4.2, -.55))] for a in [j * TAU / 24 for j in range(24)]], 'horn', 60, closed=True)
        cord((-6.6, 0, 65.5), (-2.8, 0, 63.6), 'wool', .3); cord((5.4, 0, 64.0), (10.8, 0, 66), 'wool', .3); wrap(-7.2, 7.2, 1.62, 'wool', 2.0, .32, 'cord')
    def bogoak(s):
        s.shaft('bogoak', (0, 0, 0, (0, 34), (0, 48), (0, 56)), 2.35, sides=8, sq=3.); m = 'stave_bogoak'
        for a, b, r in ((46, 53, 3.0), (52, 60, 4.1), (59, 72, 5.4), (71, 75, 4.2)): block('step', [(a, r - .6, (r - .6) * .8), (a + .8, r, r * .8), (b - .8, r, r * .8), (b, r - .6, (r - .6) * .8)], m, .3)
        for z, r in ((55.6, 4.3), (47.8, 3.2)): block('rust_band', [(z - .9, r, r * .82), (z + .9, r, r * .82)], 'bogrust', .3)
        Mirewrought.stone(s, 0, 65.4, 3.0, 3.4, 4.5); decal('token_mark', ell(0, 65.4, .5, 1.7, 8), 'mudstone.dark', .0560)
        for i in range(3): stroke('cut_mark', [(-1.4, 38 + i * 1.8), (0, 38.4 + i * 1.8), (1.4, 38 + i * 1.8)], .0045, m + '.dark', .0238, 6)
        block('foot', [(-95, 2.4, 2.2), (-94, 3.0, 2.8), (-88, 3.0, 2.8), (-87, 2.4, 2.2)], m, .3); wrap(-7.4, 7.4, 1.65, 'peathide', 2.8, .24)
    def ventpine(s):
        s.shaft('ventpine', (0, 0, 0, (0, 34), (-.6, 46), (-2.4, 57)), 2.0, foot=-88, sides=6, sharp=20); m = 'stave_ventpine'
        Ashsteel().hexa('collar', [(53, 2.3, 2.2), (54.4, 3.5, 3.3), (60, 4.2, 3.9), (62, 3.4, 3.2)], x=-2.2, tilt=.14)
        for q, h in ((-1, 73.5), (1, 69)): fin('claw', [(-2.6 + q * 2.8, 59), (-3 + q * 6.0, 63), (-4.4 + q * 5.2, h - 3), (-5.0 + q * 1.8, h)], taper(1.3, .7), taper(1.3, .7), taper(1.5, .7), 'charwood', n=9)
        loft('ember_shard', [ring(a / 100, a * .8 / 100, z / 100, x / 100, 6) for z, a, x in ((60, 1.4, -2.6), (63.4, 2.9, -3.2), (68, 2.4, -4.2), (75, .2, -6.0))], 'seam', 20); limb('char_foot', spl([(0, -82), (0, -89), (0, -96)]), lambda t: 2.25 - .9 * t ** 3, lambda t: 2.25 - .9 * t ** 3, 'charwood', n=9, sides=6, sharp=20); wrap(-7.2, 7.2, 1.62, 'umberleather', 2.6, .24)
    def glasswood(s):
        s.shaft('glasswood', (.6, -.8, .3, (-.8, 32), (.9, 46), (-.4, 58)), 1.95); m = 'stave_glasswood'
        plate('glass_top', P('M -3,48 L 2.4,46 L 4.6,54 L 9.4,59.4 L 6.8,63 L 9.8,70.6 L 3.8,66.4 L 1.4,75 L -2.4,66 L -5.8,62.4 L -3.6,56'), 'glassamber', th=.024, edge=.003, bev=.026, r=0); plate('shard', P('M -1.6,55 L 3.4,57 L 5.2,63 L 1.6,69 L -1.8,62'), 'emberglass', th=.034, edge=.012, bev=.020, r=0)
        fin('drip', [(-1.6, 50), (-3.0, 45), (-2.2, 39), (-1.4, 35)], taper(1.4, .7), taper(1.4, .7), taper(1.9, .6), 'glassamber', n=9); wrap(-7.2, 7.2, 1.62, 'charwire', 1.1, .24, 'cord'); block('foot', [(-95.6, 1.6, 1.6), (-93, 2.4, 2.4), (-89, 2.4, 2.4)], 'hollowglass', .3)
    def firstwood(s):
        c = s.shaft('firstwood', (0, 0, 0, (0, 34), (.8, 50), (.6, 62), (-3.6, 71.4), (-10.6, 73), (-15.6, 67), (-15.0, 60)), 1.85, end=lambda t: (.35 + .65 * min(1, t * 6)) * (1 - .92 * max(0, (t - .62) / .38) ** 1.2), n=130, sides=16)
        limb('gold_line', c, .30, lambda t: s.R(t) + .07, 'dawnmetal.dark', 1, .60, .95, 50, 8)
        for a, b, r in ((-1.2, 70.2, 1.1), (-3.8, 72.4, .45)): plate('leaf', P('M 0,0 C 1.6,1.4 2.0,4.2 .2,6.6 C -1.8,4.4 -1.4,1.4 0,0', b, 1, a), 'leaf', th=.0028, edge=.0008, bev=.006, r=0, sharp=60); lf = list(kit.CUR.objects)[-1]; lf.data.transform(Matrix.Translation((a / 100, 0, b / 100)) @ Matrix.Rotation(r, 4, 'Y') @ Matrix.Translation((-a / 100, 0, -b / 100)))

# ------------------------------------------------------------- shields
def pan(name, outline, m, f, th=.012, y0=0., step=.03, bev=.004, sharp=34, tone=None):
    """Curved plate from an outline (cm): f(x, z) in metres is how far the face stands forward. y0 lifts a layer off the one below."""
    P_ = path(outline) if isinstance(outline, str) else [Vector(p) for p in outline]
    if area(P_) < 0: P_ = P_[::-1]
    bm = bmesh.new(); bm.faces.new([bm.verts.new((p.x, 0, p.y)) for p in P_])
    for ax in (0, 2):
        lo, hi = min(v.co[ax] for v in bm.verts), max(v.co[ax] for v in bm.verts); g = math.ceil(lo / step) * step
        while g < hi:
            if g - lo > .004 and hi - g > .004: co = Vector(); co[ax] = g; no = Vector(); no[ax] = 1; bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-5, plane_co=co, plane_no=no)
            g += step
    bm.normal_update()
    if sum(q.normal.y * q.calc_area() for q in bm.faces) > 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    bnd = [(e.verts[0], e.verts[1]) for e in bm.edges if e.is_boundary]; F0 = bm.faces[:]; bk = {v: bm.verts.new((v.co.x, th - y0 - f(v.co.x, v.co.z), v.co.z)) for v in bm.verts[:]}
    for fc in F0: bm.faces.new([bk[v] for v in fc.verts][::-1])
    for v in bk: v.co.y = -y0 - f(v.co.x, v.co.z)
    for a, b in bnd: bm.faces.new((a, b, bk[b], bk[a]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); S = set(bk); E = [e for e in bm.edges if e.verts[0] in S and e.verts[1] in S and any(q not in F0 for q in e.link_faces)]
    if bev: bmesh.ops.bevel(bm, geom=E, offset=bev, segments=1, affect='EDGES', clamp_overlap=True)
    return finish(bm, name, m, sharp, tone)
def scale_out(o, k, c=(0, 0)): P_ = path(o) if isinstance(o, str) else o; return [Vector((c[0] + (p[0] - c[0]) * k, c[1] + (p[1] - c[1]) * k)) for p in P_]
def grown(o, d): P_ = path(o) if isinstance(o, str) else [Vector(p) for p in o]; P_ = P_ if area(P_) > 0 else P_[::-1]; return inset(P_, d)
def ribbon(P, w, n=16):
    """Outline of a tapered band along a curve (cm)."""
    A, B = [], []
    for i in range(n):
        t = i / (n - 1); c = bez(P, t); d = (bez(P, min(1, t + .01)) - bez(P, max(0, t - .01))).normalized(); q = Vector((-d.y, d.x)) * w / 2 * max(.12, math.sin(math.pi * t) ** .6); A.append((c + q) / 100); B.append((c - q) / 100)
    return A + B[::-1]
def nail(x, z, f, y0, m, r=1.1): loft('rivet', [[((x + r * u * math.cos(a)) / 100, -f(x / 100, z / 100) - y0 - h / 100, (z + r * u * math.sin(a)) / 100) for a in [k * TAU / 8 for k in range(8)]] for u, h in ((1.05, -.4), (1, .2), (.62, .55), (.15, .68))], m, 50)
class Shield:
    def __init__(s, m): s.m = m; s.hide = METALS[m][5]
    def back(s):
        """Move the shield clear of the hand and add the grip bar and forearm strap."""
        ys = [v.co.y for o in kit.CUR.objects for v in o.data.vertices if abs(v.co.z) < .09 and -.09 < v.co.x < .30]; d = -.096 - max(ys)
        for o in kit.CUR.objects: o.data.transform(Matrix.Translation((0, d, 0)))
        sx = 13.4 if s.m in ('cinderbrand', 'skirl') else 17.4   # narrow shields bring the strap in
        h = {'reed': 'reed', 'wool': 'wool', 'charwire': 'umberleather', 'ivory': 'ivory'}.get(s.hide, s.hide)
        loft('hand_grip', [[(1.45 * math.cos(a) / 100, (y + 1.45 * math.sin(a)) / 100, z / 100) for a in [k * TAU / 10 for k in range(10)]] for z, y in ((-8.6, -9.8), (-7.2, -3.2), (-5.6, -.4), (0, 0), (5.6, -.4), (7.2, -3.2), (8.6, -9.8))], h, 60)
        loft('forearm_strap', [[(x / 100, -.040 + (r * math.cos(a)) / 100 * 1.02, r * math.sin(a) / 100) for x, r in ((sx, 5.8), (sx + 4.4, 5.8), (sx + 4.4, 6.5), (sx, 6.5))] for a in [(-1.75 + 3.5 * k / 15) for k in range(16)]], h, 40)
    def copper(s):
        f = lambda x, z: .075 * (1 - (x * x + z * z) / .09); O = ell(0, 0, 30, 30, 40); pan('bowl', O, 'copper', f, .010, tone=lambda c: -.05 * math.sin(c.x * 60) * math.sin(c.z * 52)); R = lambda a: 1 + .012 * math.sin(a * 5)
        loft('rolled_rim', [[((29.6 * R(a) + 1.7 * math.cos(b)) * math.cos(a) / 100, 1.7 * math.sin(b) / 100 + .004, (29.6 * R(a) + 1.7 * math.cos(b)) * math.sin(a) / 100) for b in [k * TAU / 8 for k in range(8)]] for a in [k * TAU / 40 for k in range(40)]], 'copper', 60, closed=True)
        pan('boss', ell(0, 0, 8, 8, 24), 'copper', lambda x, z: f(x, z) + .045 * max(0, 1 - (x * x + z * z) / .0064), .008, 0, .014, .002, 60)
        for x, z in ((15, 0), (-15, 0), (0, 15), (0, -15)):
            y = lambda x, z: -100 * f(x / 100, z / 100) - .5
            for q in (-1, 1): cord((x - 2, y(x - 2, z - 2 * q), z - 2 * q), (x + 2, y(x + 2, z + 2 * q), z + 2 * q), 'rawhide', .5)
        pan('verdigris', 'M -22,-13 C -17,-13 -13,-17 -13,-22 C -17,-23 -23,-18 -22,-13', 'verdigris', f, .002, .0012, bev=0)
    def steel(s):
        O = 'M -26,38 C -12,41 -6,42.5 0,45 C 6,42.5 12,41 26,38 L 27,6 C 25,-20 14,-36 0,-46 C -14,-36 -25,-20 -27,6'; f = lambda x, z: .070 - .26 * abs(x) - .05 * z * z
        pan('body', O, 'steel', f, .012, bev=.008); pan('field', grown(O, .030), 'steel', f, .006, .007, bev=.004); pan('chevron', 'M -20,10 L 0,-6 L 20,10 L 20,17 L 0,1 L -20,17', 'enamel', f, .002, .0082, bev=0)
        fin('ridge', [(0, 41.5), (0, 0), (0, -41.5)], .010, .010, .009, 'steel', n=8); list(kit.CUR.objects)[-1].data.transform(Matrix.Translation((0, -.076, 0))); [nail(x, z, f, .010, 'brass', .9) for x, z in ((-22, 33), (22, 33), (-22.5, 4), (22.5, 4), (-12, -28), (12, -28))]
    def cinderbrand(s):
        O = 'M -20,34 C -9,40 9,40 20,34 C 17,20 18,8 20,-4 C 21,-20 9,-38 0,-50 C -9,-38 -21,-20 -20,-4 C -18,8 -17,20 -20,34'; f = lambda x, z: .050 - .9 * x * x - .06 * z * z; pan('body', O, 'cinderbrand', f, .014, bev=.007); pan('field', scale_out(O, .74), 'cinderbrand', f, .008, .009, bev=.005)
        for q in (-1, 1):
            for C, w in (([(q * 17, 32), (q * 29, 39), (q * 24, 53), (q * 8, 49)], 4.4), ([(q * 18, -8), (q * 31, -6), (q * 30, -24), (q * 18, -29)], 3.8)): fin('hook', C, taper(w, .8), taper(w, .8), taper(1.8, .6), 'cinderbrand', n=14); list(kit.CUR.objects)[-1].data.transform(Matrix.Translation((0, -.016, 0)))
        sq = lambda r: [(a * r / 100, b * r / 100 + .03) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; pan('brand_frame', sq(8.4), 'cinderbrand', f, .010, .017, bev=.005); pan('brand_dark', sq(6.4), 'cinderbrand.dark', f, .002, .0185, bev=0); pan('brand', sq(4.4), 'brand', f, .003, .0205, bev=.001)
    def stillsilver(s):
        O = 'M 4,45 C 26,38 33,14 25,-8 C 19,-26 5,-34 -7,-46 C -10,-30 -25,-20 -27,2 C -28,24 -14,42 4,45'; f = lambda x, z: .075 - .75 * x * x - .22 * z * z; pan('body', O, 'stillsilver', f, .012, bev=.009, sharp=60); pan('swell', scale_out(O, .72, (.01, .02)), 'stillsilver', lambda x, z: f(x, z) + .012, .014, 0, bev=.010, sharp=70)
        pan('ripple', ribbon([(-17, 24), (4, 34), (2, 2), (18, 2), (12, -18)], 2.6), 'stillsilver.dark', lambda x, z: f(x, z) + .012, .002, .0012, .02, 0); pan('bead', ell(4, 14, 3.4, 3.4, 18), 'riverglass', lambda x, z: f(x, z) + .012 + .018 * max(0, 1 - ((x - .04) ** 2 + (z - .14) ** 2) / .00116), .006, 0, .01, .001, 70)
    def skirl(s):
        O = 'M -13,-46 C -24,-20 -24,10 -10,30 C 0,42 14,49 29,50 C 20,40 19,28 21,12 C 23,-10 12,-30 -4,-50 L -7,-39'; f = lambda x, z: .050 - .45 * x * x - .10 * z * z; o = pan('sail', O, 'skirl', f, .013, bev=.009); 
        for q in ('M -11,17 L 11,24 L 11,19.4 L -13,11', 'M -14,1 L 13,8 L 12.6,3.4 L -14,-5.4'): cut(o, q, .004, depth=.4)
        pan('rib', ribbon([(-7, -40), (-3, -10), (0, 14), (20, 44)], 5.6), 'skirl', f, .010, .010, .02, .004)
        for y, a in ((-14, 0), (-20, 1.5), (-26, 3)): pan('flute', ribbon([(-15 + a, y), (-6, y + 3), (10 - a * 2, y + 7)], 1.3), 'skirl.dark', f, .002, .0012, .02, 0)
        for z in (12.6, -3.2): cross_lace(3, z, 2.4, 2.0, 6.4, 'wool', .42)
        for ob in list(kit.CUR.objects):
            if ob.name.startswith('lacing') and max(v.co.y for v in ob.data.vertices) > 0: bpy.data.objects.remove(ob)
    def mirewrought(s):
        f = lambda x, z: .034 - .22 * x * x; outs = ('M -22,38 L 22,38 L 29,4 L 32,-38 L -32,-38 L -29,4', 'M -16,31 L 16,31 L 20,4 L 24.6,-31 L -24.6,-31 L -20,4', 'M -10.5,22 L 10.5,22 L 12.5,2 L 16.4,-22 L -16.4,-22 L -12.5,2')
        for i, o in enumerate(outs): pan('terrace', o, 'mirewrought', f, .016, .013 * i, bev=.007)
        pan('stone', ell(0, -1, 8.2, 9.2, 11), 'mudstone', lambda x, z: f(x, z) + .024 * max(0, 1 - (x * x + (z + .01) ** 2) / .0078) ** .6, .012, .028, .02, .004, 50)
        for z in (26.4, -26.6): pan('rust', [(a / 100, (z + b) / 100) for a, b in ((-21, -.9), (21, -.9), (21, .9), (-21, .9))], 'bogrust', f, .002, .0142, .03, 0)
        for i in range(4): pan('cut_mark', ribbon([(-8 + i * 2, 13), (-8.6 + i * 2, 16), (-8 + i * 2, 19)], .8, 6), 'mirewrought.dark', f, .002, .0272, .05, 0)
    def ashsteel(s):
        for q, (o, y, l) in enumerate((('M -15,43 L 3,48 L 5,-2 L 2,-44 L -9,-40 L -17,-24', .016, .0), ('M 4.6,40 L 18,34 L 25,16 L 25,-14 L 15,-31 L 3.8,-36 L 6.6,-2', .006, -.25), ('M -15.4,36 L -25,24 L -27,-6 L -17.4,-22', .004, .28))): pan('column', o, 'ashsteel', lambda x, z, l=l: .042 - .30 * x * x + .10 * z + l * 0, .018, y, .2, .010, 20)
        f = lambda x, z: .042 - .30 * x * x + .10 * z; pan('backing', 'M -13,38 L 14,33 L 20,14 L 20,-12 L 12,-28 L -6,-38 L -20,-14 L -20,20', 'ashsteel.dark', f, .012, -.012, .2, 0)
        pan('charcoal', ribbon([(3.6, 42), (7, 4), (2.8, -38)], 3.0), 'ashsteel.dark', f, .003, .013, .05, 0); pan('seam', ribbon([(3.8, 39), (7, 4), (3.0, -35)], 1.3), 'seam', f, .003, .0150, .05, 0)
    def hollowglass(s):
        f = lambda x, z: .046 - .42 * x * x - .08 * z * z; O = 'M -20,37 L -6,43 L 2,36 L 21,40 L 27,18 L 22,8 L 25,-12 L 10,-36 L 1,-45 L -10,-31 L -24,-20 L -21,-4 L -27,12'; pan('frame', O, 'hollowglass', f, .016, bev=.006)
        G_ = [(-15, 29), (-3, 34), (15, 30), (19, 10), (15, -12), (3, -33), (-9, -22), (-17, -8), (-19, 13)]; c = (0, 4); pan('pane_edge', [(x / 100, z / 100) for x, z in G_], 'glass', f, .010, .008, .2, .004, 18)
        # one large pane in broad facets
        bm = bmesh.new(); V_ = [bm.verts.new((x * .94 / 100, -f(x / 100, z / 100) - .009, z * .94 / 100)) for x, z in G_]; I_ = [bm.verts.new((x / 100, -.080, z / 100)) for x, z in ((-7, 14), (8, 16), (5, -10), (-6, -4))]; m_ = {0: 0, 1: 0, 2: 1, 3: 1, 4: 2, 5: 2, 6: 3, 7: 3, 8: 0}
        for i in range(9):
            j = (i + 1) % 9; a, b = m_[i], m_[j]; bm.faces.new((V_[i], V_[j], I_[a])); 
            if a != b: bm.faces.new((V_[j], I_[b], I_[a]))
        bm.faces.new(I_); finish(bm, 'pane', 'glass', 8)
        for a, b in (((-12, 26), (-15, 6)), ((9, 26), (14, 8))): pan('glint', ribbon([a, ((a[0] + b[0]) / 2 - 1, (a[1] + b[1]) / 2), b], 1.4, 8), 'glassedge.edge', lambda x, z: .066, .002, .004, .2, 0)
        for x, z, r in ((-22, 8, 0), (20, -10, 0), (-3, 38, 0)): pan('sag', [(p[0] / 100, p[1] / 100) for p in ((x - 4, z + 4), (x + 4, z + 3), (x + 5, z - 3), (x, z - 6), (x - 4, z - 2))], 'hollowglass', f, .010, .016, .2, .006)
    def deepwrought(s):
        f = lambda x, z: .036; g = .5
        for o in ('M -29,37 L -.4,37 L -.4,14 L -8,14 L -8,3 L -29,3', 'M .4,37 L 29,37 L 29,-3 L 14,-3 L 14,8 L 8,8 L 8,14 L .4,14', 'M 29,-3.8 L 29,-37 L .4,-37 L .4,-14 L 8.4,-14 L 8.4,7.2 L 13.2,7.2 L 13.2,-3.8', 'M -.4,-37 L -29,-37 L -29,2.2 L -8,2.2 L -8,-8 L -.4,-8'): pan('block', o, 'deepwrought', f, .034, 0, .5, .006, 24)
        pan('core', 'M -8,14 L 8,14 L 8,-8 L -8,-8', 'deepwrought', f, .034, .010, .5, .006, 24); pan('core_low', 'M -.2,-8 L 8,-8 L 8,-14 L -.2,-14', 'deepwrought.dark', f, .03, -.004, .5, 0); pan('key', 'M -4,7 L 4,7 L 4,-1 L -4,-1', 'brass', f, .003, .0112, .5, .001); pan('key_light', 'M -1.7,4.7 L 1.7,4.7 L 1.7,1.3 L -1.7,1.3', 'ember', f, .003, .0125, .5, .001)
        pan('backing', 'M -27,35 L 27,35 L 27,-35 L -27,-35', 'deepwrought.dark', lambda x, z: .010, .010, 0, .5, 0)
        for x, z in ((-24, 32), (24, 32), (-24, -32), (24, -32)): pan('corner', [(p[0] / 100, p[1] / 100) for p in ((x - 3, z - 3), (x + 3, z - 3), (x + 3, z + 3), (x - 3, z + 3))], 'deepwrought', f, .004, .004, .5, .002)
    def dawnmetal(s):
        f = lambda x, z: .085 - .70 * x * x - .24 * z * z; pan('oval', ell(0, 0, 26, 45, 48), 'dawnmetal', f, .010, bev=.008, sharp=70); pan('line', ribbon([(10, 38), (-14, 20), (-14, -20), (10, -38)], 1.5, 30), 'innerlight', f, .002, .0012, .02, 0)

# ----------------------------------------------------------- crossbows
class Crossbow:
    """Stock x -62 to 10 cm at z 6, prod at the front, upright grip at the origin, second hand 27 cm forward."""
    S = 'M -62,8.0 L -8,8.0 L -3,8.9 L 9.6,8.6 L 9.6,2.8 L 4,3.6 L -5,3.4 L -18,3.0 L -36,3.4 L -44,4.6 L -62,4.8'
    def __init__(s, m): s.m = m; s.fam = ALL[m](); s.wood = {'copper': 'stave_timber', 'iron': 'stave_timber', 'steel': 'stave_riverash', 'cinderbrand': 'charwood', 'stillsilver': 'stave_stillwillow', 'skirl': 'stave_stormwood', 'mirewrought': 'stave_bogoak', 'ashsteel': 'stave_ventpine', 'hollowglass': 'hollowglass', 'deepwrought': 'deepwrought', 'dawnmetal': 'dawnmetal'}[m]
    def base(s, stock=None, th=.021, bev=.007, r=.004):
        wd = s.wood in WOODS; o = plate('stock', stock or s.S, s.wood + ('.g' if wd else ''), th=th, edge=th * .72, bev=bev, r=r)
        if wd: grain(o, lambda c_: (c_.y, c_.z, c_.x))
        loft('hand_grip', [ring(1.55 / 100 * k, 1.5 / 100 * k, z / 100, x / 100, 12) for z, k, x in ((-8.4, 1.0, .5), (-7.6, 1.18, .4), (-5, 1., .1), (0, 1., 0), (4.6, 1.15, -.2))], s.wood, 50); wrap(-6.6, 3.0, 1.5, s.fam.grip, 1.5 if s.fam.style == 'cord' else 2.2, .22, s.fam.style)
        fin('trigger', [(-5.4, 3.6), (-5.0, .8), (-6.6, -1.4)], .005, .005, .004, 'iron.dark' if s.m in ('copper', 'iron') else s.m, n=6); slab_x('nut', [(-15.4, 1.0, 1.3), (-14.8, 1.5, 1.5), (-11.6, 1.5, 1.5), (-11, 1.0, 1.3)], 'horn' if s.m not in ('deepwrought', 'hollowglass', 'dawnmetal') else s.m, 8.4, .4); return o
    def lay(s, build, z=6.2):
        """Build a limb in the XZ plane, then lay it across the stock."""
        a = set(kit.CUR.objects); build(); T_ = Matrix.Translation((0, 0, z / 100)) @ Matrix.Rotation(-math.pi / 2, 4, 'X')
        for o in kit.CUR.objects:
            if o not in a: o.data.transform(T_)
    def prod(s, C, w, h, m=None, sides=(1, -1), ridge=False, k=.5, n=16, e=.7, tip=.30):
        f = lambda a: (lambda t: a / 100 * (tip + (1 - tip) * (1 - t) ** e)); s.lay(lambda: [fin('prod', [(x, q * z) for x, z in C], f(w), f(w), f(h), m or s.m, k=k, n=n, ridge=ridge) for q in sides])
    def line(s, x, y): loft('string', [[((x + .2 * math.cos(a)) / 100, q * y / 100, (7.6 + .2 * math.sin(a)) / 100) for a in [k * TAU / 6 for k in range(6)]] for q in (-1, 1)], 'string')
    def cap(s, st, x0=5.6): slab_x('stock_cap', [(x0 + a, h, w, dz) for a, h, w, dz in st], s.m, 5.8, .3)
    def copper(s):
        s.base('M -62,8.0 L -8,8.0 C -2,9.6 5,11.4 8.6,9.4 C 11.4,6.6 10.6,1.4 7,.4 C 3.4,-.2 1.6,2.6 -1,3.4 L -5,3.4 L -18,3.0 L -36,3.4 L -44,4.6 L -62,4.8', bev=.010); s.prod([(-60, 0), (-61, 14), (-55, 28), (-46, 33)], 1.6, 2.0, tip=.6); s.line(-46.5, 32)
        for x in (-61.6, -57.4): s.lash(x)
        for y in (0,): decal('butt_patch', ell(6, 5.9, 2.6, 2.2, 12), 'copper', .0212, .0012)
    def lash(s, x):
        for q in (-1, 1): cord((x, q * 2.7, 3.4), (x + 2.6, q * 2.7, 9.0), 'rawhide', .5); cord((x + 2.6, q * 2.7, 3.4), (x, q * 2.7, 9.0), 'rawhide', .5)
        cord((x, -2.7, 9.0), (x + 2.6, 2.7, 9.0), 'rawhide', .5); cord((x + 2.6, -2.7, 9.0), (x, 2.7, 9.0), 'rawhide', .5); cord((x + 1.3, -2.7, 3.4), (x + 1.3, 2.7, 3.4), 'rawhide', .5)
    def iron(s):
        s.base('M -62,8.0 L -8,8.0 L -3,10.4 L 9.6,10.4 L 9.6,.6 L 3.4,.6 L 2,3.2 L -5,3.4 L -18,3.0 L -36,3.4 L -44,4.6 L -62,4.8', bev=.005, r=.002); f = lambda q: [(-60, 0), (-60, q * 14), (-56, q * 24), (-47, q * 32)]
        s.lay(lambda: [limb('prod', poly([(-60, 0), (-60, 13), (-56, 23), (-47, 32)]), lambda t: 1.3 - .4 * t, lambda t: 2.1 - .6 * t, 'iron', q, n=13, sides=8, sq=5, sharp=30) for q in (1, -1)]); s.line(-46.6, 31.4)
        plate('bracket', 'M -64,9.4 L -50,9.4 L -50,3.2 L -64,3.2', 'iron', th=.030, edge=.026, bev=.004, r=.002); [rivet(x, z, 3.0, 'iron.edge', .8) for x in (-61.6, -52.4) for z in (4.8, 7.8)]; s.cap([(-1.2, 5.0, 2.6, -.3), (-.8, 5.6, 3.1, -.3), (3.6, 5.6, 3.1, -.3), (4.2, 5.0, 2.6, -.3)]); rivet(7.4, 5.8, 3.0, 'iron.edge', .9)
    def steel(s):
        s.base('M -62,8.0 L -8,8.0 L 2,7.6 L 9.6,10.6 L 7.6,5.6 L 9.6,1.0 L 2,3.8 L -5,3.4 L -18,3.0 L -36,3.4 L -44,4.6 L -62,4.8'); s.prod([(-60, 0), (-62, 13), (-57, 25), (-47, 33)], 1.3, 1.9, ridge=True, tip=.35); s.line(-47.2, 32); plate('side_plate', 'M -64,8.4 L -40,8.4 L -34,6.6 L -40,4.4 L -64,3.8', 'steel', th=.0250, edge=.0225, bev=.006, r=.002); decal('chevron', 'M -56,4.6 L -52.4,6.3 L -56,8 L -53.6,8 L -50,6.3 L -53.6,4.6', 'enamel', .0252); plate('cap_chevron', 'M 10.4,11.4 L 5.4,9.2 L 7,5.8 L 5.4,2.4 L 10.4,.2 L 8.6,5.8', 'steel', th=.026, edge=.022, bev=.005, r=.002); [rivet(x, 6.2, 2.45, 'brass', .55) for x in (-46, -39.6)]
    def cinderbrand(s):
        s.base('M -62,8.0 L -8,8.0 L -2,9.4 C 4,10 9.6,8.6 9.6,3.6 C 8,-1.6 5,-1 4.4,1.6 C 4,3.4 1,3.6 -1,3.4 L -5,3.4 L -18,3.0 L -36,3.4 L -44,4.6 L -62,4.8'); s.prod([(-60, 0), (-62, 16), (-57, 30), (-46, 29)], 1.9, 2.3, tip=.35); s.prod([(-52.6, 26.6), (-50, 35), (-39, 34.6), (-39.6, 27)], 1.3, 1.6, tip=.05); s.line(-46.4, 28.4)
        slab_x('shackle', [(-64.6, 3.8, 2.8), (-63.6, 4.9, 3.6), (-56.4, 4.9, 3.6), (-55.4, 3.8, 2.8)], 'cinderbrand', 6.2, .4); s.fam.brand(-59.9, 6.2, 2.2, .0365); fin('butt_hook', [(5.4, 7), (13, 8.4), (14, -1), (6.8, -4)], taper(2.6, .7), taper(2.4, .7), taper(2.4, .6), 'cinderbrand', n=10)
    def stillsilver(s):
        s.base('M -62,8.0 L -8,8.0 C -3,9.4 4,9.4 7,7 C 8,5 6,3 2,3.4 C -8,4 -14,2.4 -24,3.0 C -36,3.8 -44,5.4 -62,4.8', bev=.010); s.lay(lambda: [fin('prod', [(-45, -34), (-72, -20), (-52, 10), (-66, 22), (-47, 35)], lambda t: .017 * (.35 + .65 * math.sin(math.pi * t) ** .6), lambda t: .017 * (.35 + .65 * math.sin(math.pi * t) ** .6), lambda t: .021 * (.35 + .65 * math.sin(math.pi * t) ** .6), 'stillsilver', k=.4, n=36)]); s.line(-47, 33)
        slab_x('collar', [(-64, 2.2, 2.2), (-62.6, 3.3, 3.0), (-55, 3.3, 3.0), (-52, 2.2, 2.2)], 'stillsilver', 6.3, .5, 50); s.fam.bead(-58.6, 6.3, 1.5, 3.0); fin('curl', [(5, 6), (14, 9), (16, 1.4), (9, .6), (9.6, 4)], taper(2.4, .7), taper(2.2, .7), taper(2.0, .6), 'stillsilver', n=18)
    def skirl(s):
        o = s.base('M -62,8.0 L -8,8.0 L -2,9.2 L 9.6,13.4 L 7.0,5.4 L 3,4.2 L -5,3.2 L -18,2.6 L -40,2.2 L -62,4.8'); cut(o, 'M -52,6.4 L -36,6.2 L -36,4.2 L -50,5.2', .002)
        s.prod([(-60, 0), (-65, 15), (-56, 31), (-42, 38)], 1.25, 1.8, tip=.06, e=.9); s.line(-47, 34.4); slab_x('cheek', [(-65, 1.8, 1.6), (-62, 3.4, 2.9), (-55, 3.2, 2.8), (-49, 1.8, 2.2)], 'skirl', 6.2, .42); cross_lace(-58.4, 6.2, 1.4, 1.2, 3.0, 'wool', .34); fin('stock_fin', [(3, 8.0), (9, 10.4), (13.4, 18.4)], taper(2.6), taper(2.6), taper(2.3, .8), 'skirl', n=9)
    def mirewrought(s):
        s.base('M -62,8.4 L -8,8.4 L -8,9.8 L -1,9.8 L -1,11 L 9.6,11 L 9.6,-.8 L 3.4,-.8 L 3.4,2.4 L -18,2.6 L -34,2.6 L -34,3.6 L -62,3.8', th=.024, bev=.006); s.lay(lambda: [limb('prod', spl([(-60, 0), (-60, 12), (-56, 22), (-48, 29)]), a, b, 'mirewrought', q, t0, t1, 8, 8, 4, sharp=30) for q in (1, -1) for t0, t1, a, b in ((0, .45, 2.5, 3.1), (.44, .76, 2.0, 2.5), (.75, 1, 1.5, 1.9))]); s.line(-47.4, 28.4)
        slab_x('block', [(-65.6, 4.4, 3.2), (-64.6, 5.4, 4.0), (-54.6, 5.4, 4.0), (-53.6, 4.4, 3.2)], 'mirewrought', 6.0, .3); s.fam.stone(-59.6, 6, 2.9, 3.0, 4.1); s.cap([(-3, 5.0, 2.8, -.5), (-2.4, 5.4, 3.1, -.5), (.6, 5.4, 3.1, -.5), (.7, 6.6, 3.8, -.7), (3.8, 6.6, 3.8, -.7), (4.4, 5.8, 3.2, -.7)]); stroke('rust', [(-48, 3.8), (-47.8, 6), (-48, 8.2)], .012, 'bogrust', .0243, 6)
    def ashsteel(s):
        s.base('M -62,8.0 L -8,8.0 L -1,9.6 L 5.6,10.8 L 9.6,1.6 L 3,2.0 L -5,3.4 L -18,3.0 L -36,3.4 L -44,4.6 L -62,4.8'); s.lay(lambda: [limb('prod', poly([(-58, 0), (-64, 14), (-68, 23), (-48, 33)]), lambda t: 1.7 - .8 * t, lambda t: 2.3 - 1.1 * t, 'ashsteel', q, n=13, sides=6, sharp=20) for q in (1, -1)]); s.line(-48.4, 32.4)
        drum_x('collar', [(-64, 2.6, 2.4), (-62.6, 3.7, 3.3), (-54, 3.3, 3.0), (-52.6, 2.3, 2.2)], 'ashsteel', 6.2, 6, 20); drum_x('stock_cap', [(3.0, 3.8, 2.5), (4.2, 4.9, 3.2), (9.0, 5.5, 3.6), (10.0, 4.2, 2.7)], 'ashsteel', 5.9, 6, 20); stroke('charcoal', [(-49, 6.6), (-40, 6.0), (-30, 6.4)], .012, 'ashsteel.dark', .0213, 8); stroke('seam', [(-48, 6.6), (-40, 6.0), (-31, 6.4)], .006, 'seam', .0225, 8)
    def hollowglass(s):
        s.base('M -62,8.2 L -8,8.0 L -2,9.2 L 9.6,8.4 L 8,5.6 L 9.8,2.6 L 4,3.4 L -5,3.0 L -20,3.4 L -36,2.8 L -46,4.4 L -62,4.4'); s.prod([(-60, 0), (-62, 14), (-56, 26), (-47, 32)], 1.7, 2.1, sides=(-1,), tip=.4)
        s.lay(lambda: fin('glass_tip', [(-55.4, -26), (-51.6, -30), (-45.6, -34.4)], taper(1.7, .7), taper(1.7, .7), taper(1.9, .6), 'glass', ridge=True, n=6)); s.lay(lambda: plate('glass_limb', P('M -62.6,1 L -57.4,1 L -57.6,10 L -54,17 L -51.6,25 L -44.4,33.6 L -51,32 L -57,28 L -58.8,20 L -64.6,14'), 'glass', th=.020, edge=.003, bev=.018, r=0)); s.line(-47, 31); slab_x('sag', [(-65, 2.6, 2.2), (-63.6, 3.6, 3.1), (-58, 3.2, 3.3), (-52, 2.4, 2.4)], 'hollowglass', 6.2, .3)
    def deepwrought(s):
        s.base('M -62,8.6 L -44,8.6 L -44,8 L -8,8 L -8,10.8 L 9.6,10.8 L 9.6,.2 L 2.6,.2 L 2.6,3.4 L 2,3.4 L 4,3.4 L -20,3.4 L -20,2.6 L -36,2.6 L -36,3.8 L -62,3.8', th=.024, bev=.004, r=0); s.lay(lambda: [limb('prod', poly([(-60, 0), (-60, 19), (-51, 34)]), 2.3, 2.6, 'deepwrought', q, t0, t1, 3, 4, 40, sharp=20) for q in (1, -1) for t0, t1 in ((0, .5), (.5, 1))]); s.line(-47, 33)
        for q in (-1, 1):
            for x, y in ((-59.6, 19.4),): loft('step_block', [[(x / 100 + a * .036, q * (y / 100) + b * .036, .062 + c_ * .034) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for c_ in (-1, 1)], 'deepwrought', 20)
        slab_x('lock', [(-66, 4.8, 3.6), (-65.2, 5.6, 4.3), (-54.8, 5.6, 4.3), (-54, 4.8, 3.6)], 'deepwrought', 6.2, .14); s.fam.key(-60, 6.2, 2.1, 4.35); s.cap([(-3, 5.2, 2.9, -.3), (-2.6, 5.7, 3.4, -.3), (4.0, 5.7, 3.4, -.3), (4.4, 5.2, 2.9, -.3)])
    def dawnmetal(s):
        s.base('M -62,7.6 C -40,8.4 -20,7.8 -8,8.0 C -2,8.4 5,9.8 10,13.4 C 9.6,8 6,3.6 -5,3.4 C -20,3.6 -44,4.2 -62,5.0', bev=.012); s.lay(lambda: fin('arc', [(-45, -35), (-69, -14), (-69, 14), (-45, 35)], lambda t: .021 * math.sin(math.pi * t) ** .7 + .0012, lambda t: .021 * math.sin(math.pi * t) ** .7 + .0012, lambda t: .021 * math.sin(math.pi * t) ** .6 + .0012, 'dawnmetal', k=.3, n=36)); s.line(-47, 33); stroke('inlay', [(-54, 6.4), (-36, 6.0), (-20, 5.8)], .0036, 'innerlight', .0212, 14)

kit.VIEWS.update(top=(0, 0, 1), rear=(0, -1, 0), bow3=(.55, -.80, .22))
WOODS9 = tuple(W9); V_OF = dict(bow=('side', 'bow3'), staff=('side', 'three'), shield=('side', 'three'), crossbow=('side', 'top', 'three'))
def turn(items):
    """Show the back of shields with the same painted light as the front."""
    for c in items:
        for o in c.objects: o.data.transform(Matrix.Rotation(math.pi, 4, 'Z'))
def make(kind, k):
    c = start(f'{k}_{kind}')
    if kind == 'bow': getattr(Bow(), k)()
    elif kind == 'staff': getattr(Staff(), k)()
    elif kind == 'shield':
        if k == 'iron':
            from prototypes import iron_shield; bpy.data.collections.remove(c); c = iron_shield('iron_shield'); [bpy.data.objects.remove(o) for o in list(c.objects) if o.name.startswith('hand_grip')]; Shield('iron').back(); return c
        q = Shield(k); getattr(q, k)(); q.back()
    else: getattr(Crossbow(k), k)()
    return c
if __name__ == '__main__':   # -- out  kind  materials|all  ppm  samples  [blend]
    import traceback
    A = sys.argv[sys.argv.index('--') + 1:]; reset(); items = []; kind = A[1]
    for k in ((WOODS9 if kind in ('bow', 'staff') else ALL) if A[2] == 'all' else A[2].split(',')):
        try: c = make(kind, k); items.append(c); print('TRIS', c.name, tri_count(c))
        except Exception: print('FAIL', kind, k, traceback.format_exc().replace('\n', ' | ')[-520:])
    render(items, A[0], int(A[3]), V_OF[kind], int(A[4]))
    if len(A) > 5: save(os.path.abspath(A[5]))
    if kind == 'shield': turn(items); render(items, A[0], int(A[3]), ('rear',), int(A[4]))
