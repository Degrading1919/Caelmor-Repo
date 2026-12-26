"""Stillwater Serpent: which recipe each named part gets, and the hand-placed marks. Marks are (kind, strength, width in mm, points...) in the part's own space: across -1..1 (+ is to the viewer's left when facing the plate), down 0..1.
Pale belly skin belongs only on the edges the modeler colored pale; the vertex colors say where."""
from paint_armor import *
SIZE = dict(legs=1024, torso=1024, hands=512, feet=512, head=512); TARGET = ('main hide', '#2c5f60')
HIDE_IDS = dict(head=[0], feet=[8, 9, 10, 11, 12, 13])
HEAD = {
 'hood': [('light', .7, 7, (-.03, .06), (.02, .16)), ('dusk', .7, 50, (.45, .90)), ('dusk', .5, 60, (-.55, .85)), ('dark', .5, 7, (.30, .74), (.44, .80), (.55, .79)), ('dark', .45, 6, (-.36, .70), (-.47, .77), (-.56, .77)), ('light', .5, 6, (.40, .69), (.50, .72))],
}
FEET = {
 'wrap_l': [('dark', .5, 6, (-.30, .52), (.05, .58)), ('light', .6, 7, (.20, .30), (.34, .40))], 'wrap_r': [('dark', .5, 6, (.10, .60), (.38, .66)), ('light', .5, 6, (-.42, .26), (-.30, .34)), ('cut', .6, 1.3, (-.18, .48), (-.05, .54))],
 'low_l': [('dark', .5, 5, (-.2, .62), (.2, .66))], 'low_r': [('light', .5, 6, (.05, .42), (.22, .46))],
 'toe_l': [('light', .8, 9, (-.20, .52), (.10, .56)), ('dent', .6, 9, (.30, .60))], 'toe_r': [('light', .8, 8, (-.05, .50), (.28, .55)), ('cut', .6, 1.3, (-.30, .60), (-.12, .66))],
 'vamp_l': [('dark', .6, 5, (-.35, .70), (0, .74), (.35, .69)), ('dark', .5, 4, (-.28, .58), (.05, .61), (.30, .57))], 'vamp_r': [('dark', .6, 5, (-.32, .69), (.04, .73), (.36, .70)), ('dark', .5, 4, (-.25, .60), (.28, .58))],
}
def near(P, pts, every=1):
    """Distance from each texel to the closest of these points."""
    q = pts[::every]; D = np.empty(len(P), F)
    for k in range(0, len(P), 20000): a = P[k:k + 20000]; D[k:k + 20000] = np.sqrt(((a * a).sum(1)[:, None] - 2 * a @ q.T + (q * q).sum(1)).clip(0).min(1))
    return D
def curve(x, y, n=60, period=None):
    """y as a smooth function of x, from scattered texels."""
    b = np.linspace(x.min(), x.max(), n + 1); k = np.digitize(x, b[1:-1]); ok = np.array([(k == j).sum() > 3 for j in range(n)]); m = (b[1:] + b[:-1]) / 2; v = np.array([np.median(y[k == j]) if o else 0 for j, o in enumerate(ok)]); return lambda q: np.interp(q, m[ok], v[ok], period=period)


