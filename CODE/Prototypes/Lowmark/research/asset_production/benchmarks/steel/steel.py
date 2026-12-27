# Steel benchmark: conventional plate over mail. Reference: benchmarks/references/Plate/03 Steel.png, build brief: benchmarks/briefs/01_STEEL.md.
import armour as A, wear
from wear import Worn, shirt, trousers
from plates import *
from hide import shoe, cord
from plate import close_crown, Hull, Sweep, Limb, crease, under, gore, plate, curve, line, ridge, soft, clamp
STEEL = ('#3a3f47', '#6d747e', '#929ca5', '#cdd4da'); NAVY = ('#161d29', '#232d3c', '#2f3a4a', '#4c5a70'); MAIL = ('#17181b', '#26282c', '#383b40', '#565a61'); CH = {'Spine2': 1}
new = lambda b, n, slot: Worn(b, 'x', 'Steel ' + n, slot, 'steel', 9000, metal=STEEL)
Z = lambda b, m, f: (m, f)[b.k]
PL = dict(smooth=32); PEAK = lambda u: .45 + .75 * (1 - abs(2 * u - 1)); END = lambda u: 1.2 - .75 * u; MID = lambda s, t: soft((1 - abs(2 * s - 1)) / .45)      # rims: widest at the point, thin or gone at the ends

def chest_hull(b):
    """The trunk as the armor shapes it: fitted waist, full chest, then in to the neck along the shoulder slope."""
    if b.k == 0: r = [(1.02, .141, .121, .114, 2.2), (1.07, .135, .118, .106, 2.2), (1.14, .148, .130, .126, 2.3), (1.22, .172, .146, .168, 2.5), (1.29, .184, .148, .190, 2.6), (1.35, .186, .130, .190, 2.6), (1.40, .178, .098, .180, 2.5), (1.435, .152, .074, .164, 2.4), (1.465, .116, .062, .142, 2.2), (1.49, .098, .060, .126, 2.1)]
    else: r = [(1.06, .123, .105, .090, 2.15), (1.10, .113, .104, .078, 2.15), (1.15, .122, .115, .090, 2.2), (1.20, .142, .134, .118, 2.35), (1.245, .152, .140, .136, 2.45), (1.29, .156, .124, .140, 2.45), (1.335, .152, .088, .132, 2.4), (1.37, .130, .064, .120, 2.3), (1.40, .102, .062, .106, 2.2), (1.425, .086, .064, .096, 2.1)]
    H = Hull(r); H.keel = lambda a, h: .0145 * max(0, 1 - abs(a) / 13) + .010 * max(0, 1 - abs(180 - a) / 11); return H

def torso(b):
    it = new(b, 'Body Armor', 'torso'); shirt(it, ramp=MAIL, hem=.028, collar=.006); nape(it, b); H = chest_hull(b); f = (1., .88)[b.k]
    hem, tip, navy, top = Z(b, 1.034, 1.080), Z(b, 1.24, 1.22), Z(b, 1.17, 1.18), Z(b, 1.462, 1.396)
    WB = {'Spine1': 1}; rise = lambda a: navy + .100 * f * math.sin(math.radians(min(a, 180 - a))) ** .86
    for back in (0, 1):
        a = (lambda q: 180 - q) if back else (lambda q: q); vee = lambda c, rise: (lambda s: c + rise * math.sin(math.radians(s * 90)) ** .86); en = 88 if back else 92      # the front half laps over the back half
        # behind, the navy band runs down inside the waist plate, whose top edge turns in: when the chest leans forward the band slides out instead of tearing open
        def HB(q, h, o=0.): e = navy + .100 * f * abs(math.sin(math.radians(q))) ** .86; return H(q, e + (h - e) * .10 if h > e else h, o)
        plate(it, HB if back else H, a(0), a(en), vee(navy + .045 * f, .100 * f), hem, cols=(.10, .24, .38, .52, .66, .82), rows=(.17, .24, .35, .55, .78), off=lambda s, t, o=.0 if back else .003: o - .010 * soft((t - .86) / .14) - (.012 + .006 * (o > 0)) * (1 - soft((t - (.15 if o == 0 else .27)) / .10)), rim='', bevel='b', edges='br' if not back else 'b', bind=WB, center=True, name='waist', **PL)
        lo = .022 * f * back      # behind, the breastplate reaches lower, and under the navy band a steel plate slides out of the waist when the chest leans forward
        plate(it, H, a(0), a(en), vee(tip + .012 - lo, .100 * f), vee(navy - .002 * back, .100 * f), cols=(.10, .24, .42, .60, .80), rows=(), off=lambda s, t, back=back: .0016 - .0100 * t if back else .0050 + .0055 * t - .0070 * soft((s - .62) / .3), rim='', edges='', bind=CH, center=True, role='wrap', ramp=NAVY, name='band', **PL)
        if back: plate(it, H, a(0), a(en - 6), vee(navy + .004, .100 * f), vee(navy - .050 * f, .088 * f), cols=(.10, .24, .42, .60, .80), rows=(.5,), off=lambda s, t: -.0085 - .0190 * t, rim='', edges='', bind=CH, center=True, name='under_back', **PL)
        side = curve((0, 80), (.20, 67), (.48, 60), (.74, 66), (1, 88)) if not back else curve((0, 82), (.20, 70), (.48, 61), (.74, 68), (1, 88)); d0, d1 = ((.050, .024), (.016, .006))[back]
        plate(it, H, a(0), lambda t, s=side: a(s(t)), curve((0, top - d0 * f), (.5, top - d1 * f), (1, top)), vee(tip - lo, .092 * f), cols=(.12, .28, .46, .64, .82), rows=(.16, .34, .52, .70, .86), off=lambda s, t, back=back: .0078 + .010 * back * soft((s - .55) / .45) * soft((t - .12) / .2), rim='b', bevel='r', taper=END, edges='br', bind=CH, center=True, name='breast', rw=.0105, rise=.0034, **PL)
    sd = curve((0, 70), (.3, 60), (.7, 47), (1, 42)); sa = lambda s: mix(56, 126, s)      # a stepped side panel from front to back, its edges curving in to the belt
    plate(it, H, sd, lambda t: 180 - sd(t) - 2, lambda s: rise(mix(70, 108, s)) + .004, hem, cols=(.10, .24, .38, .5, .62, .76, .90), rows=(.12, .32, .55, .78), off=lambda s, t: .0035 + .0085 * soft(t / .16) - .017 * soft((t - .80) / .2), rim='lr', rw=.0062, rise=.0026, taper=lambda u: 1.2 - .5 * u, bevel='b', edges='lrb', bind=WB, name='waist_side', **PL)
    for z in (Z(b, 1.075, 1.108), Z(b, 1.125, 1.152)):      # two straps close the side under each arm
        plate(it, H, 72, 108, z + .010, z - .010, cols=(.25, .5, .75), rows=(), off=.0185, rim='', edges='tblr', lip=0, th=.007, bind=WB, role='wrap', ramp=NAVY, name='strap', smooth=50); p, q, n = H(80, z, .0205), H(82, z, .0205), H(80, z, .034); x = (q - p).normalized(); n = (n - p).normalized(); it.block(p, (.0085, .0035, .0135), (x, n, U), 'metal', .3, WB, True, name='buckle')
    gorget(it, b, f); shoulders(it, b, f)
    arm = Z(b, 1.30, 1.265); it.clear(A.covers(b, 'torso'), only=('shirt',)); under(it, 'shirt', H, hem - .09, hem - .012, lambda a, z: False, share=.70, wide=2., bind={'Hips': 1}); under(it, 'shirt', H, hem - .012, hem + .035, lambda a, z: False, share=.79, wide=2.); under(it, 'shirt', H, hem + .035, Z(b, 1.45, 1.385), lambda a, z: hem + .06 < z < navy - .03 or (z < Z(b, 1.43, 1.37) and (a < 20 or a > 140)), bind=(SB := lambda v: (lambda w: {'Spine': 1 - w, 'Spine2': w} if 0 < w < 1 else CH if w else WB)(soft((v.z - navy + .02) / .10))), share=.90)
    for p in it.parts:      # the shirt keeps clear of the plate that slides under the backplate
        if p['name'] == 'shirt':
            for i, v in enumerate(p['v']):
                if v.y > .02 and navy - .07 < v.z < tip + .11 * f and abs(v.x) < H.w(v.z): p['v'][i] = Vector((v.x * .92, v.y - .016, v.z))
    slim(it, b, 'shirt'); gore(it, b, H, SB, MAIL, navy + .07 * f, off=lambda s, t: -.022 + .017 * (1 - soft((s - .12) / .25)), keep_front=62, sink=.028); return it

