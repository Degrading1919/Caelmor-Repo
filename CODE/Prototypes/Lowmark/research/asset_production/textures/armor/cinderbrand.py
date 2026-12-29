"""Art file for Cinderbrand: black enforcers' armor, scooped and hooked, clamped shut like shackles. Smooth soot-black faces that stay readable, a cold violet-gray light on the hooked edges, one dull brick brand per piece. Marks as in steel.py; left is the wearer's."""
from kit import *; import kit
CINDER = ('#0d0c10', '#222027', '#3f3c46', '#76727e', '#b9b5bf'); BRICK = ('#1c0a07', '#46190f', '#7a3524', '#a75a44', '#cf917b'); CMAIL = ('#08080a', '#17161a', '#313036', '#68666f', '#a8a5ae'); HIDE_ = ('#0a090b', '#19171b', '#2d2a30', '#524d56', '#87818b'); SOLE = ('#0b0a0b', '#1b191b', '#322f32', '#575257', '#86808a')
SIZE = dict(legs=1024, torso=1024, hands=512, feet=512, head=512); TARGET = ('open cinderbrand', '#3f3c46')
HIDE_IDS = dict(torso=[1, 2, 3, 4, 5, 6, 31, 32], legs=[6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 18, 19, 20, 21, 22, 23], hands=[2, 3, 4, 5], feet=[8, 9, 10, 11, 12, 13, 14, 15], head=[0, 1, 4, 5, 6, 7])


def cinder(p, base=0., grad=.16, rim=1., ridge=0., m=.70):
    """Fire-blacked steel: one long smooth fall of tone on each plate, soot gathered inside the scoops, a hard thin light only where an edge hooks."""
    long = p.brush(.030, .22, 3); big = p.brush(.09, .10, 4); v = .52 + base + grad * (.45 - p.t) + .10 * p.N[:, 2] + .030 * long + .035 * big + .008 * p.brush(.003, .012, 5)
    brk = step(-.8, .3, noise(P3(p.along * .4, p.along * 0, p.k), 8)); tip = .45 + .55 * step(.35, 1., np.maximum(p.reach, np.abs(p.b) ** 2))
    v += rim * p.fade * tip * (.25 * gauss(p.d, .0015) * (.45 + .55 * brk) + .060 * step(.0070, .0030, p.d)) - rim * p.fade * .070 * step(.030, .009, p.d) * step(.007, .010, p.d) - .16 * gauss(p.dc, .0022)
    if ridge: v += ridge * p.fade * (.13 * gauss(p.dr, .0018) + .05 * gauss(p.dr, .010) - .035 * gauss(p.dr - .0075, .004))
    r = .47 + .05 * long + .04 * big - .08 * gauss(p.d, .003) * rim + .16 * (1 - p.al); return v - shade(p, .34, .22), CINDER, np.maximum(r, .47 + .15 * step(.15, .8, p.N[:, 2])), np.full(len(v), m, F)
def brand(p):
    """A sunken square, scorched in: brick frame, black field, burnt outer lip. It never glows."""
    x, y = (p.P - p.P.mean(0)) @ p.ax, (p.P - p.P.mean(0)) @ p.ay; q = np.maximum(np.abs(x) / np.percentile(np.abs(x), 99), np.abs(y) / np.percentile(np.abs(y), 99)); v = .53 + .06 * p.N[:, 2] + .09 * noise(p.P / .006, 5) + .12 * gauss(q - .88, .05) - .40 * step(.52, .44, q) - .16 * gauss(q - .55, .05) - .10 * step(.94, 1., q); return v - shade(p, .25, .15), BRICK, np.full(len(v), .80, F), np.full(len(v), .15, F)
def framed(p):
    n = p.N.mean(0); n /= np.linalg.norm(n); up = np.array([0, 0, 1.]) - n * n[2]; p.ay = up / np.linalg.norm(up); p.ax = np.cross(p.ay, n); return brand(p)
def scoot(amt=1.):
    """Pale ash dust in the laps, thin and cold."""
    def f(s, p, c): n = noise(p.P / .018, 23) + .5 * noise(p.P / .006, 24); k = amt * step(.1, .7, .7 * (1 - p.al) + .3 * n - .15); return c[0] + .05 * k, c[1], c[2] + .15 * k, c[3] * (1 - .3 * k)
    return f
