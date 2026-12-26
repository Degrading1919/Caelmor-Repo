# Skirl: long, pierced and swept back. Split crest, slotted cheeks, one fin per shoulder, hip blades, wool lacing (concepts/sheets/skirl_armor.png, revision 3).
import armour as A
from plates import *
from wear import Worn, shirt, trousers
SLATE = ('#161b23', '#2c343f', '#434d5a', '#6d7885'); WOOL = ('#6d6550', '#b5aa8c', '#e6dcc2', '#f6f0de')
swell = lambda w, a=.10, b=.88, p=.9: (lambda t: w * max(0, math.sin(math.pi * min(1, a + t * b))) ** p + .001)

def torso(b):
    it = Worn(b, 'x', 'Skirl Body Armor', 'torso', 'skirl', 3500); shirt(it, ramp=SLATE, hem=.028, collar=.006); J = b.J; f = (1., .88)[b.k]; w0, hi, arm = b.cut['waist'], J['LeftArm'].z + .022, J['LeftArm'].z; sp = b.spine(); S = trunk(b); Z = [mix(w0 + .062, hi, k) for k in (0, .22, .46, .72, 1.)]
    ax = lambda p: Vector((p.x, p.y - .03, 0)); up = lambda p: Vector((p.x, p.y - .03, max(0, (p.z - hi + .01) * 2.2))); q = [S(z) for z in Z]; R = [ring(s, o, 3, g, rd=r, w=.42) for s, o, r, g in zip(q, (.0105, .014, .016, .017, .014), (.003, .008, .012, .011, .004), (2.8, 2.8, 3.2, 4., 4.))] + yoke_rings(b, hi, q[-1])
    it.grid(R, 'metal', up, sp, True, .007, False, sides='b', name='breast', smooth=50, tone=[t for t in (-.05, 0, .03, .05, -.12, .08, .06) for _ in R[0]]); collar(it, b)
    # two swept ridges a side rise from the lacing to the shoulder
    land = onto(it, 'breast'); hw = q[3][3][1]; z1 = arm - .050
    for dz, w, e in ((0., .020, .030), (-.050, .016, .012)): ribbon(it, land, [(.020, z1 - .072 + dz), (.45 * hw, z1 - .054 + dz), (.78 * hw, z1 - .012 + dz), (.91 * hw, z1 + e + dz * .9)], w * f, 'metal', sp, .0035, w1=.0015, crest=.0075, n=6, tone=.10, name='chest_fin', smooth=24)
    for z in (arm - .160, arm - .129, arm - .098):
        for d in (-1, 1): it.grid([[land(x, z + d * x * .62 + w, .0085 if x == 0 else .0065) for x in (-.017, 0, .017)] for w in (-.0036, .0036)], 'accent', lambda p: F, sp, False, .004, False, tone=.05, name='lace')
    W = waist_ring(b, [w0 + z for z in (.085, .060, .035, .010, -.012, -.034)], 3.); zz = (.078, .0565, .035, .0135, -.008); K = []; T = []      # four turns of wool, then the plate edge below
    for i, z in enumerate(zz): K.append(W(w0 + z, .0195)); (K.append(W(w0 + z - .0108, .0260)), T.extend([.05, -.10])) if i < 4 else None
    it.grid(K, 'accent', ax, sp, True, .004, False, tone=[t for t in T for _ in K[0]], name='wool', smooth=75); it.grid([W(w0 - .006, .0190), W(w0 - .034, .0215)], 'metal', ax, sp, True, .006, False, sides='b', tone=-.03, name='lame', smooth=50)
    O, ww, dd, cap = round_cap(it, b, ((-.80, .046, .004, .88), (-.30, .056, -.022, .98), (.36, .050, -.038, 1.0), (.84, .026, -.052, .94), (1.05, -.016, -.066, .80)), smooth=60)
    B0 = O + X * ww * .50 + F * dd * .25 + U * .030; w_ = cap(B0); P = [B0, B0 + Vector((.034, .036, .024)) * f, B0 + Vector((.060, .112, .062)) * f, B0 + Vector((.084, .178, .128)) * f]; fin(it, P, U * .8 - X * .45, lambda t: .034 * f * max(0, math.sin(math.pi * min(1, .28 + t * .72))) ** .8 + .001, lambda t: .0085 * (1 - t) + .0015, w_, n=8, name='shoulder_fin', tone=.10)
    h, t = J['LeftArm'], b.E['LeftArm']; d = (t - h).normalized(); at = lambda k, o: wear.box_ring(b.sect(('LeftArm',), h.lerp(t, k), d, .02), o, 3, 2.5); L = {'LeftArm': 1}; al = axis(b, 'LeftArm'); it.grid([at(.215, .0130), at(.38, .0165), at(.56, .0180)], 'metal', al, L, True, .006, True, back=True, name='arm_band', smooth=50, tone=[.0] * 12 + [.05] * 12); [tie(it, at, k, .020, 'accent', al, L, .0055, .0125) for k in (.605, .650)]
    dress(it, b, w0, low=('wool', 'lame'), top={}); return it

