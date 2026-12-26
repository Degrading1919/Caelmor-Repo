# Stillsilver: smooth pearl plates; one wave crosses the chest and breaks over the left shoulder only (concepts/sheets/stillsilver_armor.png, revision 2).
from heavy import *
POOL = ('#142c33', '#24474f', '#386670', '#76a0a6'); REED = ('#2f3f2b', '#54704e', '#6f9169', '#a6c09c'); BEAD = ('#1f5a52', '#3f8a7e', '#5fb0a0', '#c4f0e4')
new = lambda b, n, slot, t: Worn(b, 'x', 'Stillsilver ' + n, slot, 'stillsilver', t)
bead = lambda it, c, N, r, bind: lathe(it, c, N, [(r, 0), (r * .8, r * .55), (0, r * .85)], 8, 'accent', bind, False, tone=[0, .2], ramp=BEAD, smooth=80, name='bead')

def torso(b):
    it = new(b, 'Body Armor', 'torso', 3500); s = Body(it, b, POOL, .046, (.013, .016, .018, .018, .014), (2.5, 2.6, 2.9, 3.6, 4.), (0, .003, .005, .004, 0), smooth=65, sleeve=2.2, tone=(-.06, -.02, .02, .05, .02, .06, .06)); f = s.f; x = (.125, .105)[b.k]; w0 = s.w0
    n = 12; R = s.waist([(.060, .0165), (.018, .0175), (-.044, .0215)], [.03, 0], 65); it.parts[-1]['v'] = [p + U * .009 * math.sin(math.atan2(-p.y, p.x) + .8) if p.z < w0 - .030 else p for p in it.parts[-1]['v']]; roll(it, s.W(w0 + .013, .0205), .0095, ax0, s.sp, 'wrap', False, name='reed', ramp=REED); c = Vector((.030, min(p.y for p in s.W(w0 + .013, .0205)) - .008, w0 + .013)); bead(it, c, F, .0165, s.sp)
    O, ww, dd, cap = round_cap(it, b, ((-.86, .046, .002, .88), (-.30, .060, -.026, 1.0), (.34, .056, -.042, 1.04), (.84, .032, -.056, .98), (1.08, -.012, -.070, .84)), sq=2., smooth=75)
    N = Vector((.45, 0, .89)); o = Vector((.89, 0, -.45)); B0 = O + Vector((ww * .30, 0, .046)); P = [B0 + (F * .090 - o * .046 - N * .016) * f, B0 + (F * .058 + N * .056) * f, B0 + (F * -.085 + N * .090 + o * .022) * f, B0 + (F * -.142 - N * .010 + o * .056) * f]; fin(it, P, N + o * .2, swell(.044 * f, .14, .84, .8), lambda t: .019 * f * (1 - t) ** .6 + .0015, cap(B0), False, 10, name='breaking_wave', tone=.10, smooth=50)
    s.sleeve([(.19, .0135), (.36, .0175), (.52, .0165), (.66, .0185)], 70); s.done()
    # one raised ridge: it grows out of the waist, crosses the chest and runs up into the breaking wave
    land = onto(it, 'breast', 'yoke', 'arm_band'); q = bez([Vector((-x * .52, w0 + .078)), Vector((x * .55, w0 + .060)), Vector((-x * .10, s.arm - .040)), Vector((x * 1.22, s.arm + .004))]); n = 11; rows = [[], [], [], []]
    for i in range(n):
        t = i / (n - 1); c = q(t); d = (q(min(1, t + .03)) - q(max(0, t - .03))).normalized(); m = Vector((-d.y, d.x)); w = (.006 + .040 * t ** 1.1) * f; h = .004 + .013 * t ** .8
        for r, (k, o) in zip(rows, ((1.0, .0008), (.25, h * .62), (-.55, h), (-.85, .0008))): r.append(land(*(c + m * w * k), o))
    rows = [[r[0]] + [r[i - 1] * .25 + r[i] * .5 + r[i + 1] * .25 for i in range(1, n - 1)] + [r[-1]] for r in rows]; it.grid(rows, 'metal', lambda p: F, 'skin', False, 0, False, tone=[.04] * (n - 1) + [.10] * (n - 1) + [-.34] * (n - 1), name='wave', smooth=50); return it

