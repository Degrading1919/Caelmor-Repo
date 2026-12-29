"""Art file for Mirewrought: thick damp layers stacked like cut peat, heavier the lower they go. Peat-olive metal with soft fat lips, silt lying along each step, rust only where two steps meet, three shallow cut marks on chest, shoulders and long skirt tier. Left is the wearer's."""
from kit import *; import kit
MIRE = ('#11130d', '#2d3022', '#565a45', '#8b8e74', '#c5c6ab'); RUST = ('#20140a', '#483017', '#745127', '#9a7644', '#c4a57b'); STRAP = ('#120c08', '#2a1c13', '#4c3627', '#7b5d47', '#b3967c'); STONE = ('#1d1815', '#443a34', '#75675d', '#a59689', '#d2c7ba'); FRAME = ('#0e0d0c', '#262422', '#494541', '#7d766d', '#b8aea1'); CLOTH = ('#0a0f08', '#1b2715', '#364529', '#5c6d47', '#92a077'); DMAIL = ('#0a0a09', '#1d1d1b', '#3d3c38', '#77756e', '#b0ada4'); GLOVE_ = ('#0a0a08', '#1b1b17', '#32322a', '#595a4c', '#8f8f7e'); SOLE = ('#0d0c09', '#211f17', '#3f3c2e', '#6b6753', '#9f9a83')
SIZE = dict(legs=1024, torso=1024, hands=512, feet=512, head=512); TARGET = ('open mirewrought', '#565a45')
HIDE_IDS = dict(torso=[1, 2, 3, 4, 5, 11, 12, 13, 14, 15, 16], legs=[5, 6, 7, 8, 9, 10, 12, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28], hands=[2, 3, 4, 5, 10, 11, 12, 13, 14, 15], feet=[0, 1, 2, 3, 4, 5, 8, 9, 10, 11, 12, 13], head=[0, 1, 2, 4, 17, 18])


def mire(p, base=0., grad=.15, rim=1., m=.62):
    """Bog-dark iron: broad damp blots, faint level bands like a cut peat face, a wide soft lip with a rubbed crest, silt gathered above it."""
    blot = noise(P3(p.u / .060, p.v / .045, p.k), 41) + .4 * noise(P3(p.u / .018, p.v / .015, p.k), 42); band = noise(P3(p.u / .30, p.v / .011, p.k), 43); fine = p.brush(.005, .004, 5); pit = step(.55, .95, noise(P3(p.u / .0065, p.v / .0065, p.k), 44))
    v = .525 + base + grad * (.45 - p.t) + .08 * p.N[:, 2] + .040 * blot + .016 * band + .010 * fine - .045 * pit; brk = step(-.8, .2, noise(P3(p.along * .4, p.along * 0, p.k), 8))
    v += rim * p.fade * (.15 * gauss(p.d, .0028) * (.45 + .55 * brk) + .055 * step(.0100, .0045, p.d)) - rim * p.fade * .070 * gauss(p.d - .0135, .0038) - .14 * gauss(p.dc, .0028)
    r = .58 + .07 * step(-.2, .8, blot) - .08 * gauss(p.d, .004) * rim + .16 * (1 - p.al); return v - shade(p, .38, .26), MIRE, np.maximum(r, .55 + .18 * step(.10, .6, p.N[:, 2])), np.full(len(v), m, F) * (1 - .3 * pit)
def rust(amt=1.):
    def f(s, p): n = noise(P3(p.u / .020, p.v / .012, p.k * 2.7), 23) + .6 * noise(P3(p.u / .005, p.v / .005, p.k), 24); return amt * .75 * step(.08, .55, 1.15 * (1 - p.al) + .30 * n - .18)
    return stain(f, .44, RUST, .90, .10)
def cuts(x, y, h=.030, gap=.017, lean=0.):
    """Three shallow upright cuts: dark floor, a light lower lip. Painted, not slots."""
    def f(s, p, c):
        v, pal, r, m = c; on = ~p.back if p.name != 'round' else np.ones(len(v), bool)
        for j in (-1, 0, 1): dx = p.u - x * p.w - j * gap - lean * (p.v - y * p.h); dy = np.maximum(np.abs(p.v - y * p.h - .002 * abs(j)) - h / 2, 0); d = np.hypot(dx, dy); v = v + on * (-.27 * step(.0040, .0022, d) + .11 * gauss(np.hypot(dx - .0018, np.maximum(np.abs(p.v - y * p.h - .002) - h / 2, 0)) - .0048, .0012) * (dx > -.002))
        return v, pal, r, m
    return f
