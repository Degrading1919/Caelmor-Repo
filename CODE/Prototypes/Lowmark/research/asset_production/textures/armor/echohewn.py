"""Echohewn Mantle, painted by plan. Colors are the approved standard's: #9788b0 robe, #6b5e85 mantle and apron, #e6dcc2 cream and horn, #302a42 shadow, #cfc5df highlight.
Two cloths carry the design. The stiff one (mantle, collar, apron, hood, sleeve flap) has flat tone, a stitched line inside its border and the slots and flutes. The light one (robe, sleeves, tails) has soft folds and long pale streaks.
Slots and flutes are plain woven marks: a pair of short slots, three thin lines. Never notes, letters or relic plates."""
from paint_armor import *
from steel import soft
from stillwaterserpent import near, curve, folds, JOINT, ARM
SIZE = dict(head=512, torso=1024, hands=512, legs=1024, feet=512); TARGET = ('robe', '#9788b0'); STEEL_IDS = dict(head=[0], torso=[1, 15, 16], hands=[0], legs=[0], feet=[0])
ROBE = ('#302a42', '#665a80', '#9788b0', '#b6aaca', '#cfc5df'); STIFF = ('#1e1929', '#463c5c', '#6b5e85', '#8d80a6', '#bcb1cf'); INSIDE = ('#15111d', '#2b2439', '#4a4060', '#6b5e85', '#8d80a6')
CREAM = ('#65563f', '#ad9d7d', '#e6dcc2', '#f1e9d6', '#fbf7ec'); HORN = ('#3a2a1b', '#8a6f4b', '#d6c6a0', '#ede2c6', '#fbf6e6'); STRAP = ('#150d09', '#2c1b12', '#4a3021', '#7b5940', '#b08f70')
full = lambda p, x: np.full(len(p.i), x, F)
def grain(p, k=1.): return k * (.012 * p.brush(.0022, .0022, 9) + .010 * p.brush(.0016, .012, 4))
def streaks(p, x, along, seed, wide=.013, long=.30):
    """The standard's long vertical light streaks: thin, uneven, and only where the cloth hangs."""
    n = noise(P3(x / wide, along / long, seed), 71) + .5 * noise(P3(x / wide * 2.3, along / long * 1.6, seed), 72); return step(.25, 1.1, n)
def light(p, x, along, seed=0, base=0., pal=ROBE):
    """Soft, thin wool: rounds gently, catches light in long streaks, matte."""
    broad = noise(P3(x / .075, along / .40, seed), 73); v = .52 + base + .10 * p.N[:, 2] + .060 * broad + .070 * streaks(p, x, along, seed) - .055 * streaks(p, x + .017, along, seed + 3, .016) + grain(p); return v - shade(p, .34, .22), pal, full(p, .86), full(p, 0)
def stiff(p, x, along, D, seed=0, base=0., pal=STIFF):
    """Thick fulled wool: flat planes, hardly any fold, a dark step beside its cream border and one stitched line inside it. D: metres to the cream border."""
    v = .48 + base + .13 * p.N[:, 2] + .055 * noise(p.P / .10, 74 + seed) + .060 * streaks(p, x, along, seed, .012, .24) - .035 * streaks(p, x + .015, along, seed + 5, .014, .24) + grain(p, 1.2); v = v - .13 * gauss(D - .001, .0035) - .05 * gauss(D - .004, .010)
    a = (p.P[:, 0] + p.P[:, 1] * .7 + p.P[:, 2] * .9) / .0085; a = a - np.floor(a); v = v - .10 * gauss(D - .0130, .0026) + .20 * gauss(D - .0130, .0015) * step(.12, .22, a) * step(.80, .68, a); return v - shade(p, .32, .20), pal, full(p, .80), full(p, 0)
def cream(p, base=0., rub=1.):
    """The border: a folded band of undyed wool, warm in its folds, pale on its outer edge, a little rubbed."""
    v = .50 + base + .11 * p.N[:, 2] + .035 * noise(p.P / .035, 75) + .018 * noise(p.P / .008, 76) - .05 * rub * step(.35, 1., noise(p.P / .05, 77)) + grain(p) + .07 * gauss(p.d, .0016); return v - shade(p, .34, .20), CREAM, full(p, .82), full(p, 0)
def horn(p, tip):
    """Goat horn, polished by hand: brown and grained at the thick end, pale toward the point, one long soft light. No rings."""
    t = tip; g = noise(P3(p.u / .0035, p.v / .09, p.k), 78) + .5 * noise(P3(p.u / .0016, p.v / .05, p.k), 79); v = .27 + .33 * step(.0, .62, t) - .10 * step(.90, 1., t) + .12 * p.N[:, 2] + .045 * g * (1.2 - t) + .05 * noise(p.P / .03, 80); return v - shade(p, .34, .20), HORN, full(p, .44), full(p, 0)
def bar(x, z, w, h, lean=0.):
    """A short upright slot with square-cut, slightly slanted ends. 0..1, and its outline."""
    x = x - lean * z; d = np.maximum(np.abs(x) - w / 2, np.abs(z + .35 * x) - h / 2); return step(.0009, -.0009, d), d
