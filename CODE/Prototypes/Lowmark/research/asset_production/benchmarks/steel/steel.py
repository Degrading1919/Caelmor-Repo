# Steel benchmark: conventional plate over mail. Reference: benchmarks/references/Plate/03 Steel.png, build brief: benchmarks/briefs/01_STEEL.md.
import armour as A, wear
from wear import Worn, shirt, trousers
from plates import *
from plate import Hull, Sweep, Limb, crease, under, plate, curve, line, ridge, soft, clamp
STEEL = ('#3a3f47', '#6d747e', '#929ca5', '#cdd4da'); NAVY = ('#161d29', '#232d3c', '#2f3a4a', '#4c5a70'); MAIL = ('#17181b', '#26282c', '#383b40', '#565a61'); CH = {'Spine2': 1}
new = lambda b, n, slot: Worn(b, 'x', 'Steel ' + n, slot, 'steel', 9000, metal=STEEL)
Z = lambda b, m, f: (m, f)[b.k]
PL = dict(smooth=32); PEAK = lambda u: .45 + .75 * (1 - abs(2 * u - 1)); END = lambda u: 1.2 - .75 * u; MID = lambda s, t: soft((1 - abs(2 * s - 1)) / .45)      # rims: widest at the point, thin or gone at the ends

def chest_hull(b):
    """The trunk as the armor shapes it: fitted waist, full chest, then in to the neck along the shoulder slope."""
    if b.k == 0: r = [(1.02, .146, .126, .120, 2.3), (1.07, .143, .124, .114, 2.3), (1.14, .152, .134, .126, 2.35), (1.22, .172, .146, .168, 2.5), (1.29, .184, .148, .190, 2.6), (1.35, .186, .130, .190, 2.6), (1.40, .178, .098, .180, 2.5), (1.435, .152, .074, .164, 2.4), (1.465, .116, .062, .142, 2.2), (1.49, .098, .060, .126, 2.1)]
    else: r = [(1.06, .126, .108, .094, 2.2), (1.10, .121, .108, .086, 2.2), (1.15, .127, .118, .094, 2.25), (1.20, .142, .134, .118, 2.35), (1.245, .152, .140, .136, 2.45), (1.29, .156, .124, .140, 2.45), (1.335, .152, .088, .132, 2.4), (1.37, .130, .064, .120, 2.3), (1.40, .102, .062, .106, 2.2), (1.425, .086, .064, .096, 2.1)]
    H = Hull(r); H.keel = lambda a, h: .0145 * max(0, 1 - abs(a) / 13) + .010 * max(0, 1 - abs(180 - a) / 11); return H

def torso(b):
    it = new(b, 'Body Armor', 'torso'); shirt(it, ramp=MAIL, hem=.028, collar=.006); H = chest_hull(b); f = (1., .88)[b.k]
    hem, tip, navy, top = Z(b, 1.03, 1.072), Z(b, 1.24, 1.22), Z(b, 1.17, 1.18), Z(b, 1.462, 1.396)
    for back in (0, 1):
        a = (lambda q: 180 - q) if back else (lambda q: q); vee = lambda c, rise: (lambda s: c + rise * math.sin(math.radians(s * 90)) ** .86); en = 88 if back else 92      # the front half laps over the back half
        flute = lambda s, t: .0075 * soft((s - .50 - .20 * (1 - t) ** 1.5) / .04)      # stands out from the side flute to the seam
        plate(it, H, a(0), a(en), vee(navy, .100 * f), hem, cols=(.10, .24, .38, .50, .56, .66, .73, .86), rows=(.2, .45, .72), off=.0 if back else .003, rim='', bevel='b', edges='br' if not back else 'b', relief=flute, bind=CH, center=True, name='waist', **PL)
        plate(it, H, a(0), a(en), vee(tip + .012, .100 * f), vee(navy, .100 * f), cols=(.10, .24, .42, .60, .80), rows=(), off=.0016 if back else .0046, rim='', edges='', bind=CH, center=True, role='wrap', ramp=NAVY, name='band', **PL)
        side = curve((0, 78), (.20, 63), (.48, 53), (.74, 61), (1, 88)) if not back else curve((0, 82), (.20, 70), (.48, 61), (.74, 68), (1, 88)); d0, d1 = ((.050, .024), (.016, .006))[back]
        plate(it, H, a(0), lambda t, s=side: a(s(t)), curve((0, top - d0 * f), (.5, top - d1 * f), (1, top)), vee(tip, .092 * f), cols=(.12, .28, .46, .64, .82), rows=(.16, .34, .52, .70, .86), off=.0078, rim='b', bevel='r', taper=END, edges='br', bind=CH, center=True, name='breast', rw=.0105, rise=.0034, **PL)
    for z in (Z(b, 1.075, 1.108), Z(b, 1.125, 1.152)):      # two straps close the side under each arm
        plate(it, H, 72, 108, z + .010, z - .010, cols=(.25, .5, .75), rows=(), off=.0145, rim='', edges='tblr', lip=0, th=.007, bind=CH, role='wrap', ramp=NAVY, name='strap', smooth=50); p, q, n = H(80, z, .0165), H(82, z, .0165), H(80, z, .03); x = (q - p).normalized(); n = (n - p).normalized(); it.block(p, (.0085, .0035, .0135), (x, n, U), 'metal', .3, CH, True, name='buckle')
    gorget(it, b, f); shoulders(it, b, f)
    arm = Z(b, 1.30, 1.265); it.clear(A.covers(b, 'torso'), only=('shirt',)); under(it, 'shirt', H, hem - .09, hem - .012, lambda a, z: False, share=.74); under(it, 'shirt', H, hem - .012, hem + .035, lambda a, z: False, share=.79); under(it, 'shirt', H, hem + .035, Z(b, 1.45, 1.385), lambda a, z: hem + .06 < z < arm - .07 or (z < Z(b, 1.43, 1.37) and (a < 30 or a > 140)), bind=CH); slim(it, b, 'shirt'); return it

