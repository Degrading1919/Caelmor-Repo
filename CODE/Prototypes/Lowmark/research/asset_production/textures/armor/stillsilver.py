"""Art file for Stillsilver: pale metal that looks poured, with one wave round the body. Pearl faces, blue-green only in the shadows, quiet ripples that follow each edge, blue-gray inlay where the model marks a band. No rivets, no scores with hard corners. Left is the wearer's."""
from kit import *; import kit
SILVER = ('#13252a', '#476067', '#9aa6aa', '#d3dbdc', '#f8fbfa'); INLAY = ('#10212a', '#2c4857', '#567685', '#8badb9', '#c6dbe0'); BEAD = ('#03211d', '#0a4a40', '#1c8a75', '#67c9b0', '#e6fff6'); SMAIL = ('#1a252a', '#3f4e56', '#6b7c85', '#99aab1', '#cfd9dc'); GLOVE_ = ('#0a0f12', '#17222a', '#2a3941', '#50626b', '#8b9ba2'); SOLE = ('#0b1012', '#1c262b', '#35434a', '#5d6d74', '#92a0a6')
SIZE = dict(legs=1024, torso=1024, hands=512, feet=512, head=512); TARGET = ('open stillsilver', '#9aa6aa')
HIDE_IDS = dict(torso=[1, 2, 3, 4, 9, 14, 15, 16, 17, 19], legs=[9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 23, 24], hands=[2, 3, 8, 9, 10, 11, 12, 13], feet=[8, 9, 10, 11], head=[0, 1, 3, 4])


def silver(p, base=0., grad=.15, rim=1., ripple=1., m=.80):
    """Poured silver: long soft currents of tone, ripples running along the edges and dying out into the face, a thick pale lip."""
    w = noise(P3(p.u / .10, p.v / .13, p.k), 14); cur = noise(P3(p.u / .055 + 1.1 * w, p.v / .20 + .7 * p.u / .10, p.k), 15); v = .535 + base + grad * (.45 - p.t) + .11 * p.N[:, 2] + .055 * cur + .025 * w
    wob = p.d + .0022 * noise(P3(p.along * .16, p.along * 0, p.k), 16); fade = p.fade * ripple * step(.034, .010, p.d) * step(.004, .008, p.d) * (.45 + .55 * step(-.4, .5, noise(P3(p.along * .22, p.along * 0, p.k), 17))); v += .050 * fade * np.cos(2 * np.pi * wob / .0095)
    v += rim * p.fade * (.15 * gauss(p.d, .0026) + .05 * step(.0075, .0030, p.d)) - .12 * gauss(p.dc, .0026); r = .40 + .05 * cur - .04 * gauss(p.d, .004) + .18 * (1 - p.al); return v - shade(p, .36, .24), SILVER, np.maximum(r, .40 + .18 * step(.15, .8, p.N[:, 2])), np.full(len(v), m, F)
def inlay(s, p, c):
    """The blue-gray field of a wave: still, deeper toward its lower edge, with two or three thin current lines along its length."""
    K = s.K[p.i]; on = step(1.38, 1.50, K[:, 2] / K[:, 0].clip(1e-4)); a = noise(P3(p.u / .05, p.v / .05, p.k), 31); q = p.P @ np.array([.55 * (1 if p.side >= 0 else -1), 0., -.83]) if p.side else p.P @ np.array([.62, 0., -.78]) * 1.; ln = np.abs(((q + .004 * a) / .017) % 1 - .5) * 2; v = .50 + .07 * p.N[:, 2] + .05 * a + .10 * step(.80, 1., ln) * step(-.3, .4, a) + .06 * (.5 - p.t) - shade(p, .34, .22); return [(on, (v, INLAY, np.full(len(v), .46, F), np.full(len(v), .55, F)), [])]
def bead(p): q = p.N; g = step(.80, .97, q @ np.array([.25, -.62, .74])); lo = step(-.2, -.9, q[:, 2]); return .40 + .22 * q[:, 2] + .55 * g + .25 * lo, BEAD, np.full(len(q), .22, F), np.zeros(len(q), F)
chain = lambda p: (lambda c: (c[0], SMAIL, c[2] + .04, c[3]))(mail(p)); lip = lambda p: silver(p, .07, .06, .6, 0.)
def softly(k): return lambda p: (soft(p, k), silver(p))[1]

