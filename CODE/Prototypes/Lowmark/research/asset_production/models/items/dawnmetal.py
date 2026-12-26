# Dawnmetal: long smooth plates ending in points; one arc over the helmet, over the shoulders and down to a point on the chest (concepts/sheets/dawnmetal_armor.png, revision 2).
from heavy import *
DUSK = ('#262c3a', '#404860', '#56607a', '#8992aa'); PALE = ('#c9b98c', '#efe3bd', '#fff6dc', '#fffdf2')
new = lambda b, n, slot, t: Worn(b, 'x', 'Dawnmetal ' + n, slot, 'dawnmetal', t)

def torso(b):
    it = new(b, 'Body Armor', 'torso', 3500); s = Body(it, b, DUSK, .046, (.012, .014, .016, .017, .014), (2.5, 2.6, 2.9, 3.6, 4.), smooth=75, sleeve=2.2, tone=(-.08, -.03, .02, .05, .02, .06, .06)); f = s.f; w0, z = s.w0, s.arm
    R = [s.W(w0 + d, o) for d, o in ((.056, .0165), (.018, .0190), (-.044, .0215))]; top = lambda p: math.cos(math.atan2(p.x, abs(p.y - .03))) ** 4; R[0] = [p + U * .026 * top(p) for p in R[0]]; it.grid(R, 'metal', ax0, s.sp, True, .006, False, tone=flat([.04, -.02], len(R[0])), name='lame', smooth=70)
    x = (.118, .098)[b.k]; tip = w0 + (.100, .098)[b.k]; q = bez([Vector((x, z + .010)), Vector((x * .92, z - .075 * f)), Vector((x * .42, tip + .040)), Vector((0, tip))]); P = [q(i / 7) for i in range(8)]
    for o, w, w1, r, h, nm in ((0, .0105, .0060, None, .0075, 'arc'), (.0165, .0022, .0018, PALE, .0015, 'arc_line')): ribbon(it, s.land, [Vector((max(0, p.x - o * (1 - i / 7 * .4)), p.y + o * i / 7 * .75)) for i, p in enumerate(P)], w, 'metal' if r is None else 'accent', s.sp, .004 if r is None else .0025, True, nm, 8, .004 if r is None else 0, w1, h, smooth=60, tone=.14, **({} if r is None else dict(ramp=r)))
    mt = onto(it, 'breast', 'yoke'); it.grid([[mt(x * w * k, z + d * f, o) for k in (-1, -.72, -.4, 0, .4, .72, 1)] for d, w, o in ((.066, .74, .0060), (.040, 1.10, .0095), (.004, 1.30, .0110))], 'metal', lambda p: Vector((p.x * .3, p.y, .02)), s.sp, False, .008, False, tone=[.10] * 6 + [.04] * 6, name='mantle', smooth=60)
    round_cap(it, b, ((-.92, .046, .004, .92), (-.25, .066, -.014, 1.0), (.45, .058, -.018, .96), (1.05, .030, -.020, .74), (1.55, -.002, -.018, .40), (1.86, -.016, -.022, .08)), sq=2., smooth=75, tone=[t for t in (.02, .05, .08, .12, .16) for _ in range(6)])
    s.sleeve([(.19, .0130), (.38, .0180), (.62, .0165)], 75); return s.done()

def hands(b):
    it = new(b, 'Gauntlets', 'hands', 1000); glove(it, b, DUSK); at = fore(b, 2.2); d = (b.J['LeftForeArm'] - b.E['LeftForeArm']).normalized(); al = axis(b, 'LeftForeArm'); R = [at(.44, .0250), at(.62, .0195), at(.96, .0150)]; R[0] = [p + d * .034 * max(0, al(p).normalized().x) ** 3 for p in R[0]]
    it.grid(R, 'metal', al, {'LeftForeArm': 1}, True, .006, True, deep=(.03, .02), name='cuff', smooth=75); p, x, n, u = hand_frame(b); plaque(it, [(-1.7, 2.6), (1.7, 2.6), (2.1, .2), (0, -3.9), (-2.1, .2)], p + n * .0055, (x, n, u), .0050, bind={'LeftHand': 1}, curve=1.8, name='hand_plate'); it.clear(A.covers(b, 'hands'), .002, only=('glove',)); return it