def slim(it, b, name, pad=.0065):
    """The sleeve lies close to the forearm, so that it fits under the long gauntlet."""
    J, e = b.J['LeftForeArm'], b.E['LeftForeArm']; L = (e - J).length; Limb(b, ('LeftForeArm', 'LeftArm'), J, e - J, (1, 0, .3), [(h, pad) for h in (-.03, .02, .07, .12, .17, L - .01)]).tuck(it, name, .0, L + .03, 0., lambda v: v.x > b.J['LeftArm'].x + .03)
    J, e = b.J['LeftArm'], b.E['LeftArm']; L = (e - J).length; Limb(b, ('LeftForeArm', 'LeftArm', 'LeftShoulder'), J, e - J, (1, 0, .3), [(h, .003) for h in (.05, .09, .13, .17, L - .03)]).tuck(it, name, .035, L - .02, 0., lambda v: v.x > b.J['LeftArm'].x + .02)

def gorget(it, b, f):
    H = chest_hull(b); H.keel = lambda a, h: .010 * max(0, 1 - abs(a) / 16) + .006 * max(0, 1 - abs(180 - a) / 13); z0, v = Z(b, 1.480, 1.416), Z(b, 1.392, 1.342)
    plate(it, H, 0, 180, curve((0, z0 - .036 * f), (.25, z0 - .012 * f), (.5, z0), (1, z0 + .004)), curve((0, v), (.13, v + .022 * f), (.32, v + .050 * f), (.5, v + .058 * f), (.8, v + .052 * f), (1, v + .040 * f)), cols=(.09, .2, .32, .44, .56, .68, .80, .91), rows=(.5,), off=.0135, rim='', bevel='b', edges='b', bind=CH, center=True, name='gorget', **PL)
    if b.k == 0: r = [(1.42, .104, .078, .128, 2.1), (1.48, .099, .077, .124, 2.1), (1.525, .092, .074, .116, 2.1)]
    else: r = [(1.36, .092, .076, .100, 2.1), (1.415, .087, .074, .095, 2.1), (1.465, .080, .071, .088, 2.1)]
    N = Hull(r); N.keel = lambda a, h: .010 * max(0, 1 - abs(a) / 18); t = Z(b, 1.514, 1.452)
    plate(it, N, 0, 180, curve((0, t - .064 * f), (.16, t - .040 * f), (.42, t - .004), (1, t)), curve((0, t - .108 * f), (.3, t - .066 * f), (.6, t - .046 * f), (1, t - .046 * f)), cols=(.10, .22, .34, .46, .58, .70, .82, .92), rows=(), rim='tb', edges='t', lip=.036, bind=CH, center=True, name='gorget', rw=.0062, rise=.003, fill=('wrap', dict(ramp=NAVY)), **PL)

