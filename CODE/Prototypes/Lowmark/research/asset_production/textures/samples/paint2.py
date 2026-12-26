"""Material samples, step 2 (plain Python): the revised painting method on the sample forms.

py paint2.py <work folder> [names]
Every plate is painted on its own, in its own space: a broad gradient, a pale rim with a crisp outer line, a dark line where it tucks under its neighbour, then a few placed strokes.
The shine is NOT painted into the colour. Roughness carries it, in the alpha channel of the colour map, so it costs no extra texture. A normal map is written only for the comparison.
"""
import sys, os, json, time
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools')); from brush import *
gauss = lambda x, w: np.exp(-(x / w) ** 2)


class Sample:
    def __init__(s, W, name):
        z = np.load(f'{W}/{name}.npz'); s.name = name; s.info = json.loads(str(z['info']))['parts']; s.mask = m = z['tri'] >= 0; s.shape = m.shape; s.P2, s.N2, s.C2 = z['P'], z['N'], np.where(m, z['C'].astype(int), -1); s.P, s.N, s.G, s.C, s.U = z['P'][m], z['N'][m], z['G'][m], z['C'][m].astype(int), z['flow'][m]
        # borders come from the outline only: folds and creases are not borders
        s.ao, s.al = z['ao_s'][m].clip(0, 1), z['ao_l'][m].clip(0, 1); s.n = len(s.P); s.dx, s.sx, _, s.tx = edge_distance(s.P, s.C, z['edges'][z['edges'][:, 6] > 52], True); s.L = np.zeros((s.n, 3), F); s.R = np.full(s.n, .8, F); s.H = np.zeros(s.n, F); s.M = np.zeros(s.n, F)
    def img(s, a): o = np.zeros(s.shape + a.shape[1:], F); o[s.mask] = a; return o
P3 = lambda u, v, k=0: np.stack([u, v, np.full(len(u), k, F)], 1)


class Plate:
    """One plate's own coordinates: u across, v down (metres), t = v from 0 at the top to 1, d = distance to its outline."""
    def __init__(p, s, k):
        p.i = i = np.nonzero(s.C == k)[0]; p.f = s.info[k]; p.k = k; p.u, p.v = s.U[i].T; p.t = p.v / p.f['h']; p.d = s.dx[i]; p.N, p.P = s.N[i], s.P[i]; p.ao, p.al = s.ao[i], s.al[i]; p.b = p.u / (p.f['w'] / 2); p.along = s.tx[i]
    def brush(p, across, down, seed): return noise(P3(p.u / across, p.v / down, p.k * 3.7), seed) + .4 * noise(P3(p.u / across * 2.3, p.v / down * 2.3, p.k * 5.1), seed + 1)
def cool(lab, v, amt):
    """Shadows lean blue, lights lean warm."""
    lab[:, 2] += amt * (v - .5) * 2; return lab


def steel(p, s, soft=1.):
    """Straight, trained work: long clean gradients, a raised pale border, very little wear."""
    v = .46 + .30 * step(1.05, -.05, p.t) - .15 + .12 * p.N[:, 2] + .05 * np.abs(p.N[:, 1]); st = p.brush(.030, .22, 3); v += .035 * step(-.6, .6, st) - .017 + .010 * p.brush(.004, .09, 5)
    rim = step(.0068, .0060, p.d); groove = gauss(p.d - .0074, .0011); lip = gauss(p.d, .0014); v += .11 * rim - .20 * groove + .20 * lip * (.6 + .4 * step(-.4, .5, noise(P3(p.along * .8, p.along * 0, p.k), 8)))
    ridge = p.f['name'] in ('breast', 'collar') or 'fauld' in p.f['name']
    if ridge: v += .13 * gauss(p.u, .0022) - .07 * gauss(np.abs(p.u) - .0065, .0035)      # the crease down the middle
    v -= .34 * (1 - p.ao) ** 1.2 + .20 * (1 - p.al); r = .42 - .08 * rim - .10 * lip + .16 * (1 - p.al) + .05 * st + .10 * groove; h = .0006 * rim - .0005 * groove
    L = ramp(v.clip(0, 1), ['#232a34', '#566270', '#9aa5ae', '#d0d8dd', '#f4f8fa'], [.03, .27, .53, .82, 1.]); return cool(L, v, .008), r, h, .85


