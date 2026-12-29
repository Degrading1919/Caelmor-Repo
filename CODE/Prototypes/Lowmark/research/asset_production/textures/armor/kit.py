"""Shared bench for the armor families after the three benchmarks: finds each plate's own space and pairs left with right. It holds no look of its own; colors, surfaces and every placed mark live in each set's art file.
An art file gives rows: (name, ids, line, face, recipe, extras). ids: one part, a list, or (left, right) as a tuple. line: body, leg, arm, foot, along, head. face: F front, B back, S outward, U up, N the part's own middle. recipe(p, side) returns a coat.
extras: functions (p, coat, side) -> coat or list of further (mask, coat). Marks are looked up as name_l / name_r, then name."""
from paint_armor import *
from steel import BODY, glove, mud, soft, topmap, between
Q0 = lambda s: (lambda l: (setattr(l, 'm', np.array([0, .005, 0])), l)[1])(Line(s.P, np.array([0, 0, -1.])))


class Lines:
    def __init__(L, s, limbs):
        """limbs: {'leg': (left ids, right ids), 'arm': ..., 'foot': ...}"""
        L.body = BODY; L.head = Q0(s); L.d = {k: [limb(s.P[np.isin(s.C, ids)]) for ids in v] for k, v in limbs.items() if k != 'foot'}
        for k in (0, 1) if 'foot' in limbs else ():
            q = s.P[np.isin(s.C, limbs['foot'][k])]; f = Line(q, np.array([0, 0, -1.])); f.m = q.mean(0); a = Line(q, np.array([0, -1., -.35])); a.m = np.array([(q[:, 0].min() + q[:, 0].max()) / 2, q[:, 1].mean(), .0]); L.d.setdefault('foot', []).append(f); L.d.setdefault('along', []).append(a)
    def get(L, n, k): return L.body if n == 'body' else L.head if n == 'head' else L.d[n][k]


def rows(s, L, A, table):
    for name, ids, line, face, recipe, *extra in table:
        pair = isinstance(ids, tuple)
        for k, i in enumerate(ids if pair else (ids,)):
            if i is None: continue      # a part that exists on one side only
            if not np.isin(s.C, i).any(): continue      # wholly hidden: it owns no texels
            i = i if isinstance(i, list) else [i]; sx = (1, -1)[k] if pair else 0; e = '_' + 'lr'[k] if pair else ''
            f = dict(F=(0, -1, 0), B=(0, 1, 0), S=(sx, .15, 0), C=(sx, .25, .3), U=(0, 0, 1), N=None, R=(0, -1, 0), T=(-.3 * sx, -1, 0))[face[0]]; f = (0, -1, 0) if face[0] == 'U' and line in ('head', 'body') else f; ms = [(m[0], m[1] * .55, *m[2:]) if m[0] == 'light' and m[2] >= 12 else m for m in A.get(name + e, A.get(name, []))]      # broad rubs stay soft; strong ones look scribbled
            p = Plate(s, i, L.get(line, k), f, 'round' if face[0] == 'R' else name + e, 'm' in face); p.side = sx; coats = [(None, recipe(p), ms)]
            for x in extra:
                y = x(s, p, coats[0][1]); coats = coats + y if isinstance(y, list) else [(None, y, ms), *coats[1:]]
            yield p, coats


def raised(rows, low):
    """The mail under a lifted arm keeps a clear middle tone: it lies behind the plates and is never a hole."""
    for p, [(on, (v, *q), x)] in rows: yield p, [(on, (np.where(v < low, low - .15 * (low - v), v), *q), x)]