def hands(b):
    it = new(b, 'Gauntlets', 'hands', 1000); glove(it, b, POOL); at = fore(b, 2.2); L = {'LeftForeArm': 1}; al = axis(b, 'LeftForeArm'); it.grid([at(.38, .0280), at(.55, .0205), at(.76, .0165), at(.97, .0145)], 'metal', al, L, True, .006, True, deep=(.03, .02), name='cuff', smooth=70)
    P = [at(mix(.90, .50, t), mix(.0165, .0225, t), (g, g + 1))[0] for t in [i / 11 for i in range(12)] for g in [(60 + 430 * t) % 360]]; roll(it, P, .0060, al, L, 'metal', loop=False, n=4, name='curl', tone=.16)
    p, x, n, u = hand_frame(b); plaque(it, [(-2.4, 2.9), (0, 3.6), (2.4, 2.6), (2.3, -.4), (.8, -3.3), (-1.6, -1.4)], p + n * .0055, (x, n, u), .0050, bind={'LeftHand': 1}, curve=1.6, name='hand_plate'); it.clear(A.covers(b, 'hands'), .002, only=('glove',)); return it

def head(b):
    it = new(b, 'Helmet', 'head', 1500); H = Head(b, .010); br = .070; low = (.180, .196)[b.k]; top, cy, x = H.top, H.cy, H.rx * .30; H.dome(it, [H.r(br - .092 * math.sin(q), math.cos(q) ** .8, 0, 4, 2.) for q in (0, .42, .84, 1.24)], -.023, smooth=80); H.guard(it, [lambda o, d=d, q=q: H.r(d, q, .003 + o, 4, 2.15, (130, 410)) for d, q in ((br - .006, 1.), (.135, 1.), (low, 1.09))], smooth=70)
    fin(it, [(x * .5, cy - H.ry * .72, top - br + .046), (x * 1.3, cy - H.ry * .72, top + .058), (x * 1.3, cy + H.ry * .5, top + .070), (x * .7, cy + H.ry + .034, top - .020)], (.15, .5, 1), swell(.026, .12, .86, .8), lambda t: .015 * (1 - t) ** .6 + .0015, H.B, False, 10, name='wave_crest', tone=.10, smooth=50); bead(it, Vector((x * .4, cy - H.ry - .003, top - br + .010)), F, .0125, H.B); return it

def leg(b):
    it = new(b, 'Leg Armor', 'legs', 2500); legs(it, b, POOL, REED, ((-.028, .0195), (.09, .0265), (.21, .0310), (.33, .0330)), ((.24, .0065), (.42, .0120), (.60, .0125), (.77, .0105)), 2.3, g=(-32, 112), hs=65, wave=.026, krd=(0, .002, .003, .002, 0))
    a, e, u, o = front_tab(b); h = (a - e).length * 50; w = 6.2 * (1, .92)[b.k]; plaque(it, [(-w, h), (w, h), (w * 1.05, -h * .66), (w * .55, -h - 1.4), (0, -h * 1.02), (-w * .5, -h * .80), (-w * 1.05, -h * 1.10)], (a + e) / 2 + o * .004, (X, o, u), .0065, bind={'Hips': 1}, both=False, curve=.5, name='tab', tone=.10); return legs_done(it, b)

def feet(b):
    it = new(b, 'Boots', 'feet', 1200); f = Foot(it, b, POOL); S = f.shin(2.3); t = f.top; it.grid([S(t + .046, .0165), S(t - .02, .0170), S(.215, .0155), S(.148, .0145)], 'metal', f.ax(), f.LG, False, .006, True, back=True, name='shin_plate', smooth=65); lv = lambda z, o: ring(A.level(b, f.leg, z, .016), o, 3, 2.4); [tie(it, lv, z, .0065, 'wrap', f.ax(), f.LG, .005, .0180, ramp=REED) for z in (.224, .209)]
    f.toe(.116, ((.026, .12), (.046, .50), (.055, .84)), sq=2.3, n=7, smooth=65, o=.0125, tone=(.02, .03, .06, .12, .16)); f.sole(POOL, .7); it.tuck('boot', ('shin_plate',), .008, .03); it.tuck('boot', ('toe_cap',), .010, .045); return it
A.SETS['stillsilver'] = dict(head=head, torso=torso, hands=hands, legs=leg, feet=feet)