def slim(it, b, name, pad=.0065):
    """The sleeve lies close to the forearm, so that it fits under the long gauntlet."""
    J, e = b.J['LeftForeArm'], b.E['LeftForeArm']; L = (e - J).length; Limb(b, ('LeftForeArm', 'LeftArm'), J, e - J, (1, 0, .3), [(h, pad) for h in (-.03, .02, .07, .12, .17, L - .01)]).tuck(it, name, .0, L + .03, 0., lambda v: v.x > b.J['LeftArm'].x + .03)
    J, e = b.J['LeftArm'], b.E['LeftArm']; L = (e - J).length; Limb(b, ('LeftForeArm', 'LeftArm', 'LeftShoulder'), J, e - J, (1, 0, .3), [(h, .003) for h in (.05, .09, .13, .17, L - .03)]).tuck(it, name, .035, L - .02, 0., lambda v: v.x > b.J['LeftArm'].x + .02)

def nape(it, b, up=.037):
    """Her mail collar stands a little higher behind, so that no skin shows under the helmet when she looks down."""
    if b.k == 0: return
    top = b.cut['neck'] + .006; y = b.J['Neck'].y
    for p in it.parts:
        if p['name'] != 'shirt': continue
        for v in p['v']:
            if abs(v.z - top) < .002 and v.y > y - .06: v.z += up * soft((v.y - y + .06) / .10); v.y += .002

def gorget(it, b, f):
    H = chest_hull(b); H.keel = lambda a, h: .010 * max(0, 1 - abs(a) / 16) + .006 * max(0, 1 - abs(180 - a) / 13); z0, v = Z(b, 1.480, 1.416), Z(b, 1.392, 1.342)
    plate(it, H, 0, 180, curve((0, z0 - .036 * f), (.25, z0 - .012 * f), (.5, z0), (1, z0 + .004)), curve((0, v), (.13, v + .022 * f), (.32, v + .050 * f), (.5, v + .058 * f), (.8, v + .052 * f), (1, v + .040 * f)), cols=(.09, .2, .32, .44, .56, .68, .80, .91), rows=(.5,), off=.0135, rim='', bevel='b', edges='b', bind=CH, center=True, name='gorget', **PL)
    if b.k == 0: r = [(1.42, .104, .078, .128, 2.1), (1.48, .099, .077, .124, 2.1), (1.525, .092, .074, .116, 2.1)]
    else: r = [(1.36, .092, .076, .100, 2.1), (1.415, .087, .074, .095, 2.1), (1.465, .080, .071, .088, 2.1)]
    N = Hull(r); N.keel = lambda a, h: .010 * max(0, 1 - abs(a) / 18); t = Z(b, 1.514, 1.452)
    plate(it, N, 0, 180, curve((0, t - (.064, .068)[b.k]), (.16, t - (.040, .044)[b.k]), (.42, t - .004), (1, t)), curve((0, t - .108 * f), (.3, t - .066 * f), (.6, t - .046 * f), (1, t - .046 * f)), cols=(.10, .22, .34, .46, .58, .70, .82, .92), rows=(), rim='tb', edges='t', lip=.036, bind=CH, center=True, name='gorget', rw=.0062, rise=.003, fill=('wrap', dict(ramp=NAVY)), **PL)

