"""Art file for the Steel benchmark. Every plate is named and given its own treatment; every mark in the lists below was placed for that plate. Left means the wearer's left (+x).
Marks: (kind, strength, width in mm, (across, down), ...). across -1..1 runs to the wearer's left on front plates, down runs 0..1. Same art on both bodies."""
from paint_armor import *
STEEL_IDS = dict(legs=[2, 3, 8, 9, 10, 11, *range(12, 22), 24, 25, 26, 27], hands=list(range(2, 10)), torso=[], head=[0, 1, 3, 4, 5, 6, 7, 8], feet=list(range(6, 16)))
SIZE = dict(legs=1024, torso=1024, hands=512, feet=512, head=512)      # about 3.4 to 4.2 px per cm on the body, 6 on the helmet
BODY = Line(np.array([[0, .02, 0], [0, .02, 1.]]), np.array([0, 0, -1.]))

LEGS = {
 # belt: worn where the tongue is pulled, darker under the plates, holes on the wearer's left of the buckle
 'belt': [('light', .7, 5, (.16, .30), (.30, .34)), ('dark', .8, 6, (.10, .15), (.10, .85)), ('dark', .8, 6, (-.10, .15), (-.10, .85)), ('cut', .5, 1.2, (-.32, .40), (-.27, .62)), ('light', .5, 4, (.93, .5), (1., .5)), ('light', .5, 4, (-1., .5), (-.93, .5)), ('cut', .35, 1., (.62, .3), (.70, .5))],
 # front panels: rubbed at the inner fold and dirty at the points
 'navy_fl': [('glow', .8, 60, (.1, .35)), ('dusk', 1., 50, (-.2, .92)), ('light', .5, 5, (-.30, .30), (-.42, .62)), ('cut', .45, 1.2, (.12, .58), (.25, .66))],
 'navy_fr': [('glow', .7, 60, (0, .42)), ('dusk', 1., 50, (.2, .92)), ('light', .5, 5, (.35, .45), (.42, .75))],
 'navy_bl': [('glow', .7, 55, (0, .40)), ('dusk', 1.1, 60, (0, .92)), ('light', .45, 6, (.2, .55), (.35, .80))],
 'navy_br': [('glow', .8, 55, (0, .45)), ('dusk', 1.1, 60, (0, .90)), ('cut', .5, 1.2, (-.22, .62), (-.05, .70)), ('light', .4, 5, (-.3, .35), (-.32, .6))],
 # hip rows, wearer's left: the sword side, so the first row is scored by the scabbard
 'row1_l': [('light', .9, 5, (-.20, .62), (.10, .70), (.35, .66)), ('cut', .8, 1.3, (-.10, .52), (.14, .62)), ('cut', .5, 1., (.02, .48), (.20, .56)), ('glow', .7, 45, (.1, .45)), ('dark', .6, 9, (-.7, .5), (-.4, .42))],
 'row2_l': [('light', .8, 5, (-.15, .82), (.15, .86)), ('dent', .8, 13, (.28, .70)), ('dusk', .5, 40, (-.5, .6))],
 'row3_l': [('light', .9, 6, (-.10, .88), (.25, .86)), ('cut', .7, 1.3, (-.25, .72), (-.08, .80)), ('dark', .5, 8, (.45, .6), (.65, .7))],
 'row1_r': [('light', .7, 5, (-.30, .66), (0, .70)), ('dent', .7, 12, (-.22, .55)), ('glow', .6, 45, (-.05, .45)), ('dark', .6, 9, (.7, .5), (.4, .42))],
 'row2_r': [('light', .8, 5, (-.10, .85), (.22, .84)), ('cut', .6, 1.2, (.10, .68), (.26, .74)), ('dusk', .5, 40, (.5, .6))],
 'row3_r': [('light', .8, 6, (-.25, .86), (.05, .89)), ('dent', .7, 14, (.15, .74)), ('light', .5, 3, (.42, .72), (.55, .82))],
 # the back: the player looks at this most. Seat polish on the wide plate, scuffed tail
 'rear': [('light', .8, 16, (-.34, .60), (-.18, .66)), ('light', .7, 16, (.16, .64), (.36, .58)), ('cut', .7, 1.3, (.20, .42), (.33, .52)), ('cut', .45, 1., (.25, .40), (.36, .49)), ('dent', .8, 14, (-.45, .50)), ('light', .9, 5, (-.08, .72), (0, .67), (.08, .72)), ('dusk', .5, 60, (0, .15))],
 'tail': [('light', .7, 14, (-.35, .45), (-.28, .75)), ('light', 1., 6, (-.35, .90), (0, .985), (.35, .90)), ('cut', .8, 1.4, (.22, .60), (.46, .72)), ('cut', .5, 1.1, (.30, .58), (.50, .67)), ('dent', .9, 15, (-.42, .62)), ('dark', .6, 12, (.6, .3), (.62, .55)), ('glow', .6, 45, (0, .55))],
 # knees take the knocks
 'knee_l': [('light', 1., 9, (0, .38), (0, .62)), ('cut', .9, 1.4, (.18, .42), (.42, .56)), ('cut', .6, 1.1, (.24, .38), (.44, .49)), ('dent', .9, 9, (-.30, .52)), ('light', .8, 4, (-.10, .95), (0, .985), (.10, .95)), ('light', .5, 5, (-.45, .35), (-.30, .44))],
 'knee_r': [('light', 1., 9, (0, .36), (0, .66)), ('dent', 1., 10, (.28, .44)), ('cut', .8, 1.3, (-.40, .60), (-.16, .50)), ('light', .8, 4, (-.10, .95), (0, .985), (.10, .95)), ('light', .5, 5, (.35, .62), (.22, .74))],
 'shin_l': [('light', .8, 6, (0, .20), (0, .50)), ('cut', .8, 1.4, (.10, .36), (.24, .43)), ('dent', .7, 11, (-.22, .50)), ('dark', .8, 14, (-.5, .97), (.5, .97)), ('cut', .5, 1.1, (-.16, .72), (-.07, .78)), ('glow', .5, 45, (.18, .30)), ('light', .5, 4, (.20, .66), (.23, .80))],
 'shin_r': [('light', .8, 6, (0, .26), (0, .62)), ('cut', .7, 1.3, (-.26, .28), (-.10, .34)), ('cut', .5, 1.1, (-.22, .33), (-.12, .37)), ('dent', .7, 12, (.20, .60)), ('dark', .8, 14, (-.5, .97), (.5, .97)), ('glow', .5, 45, (-.18, .34))],
 'calf_l': [('light', .6, 14, (-.20, .22), (-.15, .42)), ('cut', .6, 1.3, (.20, .50), (.42, .58)), ('dark', .9, 14, (-.8, .97), (.8, .97)), ('dent', .6, 11, (.30, .28)), ('light', .6, 4, (0, .60), (0, .85))],
 'calf_r': [('light', .6, 14, (.22, .20), (.18, .44)), ('dent', .7, 12, (-.30, .46)), ('dark', .9, 14, (-.8, .97), (.8, .97)), ('cut', .55, 1.2, (-.10, .74), (.12, .69)), ('light', .6, 4, (0, .50), (0, .72))],
 'strap': [('light', .6, 4, (-.25, .45), (.25, .45)), ('dark', .6, 6, (.5, .1), (.5, .9)), ('dark', .6, 6, (-.5, .1), (-.5, .9))], 'buckle': [], 'tongue': [],
 'trousers': [], 'tab': [], 'flap': [],
}
HANDS = {
 # the sword arm (right) is scored on the outside; the shield arm (left) is rubbed near the elbow
 'fore_l': [('light', .8, 12, (-.10, .14), (.06, .30)), ('dent', .8, 11, (.18, .42)), ('cut', .5, 1.1, (-.16, .56), (-.06, .64)), ('glow', .6, 45, (0, .35)), ('dark', .6, 9, (-.6, .9), (.6, .9))],
 'fore_r': [('cut', .9, 1.4, (-.14, .30), (.10, .42)), ('cut', .7, 1.2, (-.06, .28), (.12, .37)), ('cut', .5, 1., (.02, .56), (.14, .61)), ('light', .8, 6, (0, .08), (0, .28)), ('dent', .7, 10, (-.18, .58)), ('glow', .6, 45, (0, .40)), ('dark', .6, 9, (-.6, .9), (.6, .9))],
 'wrist': [('light', .6, 4, (-.2, .5), (.2, .5))],
 'back_l': [('light', .7, 7, (-.2, .55), (.2, .60)), ('cut', .6, 1.1, (.05, .30), (.22, .42)), ('glow', .5, 25, (0, .45))],
 'back_r': [('light', .7, 7, (-.25, .60), (.15, .55)), ('cut', .8, 1.2, (-.20, .28), (.08, .40)), ('cut', .5, 1., (-.12, .24), (.10, .32)), ('dent', .6, 7, (.25, .55))],
 'knuckle_l': [('light', .9, 5, (-.4, .5), (.4, .5))], 'knuckle_r': [('light', 1., 5, (-.4, .5), (.4, .5)), ('cut', .6, 1., (-.1, .25), (.1, .45))], 'glove': [],
}

