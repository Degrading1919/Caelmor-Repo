# Hair and beards as a few sculpted masses: a grooved cap that follows the skull, and tapered locks laid over it.
# Directions are given from the middle of the skull in degrees: azimuth 0 is the face, 90 the left ear, 180 the back; elevation 0 is eye height.
import math, bisect
from mathutils import Vector
from wear import Worn
D = math.radians
COL = dict(brown=('#1e120b', '#40281a', '#5e3b27', '#8e6142'), dark=('#100c0c', '#2a211f', '#443632', '#7d675d'), blond=('#5c4220', '#96713a', '#c39a58', '#ecd29a'), red=('#34130a', '#652a18', '#8b3f24', '#c06c42'), grey=('#3d3b3a', '#6f6c69', '#9b9792', '#d3cfc8'))
TIE = ('#1d130c', '#3a2618', '#553a26', '#86603f')


def lane(pts):
    """Smooth function through (x, y) pairs, used for hairlines and volumes round the head (mirrored left to right)."""
    X = [p[0] for p in pts]; Y = [p[1] for p in pts]
    def f(x):
        x = abs((x + 180) % 360 - 180); i = max(1, min(len(X) - 1, bisect.bisect_left(X, x))); t = max(0, min(1, (x - X[i - 1]) / (X[i] - X[i - 1]))); t = t * t * (3 - 2 * t); return Y[i - 1] + (Y[i] - Y[i - 1]) * t
    return f
LINE = dict(male=lane([(0, 36), (28, 37), (46, 30), (60, 18), (70, 2), (80, 4), (98, 12), (112, 6), (124, -14), (145, -34), (180, -38)]),
            female=lane([(0, 40), (24, 39), (46, 32), (62, 16), (72, 0), (80, 4), (92, 10), (108, 4), (122, -16), (145, -30), (180, -34)]))


AZ = [0, 22, 44, 58, 71, 84, 98, 113, 128, 146, 163, 180]; AZ += [360 - a for a in AZ[-2:0:-1]]      # columns sit where the hairline turns


