"""Echohewn Mantle, painted by plan. Colors follow Collin's review of 27 December 2026: dusty violet and warm ivory, between the standard's #9788b0 / #e6dcc2 and the concept sheet's plum.
Two cloths carry the design. The stiff one (mantle, collar, apron, hood, sleeve flap) has flat tone, a stitched line inside its border and the slots and flutes. The light one (robe, sleeves, tails) has soft folds and long pale streaks.
Slots and flutes are plain woven marks: a pair of short slots, three thin lines. Never notes, letters or relic plates."""
from paint_armor import *
from steel import soft
from stillwaterserpent import near, curve, folds, JOINT, ARM
SIZE = dict(head=512, torso=1024, hands=512, legs=1024, feet=512); TARGET = ('robe', '#877189'); STEEL_IDS = dict(head=[0], torso=[1, 15, 16], hands=[0], legs=[0], feet=[0])
ROBE = ('#2b222f', '#5c4c60', '#877189', '#a893aa', '#cbbcca'); STIFF = ('#1b141e', '#3d2f41', '#5f4c63', '#806c84', '#b09fb2'); INSIDE = ('#130e15', '#281e2b', '#433548', '#5f4d65', '#806d86')
CREAM = ('#6a5a44', '#a79378', '#d6c4a8', '#e8dac2', '#f6eedf'); HORN = ('#3a2a1b', '#8a6f4b', '#d6c6a0', '#ede2c6', '#fbf6e6'); STRAP = ('#150d09', '#2c1b12', '#4a3021', '#7b5940', '#b08f70')
full = lambda p, x: np.full(len(p.i), x, F)
def grain(p, k=1.): return k * (.012 * p.brush(.0022, .0022, 9) + .010 * p.brush(.0016, .012, 4))
def streaks(p, x, along, seed, wide=.013, long=.30):
    """The standard's long vertical light streaks: thin, uneven, and only where the cloth hangs."""
    n = noise(P3(x / wide, along / long, seed), 71) + .5 * noise(P3(x / wide * 2.3, along / long * 1.6, seed), 72); return step(.25, 1.1, n)
def light(p, x, along, seed=0, base=0., pal=ROBE):
    """Soft, thin wool: rounds gently, catches light in long streaks, matte."""
    broad = noise(P3(x / .075, along / .40, seed), 73); v = .52 + base + .10 * p.N[:, 2] + .060 * broad + .048 * streaks(p, x, along, seed, .017) - .035 * streaks(p, x + .021, along, seed + 3, .020) + grain(p); return v - shade(p, .34, .22), pal, full(p, .86), full(p, 0)
def stiff(p, x, along, D, seed=0, base=0., pal=STIFF):
    """Thick fulled wool: flat planes, hardly any fold, a dark step beside its cream border and one stitched line inside it. D: metres to the cream border."""
    v = .435 + base + .065 * p.N[:, 2] + .045 * noise(p.P / .10, 74 + seed) + .035 * streaks(p, x, along, seed, .012, .24) - .035 * streaks(p, x + .015, along, seed + 5, .014, .24) + grain(p, 1.2); v = v - .13 * gauss(D - .001, .0035) - .05 * gauss(D - .004, .010)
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

BOOT = ('#1c110b', '#46301f', '#765339', '#9a7453', '#c39f79'); TROUSER = ('#1a110c', '#3a281c', '#5e4431', '#7d5f47', '#a08366'); LINING = ('#50402f', '#93795f', '#c3aa8e', '#d8c4aa', '#eee1cd')
def hang(p, C, top, fade, amt=1., seed=0):
    """Folds of a hanging skirt: born at the belt, uneven, wider as they fall, gone where the cloth hangs free. Follows the flare, so nothing runs straight down like a column."""
    a = np.arctan2(p.P[:, 0] - C[0], -(p.P[:, 1] - C[1])); z = p.P[:, 2]; x = a * .19 + .006 * noise(P3(a / .5, z / .22, seed), 86); f = noise(P3(x / .026, z / .60, seed), 87); g = step(fade, top, z) ** 1.3; long = noise(P3(x / .060, z / .9, seed + 7), 88)
    return a, amt * (.30 * f * g + .20 * long + .10 * step(.35, .8, f) * g - .12 * step(.45, .9, -f) * step(.0, .35, g))
