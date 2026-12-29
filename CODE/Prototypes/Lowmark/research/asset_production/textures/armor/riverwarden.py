"""Art file for Riverwarden linen: thin slate-blue linen in layers that run round the body like water round a stone. Folds follow the slant of the hems, every hem is darker as if damp, with a thin silver line; the under-robe has none. Woven green sash, one drop of Riverglass. Left is the wearer's."""
from softs import *; import kit
LINEN = ('#0e151d', '#22323f', '#435b6e', '#73899a', '#b3c1c9'); DEEP = ('#0a1016', '#19262f', '#2f4250', '#526675', '#8a9aa5'); SASH = ('#13160c', '#2d351d', '#525f39', '#838f63', '#b9c29b'); SILVER = ('#2b3236', '#5a656b', '#8f9a9f', '#c0c8ca', '#eaeeec'); WRAP = ('#0d0e10', '#212429', '#3b4047', '#636971', '#979da3'); BOOT = ('#0c0d0f', '#212326', '#3d4045', '#666a6f', '#9a9da0'); RIVERGLASS = ('#08201f', '#17504c', '#3b8b82', '#7cc3b6', '#e6faf2'); SOLE = ('#0a0a0b', '#1b1b1d', '#343437', '#58595c', '#87888b')
SIZE = dict(legs=1024, torso=1024, hands=512, feet=512, head=512); TARGET = ('open linen', '#435b6e')
HIDE_IDS = dict(torso=[6, 7], legs=[3], hands=[0], feet=[0], head=[0])


def linen(p, base=0., pal=LINEN, folds=.8, across=.075):
    """Thin washed linen: many soft narrow folds, a slub thread here and there, a cool clear light on top."""
    v, pal, r, m = cloth(p, pal, base, weave=.0021, folds=folds, across=across, seed=151, r=.88, slub=1.1); th = step(.95, 1.3, noise(P3(p.u / .0022, p.v / .05, p.k), 152)); return v + .035 * th, pal, r, m
def flow(turn, amt=.10, z0=1.04, n=10):
    """Long folds that start at the sash and run down and round to one side."""
    def f(s, p, c):
        P = p.P; a = np.arctan2(P[:, 0], -(P[:, 1] - .02)); z = z0 - P[:, 2]; w = noise(P3(np.sin(a) / .5, np.cos(a) / .5, z / .32), 153); wide = noise(P3(np.sin(a) / .22, np.cos(a) / .22, z / .28), 154); g = np.sin(n * (a + turn * z * 1.5) + 2.6 * w); g = np.sign(g) * np.abs(g) ** .8; v, pal, r, m = c; return v + amt * g * step(.02, .22, z) * (.45 + .55 * step(-.5, .4, wide)) + .03 * wide, pal, r, m
    return f
def hem(silver=1., damp=1.):
    """The thin silver line the model carries, and the damp dark of the cloth behind it. The inside of each turned fold keeps nearly the tone of the outside, so no thin mark shows between layers."""
    def f(s, p, c):
        K = s.K[p.i]; q = K[:, 0] / K[:, 2].clip(1e-4); k = step(.46, .66, q) * silver; n = noise(p.P / .03, 155); v, pal, r, m = c; wet = p.fade * step(.060, .008, p.d + .010 * n) * step(.35, .8, p.t) * damp; o = step(.10, .45, p.ao); v = np.maximum(v, .40 + .3 * (v - .4)) * (1 - o) + v * o; v = v - .11 * wet; r = r - .16 * wet
        return [(None, (v, pal, r, m), []), (k, (.52 + .10 * p.N[:, 2] + .06 * n - shade(p, .32, .22), SILVER, full(p, .60), full(p, .12)), [])]
    return f
def drop(p):
    """Riverglass: opaque, deep below and clear above, with one small hard light."""
    q = p.P; z = (q[:, 2] - q[:, 2].min()) / np.ptp(q[:, 2]); c = q.mean(0); y = .24 + .34 * step(.75, .05, z) + .10 * p.N[:, 2] + .05 * noise(q / .010, 156); h = np.hypot((q[:, 0] - c[0] - .004), (q[:, 2] - c[2] - .012)) + 9. * (p.N[:, 1] > -.2); return y + .55 * step(.0050, .0036, h) + .10 * gauss(1 - np.abs(p.N[:, 1]), .10) - shade(p, .10, .08), RIVERGLASS, full(p, .26), full(p, 0)
def woven(p, base=0.):
    """The sash: a flat plait of soft green cloth, each strand rounded, threads along it."""
    v, pal, r, m = cloth(p, SASH, base, weave=.0030, folds=.5, across=.016, seed=157, r=.90, slub=1.5); return v + .06 * p.fade * gauss(p.d - .004, .003), pal, r, m
def waves(L, sy):
    def f(s, p, c):
        out = []; up = 0. if s.body == 'male' else .01
        for x, z, w, h, k in L:
            t = np.linspace(0, 1, 34); out += line_at(s, p, [(x + (a - .5) * w, z + up + h * np.sin(2 * np.pi * (.85 * a + .05)) * (1 - .4 * a) + .25 * h * a, .15 + .85 * np.sin(np.pi * a) ** .7) for a in t], k, sy, SILVER, .50, .66, .1, .8)
        return out
    return f