HEAD = {
 # helmet: a glancing blow on the wearer's left brow, polish on the crown, soot in the eye slit's corners
 'skull': [('glow', .8, 45, (0, .30)), ('cut', .9, 1.0, (.16, .52), (.30, .64)), ('cut', .5, .8, (.20, .50), (.31, .59)), ('dent', .7, 9, (-.34, .55)), ('light', .8, 7, (.60, .62), (.72, .70)), ('cut', .6, .9, (-.80, .56), (-.70, .68)), ('dent', .6, 9, (.86, .50)), ('light', .5, 6, (-.95, .75), (-.86, .78))],
 'brow': [('light', .9, 3, (-.45, .35), (-.10, .75)), ('light', .9, 3, (.10, .75), (.40, .40)), ('cut', .8, 1., (.22, .40), (.30, .72))],
 'face': [('light', .9, 4, (0, .25), (0, .80)), ('cut', .7, .9, (.18, .38), (.40, .50)), ('dent', .5, 7, (-.35, .45)), ('dusk', .7, 22, (-.6, .10)), ('dusk', .7, 22, (.6, .10)), ('glow', .5, 22, (.25, .60)), ('light', .8, 3, (-.12, .93), (0, .985), (.12, .93))],
 'cheek_l': [('light', .7, 4, (-.3, .80), (.4, .86)), ('cut', .5, .8, (.0, .35), (.25, .48))], 'cheek_r': [('light', .7, 4, (-.4, .86), (.3, .80)), ('dent', .5, 6, (.1, .45))], 'boss': [],
 'nape': [('light', .8, 5, (-.45, .88), (-.15, .93)), ('light', .8, 5, (.10, .93), (.50, .88)), ('cut', .7, 1., (-.30, .45), (-.12, .58)), ('dent', .6, 9, (.35, .50)), ('glow', .5, 30, (0, .5)), ('dark', .5, 6, (-.7, .12), (.7, .12))],
}
FEET = {
 # boots: mud at the welt, toes knocked bright; the right foot leads, so it is scuffed more
 'toe_l': [('light', .9, 7, (-.15, .45), (.12, .48)), ('cut', .6, 1.2, (.15, .55), (.35, .68))],
 'toe_r': [('light', 1., 8, (-.12, .42), (.18, .46)), ('cut', .8, 1.3, (-.35, .55), (-.10, .64)), ('cut', .5, 1., (-.30, .64), (-.12, .72)), ('dent', .8, 8, (.30, .60))],
 'mid_l': [('light', .6, 5, (-.10, .35), (.12, .35))], 'mid_r': [('cut', .6, 1.1, (.10, .30), (.28, .42))],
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
def fingers(s, p, k):
    """Finger plates painted on the back of the glove: four fingers, two overlapping lames each, starting under the knuckle plate."""
    q = s.P[s.C == 6 + k]; y0, y1 = q[:, 1].min() + .006, q[:, 1].max() - .004; top = np.percentile(q[:, 2], 12); sx = 1 if k == 0 else -1; f = (p.P[:, 1] - y0) / (y1 - y0) * 4; col = np.floor(f); fx = np.abs(f - col - .5) * 2; h = top - p.P[:, 2]; row = np.floor(h / .024 + .12 * np.cos((f - col - .5) * 3)); fy = h / .024 + .12 * np.cos((f - col - .5) * 3) - row
    out = p.N[:, 0] * sx; on = step(.10, .32, out) * step(.94, .84, fx) * step(-1.2, -1.1, h / .024) * step(2.0, 1.9, h / .024 + .12 + .22 * (f - col - .5) ** 2 * 4) * (f > 0) * (f < 4)
    v = .52 + .10 * (1 - fx ** 2) - .10 * fy + .16 * gauss(fy - .90, .06) - .22 * gauss(fy, .10) - .16 * gauss(fx - .84, .10) + .06 * p.brush(.012, .03, 3) + .08 * p.N[:, 2] - shade(p); return on, (v, STEEL, .42 + .05 * fx, np.full(len(v), .85, F)), []


def plates(s):
    if s.slot == 'legs':
        A = LEGS; leg = {k: limb(s.P[np.isin(s.C, [26 + k, 24 + k])]) for k in (0, 1)}
        P = lambda ids, line, n, face=None: Plate(s, ids if isinstance(ids, list) else [ids], line, face, n); St = lambda ids, line, n, face=None, **k: (lambda p: (p, [(None, steel(p, **k), A[n])]))(P(ids, line, n, face))
        # trousers: each leg wraps its own limb below the crotch, the seat wraps the body
        c = s.C == 0; z = .80 if s.body == 'male' else .84
        for k, sel in ((0, c & (s.P[:, 0] >= 0) & (s.P[:, 2] < z)), (1, c & (s.P[:, 0] < 0) & (s.P[:, 2] < z)), (2, c & (s.P[:, 2] >= z))): s.C[sel] = 100 + k; p = P(100 + k, leg[k] if k < 2 else BODY, 'round'); yield p, [(None, mail(p), [])]
        p = P(1, BODY, 'round'); yield p, [(None, holes(p, leather(p, NAVY)), A['belt'])]
        yield St(2, BODY, 'buckle', rim=1.2, grad=.08, base=.05); yield St(3, BODY, 'tongue', rim=.8, base=.03)
        for i in (4, 5, 6, 7): p = P(i, BODY, 'tab'); yield p, [(None, mail(p), [])]
        for i, n in ((8, 'navy_fl'), (9, 'navy_fr'), (10, 'navy_bl'), (11, 'navy_br')): p = P(i, BODY, n); yield p, [(None, steel(p, rim=1.1, base=.04, grad=.10), []), (p.navy, leather(p, NAVY, False, .68, 0.), A[n])]
        for i, n, rim in ((16, 'row1_l', .8), (14, 'row2_l', .7), (12, 'row3_l', .7), (17, 'row1_r', .8), (15, 'row2_r', .7), (13, 'row3_r', .7)): yield St(i, BODY, n, rim=rim, worn=.45)
        yield St(19, BODY, 'rear', (0, 1, 0), rim=.9, ridge=1.); yield St(18, BODY, 'tail', (0, 1, 0), rim=.9, ridge=1., base=.01)
        for k, e in ((0, 'l'), (1, 'r')):
            yield St(20 + k, leg[k], 'knee_' + e, rim=1.25, ridge=1.1, base=.02, worn=.55); p = P(22 + k, leg[k], 'strap', (0, 1, 0)); yield p, [(None, leather(p, NAVY), A['strap'])]
            yield St(26 + k, leg[k], 'shin_' + e, (0, -1, 0), rim=.7, ridge=1., grad=.20); yield St(24 + k, leg[k], 'calf_' + e, (0, 1, 0), rim=.6, ridge=.9, grad=.18)
    elif s.slot == 'hands':
        A = HANDS
        for k, e in ((0, 'l'), (1, 'r')):
            sx = 1 if k == 0 else -1; arm = limb(s.P[s.C == 2 + k]); out = (sx, .15, 0)
            p = Plate(s, [0 + k], arm, out, 'round'); yield p, [(None, leather(p, HIDE, False, .74), A['glove']), fingers(s, p, k)]
            for i, n, o in ((2, 'fore_' + e, dict(rim=.9, ridge=1., grad=.16)), (4, 'wrist', dict(rim=.8, grad=.05, base=.02)), (8, 'back_' + e, dict(rim=.8, ridge=.7)), (6, 'knuckle_' + e, dict(rim=.8, ridge=.5, base=.02))): p = Plate(s, [i + k], arm, out, n); yield p, [(None, steel(p, **o), A[n])]
    elif s.slot == 'head':
        A = HEAD; Q = Line(s.P, np.array([0, 0, -1.])); Q.m = np.array([0, .005, 0]); S_ = lambda i, n, face=None, mid=False, **o: (lambda p: (p, [(None, steel(p, **o), A[n])]))(Plate(s, [i], Q, face, n, mid))
        p = Plate(s, [0], Q, (0, -1, 0), 'skull', True); p.ao = p.ao.clip(.6); p.dr = np.where((p.P[:, 1] > .02) & (p.N[:, 1] > .05), np.abs(p.P[:, 0]), p.dr); p.fade = np.maximum(p.fade, .75); yield p, [(None, steel(p, rim=.0, ridge=1.1, grad=.14, base=.01), A['skull'])]; yield S_(1, 'brow', (0, -1, 0), True, rim=1.25, ridge=.5, base=.04, grad=.10); yield S_(3, 'face', (0, -1, 0), True, rim=.9, ridge=1.1, grad=.18)
        p = Plate(s, [2], Q, (0, -1, 0), 'slit'); yield p, [(None, (np.full(len(p.i), .02, F), MAIL, np.full(len(p.i), .95, F), np.zeros(len(p.i), F)), [])]
        yield S_(4, 'cheek_l', rim=.6); yield S_(5, 'cheek_r', rim=.6); yield S_(6, 'boss', rim=1., base=.03); yield S_(7, 'boss', rim=1., base=.03); yield S_(8, 'nape', (0, 1, 0), True, rim=.8, ridge=.9, grad=.18)
        p = Plate(s, [9], Q, (0, -1, 0), 'round'); yield p, [(None, mail(p), [])]
    elif s.slot == 'feet':
        A = FEET
        for k, e in ((0, 'l'), (1, 'r')):
            foot = Line(s.P[s.C == 2 + k], np.array([0, 0, -1.])); foot.m = s.P[s.C == 2 + k].mean(0); along = Line(s.P[s.C == 4 + k], np.array([0, -1., -.35])); q = s.P[s.C == 4 + k]; along.m = np.array([(q[:, 0].min() + q[:, 0].max()) / 2, q[:, 1].mean(), .0])
            for i in (0, 2): p = Plate(s, [i + k], foot, (0, -1, 0), 'round'); yield p, [(None, mail(p), [])]
            p = Plate(s, [4 + k], foot, (0, -1, 0), 'round'); c = leather(p, TAN, False, .82, .6); yield p, [(None, (c[0] - .14 + .05 * np.sin(p.P[:, 2] / .0052 * 2 * np.pi) * (np.abs(p.N[:, 2]) < .5), *c[1:]), A['sole'])]      # stacked leather
            for i, n, o in ((6, 'toe_' + e, dict(rim=.5, ridge=.5, grad=.10)), (8, 'mid_' + e, dict(rim=.8, ridge=.8, grad=.10)), (10, 'instep_' + e, dict(rim=.8, ridge=.8, grad=.10))): p = Plate(s, [i + k], along, (0, 0, 1), n); yield p, [(None, mud(p, steel(p, base=-.02, **o)), A[n])]
            for i, n, f in ((12, 'heel_' + e, (0, 1, 0)), (14, 'cuff_' + e, (0, -1, 0))): p = Plate(s, [i + k], foot, f, n if i == 12 else 'round'); yield p, [(None, mud(p, steel(p, rim=.7, ridge=.7 if i == 14 else 0., grad=.14, base=-.02)), A[n])]
