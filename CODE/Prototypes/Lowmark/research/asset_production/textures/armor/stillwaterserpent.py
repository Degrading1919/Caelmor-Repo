"""Stillwater Serpent: which recipe each named part gets, and the hand-placed marks. Marks are (kind, strength, width in mm, points...) in the part's own space: across -1..1 (+ is to the viewer's left when facing the plate), down 0..1.
Pale belly skin belongs only on the edges the modeler colored pale; the vertex colors say where."""
from paint_armor import *
from steel import glove, soft
SIZE = dict(legs=1024, torso=1024, hands=512, feet=512, head=512); TARGET = ('main hide', '#2c484b')
HIDE_IDS = dict(head=[0], feet=[8, 9, 10, 11, 12, 13], hands=[2, 3, 4, 5, 6, 7, 8, 9, 18, 19], legs=[*range(9, 21)], torso=[3, *range(9, 27)])
HEAD = {'hood': [('dusk', .6, 50, (.45, .90)), ('dusk', .5, 60, (-.55, .85))]}
FEET = {
 'wrap_r': [('cut', .6, 1.3, (-.18, .48), (-.05, .54))],
 'toe_l': [('light', .8, 9, (-.20, .52), (.10, .56)), ('dent', .6, 9, (.30, .60))], 'toe_r': [('light', .8, 8, (-.05, .50), (.28, .55)), ('cut', .6, 1.3, (-.30, .60), (-.12, .66))],
 'vamp_l': [('dark', .6, 5, (-.35, .70), (0, .74), (.35, .69)), ('dark', .5, 4, (-.28, .58), (.05, .61), (.30, .57))], 'vamp_r': [('dark', .6, 5, (-.32, .69), (.04, .73), (.36, .70)), ('dark', .5, 4, (-.25, .60), (.28, .58))],
}
def near(P, pts, every=1):
    """Distance from each texel to the closest of these points."""
    q = pts[::every]; D = np.empty(len(P), F)
    for k in range(0, len(P), 20000): a = P[k:k + 20000]; D[k:k + 20000] = np.sqrt(((a * a).sum(1)[:, None] - 2 * a @ q.T + (q * q).sum(1)).clip(0).min(1))
    return D
def curve(x, y, n=60, period=None, top=False):
    """y as a smooth function of x, from scattered texels."""
    b = np.linspace(x.min(), x.max(), n + 1); k = np.digitize(x, b[1:-1]); ok = np.array([(k == j).sum() > 3 for j in range(n)]); m = (b[1:] + b[:-1]) / 2; v = np.array([(np.percentile(y[k == j], 99) if top else np.median(y[k == j])) if o else 0 for j, o in enumerate(ok)]); return lambda q: np.interp(q, m[ok], v[ok], period=period)


def edges(s, p):
    """The modeler's edge colors: pale belly skin, and the soft teal of inner edges."""
    k = s.K[p.i]; r = k[:, 0] / k[:, 1].clip(1e-5); return (r > .60) & (k[:, 0] > .03), (r > .30) & (r <= .60) & (k[:, 1] > .14)
JOINT = dict(male=dict(shoulder=(.170, .077, 1.372), elbow=(.302, .053, 1.115), wrist=(.387, -.004, .937), hip=(.090, .023, .899), knee=(.130, .033, .501), ankle=(.172, .050, .094)),
             female=dict(shoulder=(.134, .075, 1.321), elbow=(.248, .057, 1.103), wrist=(.330, .010, .954), hip=(.088, .018, .926), knee=(.128, .033, .514), ankle=(.171, .065, .091)))      # the reviewed models' own joints, left side, height up