I = lambda b=0., **k: lambda p: linen(p, b, **k); U = lambda b=0., **k: lambda p: linen(p, b, DEEP, **k); W = lambda b: lambda p: cloth(p, WRAP, b, weave=.0020, folds=.5, across=.02, slub=1.6); B = lambda b=0., **k: lambda p: hide(p, BOOT, b, **{**dict(crease=.8), **k}); SV = lambda p: metal(p, SILVER, -.06, .50, .55)
def chestfolds(turn):
    """Folds from the shoulder into the sash, slanting with the front that lies on top."""
    def f(s, p, c): q = p.P; w = noise(q / .11, 158); x = q[:, 0] + turn * (q[:, 2] - 1.2); v, pal, r, m = c; return v + .085 * np.sin(x / .034 * 2 * np.pi / 1.5 + 1.8 * w) * step(1.36, 1.24, q[:, 2]) * (.5 + .5 * step(-.4, .5, noise(q / .09, 159))), pal, r, m
    return f

FEET = {'toe': [('light', .8, 10, (-.2, .42), (.2, .45))], 'vamp': [('light', .5, 8, (-.3, .5), (.3, .5))]}


def plates(s):
    two = lambda a: (a, a + 1); wet = lambda s, p, c: mud(p, c); H = hem()
    if s.slot == 'torso':
        L = Lines(s, {'arm': ([13], [14])})
        yield from kit.rows(s, L, {}, [('shirt', [0, 1, 2], 'body', 'R', I(-.03)), ('back', 3, 'body', 'B', U(.04)), ('front', 4, 'body', 'F', I(-.02, folds=.2), chestfolds(-.35)), ('front', 5, 'body', 'R', I(.01, folds=.2), chestfolds(.55), H), ('cape', 6, 'body', 'R', I(.0), H, waves([(.115, 1.235, .13, .013, .0032)], -1), waves([(-.11, 1.255, .14, .013, .0032)], 1)), ('cape', 7, 'body', 'R', I(.03), H), ('neck', 8, 'body', 'R', U(-.02)), ('cowl', 9, 'body', 'R', I(-.01, across=.05)), ('cowl', 10, 'body', 'R', I(.02, across=.05)), ('setting', 11, 'body', 'F', SV), ('drop', 12, 'body', 'F', drop), ('sleeve', two(13), 'arm', 'R', I(.0, across=.06), H), ('edge', two(15), 'arm', 'N', SV_CLOTH), ('edge', two(17), 'arm', 'N', SV_CLOTH), ('inside', two(19), 'arm', 'R', U(.08)), ('under', two(21), 'arm', 'R', W(.0)), ('gore', two(23), 'body', 'S', I(-.04))])
    elif s.slot == 'legs':
        L = Lines(s, {'leg': ([0], [0])})
        yield from kit.rows(s, L, {}, [('leg', 0, 'body', 'R', B(.0)), ('robe', 1, 'body', 'R', U(-.05, folds=0.), flow(-.10, .11, 1.04, 13), hem(0., .8), waves([(-.02, .165, .34, .014, .0034), (.05, .190, .26, .012, .0026)], -1)), ('left', 2, 'body', 'R', I(-.03, folds=0.), flow(.35, .12), H), ('right', 3, 'body', 'R', I(.02, folds=0.), flow(-.55, .13), H), ('swag', 4, 'body', 'R', lambda p: (setattr(p, 'fade', p.fade * step(.20, .32, p.t)), linen(p, .05, folds=0.))[1], flow(-.9, .12, 1.04, 12), H), ('sash', 5, 'body', 'R', lambda p: woven(p, -.10)), *(('sash', i, 'body', 'R', lambda p: woven(p, .02)) for i in (6, 7, 8)), ('knot', 9, 'body', 'F', lambda p: woven(p, .03)), *(('knot', i, 'body', 'F', lambda p: woven(p, .06)) for i in (10, 11)), *(('tail', i, 'body', 'F', lambda p: woven(p, .02)) for i in (12, 13)), ('cord', 14, 'body', 'F', lambda p: cloth(p, SILVER, -.1, folds=0.)), ('setting', 15, 'body', 'F', SV), ('drop', 16, 'body', 'F', drop)])
    elif s.slot == 'hands':
        L = Lines(s, {'arm': ([0], [1])})
        yield from kit.rows(s, L, {}, [('sleeve', two(0), 'arm', 'R', W(-.05)), *(('wrap', two(i), 'arm', 'R', W((.03, -.02, .05, .0, .03, -.01)[i // 2 - 1])) for i in (2, 4, 6, 8, 10, 12)), ('hand', two(14), 'arm', 'R', W(-.01)), ('hand', two(16), 'arm', 'R', W(.04))])
    elif s.slot == 'feet':
        L = Lines(s, {'foot': ([2], [3])})
        yield from kit.rows(s, L, FEET, [('toe', two(0), 'along', 'U', B(.04), wet), ('heel', two(2), 'foot', 'R', B(-.01), wet), ('vamp', two(4), 'along', 'U', B(.02, stitch=True), wet), ('sole', two(6), 'foot', 'R', lambda p: sole(p, SOLE)), ('shaft', two(8), 'foot', 'R', B(.0)), ('strap', two(10), 'foot', 'R', B(.05))])
    else:
        L = Lines(s, {})
        yield from kit.rows(s, L, {}, [('hood', 0, 'head', 'R', I(.01, across=.06)), ('crown', 1, 'head', 'N', U(.05)), ('wave', 2, 'head', 'N', SV_CLOTH), ('rim', 3, 'head', 'F', SV_CLOTH), ('lining', 4, 'head', 'R', U(-.05)), ('lining', 5, 'head', 'R', U(-.05))])
def SV_CLOTH(p): return .50 + .10 * p.N[:, 2] + .05 * noise(p.P / .03, 160) - shade(p, .32, .22), SILVER, full(p, .62), full(p, .10)
