"""Art file for Dawnmetal: gold that grew in long leaves. Each leaf is one stroke, near-ivory where it faces the sky and deep bronze where it dives under the next; under them bronze, under that dark umber cloth, so the leaves stand off it. One ivory line leads from helmet to hem. No glow. Left is the wearer's."""
from softs import *; import kit
GOLD = ('#3a240f', '#a1783a', '#e4c67e', '#f7e7b8', '#fffbf0'); BRONZE = ('#1d1009', '#54381a', '#8f6630', '#c69c58', '#efd9a2'); IVORY = ('#6b5334', '#c0a678', '#eee0ba', '#fbf4df', '#ffffff'); GARB = ('#0e0a0a', '#271d1b', '#44352f', '#705b4e', '#a08a77'); GLOVE_ = ('#0f0a08', '#2a1c14', '#4a3426', '#785a43', '#a98a6c'); SOLE = ('#0f0a07', '#271b12', '#46331f', '#6e5538', '#9c805c')
SIZE = dict(legs=1024, torso=1024, hands=512, feet=512, head=512); TARGET = ('open dawnmetal', '#e4c67e')
HIDE_IDS = dict(torso=[5, 12, 13, 20, 26, 27], legs=[7, 8, 17, 19, 22, 23], hands=[4, 5, 6, 7], feet=[8, 9], head=[2, 4, 5])


def leaf(p, base=0., grad=.26, rim=1., pal=GOLD, m=.58, sweep=.35, r0=.40):
    """One long leaf: a slow fall of tone from root to tip, currents that run the length of it, a thin worn lip and a deep, clean shadow where the next leaf lies on it."""
    cur = noise(P3(p.u / .050 + .8 * noise(P3(p.u / .12, p.v / .20, p.k), 14), p.v / .34 + sweep * np.abs(p.u) / .10, p.k), 15); big = p.brush(.13, .16, 4)
    v = .505 + base + grad * (.42 - p.t) + .15 * p.N[:, 2] + .04 * np.maximum(-p.N[:, 0], -.4) + .035 * cur + .030 * big + .006 * p.brush(.003, .020, 5)
    v += rim * p.fade * (.15 * gauss(p.d, .0020) * (.55 + .45 * step(-.6, .4, cur)) + .045 * step(.0080, .0030, p.d) - .035 * step(.030, .012, p.d) * step(.007, .011, p.d)) - .16 * gauss(p.dc, .0026)
    r = r0 + .04 * cur + .03 * big - .05 * gauss(p.d, .004) + .20 * (1 - p.al); return v - shade(p, .52, .36), pal, np.maximum(r, r0 + .18 * step(.2, .85, p.N[:, 2])), full(p, m)
def line(p): return .80 + .10 * p.N[:, 2] + .02 * noise(p.P / .02, 21) - shade(p, .12, .08), IVORY, full(p, .46), full(p, .35)
def tongue(p): return .60 + .10 * p.N[:, 2] + .03 * p.brush(.01, .004, 22) + .12 * gauss(p.d, .0016) * p.fade - shade(p, .30, .22), IVORY, full(p, .70), full(p, 0)
def garb(p, base=0., rib=1.):
    """Close, ribbed cloth, dark and matte: a clear step below the darkest gold."""
    w = noise(P3(p.u / .07, p.v / .05, p.k), 31); rb = np.cos(2 * np.pi * (p.u + .002 * w) / .0115); v = .50 + base + .10 * p.N[:, 2] + rib * .050 * rb * step(-1.2, -.2, w) + .045 * p.brush(.05, .06, 32) + .012 * noise(p.P / .0024, 33); return v - shade(p, .34, .24), GARB, full(p, .92), full(p, 0)
G = lambda b=0., **k: lambda p: leaf(p, b, **k); B = lambda b=0., **k: lambda p: leaf(p, b, **{**dict(pal=BRONZE, m=.52, grad=.18, r0=.46), **k}); smooth = lambda f, k=.7: lambda p: (soft(p, k), f(p))[1]; dirt = lambda s, p, c: mud(p, c)

TORSO = {'breast': [('glow', .9, 75, (-.35, .22)), ('glow', .5, 60, (.38, .26)), ('dusk', .6, 55, (0, .97)), ('cut', .5, 1.1, (.42, .50), (.24, .60)), ('dent', .5, 13, (-.35, .58))], 'back': [('glow', .8, 60, (0, .25)), ('dusk', .6, 50, (0, .98)), ('light', .6, 14, (-.2, .4), (.1, .6))], 'leaf': [('glow', .9, 50, (0, .24)), ('dusk', .7, 45, (0, .97))], 'collar': [('light', .5, 6, (-.3, .4), (.3, .4))]}
LEGS = {'hip': [('glow', .9, 75, (.1, .25)), ('dusk', .8, 65, (0, .98)), ('dent', .5, 14, (-.25, .55))], 'hip_r': [('glow', .9, 75, (-.1, .25)), ('dusk', .8, 65, (0, .98)), ('cut', .6, 1.2, (-.2, .42), (.02, .60))], 'tail': [('glow', .9, 80, (0, .22)), ('dusk', .8, 70, (0, .97)), ('light', .6, 16, (-.5, .35), (-.4, .6)), ('light', .6, 16, (.5, .35), (.4, .6))], 'greave': [('glow', .8, 45, (0, .16)), ('dusk', .6, 45, (0, .85))], 'greave_r': [('glow', .8, 45, (0, .16)), ('cut', .6, 1.2, (-.2, .45), (0, .58)), ('dusk', .6, 45, (0, .85))], 'center': [('glow', .7, 28, (0, .25))]}
HANDS = {'leaf': [('glow', .8, 35, (0, .3)), ('dusk', .5, 30, (0, .97))], 'plate': [('light', .7, 5, (-.3, .4), (.3, .4))]}
FEET = {'plate': [('glow', .7, 30, (0, .4)), ('light', .7, 7, (-.2, .55), (.2, .6))]}
HEAD = {'crown': [('glow', .9, 48, (0, .30)), ('light', .5, 9, (-.5, .35), (-.42, .55))], 'cheek_r': [('cut', .6, 1., (-.2, .4), (.05, .62))]}