chain = lambda p: (lambda c: (c[0], CMAIL, c[2] + .06, c[3]))(mail(p)); pin = lambda p: (lambda c: (c[0] + .02, BRICK, .7 + 0 * c[2], c[3] * .4))(cinder(p, rim=.2)); clamp = lambda p: cinder(p, .05, .08, 1.1); hide = lambda p: leather(p, HIDE_, False, .62)

TORSO = {
 'breast': [('glow', .8, 60, (.05, .28)), ('light', .8, 14, (-.60, .45), (-.52, .62)), ('light', .8, 14, (.60, .45), (.52, .60)), ('cut', .7, 1.2, (.42, .52), (.22, .66)), ('light', .8, 6, (-.12, .92), (0, .965), (.12, .92)), ('dusk', .5, 45, (0, .04))], 'belly': [('dent', .6, 11, (.30, .6)), ('light', .6, 6, (-.2, .93), (.2, .93))], 'belly_b': [('light', .7, 12, (-.3, .5), (-.1, .6))],
 'back': [('glow', .8, 60, (0, .45)), ('light', .9, 15, (-.40, .50), (-.30, .70)), ('light', .9, 15, (.40, .50), (.32, .68)), ('cut', .7, 1.3, (.05, .60), (.26, .72)), ('dent', .7, 12, (-.12, .78))], 'yoke': [('light', .7, 10, (-.35, .35), (-.12, .45)), ('light', .7, 5, (-.1, .9), (0, .97), (.1, .9)), ('glow', .5, 35, (.25, .4))], 'waist': [('light', .8, 6, (-.08, .85), (0, .95), (.08, .85)), ('glow', .5, 40, (0, .4))],
 'cap_l': [('light', .9, 13, (-.15, .28), (.15, .30)), ('dent', .9, 12, (.25, .50)), ('light', .9, 6, (-.55, .92), (-.40, .86)), ('light', .9, 6, (.55, .92), (.40, .86)), ('glow', .6, 45, (0, .32))], 'cap_r': [('light', .9, 13, (-.12, .30), (.16, .28)), ('cut', 1., 1.5, (-.28, .38), (.08, .56)), ('light', .9, 6, (-.55, .92), (-.40, .86)), ('light', .9, 6, (.55, .92), (.40, .86)), ('glow', .6, 45, (0, .32))], 'gorget': [('light', .6, 5, (-.3, .4), (.2, .4))],
}
LEGS = {
 'panel_l': [('glow', .6, 45, (0, .5)), ('cut', .8, 1.4, (-.2, .45), (.25, .60)), ('light', .8, 6, (-.1, .93), (.1, .96))], 'panel_r': [('glow', .6, 45, (0, .5)), ('dent', .8, 12, (.15, .66)), ('light', .8, 6, (-.1, .96), (.1, .93))], 'row1_l': [('light', .8, 6, (-.3, .8), (.1, .84)), ('cut', .8, 1.4, (-.05, .45), (.25, .58)), ('glow', .6, 45, (0, .4))], 'row1_r': [('light', .8, 6, (-.1, .84), (.3, .8)), ('dent', .8, 12, (-.15, .55)), ('glow', .6, 45, (0, .4))], 'row2_l': [('light', .8, 6, (-.2, .86), (.2, .88))], 'row2_r': [('light', .8, 6, (-.2, .88), (.2, .86)), ('cut', .6, 1.3, (.1, .6), (.35, .72))],
 'mid': [('glow', .6, 45, (0, .4)), ('light', .9, 6, (-.1, .9), (0, .97), (.1, .9))], 'mid_b': [('light', .9, 17, (-.36, .50), (-.12, .60)), ('light', .8, 17, (.14, .58), (.38, .50)), ('light', .8, 6, (-.1, .92), (0, .97), (.1, .92))], 'tail': [('light', .7, 14, (-.3, .55), (-.2, .80)), ('light', .9, 6, (-.12, .93), (0, .98), (.12, .93)), ('dent', .7, 12, (.35, .62))],
 'knee_l': [('light', 1., 9, (0, .30), (0, .55)), ('cut', .8, 1.3, (.12, .35), (.30, .50)), ('light', .9, 5, (-.9, .85), (-.75, .7)), ('light', .9, 5, (.9, .85), (.75, .7))], 'knee_r': [('light', 1., 9, (0, .32), (0, .58)), ('dent', .9, 9, (-.2, .45)), ('light', .9, 5, (-.9, .85), (-.75, .7)), ('light', .9, 5, (.9, .85), (.75, .7))], 'shield_l': [('light', .8, 6, (0, .5), (0, .9)), ('dent', .7, 9, (.25, .4))], 'shield_r': [('light', .8, 6, (0, .5), (0, .9)), ('cut', .7, 1.2, (-.3, .3), (-.05, .45))],
 'greave_l': [('glow', .5, 40, (.1, .3)), ('cut', .7, 1.3, (-.25, .50), (0, .58)), ('dusk', .6, 40, (0, .97)), ('light', .6, 14, (.8, .3), (.85, .5))], 'greave_r': [('glow', .5, 40, (-.1, .3)), ('dent', .8, 11, (.2, .5)), ('dusk', .6, 40, (0, .97)), ('light', .6, 14, (-.8, .3), (-.85, .5))],
}
HANDS = {'fore_l': [('light', .8, 11, (-.1, .25), (.1, .42)), ('dent', .8, 10, (.2, .55))], 'fore_r': [('cut', .9, 1.4, (-.18, .35), (.14, .50)), ('light', .8, 11, (-.1, .22), (.1, .30))], 'shackle': [('light', .8, 6, (-.3, .5), (.3, .5)), ('dark', .8, 6, (-.6, .8), (.6, .8))], 'plate3': [('light', .7, 5, (-.3, .5), (.3, .5))], 'plate1': [('light', .8, 5, (-.5, .5), (.4, .5))]}
HEAD = {'skull': [('glow', .8, 45, (.1, .3)), ('cut', .8, 1.1, (.35, .45), (.55, .56)), ('dent', .7, 9, (-.45, .5)), ('light', .6, 8, (.8, .5), (.9, .56))], 'brow': [('light', .8, 4, (-.4, .4), (-.15, .6)), ('light', .8, 4, (.15, .6), (.4, .4))], 'face': [('light', .8, 5, (0, .3), (0, .85)), ('cut', .7, 1., (.2, .7), (.4, .8)), ('dent', .5, 7, (-.35, .7))], 'guard': [('light', .7, 5, (-.4, .85), (-.1, .9)), ('dent', .6, 9, (.3, .5))], 'hook': [('light', .8, 4, (0, .05), (0, .4))]}
FEET = {'toe_l': [('light', .9, 8, (-.2, .42), (.2, .45)), ('dent', .7, 8, (.3, .6))], 'toe_r': [('light', .9, 8, (-.2, .45), (.2, .42)), ('cut', .9, 1.4, (-.25, .55), (.2, .66))], 'foot1': [('light', .7, 5, (-.2, .4), (.2, .4))], 'foot2': [('light', .7, 5, (-.2, .4), (.2, .4))], 'heel': [('light', .7, 7, (-.2, .5), (.1, .55))]}
dirt = lambda s, p, c: mud(p, c)


