# Ashsteel: broad six-sided plates over a darker base, three stepped plates leaning back on each shoulder, one ember seam (concepts/sheets/ashsteel_armor.png, revision 2).
from heavy import *
CHAR = ('#1d1a19', '#302c2a', '#3d3836', '#635b57'); HIDE = ('#2c170d', '#573019', '#7c4728', '#a96f49'); EMBER = ('#8a3410', '#c25016', '#e0641e', '#f79a55')
new = lambda b, n, slot, t: Worn(b, 'x', 'Ashsteel ' + n, slot, 'ashsteel', t)
HEXA = lambda w, h, c=.5: [(-w, 0), (-w * c, h), (w * c, h), (w, 0), (w * c, -h), (-w * c, -h)]

def torso(b):
    it = new(b, 'Body Armor', 'torso', 3500); s = Body(it, b, CHAR, .050, (.013, .016, .018, .018, .014), (3., 3., 3.2, 4., 4.), smooth=30, sleeve=3., tone=(-.24, -.22, -.18, -.10, -.06, .06, .05)); f = s.f; w0, z = s.w0, s.arm
    s.waist([(.064, .0150), (.058, .0235), (-.034, .0260), (-.040, .0180)], [.12, -.16, -.10], 24); lw = onto(it, 'lame'); shard(it, [(-.082 * f, w0 + .058), (.082 * f, w0 + .058), (.094 * f, w0 + .012), (.080 * f, w0 - .034), (-.080 * f, w0 - .034), (-.094 * f, w0 + .012)], lw, .008, bind=s.sp, tone=.08, name='belt_plate')
    hi, lo = z + .006, w0 + .076; Z = [mix(hi, lo, t) for t in (0, .27, .56, .82, 1.)]; Q = [.006, -.024 * f, .018 * f, -.014 * f, -.004]; E = [.132, .150, .142, .114, .084]; g = .0105      # two slabs, parted by the seam
    for d in (-1, 1): it.grid([[s.land(d * e * f, zz, .010), s.land(mix(d * e * f, q, .42), zz + .003, .013), s.land(q + d * g, zz, .012)] for e, q, zz in zip(E, Q, Z)], 'metal', lambda p: Vector((p.x * .4, p.y, 0)), s.sp, False, .009, False, tone=[.02, .10, .06, .10, .0, .05, -.05, .0], name='chest_slab', smooth=22)
    ribbon(it, s.land, list(zip(Q, Z)), .0062, 'accent', s.sp, .0035, False, 'seam', 9, .002, crest=.004, ramp=EMBER)
    O, ww, dd, cap = round_cap(it, b, ((-.80, .040, .000, .90), (-.20, .050, -.020, 1.0), (.50, .046, -.036, 1.02), (1.02, .004, -.060, .86)), sq=3., smooth=24, tone=-.12)
    n = Vector((.56, -.10, .82)).normalized(); o = Vector((.82, 0, -.56))      # each plate sits higher, further in and further back
    for i in range(3): c = O + o * (.040 - .017 * i) * f + n * (.028 + .0225 * i) * f - F * (.004 + .013 * i) * f; plaque(it, HEXA((10.0 - .5 * i) * f, (6.0 - .3 * i) * f, .56), c, (F, n, o), .0150, bind=cap(c), inset=.005, tone=.02 + .06 * i, name='step_plate')
    s.sleeve([(.20, .0140), (.40, .0220), (.60, .0165)], 24); return s.done()

def hands(b):
    it = new(b, 'Gauntlets', 'hands', 1000); glove(it, b, CHAR); at = fore(b, 3.); it.grid([at(.40, .0300), at(.60, .0290), at(.95, .0160)], 'metal', axis(b, 'LeftForeArm'), {'LeftForeArm': 1}, True, .009, True, tone=flat([.08, -.02], 8), deep=(.03, .022), name='cuff', smooth=22)
    p, x, n, u = hand_frame(b); plaque(it, HEXA(2.7, 3.3, .6), p + n * .0055, (x, n, u), .0070, bind={'LeftHand': 1}, curve=1.4, inset=.0035, name='hand_plate'); it.clear(A.covers(b, 'hands'), .002, only=('glove',)); return it

def head(b):
    it = new(b, 'Helmet', 'head', 1500); H = Head(b, .010); br = .072; low = (.184, .206)[b.k]; H.dome(it, [H.r(d, q, 0, 2, 2.7) for d, q in ((br, 1.), (.040, .97), (.002, .72))], -.016, smooth=20, tone=[.12, .06, .0]); H.guard(it, [lambda o, d=d, q=q: H.r(d, q, .003 + o, 3, 2.9, (134, 406)) for d, q in ((br, 1.), (low, 1.05))], smooth=24)
    it.grid([H.r(br - .026, 1., .004, 3, 2.7), H.r(br - .018, 1., .018, 3, 2.7, dy=-.006), H.r(br + .014, 1., .021, 3, 2.7, dy=-.012), H.r(br + .020, 1., .003, 3, 2.7, dy=-.004)], 'metal', H.ax, H.B, True, 0, False, tone=flat([.16, .05, -.35], 12), name='brow', smooth=24); return it

def leg(b):
    it = new(b, 'Leg Armor', 'legs', 2500); legs(it, b, CHAR, HIDE, ((-.028, .0200), (.12, .0330), (.30, .0330)), ((.24, .0065), (.44, .0150), (.62, .0130), (.77, .0105)), 2.8, g=(-34, 92), hs=22, point=.022, krd=(.002, .008, .012, .008, .002))
    a, e, u, o = front_tab(b); f = (1, .92)[b.k]; plaque(it, HEXA(5.6 * f, (a - e).length * 54, .62), (a + e) / 2 + o * .003, (X, o, u), .0100, bind={'Hips': 1}, both=False, inset=.005, name='tab', tone=.10); return legs_done(it, b)

def feet(b):
    it = new(b, 'Boots', 'feet', 1200); f = Foot(it, b, CHAR); S = f.shin(2.8); t = f.top; R = [S(t + .040, .0165), S(t - .02, .0180, rd=.005), S(.215, .0155, rd=.004), S(.138, .0165)]; R[0] = [p + U * .020 * math.sin(j / (len(R[0]) - 1) * math.pi) ** 2 for j, p in enumerate(R[0])]; it.grid(R, 'metal', f.ax(), f.LG, False, .007, True, back=True, name='shin_plate', smooth=30)
    f.toe(.118, ((.022, .10), (.040, .44), (.050, .80)), sq=2.8, n=7, smooth=28, o=.0135, tone=(.02, .06, .04, .10, .16)); f.sole(CHAR, .85); it.tuck('boot', ('shin_plate',), .010, .04); it.tuck('boot', ('toe_cap',), .012, .055); return it
A.SETS['ashsteel'] = dict(head=head, torso=torso, hands=hands, legs=leg, feet=feet)