def shoulders(it, b, f):
    J = b.J; h, e = J['LeftArm'], b.E['LeftArm']; d = (e - h).normalized(); o = Vector((-d.z, 0, d.x)).normalized(); o = o if o.x > 0 else -o; q = lambda t, r: (h + (e - h) * t + o * r)
    r0 = (.088, .083)[b.k]; P = [*Z(b, [(.098, 1.446), (.128, 1.476), (.156, 1.468)], [(.080, 1.386), (.106, 1.413), (.130, 1.406)]), (h.x + .030 * f, h.z + .086 * f), (h.x + .066 * f, h.z + .062 * f)] + [(p.x, p.z) for p in (q(.16, r0 * 1.06), q(.40, r0), q(.62, r0 * .95), q(.80, r0 * .92))]
    g = (1., 1.)[b.k]; G = Sweep(P, ((0, .088 * g), (.25, .096 * g), (.5, .090 * g), (1, .072 * g)), ((0, .040 * f), (.12, .052 * f), (.30, .072 * f), (.5, .088 * f), (1, .078 * f)), ((0, h.y - .004), (.5, h.y - .006), (1, e.y + (h.y - e.y) * .3)))
    sw = lambda mid, end: curve((0, end), (.22, mix(end, mid, .52)), (.5, mid), (.78, mix(end, mid, .52)), (1, end)); C = (.10, .22, .36, .5, .64, .78, .90)
    plate(it, G, -50, 50, .12, .40, cols=(.3, .5, .7), rows=(.25, .6), off=lambda s, t: -.060 + .036 * soft(t / .3), rim='', edges='', bind={'LeftShoulder': 1}, role='wrap', ramp=MAIL, name='pad', smooth=60)      # mail under the cap
    for (n, w, a, z, bn) in ((2, 86, (.62, .42), (.955, .72), 'LeftArm'), (1, 88, (.47, .26), (.775, .55), 'LeftArm'), (0, 90, None, (.585, .34), 'LeftArm')):      # all three ride on the upper arm: with the cap on the shoulder bone, the second plate cut through it whenever the arm swung forward
        tp = sw(*a) if a else 0.; fl = lambda s, t, n=n: (.001, .007, .018 * soft(t / .22 + .15))[2 - n] * 1. + .010 * t * t - (.004 if n < 2 and t < .01 else 0)
        plate(it, G, -w if n else line((0, -46), (.18, -60), (.5, -w), (1, -w)), w if n else line((0, 46), (.18, 60), (.5, w), (1, w)), tp, sw(*z), cols=C, rows=(.17, .36, .66) if n == 0 else (.5,), off=fl, rim='b', bevel='tlr' if n == 0 else 'lr', edges='tblr' if n == 0 else 'blr', bind={bn: 1}, name='pauldron', rw=.0105 if n == 0 else .0058, rise=.0034 if n == 0 else .0026, taper=PEAK if n == 0 else None, fade=None if n == 0 else MID, inside=True, **PL)

def hands(b):
    it = new(b, 'Gauntlets', 'hands'); glove(it, b, MAIL); J, e = b.J['LeftForeArm'], b.E['LeftForeArm']; d = (e - J).normalized(); L = (e - J).length; B = {'LeftForeArm': 1}; f = (1., .9)[b.k]
    V = Limb(b, ('LeftForeArm',), J, d, (1, 0, .3), ((.012, .017, 2.2), (.05, .015, 2.25), (.10, .013, 2.3), (.15, .012, 2.3), (L - .02, .011, 2.2))); V.keel = lambda a, h: .0085 * max(0, 1 - abs(a) / 17)
    top = lambda s: (lambda a: -.030 + .082 * math.sin(math.radians(min(abs(a), 150) * .6)) ** 1.25)((s - .5) * 360); flare = lambda s, t: .015 * (1 - soft(t / .30)) * (.35 + .65 * math.cos(math.radians((s - .5) * 180))) + .004 * (1 - soft((t - .30) / .02)) * soft((t - .1) / .1)
    plate(it, V, -180, 180, top, L - .010, cols=(.06, .14, .22, .30, .38, .445, .5, .555, .62, .70, .78, .86, .94), rows=(.16, .28, .33, .62), rim='t', bevel='b', edges='tb', off=flare, bind=B, name='cuff', rw=.0095, rise=.0032, taper=PEAK, inside=True, **PL)
    W = [V(a, L - .012, .001) for a in range(0, 360, 30)]; roll(it, W, .0068, lambda p: p - (J + d * (p - J).dot(d)), B, n=5, name='wrist')
    p, x, n, u = hand_frame(b); hh, ht = b.J['LeftHand'], b.E['LeftHand']; hl = (ht - hh).length; hb = tuple(q for q in set(b.dom) if q.startswith('LeftHand') and 'Thumb' not in q); HB = {'LeftHand': 1}
    M = Limb(b, hb, hh, ht - hh, n, [(h * hl, .0085) for h in (.12, .4, .7, 1.)], second=(0, 1, 0), half=.012); M.keel = crease(20, .0045)      # angle 0 is the back of the hand, 90 the little finger side
    kn = lambda s: .012 * abs(math.sin(math.pi * 4 * s)) ** .7; C = (.125, .25, .375, .5, .625, .75, .875)
    plate(it, M, -66, 112, hl * .62, lambda s: hl * (.88 + .16 * math.sin(math.pi * clamp(s * .9 + .05))) + kn(s) * .5, cols=tuple(q / 16 for q in range(1, 16)), rows=(.5,), off=lambda s, t: .0005 + .002 * t, relief=lambda s, t: kn(s) * .32 * soft(t * 1.6), keep=True, rim='', bevel='blr', edges='blr', bind=HB, name='knuckles', lip=.010, smooth=36)
    plate(it, M, line((0, -58), (.4, -72), (1, -64)), line((0, 78), (.4, 112), (1, 114)), -.07 * hl, lambda s: hl * (.66 + .11 * math.sin(math.pi * s) ** .8), cols=(.13, .25, .37, .48, .62, .76, .88), rows=(.3, .65), off=lambda s, t: .0065 + .0015 * t, rim='b', bevel='lr', edges='blr', bind=HB, name='hand_plate', lip=.012, rw=.0055, rise=.0024, taper=PEAK, **PL); it.clear(A.covers(b, 'hands'), .002, only=('glove',)); M.tuck(it, 'glove', -.05 * hl, .98 * hl, .0045, lambda u: (u - hh).dot(n) > .0)
    for g in it.parts:
        if g['name'] == 'glove': g.setdefault('over', {}).update({j: {('Left' if v.x > 0 else 'Right') + 'Hand': 1} for j, v in enumerate(g['v']) for q in [Vector((abs(v.x), v.y, v.z)) - hh] if -.02 * hl < q.dot((ht - hh).normalized()) < .97 * hl and q.dot(n) > .008})
    V.tuck(it, 'glove', .0, L - .004, .004); fingers(it, b); return it