def plates(s):
    two = lambda a: (a, a + 1)
    if s.slot == 'torso':
        L = Lines(s, {'arm': ([26], [27])}); yield from raised(under(s, L, garb, shirt=0, gore=(1, 2, 32, 33)), .30)
        yield from kit.rows(s, L, TORSO, [('rib', two(3), 'body', 'S', B(.0)), ('breast', 5, 'body', 'F', smooth(G(.02))), *(('line', i, 'body', 'F', line) for i in (6, 7, 8, 9)), *(('line', i, 'body', 'B', line) for i in (10, 11)), ('back', two(12), 'body', 'B', smooth(G(.0))), ('edge', two(14), 'body', 'F', lambda p: G(.16, grad=.05)(p)), ('tongue', two(16), 'body', 'S', tongue), ('slot', two(18), 'body', 'S', slit), ('collar', 20, 'body', 'R', G(.03, grad=.12)), ('lining', 21, 'body', 'R', lambda p: garb(p, .06, .4)), ('line', two(22), 'arm', 'S', line), ('inner', two(24), 'arm', 'C', B(.02)), ('leaf', two(26), 'arm', 'C', smooth(G(.03, grad=.30))), ('line', two(28), 'arm', 'S', line), ('pad', two(30), 'arm', 'R', lambda p: garb(p, .02))])
    elif s.slot == 'legs':
        L = Lines(s, {'leg': ([22], [23])})
        yield from kit.rows(s, L, LEGS, [('seat', 0, 'body', 'R', garb), ('calfcloth', two(1), 'leg', 'R', garb), ('thigh', two(28), 'leg', 'R', garb), ('band', 3, 'body', 'R', B(.04, grad=.05)), ('front', 4, 'body', 'F', garb), ('inner', two(5), 'body', 'S', B(-.02)), ('hip', two(7), 'body', 'S', smooth(G(.03, grad=.30))), ('edge', two(9), 'body', 'S', G(.16, grad=.05)), ('line', two(11), 'body', 'S', line), ('tongue', two(13), 'body', 'B', tongue), ('slot', two(15), 'body', 'B', slit), ('tail', 17, 'body', 'B', smooth(G(.02, grad=.30))), ('line', 18, 'body', 'B', line), ('center', 19, 'body', 'F', G(.05)), ('calf', two(20), 'leg', 'B', B(.03)), ('greave', two(22), 'leg', 'F', G(.02, grad=.20)), ('tongue', two(24), 'leg', 'S', tongue), ('slot', two(26), 'leg', 'S', slit)])
    elif s.slot == 'hands':
        L = Lines(s, {'arm': ([4], [5])})
        for k in (0, 1): p = Plate(s, [k], L.get('arm', k), ((1, -1)[k], .15, 0), 'round'); yield p, [(None, glove(s, p, k, 6, GLOVE_), [])]
        yield from kit.rows(s, L, HANDS, [('shell', two(2), 'arm', 'R', B(.0)), ('leaf', two(4), 'arm', 'S', G(.03, grad=.24)), ('plate', two(6), 'arm', 'S', G(.02, grad=.12))])
    elif s.slot == 'feet':
        L = Lines(s, {'foot': ([4], [5])})
        yield from kit.rows(s, L, FEET, [('toe', two(0), 'along', 'U', B(.02), dirt), ('heel', two(2), 'foot', 'R', B(-.02), dirt), ('shaft', two(4), 'foot', 'R', B(.0)), ('sole', two(6), 'foot', 'R', lambda p: sole(p, SOLE)), ('plate', two(8), 'along', 'U', G(.02, grad=.14), dirt)])
    else:
        L = Lines(s, {})
        yield from kit.rows(s, L, HEAD, [('skull', 0, 'head', 'F', B(.0)), ('nape', 1, 'head', 'B', B(-.02)), ('crown', 2, 'head', 'F', smooth(G(.02, grad=.20))), ('slit', 3, 'head', 'F', slit), ('cheek', two(4), 'head', 'F', G(.0, grad=.20)), *(('line', i, 'head', 'N', line) for i in (6, 7, 8)), ('tail', 9, 'head', 'R', lambda p: garb(p, .02))])
