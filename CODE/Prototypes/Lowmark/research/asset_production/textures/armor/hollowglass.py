"""Art file for Hollowglass: a plain soldier's armor, dull black and a little boring, with pieces of it replaced by red glass. All the contrast belongs to the glass: a dark heart, a narrow bright rim and one hard glint to a piece. Left is the wearer's."""
from kit import *; import kit
BLACK = ('#0c0b0b', '#1f1d1d', '#3b3837', '#696564', '#a9a5a2'); LIP = ('#100f10', '#2a2829', '#524f50', '#878384', '#c4c1bf'); GLASS = ('#130207', '#3d0815', '#7c1424', '#c03842', '#fbc6b8'); STRAP = ('#0d0806', '#201612', '#3b2c25', '#624e43', '#96806f'); HMAIL = ('#0d0c0d', '#242223', '#454243', '#777374', '#aeabaa'); REAR = ('#131111', '#2f2b2b', '#57524f', '#8b8582', '#c6c1bd'); GLOVE_ = ('#0a0909', '#1a1817', '#322f2d', '#5a5552', '#8f8984'); SOLE = ('#0a0908', '#1c1917', '#37322e', '#5f5852', '#928a82')
SIZE = dict(legs=1024, torso=1024, hands=512, feet=512, head=512); TARGET = ('open black steel', '#3b3837')
HIDE_IDS = dict(torso=[1, 2, 3, 4, 5, 6, 7, 16, 17, 18], legs=[*range(5, 13), 19, 20, 22, 23, 24, 25, 34, 35], hands=[6, 8, 9, 10, 11], feet=[*range(0, 6), 8, 9, 10, 11], head=[0, 2, 3])


def black(p, base=0., grad=.13, rim=.8, m=.62):
    """Smooth quiet plate, oiled and dulled: one long fall of tone, hardly any light on the edges, a few thumbed patches. It should look almost boring beside the glass."""
    long = p.brush(.05, .24, 3); big = p.brush(.10, .10, 4); v = .52 + base + grad * (.45 - p.t) + .11 * p.N[:, 2] + .028 * long + .035 * big + .007 * p.brush(.003, .014, 5); brk = step(-.7, .4, noise(P3(p.along * .4, p.along * 0, p.k), 8))
    v += rim * p.fade * (.15 * gauss(p.d, .0016) * (.4 + .6 * brk) + .035 * step(.0075, .0030, p.d)) - .14 * gauss(p.dc, .0024) + rim * p.fade * .05 * gauss(p.dr, .0030); return v - shade(p, .34, .22), BLACK, np.maximum(.57 + .05 * big + .14 * (1 - p.al), .55 + .15 * step(.15, .8, p.N[:, 2])), full(p, m)
full = lambda p, x: np.full(len(p.i), x, F)
def glass(p, base=0., glint=1.):
    """Thick red glass that light does not pass: each broken face its own tone, sinking to a dark heart, a thin bright line on every broken edge, and one hard glint."""
    face = np.round(p.N / .16); h = np.sin(face @ np.array([12.99, 78.23, 37.72])) * 43758.5; h = h - np.floor(h); deep = step(.004, .040, np.minimum(p.d, p.dr + .006)); vein = np.abs(noise(P3(p.u / .050 + .6 * noise(p.P / .05, 92), p.v / .075, p.k), 91)); ring = np.sin(p.d / .0052 * 2 * np.pi / 2.2 + 2 * noise(p.P / .03, 93)) * step(.030, .006, p.d)
    v = .54 + base + .11 * p.N[:, 2] + .13 * (h - .5) - .22 * deep + .055 * step(.10, .0, vein) * deep + .020 * ring + .19 * gauss(p.d, .0013) + .04 * step(.0050, .0020, p.d) + .10 * gauss(p.dr, .0012) - .06 * gauss(p.dc, .003)
    L = np.array([.30, -.62, .72]); sc = p.N @ L + 1.2 * np.minimum(p.d, .03) / .03 * .5 - 9. * (p.d < .010); o = int(np.argmax(sc)) if glint else 0
    if glint and sc[o] > .2: n = p.N[o]; a = np.array([.55, 0, .84]); a = a - n * (n @ a); a /= np.linalg.norm(a); b = np.cross(n, a); q = p.P - p.P[o]; x, y = q @ a, q @ b; same = step(.80, .93, p.N @ n) * (np.abs(q @ n) < .012); ln = min(.030, .8 * float(p.d[o]) + .010); v += glint * same * (.62 * step(.0010, -.0004, np.abs(y) - .0030 * (1 - (x / ln) ** 2).clip(0) ** .5) * (np.abs(x) < ln) + .30 * step(.0008, -.0004, np.abs(y - .0068) - .0011 * (1 - (x / ln / .55) ** 2).clip(0) ** .5) * (np.abs(x) < ln * .55))
    return v - shade(p, .20, .12), GLASS, full(p, .31) + .17 * step(.2, .85, p.N[:, 2]), full(p, 0)