def flute(x, z, h, w):
    """One thin line that swells in the middle and tapers to both ends."""
    t = np.clip(np.abs(z) / (h / 2), 0, 1); hw = w / 2 * (1 - t ** 1.7); return step(.0008, -.0006, np.abs(x) - hw) * (t < 1)
def woven(c, on, d=None):
    """Lay a cream mark into the cloth: pale thread, a dark line round it where it sinks in."""
    v, pal, r, m = c; return v if d is None else v - .16 * gauss(d - .0014, .0014)
def marks(p, on): v = .56 + .08 * p.N[:, 2] + .03 * noise(p.P / .004, 81) - shade(p, .2, .12); return on, (v, CREAM, full(p, .80), full(p, 0)), []


def plates(s):
    pale = s.K[:, 2] < s.K[:, 1] * .93; man = s.body == 'male'; down = Line(s.P, np.array([0, 0, -1.])); down.m = np.array([0, .02, 0]); fr = (0, -1, 0)
    whole = lambda i, line=down, lo=.80, face=fr: (lambda p: (soft(p, lo), p)[1])(Plate(s, [i], line, face, 'round')); band = lambda p: near(p.P, s.P[pale & (s.C == p.k)], 10) if (pale & (s.C == p.k)).any() else full(p, 1.)
    if s.slot == 'head':
        p = whole(0, lo=.72); x, y, z = p.P.T; rim = near(p.P, s.P[s.C == 2], 25); D = np.minimum(rim, band(p)); v, pal, r, m = stiff(p, x, z, D, 1)
        back = step(.03, .06, y) * step(-.2, .2, p.N[:, 1]); seam = np.abs(x); v = v - .16 * gauss(seam, .0018) + .07 * gauss(seam - .0045, .0022)      # one long seam over the crown, stitched down on both sides
        g = noise(P3(np.arctan2(x, y - .02) / .30, z / .16, 3), 82); v = v + .10 * g * step(.02, -.12, z)      # it gathers toward the neck
        fl = np.maximum(flute(x - .021, z - .020, .105, .0040), flute(x + .021, z - .020, .105, .0040)) * back; on = np.zeros(len(x), F); front = (y < .02) & (p.N[:, 2] > .05)
        for sx in (1, -1): k, d = bar(x - sx * .0155, z - (s.P[s.C == 2][:, 2].max() + .032), .0055, .026, 0.); on = np.maximum(on, k * front); v = v - .14 * gauss(d - .0016, .0014) * front
        yield p, [(None, (v, pal, r, m), []), marks(p, np.maximum(on, fl)), (pale[p.i], cream(p), [])]
        p = whole(1, lo=.72); yield p, [(None, stiff(p, p.P[:, 0], p.P[:, 2], full(p, 1.), 1), [])]
        p = whole(2, lo=.70); yield p, [(None, cream(p), [])]
        for i in (3, 4): p = whole(i, lo=.55); v, pal, r, m = light(p, p.u, p.v, i, -.02, INSIDE); yield p, [(None, (v - .10, pal, r + .04, m), [])]
    elif s.slot == 'torso':
        J = JOINT[s.body]; k = 1. if man else .86; x, y, z = s.P.T
        p = whole(0); v, pal, r, m = light(p, p.u, p.v, 0, -.03); yield p, [(None, (v, pal, r, m), []), (pale[p.i], cream(p), [])]
        p = whole(1); x, y, z = p.P.T; v, pal, r, m = light(p, p.u, p.v, 1); lo, hi = z.min(), z.max(); t = (z - lo) / (hi - lo); v = v + .10 * noise(P3(p.u / .020, z / .22, 5), 83) * step(.42, .02, t)      # gathers that start at the belt
        for a, b in ((.100, .068),): sx = np.abs(x) - k * (b + (a - b) * t); v = v + (-.13 * gauss(sx, .0016) + .06 * gauss(sx - .004, .002)) * step(-.05, .0, -np.abs(p.N[:, 0]) + .95)
        yield p, [(None, (v, pal, r, m), []), (pale[p.i], cream(p), [])]
        p = whole(2); x, y, z = p.P.T; v, pal, r, m = cream(p, -.01, .4); lo, hi = z.min(), z.max(); t = (z - lo) / (hi - lo); v = v - .24 * gauss(x, .0016) + .06 * gauss(np.abs(x) - .0048, .0024)      # the closing line
        for off, amt in ((.020, .8), (.036, .6)): w = off * (.75 + .5 * t); v = v + amt * (.06 * gauss(np.abs(x) - w - .004, .004) - .10 * gauss(np.abs(x) - w, .0026)) * step(1., .7, t) * step(-.02, .15, t)
        yield p, [(None, (v, pal, r, m), [])]
        # the mantle: outside stiff and flat, inside dark, marks front and back
        p = whole(3, lo=.82); x, y, z = p.P.T; D = band(p); rad = p.P - np.array([0, .03, 1.30 if man else 1.26]); out = (p.N * rad).sum(1) > 0; v, pal, r, m = stiff(p, p.u, p.v, D, 2)
        top = (z - z.min()) / np.ptp(z); v = v + .09 * gauss(top - .68, .16) - .07 * step(.45, .05, top) - .05 * step(.85, 1., top); front, back = out & (y < .03) & (p.N[:, 1] < .15), out & (y > .03) & (p.N[:, 1] > .0); on = np.zeros(len(x), F); zc = s.P[s.C == 7][:, 2].min() + .004
        for sx in (1, -1):
            for n, xc in enumerate((.092, .118)): q, d = bar(sx * x - xc * k, z - zc + .006 * n, .0085, .058 * k, .12); on = np.maximum(on, q * front); v = v - .15 * gauss(d - .0018, .0017) * front
        zb = z.min() + .175 * k
        for xc, h in ((-.030, .105), (0, .160), (.030, .105)): q = flute(x - xc * k, z - zb, h * k, .0062); on = np.maximum(on, q * back); v = v - .11 * gauss(np.abs(x - xc * k) - .0045, .0018) * back * (np.abs(z - zb) < h * k / 2.1)
        inn = light(p, p.u, p.v, 6, -.06, INSIDE); yield p, [(None, (v, pal, r, m), []), marks(p, on), (~out, inn, []), (pale[p.i], cream(p), [])]
        p = whole(4, lo=.72); D = band(p); yield p, [(None, stiff(p, p.u, p.v, D, 3, .02), []), (pale[p.i], cream(p), [])]
        p = whole(5, lo=.70); v, pal, r, m = light(p, p.u, p.v, 7, -.03, INSIDE); yield p, [(None, (v, pal, r, m), []), (pale[p.i], cream(p), [])]
        p = whole(6, lo=.62); yield p, [(None, cream(p, -.03), [])]
        for i, sx in ((7, 1), (8, -1)):
            c = s.P[s.C == i]; ax = np.linalg.eigh(np.cov((c - c.mean(0)).T))[1][:, 2]; ax = ax if ax[1] < 0 else -ax; p = whole(i, Line(c, ax), .72); t = (p.P - c.mean(0)) @ ax; t = (t - t.min()) / np.ptp(t); yield p, [(None, horn(p, t), [])]
        for i in range(9, 13): p = whole(i, lo=.6); v = .50 + .13 * p.N[:, 2] + .05 * noise(p.P / .01, 84) + .16 * gauss(p.d, .0014) - shade(p); yield p, [(None, (v, STRAP, full(p, .58), full(p, 0)), [])]
        for i in (13, 14):
            p = whole(i, lo=.7); yield p, [(None, horn(p, full(p, .75)), [])]
        for sx, sl, cu, fl in ((1, 15, 17, 19), (-1, 16, 18, 20)):
            flip = np.array([sx, 1, 1.]); A, B, C = (np.array(J[n]) * flip for n in ('shoulder', 'elbow', 'wrist')); a2 = (C - B) / np.linalg.norm(C - B); a1 = (B - A) / np.linalg.norm(B - A)
            p = whole(sl, limb(s.P[s.C == sl])); v, pal, r, m = light(p, p.u, p.v, 8 + sl); h = near(p.P, s.P[s.C == cu], 12); th = p.u / p.R; v = v + folds(p, s.body, 'shoulder', 'elbow', 'wrist', (0, -1, 0), ARM, sx) * .8
            v = v + .15 * noise(P3(np.cos(th) * 3.2, np.sin(th) * 3.2, sl), 85) * step(.075, .010, h) - .10 * gauss(h, .006); yield p, [(None, (v, pal, r, m), []), (pale[p.i], cream(p), [])]      # gathered into the cuff
            p = whole(cu, limb(s.P[s.C == cu]), .62); v, pal, r, m = cream(p); v = v - .09 * gauss(np.abs(p.t - .5) - .36, .05); yield p, [(None, (v, pal, r, m), [])]
            p = whole(fl, lo=.78); D = band(p); q = p.P - A; along = q @ a1; no = p.N[~pale[p.i]]; o = np.array([sx * .75, .15, .3]); o -= a1 * (o @ a1); o /= np.linalg.norm(o); c = np.cross(o, a1); side = q @ c; out = (p.N @ o) > -.1; lo_, hi_ = np.percentile(along, (1, 99)); mid = np.median(side[out])
            v, pal, r, m = stiff(p, side, along, D, 4, .10); k_, d = bar(side - mid, along - (lo_ + .42 * (hi_ - lo_)), .0125, .062 * k); k_ = k_ * out; ring = step(.0034, .0022, np.abs(d - .0004) + .001) * out
            yield p, [(None, (v, pal, r, m), []), marks(p, ring * (1 - k_ * 0)), (k_ * step(-.0010, -.0020, d), (full(p, .22) + .05 * p.N[:, 2], INSIDE, full(p, .9), full(p, 0)), []), (~out & ~pale[p.i], light(p, p.u, p.v, 9, -.05, INSIDE), []), (pale[p.i], cream(p), [])]