def folds(p, body, top, mid, low, inner, sets, side):
    """Broad soft cloth folds round a bent joint, painted by hand rules: they bunch up in the crook, fan out and fade toward the outside of the limb. inner: the side the joint closes on.
    sets: (height along the limb from the joint, how far it swings away on the outer side, strength, half width, how far round it reaches, turn)."""
    J = JOINT[body]; J = dict(J, shoulder2=J['shoulder'], shoulder=np.array(J['shoulder']) + (np.array(J['shoulder']) - J['elbow']) * (mid == 'shoulder2')); flip = np.array([side, 1, 1.]); A, B, C = (np.array(J[k]) * flip for k in (top, mid, low)); q = p.P - B; a1, a2 = (B - A) / np.linalg.norm(B - A), (C - B) / np.linalg.norm(C - B); ax = a1 + a2; ax /= np.linalg.norm(ax)
    t = np.where((q @ ax) < 0, q @ a1, q @ a2); e = np.array(inner, float) * flip; e -= ax * (e @ ax); e /= np.linalg.norm(e); f = np.cross(ax, e) * side; r = q - (q @ ax)[:, None] * ax; ph = np.arctan2(r @ f, r @ e); v = np.zeros(len(p.i), F)
    for n, (at, swing, amt, w, reach, turn) in enumerate(sets):
        a = np.angle(np.exp(1j * (ph - turn))); x = t - at - swing * (1 - np.cos(a)) - .016 * np.sin(a) * np.sign(turn) - .007 * np.sin(2.3 * a + n * 1.7) - .004 * noise(p.P / .045, 90 + n); k = amt * step(reach, reach * .45, np.abs(a)) * (.82 + .3 * noise(p.P / .07, 120 + n)); wide = w * (1 + .5 * np.abs(a) / reach)
        v = v + k * (.15 * gauss(x + 1.25 * wide, wide) - .20 * gauss(x, .62 * wide))      # a lit roll with a soft dark valley under it
    return v
ARM = ((-.060, -.060, 1.1, .0125, 1.5, .7), (-.024, -.030, 1.6, .0115, 1.7, -.6), (.006, .012, 1.6, .0100, 1.8, .5), (.036, .045, 1.2, .0115, 1.5, -.5))
PIT = ((.060, .085, 1.5, .0140, 1.5, .8), (.105, .100, 1.3, .0150, 1.6, -.7), (.160, .080, .9, .0160, 1.3, .4))
KNEE = ((-.140, -.110, .8, .0170, 1.2, .8), (-.088, -.085, 1., .0150, 1.3, -.8), (-.050, -.050, 1.2, .0130, 1.3, .7), (-.018, .020, 1.2, .0115, 1.5, -.5))
BOOT_TOP = ((.018, -.030, 1.5, .0095, 1.5, 2.3), (-.004, -.035, 1.4, .0105, 1.5, -2.4), (-.045, .060, .9, .0140, 1.2, 2.9))      # the boot's rim sits just under the knee
def dark(p, body, slot):
    """The nearly black cloth: broad folds where the arm and leg bend, gather under the arm and tuck into the boots."""
    v, pal, r, m = cloth(p, CHARCOAL); x = p.P[:, 0]
    for side in (1, -1):
        on = step(.0, .02, x * side)
        if slot == 'torso': on = step(JOINT[body]['shoulder'][0] - .03, JOINT[body]['shoulder'][0] + .01, x * side); v = v + on * (folds(p, body, 'shoulder', 'elbow', 'wrist', (0, -1, 0), ARM, side) + folds(p, body, 'shoulder', 'shoulder2', 'elbow', (-1, 0, 0), PIT, side))
        else: v = v + on * (folds(p, body, 'hip', 'knee', 'ankle', (0, 1, 0), KNEE, side) + folds(p, body, 'hip', 'knee', 'ankle', (0, 1, 0), BOOT_TOP, side))
    return v, pal, r, m