def shoulders(it, b, f):
    J = b.J; h, e = J['LeftArm'], b.E['LeftArm']; d = (e - h).normalized(); o = Vector((-d.z, 0, d.x)).normalized(); o = o if o.x > 0 else -o; q = lambda t, r: (h + (e - h) * t + o * r)
    r0 = (.088, .076)[b.k]; pk = Vector((Z(b, .128, .108), 0, Z(b, 1.440, 1.390))); P = [(pk.x, pk.z), (h.x + .022 * f, h.z + .086 * f), (h.x + .066 * f, h.z + .062 * f)] + [(p.x, p.z) for p in (q(.16, r0 * 1.06), q(.40, r0), q(.62, r0 * .95), q(.80, r0 * .92))]
    G = Sweep(P, ((0, .078 * f), (.25, .094 * f), (.5, .088 * f), (1, .072 * f)), ((0, .030 * f), (.25, .070 * f), (.5, .088 * f), (1, .078 * f)), ((0, h.y - .004), (.5, h.y - .006), (1, e.y + (h.y - e.y) * .3)))
    sw = lambda mid, end: curve((0, end), (.22, mix(end, mid, .52)), (.5, mid), (.78, mix(end, mid, .52)), (1, end)); C = (.10, .22, .36, .5, .64, .78, .90)
    plate(it, G, -66, 66, .0, .34, cols=(.3, .5, .7), rows=(.25, .6), off=lambda s, t: -.060 + .036 * soft(t / .3), rim='', edges='', bind={'LeftShoulder': 1}, role='wrap', ramp=MAIL, name='pad', smooth=60)      # mail under the cap
    for (n, w, a, z, bn) in ((2, 86, (.56, .46), (.945, .67), 'LeftArm'), (1, 88, (.40, .33), (.735, .47), 'LeftArm'), (0, 90, None, (.510, .245), 'LeftShoulder')):
        tp = sw(*a) if a else curve((0, .10), (.25, .035), (.5, 0), (.75, .035), (1, .10)); fl = lambda s, t, n=n: (.001, .007, .018)[2 - n] * 1. + .010 * t * t - (.004 if n < 2 and t < .01 else 0)
        plate(it, G, -w if n else line((0, -64), (.45, -w), (1, -w)), w if n else line((0, 62), (.45, w), (1, w)), tp, sw(*z), cols=C, rows=(.3, .62) if n == 0 else (.5,), off=fl, rim='b', bevel='tlr' if n == 0 else 'lr', edges='tblr' if n == 0 else 'blr', bind={bn: 1}, name='pauldron', rw=.0105 if n == 0 else .0058, rise=.0034 if n == 0 else .0026, taper=PEAK if n == 0 else None, fade=None if n == 0 else MID, inside=True, **PL)

def hands(b):
    it = new(b, 'Gauntlets', 'hands'); glove(it, b, MAIL); J, e = b.J['LeftForeArm'], b.E['LeftForeArm']; d = (e - J).normalized(); L = (e - J).length; B = {'LeftForeArm': 1}; f = (1., .9)[b.k]
    V = Limb(b, ('LeftForeArm',), J, d, (1, 0, .3), ((.012, .017, 2.2), (.05, .015, 2.25), (.10, .013, 2.3), (.15, .012, 2.3), (L - .02, .011, 2.2))); V.keel = lambda a, h: .0085 * max(0, 1 - abs(a) / 17)
    top = lambda s: (lambda a: -.030 + .082 * math.sin(math.radians(min(abs(a), 150) * .6)) ** 1.25)((s - .5) * 360); flare = lambda s, t: .015 * (1 - soft(t / .30)) * (.35 + .65 * math.cos(math.radians((s - .5) * 180))) + .004 * (1 - soft((t - .30) / .02)) * soft((t - .1) / .1)
    plate(it, V, -180, 180, top, L - .010, cols=(.06, .14, .22, .30, .38, .445, .5, .555, .62, .70, .78, .86, .94), rows=(.16, .28, .33, .62), rim='t', bevel='b', edges='tb', off=flare, bind=B, name='cuff', rw=.0095, rise=.0032, taper=PEAK, inside=True, **PL)
    W = [V(a, L - .012, .001) for a in range(0, 360, 30)]; roll(it, W, .0068, lambda p: p - (J + d * (p - J).dot(d)), B, n=5, name='wrist')
    p, x, n, u = hand_frame(b); hh, ht = b.J['LeftHand'], b.E['LeftHand']; hl = (ht - hh).length; hb = tuple(q for q in set(b.dom) if q.startswith('LeftHand') and 'Thumb' not in q); HB = {'LeftHand': 1}
    M = Limb(b, hb, hh, ht - hh, n, [(h * hl, .0085) for h in (.12, .4, .7, 1.)], second=(0, 1, 0), half=.012); M.keel = crease(20, .0045)      # angle 0 is the back of the hand, 90 the little finger side
    plate(it, M, -50, 104, .10 * hl, curve((0, hl * .74), (.33, hl * 1.06), (.62, hl * .92), (1, hl * .66)), cols=(.17, .325, .48, .66, .84), rows=(.5,), off=lambda s, t: .0015 + .003 * t, rim='', bevel='tblr', edges='tblr', bind=HB, name='hand_plate', lip=.010, **PL); V.tuck(it, 'glove', .0, L - .004, .004); it.clear(A.covers(b, 'hands'), .002, only=('glove',)); return it