def fingers(it, b):
    """Three plates over the back of the fingers and two round the thumb. Each lies on one finger bone and slides under the plate before it, so the fist still closes."""
    BO = ['LeftHandIndex%d' % i for i in (1, 2, 3)]; Y = [v.y for v, k in zip(b.V, b.dom) if k in BO]; y0, y1 = min(Y), max(Y); yc, hw = (y0 + y1) / 2, (y1 - y0) / 2; P = [b.J[q] for q in BO] + [b.E[BO[2]]]; back = [b.J['LeftHand']] + P
    kn = lambda s: abs(math.sin(math.pi * 4 * s)) ** .6; ln = lambda s: curve((.0, .0050), (.23, .0050), (.27, .0), (.48, .0), (.52, .0030), (.73, .0030), (.77, .0130), (1., .0130))(clamp(s))      # how much shorter than the middle finger each one is, from the index side; the divisions stay at quarters
    for i, (lo, hi) in enumerate(((-.004, .006), (-.009, .005), (-.009, .012))):
        o = P[i]; d = P[i + 1] - o; d.y = 0; L = d.length; d.normalize(); n = Vector((-d.z, 0, d.x)); n = n if n.x - n.z > 0 else -n
        q = [v - o for v, k in zip(b.V, b.dom) if k in BO and -.006 < (v - o).dot(d) < L + (.006 if i < 2 else .03)]; r = sorted(p.dot(n) for p in q)[int(len(q) * .97)] + (.0050, .0040, .0030)[i]; end = max(p.dot(d) for p in q) if i == 2 else L
        def F(a, h, off=0., o=o, d=d, n=n, r=r, i=i): return Vector((o.x, yc, o.z)) + d * h + n * (r + off - .017 * abs(a) ** 3.2 - (.012 * soft((h - end + .012) / .02) if i == 2 else 0)) + Vector((0, 1, 0)) * a * (hw + .0035 + off)
        plate(it, F, -1., 1., lo, lambda s, i=i, e=end + (hi if i < 2 else -.002): e + .0045 * kn(s) * (i < 2) - ln(s) * (.35, .6, 1.)[i] + .0030 * kn(s) * (i == 2), cols=tuple(k / 16 for k in range(1, 16)), rows=(.55,), off=lambda s, t: .0002 + .0016 * t, relief=lambda s, t: .0034 * (kn(s) - .5), keep=True, rim='', bevel='blr', edges='blr', bind={BO[i]: 1}, name='finger', lip=.008, th=.0035, smooth=36)
        for g in it.parts:      # the glove stays inside the plates
            if g['name'] != 'glove': continue
            for j, v in enumerate(g['v']):
                sg = 1 if v.x >= 0 else -1; u = Vector((abs(v.x), v.y, v.z)); h = (u - o).dot(d); a = clamp((v.y - yc) / hw, -1., 1.)
                if not -.008 < h < end + .012 or b.J['LeftHand'].z - .055 < v.z: continue
                e = (u - o).dot(n) - (r - .0110 - .017 * abs(a) ** 3.2 - (.012 * soft((h - end + .012) / .02) if i == 2 else 0))
                if -.004 < e < .03 and h > -.003: g.setdefault('over', {})[j] = {BO[i].replace('Left', 'Left' if sg > 0 else 'Right'): 1}
                if i == 2 and h > (tp := end - .006 - ln((a + 1) / 2)): u = u - d * (h - tp); g['v'][j] = Vector((u.x * sg, u.y, u.z))
                if 0 < e < .03: u = u - n * e; g['v'][j] = Vector((u.x * sg, u.y, u.z))
    A1, A2 = 'LeftHandThumb1', 'LeftHandThumb2'; o, e = b.J[A1], b.E[A1]; d = (e - o).normalized(); T = (A1, A2); hh = [(v - o).dot(d) for v, k in zip(b.V, b.dom) if k in T]; h0, h1 = min(hh), max(hh); m = (e - o).length
    R = Limb(b, T, o, d, (.5, -1, 0), [(h0 + (h1 - h0) * q, c) for q, c in ((.22, .0060), (.45, .0055), (.68, .0050), (.88, .0045))], half=.008); lx = lambda q: h0 + (h1 - h0) * q; R.tuck(it, 'glove', lx(.0), lx(1.1), .0060, lambda u: (u - o - d * (u - o).dot(d)).length < .034)
    for g in it.parts:
        if g['name'] == 'glove':
            for j, v in enumerate(g['v']):      # the thumb tip ends inside its plate
                u = Vector((abs(v.x), v.y, v.z)); h = (u - o).dot(d)
                if lx(.10) < h < lx(1.1) and (u - o - d * h).length < .034: g.setdefault('over', {})[j] = {(A1 if h < m else A2).replace('Left', 'Left' if v.x > 0 else 'Right'): 1}
                if lx(.86) < h < lx(1.1) and (u - o - d * h).length < .034: u = u - d * (h - lx(.86)); g['v'][j] = Vector((math.copysign(u.x, v.x), u.y, u.z))
    plate(it, R, -118, 118, lx(.04), lambda s: m + .004 + .004 * math.sin(math.pi * s), cols=(.12, .26, .4, .5, .6, .74, .88), rows=(.5,), off=lambda s, t: .0022 + .001 * t, relief=lambda s, t: .003 * max(0, 1 - abs(s - .5) / .14), keep=True, rim='', bevel='tblr', edges='tblr', bind={A1: 1}, name='thumb', lip=.008, th=.0035, smooth=40)
    plate(it, R, -112, 112, m - .008, lx(1.04), cols=(.12, .26, .4, .5, .6, .74, .88), rows=(.4, .62, .82), off=lambda s, t: .0006 - .0095 * clamp((t - .55) / .45) ** 2, relief=lambda s, t: .0025 * max(0, 1 - abs(s - .5) / .14) * (1 - t), keep=True, rim='', bevel='blr', edges='blr', bind={A2: 1}, name='thumb', lip=.008, th=.0035, smooth=40)

import os; TAIL = float(os.environ.get('STEEL_TAIL', 0))
def hip_hull(b):
    if b.k == 0: r = [(.58, .238, .150, .196, 2.3), (.66, .238, .150, .196, 2.3), (.74, .230, .148, .194, 2.3), (.83, .213, .142, .186, 2.3), (.91, .190, .133, .170, 2.3), (.97, .160, .126, .144, 2.3), (1.02, .146, .123, .121, 2.2), (1.06, .140, .121, .112, 2.2)]
    else: r = [(.60, .236, .142, .188, 2.2), (.69, .236, .142, .188, 2.2), (.77, .229, .138, .186, 2.2), (.86, .211, .128, .176, 2.2), (.95, .182, .114, .158, 2.2), (1.01, .146, .108, .122, 2.2), (1.06, .127, .109, .095, 2.2), (1.10, .118, .107, .084, 2.15)]
    return Hull(r)