def stone(p): n = noise(p.P / .014, 51) + .5 * noise(p.P / .005, 52); v = .55 + .10 * p.N[:, 2] - .16 * p.N[:, 0] * 0 + .07 * n + .12 * gauss(p.d, .0025) * p.fade - shade(p, .3, .2); return v, STONE, np.full(len(v), .88, F), np.zeros(len(v), F)
def cloth(p):
    a = p.u / .055 + .25 * noise(P3(p.u / .09, p.v / .20, p.k), 61); fold = np.sin(2 * np.pi * a); v = .50 + .085 * fold * step(0, .35, p.t) + .05 * p.brush(.03, .10, 4) + .018 * p.brush(.0020, .0020, 9) + .10 * p.N[:, 2] - .12 * step(.80, 1., p.t) * (.6 + .4 * noise(p.P / .015, 62)) + .05 * p.fade * gauss(p.d - .010, .0012) - shade(p, .34, .24); return v, CLOTH, np.full(len(v), .94, F), np.zeros(len(v), F)
frame = lambda p: (lambda c: (c[0] + .05, FRAME, c[2] - .04, c[3]))(mire(p, grad=.10)); stud = lambda p: (lambda c: (c[0] + .12 + .10 * p.N[:, 2], FRAME, *c[2:]))(mire(p, rim=.2))
chain = lambda p: (lambda c: (c[0], DMAIL, c[2] + .05, c[3]))(mail(p)); hide = lambda p: leather(p, STRAP, True, .66); loop = lambda p: leather(p, STRAP, False, .70)
def belt(s, p, c):
    from steel import holes; return holes(p, c)