import os; TAIL = float(os.environ.get('STEEL_TAIL', 0))
def hip_hull(b):
    if b.k == 0: r = [(.58, .238, .150, .196, 2.3), (.66, .238, .150, .196, 2.3), (.74, .230, .148, .194, 2.3), (.83, .213, .142, .186, 2.3), (.91, .190, .133, .170, 2.3), (.97, .163, .127, .146, 2.3), (1.02, .150, .127, .126, 2.3), (1.06, .148, .128, .120, 2.3)]
    else: r = [(.60, .236, .142, .188, 2.2), (.69, .236, .142, .188, 2.2), (.77, .229, .138, .186, 2.2), (.86, .211, .128, .176, 2.2), (.95, .182, .114, .158, 2.2), (1.01, .146, .108, .122, 2.2), (1.06, .128, .110, .097, 2.2), (1.10, .125, .111, .091, 2.2)]
    return Hull(r)

def legs(b, tail=TAIL):      # tail=.08 is the shorter rear plate, kept for comparison
    it = new(b, 'Leg Armor', 'legs'); trousers(it, low=-.004, ramp=MAIL); H = hip_hull(b); f = (1., .97)[b.k]; HP, TH, KN = {'Hips': 1}, {'LeftUpLeg': 1}, {'LeftLeg': 1}; belt = Z(b, 1.040, 1.088); bb = Z(b, .990, 1.040); X90 = lambda s, a0, a1: mix(a0, a1, s)
    # belt and buckle
    plate(it, H, 0, 180, belt, bb, cols=(.12, .26, .38, .5, .62, .74, .88), rows=(.5,), off=.0085, relief=lambda s, t: .002, rim='', edges='tb', lip=.008, th=.006, bind=HP, center=True, role='wrap', ramp=NAVY, name='belt', smooth=50)
    zc = (belt + bb) / 2; y = H(0, zc, .0115).y; w, h, t = .037, .031, .0085
    for x0, x1, z0, z1 in ((-w, w, h - t, h), (-w, w, -h, -h + t), (-w, -w + t, -h + t, h - t), (w - t, w, -h + t, h - t)): it.block(((x0 + x1) / 2, y - .002, zc + (z0 + z1) / 2), ((x1 - x0) / 2, .0055, (z1 - z0) / 2), None, 'metal', .3, HP, False, name='buckle')
    it.block((-.006, y - .004, zc), (.024, .004, .0035), None, 'metal', .3, HP, False, name='buckle')
    # mail tab in front and flap behind: two halves, each with its own thigh
    k = dict(role='wrap', ramp=MAIL, rim='', bind=TH, name='mail'); plate(it, H, -1.5, 27, bb + .004, line((0, Z(b, .682, .712)), (.06, Z(b, .682, .712)), (1, Z(b, .722, .750))), cols=(.06, .5), rows=(.2, .45, .72), off=-.010, edges='br', lip=.012, **k)
    k['bind'] = lambda v: (lambda w: {'LeftUpLeg' if v.x > 0 else 'RightUpLeg': w, 'Hips': 1 - w})(max(.02, .6 * clamp((bb - .05 - v.z) / .20))); plate(it, H, 181, 152, bb - .05, line((0, Z(b, .700, .728)), (1, Z(b, .735, .762))), cols=(.5,), rows=(.25, .5, .75), off=-.022, edges='br', lip=.012, **k)
    # navy panels with a steel border
    N = dict(rw=.0105, rise=.0032, bind=TH, name='panel', fill=('wrap', dict(ramp=NAVY)), **PL)
    plate(it, H, line((0, 15), (1, 23)), line((0, 52), (1, 60)), bb, line((0, Z(b, .612, .632)), (1, Z(b, .682, .702))), cols=(.33, .66), rows=(.25, .5, .75), off=-.003, rim='lbr', edges='lbr', **N)
    plate(it, H, 116, line((0, 142), (1, 150)), bb - .095, line((0, Z(b, .602, .614)), (1, Z(b, .668, .690))), cols=(.33, .66), rows=(.3, .6), off=-.004, rim='lbr', edges='lbr', **N)
    # three slanted rows on each side: the first on the hips, the others with the thigh
    out, step = Z(b, (.910, .828, .738), (.950, .860, .768)), ((20, 150), (24, 141), (31, 138)); C = (.12, .27, .42, .56, .70, .85); tops = (bb + .028, bb - .062, bb - .135)
    for i in (2, 1, 0):
        z = out[i]; lo = curve((0, z + .052), (.22, z + .026), (.5, z), (.62, z + .001), (.84, z + .024), (1, z + .046)); a0, a1 = step[i]
        plate(it, H, line((0, a0 - 5 if i == 0 else a0 + 6), (.75, a0), (1, a0 + 6)), line((0, a1 + 3 if i == 0 else a1 - 26), (.75, a1 if i != 1 else a1 - 5), (1, a1 - 7)), tops[i], lo, cols=C, rows=(.4, .72), off=lambda s, t, i=i: .0005 + (.0088 * (2 - i) if i else -.002 + .0196 * soft((t - .27) / .33)) + .013 * t ** 1.6, rim='b', bevel='lr', edges='lbr', fade=MID, bind=HP if i == 0 else TH, name='tasset', rw=.0058, rise=.0027, lip=.03, **PL)
    # full rear: a wide ridged plate, then a pointed tail plate below it, both on the hips
    R = hip_hull(b); rk = crease(9, .0135, 180); R.keel = lambda a, h: rk(a, h) * clamp((bb - .004 - h) / .03); zt = Z(b, .902, .942); tip = Z(b, .690, .720) + tail
    plate(it, R, 180, line((0, 152), (1, 154)), zt + .03, line((0, tip), (1, tip + .046)), cols=(.24, .62), rows=(.35, .7), off=lambda s, t: .012 + .012 * t, rim='b', bevel='r', edges='br', bind=HP, center=True, name='tail', rw=.0060, rise=.0027, lip=.03, **PL)
    plate(it, R, 180, 104, bb + .028, lambda s: zt - (zt - out[1] - .012) * math.sin(math.radians(s * 76)) ** 1.1, cols=(.12, .3, .48, .66, .84), rows=(.35, .7), off=lambda s, t: -.002 + .022 * soft((t - .25) / .33) + .010 * t ** 1.6, rim='b', bevel='r', edges='br', bind=HP, center=True, name='rear', rw=.0060, rise=.0027, lip=.03, **PL)
    knees(it, b, f); it.clear(A.covers(b, 'legs'), only=('trousers',)); under(it, 'trousers', H, Z(b, .80, .82), 1.2, lambda a, z: False, share=.84, wide=1.5); under(it, 'trousers', H, Z(b, .89, .93), bb - .004, lambda a, z: False, share=.74, wide=1.5, bind=HP); it.shin.tuck(it, 'trousers', .050, .60, .019); it.kneecap.tuck(it, 'trousers', -.06, .07, .013); return it