def plates(s):
    two = lambda a: (a, a + 1); a_ = scoot()
    if s.slot == 'torso':
        L = Lines(s, {'arm': ([31], [32])}); yield from under(s, L, chain, shirt=0, gore=(33, 34))
        yield from kit.rows(s, L, TORSO, [('belly', 1, 'body', 'Fm', lambda p: cinder(p, -.02, .10, ridge=.8), a_), ('breast', 2, 'body', 'Fm', lambda p: (soft(p, .72), cinder(p, .015, .17, ridge=.7))[1], a_), ('belly_b', 3, 'body', 'Bm', lambda p: cinder(p, -.01, .10), a_), ('back', 4, 'body', 'Bm', lambda p: (soft(p, .72), cinder(p, .015, .15, ridge=.7))[1], a_), ('yoke', 5, 'body', 'Bm', lambda p: cinder(p, .04, .12), a_), ('waist', 6, 'body', 'R', lambda p: cinder(p, .02, .10)),
            *(('clamp', two(i), 'body', 'S', clamp) for i in (7, 13)), *(('pin', i, 'body', 'N', pin) for i in (9, 10, 11, 12, 15, 16, 17, 18, 24, 25)), ('brand', 19, 'body', 'F', framed), ('gorget', [20, 21], 'body', 'R', lambda p: cinder(p, .03, .08)), *(('clamp', i, 'body', 'N', clamp) for i in (22, 23, 26, 27)), ('ring', 28, 'body', 'B', lambda p: cinder(p, .10, .05, .6)), ('pad', two(29), 'body', 'N', chain), ('cap', two(31), 'arm', 'C', lambda p: cinder(p, .02, .19, ridge=.4), a_)])
    elif s.slot == 'legs':
        L = Lines(s, {'leg': ([18], [19])}); yield from under(s, L, chain, trousers=0); al = lambda s, p, c: c
        yield from kit.rows(s, L, LEGS, [('belt', 1, 'body', 'R', lambda p: cinder(p, .03, .06)), *(('skirt', i, 'body', 'N', chain) for i in (2, 3, 4, 5)), ('panel', two(6), 'body', 'N', lambda p: cinder(p, .0, .14), a_), ('panel', two(8), 'body', 'N', lambda p: cinder(p, .0, .14), a_), ('row2', two(10), 'body', 'S', lambda p: cinder(p, .01), a_), ('row1', two(12), 'body', 'S', lambda p: cinder(p, .025), a_), ('mid', 14, 'body', 'Fm', lambda p: cinder(p, .03, ridge=.8), a_), ('tail', 15, 'body', 'Bm', lambda p: cinder(p, .01, ridge=.7), a_), ('mid_b', 16, 'body', 'Bm', lambda p: cinder(p, .03, ridge=.6), a_), ('brand', 17, 'body', 'B', framed),
            ('greave', two(18), 'leg', 'R', lambda p: cinder(p, .0, .15), a_), ('shield', two(20), 'leg', 'F', lambda p: cinder(p, .02, ridge=1.), a_), ('knee', two(22), 'leg', 'F', lambda p: cinder(p, .035, .18, ridge=1.), a_), ('strap', two(24), 'leg', 'B', hide), ('brand', two(26), 'leg', 'N', framed)])
    elif s.slot == 'hands':
        L = Lines(s, {'arm': ([2], [3])})
        for k in (0, 1): p = Plate(s, [k], L.get('arm', k), ((1, -1)[k], .15, 0), 'round'); yield p, [(None, glove(s, p, k, 12, HIDE_), [])]
        yield from kit.rows(s, L, HANDS, [('fore', two(2), 'arm', 'S', lambda p: cinder(p, .01, .15, ridge=.6), a_), ('shackle', two(4), 'arm', 'S', lambda p: cinder(p, .04, .06, 1.1)), ('brand', two(6), 'arm', 'N', framed), ('ring', two(8), 'arm', 'N', lambda p: cinder(p, .10, .05, .6)), ('clamp', two(10), 'arm', 'N', clamp), ('plate1', two(12), 'arm', 'S', lambda p: cinder(p, .04, .08)), ('plate2', two(14), 'arm', 'S', lambda p: cinder(p, .02, .08)), ('plate3', two(16), 'arm', 'S', lambda p: cinder(p, .01, .10))])
    elif s.slot == 'feet':
        L = Lines(s, {'foot': ([4, 12], [5, 13])})
        yield from kit.rows(s, L, FEET, [*(('shoe', two(i), 'foot', 'R', hide) for i in (0, 2, 4)), ('sole', two(6), 'foot', 'R', lambda p: sole(p, SOLE)), ('foot1', two(8), 'along', 'U', lambda p: cinder(p, .01), dirt), ('foot2', two(10), 'along', 'U', lambda p: cinder(p, .01), dirt), ('toe', two(12), 'along', 'U', lambda p: cinder(p, .02), dirt), ('heel', two(14), 'foot', 'B', lambda p: cinder(p, 0.), dirt)])
    else:
        L = Lines(s, {})
        yield from kit.rows(s, L, HEAD, [('skull', 0, 'head', 'Fm', lambda p: (soft(p, .75), cinder(p, .01, .14, ridge=.9))[1]), ('brow', 1, 'head', 'Fm', lambda p: cinder(p, .04, .08, 1.1)), ('brand', 2, 'head', 'F', framed), ('slit', 3, 'head', 'F', slit), ('face', 4, 'head', 'Fm', lambda p: cinder(p, .0, .14, ridge=.9)), ('guard', 5, 'head', 'B', lambda p: cinder(p, .01, .14)), ('hook', (6, 7), 'head', 'N', lambda p: cinder(p, .06, .22, .8)), ('chain', 8, 'head', 'R', chain)])