TORSO = {
 'chest': [('glow', .8, 60, (-.05, .22)), ('dent', .8, 14, (-.38, .30)), ('cut', .7, 1.4, (.62, .42), (.46, .54)), ('light', .8, 8, (-.4, .97), (.4, .97)), ('dusk', .5, 50, (0, .60))], 'back': [('glow', .8, 65, (0, .30)), ('light', .8, 16, (-.40, .40), (-.30, .52)), ('light', .8, 16, (.40, .40), (.30, .52)), ('dent', .8, 14, (.20, .72)), ('cut', .6, 1.3, (-.28, .44), (-.10, .54))], 'belly': [('light', .6, 6, (-.25, .5), (.10, .55))], 'belly_b': [('dent', .6, 11, (.2, .5))], 'ring': [('light', .7, 6, (-.3, .5), (.3, .5)), ('dent', .5, 7, (.5, .5))], 'stone': [('light', .8, 4, (-.2, .2), (.2, .2)), ('dark', .7, 3, (.1, .5), (.2, .8))],
 'cap_l': [('glow', .7, 45, (0, .3)), ('dent', .8, 11, (.35, .62)), ('light', .8, 7, (-.3, .92), (.3, .92))], 'cap_r': [('glow', .7, 45, (0, .3)), ('cut', .9, 1.5, (-.40, .55), (-.12, .72)), ('light', .8, 7, (-.3, .92), (.3, .92))], 'mid_l': [('light', .8, 6, (-.3, .9), (.3, .9)), ('dent', .7, 10, (-.2, .5))], 'mid_r': [('light', .8, 6, (-.3, .9), (.3, .9))], 'low_l': [('light', .8, 6, (-.3, .9), (.3, .9))], 'low_r': [('light', .8, 6, (-.3, .9), (.3, .9)), ('cut', .7, 1.3, (-.2, .4), (.1, .55))],
}
LEGS = {
 'belt': [('light', .7, 5, (.16, .30), (.30, .34)), ('dark', .8, 6, (.12, .15), (.12, .85)), ('dark', .8, 6, (-.12, .15), (-.12, .85)), ('cut', .5, 1.2, (-.36, .40), (-.30, .62)), ('light', .5, 4, (-.7, .3), (-.5, .35))],
 'low_l': [('light', .8, 6, (-.4, .93), (.4, .93)), ('dent', .8, 12, (.3, .5))], 'low_r': [('light', .8, 6, (-.4, .93), (.4, .93)), ('cut', .8, 1.4, (-.3, .40), (-.02, .58))], 'long_l': [('light', .8, 6, (-.4, .93), (.4, .93)), ('glow', .5, 40, (0, .45))], 'long_r': [('light', .8, 6, (-.4, .93), (.4, .93)), ('dent', .8, 12, (-.2, .6)), ('glow', .5, 40, (0, .45))], 'top': [('light', .8, 6, (-.6, .93), (.6, .93)), ('light', .8, 16, (.30, .5), (.42, .55)), ('light', .8, 16, (-.42, .55), (-.30, .5)), ('glow', .5, 45, (0, .4))], 'seat': [('light', .9, 6, (-.4, .94), (.4, .94)), ('dent', .8, 12, (.25, .5))], 'front': [('light', .8, 5, (-.3, .9), (.3, .9))], 'flap': [('light', .7, 5, (-.3, .3), (-.2, .6))],
 'knee1_l': [('light', .9, 8, (-.2, .4), (.2, .45)), ('cut', .7, 1.3, (.1, .5), (.35, .66))], 'knee1_r': [('light', .9, 8, (-.2, .4), (.2, .45)), ('dent', .9, 9, (-.2, .6))], 'knee2': [('light', .8, 6, (-.3, .85), (.3, .85))], 'tube_l': [('dent', .8, 12, (.25, .40)), ('dusk', .6, 40, (0, .97)), ('glow', .5, 35, (0, .3))], 'tube_r': [('cut', .8, 1.4, (.05, .55), (.3, .70)), ('dusk', .6, 40, (0, .97)), ('glow', .5, 35, (0, .3))], 'band': [('light', .8, 6, (-.4, .3), (.4, .35)), ('dent', .6, 9, (.3, .6))], 'cuff': [('light', .7, 5, (-.4, .4), (.4, .4))],
}
HANDS = {'fore_l': [('glow', .5, 35, (0, .3)), ('dent', .9, 11, (.2, .5))], 'fore_r': [('glow', .5, 35, (0, .3)), ('cut', .9, 1.4, (-.2, .3), (.14, .5))], 'cuff_l': [('light', .9, 6, (-.4, .4), (.4, .4)), ('dent', .8, 9, (.1, .7))], 'cuff_r': [('light', .9, 6, (-.4, .4), (.4, .4))], 'plate': [('light', .8, 5, (-.4, .5), (.4, .5))]}
HEAD = {'cap': [('glow', .8, 45, (0, .3)), ('dent', .8, 10, (-.35, .5)), ('light', .6, 8, (.7, .4), (.85, .5))], 'tier': [('light', .7, 5, (-.4, .8), (.2, .85)), ('cut', .6, 1.1, (.25, .4), (.4, .55))], 'brow': [('light', .8, 4, (-.4, .5), (.4, .5)), ('dent', .5, 7, (.6, .5))], 'face': [('light', .8, 4, (-.3, .93), (.3, .93)), ('dent', .6, 7, (.05, .55))], 'step': [('light', .8, 5, (-.4, .85), (.4, .85))]}
FEET = {'toe_l': [('light', .9, 8, (-.2, .42), (.2, .45)), ('dent', .7, 8, (.3, .6))], 'toe_r': [('light', .9, 8, (-.2, .45), (.2, .42)), ('cut', .9, 1.4, (-.25, .55), (.2, .66))], 'bar': [('light', .8, 5, (-.3, .5), (.3, .5))], 'heel': [('light', .6, 8, (-.2, .5), (.1, .55))]}
dirt = lambda s, p, c: mud(p, c)


