"""Art file for the Steel benchmark. Every plate is named and given its own treatment; every mark in the lists below was placed for that plate. Left means the wearer's left (+x).
Marks: (kind, strength, width in mm, (across, down), ...). across -1..1: + is to the viewer's left when facing the plate (so the wearer's right on the front, left on the back). down runs 0..1. Same art on both bodies."""
from paint_armor import *
STEEL_IDS = dict(legs=[2, 3, 8, 9, 10, 11, *range(12, 22), 24, 25, 26, 27], hands=list(range(2, 20)), torso=[1, 3, 4, 6, 7, 8, 11, 12, 15, 16, 17, *range(21, 27), 90], head=[0, 1, 3, 4, 5, 6, 7, 8], feet=list(range(6, 20)))
SIZE = dict(legs=1024, torso=1024, hands=512, feet=512, head=512)      # about 3.4 to 4.2 px per cm on the body, 6 on the helmet
BODY = Line(np.array([[0, .02, 0], [0, .02, 1.]]), np.array([0, 0, -1.]))

LEGS = {
 # belt: worn where the tongue is pulled, darker under the plates, holes on the wearer's right of the buckle
 'belt': [('light', .7, 5, (.16, .30), (.30, .34)), ('dark', .8, 6, (.10, .15), (.10, .85)), ('dark', .8, 6, (-.10, .15), (-.10, .85)), ('cut', .5, 1.2, (-.32, .40), (-.27, .62)), ('light', .5, 4, (.93, .5), (1., .5)), ('light', .5, 4, (-1., .5), (-.93, .5)), ('cut', .35, 1., (.62, .3), (.70, .5))],
 # front panels: rubbed at the inner fold and dirty at the points
 'navy_fl': [('glow', .8, 60, (.1, .35)), ('dusk', 1., 50, (-.2, .92)), ('light', .5, 5, (-.30, .30), (-.42, .62)), ('cut', .45, 1.2, (.12, .58), (.25, .66))],
 'navy_fr': [('glow', .7, 60, (0, .42)), ('dusk', 1., 50, (.2, .92)), ('light', .5, 5, (.35, .45), (.42, .75))],
 'navy_bl': [('glow', .7, 55, (0, .40)), ('dusk', 1.1, 60, (0, .92)), ('light', .45, 6, (.2, .55), (.35, .80))],
 'navy_br': [('glow', .8, 55, (0, .45)), ('dusk', 1.1, 60, (0, .90)), ('light', .4, 5, (-.3, .35), (-.32, .6))],
 # hip rows, wearer's left: the sword side, so the first row is scored by the scabbard
 'row1_l': [('light', .9, 5, (-.20, .62), (.10, .70), (.35, .66)), ('cut', .8, 1.3, (-.10, .52), (.14, .62)), ('glow', .7, 45, (.1, .45)), ('dark', .6, 9, (-.7, .5), (-.4, .42))],
 'row2_l': [('light', .8, 5, (-.15, .82), (.15, .86)), ('dent', .8, 13, (.28, .70)), ('dusk', .5, 40, (-.5, .6))],
 'row3_l': [('light', .9, 6, (-.10, .88), (.25, .86)), ('cut', .7, 1.3, (-.25, .72), (-.08, .80)), ('dark', .5, 8, (.45, .6), (.65, .7))],
 'row1_r': [('light', .7, 5, (-.30, .66), (0, .70)), ('dent', .7, 12, (-.22, .55)), ('glow', .6, 45, (-.05, .45)), ('dark', .6, 9, (.7, .5), (.4, .42))],
 'row2_r': [('light', .8, 5, (-.10, .85), (.22, .84)), ('dusk', .5, 40, (.5, .6))],
 'row3_r': [('light', .8, 6, (-.25, .86), (.05, .89)), ('dent', .7, 14, (.15, .74)), ('light', .5, 3, (.42, .72), (.55, .82))],
 # the back: the player looks at this most. Seat polish on the wide plate, scuffed tail
 'rear': [('light', .8, 16, (-.34, .60), (-.18, .66)), ('light', .7, 16, (.16, .64), (.36, .58)), ('cut', .6, 1.2, (.42, .50), (.27, .53)), ('dent', .8, 14, (-.45, .50)), ('light', .9, 5, (-.08, .72), (0, .67), (.08, .72)), ('dusk', .5, 60, (0, .15))],
 'tail': [('light', .7, 14, (-.35, .45), (-.28, .75)), ('light', 1., 6, (-.35, .90), (0, .985), (.35, .90)), ('dent', .9, 15, (-.42, .62)), ('dark', .6, 12, (.6, .3), (.62, .55)), ('glow', .6, 45, (0, .55))],
 # knees take the knocks
 'knee_l': [('light', 1., 9, (0, .38), (0, .62)), ('cut', .8, 1.2, (.34, .30), (.26, .44)), ('dent', .9, 9, (-.30, .52)), ('light', .8, 4, (-.10, .95), (0, .985), (.10, .95)), ('light', .5, 5, (-.45, .35), (-.30, .44))],
 'knee_r': [('light', 1., 9, (0, .36), (0, .66)), ('dent', 1., 10, (.28, .44)), ('light', .8, 4, (-.10, .95), (0, .985), (.10, .95)), ('light', .5, 5, (.35, .62), (.22, .74))],
 'shin_l': [('light', .8, 6, (0, .20), (0, .50)), ('cut', .7, 1.2, (.34, .50), (.16, .47)), ('dent', .7, 11, (-.22, .50)), ('dark', .8, 14, (-.5, .97), (.5, .97)), ('glow', .5, 45, (.18, .30)), ('light', .5, 4, (.20, .66), (.23, .80))],
 'shin_r': [('light', .8, 6, (0, .26), (0, .62)), ('cut', .6, 1.2, (-.30, .60), (-.24, .72)), ('dent', .7, 12, (.20, .60)), ('dark', .8, 14, (-.5, .97), (.5, .97)), ('glow', .5, 45, (-.18, .34))],
 'calf_l': [('light', .6, 14, (-.20, .22), (-.15, .42)), ('cut', .6, 1.3, (.20, .50), (.42, .58)), ('dark', .9, 14, (-.8, .97), (.8, .97)), ('dent', .6, 11, (.30, .28)), ('light', .6, 4, (0, .60), (0, .85))],
 'calf_r': [('light', .6, 14, (.22, .20), (.18, .44)), ('dent', .7, 12, (-.30, .46)), ('dark', .9, 14, (-.8, .97), (.8, .97)), ('light', .6, 4, (0, .50), (0, .72))],
 'strap': [('light', .6, 4, (-.25, .45), (.25, .45)), ('dark', .6, 6, (.5, .1), (.5, .9)), ('dark', .6, 6, (-.5, .1), (-.5, .9))], 'buckle': [], 'tongue': [],
 'trousers': [], 'tab': [], 'flap': [],
}
HANDS = {
 # the sword arm (right) is scored on the outside; the shield arm (left) is rubbed near the elbow
 'fore_l': [('light', .8, 12, (-.10, .14), (.06, .30)), ('dent', .8, 11, (.18, .42)), ('cut', .5, 1.1, (-.16, .56), (-.06, .64)), ('glow', .6, 45, (0, .35)), ('dark', .6, 9, (-.6, .9), (.6, .9))],
 'fore_r': [('cut', .9, 1.4, (-.14, .30), (.10, .42)), ('light', .8, 6, (0, .08), (0, .28)), ('dent', .7, 10, (-.18, .58)), ('glow', .6, 45, (0, .40)), ('dark', .6, 9, (-.6, .9), (.6, .9))],
 'wrist': [('light', .6, 4, (-.2, .5), (.2, .5))],
 'back_l': [('light', .7, 7, (-.2, .55), (.2, .60)), ('glow', .5, 25, (0, .45))],
 'back_r': [('light', .7, 7, (-.25, .60), (.15, .55)), ('cut', .8, 1.2, (-.20, .28), (.08, .40)), ('dent', .6, 7, (.25, .55))],
 'knuckle_l': [('light', .9, 5, (-.4, .5), (.4, .5))], 'knuckle_r': [('light', 1., 5, (-.4, .5), (.4, .5)), ('cut', .6, 1., (-.1, .25), (.1, .45))], 'glove': [],
 'fing1_l': [('light', .8, 5, (-.6, .55), (-.2, .6))], 'fing1_r': [('light', .8, 5, (-.1, .55), (.5, .6)), ('cut', .5, 1., (.15, .30), (.35, .55))], 'fing2_l': [('light', .7, 5, (.1, .5), (.5, .55))], 'fing2_r': [('light', .8, 5, (-.5, .5), (0, .55))],
 'fing3_l': [], 'fing3_r': [('light', .6, 4, (-.3, .6), (.3, .6))], 'thumb1_l': [('light', .7, 5, (-.2, .5), (.2, .6))], 'thumb1_r': [('light', .7, 5, (-.2, .55), (.2, .5)), ('dent', .5, 6, (.1, .35))], 'thumb2_l': [], 'thumb2_r': [],
}