def panel(s, i, line, streak=.5, base=0., tip=None, lean=.25, grow=1., scale=None):
    """One modeled scale or panel: darker at the root, lighter toward its tip, one long soft streak, faint growth lines that follow its edge. No small scales on it, unless scale asks for one patch.
    The tip is where the modeled edge is, so every scale on the mantle and skirt gets its own direction."""
    p = Plate(s, [i], line, (0, -1, 0), 'round'); soft(p, .45 if s.slot != 'torso' else .82); base = base - .045; out = np.sign((p.N * (p.P - s.P.mean(0)) * [1, 1, 0]).sum(1)) if s.slot == 'torso' else np.ones(len(p.i))
    if s.slot == 'torso': p.ao, p.al = np.where(out < 0, p.ao.clip(.92), p.ao), np.where(out < 0, p.al.clip(.92), p.al)      # the closed inside of a shoulder scale shows below the shoulder: it stays scale, not black
    pale, soft_ = edges(s, p); on = pale | soft_; n = (p.N * out[:, None]).mean(0); c0 = p.P.mean(0); a = np.array(tip, F) if tip is not None or not on.any() else p.P[on].mean(0) - c0
    if tip is None and not on.any(): a = np.array([0, 0, -1.], F)
    n = n / max(np.linalg.norm(n), 1e-6); a = a - n * (a @ n) * (np.linalg.norm(p.N.mean(0)) > .5); a /= np.linalg.norm(a); c = np.cross(n, a); c /= max(np.linalg.norm(c), 1e-6); q = p.P - c0; t = q @ a; lo, hi = np.percentile(t, (1, 99)); L = hi - lo; t = (t - lo) / L; x = q @ c; x = x - np.median(x); b = x / np.percentile(np.abs(x), 98); p.t = t.clip(0, 1)
    D = near(p.P, p.P[on], 20) if on.any() else np.full(len(p.i), 1., F); st = gauss(b + .22 - lean * (t - .5), .20) * step(.12, .40, t) * step(.95, .62, t) * step(.004, .014, D); fc, show = scale(p, t * L, x, D) if scale else (None, 0.)
    v, pal, r, m = serpent(p, fc, show, base=base, grad=-.38, streak=.75 * streak * st, lift=1.4, seed=i); core = gauss(b + .24 - lean * (t - .5), .055) * step(.22, .45, t) * step(.86, .66, t) * step(.006, .016, D); v = v + .12 * min(streak + .15, .8) * core; r = r - .05 * step(.0, .5, st)      # half of the light is painted, the rest comes from the smoother skin and moves with the lamp
    v = v + 0.; v = v - .055 * b.clip(-1.2, 1.2) ** 2 - .14 * gauss(D - .003, .0045); f = grow * step(.1, .4, t)
    for d in (.014, .028): v = v - .035 * f * gauss(D - d, .0032) + .025 * f * gauss(D - d - .005, .003)
    e = belly(p, x, -.03); return p, [(None, (v, pal, r, m), []), (soft_, (np.full(len(v), .40, F) + .08 * p.N[:, 2] - shade(p, .30, .18), TRIM, np.full(len(v), .62, F), np.zeros(len(v), F)), []), (pale, e, [])]
def level(p, z, n=48):
    """Height within a wrap, 0 at its lower and 1 at its upper edge, measured all the way round the body without a start line."""
    a = (np.arctan2(p.P[:, 1] - .02, p.P[:, 0]) / (2 * np.pi) + .5) * n; b = a.astype(int) % n; ok = [j for j in range(n) if (b == j).sum() > 20]; E = np.array([np.percentile(z[b == j], (3, 97)) for j in ok]); c = np.array(ok) + .5; kern = np.array([1, 2, 3, 2, 1]) / 9
    lo, hi = (np.convolve(np.pad(np.interp(np.arange(n) + .5, c, E[:, q], period=n), 2, mode='wrap'), kern, 'valid') for q in (0, 1)); lo, hi = (np.interp(a, np.arange(n) + .5, q, period=n) for q in (lo, hi)); return ((z - lo) / np.maximum(hi - lo, .03)).clip(0, 1)