def plates(s):
    two = lambda a: (a, a + 1); M = mire
    if s.slot == 'torso':
        L = Lines(s, {'arm': ([15], [16])}); yield from under(s, L, chain, shirt=0, gore=(17, 18))
        yield from kit.rows(s, L, TORSO, [('belly', 1, 'body', 'F', lambda p: M(p, -.02, .06), rust()), ('belly_b', 2, 'body', 'B', lambda p: M(p, -.02, .06), rust()), ('chest', 3, 'body', 'F', lambda p: (soft(p, .70), M(p, .01, .17))[1], cuts(0, .33), rust()), ('back', 4, 'body', 'B', lambda p: (soft(p, .70), M(p, .01, .15))[1], cuts(0, .30), rust()), ('ring', 5, 'body', 'R', lambda p: M(p, .04, .06), rust(.8)), ('mailcollar', 6, 'body', 'R', chain), ('stone', 7, 'body', 'F', stone), ('loop', 8, 'body', 'F', loop), ('pad', two(9), 'body', 'N', chain),
            ('low', two(11), 'arm', 'C', lambda p: M(p, -.02), rust()), ('mid', two(13), 'arm', 'C', lambda p: M(p, 0.), rust()), ('cap', two(15), 'arm', 'C', lambda p: M(p, .02, .17), cuts(0, .55, .026, .015), rust())])
    elif s.slot == 'legs':
        L = Lines(s, {'leg': ([17], [18])}); yield from under(s, L, chain, trousers=0)
        yield from kit.rows(s, L, LEGS, [('belt', 1, 'body', 'R', lambda p: leather(p, STRAP), belt), ('buckle', 2, 'body', 'F', frame, rust(.8)), ('tongue', 3, 'body', 'F', frame), ('cloth', 4, 'body', 'F', cloth), ('low', two(5), 'body', 'S', lambda p: M(p, -.03), rust(1.1)), ('long', two(7), 'body', 'S', lambda p: M(p, -.01), cuts(-.12, .52, .034), rust()), ('top', 9, 'body', 'R', lambda p: M(p, .015), rust()), ('seat', 10, 'body', 'B', lambda p: M(p, .01), rust()), ('front', 11, 'body', 'F', lambda p: M(p, .01), rust()), ('front', 12, 'body', 'F', lambda p: M(p, .03), rust(.8)), ('flap', two(13), 'body', 'N', hide), ('stud', two(15), 'body', 'N', stud),
            ('tube', two(17), 'leg', 'R', lambda p: M(p, -.01, .12), rust(.9)), ('band', two(19), 'leg', 'R', lambda p: M(p, .02, .08), rust()), ('cuff', two(21), 'leg', 'R', lambda p: M(p, .02, .06), rust()), ('cuff', two(23), 'leg', 'R', lambda p: M(p, .01, .06), rust()), ('knee2', two(25), 'leg', 'F', lambda p: M(p, 0.), rust()), ('knee1', two(27), 'leg', 'F', lambda p: M(p, .03, .17), rust(.8))])
    elif s.slot == 'hands':
        L = Lines(s, {'arm': ([2], [3])})
        for k in (0, 1): p = Plate(s, [k], L.get('arm', k), ((1, -1)[k], .15, 0), 'round'); yield p, [(None, glove(s, p, k, 10, GLOVE_), [])]
        yield from kit.rows(s, L, HANDS, [('fore', two(2), 'arm', 'S', lambda p: M(p, .0, .15), rust()), ('cuff', two(4), 'arm', 'S', lambda p: M(p, .03, .08), rust()), ('strap', two(6), 'arm', 'N', loop), ('stud', two(8), 'arm', 'N', stud), *(('plate', two(i), 'arm', 'S', lambda p: M(p, .02, .08), rust(.7)) for i in (10, 12, 14))])
    elif s.slot == 'feet':
        L = Lines(s, {'foot': ([0, 4], [1, 5])})
        yield from kit.rows(s, L, FEET, [('toe', two(0), 'along', 'U', lambda p: M(p, 0., .06), dirt, rust(.8)), ('shoe2', two(2), 'along', 'U', lambda p: M(p, -.03, .06), dirt, rust(.8)), ('heel', two(4), 'foot', 'R', lambda p: M(p, 0., .10), dirt, rust(.8)), ('sole', two(6), 'foot', 'R', lambda p: sole(p, SOLE)), *(('bar', two(i), 'along', 'U', lambda p: M(p, .02), dirt, rust()) for i in (8, 10, 12))])
    else:
        L = Lines(s, {})
        yield from kit.rows(s, L, HEAD, [('cap', 0, 'head', 'F', lambda p: (soft(p, .75), M(p, 0., .12))[1], rust(.8)), ('tier', 1, 'head', 'F', lambda p: (soft(p, .75), M(p, .02, .10))[1], rust(.8)), ('brow', 2, 'head', 'F', lambda p: M(p, .03, .06), rust(.8)), ('slit', 3, 'head', 'F', slit), ('face', 4, 'head', 'F', lambda p: M(p, 0., .12), rust(.7)), *(('lip', i, 'head', 'N', lambda p: M(p, .05, .04, .5)) for i in (5, 6, 9, 10, 13, 14)), *(('slot', i, 'head', 'N', slit) for i in (7, 8, 11, 12, 15, 16)), ('step', 17, 'head', 'B', lambda p: M(p, -.01, .10), rust()), ('step', 18, 'head', 'B', lambda p: M(p, .01, .10), rust()), ('chain', 19, 'head', 'R', chain)])