HEAD = {
 # helmet: a glancing blow on the wearer's right brow, polish on the crown, soot in the eye slit's corners
 'skull': [('glow', .8, 45, (0, .30)), ('cut', .9, 1.0, (.16, .52), (.30, .64)), ('dent', .7, 9, (-.34, .55)), ('light', .8, 7, (.60, .62), (.72, .70)), ('dent', .6, 9, (.86, .50)), ('light', .5, 6, (-.95, .75), (-.86, .78))],
 'brow': [('light', .9, 3, (-.45, .35), (-.10, .75)), ('light', .9, 3, (.10, .75), (.40, .40)), ('cut', .8, 1., (.22, .40), (.30, .72))],
 'face': [('light', .9, 4, (0, .25), (0, .80)), ('cut', .7, .9, (.18, .38), (.40, .50)), ('dent', .5, 7, (-.35, .45)), ('dusk', .7, 22, (-.6, .10)), ('dusk', .7, 22, (.6, .10)), ('glow', .5, 22, (.25, .60)), ('light', .8, 3, (-.12, .93), (0, .985), (.12, .93))],
 'cheek_l': [('light', .7, 4, (-.3, .80), (.4, .86)), ('cut', .5, .8, (.0, .35), (.25, .48))], 'cheek_r': [('light', .7, 4, (-.4, .86), (.3, .80)), ('dent', .5, 6, (.1, .45))], 'boss': [],
 'nape': [('light', .8, 5, (-.45, .88), (-.15, .93)), ('light', .8, 5, (.10, .93), (.50, .88)), ('cut', .7, 1., (-.30, .45), (-.12, .58)), ('dent', .6, 9, (.35, .50)), ('glow', .5, 30, (0, .5)), ('dark', .5, 6, (-.7, .12), (.7, .12))],
}
TORSO = {
 # chest: polished where the arms brush it, a sword score from the wearer's right shoulder, a knock over the ridge
 'chest': [('glow', .8, 60, (.05, .30)), ('cut', .6, 1.1, (.52, .40), (.36, .47)), ('dent', .8, 13, (-.26, .74)), ('light', .8, 7, (0, .30), (0, .62)), ('light', .9, 5, (-.10, .90), (0, .965), (.10, .90)), ('light', .6, 14, (-.62, .52), (-.56, .70)), ('light', .6, 14, (.60, .50), (.55, .68)), ('dusk', .5, 50, (0, .06))],
 'belly': [('light', .7, 6, (0, .58), (0, .80)), ('dent', .7, 11, (-.30, .72)), ('dusk', .7, 45, (-.5, .96)), ('dusk', .7, 45, (.5, .96)), ('glow', .5, 45, (-.12, .66)), ('light', .5, 5, (-.25, .95), (.25, .95))],
 'band_f': [('glow', .8, 50, (.1, .70)), ('light', .5, 5, (-.40, .50), (-.24, .60)), ('dusk', .7, 40, (-.8, .3)), ('dusk', .7, 40, (.8, .3))],
 # back: pack and scabbard wear. The player looks at this most, so it carries as much paint as the chest
 'back': [('glow', .8, 65, (0, .32)), ('light', .8, 14, (-.42, .30), (-.30, .52)), ('light', .8, 14, (.42, .30), (.32, .50)), ('cut', .7, 1.2, (.30, .22), (.36, .44)), ('dent', .8, 13, (-.22, .60)), ('light', .9, 5, (-.10, .90), (0, .965), (.10, .90)), ('light', .7, 6, (0, .28), (0, .60)), ('dusk', .5, 50, (0, .05))],
 'loin': [('light', .7, 6, (0, .56), (0, .78)), ('light', .7, 12, (-.32, .70), (-.22, .84)), ('dent', .6, 11, (.34, .68)), ('dusk', .7, 45, (-.5, .96)), ('dusk', .7, 45, (.5, .96)), ('light', .5, 5, (-.3, .95), (.3, .95))],
 'band_b': [('glow', .8, 50, (-.1, .70)), ('light', .5, 6, (.20, .58), (.38, .48)), ('cut', .5, 1.2, (-.36, .46), (-.22, .56)), ('dusk', .7, 40, (-.8, .3)), ('dusk', .7, 40, (.8, .3))],
 'under_back': [('light', .5, 12, (-.35, .75), (-.20, .80)), ('dent', .5, 9, (.25, .70))],
 'side_l': [('light', .6, 6, (-.1, .30), (.1, .42))], 'side_r': [('light', .6, 6, (.1, .32), (-.1, .44)), ('dent', .6, 9, (.1, .48))],
 'strap': [('light', .5, 4, (-.7, .5), (-.3, .5))], 'clasp': [],
 'gorget': [('light', .7, 5, (-.25, .70), (0, .82), (.25, .70)), ('glow', .5, 30, (0, .5)), ('cut', .5, 1.1, (.30, .45), (.44, .56))], 'collar': [('light', .4, 5, (-.3, .5), (.3, .5))], 'hanger': [],
 # shoulders: the caps take blows. Shield side (left) is dented, sword side (right) is scored
 'cap_l': [('light', .9, 14, (-.12, .30), (.10, .34)), ('dent', 1., 13, (.24, .52)), ('dent', .7, 9, (-.36, .58)), ('cut', .6, 1.2, (-.10, .60), (.08, .68)), ('light', .8, 5, (-.12, .93), (0, .96), (.12, .93)), ('glow', .6, 45, (0, .35))],
 'cap_r': [('light', .9, 14, (-.10, .32), (.14, .30)), ('cut', 1., 1.5, (-.30, .40), (.06, .62)), ('dent', .7, 10, (.34, .46)), ('light', .8, 5, (-.12, .93), (0, .96), (.12, .93)), ('glow', .6, 45, (0, .35))],
 'lame1_l': [('light', .8, 6, (-.15, .80), (.12, .84)), ('dent', .7, 10, (.25, .66))], 'lame1_r': [('light', .8, 6, (-.12, .84), (.15, .80)), ('cut', .7, 1.3, (-.28, .60), (-.06, .72))],
 'lame2_l': [('light', .8, 6, (-.12, .84), (.14, .82)), ('dusk', .5, 35, (-.5, .6))], 'lame2_r': [('light', .8, 6, (-.14, .82), (.12, .84)), ('dent', .7, 10, (-.22, .66)), ('dusk', .5, 35, (.5, .6))], 'shirt': [],
}
FEET = {
 # boots: mud at the welt, toes knocked bright; the right foot leads, so it is scuffed more
 'toe_l': [('light', .9, 7, (-.15, .45), (.12, .48)), ('cut', .6, 1.2, (.15, .55), (.35, .68))],
 'toe_r': [('light', 1., 8, (-.12, .42), (.18, .46)), ('cut', .8, 1.3, (-.35, .55), (-.10, .64)), ('dent', .8, 8, (.30, .60))],
 'mid_l': [('light', .6, 5, (-.10, .35), (.12, .35))], 'mid_r': [('cut', .6, 1.1, (.10, .30), (.28, .42))],
 'mid2_l': [('light', .6, 5, (-.30, .40), (-.05, .35)), ('dent', .5, 7, (.35, .5))], 'mid2_r': [('light', .7, 5, (.05, .35), (.30, .40))],
 'band_l': [('light', .6, 5, (.1, .7), (.4, .75))], 'band_r': [('cut', .5, 1., (-.3, .4), (-.15, .6)), ('light', .5, 5, (0, .7), (.3, .75))],
 'instep_l': [('light', .6, 5, (-.12, .25), (.12, .25))], 'instep_r': [('light', .6, 5, (-.14, .30), (.10, .28))],
 'heel_l': [('light', .8, 7, (-.25, .50), (.10, .55)), ('cut', .7, 1.2, (.05, .35), (.28, .46))], 'heel_r': [('light', .8, 7, (-.10, .48), (.25, .54)), ('dent', .7, 8, (-.30, .42))],
 'cuff_l': [('light', .6, 5, (-.2, .8), (.15, .85)), ('cut', .5, 1., (.35, .35), (.48, .55))], 'cuff_r': [('light', .6, 5, (-.1, .85), (.25, .8)), ('dent', .6, 8, (-.4, .5))], 'sole': [],
}