def heat(s, p, c):
    """The steel beside a shard is a shade darker and rougher, where the glass was driven in."""
    ids = GL.get(s.slot, []); q = s.P[np.isin(s.C, ids)]
    if not len(q): return c
    q = q[:: max(1, len(q) // 500)]; d = np.concatenate([np.sqrt(((a[:, None] - q[None]) ** 2).sum(-1).min(1)) for a in np.array_split(p.P, max(1, len(p.P) // 20000))]); k = step(.026, .004, d + .004 * noise(p.P / .014, 94)); return c[0] - .15 * k, c[1], c[2] + .14 * k, c[3] * (1 - .4 * k)
GL = dict(torso=[8, 10, 12, 14], legs=[13, 15], head=[4, 6])
chain = lambda p: (lambda c: (c[0], HMAIL, c[2] + .06, c[3]))(mail(p)); lip = lambda p: (lambda c: (c[0], LIP, c[2], c[3]))(black(p, .05, .05, 1.2)); strap = lambda p: leather(p, STRAP, True, .66); iron = lambda p: (lambda c: (c[0], LIP, c[2], c[3]))(black(p, .0, .03, .9)); BK = lambda b=0., **k: lambda p: black(p, b, **k)
def rear(b=0., **k):
    """Back plates carry no glass, so their own three tones and a clear pale edge have to hold them apart."""
    def f(p): v, _, r, m = black(p, b, **{**dict(rim=1.9, grad=.24), **k}); return v, REAR, r, m
    return f
def tucked(p):
    """The lower back plate. Its upper part lies under the back plate and pushes through it for a moment in the run, so up there it carries that plate's tone."""
    v, pal, r, m = rear(-.13, grad=.08)(p); up = step(.78, .62, p.t); return v + up * (np.maximum(v, .43) - v), pal, r, m
def belt(s, p, c):
    from steel import holes; return holes(p, c)
dirt = lambda s, p, c: mud(p, c)

TORSO = {'chest': [('glow', .5, 70, (-.35, .3)), ('light', .6, 14, (-.62, .5), (-.5, .7)), ('cut', .6, 1.3, (-.55, .30), (-.34, .42))], 'back': [('glow', .5, 70, (-.2, .4)), ('light', .6, 15, (-.42, .55), (-.32, .72)), ('dent', .6, 13, (.30, .55))], 'cap': [('light', .7, 13, (-.12, .30), (.16, .28)), ('dent', .7, 11, (.2, .55))]}
LEGS = {'belt': [('light', .6, 5, (.16, .30), (.30, .34)), ('light', .4, 4, (-.7, .3), (-.5, .35)), ('dark', .8, 6, (.12, .15), (.12, .85)), ('dark', .8, 6, (-.12, .15), (-.12, .85))], 'over': [('glow', .5, 50, (0, .4)), ('dent', .6, 12, (.2, .6))], 'broad': [('glow', .5, 60, (.1, .4)), ('light', .5, 15, (-.35, .5), (-.2, .62))], 'greave_l': [('dent', .6, 11, (.2, .5)), ('dusk', .5, 40, (0, .97))], 'greave_r': [('cut', .6, 1.3, (-.25, .45), (0, .55)), ('dusk', .5, 40, (0, .97))], 'knee': [('light', .7, 8, (-.15, .35), (.15, .4))]}
HANDS = {'fore': [('light', .6, 11, (-.1, .25), (.1, .38)), ('cut', .7, 1.4, (-.18, .5), (.10, .62))], 'plate': [('light', .6, 5, (-.3, .5), (.3, .5))]}
FEET = {'toe': [('light', .7, 8, (-.2, .42), (.2, .45)), ('dent', .5, 8, (.3, .6))], 'heel': [('light', .5, 7, (-.2, .5), (.1, .55))]}
HEAD = {'skull': [('glow', .6, 45, (-.3, .3)), ('dent', .6, 9, (-.45, .5)), ('light', .5, 10, (-.6, .3), (-.5, .45))], 'cheek_r': [('cut', .6, 1., (-.2, .4), (.0, .6))], 'cheek_l': [('light', .5, 5, (0, .4), (.1, .6))]}


def plates(s):
    two = lambda a: (a, a + 1)
    if s.slot == 'torso':
        L = Lines(s, {'arm': ([16, 19], [17, 18])}); yield from raised(under(s, L, chain, shirt=0, gore=(20, 21)), .50)
        yield from kit.rows(s, L, TORSO, [('waist', 1, 'body', 'F', BK(-.03, grad=.06)), ('chest', 2, 'body', 'F', lambda p: (soft(p, .70), black(p, .01, .15))[1], heat), ('waist', 3, 'body', 'B', tucked), ('back', 4, 'body', 'B', lambda p: (soft(p, .70), rear(-.03)(p))[1], heat), ('collar', 5, 'body', 'R', BK(.0, grad=.05)), ('ring', 6, 'body', 'R', rear(.04, grad=.03)), ('ring', 7, 'body', 'R', BK(.02, grad=.03)), *(('shard', i, 'body', 'N', glass) for i in (8, 10, 12, 14)), *(('lip', i, 'body', 'N', lip) for i in (9, 11, 13, 15)), ('band', two(16), 'arm', 'S', BK(.0, grad=.06)), ('cap', (None, 18), 'arm', 'C', rear(.05, grad=.20)), ('slab', (19, None), 'arm', 'C', glass)])
    elif s.slot == 'legs':
        L = Lines(s, {'leg': ([22], [23])}); yield from under(s, L, chain, trousers=0)
        yield from kit.rows(s, L, LEGS, [('belt', 1, 'body', 'R', strap, belt), ('buckle', 2, 'body', 'F', iron), ('tongue', 3, 'body', 'F', iron), ('gap', 4, 'body', 'N', chain), ('leaf', (5, 6), 'body', 'N', BK(-.02)), ('leaf_b', (7, 8), 'body', 'N', rear(-.20, grad=.12)), ('leaf_b', 9, 'body', 'B', rear(-.14, grad=.14)), ('leaf', 10, 'body', 'N', BK(.0)), ('over', 11, 'body', 'N', BK(.03), heat), ('broad', 12, 'body', 'B', rear(-.09, grad=.22)), *(('shard', i, 'body', 'N', glass) for i in (13, 15)), *(('lip', i, 'body', 'N', lip) for i in (14, 16)),
            ('strap', two(17), 'leg', 'R', strap), ('knee', (None, 19), 'leg', 'F', BK(.02, grad=.16)), ('cup', (20, None), 'leg', 'F', BK(-.01)), ('kneeglass', (21, None), 'leg', 'F', glass), ('greave', two(22), 'leg', 'R', BK(.0)), ('cuff', two(24), 'leg', 'R', BK(.03, grad=.05)), *(('strap', two(i), 'leg', 'R', strap) for i in (26, 30)), *(('buckle', two(i), 'leg', 'N', iron) for i in (28, 32)), ('ankle', two(34), 'leg', 'R', BK(.01, grad=.05))])
    elif s.slot == 'hands':
        L = Lines(s, {'arm': ([7], [6])})
        for k in (0, 1): p = Plate(s, [k], L.get('arm', k), ((1, -1)[k], .15, 0), 'round'); yield p, [(None, glove(s, p, k, 10, GLOVE_), [])]
        yield from kit.rows(s, L, HANDS, [('strap', (2, 4), 'arm', 'S', strap), ('strap', (3, 5), 'arm', 'S', strap), ('fore', (None, 6), 'arm', 'S', BK(.01, grad=.15)), ('foreglass', (7, None), 'arm', 'S', glass), ('plate', two(8), 'arm', 'S', BK(.0, grad=.06), lambda s, p, c: between(p, c)), ('plate', two(10), 'arm', 'S', BK(.03, grad=.06))])
    elif s.slot == 'feet':
        L = Lines(s, {'foot': ([4], [5])})
        yield from kit.rows(s, L, FEET, [('toe', two(0), 'along', 'U', BK(.03, grad=.06), dirt), ('shoe', two(2), 'along', 'U', BK(-.02, grad=.05), dirt), ('heel', two(4), 'foot', 'R', BK(.0), dirt), ('sole', two(6), 'foot', 'R', lambda p: sole(p, SOLE)), ('lame', two(8), 'along', 'U', BK(.02, grad=.05), dirt), ('lame', two(10), 'along', 'U', BK(.02, grad=.05), dirt)])
    else:
        L = Lines(s, {})
        yield from kit.rows(s, L, HEAD, [('skull', 0, 'head', 'F', lambda p: (soft(p, .72), black(p, .02, .13))[1], heat), ('slit', 1, 'head', 'F', slit), ('cheek', two(2), 'head', 'F', BK(-.01), heat), *(('shard', i, 'head', 'N', glass) for i in (4, 6)), *(('lip', i, 'head', 'N', lip) for i in (5, 7)), ('chain', 8, 'head', 'R', chain)])