def knees(it, b, f):
    J, hip, ank = b.J['LeftLeg'], b.J['LeftUpLeg'], b.J['LeftFoot']; up = (J - hip).normalized(); dn = (ank - J).normalized(); BO = ('LeftUpLeg', 'LeftLeg'); TH, KN = {'LeftUpLeg': 1}, {'LeftLeg': 1}; F, O = (0, -1, 0), (1, 0, 0)
    K = Limb(b, BO, J, up, F, ((-.12, .010, 2.1), (-.07, .013, 2.1), (-.03, .016, 2.1), (.0, .018, 2.1), (.03, .018, 2.1)), O); hz = lambda z: J.z - z; zt, zb, zs = Z(b, .608, .620), Z(b, .470, .482), Z(b, .546, .558)
    pyr = lambda s, t: .021 * max(0, 1 - abs(s - .5) / .5) ** .85 * (1 - .55 * abs(t - .5) / .5)
    plate(it, K, -82, 82, line((0, hz(zs + .014)), (.5, hz(zt)), (1, hz(zs + .014))), curve((0, hz(zs - .016)), (.25, hz(zs - .050)), (.5, hz(zb)), (.75, hz(zs - .050)), (1, hz(zs - .016))), cols=(.16, .33, .5, .67, .84), rows=(.27, .5, .75), off=.004, relief=pyr, rim='tblr', edges='tblr', bind=TH, name='knee', rw=.0085, rise=.0045, taper=PEAK, lip=.02, smooth=24)
    plate(it, K, 60, 300, hz(zs + .012), hz(zs - .020), cols=(.14, .32, .5, .68, .86), rows=(), off=-.004, rim='', edges='tb', lip=.006, bind=TH, role='wrap', ramp=NAVY, name='strap', smooth=60)
    L = (ank - J).length; G = Limb(b, ('LeftLeg',), J, dn, F, ((.045, .013, 2.2), (.09, .013, 2.25), (.15, .012, 2.25), (.22, .011, 2.25), (.29, .011, 2.2), (L - .085, .012, 2.2)), O, half=.024); hs = lambda z: J.z - z; G.keel = crease(17, .0105); v, sd, bt = hs(Z(b, .418, .430)), hs(Z(b, .470, .482)), hs(Z(b, .158, .156))
    fl = lambda s, t: .0045 + .008 * (1 - soft(t / .16)); C2 = Limb(b, ('LeftLeg',), J, dn, F, ((.045, .010, 2.2), (.09, .010, 2.25), (.15, .010, 2.25), (.22, .009, 2.25), (.29, .009, 2.2), (L - .085, .010, 2.2)), O, half=.024); C2.keel = crease(14, .007, 180)
    it.shin, it.kneecap = C2, K
    plate(it, C2, 82, 278, curve((0, sd + .020), (.25, sd + .010), (.5, sd - .006), (.75, sd + .010), (1, sd + .020)), bt, cols=(.14, .28, .42, .5, .58, .72, .86), rows=(.12, .24, .5, .75), off=lambda s, t: .005 * (1 - soft(t / .2)), rim='', bevel='t', edges='tb', lip=.06, bind=KN, name='calf', **PL)
    plate(it, G, -104, 104, line((0, sd + .012), (.10, sd), (.5, v), (.90, sd), (1, sd + .012)), bt, cols=(.12, .26, .39, .455, .5, .545, .61, .74, .88), rows=(.10, .20, .42, .68), off=fl, rim='t', bevel='lr', edges='tblr', bind=KN, name='greave', rw=.0060, rise=.0028, lip=.06, **PL)