def drape(p, C, top, amt=1., seed=0):
    """The skirt's folds, each placed on its own: they leave the belt narrow and dark, open as they fall, bend a little, and end at different heights. Lit ridge on one side, soft valley beside it. Uneven spacing, so they never read as a fluted column."""
    g = np.random.default_rng(40 + seed); a = np.arctan2(p.P[:, 0] - C[0], -(p.P[:, 1] - C[1])); z = p.P[:, 2]; R = np.hypot(p.P[:, 0] - C[0], p.P[:, 1] - C[1]); v = np.zeros(len(a), F); at = -np.pi + g.uniform(0, .2); n = 0
    while at < np.pi:
        L = (1.30, .34, 1.15, .24, .72)[n % 5] * g.uniform(.85, 1.1); fall = (top - z) / L; w = (.006 + .030 * fall.clip(0, 1) ** .8) * g.uniform(.85, 1.15); x = np.angle(np.exp(1j * (a - at - .05 * g.uniform(-1, 1) * fall))) * R - .010 * np.sin(fall * 3.2 + n) * fall; k = 1.25 * amt * step(1., .62, fall) * step(-.02, .03, fall) * (1 - .35 * fall.clip(0, 1)) * (.9 + .25 * noise(p.P / .09, 200 + n))
        v = v + k * (.15 * gauss(x + 1.5 * w, w) - .21 * gauss(x, .75 * w) - .05 * gauss(x - 1.6 * w, 1.3 * w)); at += g.choice([.20, .30, .42, .26]) * g.uniform(.85, 1.15); n += 1
    return v
def body(p, z, lo, k):
    """Robe body: gathers the belt pulls up into the cloth, short and long, gone by mid chest."""
    v = np.zeros(len(z), F); R = np.hypot(p.P[:, 0], p.P[:, 1] - .02); a = np.arctan2(p.P[:, 0], -(p.P[:, 1] - .02))
    for n, (at, L, amt) in enumerate(((.62, .15, 1.), (.95, .09, .8), (1.32, .19, 1.1), (1.75, .11, .8), (2.15, .17, 1.), (2.52, .08, .7), (2.86, .20, .9))):
        for sx in (1, -1): t = (z - lo) / (L * k * (1 + .12 * sx * np.sin(n * 2.1))); x = np.angle(np.exp(1j * (a - sx * at + .07 * sx * t * np.cos(n)))) * R; w = .0055 + .010 * t.clip(0, 1); g = amt * step(1., .35, t); v = v + g * (.13 * gauss(x + 1.5 * w, w) - .19 * gauss(x, .75 * w))
    return v
def boot(p, base=0., stitch=True):
    """Soft, oiled hide: matte, rubbed pale where it creases and scuffed near the ground."""
    v, pal, r, m = leather(p, BOOT, stitch, .66, .8); z = p.P[:, 2]; return v + base + .05 * noise(p.P / .035, 89) - .10 * step(.035, .0, z) + .07 * step(.3, .9, noise(p.P / .018, 90)) * step(.07, .02, z), pal, r, m