def head(b):
    it = new(b, 'Helmet', 'head', 1500); H = Head(b, .010); br = .070; low = (.176, .192)[b.k]; top, cy = H.top, H.cy; R = [H.r(br - .092 * math.sin(q), math.cos(q) ** .8, 0, 4, 2.) for q in (0, .42, .84, 1.24)]; R[0] = [p - U * .013 * max(0, 1 - abs(p.x) / .030) * (p.y < cy) for p in R[0]]; H.dome(it, R, -.023, smooth=80)
    def g(d, q, drop):      # long jaw points at the open edge
        def f(o): r = H.r(d, q, .003 + o, 4, 2.15, (127, 413)); n = len(r) - 1; return [p - U * drop * max(0, 1 - min(j, n - j) / 2.5) for j, p in enumerate(r)]
        return f
    H.guard(it, [g(br - .006, 1., 0), g(.130, 1., 0), g(low, 1.05, .022)], smooth=70); fin(it, [(0, cy - H.ry - .004, top - br + .012), (0, cy - H.ry * 1.02, top + .070), (0, cy + H.ry * .62, top + .092), (0, cy + H.ry + .026, top - .086)], X, lambda t: .0075 * math.sin(math.pi * min(1, .16 + t * .82)) ** .7 + .001, lambda t: .020 * math.sin(math.pi * min(1, .14 + t * .84)) ** .7 + .001, H.B, False, 11, name='crest_arc', tone=.12, smooth=50); return it

def leg(b):
    it = new(b, 'Leg Armor', 'legs', 2500); legs(it, b, DUSK, DUSK, ((-.028, .0190), (.08, .0260), (.17, .0300)), ((.20, .0070), (.40, .0110), (.62, .0110), (.76, .0095)), 2.3, g=(-60, 88), hs=70, both=(), point=.050, closed=True, knee=False); f = (1, .94)[b.k]; a, e, u, o = front_tab(b, .034, .225)
    pt = lambda h: [(-15.6 * f, h), (-8 * f, h + .3), (0, h + .4), (8 * f, h + .3), (15.6 * f, h), (13.0 * f, h * .34), (7.2 * f, -h * .42), (0, -h - 1.2), (-7.2 * f, -h * .42), (-13.0 * f, h * .34)]; plaque(it, pt((a - e).length * 50), (a + e) / 2 + o * .025, (X, o, u), .0060, bind={'Hips': 1}, both=False, curve=2.1, name='tab', tone=.10, smooth=50)
    w = b.cut['waist']; y = [max(v.y for v, d in zip(b.V, b.dom) if d in HB and abs(v.x) < .09 and abs(v.z - z) < .02) for z in (w - .05, w - .15)]; a, e = Vector((0, y[0] + .024, w - .034)), Vector((0, y[1] + .024, w - .205)); u = (a - e).normalized(); o = X.cross(u); o = o if o.y > 0 else -o; plaque(it, pt((a - e).length * 50), (a + e) / 2 + o * .025, (X, o, u), .0060, bind={'Hips': 1}, both=False, curve=2.1, name='back_tab', tone=.04, smooth=50); return legs_done(it, b, True)

def feet(b):
    it = new(b, 'Boots', 'feet', 1200); f = Foot(it, b, DUSK); kz = b.J['LeftLeg'].z; t = f.top; sec = lambda z: A.level(b, f.leg if z < kz - .05 else ('LeftUpLeg', 'LeftLeg'), z, .016); m = 9; R = []      # one rigid plate from the ankle to a point above the knee
    for z, off, g0 in ((kz + .070, .0240, 74), (kz + .040, .0260, 48), (kz - .010, .0250, 24), (kz - .070, .0185, 6), (t - .03, .0160, -4), (.215, .0150, -6), (.140, .0150, -6)): S = sec(z); R.append([boxed(S, off, mix(g0, 180 - g0, j / (m - 1)), 2.2) for j in range(m)])
    it.grid(R, 'metal', leg_axis(b, .30, ('LeftLeg',)), f.LG, False, .006, True, back=True, name='shin_plate', smooth=70, tone=[t_ for t_ in (.14, .10, .05, .02, 0, -.02) for _ in range(m - 1)]); q = (180, 360); S = f.shin(2.2); it.grid([S(t - .035, .0165, q), S(.140, .0150, q)], 'metal', f.ax(), f.LG, False, .005, True, back=True, name='shin_back', smooth=70)
    f.toe(.118, ((.026, .12), (.048, .50), (.060, .86)), sq=2.2, n=7, smooth=70, o=.0125, tone=(.02, .03, .06, .12, .16)); f.sole(DUSK, .7); it.tuck('boot', ('shin_plate', 'shin_back'), .008, .035); it.tuck('boot', ('toe_cap',), .012, .055); return it
A.SETS['dawnmetal'] = dict(head=head, torso=torso, hands=hands, legs=leg, feet=feet)