def hands(b):
    it = Worn(b, 'x', 'Skirl Gauntlets', 'hands', 'skirl', 1000); glove(it, b, SLATE); at = fore(b, 2.6); L = {'LeftForeArm': 1}; al = axis(b, 'LeftForeArm'); it.grid([at(.40, .0225), at(.66, .0180), at(.97, .0145)], 'metal', al, L, True, .006, True, tone=[.05] * 8 + [0] * 8, deep=(.03, .02), name='cuff', smooth=50); [tie(it, at, k, .023, 'accent', al, L, .005, .0165) for k in (.775, .825)]
    h, t = b.J['LeftForeArm'], b.E['LeftForeArm']; d = (t - h).normalized(); o = (X - d * d.x).normalized(); r = lambda k, q: max((p - h.lerp(t, k)).dot(o) for p in at(k, q)); P0, P1 = h.lerp(t, .97) + o * r(.97, .012), h.lerp(t, .42) + o * (r(.42, .023) + .004)
    fin(it, [P0, P0.lerp(P1, .5) + o * .006, P1 + o * .008, h.lerp(t, .24) + o * (r(.40, .023) + .018) + Vector((0, .018, 0))], o, swell(.015, .2, .8, .8), lambda t: .0065 * (1 - t) + .0015, L, n=6, name='cuff_fin')
    p, x, n, u = hand_frame(b); plaque(it, [(-2.5, 3.4), (2.5, 3.4), (1.5, -1.8), (0, -4.2), (-1.5, -1.8)], p + n * .0055, (x, n, u), .0050, bind={'LeftHand': 1}, curve=1.6, name='hand_plate'); it.clear(A.covers(b, 'hands'), .002, only=('glove',)); return it

def head(b):
    it = Worn(b, 'x', 'Skirl Helmet', 'head', 'skirl', 1500); H = Head(b, .010); B = H.B; br = .074; low = (.170, .196)[b.k]; top, cy, ry = H.top, H.cy, H.ry
    H.dome(it, [H.r(d, q, 0, 4, 2.15, dy=y) for d, q, y in ((br + .006, 1., 0), (.042, .985, .002), (.010, .84, .008), (-.016, .54, .018))], -.032, smooth=60, dy=.030); fw = lambda t: .029 * max(0, math.sin(math.pi * min(1, t * .9 + .06))) ** .7 * (1 - .55 * t) + .002
    fin(it, [(0, cy - ry - .003, top - br + .028), (0, cy - ry * .7, top + .085), (0, cy + ry * .7, top + .085), (0, cy + ry + .105, top + .130)], (0, .5, 1), fw, lambda t: .0085 * (1 - t) + .0015, B, False, 11, name='crest', tone=.08); fin(it, [(0, cy + ry * .55, top + .018), (0, cy + ry + .02, top + .040), (0, cy + ry + .055, top + .020), (0, cy + ry + .098, top + .040)], (0, .4, 1), lambda t: .024 * (1 - t) ** .9 + .001, lambda t: .0075 * (1 - t) + .0015, B, False, 7, name='crest_low', tone=.08)
    a = (-20, 200); it.grid([H.r(br - .014, 1., .0075, 3, 2.3, a, .010), H.r(br + .016, 1., .0085, 3, 2.3, a, .010)], 'metal', H.ax, B, False, .006, False, tone=.06, name='brow', smooth=40)
    a = (132, 408); H.guard(it, [lambda o, d=d, q=q: H.r(d, q, .003 + o, 3, 2.4, a) for d, q in ((br + .004, 1.), (.135, 1.), (low, 1.03))], smooth=50)
    # long cheek plates with two dark slots
    c = Vector((H.rx + .0035, cy - ry * .42, top - .140)); ax = (F, X, U); plaque(it, [(-3.4, 5.4), (3.6, 5.8), (4.4, 1.6), (3.9, -3.4), (4.6, -8.2), (.4, -5.2), (-2.6, -1.4)], c, ax, .0055, bind=B, name='cheek', tone=.06, inset=.003)
    for z in (2.6, -.6): plaque(it, [(-1.8, z + .5), (2.8, z + .9), (2.8, z - .1), (-1.6, z - .5)], c + X * .0050, ax, .0012, 'dark', B, inset=.0004, tone=-.2, name='slot')
    return it