def sash(s, i, face, pale=False, streak=.6, scales_=False, base=0.):
    """A diagonal chest wrap: smooth, with one streak along it. The pale one carries two or three long soft belly folds instead."""
    Q = Line(s.P, np.array([0, 0, -1.])); Q.m = np.array([0, 0, 0]); p = Plate(s, [i], Q, face, 'round'); soft(p, .62); back = .62 + .32 * step(-.07, -.01, p.P[:, 1]); p.ao, p.al = np.maximum(p.ao, back), np.maximum(p.al, back)      # the mantle's baked shadow on side and back would show as a swirl once the mantle lifts
    z = p.P[:, 2]; w = z + .65 * p.u; lo, hi = np.percentile(w, (2, 98)); k = (w - lo) / (hi - lo); al = (p.u - .65 * z) / 1.19; a0, a1 = np.percentile(al, (2, 98)); g = (al - a0) / (a1 - a0); bend = .05 * np.sin(g * 5 + i) + .03 * noise(P3(al / .08, al * 0, i), 5)
    if pale:
        v = .47 + .10 * p.N[:, 2] + .05 * noise(p.P / .09, 62) + .02 * noise(p.P / .02, 63) - shade(p, .36, .24)
        for at, amt in ((.24, .8), (.50, 1.), (.76, .8)): x = (k - at - bend) * (hi - lo) / 1.19; fade = step(.0, .25, g) * step(1., .7, g + .15 * np.sin(at * 40)); v = v + amt * fade * (.055 * gauss(x - .006, .006) - .105 * gauss(x + .003, .0055))
        v = v - .22 * step(.15, .0, k) - .22 * step(.85, 1., k) - .08 * step(.12, .0, g) - .08 * step(.88, 1., g) + .05 * gauss(k - .5, .22)      # rounded: darker toward its edges
        return p, [(None, (v, BELLY, np.full(len(v), .70, F), np.zeros(len(v), F)), [])]
    st = gauss(k - .58 - bend, .10) * step(.12, .4, g) * step(.92, .6, g); fc, show = (rows(al - a0, (w - lo) / 1.19, .030, .15, .2), step(.42, .22, k + .06 * noise(p.P / .05, 57)) * step(.04, .12, k) * step(.05, .2, g) * step(.98, .8, g)) if scales_ else (None, 0.)
    v, pal, r, m = serpent(p, fc, show, base=base, grad=.14, streak=.7 * streak * st, seed=i); h = level(p, z); v = v + .13 * (step(.25, .75, h) - .5) - .12 * step(.14, .0, h)      # each wrap runs from dark to light, so the wraps part in shade, where no sheen helps
    under = np.maximum(step(-.25, -.60, p.N[:, 2]) * step(.30, .10, h), step(.10, .02, s.al[p.i]) * step(.10, .02, s.ao[p.i]))      # the rolled underside and buried cloth: dark and matte, or they flash where the wraps part in the bow
    return p, [(None, (v - .20 * under, pal, np.maximum(r - .05 - .04 * st, .98 * under), m), [])]
def strap(s, ids_line, i, side=False):
    """A reed strap. Round a limb it is measured from its own middle height; a hanging strap from its own middle line."""
    p = Plate(s, [i], ids_line, (0, -1, 0), 'round')
    if side: y = 1 if p.P[:, 1].mean() > 0 else -1; mid = curve(p.P[:, 2], p.P[:, 0], 24); a = p.P[:, 0] - mid(p.P[:, 2]); return p, [(None, reed(p, p.P[:, 2], a, np.percentile(np.abs(a), 95), .0155), [])]
    th = p.u / p.R; h = p.v; mid = curve(th, h, 48); a = (h - mid(th)) * .85; return p, [(None, reed(p, p.u * 1.1, a, np.percentile(np.abs(a), 95), .0115), [])]
