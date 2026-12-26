# Copper: round and dished. Brimmed cap, one chest disc strapped on a leather jerkin, round cups, cord ties (concepts/sheets/copper_armor.png, revision 3).
import armour as A
from plates import *
from wear import Worn, shirt, trousers
MOSS = ('#1d2a22', '#3a4f3f', '#55705a', '#86a088'); TAN = ('#2c1b10', '#5e3f27', '#855c3a', '#b3875c'); DARK = ('#120c08', '#261a12', '#3b2a1e', '#5f4936'); SOFT = ('#1d130c', '#3a2618', '#553a26', '#86603f'); RAW = ('#5d4b2c', '#a48a5a', '#d9bf8c', '#f0e0b8')

def torso(b):
    it = Worn(b, 'x', 'Copper Body Armor', 'torso', 'copper', 3500); shirt(it, ramp=MOSS, hem=.028, collar=.006); J = b.J; w0, hi = b.cut['waist'], J['LeftArm'].z + .022; sp = b.spine(); S = trunk(b); Z = [mix(w0 + .026, hi, k) for k in (0, .22, .45, .72, 1.)]; ax = lambda p: Vector((p.x, p.y - .03, 0)); up = lambda p: Vector((p.x, p.y - .03, max(0, (p.z - hi + .01) * 2.2)))
    q = [S(z) for z in Z]; R = [ring(s, o, 3, g) for s, o, g in zip(q, (.0105, .013, .014, .015, .013), (2.8, 2.8, 3.2, 4., 4.))] + yoke_rings(b, hi, q[-1], .011); R.insert(0, [p - U * .034 for p in R[0]]); R[-3] = [p.lerp(r, .5) for p, r in zip(R[-3], R[-4])]
    it.grid(R, 'wrap', up, sp, True, .005, False, sides='', tone=[t for t in (-.14, -.10, -.03, .0, .03, 0, .05, .05) for _ in R[0]], ramp=TAN, name='breast', smooth=60)
    W = waist_ring(b, [w0 + z for z in (.020, .0, -.02, -.04)], 3.); it.grid([W(w0 + .006, .0135), W(w0 - .040, .0215)], 'wrap', ax, sp, True, .006, False, ramp=TAN, tone=-.02, name='hem', smooth=60)
    it.grid([W(w0 + .016, .0185), W(w0 + .012, .0220), W(w0 - .024, .0230), W(w0 - .028, .0210)], 'wrap', ax, sp, True, .004, False, ramp=SOFT, tone=[t for t in (.2, 0, -.2) for _ in R[0]], name='belt', smooth=50); y = min(p.y for p in W(w0 - .008, .0250)); disc(it, (0, y - .001, w0 - .008), F, .029, .009, 0, .005, sp, False, 12, name='buckle')
    # the chest disc stands on its straps
    z = (1.335, 1.268)[b.k]; r = (.106, .088)[b.k]; land = onto(it, 'breast'); yy = min(land(x, z + d).y for x in (0, .05) for d in (-.07, 0, .07)); C = Vector((0, yy - .006, z)); N = Vector((0, -1, .06)); disc(it, C, N, r, .022, .32, .0085, sp, False, 20, name='disc')
    n = N.normalized(); u = (U - n * n.z).normalized()
    for sx, sz in ((.60, .56), (.60, -.56)):
        p = C + X * r * sx + u * r * sz + n * .0165
        for d in (-1, 1): g = (X + u * d).normalized(); h = n.cross(g); it.grid([[p + g * a + h * w + n * (.0035 if a == 0 else 0) for a in (-.017, 0, .017)] for w in (-.0032, .0032)], 'wrap', lambda p: n, sp, False, 0, True, ramp=RAW, tone=.1, name='lash')
    O, ww, dd, cap = round_cap(it, b, ((-.80, .046, .006, .84), (-.62, .064, -.010, .96), (.0, .072, -.030, 1.02), (.56, .056, -.044, 1.0), (.92, .020, -.056, .88), (1.05, -.022, -.066, .72)), smooth=70, lip=.008)
    h, t = J['LeftArm'], b.E['LeftArm']; d = (t - h).normalized(); at = lambda k, o: wear.box_ring(b.sect(('LeftArm',), h.lerp(t, k), d, .02), o, 3, 2.4); it.grid([at(.215, .0120), at(.40, .0150), at(.55, .0190)], 'wrap', axis(b, 'LeftArm'), {'LeftArm': 1}, True, .006, True, back=True, ramp=TAN, name='arm_band', smooth=60)
    dress(it, b, w0, low=('hem', 'belt'), top=dict(role='wrap', ramp=TAN)); land = onto(it, 'breast', 'yoke')
    tilt = Vector((0, -1, .8)).normalized(); off = lambda x, z_, o: land(x, z_) + tilt * o      # clear of the slope upward as well as forward
    ribbon(it, off, [(.60 * r, z + .55 * r), (J['LeftArm'].x + .014, J['LeftArm'].z + .006)], .0135, 'wrap', 'skin', .0185, ramp=RAW, n=9, lip=.006)      # runs on under the shoulder cap
    T = A.BVH(it, 'breast'); cy = J['Spine1'].y; p = land(.62 * r, z - .50 * r); a0 = math.atan2(p.x, cy - p.y); rows = [[], []]      # the lower strap goes round the side to the middle of the back
    for i in range(10):
        t = i / 9; a = mix(a0, math.pi, t); d = Vector((math.sin(a), -math.cos(a), 0)); zz = mix(z - .50 * r, z - (.125, .105)[b.k], min(1, t * 1.8))
        for w, h in zip(rows, (.0135, -.0135)): o = Vector((0, cy, zz + h)); q = T.ray_cast(o + d * .6, -d)[0] or o + d * .15; w.append(q + d * .0105)
    it.grid(rows, 'wrap', lambda p: Vector((p.x, p.y - cy, 0)), sp, False, .006, True, ramp=RAW, name='strap')
    return it