def mail(p, s):
    """Rows of rings drawn large enough to survive the game's resolution; alternate rows lean the other way."""
    pitch = .0135; q = p.v / (pitch * .70); row = np.floor(q); fy = q - row - .5; fx = p.u / pitch + .5 * (row % 2); col = np.floor(fx); fx = fx - col - .5; lean = np.where(row % 2 > 0, 1, -1); x, y = fx * 1.0, fy * .70; d = np.hypot(x * .92 + lean * y * .30, y * 1.10); ring = gauss(d - .36, .105); hole = step(.26, .10, d); up = np.clip(-y / .3, -1, 1)
    v = .30 + .30 * ring + .16 * ring * up - .20 * hole + .10 * p.N[:, 2] + .08 * (rng_row(row * 37 + col) - .5) * ring + .06 * p.brush(.05, .08, 4); v -= .30 * (1 - p.ao) + .16 * (1 - p.al); r = .42 + .30 * hole + .10 * (1 - ring); return cool(ramp(v.clip(0, 1), ['#0c0e13', '#22262d', '#4d545d', '#929ba3', '#d5dde1'], [.03, .27, .52, .82, 1.]), v, .005), r, .0014 * ring, .8
def rng_row(k): q = (k.astype(np.int64) * 7919 + 104729) % 9973; return ((q * q * 31 + q * 17) % 9973 / 9973).astype(F)


def leather(p, s, stops=('#1c0f09', '#4a2c1b', '#7a4e32', '#ad7c55', '#d6ad84'), stitch=True, sheen=.55):
    """Waxed hide: burnished dark edge, broad rubbed centre, a stitch line, creases only where it bends."""
    v = .50 + .10 * step(1, 0, p.t) + .12 * p.N[:, 2] + .09 * step(-.7, .8, p.brush(.035, .06, 3)) - .045; d1, b2, _, _ = cells(P3(p.u / .0042, p.v / .0042, p.k), 7); v -= .030 * (1 - step(0, .18, b2)); burn = gauss(p.d, .0055); v += -.17 * burn + .20 * gauss(p.d, .0010); r = np.full(len(v), sheen, F) - .10 * step(.45, .7, v); h = -.00012 * (1 - step(0, .18, b2))
    cre = gauss(noise(P3(p.u / .030, p.v / .009, p.k), 12), .07) * step(.0, .5, noise(P3(p.u / .05, p.v / .04, p.k), 13)) * step(.004, .012, p.d); v -= .11 * cre; h -= .0003 * cre
    if stitch:
        a = p.along * .01 / .0085; a = a - np.floor(a); th = gauss(p.d - .0085, .0013) * step(.06, .14, a) * step(.80, .72, a); hole = gauss(p.d - .0085, .0017) * (1 - step(.06, .14, a) * step(.80, .72, a)); v -= .12 * hole + .08 * gauss(p.d - .0085, .0032); h += .0005 * th
    v -= .32 * (1 - p.ao) + .20 * (1 - p.al); L = cool(ramp(v.clip(0, 1), stops, [.05, .30, .54, .84, 1.]), v, .010)
    if stitch: L = mix(L, np.broadcast_to(oklab(hexc('#d8bd8c')), L.shape) + np.stack([.25 * (v - .5), v * 0, v * 0], 1), .85 * th); r = r + .25 * th
    return L, r, h, 0.
def buckle(p, s):
    v = .52 + .14 * p.N[:, 2] + .28 * gauss(p.d, .0013) - .35 * step(.0045, .0060, p.d) - .2 * (1 - p.ao); return ramp(v.clip(0, 1), ['#241a0c', '#6d5428', '#a98a48', '#e2c98a', '#fbf0c8'], [.03, .28, .54, .84, 1.]), .35 + .3 * step(.0045, .006, p.d), v * 0, .85


def serpent(p, s):
    """A single big scale: deep at the root, greener and lighter to the tip, fine ribs fanning from the root, a pale horn rim, wet sheen."""
    t = p.t; fan = np.arctan2(p.u, p.v + .045); rib = np.sin(fan * 46 + .8 * noise(P3(p.u / .03, p.v / .06, p.k), 5)); band = noise(P3(p.u / .09, p.v / .022, p.k * 2.), 6)
    v = .28 + .30 * step(.15, 1.0, t) + .10 * p.N[:, 2] + .035 * rib * step(.1, .5, t) + .05 * band + .05 * gauss(p.u, .012) + .05 * (rng_row(np.full(len(t), p.k * 17 + 3)) - .5); v += -.16 * gauss(p.d - .0060, .0016) - .07 * gauss(p.d - .008, .006)
    v -= .30 * (1 - p.ao) + .18 * (1 - p.al); L = ramp(v.clip(0, 1), ['#0b1a22', '#17363f', '#2f5a5a', '#5f9486', '#b4d6bd'], [.03, .26, .52, .82, 1.]); L[:, 1] -= .012 * step(.4, 1, t); L[:, 2] += .012 * step(.4, 1, t)      # greener at the tip
    rim = step(.0050, .0036, p.d); e = .62 + .20 * p.N[:, 2] + .22 * gauss(p.d, .0012) + .05 * noise(P3(p.along * .5, p.along * 0, p.k), 3) - .35 * (1 - p.ao); L = mix(L, ramp(e.clip(0, 1), ['#2b3227', '#66694c', '#a3a37a', '#d9d7b0', '#f5f2d8'], [.03, .27, .54, .84, 1.]), rim); r = .30 + .05 * rib + .10 * band - .04 * t + .22 * rim + .2 * (1 - p.al); return L, r, .00025 * rib * step(.1, .5, t) + .0006 * rim, 0.