def legs(b, tail=TAIL):      # tail=.08 is the shorter rear plate, kept for comparison
    it = new(b, 'Leg Armor', 'legs'); trousers(it, low=-.004, ramp=MAIL); H = hip_hull(b); f = (1., .97)[b.k]; HP, TH, KN = {'Hips': 1}, {'LeftUpLeg': 1}, {'LeftLeg': 1}; belt = Z(b, 1.040, 1.088); bb = Z(b, .990, 1.040); BT = lambda v: (lambda w: {'Spine': w, 'Hips': 1 - w} if 0 < w < 1 else {'Spine': 1} if w else HP)(1 - soft((v.y + .03) / .12))      # the front of the belt leans with the waist plate, the back stays on the hips
    # belt and buckle
    plate(it, H, 0, 180, belt, bb, cols=(.12, .26, .38, .5, .62, .74, .88), rows=(.5,), off=lambda s, t: .0105 + .0045 * t, relief=lambda s, t: .002, rim='', edges='tb', lip=.012, th=.006, bind=BT, center=True, role='wrap', ramp=NAVY, name='belt', smooth=50)
    zc = (belt + bb) / 2; y = H(0, zc, .0155).y; w, h, t = .036, .0285, .0078
    for x0, x1, z0, z1 in ((-w, w, h - t, h), (-w, w, -h, -h + t), (-w, -w + t, -h + t, h - t), (w - t, w, -h + t, h - t)): it.block(((x0 + x1) / 2, y - .002, zc + (z0 + z1) / 2), ((x1 - x0) / 2, .0055, (z1 - z0) / 2), None, 'metal', .3, {'Spine': 1}, False, name='buckle')
    it.block((0, y - .004, zc), (.030, .0045, .0032), None, 'metal', .3, {'Spine': 1}, False, name='buckle')
    # mail tab in front and flap behind: two halves, each with its own thigh
    k = dict(role='wrap', ramp=MAIL, rim='', bind=TH, name='mail'); k['bind'] = lambda v: (lambda w: {'LeftUpLeg': w, 'RightUpLeg': 1 - w})(clamp(.5 + v.x / .16)); plate(it, H, -1.5, 27, bb + .004, line((0, Z(b, .682, .712)), (.06, Z(b, .682, .712)), (1, Z(b, .722, .750))), cols=(.06, .5), rows=(.2, .45, .72), off=-.016, edges='br', lip=.012, **k)
    k['bind'] = lambda v: (lambda w: {'LeftUpLeg' if v.x > 0 else 'RightUpLeg': w, 'Hips': 1 - w})(max(.02, .4 * clamp((bb - .05 - v.z) / .20))); plate(it, H, 181, 152, bb - .05, line((0, Z(b, .700, .728)), (1, Z(b, .735, .762))), cols=(.5,), rows=(.25, .5, .75), off=lambda s, t: -.022 - .012 * t, edges='br', lip=.012, **k)
    # navy panels with a steel border
    N = dict(rw=.0105, rise=.0032, bind=TH, name='panel', fill=('wrap', dict(ramp=NAVY)), **PL)
    plate(it, H, line((0, 15), (1, 23)), line((0, 52), (1, 60)), curve((0, bb), (.33, bb - .006), (1, bb - .046)), line((0, Z(b, .612, .632)), (1, Z(b, .682, .702))), cols=(.33, .66), rows=(.14, .27, .5, .75), off=lambda s, t: -.003 - .026 * (1 - soft(t / .27)) * soft((s - .25) / .5), rim='lbr', edges='lbr', **N)
    plate(it, H, 116, line((0, 142), (1, 150)), bb - .095, line((0, Z(b, .602, .614)), (1, Z(b, .668, .690))), cols=(.33, .66), rows=(.2, .45, .7), off=lambda s, t: -.004 - .034 * (1 - soft(t / .45)), rim='lbr', edges='lbr', **N)
    # three slanted rows on each side: the first on the hips, the others with the thigh
    out = Z(b, (.905, .822, .735), (.945, .855, .765)); C = (.10, .22, .34, .46, .58, .72, .86); z0, z1, z2 = out
    l0 = curve((20, bb - .004), (34, z0 + .046), (52, z0 + .016), (80, z0), (118, z0 + .012), (150, z0 + .046)); l1 = curve((26, l0(26)), (42, z1 + .052), (60, z1 + .017), (82, z1), (106, z1 + .008), (124, z1 + .022)); l2 = curve((33, l1(33)), (48, z2 + .050), (64, z2 + .017), (82, z2), (104, z2 + .008), (120, z2 + .024))
    for i, (lo, over, a0, a1) in ((2, (l2, l1, 33, 120)), (1, (l1, l0, 26, 124)), (0, (l0, None, 20, 153))):      # every row starts under the row above and sweeps down from the panel's edge
        g = lambda s: mix(a0, a1, s)
        plate(it, H, a0, a1, (lambda s: min(bb - .006, over(g(s)) + .018)) if over else bb + .028, lambda s: lo(g(s)) - .001, cols=C, rows=(.4, .72), off=lambda s, t, i=i: .0005 + (.0035 * (2 - i) - .033 * (1 - soft(t / .42)) * soft((g(s) - 18) / 16) if i else -.002 + .0270 * soft((t - .27) / .33)) + .011 * t ** 1.6, rim='b', bevel='lr', edges='lbr', fade=lambda s, t: .25 + .75 * MID(s, t), bind=(HP, {'LeftUpLeg': .62, 'Hips': .38}, TH)[i], name='tasset', rw=.0060, rise=.0028, lip=.03, **PL)
    # full rear: a wide ridged plate, then a pointed tail plate below it, both on the hips
    R = hip_hull(b); rk = crease(9, .0135, 180); R.keel = lambda a, h: rk(a, h) * clamp((bb - .004 - h) / .03); zt = Z(b, .902, .942); tip = Z(b, .690, .720) + tail
    plate(it, R, 180, line((0, 152), (1, 154)), zt + .03, line((0, tip), (1, tip + .046)), cols=(.24, .62), rows=(.35, .7), off=lambda s, t: .012 + .016 * t, rim='b', bevel='r', edges='br', bind=HP, center=True, name='tail', rw=.0060, rise=.0027, lip=.03, **PL)
    plate(it, R, 180, 104, bb + .028, lambda s: zt - (zt - out[1] - .012) * math.sin(math.radians(s * 76)) ** 1.1, cols=(.12, .3, .48, .66, .84), rows=(.35, .7), off=lambda s, t: -.002 + .0295 * soft((t - .25) / .33) + .010 * t ** 1.6, rim='b', bevel='r', edges='br', bind=HP, center=True, name='rear', rw=.0060, rise=.0027, lip=.03, **PL)
    knees(it, b, f)
    for p in it.parts:
        if p['name'] == 'trousers': p.setdefault('over', {}).update({i: HP for i, v in enumerate(p['v']) if v.y > .045 and v.z > Z(b, .86, .885)})      # the seat stays behind the rear plate
    it.clear(A.covers(b, 'legs'), only=('trousers',)); under(it, 'trousers', H, Z(b, .80, .82), 1.2, lambda a, z: False, share=.84, wide=1.5); under(it, 'trousers', H, bb - .004, 1.2, lambda a, z: False, share=.80, wide=1.5, bind=HP); under(it, 'trousers', H, Z(b, .89, .93), bb - .004, lambda a, z: False, share=.74, wide=1.5, bind=HP); it.shin.tuck(it, 'trousers', .050, .60, .019); it.kneecap.tuck(it, 'trousers', -.06, .07, .013); return it