TORSO = {
 'breast': [('glow', 1., 60, (.30, .55)), ('glow', .6, 45, (-.35, .30)), ('dusk', .6, 45, (0, .97)), ('cut', .5, 1., (-.30, .62), (-.12, .70))], 'back': [('glow', .9, 60, (.30, .42)), ('light', .8, 14, (-.40, .45), (-.32, .64)), ('light', .8, 14, (.42, .45), (.34, .64)), ('dusk', .6, 50, (0, .97))], 'belly': [('glow', .6, 45, (0, .55))], 'waist': [('glow', .5, 40, (.1, .4)), ('light', .5, 5, (-.2, .9), (.2, .92))],
 'wave': [('glow', .6, 40, (.2, .25)), ('light', .6, 6, (-.1, .5), (.1, .38))], 'cap_l': [('glow', .9, 45, (0, .3)), ('dent', .7, 11, (.3, .6)), ('light', .8, 7, (-.2, .85), (.2, .85))], 'cap_r': [('glow', .9, 45, (0, .3)), ('cut', .9, 1.3, (-.25, .42), (.10, .58)), ('light', .8, 7, (-.2, .9), (.2, .9))], 'lame': [('light', .7, 6, (-.2, .82), (.2, .84))], 'collar': [('light', .5, 5, (-.3, .5), (.3, .5))],
}
LEGS = {
 'panel': [('dusk', .8, 45, (0, .97)), ('glow', .6, 40, (0, .35))], 'sweep1': [('glow', .9, 55, (.1, .4)), ('light', .8, 7, (-.1, .75), (.2, .85)), ('cut', .7, 1.3, (.1, .5), (.35, .62))], 'sweep2': [('glow', .8, 50, (.2, .3)), ('light', .7, 6, (0, .6), (.3, .7))], 'sweep3': [('glow', .8, 50, (0, .4)), ('dent', .6, 11, (.2, .55))], 'rear1': [('light', .9, 17, (-.3, .45), (-.05, .55)), ('light', .8, 7, (-.2, .85), (.2, .8)), ('glow', .8, 55, (0, .4))], 'rear2': [('light', .8, 17, (.05, .5), (.3, .45)), ('cut', .6, 1.3, (-.2, .6), (.05, .7)), ('glow', .8, 55, (.1, .4))],
 'knee_l': [('light', 1., 8, (0, .22), (0, .45)), ('dent', .6, 8, (.3, .35))], 'knee_r': [('light', 1., 8, (0, .24), (0, .48)), ('cut', .7, 1.2, (-.3, .3), (.05, .38))], 'greave_l': [('glow', .8, 45, (.05, .3)), ('dusk', .6, 40, (0, .97)), ('cut', .5, 1.2, (-.2, .62), (0, .70))], 'greave_r': [('glow', .8, 45, (-.05, .3)), ('dusk', .6, 40, (0, .97)), ('dent', .7, 10, (.2, .6))],
}
HANDS = {'fore_l': [('glow', .8, 40, (0, .3)), ('dent', .6, 9, (.2, .45))], 'fore_r': [('glow', .8, 40, (0, .3)), ('cut', .8, 1.2, (-.15, .22), (.12, .36))], 'plate': [('light', .8, 5, (-.3, .5), (.3, .5))]}
HEAD = {'skull': [('glow', .9, 45, (.15, .3)), ('dent', .5, 8, (.45, .5))], 'face': [('glow', .7, 28, (0, .4)), ('cut', .6, .9, (.3, .65), (.48, .74)), ('light', .6, 4, (-.15, .94), (.15, .94))], 'brow': [('light', .7, 4, (-.4, .5), (.3, .5))], 'nape': [('light', .6, 5, (-.3, .9), (.3, .9)), ('dent', .5, 9, (.3, .5))], 'wave': [('light', .8, 4, (0, .1), (0, .4))]}
FEET = {'shoe3': [('glow', .5, 30, (0, .3))], 'toe': [('light', .9, 8, (-.2, .4), (.2, .4)), ('dent', .5, 7, (.3, .6))], 'foot1': [('light', .8, 5, (-.2, .4), (.2, .4))], 'foot2': [('light', .7, 5, (-.2, .4), (.2, .4))]}
dirt = lambda s, p, c: mud(p, c)