def seams(p, c, sx, top):
    """What makes it a glove and not a hand: a sewn seam where back meets palm, round thumb and little finger, wide enough for this map, and deep creases across the wrist and the base of the thumb."""
    v, pal, r, m = c; out = p.N[:, 0] * sx; g = gauss(out + .05, .15); a = p.P[:, 2] / .012; a = a - np.floor(a); v = v - .17 * g + .26 * gauss(out + .05, .07) * step(.08, .20, a) * step(.62, .50, a); z = p.P[:, 2] - top - .012 * p.P[:, 1] / .05
    for at, k in ((.030, .8), (.052, 1.), (.071, .9)): e = z - at - .006 * noise(P3(p.u / .03, at * 50 + 0 * p.u, 1), 5); v = v - .15 * k * gauss(e, .0030) + .08 * k * gauss(e - .0062, .0032)
    return v, pal, r, m
def warm(p, base): v, _, r, m = steel(p, base=base); return v, PEWTER, r + .06, m      # an old, warm metal, as on the sheet
def flat(p, v, stops, r, m=0.): n = len(p.i); return np.broadcast_to(np.asarray(v, F), n).copy(), stops, np.full(n, r, F), np.full(n, m, F)


def plates(s):
    pale = s.K[:, 0] > .13; pale &= s.K[:, 1] > s.K[:, 0] * 1.02
    if s.slot == 'head':
        Q = Line(s.P, np.array([0, 0, -1.])); Q.m = np.array([0, .02, 0]); p = Plate(s, [0], Q, (0, 1, 0), 'round'); on = pale[p.i]; az = np.arctan2(p.P[:, 0], p.P[:, 1] - .02)
        e = p.P[on & (p.P[:, 1] > -.02)]; ea = curve(e[:, 2], np.arctan2(e[:, 0], e[:, 1] - .02)); z = p.P[:, 2]; rad = np.hypot(p.P[:, 0], p.P[:, 1] - .02); D = near(p.P, e, 40); gap = az - ea(z); side = np.where(gap > 0, 1., -1.) * step(-.06, .02, p.P[:, 1])      # + is the panel that laps over, - is the one beneath
        over, under = step(0, .5, side), step(0, .5, -side); lean = np.sqrt(1 + (rad.clip(.03) * (ea(z + .006) - ea(z - .006)) / .012) ** 2); beside = lambda off: (gap - off) * rad / lean      # metres from a line that follows the S edge at a fixed turn round the head, all the way to the hem
        low = step(.12, .30, p.t); rim = near(p.P, s.P[s.C == 1], 25); y, h = p.P[:, 1] + .10, .13 - z; show = step(.105, .055, rim + .012 * noise(p.P / .05, 57)) * step(.0, .02, rim) * step(.92, .70, p.t) * step(.012, .055, np.abs(p.P[:, 0]))
        streak = gauss(beside(.62 + .10 * p.t), .0085 + .010 * np.sin(np.pi * p.t.clip(0, 1))) * step(.14, .34, p.t) * step(.80, .50, p.t) * over; v, pal, r, m = serpent(p, rows(.66 * y + .75 * h, .75 * y - .66 * h, .036, .35, .22), show, grad=.20, lift=1.15, streak=streak)
        for off, k in ((.34, 1.), (.98, .8)): x = beside(off); v = v + over * low * k * (.065 * gauss(x - .005, .008) - .135 * gauss(x + .006, .0065))      # two soft folds beside the S edge, down to the hem
        v = v - .17 * under * step(.020, .001, D) - .10 * step(.012, .0, z - z.min()); yield p, [(None, (v, pal, r, m), HEAD['hood']), (on, belly(p, p.v * 1.3), [])]
        p = Plate(s, [1], Q, (0, -1, 0), 'round'); yield p, [(None, belly(p, np.arctan2(p.P[:, 0], p.P[:, 2] + .04) * .13, .03), [])]
        for i in (2, 3): p = Plate(s, [i], Q, (0, 1, 0), 'round'); yield p, [(None, cloth(p, LINING, .5), [])]
    elif s.slot == 'feet':
        for k, e in ((0, 'l'), (1, 'r')):
            sx = 1 if k == 0 else -1; q = s.P[s.C == 10 + k]; leg = limb(q); foot = Line(s.P[s.C == 2 + k], np.array([0, 0, -1.])); foot.m = s.P[s.C == 2 + k].mean(0); al = Line(s.P[s.C == 4 + k], np.array([0, -1., -.35])); w = s.P[s.C == 4 + k]; al.m = np.array([(w[:, 0].min() + w[:, 0].max()) / 2, w[:, 1].mean(), 0]); out = (sx, -.4, 0)
            for i, n in ((8, 'liner'), (10, 'wrap_' + e), (12, 'low_' + e)):
                p = Plate(s, [i + k], leg, out, 'round'); p.name = n if i > 8 else 'round'; on = pale[p.i]; th = p.u / p.R; z = p.P[:, 2]; ed = curve(th, z, 40, top=True); f = ed(th) - z; turns = {8: 12, 10: 13, 12: 12}[i]; size = 2 * np.pi * p.R / turns; D = near(p.P, p.P[on], 25) if on.any() else np.full(len(p.i), 1., F)
                fc = rows(f + size * .3, p.u, size, wander=0.); show = 0. if i != 10 else step(.115, .055, f + .014 * noise(p.P / .05, 57)) * step(-.95, .1, np.cos(th)); streak = gauss(th + .30, .26) * step(.02, .06, f) * step(.17, .09, f) if i == 10 else None
                v, pal, r, m = serpent(p, fc, show, base=-.05 if i == 8 else 0., grad=.13, streak=None if streak is None else .42 * streak, lift=1.35, seed=i + k * 20, turns=turns); v = v - .10 * step(.012, .002, D); lay = [(None, (v, pal, r, m), FEET.get(n, []))]
                if i == 10: side_ = np.abs(p.N[:, 0] * -(p.P[:, 1] - leg.m[1]) + p.N[:, 1] * (p.P[:, 0] - leg.m[0])) / np.hypot(p.P[:, 0] - leg.m[0], p.P[:, 1] - leg.m[1]); end = (side_ > .72) & (f > .006) | on & (f > .022); on = on & ~end; lay.append((end, (v - .14, pal, r, m), []))      # the wrap's end inside the leg: dark teal, not a pale line
                if i == 12: on2 = on & (f < .02); on = on & ~on2; lay.append((on2, (np.full(len(p.i), .74, F) + .05 * p.N[:, 2], SERPENT, np.full(len(p.i), .62, F), np.zeros(len(p.i), F)), []))      # inner edge: soft teal, no pale border
                yield p, lay + [(on, belly(p, th * p.R), [])]
            p = Plate(s, [14 + k], leg, out, 'round'); th = p.u / p.R; mid = curve(th, p.P[:, 2], 48); w = p.P[:, 2] - mid(th); yield p, [(None, reed(p, p.u * 1.15, w * .85, np.percentile(np.abs(w * .85), 96)), [])]
            for i, n, l, f in ((0, 'toe_' + e, al, (0, 0, 1)), (4, 'vamp_' + e, al, (0, 0, 1)), (2, 'heel', foot, (0, 1, 0))): p = Plate(s, [i + k], l, f, n if i != 2 else 'round'); v, pal, r, m = leather(p, BOOT, False, .60, .55); yield p, [(None, (v - .10, pal, r + .15, m), FEET.get(n, []))]
            p = Plate(s, [6 + k], foot, (0, -1, 0), 'round'); c = leather(p, TAN, False, .82, .6); yield p, [(None, (c[0] - .12, *c[1:]), [])]
    elif s.slot == 'hands':
        for k in (0, 1):
            arm = limb(s.P[s.C == 4 + k]); sx = 1 if k == 0 else -1; p = Plate(s, [k], arm, (sx, 0, 0), 'round'); yield p, [(None, seams(p, glove(s, p, k, 18, GLOVE), sx, np.percentile(s.P[s.C == 18 + k][:, 2], 12)), [])]
            patch = lambda p, f, x, D: (rows(f.max() - f, x, .025, .15, .1), step(.050, .024, D + .008 * noise(p.P / .04, 57)) * step(.0, .008, D))      # the one patch of small scales on the hands: the big upper plate, under its pale edge
            yield panel(s, 4 + k, arm, .5, scale=patch); yield panel(s, 2 + k, arm, 0., -.05); yield panel(s, 6 + k, arm, .4); yield panel(s, 8 + k, arm, .3); yield panel(s, 10 + k, arm, 0.); yield panel(s, 18 + k, arm, .5)
            for i in (12, 14, 16): yield strap(s, arm, i + k)
    elif s.slot == 'legs':
        Q = Line(s.P, np.array([0, 0, -1.])); Q.m = np.array([0, .01, 0])
        for i in (0, 1, 2, 7, 8, 25, 26): p = Plate(s, [i], limb(s.P[s.C == i]) if i in (25, 26, 1, 2) else Q, (0, -1, 0), 'round'); soft(p, .72); yield p, [(None, dark(p, s.body, s.slot), [])]
        for i in (3, 6): p = Plate(s, [i], Q, (0, -1, 0), 'round'); c = leather(p, BROWN, True, .58); yield p, [(None, c, [])]
        for i in (4, 5): p = Plate(s, [i], Q, (0, -1, 0), 'round'); yield p, [(None, warm(p, .02), [])]
        for i in range(9, 21): yield panel(s, i, Q, {9: .2, 12: .2, 11: .4, 14: .4, 10: .7, 13: .7, 15: .5, 16: .5, 17: .6, 18: .6, 19: .7, 20: .7}[i], base=-.08 if i in (9, 12) else -.02)
        for i in range(21, 25): yield strap(s, Q, i, True)
    elif s.slot == 'torso':
        Q = Line(s.P, np.array([0, 0, -1.])); Q.m = np.array([0, .0, 0]); fr, bk = (0, -1, 0), (0, 1, 0); o = s.C.max() - 32      # the man has one more part, an undershirt front, before the others
        for i in range(o + 1): p = Plate(s, [i], Q, fr, 'round'); soft(p, .72); yield p, [(None, dark(p, s.body, s.slot), [])]
        yield sash(s, 1 + o, fr, True); yield sash(s, 4 + o, bk, True); yield sash(s, 2 + o, fr, streak=.7, scales_=True); yield sash(s, 3 + o, fr, streak=.3, base=-.03); yield sash(s, 5 + o, bk if s.P[s.C == 5 + o][:, 1].mean() > .02 else fr, streak=.5)
        for i in (6, 27, 28, 29, 30, 7): p = Plate(s, [i + o], Q, fr, 'round'); soft(p, .85); v, pal, r, m = serpent(p, base=-.09 if i == 7 else -.02, grad=.08); f = noise(P3(p.u / .16, p.v / .010, i), 21); v = v + (.05 * f if i != 7 else 0.) + .06 * gauss(p.d, .003); yield p, [(None, (v, pal, r + .05, m), [])]
        for i in range(8, 27): yield panel(s, i + o, Q, {12: .6, 26: .5}.get(i, .22 if i > 17 else .32), base=-.05 if 17 < i < 26 else 0., grow=.8)
        p = Plate(s, [31 + o], Q, fr, 'round'); yield p, [(None, warm(p, -.06), [])]
        p = Plate(s, [32 + o], Q, fr, 'round'); q = p.P - p.P.mean(0); h = q[:, 2] / np.abs(q[:, 2]).max(); x = q[:, 0] / np.abs(q[:, 0]).max(); yield p, [(None, flat(p, .52 - .20 * h + .10 * x + .30 * gauss(np.hypot(x + .35, h - .45), .28) + .10 * gauss(np.hypot(x - .3, h + .5), .35), GLASS, .34), [])]