def knees(it, b, f):
    J, hip, ank = b.J['LeftLeg'], b.J['LeftUpLeg'], b.J['LeftFoot']; up = (J - hip).normalized(); dn = (ank - J).normalized(); BO = ('LeftUpLeg', 'LeftLeg'); TH, KN = {'LeftUpLeg': 1}, {'LeftLeg': 1}; F, O = (0, -1, 0), (1, 0, 0)
    K = Limb(b, BO, J, up, F, ((-.12, .012, 2.1), (-.09, .013, 2.1), (-.07, .013, 2.1), (-.03, .016, 2.1), (.0, .018, 2.1), (.03, .018, 2.1)), O); hz = lambda z: J.z - z; zt, zb, zs = Z(b, .608, .620), Z(b, .470, .482), Z(b, .546, .558)
    zt, zb, zs = Z(b, .604, .616), Z(b, .424, .436), Z(b, .528, .540)
    pyr = lambda s, t: .030 * max(0, min(1 - abs(s - .5) / .5, 1 - abs(t - .5) / .5))
    plate(it, K, line((0, -58), (.5, -74), (1, -40)), line((0, 58), (.5, 74), (1, 40)), line((0, hz(zs + .034)), (.5, hz(zt)), (1, hz(zs + .034))), line((0, hz(zs - .062)), (.5, hz(zb)), (1, hz(zs - .062))), cols=(.5,), rows=(.5,), off=lambda s, t: .006 + .011 * soft((t - .5) / .5), relief=pyr, rim='tblr', edges='tblr', bind=KN, name='knee', rw=.0085, rise=.0045, lip=.02, smooth=16)
    plate(it, K, 60, 300, hz(zs + .012), hz(zs - .020), cols=(.14, .32, .5, .68, .86), rows=(), off=-.004, rim='', edges='tb', lip=.006, bind=TH, role='wrap', ramp=NAVY, name='strap', smooth=60)
    L = (ank - J).length; G = Limb(b, ('LeftLeg',), J, dn, F, ((.045, .013, 2.2), (.09, .013, 2.25), (.15, .012, 2.25), (.22, .011, 2.25), (.29, .011, 2.2), (L - .085, .012, 2.2)), O, half=.024); hs = lambda z: J.z - z; G.keel = crease(17, .0105); v, sd, bt = hs(Z(b, .446, .458)), hs(Z(b, .486, .498)), hs(Z(b, .158, .156))
    fl = lambda s, t: .0045 + .008 * (1 - soft(t / .16)); C2 = Limb(b, ('LeftLeg',), J, dn, F, ((.045, .010, 2.2), (.09, .010, 2.25), (.15, .010, 2.25), (.22, .009, 2.25), (.29, .009, 2.2), (L - .085, .010, 2.2)), O, half=.024); C2.keel = crease(14, .007, 180)
    it.shin, it.kneecap = C2, K
    plate(it, C2, 82, 278, curve((0, sd + .020), (.25, sd + .010), (.5, sd - .006), (.75, sd + .010), (1, sd + .020)), bt, cols=(.14, .28, .42, .5, .58, .72, .86), rows=(.12, .24, .5, .75), off=lambda s, t: .005 * (1 - soft(t / .2)), rim='', bevel='t', edges='tb', lip=.06, bind=KN, name='calf', **PL)
    plate(it, G, -104, 104, line((0, sd + .012), (.10, sd), (.5, v), (.90, sd), (1, sd + .012)), bt, cols=(.12, .26, .39, .455, .5, .545, .61, .74, .88), rows=(.10, .20, .42, .68), off=fl, rim='t', bevel='lr', edges='tblr', bind=KN, name='greave', rw=.0060, rise=.0028, lip=.06, **PL)


def slender(it, F, d1, zt, side=(.90, .80, .57), long=.016, flat=.86):
    """The body's foot is short and as broad as a slipper. The boot hides it, so the whole boot is drawn in at the sides, more toward the toe, and made a little longer and flatter."""
    D, W, d0 = F.D, F.W, F.d0; mid = None; ball = d1 - .085; K = curve((d0 + .06, side[0]), (ball, side[1]), (d1 + .01, side[2]))
    q = [Vector((abs(v.x), v.y, v.z)) for p in it.parts if p['name'] == 'sole' for v in p['v']]; w = [v.dot(W) for v in q]; far = [v.dot(W) for v in q if v.dot(D) > d1 - .02]; near = [v.dot(W) for v in q if v.dot(D) < d0 + .05]; ax = line((d0, (min(near) + max(near)) / 2), (d1, (min(far) + max(far)) / 2))
    for p in it.parts:
        for i, v in enumerate(p['v']):
            m = 1 - soft((v.z - zt + .030) / .045)
            if m <= 0: continue
            sg = 1 if v.x >= 0 else -1; u = Vector((abs(v.x), v.y, v.z)); d, c = u.dot(D), u.dot(W); t = soft((d - d0 - .13) / (d1 - d0 - .13)); u = u + W * (ax(d) - c) * (1 - K(d)) * m + D * long * t * m; u.z = v.z * mix(1, mix(1, flat, soft((v.z - .02) / .03)), t); p['v'][i] = Vector((u.x * sg, u.y, u.z))