def feet(b):
    it = new(b, 'Boots', 'feet'); F = Foot(it, b, MAIL, b.cut['ankle'] + .055); D, W, d0, d1 = F.D, F.W, F.d0, F.d1; ank, J = b.J['LeftFoot'], b.J['LeftLeg']; dn = (ank - J).normalized(); L = (ank - J).length; FT, TO = {'LeftFoot': 1}, {'LeftToeBase': 1}; f = (1., .94)[b.k]
    # foot plates lie on the foot's own cross-section; angle 0 is the top, 90 the inner side
    end = d1 - .026; zc = .030; T = Limb(b, F.fb, U * zc, D, U, [(d, .0085) for d in (d0 + .07, d0 + .115, d0 + .16, d1 - .075, end)], second=W, half=.026, pick=lambda v: v.z < .13); cl = curve((0, 1), (.012, .95), (.024, .80), (.032, .62), (.037, .42)); kd = line((d0 + .09, .002), (d0 + .15, .009), (d1 - .04, .007), (d1 + .01, .002))
    def arch(a, d, o=0.):      # over the top like the foot, then straight down to the sole
        h = min(d, end); a2 = clamp(a, -90, 90); p = T(a2, h, o); k = kd(d) * max(0, 1 - abs(a) / 30)
        if d > end: c = T(90, h).lerp(T(-90, h), .5); c = c - D * c.dot(D) + D * end; p = c + (p - c) * cl(d - end) + D * (d - end)
        p = p + U * k; e = clamp((abs(a) - 90) / 30); p.z = mix(p.z, .004, e); return p
    vee = lambda c, k: (lambda s: c - k * abs(2 * s - 1) ** 1.2); C = (.125, .24, .36, .44, .5, .56, .64, .76, .875); toe = d1 - .082 * f; mid = toe - .058 * f
    plate(it, arch, -120, 120, toe - .012, d1 + .010, cols=C, rows=(.22, .44, .64, .78, .90), off=0., bevel='t', rim='', edges='tlr', bind=TO, name='toe', lip=.012, **PL); nose = [arch(a, d1 + .010) for a in [-120 + 240 * c for c in (0,) + C + (1,)]]; it.put(nose, [list(range(11))], 'metal', TO, lambda p: D, True, tone=[.04], closed=False, name='toe', smooth=32)
    plate(it, arch, -120, 120, mid - .012, vee(toe + .016, .020), cols=C, rows=(.5,), off=.0045, rim='', bevel='b', edges='blr', bind=FT, name='lame', inside=True, **PL)
    plate(it, arch, -119, 119, d0 + .108 * f, vee(mid + .014, .020), cols=C, rows=(.5,), off=.0090, rim='', bevel='b', edges='tblr', bind=FT, name='lame', inside=True, **PL)
    # heel cup and ankle collar
    hp = D * (d0 + .055) + W * F.mid; zt = Z(b, .098, .094); E = Limb(b, F.fb, hp, U, -D, [(z, .0095) for z in (.012, .035, .06, .09)], second=W, pick=lambda v: v.dot(D) < d0 + .125)
    plate(it, E, -84, 84, curve((0, zt - .016), (.25, zt - .006), (.5, zt), (.75, zt - .006), (1, zt - .016)), .003, cols=(.16, .33, .5, .67, .84), rows=(.35, .7), off=.002, rim='', bevel='t', edges='tlr', bind=FT, name='heel', lip=.014, **PL)
    sA = 1 if E(-90, .03).dot(W) < E(90, .03).dot(W) else -1; sA *= -1 if arch(-120, d0 + .12).dot(W) < arch(120, d0 + .12).dot(W) else 1
    N = Limb(b, ('LeftLeg', 'LeftFoot'), J, dn, (0, -1, 0), [(L - .10, .0165), (L - .06, .0175), (L - .03, .019)], second=(1, 0, 0), pick=lambda v: v.z > .085); N.keel = crease(20, .009); hz = lambda z: (J.z - z) / -dn.z
    plate(it, N, 0, 360, line((0, hz(Z(b, .182, .180))), (.16, hz(Z(b, .160, .158))), (.5, hz(Z(b, .165, .163))), (.84, hz(Z(b, .160, .158))), (1, hz(Z(b, .182, .180)))), hz(Z(b, .118, .116)), cols=(.05, .11, .2, .3, .4, .5, .6, .7, .8, .89, .95), rows=(), off=lambda s, t: .003 + .010 * t, rim='', bevel='tb', edges='tb', bind={'LeftLeg': 1}, name='ankle', lip=.012, **PL)
    it.clear(A.covers(b, 'feet'), only=('boot',)); T.tuck(it, 'boot', d0 + .10, d0 + .17, .012); T.tuck(it, 'boot', d0 + .17, d1 + .03, .020)
    for p in it.parts:
        if p['name'] == 'boot': q = [i for i, g in enumerate(p['f']) if not all(Vector((abs(p['v'][x].x), p['v'][x].y, 0)).dot(D) > toe + .004 for x in g)]; p['tone'] = [p['tone'][i] for i in q]; p['f'] = [p['f'][i] for i in q]      # nothing is seen inside the toe cap
    E.tuck(it, 'boot', .0, zt + .004, .014, lambda v: v.dot(D) < d0 + .055)
    side = [d0 + .085, d0 + .13, d0 + .18, end, d1 - .008, d1 + .004, d1 + .011]; O = [arch(120, d, .005) for d in side] + [arch(-120, d, .005) for d in side[::-1]] + [E(a, .004, .005) for a in (sg * q for sg, q in ((sA, 84), (sA, 70), (sA, 40), (sA, 0), (-sA, 40), (-sA, 70), (-sA, 84)))]; n = len(O); v = [Vector((p.x, p.y, z)) for z in (.010, -.002) for p in O]
    it.put(v, [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)] + [list(range(n)), list(range(n, 2 * n))], 'dark', {'LeftFoot': 1} if False else 'skin', lambda p: p - (sum(O, Vector()) / n), True, ramp=('#100d0b', '#241b14', '#3a2b1f', '#5a4532'), smooth=30, name='sole', closed=False); N.tuck(it, 'boot', -.1, L + .012, .012, lambda v: v.z > .10); return it