def holes(p, c):
    """Belt holes: dark, with a lit lower lip."""
    v, pal, r, m = c
    for x in (.052, .076, .100, .124): d = np.hypot(p.u - x, p.v - p.h * .5); v = v - .34 * step(.0036, .0022, d) + .16 * gauss(np.hypot(p.u - x, p.v - p.h * .5 - .0012) - .0042, .0010) * (p.v > p.h * .5)
    return v, pal, r, m
def mud(p, c):
    """Road dirt gathers at the welt and climbs a little unevenly."""
    v, pal, r, m = c; k = step(.050, .016, p.P[:, 2] + .010 * noise(p.P / .022, 51)); return v - .15 * k, pal, r + .22 * k, m
def brow(s, p, c):
    """A drawn shadow where the brow band, side pivots and neck guard sit on the skull, instead of the baked one, which broke into ticks."""
    v, pal, r, m = c; k = np.zeros(len(v), F)
    az = lambda P: np.arctan2(P[:, 0], -P[:, 1]); B = np.linspace(-np.pi, np.pi, 73); mid = (B[1:] + B[:-1]) / 2; mine = az(p.P)
    for i, w in ((1, .012), (8, .010)):      # height above the band's top edge, measured all the way round
        q = s.P[s.C == i]; n = np.digitize(az(q), B) - 1; has = np.array([(n == j).sum() > 20 for j in range(72)]); top = np.array([np.percentile(q[n == j, 2], 99) if has[j] else np.nan for j in range(72)])
        near = np.interp(mine, mid, has.astype(F), period=2 * np.pi); e = p.P[:, 2] - np.interp(mine, mid[has], top[has], period=2 * np.pi); k = np.maximum(k, step(w, .0, e) * step(.4, .9, near))
    for i in (6, 7): q = s.P[s.C == i]; c0 = (q.min(0) + q.max(0)) / 2; R = np.ptp(q[:, 2]) / 2; d = np.hypot(p.P[:, 1] - c0[1], p.P[:, 2] - c0[2]); k = np.maximum(k, step(R + .010, R, d) * (p.P[:, 0] * c0[0] > 0))
    return v - .17 * k, pal, r + .08 * k, m