def plates(s):
    pale = s.K[:, 0] > .13; pale &= s.K[:, 1] > s.K[:, 0] * 1.02
    if s.slot == 'head':
        Q = Line(s.P, np.array([0, 0, -1.])); Q.m = np.array([0, .02, 0]); p = Plate(s, [0], Q, (0, 1, 0), 'round'); on = pale[p.i]; az = np.arctan2(p.P[:, 0], p.P[:, 1] - .02)
        e = p.P[on & (p.P[:, 1] > -.02)]; ea = curve(e[:, 2], np.arctan2(e[:, 0], e[:, 1] - .02)); D = near(p.P, e, 40); side = np.where(az > ea(p.P[:, 2]), 1., -1.) * step(-.06, .02, p.P[:, 1])      # + is the panel that laps over, - is the one beneath
        over, under = step(0, .5, side), step(0, .5, -side); sheen = np.exp(-((D - .062 - .012 * np.sin(p.t * 5)) / (.007 + .009 * np.sin(np.pi * p.t.clip(0, 1)))) ** 2) * over * step(.06, .22, p.t) * step(.88, .55, p.t)
        size = .034 - .016 * step(.35, 1., p.t) - .008 * step(-.02, -.09, p.P[:, 1]); v, pal, r, m = serpent(p, size, grad=.20, sheen=sheen)
        for at, k in ((.036, .8), (.098, 1.)): x = D - at - .010 * noise(P3(p.t * 3, p.t * 0, at * 90), 5); v = v + over * step(.02, .2, p.t) * step(1., .8, p.t) * k * (.075 * gauss(x, .007) - .13 * gauss(x + .012, .007))      # two soft folds that follow the leading edge
        v = v - .17 * under * step(.020, .001, D) - .05 * over * gauss(D - .006, .004) - .10 * step(.012, .0, p.P[:, 2] - p.P[:, 2].min()); yield p, [(None, (v, pal, r, m), HEAD['hood']), (on, belly(p, p.v * 1.3), [])]
        p = Plate(s, [1], Q, (0, -1, 0), 'round'); yield p, [(None, belly(p, np.arctan2(p.P[:, 0], p.P[:, 2] + .04) * .13, .03), [])]
        for i in (2, 3): p = Plate(s, [i], Q, (0, 1, 0), 'round'); yield p, [(None, cloth(p, LINING, .5), [])]
    elif s.slot == 'feet':
        for k, e in ((0, 'l'), (1, 'r')):
            sx = 1 if k == 0 else -1; q = s.P[s.C == 10 + k]; leg = limb(q); foot = Line(s.P[s.C == 2 + k], np.array([0, 0, -1.])); foot.m = s.P[s.C == 2 + k].mean(0); al = Line(s.P[s.C == 4 + k], np.array([0, -1., -.35])); w = s.P[s.C == 4 + k]; al.m = np.array([(w[:, 0].min() + w[:, 0].max()) / 2, w[:, 1].mean(), 0]); out = (sx, -.4, 0)
            for i, n, sz in ((8, 'liner', .020), (10, 'wrap_' + e, .026), (12, 'low_' + e, .019)):
                p = Plate(s, [i + k], leg, out, 'round'); p.name = n if i > 8 else 'round'; on = pale[p.i]; th = p.u / p.R; D = near(p.P, p.P[on], 25) if on.any() else np.full(len(p.i), 1., F); sheen = gauss(th + .25 + .5 * (p.t - .5), .20) * step(.04, .2, p.t) * step(1., .7, p.t) if i > 8 else None
                v, pal, r, m = serpent(p, sz, base=-.05 if i == 8 else 0., grad=.13, sheen=sheen, lift=.6 if i == 8 else 1.15); v = v - .10 * step(.012, .002, D); yield p, [(None, (v, pal, r, m), FEET.get(n, [])), (on, belly(p, th * p.R), [])]
            p = Plate(s, [14 + k], leg, out, 'round'); th = p.u / p.R; mid = curve(th, p.P[:, 2], 48); w = p.P[:, 2] - mid(th); yield p, [(None, reed(p, p.u * 1.25, w, np.percentile(np.abs(w), 96)), [])]
            for i, n, l, f in ((0, 'toe_' + e, al, (0, 0, 1)), (4, 'vamp_' + e, al, (0, 0, 1)), (2, 'heel', foot, (0, 1, 0))): p = Plate(s, [i + k], l, f, n if i != 2 else 'round'); v, pal, r, m = leather(p, BOOT, False, .60, .55); yield p, [(None, (v - .10, pal, r + .08, m), FEET.get(n, []))]
            p = Plate(s, [6 + k], foot, (0, -1, 0), 'round'); c = leather(p, TAN, False, .82, .6); yield p, [(None, (c[0] - .12, *c[1:]), [])]