def wool(p, s, stops=('#252032', '#474058', '#6e6680', '#9b93ae', '#c9c3d6'), trim=.012, base=.50):
    """Heavy woven cloth: folds from the form itself, a twill you only see up close, a stitched pale border, hem a little faded."""
    fold = np.sin(p.b * 7 + 1.2 * noise(P3(p.u / .10, p.v / .30, p.k), 4)); drag = p.brush(.014, .20, 5); tw = np.sin((p.u + p.v) / .0021 * np.pi) * np.sin(p.u / .0021 * np.pi)
    v = base + .10 * p.N[:, 2] + .07 * np.abs(p.N[:, 1]) + .065 * drag * step(.05, .5, p.t) + .025 * tw + .10 * step(.72, 1.02, p.t) - .05 * step(.25, .0, p.t) + .03 * noise(P3(p.u / .012, p.v / .012, p.k), 8); v -= .42 * (1 - p.ao) ** 1.1 + .34 * (1 - p.al); L = cool(ramp(v.clip(0, 1), stops, [.04, .29, .54, .84, 1.]), v, .010); r = np.full(len(v), .92, F); h = .00010 * tw
    if trim:
        k = step(trim + .0008, trim - .0008, p.d); e = .60 + .13 * p.N[:, 2] + .03 * tw + .05 * drag + .12 * gauss(p.d, .0016) - .13 * gauss(p.d - trim + .0010, .0014) - .38 * (1 - p.ao) - .28 * (1 - p.al); a = p.along * .01 / .0075; a = a - np.floor(a); e -= .13 * gauss(p.d - trim + .0036, .0009) * step(.15, .25, a) * step(.85, .75, a)
        L = mix(L, linen_ramp(e), k); L[:, 0] -= .07 * gauss(p.d - trim - .0016, .0018) * (1 - k); h += .0007 * k
    return L, r, h, 0.
linen_ramp = lambda e: ramp(e.clip(0, 1), ['#43352e', '#85705f', '#bca78f', '#e2d3bb', '#f7eedd'], [.04, .29, .56, .86, 1.])
def linen(p, s): return wool(p, s, ('#43352e', '#85705f', '#bca78f', '#e2d3bb', '#f7eedd'), 0, .54)
def mark(p, L, r, h, lines, col='#d9cbb4'):
    """Hand-placed stitched lines: (across, from, to, width), in centimetres of the plate's own space."""
    for x, a, b, w in lines:
        q = np.clip((p.v * 100 - a) / (b - a), 0, 1); hw = w / 200 * np.sin(np.pi * np.clip(q * .94 + .03, 0, 1)) ** .5; dd = np.abs(p.u - x / 100); on = step(1.15, .8, dd / np.maximum(hw, 1e-5)) * (p.v * 100 > a) * (p.v * 100 < b); L = mix(L, linen_ramp(.62 + .16 * (p.u - x / 100) / np.maximum(hw, 1e-5) * -.5), on); L[:, 0] -= .05 * gauss(dd - hw - .0010, .0010) * (p.v * 100 > a) * (p.v * 100 < b) * (1 - on)
    return L, r, h