def topmap(p):
    """Lay the mail flat from above where the surface faces up. Measured by height alone, a level surface has no rows and comes out plain."""
    q = p.N[:, 2] > .62; p.u = np.where(q, p.P[:, 0], p.u); p.v = np.where(q, p.P[:, 1], p.v)
def collar(s, p):
    """Shadow of the collar plate on the chest and back, drawn along its lower edge. The baked one broke into ticks there, so it is lifted first."""
    az = lambda P: np.arctan2(P[:, 0], -P[:, 1] + .02); B = np.linspace(-np.pi, np.pi, 73); mid = (B[1:] + B[:-1]) / 2; q = s.P[s.C == 17]; n = np.digitize(az(q), B) - 1; ok = np.array([(n == j).sum() > 20 for j in range(72)]); low = np.array([np.percentile(q[n == j, 2], 1) if ok[j] else np.nan for j in range(72)])
    e = np.interp(az(p.P), mid[ok], low[ok], period=2 * np.pi) - p.P[:, 2]; near = step(.045, .025, e); p.ao = p.ao + near * (p.ao.clip(.92) - p.ao); p.al = p.al + near * (p.al.clip(.92) - p.al); p.dc = np.where(e < .03, 1., p.dc); return .15 * step(.013, .0, e)
def chevron(p, c, x, z):
    """The guild stamp: a chevron in an upright diamond, 4 cm tall, struck into the plate: thin mid-gray lines with a fine lit lip below each; a little worn. It is no letter."""
    v, pal, r, m = c; fr = p.P[:, 1] < 0; e = np.hypot(p.P[:, 0] - x, p.P[:, 2] - z) + 9. * ~fr; near_ = e < .02; o = p.P[np.argmin(e)]; n = p.N[near_].mean(0); n /= np.linalg.norm(n); up = np.array([0, 0, 1.]) - n * n[2]; up /= np.linalg.norm(up); si = np.cross(up, n); X, Y = (p.P - o) @ si, (p.P - o) @ up      # laid on the plate itself, so it stands upright when you face the plate
    def mark(z0):
        a, b = X / .0158, (Y - z0) / .0200; d = (np.abs(a) + np.abs(b) - 1) * .0121; f = np.abs(b - .22 + .95 * np.abs(a)) * .0132; return np.maximum(step(.0020, .0008, np.abs(d)), step(.0022, .0009, f) * (d < -.0026))
    on = fr * (.86 + .14 * step(-.6, .4, noise(p.P / .007, 61))); k = mark(0.) * on; lip = mark(-.0022) * on * (1 - k); return v - .30 * k + .16 * lip, pal, r + .22 * k, m - .35 * k