def legs(b):
    it = Worn(b, 'x', 'Skirl Leg Armor', 'legs', 'skirl', 2500); trousers(it, low=-.004, ramp=SLATE); J = b.J; L = {'LeftUpLeg': 1}; hip_band(it, b, 'metal', 2.8, .0125); T = thigh(b, 2.6); s = .045 * b.k; k0 = -.028 - s; al = axis(b, 'LeftUpLeg')
    def arc(k, o, m, w): c = A.limb(b, 'LeftUpLeg', k); return [boxed(c, o, m + w * q, 2.4) for q in (-1, 0, 1)]
    for (m, w), k1 in (((83, 21), .36), ((22, 26), .54), ((-31, 21), .42)):      # three pointed blades a side, hinged at the hip
        zt, zb = (A.limb(b, 'LeftUpLeg', q)[0].z for q in (k0, k1)); it.grid([arc(k0, .0195, m, w), arc(.08, .0270, m, w * 1.04), arc(k1 * .72, .0335, m, w * .78), arc(k1, .0370, m, .8)], 'metal', al, hang(b, zt, zb), False, .006, True, back=True, tone=[t for t in (.03, .06, .12) for _ in (0, 1)], name='hip_blade', smooth=24)
    it.grid([[boxed(A.limb(b, 'LeftUpLeg', k), o, 90 + w * q, 2.6) for q in (-1, -.66, -.33, 0, .33, .66, 1)] for k, o, w in ((.265, .0075, 106), (.42, .0125, 104), (.60, .0125, 92), (.77, .0105, 62))], 'metal', al, L, False, .0065, True, back=True, name='thigh_plate', smooth=45); [back_strap(it, b, q, SLATE) for q in (.40,)]
    kz = J['LeftLeg'].z; kb = knee_bind(b); lv = lambda z: A.level(b, ('LeftUpLeg', 'LeftLeg'), kz + z, .014)
    def kr(z, o, w, rd=0.): c = lv(z); R = [boxed(c, o, 90 + w * q, 2.5) for q in (-1, -.55, 0, .55, 1)]; R[2] = R[2] + F * rd; return R
    it.grid([kr(.104, .0165, 12, .001), kr(.066, .0165, 58, .006), kr(.020, .0195, 88, .013), kr(-.030, .0195, 74, .012), kr(-.066, .0165, 42, .006), kr(-.098, .0135, 8, .001)], 'metal', leg_axis(b, kz, up=.3), kb, False, .006, True, back=True, tone=[t for t in (.12, .08, 0, -.02, .02) for _ in range(4)], name='knee', smooth=36); knee_strap(it, b, WOOL, (.012, -.012), 'accent', a=(172, 368), off=.0170)
    it.clear(A.covers(b, 'legs'), only=('trousers',)); it.tuck('trousers', ('hip_band',), .009); it.tuck('trousers', ('knee',), .012, .04); it.tuck('trousers', ('thigh_plate',), .006, bind=False); return it
def boxed(sec, off, g, sq):
    """One point of a rounded box at g degrees (0 side, 90 front)."""
    c, x, y, e = sec; rx, ry = (e[1] - e[0]) / 2 + off, (e[3] - e[2]) / 2 + off; q, d = math.cos(math.radians(g)), math.sin(math.radians(g)); return c + x * ((e[0] + e[1]) / 2 + rx * math.copysign(abs(q) ** (2 / sq), q)) + y * ((e[2] + e[3]) / 2 + ry * math.copysign(abs(d) ** (2 / sq), d))

def feet(b):
    it = Worn(b, 'x', 'Skirl Boots', 'feet', 'skirl', 1200); f = Foot(it, b, SLATE); t = f.top; ax = f.ax(); lv = lambda z: A.level(b, f.leg, z, .016)
    def sr(z, o, w, rd): c = lv(z); R = [boxed(c, o, 90 + w * q, 2.6) for q in (-1, -.5, 0, .5, 1)]; R[2] = R[2] + F * rd; return R
    it.grid([sr(t + .056, .0165, 34, .006), sr(t + .006, .0175, 86, .010), sr(.215, .0165, 82, .009), sr(.150, .0140, 46, .005)], 'metal', ax, f.LG, False, .006, True, back=True, name='shin_plate', smooth=32); S = lambda z, o: ring(lv(z), o, 3, 2.5, rd=.010, w=.6); [tie(it, S, z, .0070, 'accent', ax, f.LG, .005, .0190) for z in (.262, .246)]
    d = f.d1; f.toe(.112, ((.026, .16), (.050, .56), (.062, .88)), sq=2.5, n=7, smooth=44, o=.0125, tone=(.02, .03, .06, .12, .16)); f.sole(SLATE, .6); it.tuck('boot', ('shin_plate',), .008, .03); it.tuck('boot', ('toe_cap',), .010, .045); return it
A.SETS['skirl'] = dict(head=head, torso=torso, hands=hands, legs=legs, feet=feet)