def strips(p, w=.021, seed=0, turn=.012):
    """Linen wound round and round: each turn laps over the last, with a dark line under its edge, a pale edge and soft creases along the strip."""
    th = p.u / p.R; q = (p.v + turn * np.sin(th + seed) + turn * th / np.pi + .0025 * noise(P3(np.cos(th) * 2, np.sin(th) * 2, p.v / .03), 91)) / w; f = q - np.floor(q); k = np.floor(q); v, pal, r, m = cream(p, -.02, .5)
    tone_ = np.sin(k * 12.9898 + seed) * 43758.5453; tone_ = tone_ - np.floor(tone_); v = v + .05 * (tone_ - .5) + .11 * (f - .5) - .24 * step(.10, .0, f) + .09 * gauss(f - .93, .05) + .045 * noise(P3(th * 1.6, p.v / .004, seed), 92); return v, pal, r, m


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
        p = whole(1); x, y, z = p.P.T; v, pal, r, m = light(p, p.u, p.v, 1); lo, hi = z.min(), z.max(); t = (z - lo) / (hi - lo); v = v + body(p, z, lo, k) + .07 * noise(P3((p.u + .35 * z) / .07, z / .25, 6), 97)      # gathers that start at the belt
        for a, b in ((.100, .068),): sx = np.abs(x) - k * (b + (a - b) * t); v = v + (-.13 * gauss(sx, .0016) + .06 * gauss(sx - .004, .002)) * step(-.05, .0, -np.abs(p.N[:, 0]) + .95)
        yield p, [(None, (v, pal, r, m), []), (pale[p.i], cream(p), [])]
        p = whole(2, lo=.86); x, y, z = p.P.T; lo, hi = z.min(), z.max(); t = (z - lo) / (hi - lo); v = .52 + .08 * p.N[:, 2] + .03 * noise(p.P / .05, 75) + grain(p, .7) - shade(p, .30, .18); pal, r, m = CREAM, full(p, .82), full(p, 0); v = v - .20 * gauss(x, .0016) + .05 * gauss(np.abs(x) - .0048, .0024)      # the closing line
        for x0, x1, top_, amt in ((.024, .040, .52, 1.), (-.018, -.036, .44, .9), (.044, .052, .30, .7)):      # soft folds the belt pulls into the cloth: they rise, lean outward and die by mid chest
            e = x - k * (x0 + (x1 - x0) * t / top_ + .003 * np.sin(t * 9 + x0 * 90)); w = .0045 + .009 * t / top_; g = amt * step(top_, top_ * .15, t); v = v - .13 * g * gauss(e, w) + .09 * g * gauss(e - 1.7 * w * np.sign(x0), w * 1.1)
        yield p, [(None, (v, pal, r, m), [])]
        # the mantle: outside stiff and flat, inside dark, marks front and back
        p = whole(3, lo=.82); x, y, z = p.P.T; D = band(p); rad = p.P - np.array([0, .03, 1.30 if man else 1.26]); out = (p.N * rad).sum(1) > 0; v, pal, r, m = stiff(p, p.u, p.v, D, 2)
        top = (z - z.min()) / np.ptp(z); v = v + .035 * gauss(top - .62, .16) - .05 * step(.45, .05, top) - .04 * step(.85, 1., top); front, back = out & (y < .03) & (p.N[:, 1] < .15), out & (y > .03) & (p.N[:, 1] > .0); on = np.zeros(len(x), F); zc = s.P[s.C == 7][:, 2].min() + .004
        for sx in (1, -1):      # hers sit higher and nearer the middle: her horn tips swing over the lower chest in the walk
            for n, xc in enumerate((.092, .118) if man else (.068, .090)): q, d = bar(sx * x - xc * k, z - zc - (0 if man else .025) + .006 * n, .0085, .058 * k if man else .045, .12); on = np.maximum(on, q * front); v = v - .15 * gauss(d - .0018, .0017) * front
        zb = z.min() + .175 * k
        for xc, h in ((-.030, .105), (0, .160), (.030, .105)): q = flute(x - xc * k, z - zb, h * k, .0062); on = np.maximum(on, q * back); v = v - .11 * gauss(np.abs(x - xc * k) - .0045, .0018) * back * (np.abs(z - zb) < h * k / 2.1)
        inn = light(p, p.u, p.v, 6, -.06, INSIDE); yield p, [(None, (v, pal, r, m), []), marks(p, on), (~out, inn, []), (pale[p.i], cream(p), [])]
        p = whole(4, lo=.72); D = band(p); yield p, [(None, stiff(p, p.u, p.v, D, 3), []), (pale[p.i], cream(p), [])]
        p = whole(5, lo=.70); v, pal, r, m = light(p, p.u, p.v, 7, -.03, INSIDE); yield p, [(None, (v, pal, r, m), []), (pale[p.i], cream(p), [])]
        p = whole(6, lo=.62); yield p, [(None, cream(p, -.03), [])]
        for i, sx in ((7, 1), (8, -1)):
            c = s.P[s.C == i]; ax = np.linalg.eigh(np.cov((c - c.mean(0)).T))[1][:, 2]; ax = ax if ax[1] < 0 else -ax; p = whole(i, Line(c, ax), .72); t = (p.P - c.mean(0)) @ ax; t = (t - t.min()) / np.ptp(t); yield p, [(None, horn(p, t), [])]
        for i in range(9, 13): p = whole(i, lo=.6); v = .50 + .13 * p.N[:, 2] + .05 * noise(p.P / .01, 84) + .16 * gauss(p.d, .0014) - shade(p); yield p, [(None, (v, STRAP, full(p, .58), full(p, 0)), [])]
        for i in (13, 14):
            p = whole(i, lo=.7); yield p, [(None, horn(p, full(p, .75)), [])]
        for sx, sl, cu, fl in ((1, 15, 17, 19), (-1, 16, 18, 20)):
            flip = np.array([sx, 1, 1.]); A, B, C = (np.array(J[n]) * flip for n in ('shoulder', 'elbow', 'wrist')); a2 = (C - B) / np.linalg.norm(C - B); a1 = (B - A) / np.linalg.norm(B - A)
            p = whole(sl, limb(s.P[s.C == sl])); v, pal, r, m = light(p, p.u, p.v, 8 + sl); h = near(p.P, s.P[s.C == cu], 12); th = p.u / p.R; v = v + folds(p, s.body, 'shoulder', 'elbow', 'wrist', (0, -1, 0), ARM, sx) * 1.15
            v = v + .15 * noise(P3(np.cos(th) * 3.2, np.sin(th) * 3.2, sl), 85) * step(.075, .010, h) - .10 * gauss(h, .006); yield p, [(None, (v, pal, r, m), []), (pale[p.i], cream(p), [])]      # gathered into the cuff
            p = whole(cu, limb(s.P[s.C == cu]), .62); v, pal, r, m = cream(p); v = v - .09 * gauss(np.abs(p.t - .5) - .36, .05); yield p, [(None, (v, pal, r, m), [])]
            p = whole(fl, lo=.78); D = band(p); q = p.P - A; along = q @ a1; no = p.N[~pale[p.i]]; o = np.array([sx * .75, .15, .3]); o -= a1 * (o @ a1); o /= np.linalg.norm(o); c = np.cross(o, a1); side = q @ c; out = (p.N @ o) > -.1; lo_, hi_ = np.percentile(along, (1, 99)); mid = np.median(side[out])
            v, pal, r, m = stiff(p, side, along, D, 4, .02); k_, d = bar(side - mid, along - (lo_ + .42 * (hi_ - lo_)), .0125, .062 * k); k_ = k_ * out; ring = step(.0034, .0022, np.abs(d - .0004) + .001) * out
            yield p, [(None, (v, pal, r, m), []), marks(p, ring * (1 - k_ * 0)), (k_ * step(-.0010, -.0020, d), (full(p, .22) + .05 * p.N[:, 2], INSIDE, full(p, .9), full(p, 0)), []), (~out & ~pale[p.i], light(p, p.u, p.v, 9, -.05, INSIDE), []), (pale[p.i], cream(p), [])]
    elif s.slot == 'legs':
        J = JOINT[s.body]; k = 1. if man else .86; top = s.P[s.C == 1][:, 2].max(); C = (0., .025); rad = lambda p: ((p.P[:, 0] - C[0]) * p.N[:, 0] + (p.P[:, 1] - C[1]) * p.N[:, 1]) / np.hypot(p.P[:, 0] - C[0], p.P[:, 1] - C[1])
        # trousers: brown below, dark violet above mid thigh, so a glimpse beside the apron or above the belt stays quiet
        p = whole(0, lo=.72); z = p.P[:, 2]; v, pal, r, m = cloth(p, TROUSER, .8); mid = (J['hip'][2] + J['knee'][2]) / 2; w = step(mid - .10, mid + .02, z + .015 * noise(p.P / .04, 93)); yield p, [(None, (v, pal, r, m), []), (w, (v - .10, INSIDE, r, m), [])]
        # front: cream pleats behind, stiff apron before them
        p = whole(1, lo=.87); vi = s.P[(s.C == 1) & ~pale]; near_ = near(p.P, vi, 8); on = pale[p.i]; apron = ~on | (near_ < .0125 * k + .002); x, y, z = p.P.T; a, h = hang(p, C, top, top - .45, .5, 1)
        v = .52 + .08 * p.N[:, 2] - .06 * np.abs(p.N[:, 0]) ** 1.5 + .035 * noise(p.P / .07, 75) + .5 * h - .05 * step(.24, .16, z) + grain(p, .6) - shade(p, .34, .20); pal, r, m = CREAM, full(p, .82), full(p, 0)
        lo = vi[:, 2].min(); e = apron & on & ((np.abs(x) > .042 * k) | (z < lo + .07)); D = near(p.P, p.P[e], 6); c = stiff(p, x, z, np.where(apron, D, 1.), 5); ln = np.zeros(len(x), F); vv = c[0]; zc = lo + .47 * (top - lo); fr_ = p.N[:, 1] < -.2
        for xc, hh in ((-.0215, .150), (0, .215), (.0215, .150)): q = flute(x - xc * k, z - zc, hh * k, .0068); ln = np.maximum(ln, q * fr_ * ~on); vv = vv - .11 * gauss(np.abs(x - xc * k) - .0050, .0020) * (np.abs(z - zc) < hh * k / 2.1)
        yield p, [(None, (v, pal, r, m), []), (apron, (vv, c[1], c[2], c[3]), []), marks(p, ln * apron), (apron & on, cream(p, .03), [])]
        for i in (2, 3, 4):
            p = whole(i, lo=.78); a, h = hang(p, C, top, top - .5, .35, i); h = h + drape(p, C, top, .95, i); v, pal, r, m = light(p, a * .19, p.P[:, 2], i, -.09); x = p.P[:, 0]; lay = [(None, (v + h, pal, r, m), [])]
            under = .13 * step(.075, .012, near(p.P, s.P[(s.C >= 5) & (s.C <= 8)], 30)); h = h - under; lay = [(None, (v + h, pal, r, m), [])]      # the layers above keep it in their shade
            if i == 4: l_ = step(.0036, .0024, np.abs(x)); lay = [(None, (v + h - .13 * gauss(np.abs(x) - .0050, .0022), pal, r, m), []), marks(p, l_)]
            yield p, lay
        for i in range(5, 11):
            p = whole(i, lo=.84); up = .84 + .14 * step(top - .26, top - .12, p.P[:, 2]); p.ao, p.al = np.maximum(p.ao, up), np.maximum(p.al, up); on = pale[p.i]; inn = rad(p) < -.25; D = near(p.P, s.P[(s.C == i) & pale & (((s.P[:, 0] - C[0]) * s.N[:, 0] + (s.P[:, 1] - C[1]) * s.N[:, 1]) > 0)], 10); a, h = hang(p, C, top, top - (.55 if i < 7 else .40 if i < 9 else .16), {5: .4, 6: .4, 7: .35, 8: .35, 9: .3, 10: .3}[i], i); h = h + drape(p, C, top, 1. if i < 9 else .6, 20 + (i + 1) // 2)
            v, pal, r, m = light(p, a * .19, p.P[:, 2], i, {5: -.055, 6: -.055, 7: .02, 8: .02, 9: .0, 10: .0}[i]); h = h - (.15 * step(.105, .012, near(p.P, s.P[(s.C == 7) | (s.C == 8)], 30)) if i < 7 else 0.); v = v + h - .12 * gauss(D - .001, .0035) - .05 * gauss(D - .004, .010); lv = cream(p, -.05, .3); q = (lv[0] + h * .6 + .05 * streaks(p, a * .19, p.P[:, 2], i + 9), LINING, lv[2], lv[3])
            yield p, [(None, (v, pal, r, m), []), (on & ~inn, cream(p), []), (on & inn, q, []), (~on & inn, (v - .12, INSIDE, r, m), [])]
        for i in (11, 12):
            p = whole(i, lo=.74); th = np.arctan2(p.P[:, 0], -p.P[:, 1]); z = p.P[:, 2]; t = (z - z.min()) / np.ptp(z); q = noise(P3(th * 1.1, (t + .22 * np.sin(th + i)) / .30, i), 95); c = stiff(p, th * .15, z, full(p, 1.), 6, -.04); yield p, [(None, (c[0] + .10 * q - .07 * step(.3, .8, -q), c[1], c[2], c[3]), [])]
        for i in (13, 14): p = whole(i, lo=.7); yield p, [(None, horn(p, full(p, .66) + .12 * noise(p.P / .02, 96)), [])]
    elif s.slot == 'hands':
        for i in range(8):
            p = whole(i, limb(s.P[s.C == i]), .70); c = strips(p, {0: .021, 1: .021, 2: .018, 3: .018, 4: .020, 5: .020, 6: .030, 7: .030}[i], i // 2 * 1.7, .010 if i < 4 else .014); yield p, [(None, c, [])]
    elif s.slot == 'feet':
        for i in range(16):
            p = whole(i, limb(s.P[s.C == i]) if i in (8, 9, 10, 11) else down, .68)
            if i >= 14: yield p, [(None, horn(p, full(p, .7)), [])]
            elif i in (6, 7): v, pal, r, m = leather(p, STRAP, False, .74, .6); yield p, [(None, (v - .04, pal, r, m), [])]
            else: yield p, [(None, boot(p, {0: .02, 1: .02, 10: .06, 11: .06, 12: -.05, 13: -.05}.get(i, 0.), i not in (8, 9)), [])]