def hands(b):
    it = Worn(b, 'x', 'Copper Gauntlets', 'hands', 'copper', 1000); glove(it, b, TAN); at = fore(b, 2.4); L = {'LeftForeArm': 1}; ax = axis(b, 'LeftForeArm'); it.grid([at(.40, .0270), at(.60, .0195), at(.97, .0155)], 'metal', ax, L, True, .006, True, tone=[t for t in (.06, -.02) for _ in at(0.5, 0)], deep=(.03, .02), name='cuff', smooth=60)
    roll(it, at(.40, .0265), .0070, ax, L, n=4); [tie(it, at, k, .026, 'wrap', ax, L, .0045, o, ramp=RAW) for k, o in ((.62, .0200), (.82, .0180))]
    p, x, n, u = hand_frame(b); lathe(it, p + n * .003, n, [(.028, 0), (.029, .005), (.022, .0065), (0, .012)], 9, 'metal', {'LeftHand': 1}, True, u, [.1, .16, .04], name='hand_disc'); it.clear(A.covers(b, 'hands'), .002, only=('glove',)); return it

def head(b):
    it = Worn(b, 'x', 'Copper Helmet', 'head', 'copper', 1500); H = Head(b, .010); B = H.B; br = .068; low = (.186, .176)[b.k]; H.dome(it, [H.r(d, q, 0, 4, 2.1) for d, q in ((br, 1.), (.036, .965), (.006, .80), (-.013, .50))], -.024, smooth=70, tone=[.14, .10, .05, 0])
    roll(it, H.r(br + .001, 1., .004, 4, 2.1), .0105, H.ax, B, both=False, n=6, name='brim'); lathe(it, H.C + U * (H.top + .018), U, [(.022, 0), (.021, .010), (.011, .018), (0, .020)], 9, 'metal', B, False, tone=[.02, .14, .2], name='knob')
    a = (126, 414); H.guard(it, [lambda o, d=d, q=q: H.r(d, q, .001 + o, 3, 2.5, a) for d, q in ((br + .002, .99), (.130, 1.), (low, 1.))], 'wrap', ramp=TAN, smooth=60)
    for s in (-1, 1): it.stud(H.C + X * s * (H.rx + .001) + F * .015 + U * (H.top - .150), X * s, .0125, .008, 7, 'metal', B, False)
    return it

