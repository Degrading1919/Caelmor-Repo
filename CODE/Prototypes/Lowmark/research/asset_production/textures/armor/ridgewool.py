"""Art file for Ridge wool: a great felt bell. Thick matte wool with hardly a fold, soft light on round rolled hems, a darker cape, one stripe in two rust values, one horn pin. The curl of the sheet is only a faint matting. Left is the wearer's."""
from softs import *; import kit
FELT = ('#15110f', '#352d28', '#62564c', '#92867a', '#c6bcb0'); CAPE = ('#0f0c0b', '#28211e', '#4a403a', '#73675f', '#a79b92'); ROLL = ('#1b1613', '#40372f', '#72665a', '#a39788', '#d3cabc'); RUST = ('#180b07', '#40241c', '#714636', '#9d6e5a', '#cda390'); EMBER = ('#1f0f07', '#523019', '#8f5a38', '#bd855f', '#e4b896'); BELT = ('#110906', '#2f1b12', '#553726', '#7f5c48', '#b28f7a'); HORN = ('#2b2016', '#6b5640', '#a8926f', '#d6c4a0', '#f5ead0'); WRAP = ('#110a07', '#2d1e16', '#4e382b', '#77594a', '#a98c7b'); BOOT = ('#120b08', '#322218', '#5a4131', '#856751', '#b69780'); SOLE = ('#0b0705', '#1f140e', '#3a291f', '#61493b', '#947a68')
SIZE = dict(legs=1024, torso=1024, hands=512, feet=512, head=512); TARGET = ('open felt', '#62564c')
HIDE_IDS = dict(torso=[5], legs=[1], hands=[0], feet=[0], head=[0])


def felt(p, base=0., pal=FELT, mat=1.):
    """Fulled felt: thick, matte, broad tone; a faint matting in clumps, thumb-soft wear, a lifted nap that catches light on top."""
    b1 = noise(p.P / .100, 191); b2 = noise(p.P / .030, 192); c1 = noise(p.P / .0105, 193); c2 = noise(p.P / .0048, 194); v = .52 + base + .12 * p.N[:, 2] + .07 * (.45 - p.t) + .040 * b1 + .030 * b2 + mat * (.022 * c1 + .016 * c2) - mat * .030 * step(.7, 1.3, c1); v += p.fade * (.05 * gauss(p.d, .004) - .04 * gauss(p.d - .012, .004)); return v - shade(p, .36, .26), pal, full(p, .97), full(p, 0)
def bell(s, p, c):
    """A few broad shallow folds, stiff as a board, opening toward the hem; the inside keeps the outside's tone."""
    a = np.arctan2(p.P[:, 0], -(p.P[:, 1] - .02)); z = p.P[:, 2]; w = noise(P3(np.sin(a) / .6, np.cos(a) / .6, z / .5), 195); f = np.sin(a * 7 + 1.8 * w); short = np.sin(a * 24 + 3 * w) * step(.88, 1.0, z); v, pal, r, m = c; v = v + .070 * f * step(1.0, .7, z) + .045 * short; o = step(.10, .45, p.ao); return np.maximum(v, .38 + .3 * (v - .4)) * (1 - o) + v * o, pal, r, m
def stripe(s, p, c):
    """The rust band: two values, woven in, a little faded where the skirt rubs."""
    K = s.K[p.i]; q = K[:, 0] / K[:, 2].clip(1e-4); k = step(3.4, 4.4, q); up = step(.325, .360, K[:, 1] / K[:, 0].clip(1e-4)); n = noise(p.P / .05, 196); tw = np.sin((p.u + p.v) / .0062 * 2 * np.pi); v = .50 + .6 * (c[0] - .52) + .025 * n + .020 * tw; return [(k, (v, RUST, full(p, .96), full(p, 0)), []), (k * up, (v + .02, EMBER, full(p, .96), full(p, 0)), [])]
def roll(p):
    """A hem rolled thick as a finger: round, light on top, pinched here and there where it was sewn."""
    v, pal, r, m = felt(p, .03, ROLL, 1.2); a = p.along / .034 if hasattr(p, 'along') else p.u / .034; pin = gauss(((p.P @ np.array([.7, .7, .2])) / .042) % 1 - .5, .06); return v - .05 * pin, pal, r, m