class Hair(Worn):
    def __init__(s, body, id, name, budget=2000, col='brown', slot='hair'):
        super().__init__(body, id, name, 'head', 'iron', budget); s.family = 'hair'; hv = body.zone(('Head',), lambda v: v.z > body.socket.z - .02); y = [v.y for v in hv]; s.top = max(v.z for v in hv); s.C = Vector((0, (min(y) + max(y)) / 2 + .008, s.top - .095)); s.col = COL[col]; s.line = LINE[body.g]; s.slot = slot
    @staticmethod
    def dir(az, el): return Vector((math.sin(D(az)) * math.cos(D(el)), -math.cos(D(az)) * math.cos(D(el)), math.sin(D(el))))
    def at(s, d, off):
        """Point off the skin along a direction from the middle of the skull. Ears are skipped by looking just above them."""
        if isinstance(d, tuple): d = s.dir(*d)
        r = s.b.ray(s.C, d, .2) or .11; a = abs(math.degrees(math.atan2(d.x, -d.y)))
        if a < 72 and d.z < 0: h = s.b.ray(s.C + d * .19, -d, .19); r = .19 - h if h else r      # the face: look from outside, so the mouth is skipped
        return s.C + d * (min(r, .118 if a > 72 else .175) + off)
    def cap(s, vol=.010, line=None, pole=(180, 78), az=None, rows=4, groove=.005, tips=0., swirl=0., tone=0., name='cap', lift=None):
        """The main mass. vol: number or f(azimuth, 0 crown to 1 hairline). tips: degrees that every other column hangs lower, giving pointed locks."""
        line = line or s.line; V = vol if callable(vol) else (lambda a, t: vol); p = s.dir(*pole); R = []; T = []; az_ = az or AZ; cols = len(az_); s.pole, s.vol, s.hl = p, V, line
        S = [(i + 1) / rows * .965 for i in range(rows)] + [1.]
        for k, t in enumerate(S):
            r = []
            for i in range(cols):
                az = az_[i]; low = i % 2 == 0; e = s.dir(az, line(az) - (tips if low else -tips * .3) * (t > .7)); d = p.slerp(e, t) if p.angle(e) < 3.1 else e
                if swirl: d = (d + d.cross(p) * swirl * math.sin(math.pi * t)).normalized()
                v = V(az, t) + (0 if low else -groove) * min(1, t * 2.2); last = k == len(S) - 1; r.append(s.at(d, -.003 if last else max(.0025, v))); T.append((-.05 if low else -.20) * min(1, t * 2) - (.10 if last else 0))
            R.append(r)
        n = cols; v = [s.at(p, V(pole[0], 0))] + [x for r in R for x in r]; f = [[0, 1 + (i + 1) % n, 1 + i] for i in range(n)]
        for k in range(len(R) - 1): f += [[1 + k * n + i, 1 + k * n + (i + 1) % n, 1 + (k + 1) * n + (i + 1) % n, 1 + (k + 1) * n + i] for i in range(n)]
        q = s.put(v, f, 'metal', {'Head': 1}, lambda q: q - s.C, False, ramp=s.col, vtone=[.10] + T, smooth=75, name=name, tone=tone)
        def under(v, dm):
            w = v - s.C; return dm == 'Head' and math.degrees(math.asin(max(-1, min(1, w.z / w.length)))) > line(math.degrees(math.atan2(w.x, -w.y))) + 3
        s.clear(under, .0025, 10, (name,)); return q
    def on(s, a, e, off):
        """Point above the cap surface instead of the skin."""
        d = s.dir(a, e); t = s.pole.angle(d) / max(.01, s.pole.angle(s.dir(a, s.hl(a)))); return s.at(d, s.vol(a, min(1, t)) * (1 if t < 1 else .4) + off)
    def lock(s, pts, w=.026, h=.013, n=5, tip=.06, root=.55, both=False, tone=.04, role='metal', ramp=None, name='lock', free=False, peak=.42, roll=0., seat=.7):
        """One broad sculpted lock: a rounded, five-cornered strand through control points (azimuth, elevation, height above the cap) or free points.
        peak: where it is widest; roll tips it sideways in degrees; seat: how deep its underside reaches."""
        P = [Vector(p) if free or isinstance(p, Vector) else s.on(*p) for p in pts]; m = len(P); Q = []
        for i in range(n + 1):                                 # Catmull-Rom through the control points
            u = i / n * (m - 1); k = min(m - 2, int(u)); t = u - k; a, b, c, d = P[max(0, k - 1)], P[k], P[k + 1], P[min(m - 1, k + 2)]; Q.append(((b * 2) + (c - a) * t + (a * 2 - b * 5 + c * 4 - d) * t * t + (b * 3 - a - c * 3 + d) * t ** 3) / 2)
        v, vt = [], []; W = lambda t: w * (root + (1 - root) * math.sin(min(1, t / peak) * math.pi / 2) if t < peak else tip + (1 - tip) * math.cos((t - peak) / (1 - peak) * math.pi / 2) ** .8)
        for i, q in enumerate(Q):
            t = i / n; d = (Q[min(n, i + 1)] - Q[max(0, i - 1)]).normalized(); o = q - (s.C if q.z > s.C.z - .05 else Vector((0, s.C.y - .01, q.z))); o = (o - d * o.dot(d)).normalized(); e = d.cross(o); r = D(roll); o, e = o * math.cos(r) + e * math.sin(r), e * math.cos(r) - o * math.sin(r); k = W(t); hh = h * (k / w) ** .7
            v += [q - e * k - o * hh * .30, q - e * k * .50 + o * hh * .78, q + e * k * .50 + o * hh * .78, q + e * k - o * hh * .30, q - o * hh * seat]; g = .05 * (1 - t); vt += [-.20 + g, .03 + g, .03 + g, -.20 + g, -.3]
        c = 5; f = [[c * i + j, c * i + (j + 1) % c, c * i + c + (j + 1) % c, c * i + c + j] for i in range(n) for j in range(c)] + [list(range(c))[::-1], [c * n + j for j in range(c)]]
        return s.put(v, f, role, {'Head': 1}, None, both, ramp=ramp or s.col, vtone=vt, smooth=62, name=name, tone=tone)
    def ball(s, c, r, n=8, rows=4, squash=1., groove=.12, role='metal', ramp=None, name='bun', axis=(0, 0, 1)):
        c = Vector(c); z = Vector(axis).normalized(); x = z.orthogonal().normalized(); y = z.cross(x); v, vt = [c + z * r * squash], [.08]
        for i in range(1, rows):
            a = math.pi * i / rows
            for j in range(n): b = (j + i * .5) / n * math.tau; k = 1 - (groove if j % 2 else 0); v.append(c + z * r * squash * math.cos(a) + (x * math.cos(b) + y * math.sin(b)) * r * math.sin(a) * k); vt.append(-.12 if j % 2 else .04)
        v.append(c - z * r * squash); vt.append(-.1); f = [[0, 1 + j, 1 + (j + 1) % n] for j in range(n)] + [[1 + i * n + j, 1 + (i + 1) * n + j, 1 + (i + 1) * n + (j + 1) % n, 1 + i * n + (j + 1) % n] for i in range(rows - 2) for j in range(n)] + [[len(v) - 1, 1 + (rows - 2) * n + (j + 1) % n, 1 + (rows - 2) * n + j] for j in range(n)]
        return s.put(v, f, role, {'Head': 1}, lambda q: q - c, False, ramp=ramp or s.col, vtone=vt, smooth=70, name=name)
    def band(s, path, r, n=6, name='tie'): return _bind(s.tube(path, r, 'wood', n, ramp=TIE, name=name, smooth=60))
def _bind(p): p['bind'] = {'Head': 1}; return p