def soft(p, lo=.55):
    """Where two plates graze each other the baked shadow breaks into ticks: keep it soft."""
    p.ao, p.al = p.ao.clip(lo), p.al.clip(lo)
def shin(p, c):
    """The shaped upper section: a raised, brighter field that ends in a point on the ridge, with a dark step under it."""
    v, pal, r, m = c; e = (p.t - .27 + .13 * np.abs(p.b).clip(0, 1)) * p.h; return v + .045 * step(.004, -.004, e) * step(-.12, -.01, e) + .13 * gauss(e + .003, .0026) - .15 * gauss(e - .0030, .0034) - .05 * step(.035, .0, e) * (e > 0), pal, r, m
def knee(p, c):
    """Planes that fan out from the centre point to the plate's own four side corners: a lit top, a quiet side wedge, a slightly darker foot, with a soft crease along each line."""
    v, pal, r, m = c; q = np.abs(p.b).clip(0, 1); t0 = .44; up = (p.t - t0 + .27 * q) * p.h; dn = (p.t - t0 - .24 * q) * p.h; out = step(.03, .30, q); side = step(-.003, .003, up) * step(.003, -.003, dn) * out
    return v + .045 * step(.003, -.003, up) * out - .055 * side - .015 * step(-.003, .003, dn) * out + out * (.085 * gauss(up, .0019) + .085 * gauss(dn, .0019)), pal, r, m
def glove(s, p, k, ref=6, stops=HIDE):
    """Worn leather: broad light on knuckles, thumb and heel of the hand, folds at the joints, gaps between the fingers and a stitched seam where back meets palm."""
    v, pal, r, m = leather(p, stops, False, .66); q = s.P[np.isin(s.C, [r_ + k for r_ in np.atleast_1d(ref)])]; y0, y1 = q[:, 1].min() + .006, q[:, 1].max() - .004; top = np.percentile(q[:, 2], 12); sx = 1 if k == 0 else -1; f = (p.P[:, 1] - y0) / (y1 - y0) * 4; h = top - p.P[:, 2]; out = p.N[:, 0] * sx; low = step(.0, .02, h); inf = step(-.15, .05, f) * step(4.15, 3.95, f); fr = f - np.round(f)
    bend = lambda at: gauss(h - at + .004 * np.cos(2 * np.pi * f), .0022); gap = gauss(fr * (y1 - y0) / 4, .0020) * inf * low * (np.round(f) > 0) * (np.round(f) < 4)
    v = v + .10 * np.abs(out) ** 1.5 + .10 * step(.05, -.35, f) * (p.N[:, 1] < .3) + .08 * inf * low * (1 - (2 * fr) ** 2).clip(0) * .8 - .24 * gap - low * inf * (.17 * bend(.024) + .17 * bend(.048)) + low * inf * .09 * (bend(.029) + bend(.053))
    a = p.P[:, 2] / .0085; a = a - np.floor(a); w = gauss(out + .12, .055); st = gauss(out + .12, .05) * step(.1, .2, a) * step(.75, .65, a); v = v - .13 * w + .24 * st; return v, pal, r - .08 * np.abs(out), m