FE = lambda b=0., **k: lambda p: felt(p, b, **k); CA = lambda b=0.: lambda p: felt(p, b, CAPE); W = lambda b: lambda p: hide(p, WRAP, b, crease=.9, r=.74); B = lambda b=0., **k: lambda p: hide(p, BOOT, b, **{**dict(crease=.9), **k}); BL = lambda b=0.: lambda p: leather(p, BELT, True, .64)

LEGS = {'belt': [('light', .6, 5, (.2, .3), (.4, .34)), ('light', .5, 4, (-.7, .3), (-.5, .35)), ('dark', .7, 6, (-.12, .15), (-.12, .85))], 'end': [('light', .6, 7, (-.1, .3), (.1, .45)), ('dusk', .5, 30, (0, .95))]}
FEET = {'toe': [('light', .9, 10, (-.2, .42), (.2, .45)), ('cut', .6, 1.3, (.2, .6), (.4, .7))], 'vamp': [('light', .5, 8, (-.3, .5), (.3, .5))]}


def plates(s):
    two = lambda a: (a, a + 1); wet = lambda s, p, c: mud(p, c)
    if s.slot == 'torso':
        L = Lines(s, {'arm': ([12], [13])})
        yield from kit.rows(s, L, {}, [('shirt', [0, 1, 2], 'body', 'R', kit.calm(FE(-.02))), ('body', 3, 'body', 'R', FE(-.01)), ('edge', 4, 'body', 'F', roll), ('cape', 5, 'body', 'R', CA(.02)), ('hem', 6, 'body', 'R', roll), ('neck', 7, 'body', 'R', CA(.0)), ('collar', 8, 'body', 'R', FE(.02)), ('collar', 9, 'body', 'R', FE(.0)), ('pin', 10, 'body', 'F', lambda p: horn(p, HORN)), ('bind', 11, 'body', 'F', BL()), ('sleeve', two(12), 'arm', 'R', FE(.0)), ('hem', two(14), 'arm', 'R', roll), ('inside', two(16), 'arm', 'R', FE(-.06)), ('under', two(18), 'arm', 'R', W(.0)), ('gore', two(20), 'body', 'S', kit.calm(FE(-.02)))])
    elif s.slot == 'legs':
        L = Lines(s, {'leg': ([0], [0])})
        yield from kit.rows(s, L, LEGS, [('leg', 0, 'body', 'R', B(.0)), ('bell', 1, 'body', 'R', FE(.0), bell, stripe), ('hem', 2, 'body', 'R', roll), ('under', 3, 'body', 'R', CA(.0), bell), ('belt', 4, 'body', 'R', BL()), ('buckle', 5, 'body', 'F', BL()), ('tongue', 6, 'body', 'F', BL()), ('end', 7, 'body', 'F', BL())])
    elif s.slot == 'hands':
        L = Lines(s, {'arm': ([0], [1])})
        yield from kit.rows(s, L, {}, [('sleeve', two(0), 'arm', 'R', W(-.05)), *(('wrap', two(i), 'arm', 'R', W((.03, -.02, .05, .0, .03)[i // 2 - 1])) for i in (2, 4, 6, 8, 10)), ('hand', two(12), 'arm', 'R', W(-.02)), ('hand', two(14), 'arm', 'R', W(.03))])
    elif s.slot == 'feet':
        L = Lines(s, {'foot': ([2], [3])})
        yield from kit.rows(s, L, FEET, [('toe', two(0), 'along', 'U', B(.04), wet), ('heel', two(2), 'foot', 'R', B(-.01), wet), ('vamp', two(4), 'along', 'U', B(.02, stitch=True), wet), ('sole', two(6), 'foot', 'R', lambda p: sole(p, SOLE)), ('shaft', two(8), 'foot', 'R', B(.0))])
    else:
        L = Lines(s, {})
        yield from kit.rows(s, L, {}, [('hood', 0, 'head', 'R', CA(.02)), ('seam', 1, 'head', 'N', CA(-.03)), ('rim', 2, 'head', 'F', roll), ('lining', 3, 'head', 'R', CA(-.08)), ('lining', 4, 'head', 'R', CA(-.08))])