def plates(s):
    two = lambda a: (a, a + 1); S = silver
    if s.slot == 'torso':
        L = Lines(s, {'arm': ([17], [19])}); yield from raised(under(s, L, chain, shirt=0, gore=(20, 21)), .54)
        A1 = lambda n, i, k, f, *x: (n, (i, None) if k == 0 else (None, i), 'arm', 'C', f, *x)
        yield from kit.rows(s, L, TORSO, [('belly', 1, 'body', 'F', lambda p: S(p, -.01, .08)), ('breast', 2, 'body', 'F', lambda p: (soft(p, .75), S(p, .01))[1]), ('belly', 3, 'body', 'B', lambda p: S(p, -.01, .08)), ('back', 4, 'body', 'B', lambda p: (soft(p, .75), S(p, .01))[1]), ('wave', 5, 'body', 'F', lambda p: (soft(p, .7), S(p, .05, .08, 1., 0.))[1], inlay), ('wave_b', 8, 'body', 'B', lambda p: (soft(p, .7), S(p, .05, .08, 1., 0.))[1], inlay), ('set', 6, 'body', 'F', lip), ('bead', 7, 'body', 'F', bead), ('waist', 9, 'body', 'R', lambda p: S(p, .02, .08)), ('collar', [10, 11], 'body', 'R', lambda p: S(p, .02, .08)), ('pad', two(12), 'body', 'N', chain),
            A1('lame', 14, 0, S), A1('lame', 15, 0, S), A1('lame', 16, 1, S), A1('cap', 17, 0, lambda p: S(p, .02, .17)), A1('cap', 19, 1, lambda p: S(p, .02, .17)), A1('crest', 18, 0, lambda p: S(p, .05, .08, 1., 0.), inlay)])
    elif s.slot == 'legs':
        L = Lines(s, {'leg': ([19], [20])}); yield from under(s, L, chain, trousers=0)
        yield from kit.rows(s, L, LEGS, [*(('skirt', i, 'body', 'N', chain) for i in (1, 2, 3, 4)), ('panel', two(5), 'body', 'N', lambda p: S(p, .05, .06, 1., 0.), inlay), ('panel', two(7), 'body', 'N', lambda p: S(p, .05, .06, 1., 0.), inlay), ('thigh', two(9), 'body', 'S', lambda p: S(p, -.05)), ('sweep1', 11, 'body', 'N', S), ('sweep2', 12, 'body', 'N', lambda p: S(p, .02)), ('sweep3', 13, 'body', 'N', S), ('sweep2', 14, 'body', 'N', lambda p: S(p, .02)), ('rear2', 15, 'body', 'N', S), ('rear1', 16, 'body', 'N', S), ('rear2', 17, 'body', 'N', lambda p: S(p, .02)), ('rear1', 18, 'body', 'N', lambda p: S(p, .02)),
            ('greave', two(19), 'leg', 'R', lambda p: S(p, 0., .13)), ('band', two(21), 'leg', 'N', lambda p: S(p, .06, .05, 1., 0.), inlay), ('knee', two(23), 'leg', 'F', lambda p: S(p, .03, .18))])
    elif s.slot == 'hands':
        L = Lines(s, {'arm': ([2], [3])})
        for k in (0, 1): p = Plate(s, [k], L.get('arm', k), ((1, -1)[k], .15, 0), 'round'); yield p, [(None, glove(s, p, k, 8, GLOVE_), [])]
        yield from kit.rows(s, L, HANDS, [('fore', two(2), 'arm', 'S', lambda p: S(p, .01, .14)), ('band', two(4), 'arm', 'N', lambda p: S(p, .06, .05, 1., 0.), inlay), ('curl', two(6), 'arm', 'N', lip), *(('plate', two(i), 'arm', 'S', lambda p: S(p, .02, .08, 1., .4)) for i in (8, 10, 12))])
    elif s.slot == 'feet':
        L = Lines(s, {'foot': ([0, 4], [1, 5])})
        yield from kit.rows(s, L, FEET, [('toe', two(0), 'along', 'U', lambda p: S(p, 0., .06), dirt), ('shoe2', two(2), 'along', 'U', lambda p: S(p, -.03, .06), dirt), ('shoe3', two(4), 'foot', 'R', lambda p: S(p, 0., .10), dirt), ('sole', two(6), 'foot', 'R', lambda p: sole(p, SOLE)), ('foot1', two(8), 'along', 'U', lambda p: S(p, .03), dirt), ('foot2', two(10), 'along', 'U', lambda p: S(p, .03), dirt)])
    else:
        L = Lines(s, {})
        yield from kit.rows(s, L, HEAD, [('skull', 0, 'head', 'F', lambda p: (soft(p, .75), S(p, 0., .13))[1]), ('brow', 1, 'head', 'F', lambda p: S(p, .04, .06, 1., .4)), ('slit', 2, 'head', 'F', slit), ('face', 3, 'head', 'F', lambda p: S(p, .01, .12, 1., .6)), ('nape', 4, 'head', 'B', lambda p: S(p, 0., .13)), *(('wave', i, 'head', 'N', lambda p: S(p, .05, .10, 1., 0.), inlay) for i in (5, 6, 7)), ('set', 8, 'head', 'N', lip), ('bead', 9, 'head', 'N', bead), ('chain', 10, 'head', 'R', chain)])