def head(b):
    it = new(b, 'Helmet', 'head'); H = Head(b, .010); f = (1., .95)[b.k]; HD = {'Head': 1}; q = lambda m, f_: Z(b, m, f_); ap = q(1.752, 1.712); eye = q(1.590, 1.550); chin = q(1.480, 1.432); rx, rf, rb, cy = H.rx, H.ry, H.ry, H.cy; top = H.top
    fr = lambda x, y, h: Vector((x, cy - y, h)); r = [(chin, .70, .86, .70, 2.1), (chin + .035, .83, .96, .86, 2.15), (eye - .03, .95, 1.03, .98, 2.2), (eye, 1.0, 1.05, 1.02, 2.2), (eye + .045, 1.0, 1.03, 1.03, 2.2), (top - .055, .94, .96, .98, 2.15), (top - .025, .80, .84, .87, 2.05), (top - .004, .60, .66, .70, 2.), (top + .012, .38, .45, .50, 2.), (ap - .010, .13, .20, .26, 2.), (ap, .001, .001, .001, 2.)]; r.sort()
    S = Hull([(z, w * rx, a * rf, c * rb, k) for z, w, a, c, k in r], fr); S.keel = lambda a, h: (.015 * max(0, 1 - abs(a) / 13) + .014 * max(0, 1 - abs(180 - a) / 12)) * clamp((ap - h) / .05)
    bz = curve((0, eye + .010), (55, eye + .030), (80, eye + .034), (100, eye + .010), (180, eye - .020)); A2 = lambda s: 180 * s; J = b.J; C = (.045, .10, .18, .28, .38, .49, .60, .71, .82, .915, .962)
    plate(it, S, 0, 180, ap, lambda s: bz(180 * s), cols=C, rows=(.10, .24, .42, .62, .82), off=.002, rim='', edges='', bind=HD, center=True, name='skull', smooth=30)
    plate(it, S, 0, 82, lambda s: bz(82 * s) + (.024 - .012 * s) * f, lambda s: bz(82 * s) - .002, cols=(.10, .28, .5, .75), rows=(), off=.0085, rim='', bevel='tbr', edges='tbr', lip=.008, bind=HD, center=True, name='brow', smooth=28)
    slit = lambda s: bz(82 * s) - .022 * f + .004 * s; plate(it, S, 0, 78, lambda s: bz(78 * s) + .006, lambda s: slit(s) - .045, cols=(.3, .65), rows=(.4,), off=-.0045, rim='', edges='', bind=HD, center=True, name='slit', role='dark', ramp=('#060607', '#0b0c0e', '#121317', '#1b1d22'), smooth=50)
    VS = Hull([(z, w * rx, a * rf, c * rb, k) for z, w, a, c, k in r], fr); VS.keel = lambda a, h: .022 * max(0, 1 - abs(a) / 34) ** 1.1
    plate(it, VS, 0, line((0, 60), (.55, 54), (1, 45)), slit, lambda s: chin + .010 + .032 * s ** 1.25, cols=(.14, .34, .56, .78), rows=(.3, .6), off=lambda s, t: .0085 + .004 * s, rim='', bevel='tbr', edges='tbr', bind=HD, center=True, name='face', inside=True, smooth=28)
    plate(it, S, line((0, 54), (.6, 46), (1, 36)), line((0, 112), (1, 104)), curve((0, slit(.70) + .000), (.45, eye + .026), (1, eye + .012)), curve((0, chin + .036), (.5, chin + .022), (1, chin + .036)), cols=(.25, .5, .75), rows=(.35, .62, .82), off=lambda s, t: .0030 + .016 * soft((t - .62) / .38) * soft((s - .12) / .4), rim='', bevel='tbr', edges='tblr', bind=HD, name='cheek', lip=.02, **PL)
    c = S(88, eye + .030, .0035); disc(it, c, (c - Vector((0, cy, c.z))).normalized(), .019 * f, dish=.004, rim=.005, bind=HD, name='boss', n=12)
    plate(it, S, 180, 98, lambda s: bz(180 - 82 * s) + .012, curve((0, chin + (.026, .010)[b.k]), (.45, chin + (.029, .014)[b.k]), (1, chin + .038)), cols=(.10, .25, .45, .65, .85), rows=(.3, .55, .8), off=lambda s, t: .0055 + .034 * f * soft((t - .30) / .70) ** 1.1, rim='', bevel='tbr', edges='tbr', bind=HD, center=True, name='neck_guard', lip=.03, **PL)
    z1, z0 = chin + .070, q(1.452, 1.398); wn = (.088, .076)[b.k]; N = Hull([(z0, wn, .068 * f, .098 * f, 2.1), (chin, wn * .96, .074 * f, .094 * f, 2.1)])
    zi = chin + .030; drape = lambda a, z, o=0.: N(a, z, o).lerp(S(a, z, o - .0065), soft((z - chin + .004) / (zi - chin + .004)))
    plate(it, drape, 0, 180, z1, z0, cols=(.08, .18, .30, .42, .55, .68, .84), rows=(.27, .44, .58, .76), off=0., rim='', edges='', bind=lambda v: (lambda w: {'Head': w, 'Neck': 1 - w} if w > 0 else {'Neck': 1})(clamp((v.z - chin + .01) / .04)), center=True, role='wrap', ramp=MAIL, name='aventail', smooth=60)
    return it

A.SETS['steel'] = dict(torso=torso, hands=hands, legs=legs, feet=feet, head=head)