def feet(b):
    it = new(b, 'Boots', 'feet'); f = (1., .94)[b.k]; ank, J = b.J['LeftFoot'], b.J['LeftLeg']; dn = (ank - J).normalized(); L = (ank - J).length; FT, TO = {'LeftFoot': 1}, {'LeftToeBase': 1}; top = Z(b, .176, .174)
    F, Q, hq, arch0 = shoe(it, b, MAIL, ('#100d0b', '#241b14', '#3a2b1f', '#5a4532'), top, finish=True, snug=.004, grow=.0105, nose=True); D, d0, d1 = F.D, F.d0, F.d1; toe = d1 - .078 * f; mid = toe - .056 * f; kd = line((d0 + .09, .004), (d0 + .15, .010), (d1 - .03, .010), (d1 + .012, .006))
    def arch(a, d, o=0.): p = arch0(a, d, o + .0085); p.z = max(p.z, .0172) + kd(d) * max(0, 1 - abs(a) / 26); return p
    # the plates follow the sheet: a long toe plate, three narrow bands up the instep, a deep heel plate, and two stacked bands round the ankle
    vee = lambda c, k: (lambda s: c - k * abs(2 * s - 1) ** 1.2); C = (.10, .20, .30, .40, .46, .5, .54, .60, .70, .80, .90); dt = [toe + .010, toe - .026 * f, toe - .062 * f, d0 + .094 * f]
    plate(it, arch, -118, 118, toe - .014, d1 + .010, cols=C, rows=(.20, .40, .58, .74, .86, .95), off=lambda s, t: -(.0065 + .0095 * soft((abs(2 * s - 1) - .45) / .35)) * (1 - soft(t / .40)), rim='', edges='lr', bevel='', bind=TO, name='toe', lip=.012, smooth=54); nose = [arch(a, d1 + .010) for a in [-118 + 236 * c for c in (0,) + C + (1,)]]; it.put(nose, [list(range(13))], 'metal', TO, lambda p: D, True, tone=[.04], closed=False, name='toe', smooth=54)
    for i in (0, 1, 2):
        plate(it, arch, -118 + i, 118 - i, dt[i + 1] - (.014 if i < 2 else 0), vee(dt[i] + .008, .011), cols=C, rows=(.5,), off=lambda s, t, i=i: (.0058 + .0036 * i + .0022 * t) * (1 - .3 * soft((abs(2 * s - 1) - .62) / .3)), rim='b', bevel='lr' + 't' * (i == 2), edges='blr' + 't' * (i == 2), bind=FT, name='lame', inside=True, rw=.0050, rise=.0016, taper=PEAK, **PL)
    zt = Z(b, .104, .100); zh = zt + .026; hl = lambda s: hq(zh - .012 * abs(2 * s - 1) ** 1.8)      # heel plate, forward under the instep bands
    plate(it, Q, line((0, 46), (.5, 20), (1, 14)), line((0, 314), (.5, 340), (1, 346)), hl, hq(.012), cols=(.10, .22, .34, .45, .5, .55, .66, .78, .90), rows=(.2, .4, .75), off=lambda s, t: .0046 - .0022 * (1 - soft(t / .34)), relief=lambda s, t: .005 * max(0, 1 - abs(s - .5) / .12) * soft(t / .3), keep=True, rim='t', bevel='lr', edges='tlr', bind=FT, name='heel', lip=.014, rw=.0055, rise=.0020, smooth=40)
    N = Limb(b, ('LeftLeg', 'LeftFoot'), J, dn, (0, -1, 0), [(L - .10, .0150), (L - .06, .0150), (L - .03, .0155)], second=(1, 0, 0), pick=lambda v: v.z > .085); N.keel = crease(20, .009); hz = lambda z: (J.z - z) / -dn.z; AC = (.05, .11, .18, .25, .32, .41, .5, .59, .68, .75, .82, .89, .95); up = Z(b, 0, -.002)
    pt = lambda z, k: line((0, hz(z + up + k)), (.16, hz(z + up)), (.5, hz(z + up + k * .3)), (.84, hz(z + up)), (1, hz(z + up + k)))      # a band whose edge rises to a point in front
    side = lambda s: .019 * max(0, 1 - min(abs(s - .25), abs(s - .75)) / .11); lowb = pt(.119, .020)      # over each ankle bone the lower band drops to a point
    plate(it, N, 0, 360, pt(.150, .010), lambda s: lowb(s) + side(s), cols=AC, rows=(), off=lambda s, t: -.0010 + .0135 * t, rim='b', bevel='', edges='b', bind={'LeftLeg': 1}, name='ankle', lip=.012, rw=.0055, rise=.0020, **PL)
    plate(it, N, 0, 360, pt(.170, .016), pt(.140, .012), cols=AC, rows=(), off=lambda s, t: .0070 + .0025 * t, rim='b', bevel='t', edges='tb', bind={'LeftLeg': 1}, name='ankle', lip=.012, rw=.0055, rise=.0022, **PL)
    # the mail shoe moves with the foot up to the heel plate's top edge, then blends into the shin; mail that a plate always covers is left out
    for p in it.parts:
        if p['name'] == 'sole': p.setdefault('over', {}).update({i: {('Left' if v.x > 0 else 'Right') + 'Foot': 1} for i, v in enumerate(p['v']) if Vector((abs(v.x), v.y, v.z)).dot(D) < d0 + .10})
        if p['role'] != 'wrap' or p['name'] not in ('toe', 'vamp', 'quarter'): continue
        LR = 'Left' if sum(v.x for v in p['v']) > 0 else 'Right'; w = lambda v: soft((v.z - zt - .008) / (top - zt - .010))
        if p['name'] == 'quarter': p.setdefault('over', {}).update({i: {LR + 'Foot': 1 - w(v), LR + 'Leg': w(v)} if 0 < w(v) < 1 else {LR + ('Leg' if w(v) else 'Foot'): 1} for i, v in enumerate(p['v'])})
        far = lambda v: Vector((abs(v.x), v.y, v.z)).dot(D); back = lambda v: v.z < zt - .012 and far(v) < d0 + .115 * f
        hid = lambda q: p['name'] == 'toe' or (p['name'] == 'vamp' and all(far(p['v'][x]) > d0 + .125 * f or (p['v'][x].z < zt - .002 and far(p['v'][x]) > d0 + .025 * f) for x in q)) or (p['name'] == 'quarter' and all(back(p['v'][x]) for x in q))
        keep = [i for i, q in enumerate(p['f']) if not hid(q)]; p['tone'] = [p['tone'][i] for i in keep]; p['f'] = [p['f'][i] for i in keep]
    it.parts = [p for p in it.parts if p['f']]; slender(it, F, d1, zt); return it