def under(s, L, recipe, trousers=None, shirt=None, gore=(), z=None, x0=None):
    """The soft layer: every limb wraps its own line, the trunk wraps the body, chest panels behind the armholes continue the shirt."""
    male = s.body == 'male'
    if trousers is not None:
        z = z or (.80 if male else .84); c = np.isin(s.C, np.atleast_1d(trousers)); cuts = [(c & (s.P[:, 0] >= 0) & (s.P[:, 2] < z), L.get('leg', 0)), (c & (s.P[:, 0] < 0) & (s.P[:, 2] < z), L.get('leg', 1)), (c & (s.P[:, 2] >= z), BODY)]
        for k, (sel, l) in enumerate(cuts): s.C[sel] = 200 + k; p = Plate(s, [200 + k], l, None if k < 2 else (0, -1, 0), 'round'); p.name = 'round'; yield p, [(None, recipe(p), [])]
    if shirt is not None:
        x0 = x0 or (.205 if male else .172); up = 1.20 if male else 1.17
        for k, sx in ((0, 1), (1, -1)): sel = (s.C == shirt) & (s.P[:, 0] * sx > x0); l = limb(s.P[sel]); s.C[sel] = 210 + k; L.d.setdefault('sleeve', []).append(l)
        for i, l in ((shirt, BODY), (210, L.d['sleeve'][0]), (211, L.d['sleeve'][1]), *((g, BODY) for g in gore)):
            p = Plate(s, [i], l, (0, -1, 0), 'round'); trunk = i < 200
            if trunk: q = np.abs(p.P[:, 0]) > .09; fy = np.abs(p.N[:, 1]) >= np.abs(p.N[:, 0]); p.u = np.where(q, np.where(fy, p.P[:, 0], p.P[:, 1]), p.u); topmap(p)
            o = step(up - .03, up + .03, p.P[:, 2]) * (1 if trunk else step(.10, .04, np.abs(p.P[:, 0]) - x0)); p.ao = p.ao + o * (p.ao.clip(.72) - p.ao); p.al = p.al + o * (p.al.clip(.62) - p.al); v, pal, r, m = recipe(p); k = armpit(s, p, x0) if i in (shirt, 210, 211) else 0.; v = v + .06 * o; v = v + k * (.10 + .18 * (v - .24) - v); yield p, [(None, (v, pal, r, m), [])]
def armpit(s, p, x0):
    m = s.body == 'male'; x, y, z = np.abs(p.P[:, 0]) * .205 / x0, p.P[:, 1], p.P[:, 2] + (0. if m else .035); return step(.100, .112, x) * step(.205, .180, x) * (step(.055, .085, y) if m else step(.040, .065, y)) * step(1.20, 1.24, z) * step(1.40, 1.36, z)


def edges(p, w=.0017, at=0.): return gauss(p.d - at, w) * p.fade
def rivets(at, w=.0062, lift=1.):
    """Painted dome rivets at (across, down): a dark seat, a dome lit from above."""
    def f(s, p, c):
        v, pal, r, m = c
        for x, y in at: dx, dy = p.u - x * p.w, p.v - y * p.h; d = np.hypot(dx, dy); on = ~p.back if p.name != 'round' else 1; v = v + on * lift * (-.20 * gauss(d - w * 1.12, w * .22) - .07 * step(w * 2.2, w, d) * (dy > 0) + step(w, w * .86, d) * (.10 - .16 * dy / w))
        return v, pal, r, m
    return f
def stain(mask, v, pal, r=.88, m=.10):
    """A thin second color over the first: mask(s, p) in 0..1."""
    return lambda s, p, c: [(mask(s, p).clip(0, 1), (v + .55 * (c[0] - .5), pal, np.full(len(p.i), r, F), np.full(len(p.i), m, F)), [])]
def slit(p): return np.full(len(p.i), .02, F), ('#050506', '#0c0d0f', '#17181b', '#33353a', '#55585e'), np.full(len(p.i), .95, F), np.zeros(len(p.i), F)
def sole(p, pal, h=.0052): c = leather(p, pal, False, .84, .5); return c[0] - .10 + .05 * np.sin(p.P[:, 2] / h * 2 * np.pi) * (np.abs(p.N[:, 2]) < .5), *c[1:]
def calm(recipe):
    """For a layer under another that touches its surface: no edge light, no baked shadow, so a sliver that comes through is not seen."""
    def f(p): p.fade = p.fade * 0; p.ao = p.ao.clip(.86); p.al = p.al.clip(.80); return recipe(p)
    return f