def legs(b):
    it = Worn(b, 'x', 'Copper Leg Armor', 'legs', 'copper', 2500); trousers(it, low=-.004, ramp=DARK); J = b.J; L = {'LeftUpLeg': 1}; hip_band(it, b, 'wrap', 2.8, .0125, 0., ramp=TAN); T = thigh(b, 2.6); s = .045 * b.k; zt, zb = (A.limb(b, 'LeftUpLeg', q)[0].z for q in (-.028 - s, .34)); sw = hang(b, zt, zb); ax = axis(b, 'LeftUpLeg')
    g = (-62, 122); it.grid([T(-.028 - s, .0195, g), T(.14, .0275, g), T(.34, .0385, g)], 'wrap', ax, sw, False, .006, True, ramp=TAN, back=True, name='hip_plate', smooth=60)
    c, x, y, e = A.limb(b, 'LeftUpLeg', .13); n = (x + y * .42).normalized(); p, n = onto_dir(it, 'hip_plate', n)(c); disc(it, p + n * .009, n, (.064, .058)[b.k], .018, .32, .0065, sw, True, 14, name='hip_disc')
    [tie(it, T, k, .017, 'wrap', ax, L, .0045, .0110, ramp=RAW) for k in (.48, .62)]
    kz = J['LeftLeg'].z; kb = knee_bind(b); K = knee_ring(b, 2.4); c, x, y, e = A.level(b, ('LeftUpLeg', 'LeftLeg'), kz); w = (e[1] - e[0]) / 2; m = c + x * (e[0] + e[1]) / 2 + y * (e[3] - .020); lathe(it, m + U * .002, (0, -1, .04), [(1.05, .004), (1.08, .010), (1.0, .016), (.90, .028), (.58, .047), (.10, .056), (.05, .062), (0, .066)], 14, 'metal', kb, True, U, [-.1, .16, .06, .0, .05, .1, .2], 60, w + .012, w + .022, name='knee')
    [knee_strap(it, b, RAW, (z + .009, z - .009), off=.0185 + (z < 0) * .004, a=(158, 382)) for z in (.034, -.030)]
    it.clear(A.covers(b, 'legs'), only=('trousers',)); it.tuck('trousers', ('hip_band',), .009); under_hip(it); it.tuck('trousers', ('knee',), .010, .045); return it
def onto_dir(it, name, n, far=.5): T = A.BVH(it, name); return lambda c: (lambda h: (h[0], h[1] if h[1].dot(n) > 0 else -h[1]) if h[0] else (c + n * .1, n))(T.ray_cast(c + n * far, -n))

def feet(b):
    it = Worn(b, 'x', 'Copper Boots', 'feet', 'copper', 1200); f = Foot(it, b, SOFT); a = (0, 359); s = f.shin(2.4); S = lambda z, o: wear.box_ring(A.level(b, f.leg, z, .016), o, 3, 2.4); t = f.top; ax = f.ax(); it.grid([S(t + .014, .0215), S(t - .034, .0165)], 'wrap', ax, f.LG, True, .006, True, ramp=TAN, tone=[.04] * 12, deep=(.02, .012), name='fold', smooth=60)
    [tie(it, S, z, .0075, 'wrap', ax, f.LG, .0045, .0125, ramp=RAW) for z in (.232, .182)]
    f.toe(.074, ((.022, .10), (.036, .42), (.040, .78)), sq=2.6, n=7, smooth=60, o=.0130, tone=(.04, .0, .05, .12, .18)); C = f.cross(f.d1 - .076, .0135, .010, sq=2.6, n=7); roll(it, C, .0058, f.over, f.TOE, loop=False, n=4); f.sole(SOFT); it.tuck('boot', ('fold',), .008, .03); it.tuck('boot', ('toe_cap',), .007, .03); return it
A.SETS['copper'] = dict(head=head, torso=torso, hands=hands, legs=legs, feet=feet)