def head(b):
    it = new(b, 'Helmet', 'head'); H = Head(b, .010); f = (1., .95)[b.k]; HD = {'Head': 1}; q = lambda m, f_: Z(b, m, f_); ap = q(1.752, 1.712); eye = q(1.590, 1.550); chin = q(1.480, 1.432); rx, rf, rb, cy = H.rx, H.ry, H.ry, H.cy; top = H.top
    fr = lambda x, y, h: Vector((x, cy - y, h)); z0 = eye + .045; D = ap - .021; dome = [(z0 + (D - z0) * u, q_, q_ * 1.03, q_ * 1.03, 2.2 - .2 * u) for u in (.0, .25, .45, .63, .78, .89, .96) for q_ in [math.sqrt(1 - u * u)]]
    r = sorted([(chin, .70, .86, .70, 2.1), (chin + .035, .83, .96, .86, 2.15), (eye - .03, .95, 1.03, .98, 2.2), (eye, 1.0, 1.05, 1.02, 2.2), (D + .002, .15, .16, .20, 2.), (D + .009, .07, .08, .10, 2.), (ap, .001, .001, .001, 2.)] + dome)
    S = Hull([(z, w * rx, a * rf, c * rb, k) for z, w, a, c, k in r], fr); S.keel = lambda a, h: (.015 * max(0, 1 - abs(a) / 13) + .014 * max(0, 1 - abs(180 - a) / 12)) * clamp((ap - h) / .05)
    bz = curve((0, eye + .010), (55, eye + .030), (80, eye + .034), (100, eye + .010), (180, eye - .020)); A2 = lambda s: 180 * s; J = b.J; C = (.045, .10, .18, .28, .38, .49, .60, .71, .82, .915, .962)
    plate(it, S, 0, 180, ap, lambda s: bz(180 * s), cols=C, rows=(.07, .125, .16, .22, .32, .46, .64, .82), off=.002, rim='', edges='', bind=HD, center=True, name='skull', smooth=30)
    close_crown(it, 'skull', Vector((0, cy, ap)), .0045, k=.12)
    plate(it, S, 0, 82, lambda s: bz(82 * s) + (.024 - .012 * s) * f, lambda s: bz(82 * s) - .002, cols=(.10, .28, .5, .75), rows=(), off=.0085, rim='', bevel='tbr', edges='tbr', lip=.008, bind=HD, center=True, name='brow', smooth=28)
    slit = lambda s: bz(82 * s) - .022 * f + .004 * s; plate(it, S, 0, 78, lambda s: bz(78 * s) + .006, lambda s: slit(s) - .045, cols=(.3, .65), rows=(.4,), off=-.0045, rim='', edges='', bind=HD, center=True, name='slit', role='dark', ramp=('#060607', '#0b0c0e', '#121317', '#1b1d22'), smooth=50)
    VS = Hull([(z, w * rx * (.80 if z < chin + .01 else .90 if z < chin + .04 else 1), a * rf, c * rb, k) for z, w, a, c, k in r], fr)
    facet = lambda s, t: .030 * max(0, 1 - s / .46) - .006 * soft((s - .46) / .3) * t      # a strong ridge between two flat planes, then a cheek plane that turns back
    plate(it, VS, 0, line((0, 60), (.55, 54), (1, 46)), slit, lambda s: chin + (.008, .026)[b.k] + (.036, .020)[b.k] * s ** 1.2, cols=(.23, .46, .72), rows=(.35, .7), off=lambda s, t: .0085 + .004 * s, relief=facet, keep=True, rim='', bevel='tbr', edges='tbr', bind=HD, center=True, name='face', inside=True, smooth=17)
    plate(it, S, line((0, 54), (.6, 46), (1, 36)), line((0, 112), (1, 104)), curve((0, slit(.70) + .000), (.45, eye + .026), (1, eye + .012)), curve((0, chin + .036), (.5, chin + .022), (1, chin + .036)), cols=(.25, .5, .75), rows=(.35, .62, .82), off=lambda s, t: .0030 + .016 * soft((t - .62) / .38) * soft((s - .12) / .4), rim='', bevel='tbr', edges='tblr', bind=HD, name='cheek', lip=.02, **PL)
    c = S(88, eye + .030, .0035); disc(it, c, (c - Vector((0, cy, c.z))).normalized(), .019 * f, dish=.004, rim=.005, bind=HD, name='boss', n=12)
    plate(it, S, 180, 98, lambda s: bz(180 - 82 * s) + .012, curve((0, chin + (.026, .010)[b.k]), (.45, chin + (.029, .014)[b.k]), (1, chin + .038)), cols=(.10, .25, .45, .65, .85), rows=(.3, .55, .8), off=lambda s, t: .0055 + .034 * f * soft((t - .30) / .70) ** 1.1, rim='', bevel='tbr', edges='tbr', bind=HD, center=True, name='neck_guard', lip=.03, **PL)
    z1, z0 = chin + .070, q(1.452, 1.398); wn = (.088, .076)[b.k]; N = Hull([(z0, wn * 1.06, .068 * f, (.114, .104)[b.k], 2.1), (chin, wn, .074 * f, (.108, .098)[b.k], 2.1)])
    zi = chin + .030; chn = lambda a, z: .016 * b.k * soft(1 - abs(a) / 45) * soft((z - chin + .025) / .02); drape = lambda a, z, o=0.: N(a, z, o + chn(a, z)).lerp(S(a, z, o - .0065), soft((z - chin + .004) / (zi - chin + .004)))
    plate(it, drape, 0, 180, z1, curve((0, z0), (.32, z0 + .006), (.52, mix(z0, chin, .8)), (.70, chin + (.020, .005)[b.k]), (1, chin + (.022, .007)[b.k])), cols=(.08, .18, .30, .42, .55, .68, .84), rows=(.27, .44, .58, .76), off=0., rim='', bevel='b', edges='b', th=.005, lip=.01, bind=lambda v: (lambda w: {'Head': w, 'Neck': 1 - w} if w > 0 else {'Neck': 1})(clamp((v.z - chin + .01) / .04)), center=True, role='wrap', ramp=MAIL, name='aventail', smooth=60)
    return it

A.SETS['steel'] = dict(torso=torso, hands=hands, legs=legs, feet=feet, head=head)
