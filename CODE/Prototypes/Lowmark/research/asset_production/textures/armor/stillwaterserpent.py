"""Stillwater Serpent: which recipe each named part gets, and the hand-placed marks. Marks are (kind, strength, width in mm, points...) in the part's own space: across -1..1 (+ is to the viewer's left when facing the plate), down 0..1.
Pale belly skin belongs only on the edges the modeler colored pale; the vertex colors say where."""
from paint_armor import *
SIZE = dict(legs=1024, torso=1024, hands=512, feet=512, head=512); TARGET = ('main hide', '#2c5f60')
HIDE_IDS = dict(head=[0], feet=[8, 9, 10, 11, 12, 13])
HEAD = {'hood': [('dusk', .6, 50, (.45, .90)), ('dusk', .5, 60, (-.55, .85))]}
FEET = {
 'wrap_r': [('cut', .6, 1.3, (-.18, .48), (-.05, .54))],
 'toe_l': [('light', .8, 9, (-.20, .52), (.10, .56)), ('dent', .6, 9, (.30, .60))], 'toe_r': [('light', .8, 8, (-.05, .50), (.28, .55)), ('cut', .6, 1.3, (-.30, .60), (-.12, .66))],
 'vamp_l': [('dark', .6, 5, (-.35, .70), (0, .74), (.35, .69)), ('dark', .5, 4, (-.28, .58), (.05, .61), (.30, .57))], 'vamp_r': [('dark', .6, 5, (-.32, .69), (.04, .73), (.36, .70)), ('dark', .5, 4, (-.25, .60), (.28, .58))],
}
def near(P, pts, every=1):
    """Distance from each texel to the closest of these points."""
    q = pts[::every]; D = np.empty(len(P), F)
    for k in range(0, len(P), 20000): a = P[k:k + 20000]; D[k:k + 20000] = np.sqrt(((a * a).sum(1)[:, None] - 2 * a @ q.T + (q * q).sum(1)).clip(0).min(1))
    return D
def curve(x, y, n=60, period=None, top=False):
    """y as a smooth function of x, from scattered texels."""
    b = np.linspace(x.min(), x.max(), n + 1); k = np.digitize(x, b[1:-1]); ok = np.array([(k == j).sum() > 3 for j in range(n)]); m = (b[1:] + b[:-1]) / 2; v = np.array([(np.percentile(y[k == j], 99) if top else np.median(y[k == j])) if o else 0 for j, o in enumerate(ok)]); return lambda q: np.interp(q, m[ok], v[ok], period=period)