def between(p, c):
    """Finger plates run across all four fingers: a soft dark valley between fingers and a quiet light on the back of each, so the row reads as jointed fingers. The modeled scallops sit at quarters of the plate."""
    v, pal, r, m = c; y0, y1 = p.P[:, 1].min(), p.P[:, 1].max(); f = (p.P[:, 1] - y0) / (y1 - y0) * 4; n = np.round(f); d = np.abs(f - n) * (y1 - y0) / 4; on = (n > 0) & (n < 4); return v - .20 * gauss(d, .0022) * on + .07 * gauss(d - (y1 - y0) / 8, .005), pal, r + .06 * gauss(d, .003) * on, m


def armpit(s, p, x0):
    """The back of the armpit: small at rest, stretched wide when the arm goes up, and seen through the armhole. Shaded mail with little contrast, so the stretch does not show."""
    m = s.body == 'male'; x, y, z = np.abs(p.P[:, 0]) * .205 / x0, p.P[:, 1], p.P[:, 2] + (0. if m else .035); return step(.100, .112, x) * step(.205, .180, x) * (step(.055, .085, y) if m else step(.040, .065, y)) * step(1.20, 1.24, z) * step(1.40, 1.36, z)


def plates(s):
    if s.slot == 'legs':
        A = LEGS; leg = {k: limb(s.P[np.isin(s.C, [26 + k, 24 + k])]) for k in (0, 1)}
        P = lambda ids, line, n, face=None: Plate(s, ids if isinstance(ids, list) else [ids], line, face, n); St = lambda ids, line, n, face=None, **k: (lambda p: (p, [(None, steel(p, **k), A[n])]))(P(ids, line, n, face))
        # trousers: each leg wraps its own limb below the crotch, the seat wraps the body
        c = s.C == 0; z = .80 if s.body == 'male' else .84
        for k, sel in ((0, c & (s.P[:, 0] >= 0) & (s.P[:, 2] < z)), (1, c & (s.P[:, 0] < 0) & (s.P[:, 2] < z)), (2, c & (s.P[:, 2] >= z))): s.C[sel] = 100 + k; p = P(100 + k, leg[k] if k < 2 else BODY, 'round'); yield p, [(None, mail(p), [])]
        p = P(1, BODY, 'round'); yield p, [(None, holes(p, leather(p)), A['belt'])]
        yield St(2, BODY, 'buckle', rim=1.2, grad=.08, base=.05); yield St(3, BODY, 'tongue', rim=.8, base=.03)
        for i in (4, 5, 6, 7): p = P(i, BODY, 'tab'); yield p, [(None, mail(p), [])]
        for i, n in ((8, 'navy_fl'), (9, 'navy_fr'), (10, 'navy_bl'), (11, 'navy_br')): p = P(i, BODY, n); yield p, [(None, steel(p, rim=1.1, base=.04, grad=.10), []), (p.navy, cloth(p), A[n])]
        for i, n, rim in ((16, 'row1_l', .8), (14, 'row2_l', .7), (12, 'row3_l', .7), (17, 'row1_r', .8), (15, 'row2_r', .7), (13, 'row3_r', .7)): yield St(i, BODY, n, rim=rim, worn=.45)
        yield St(19, BODY, 'rear', (0, 1, 0), rim=.9, ridge=1.); yield St(18, BODY, 'tail', (0, 1, 0), rim=.9, ridge=1., base=.01)
        for k, e in ((0, 'l'), (1, 'r')):
            p, _ = St(20 + k, leg[k], 'knee_' + e); yield p, [(None, knee(p, steel(p, rim=1.25, ridge=1.4, base=.03, worn=.55, planes=.9)), A['knee_' + e])]; p = P(22 + k, leg[k], 'strap', (0, 1, 0)); yield p, [(None, leather(p), A['strap'])]
            p, _ = St(26 + k, leg[k], 'shin_' + e, (0, -1, 0)); soft(p); yield p, [(None, shin(p, steel(p, rim=.8, ridge=1.5, grad=.18, base=.03, planes=1.1)), A['shin_' + e])]
            p, _ = St(24 + k, leg[k], 'calf_' + e, (0, 1, 0)); soft(p); yield p, [(None, steel(p, rim=.7, ridge=1.2, grad=.18, base=.02, planes=.7), A['calf_' + e])]
    elif s.slot == 'hands':
        A = HANDS
        for k, e in ((0, 'l'), (1, 'r')):
            sx = 1 if k == 0 else -1; arm = limb(s.P[s.C == 2 + k]); out = (sx, .15, 0)
            p = Plate(s, [0 + k], arm, out, 'round'); yield p, [(None, glove(s, p, k), A['glove'])]
            for i, n, o in ((2, 'fore_' + e, dict(rim=.9, ridge=1., grad=.16)), (4, 'wrist', dict(rim=.8, grad=.05, base=.02)), (8, 'back_' + e, dict(rim=.8, ridge=.7)), (6, 'knuckle_' + e, dict(rim=.8, ridge=.5, base=.02))): p = Plate(s, [i + k], arm, out, n); yield p, [(None, steel(p, **o), A[n])]
            for i, n in ((10, 'fing1_'), (12, 'fing2_'), (14, 'fing3_')): p = Plate(s, [i + k], arm, out, n + e); yield p, [(None, between(p, steel(p, rim=.8, grad=.12, base=.02)), A[n + e])]
            for i, n in ((16, 'thumb1_'), (18, 'thumb2_')): p = Plate(s, [i + k], arm, (-.3 * sx, -1, 0), n + e); yield p, [(None, steel(p, rim=.8, ridge=.4, grad=.12, base=.02), A[n + e])]
    elif s.slot == 'torso':
        A = TORSO; under = s.C == 6; s.C[s.C > 6] -= 1; s.C[under] = 90      # the steel strip under the backplate came later: it gets its own number, so the others keep theirs
        x0 = .205 if s.body == 'male' else .172; up = 1.20 if s.body == 'male' else 1.17; F_, B_ = (0, -1, 0), (0, 1, 0); arm = {}
        def St(i, line, n, face=None, mid=False, **o): p = Plate(s, [i], line, face, n, mid); return p, steel(p, **o)
        for k, sx in ((0, 1), (1, -1)): sel = (s.C == 0) & (s.P[:, 0] * sx > x0); arm[k] = limb(s.P[sel]); s.C[sel] = 100 + k
        for i, l in ((0, BODY), (100, arm[0]), (101, arm[1]), (27, BODY), (28, BODY)):      # 27 and 28: the chest panels behind the armholes, the same mail as the shirt they continue
            # mail in the arm opening must read as mail while casting: less occlusion there, a soft shadow only near the plate's edge
            p = Plate(s, [i], l, F_, 'round')
            if i in (0, 27, 28): q = step(.085, .095, np.abs(p.P[:, 0])) > .5; fy = np.abs(p.N[:, 1]) >= np.abs(p.N[:, 0]); p.u = np.where(q, np.where(fy, p.P[:, 0], p.P[:, 1]), p.u)      # flat mapping where the shirt runs out into the sleeve
            if i in (0, 27, 28): topmap(p)
            o = step(up - .03, up + .03, p.P[:, 2]) * (1 if i in (0, 27, 28) else step(.10, .04, np.abs(p.P[:, 0]) - x0)); p.ao = p.ao + o * (p.ao.clip(.72) - p.ao); p.al = p.al + o * (p.al.clip(.62) - p.al); v, pal, r, m = mail(p); v = v + .09 * o
            if i in (0, 100, 101): k = armpit(s, p, x0); v = v + k * (.06 + .18 * (v - .24) - v); r = r + k * (.92 - r); m = m * (1 - .85 * k)
            yield p, [(None, (v, pal, r, m), [])]
        for i, n, f, o in ((1, 'belly', F_, dict(rim=.5, ridge=.9, grad=.10)), (4, 'loin', B_, dict(rim=.5, ridge=.9, grad=.10)), (3, 'chest', F_, dict(rim=1.15, ridge=1., grad=.18, base=.01)), (6, 'back', B_, dict(rim=1.15, ridge=1., grad=.18, base=.01))):
            p = Plate(s, [i], BODY, f, n, True); dark = collar(s, p) if i in (3, 6) else 0.
            if i in (3, 6): soft(p, .74)      # the sides lie under the shoulders at rest and show when an arm is raised
            if i in (1, 4): soft(p, .90)      # the chest's baked shadow showed as a smudge once the chest lifts
            c = steel(p, **o); c = (c[0] - dark, *c[1:])
            if i in (3, 6): c = (c[0] + .10 * gauss(p.d, .0030) * step(.55, .8, np.abs(p.b)) * step(.75, .55, p.t), *c[1:])      # worn light edge round the arm openings
            if i == 3: c = chevron(p, c, .098 if s.body == 'male' else .100, 1.343 if s.body == 'male' else 1.335)      # inside one texture island, so no seam cuts it
            yield p, [(None, c, A[n])]
        for i, n, f in ((2, 'band_f', F_), (5, 'band_b', B_)): 
            p = Plate(s, [i], BODY, f, n)
            if i == 5: p.ao = p.ao.clip(.96); p.al = p.al.clip(.94)      # tucked inside the waist plate at rest, open when the chest leans forward
            c = cloth(p, folds=.55); yield p, [(None, (c[0] + (.11 if i == 5 else 0.), *c[1:]), A[n])]
        p = Plate(s, [90], BODY, B_, 'under_back'); soft(p, .95); yield p, [(None, steel(p, rim=.7, ridge=.8, grad=.10, base=.05), A['under_back'])]
        for k, e, sx in ((0, 'l', 1), (1, 'r', -1)):
            p = Plate(s, [7 + k], BODY, (sx, 0, 0), 'side_' + e); soft(p, .90); c = steel(p, rim=.7, grad=.12); yield p, [(None, c, A['side_' + e])]
            for i in (9, 13): p = Plate(s, [i + k], BODY, (sx, 0, 0), 'strap'); yield p, [(None, leather(p, BELT, False), A['strap'])]
            for i in (11, 15): p, c = St(i + k, BODY, 'clasp', (sx, 0, 0), rim=1.1, base=.05, grad=.05); yield p, [(None, c, [])]
            p = Plate(s, [19 + k], BODY, None, 'hanger'); topmap(p); p.ao = p.ao.clip(.72); p.al = p.al.clip(.62); yield p, [(None, mail(p), [])]      # mail pad under the cap
            for i, n, o in ((25, 'cap_', dict(rim=1.1, ridge=.5, grad=.18, base=.01, inner=.05)), (23, 'lame1_', dict(rim=.8, ridge=.6, grad=.12, inner=.05)), (21, 'lame2_', dict(rim=.8, ridge=.6, grad=.12, inner=.05))): p, c = St(i + k, arm[k], n + e, (sx, .25, .3), **o); yield p, [(None, c, A[n + e])]
        p, c = St(17, BODY, 'gorget', F_, True, rim=.6, ridge=.4, grad=.10); p.name = 'round'; yield p, [(None, c, A['gorget'])]
        p = Plate(s, [18], BODY, F_, 'round'); yield p, [(None, steel(p, rim=1., base=.04, grad=.05), []), (p.navy, cloth(p, folds=.4), A['collar'])]
    elif s.slot == 'head':
        A = HEAD; Q = Line(s.P, np.array([0, 0, -1.])); Q.m = np.array([0, .005, 0]); S_ = lambda i, n, face=None, mid=False, **o: (lambda p: (p, [(None, steel(p, **o), A[n])]))(Plate(s, [i], Q, face, n, mid))
        p = Plate(s, [0], Q, (0, -1, 0), 'skull', True); soft(p, .8); p.dr = np.where((p.P[:, 1] > .02) & (p.N[:, 1] > .05), np.abs(p.P[:, 0]), p.dr); p.fade = np.maximum(p.fade, .75); yield p, [(None, brow(s, p, steel(p, rim=.0, ridge=1.1, grad=.14, base=.01)), A['skull'])]; yield S_(1, 'brow', (0, -1, 0), True, rim=1.25, ridge=.5, base=.04, grad=.10); yield S_(3, 'face', (0, -1, 0), True, rim=.9, ridge=1.1, grad=.18)
        p = Plate(s, [2], Q, (0, -1, 0), 'slit'); yield p, [(None, (np.full(len(p.i), .02, F), MAIL, np.full(len(p.i), .95, F), np.zeros(len(p.i), F)), [])]
        yield S_(4, 'cheek_l', rim=.6); yield S_(5, 'cheek_r', rim=.6); yield S_(6, 'boss', rim=1., base=.03); yield S_(7, 'boss', rim=1., base=.03); yield S_(8, 'nape', (0, 1, 0), True, rim=.8, ridge=.9, grad=.18)
        p = Plate(s, [9], Q, (0, -1, 0), 'round'); yield p, [(None, mail(p), [])]
    elif s.slot == 'feet':
        A = FEET
        for k, e in ((0, 'l'), (1, 'r')):
            foot = Line(s.P[s.C == 2 + k], np.array([0, 0, -1.])); foot.m = s.P[s.C == 2 + k].mean(0); along = Line(s.P[s.C == 4 + k], np.array([0, -1., -.35])); q = s.P[s.C == 4 + k]; along.m = np.array([(q[:, 0].min() + q[:, 0].max()) / 2, q[:, 1].mean(), .0])
            for i in (0, 2): p = Plate(s, [i + k], foot, (0, -1, 0), 'round'); yield p, [(None, mail(p), [])]
            p = Plate(s, [4 + k], foot, (0, -1, 0), 'round'); c = leather(p, TAN, False, .82, .6); yield p, [(None, (c[0] - .14 + .05 * np.sin(p.P[:, 2] / .0052 * 2 * np.pi) * (np.abs(p.N[:, 2]) < .5) + .16 * step(-.55, -.9, p.N[:, 1]) * step(.004, .014, p.P[:, 2]), *c[1:]), A['sole'])]      # stacked leather
            for i, n, o in ((6, 'toe_' + e, dict(rim=.5, ridge=.7, grad=.10, occ=1.35)), (8, 'mid_' + e, dict(rim=.8, ridge=.8, grad=.10, occ=1.35)), (10, 'mid2_' + e, dict(rim=.8, ridge=.8, grad=.10, occ=1.35)), (12, 'instep_' + e, dict(rim=.8, ridge=.8, grad=.10, occ=1.35))): p = Plate(s, [i + k], along, (0, 0, 1), n); yield p, [(None, mud(p, steel(p, base=-.02, **o)), A[n])]
            for i, n, f in ((14, 'heel_' + e, (0, 1, 0)), (16, 'band_' + e, (0, -1, 0)), (18, 'cuff_' + e, (0, -1, 0))): p = Plate(s, [i + k], foot, f, n if i == 14 else 'round'); yield p, [(None, mud(p, steel(p, rim=.7, ridge=.7 if i > 14 else 0., grad=.14, base=-.02)), A[n])]