NAVY = ('#0b1019', '#1d2738', '#33425c', '#64769a', '#9fb0ca'); DARKHIDE = ('#120d0b', '#2b211c', '#46382f', '#76634f', '#a8947a')
def art(name, p, s):
    """The deliberate part: which recipe each named plate gets, and what is placed on it by hand."""
    n = p.f['name']
    if name == 'steel':
        if n == 'belt': return leather(p, s, NAVY)
        L, r, h, m = steel(p, s)
        if n == 'breast':      # the blue chevron that runs with the waist line
            y = p.v - (.128 + .030 * (1 - np.abs(p.b))); on = step(.0125, .0117, np.abs(y)) * step(.0060, .0072, p.d); e = .50 + .10 * p.N[:, 2] + .05 * p.brush(.03, .06, 9) - .3 * (1 - p.ao); L = mix(L, ramp(e.clip(0, 1), NAVY, [.04, .29, .54, .84, 1.]), on); L[:, 0] += .12 * gauss(np.abs(y) - .0136, .0010) - .08 * gauss(np.abs(y) - .0118, .0008); r = r + on * .22; m = m * (1 - on)
        return L, r, h, m
    if name == 'mail': return mail(p, s)
    if name == 'leather':
        if n == 'glove': return leather(p, s, DARKHIDE, False, .75)
        return buckle(p, s) if 'buckle' in n else leather(p, s, ('#160b07', '#3a2115', '#5e3a25', '#8f6243', '#bb8f69') if 'strap' in n else ('#1c0f09', '#4a2c1b', '#7a4e32', '#ad7c55', '#d6ad84'))
    if name == 'serpent': return serpent(p, s) if 'scale' in n else leather(p, s, DARKHIDE if n == 'under' else ('#1c0f09', '#4a2c1b', '#7a4e32', '#ad7c55', '#d6ad84'), n != 'under', .8 if n == 'under' else .55)
    if n == 'under': return linen(p, s)
    if n == 'tabard': L, r, h, m = wool(p, s, ('#1c1728', '#383148', '#565068', '#837b98', '#b5aec4'), .006); return (*mark(p, L, r, h, [(0, 4, 22, .32), (-1.3, 7, 18, .28), (1.3, 7, 18, .28)]), m)
    return wool(p, s, *((('#1c1728', '#383148', '#565068', '#837b98', '#b5aec4'), 0) if n == 'sash' else ()))


if __name__ == '__main__':
    W = sys.argv[1]
    for name in (sys.argv[2].split(',') if len(sys.argv) > 2 else ('steel', 'mail', 'leather', 'serpent', 'cloth')):
        t0 = time.time(); s = Sample(W, name)
        for k in range(len(s.info)):
            p = Plate(s, k)
            if not len(p.i): continue
            L, r, h, m = art(name, p, s); s.L[p.i], s.R[p.i], s.H[p.i], s.M[p.i] = L, r, h, m
        H = s.img(s.H); g = []      # slope of the painted height along the map's own axes
        for ax in (1, 0): d = np.roll(s.P2, -1, ax) - np.roll(s.P2, 1, ax); ln = np.sqrt((d * d).sum(2)); ok = (np.roll(s.C2, -1, ax) == s.C2) & (np.roll(s.C2, 1, ax) == s.C2) & s.mask & (ln > 1e-7) & (ln < .006); g.append(np.where(ok, (np.roll(H, -1, ax) - np.roll(H, 1, ax)) / np.maximum(ln, 1e-7), 0).clip(-1, 1))
        nm = np.stack([-g[0], -g[1], np.ones(s.shape, F)], 2); nm /= np.linalg.norm(nm, axis=2, keepdims=True)
        rgb = s.img(unoklab(s.L)); den = json.loads(str(np.load(f'{W}/{name}.npz')['info']))['density']
        full = np.concatenate([rgb, s.img(np.stack([s.R.clip(.12, 1), s.M], 1))], 2); full, g = grow(full, s.mask, 6); full = pad(full, g); up = lambda a: a[::-1]
        for S in (1024, 512, 256):
            k = 2048 // S; q = shrink(full, k); lin = to_srgb(shrink(np.concatenate([to_lin(full[..., :3]), full[..., 3:]], 2), k)[..., :3]); I = lambda a: Image.fromarray((up(a).clip(0, 1) * 255 + .5).astype(np.uint8))
            I(lin).save(f'{W}/{name}_c{S}.png'); I(np.stack([q[..., 0] * 0 + 1, q[..., 3], q[..., 4]], 2)).save(f'{W}/{name}_r{S}.png'); z = shrink(nm, k); z /= np.linalg.norm(z, axis=2, keepdims=True); I(z * .5 + .5).save(f'{W}/{name}_n{S}.png')
            ro = q[..., 3]; a = np.where(q[..., 4] > .4, 1 - .5 * ro, .5 * ro); I(np.concatenate([lin, a[..., None]], 2)).save(f'{W}/{name}_p{S}.png')      # packed: metal above one half, everything else below; both meet at fully rough, so a blurred border never sparkles
        print(name, round(time.time() - t0, 1), 's', 'px/cm at 2048', round(den, 1), flush=True)