def plates(s):
    pale = s.K[:, 0] > .13; pale &= s.K[:, 1] > s.K[:, 0] * 1.02
    if s.slot == 'head':
        Q = Line(s.P, np.array([0, 0, -1.])); Q.m = np.array([0, .02, 0]); p = Plate(s, [0], Q, (0, 1, 0), 'round'); on = pale[p.i]; az = np.arctan2(p.P[:, 0], p.P[:, 1] - .02)
        e = p.P[on & (p.P[:, 1] > -.02)]; ea = curve(e[:, 2], np.arctan2(e[:, 0], e[:, 1] - .02)); z = p.P[:, 2]; rad = np.hypot(p.P[:, 0], p.P[:, 1] - .02); D = near(p.P, e, 40); gap = az - ea(z); side = np.where(gap > 0, 1., -1.) * step(-.06, .02, p.P[:, 1])      # + is the panel that laps over, - is the one beneath
        over, under = step(0, .5, side), step(0, .5, -side); lean = np.sqrt(1 + (rad.clip(.03) * (ea(z + .006) - ea(z - .006)) / .012) ** 2); beside = lambda off: (gap - off) * rad / lean      # metres from a line that follows the S edge at a fixed turn round the head, all the way to the hem
        low = step(.12, .30, p.t); rim = near(p.P, s.P[s.C == 1], 25); y, h = p.P[:, 1] + .10, .13 - z; show = step(.105, .055, rim + .012 * noise(p.P / .05, 57)) * step(.0, .02, rim) * step(.92, .70, p.t) * step(.012, .055, np.abs(p.P[:, 0]))
        streak = gauss(beside(.62 + .10 * p.t), .0085 + .010 * np.sin(np.pi * p.t.clip(0, 1))) * step(.14, .34, p.t) * step(.80, .50, p.t) * over; v, pal, r, m = serpent(p, rows(.66 * y + .75 * h, .75 * y - .66 * h, .036, .35, .22), show, grad=.20, lift=1.15, streak=streak)
        for off, k in ((.34, 1.), (.98, .8)): x = beside(off); v = v + over * low * k * (.065 * gauss(x - .005, .008) - .135 * gauss(x + .006, .0065))      # two soft folds beside the S edge, down to the hem
        v = v - .17 * under * step(.020, .001, D) - .10 * step(.012, .0, z - z.min()); yield p, [(None, (v, pal, r, m), HEAD['hood']), (on, belly(p, p.v * 1.3), [])]
        p = Plate(s, [1], Q, (0, -1, 0), 'round'); yield p, [(None, belly(p, np.arctan2(p.P[:, 0], p.P[:, 2] + .04) * .13, .03), [])]
        for i in (2, 3): p = Plate(s, [i], Q, (0, 1, 0), 'round'); yield p, [(None, cloth(p, LINING, .5), [])]
    elif s.slot == 'feet':
        for k, e in ((0, 'l'), (1, 'r')):
            sx = 1 if k == 0 else -1; q = s.P[s.C == 10 + k]; leg = limb(q); foot = Line(s.P[s.C == 2 + k], np.array([0, 0, -1.])); foot.m = s.P[s.C == 2 + k].mean(0); al = Line(s.P[s.C == 4 + k], np.array([0, -1., -.35])); w = s.P[s.C == 4 + k]; al.m = np.array([(w[:, 0].min() + w[:, 0].max()) / 2, w[:, 1].mean(), 0]); out = (sx, -.4, 0)
            for i, n in ((8, 'liner'), (10, 'wrap_' + e), (12, 'low_' + e)):
                p = Plate(s, [i + k], leg, out, 'round'); p.name = n if i > 8 else 'round'; on = pale[p.i]; th = p.u / p.R; z = p.P[:, 2]; ed = curve(th, z, 40, top=True); f = ed(th) - z; turns = {8: 12, 10: 13, 12: 12}[i]; size = 2 * np.pi * p.R / turns; D = near(p.P, p.P[on], 25) if on.any() else np.full(len(p.i), 1., F)
                fc = rows(f + size * .3, p.u, size, wander=0.); show = 0. if i == 8 else step(.115 if i == 10 else .075, .055 if i == 10 else .030, f + .014 * noise(p.P / .05, 57)) * step(-.95, .1, np.cos(th)); streak = gauss(th + .30, .26) * step(.02, .06, f) * step(.17, .09, f) if i == 10 else None
                v, pal, r, m = serpent(p, fc, show, base=-.05 if i == 8 else 0., grad=.13, streak=None if streak is None else .42 * streak, lift=1.35, seed=i + k * 20, turns=turns); v = v - .10 * step(.012, .002, D); lay = [(None, (v, pal, r, m), FEET.get(n, []))]
                if i == 12: on2 = on & (f < .02); on = on & ~on2; lay.append((on2, (np.full(len(p.i), .74, F) + .05 * p.N[:, 2], SERPENT, np.full(len(p.i), .62, F), np.zeros(len(p.i), F)), []))      # inner edge: soft teal, no pale border
                yield p, lay + [(on, belly(p, th * p.R), [])]
            p = Plate(s, [14 + k], leg, out, 'round'); th = p.u / p.R; mid = curve(th, p.P[:, 2], 48); w = p.P[:, 2] - mid(th); yield p, [(None, reed(p, p.u * 1.15, w * .85, np.percentile(np.abs(w * .85), 96)), [])]
            for i, n, l, f in ((0, 'toe_' + e, al, (0, 0, 1)), (4, 'vamp_' + e, al, (0, 0, 1)), (2, 'heel', foot, (0, 1, 0))): p = Plate(s, [i + k], l, f, n if i != 2 else 'round'); v, pal, r, m = leather(p, BOOT, False, .60, .55); yield p, [(None, (v - .10, pal, r + .08, m), FEET.get(n, []))]
            p = Plate(s, [6 + k], foot, (0, -1, 0), 'round'); c = leather(p, TAN, False, .82, .6); yield p, [(None, (c[0] - .12, *c[1:]), [])]
