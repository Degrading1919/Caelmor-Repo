# Low-poly helpers for the ranged and gathering concepts. The concept scripts keep their own numbers;
# only the shape builders are swapped (limbs, curved plates, nails), so the game mesh follows the sheet.
import math, sys
from mathutils import Vector, Matrix
from mathutils.geometry import delaunay_2d_cdt
import lowkit as L
TAU = math.tau


def limb(name, c, a, b, m, s=1, t0=0., t1=1., n=30, sides=14, sq=2., tw=0., rib=0., tone=None, off=0., sharp=50):
    """Bar along a curve in the XZ plane: rings only where the outline turns, few sides, twist kept as a turning ridge."""
    if L.skip(name): return
    g = lambda q: q if callable(q) else (lambda t: q); a, b = g(a), g(b); bow = L.CUR.name_.endswith('_bow')
    if bow: c0 = c; c = lambda t: (lambda p: Vector((p.x * min(1, max(0, (p.y - 7.5) / 9)), p.y)))(c0(t))
    big = max(max(a(t0 + (t1 - t0) * i / 8), b(t0 + (t1 - t0) * i / 8)) for i in range(9))
    S = L.T('limb_sides', {}).get(name) or (4 if sq >= 3.4 else 3 if big < .25 else 5 if rib else 6); ph = .5 if S == 4 else 0
    N = 72; rows = []; T_ = []; slim = lambda p: max(0, min(1, (abs(p.y) - 8) / 5)) if rib else 1
    for i in range(N + 1):
        t = t0 + (t1 - t0) * i / N; p = c(t); d = (c(min(1, t + .01)) - c(max(0, t - .01))).normalized(); q = Vector((d.y, -d.x)); hold = max(0, min(1, (11 - p.y) / 3)) if bow else 0
        ua, ub = a(t), b(t); ua += (min(ua, 1.36) - ua) * hold; ub += (min(ub, 1.36) - ub) * hold; r = []
        for j in range(S):
            w = (j + ph) / S * TAU - (t * tw if rib else 0); C, Q = math.cos(w), math.sin(w); e = 2 / (sq if S == 4 else 2)
            u = ua * math.copysign(abs(C) ** e, C); v = ub * math.copysign(abs(Q) ** e, Q); k = (1.05 if S > 4 else 1) + (rib * 1.3 * slim(p) if rib and j == 0 else 0); x = p + q * (u * k + off); r.append(Vector((x.x / 100, v * k / 100, s * x.y / 100)))
        rows.append((p + q * (ua + off), p - q * (ua - off), Vector((p.x, p.y, ub)), r)); T_.append([tone(t, (j + ph) / S * TAU) if tone else 0 for j in range(S)])
    tol = L.T('limb_tol', .16)
    ix = L.keep([(Vector((x.x, x.y, 0)), Vector((y.x, y.y, 0)), z) for x, y, z, _ in rows], tol)
    if rib:                                         # the ridge needs a ring about every 70 degrees of turn
        step = N * .85 / (abs(tw) * (t1 - t0)); ix = sorted(set(ix) | {round(k * step) for k in range(int(N / step) + 1)}); ix = [i for q, i in enumerate(ix) if q in (0, len(ix) - 1) or (i - ix[q - 1] > step * .4 and N - i > step * .3)]
    R = [rows[i][3] for i in ix]; vt = [x for i in ix for x in T_[i]]
    for e in (0, -1):                               # a limb that ends thinner than a finger ends in a point
        if max((p - q).length for p in R[e] for q in R[e]) < .0045 and name != 'line':
            R[e] = [sum(R[e], Vector()) / S]; vt = vt[S - 1:] if e == 0 else vt[:len(vt) - S + 1]
    if s < 0: R = [r[::-1] for r in R]; vt = None
    L.CUR.loft(R, vtone=vt, smooth=80 if rib else sharp if S < 5 else max(sharp, 58) if sharp > 30 else sharp, **L.kw(m, name)); return L.CUR.parts[-1]


def dedupe(P): return [p for i, p in enumerate(P) if (p - P[i - 1]).length > 1e-4]
def pan(name, outline, m, f, th=.012, y0=0., step=.03, bev=.004, sharp=34, tone=None):
    """Curved plate: front with a turned edge, rim, and a back only on the piece that carries the shield."""
    if L.skip(name): return
    P = L.path(outline) if isinstance(outline, str) else [Vector(p) for p in outline]; w = max((p - q).length for p in P for q in P)
    P = dedupe(L.close_rdp(P, min(L.T('pan_tol', .0055), w * .03)))
    if L.SRC.area(P) < 0: P = P[::-1]
    pan_ = dict(name=name, P=P, m=m, f=f, th=th, y0=y0, bev=bev if bev >= .004 and w > .14 else 0, sharp=sharp, holes=[], tone=tone, w=w); L.CUR.pans.append(pan_); p = L.CUR.add([Vector((0, 0, 0))], [], closed=False, ao=.2, **L.kw(m, name)); pan_['part'] = p; return pan_
def pcut(o, outline, *a, **k):
    if isinstance(o, dict) and 'holes' in o: o['holes'].append([Vector(p) for p in (L.path(outline) if isinstance(outline, str) else outline)]); return o
    return L.cut(o, outline, *a, **k)
def inside(p, Q): return sum((a.y > p.y) != (c.y > p.y) and p.x < (c.x - a.x) * (p.y - a.y) / (c.y - a.y) + a.x for a, c in zip(Q, Q[1:] + Q[:1])) % 2 == 1
def tri(loops, extra):
    P = [p for q in loops for p in q] + extra; F = []; k = 0
    for q in loops: F.append(list(range(k, k + len(q)))); k += len(q)
    E = [(q[i], q[(i + 1) % len(q)]) for q in F for i in range(len(q))]; V, _, T, _, _, _ = delaunay_2d_cdt(P, E, [], 0, 1e-6); out = []
    if len(V) != len(P): raise ValueError('outline crosses itself')
    for t in T:
        c = sum((V[i] for i in t), Vector((0, 0))) / 3
        if inside(c, loops[0]) and not any(inside(c, h) for h in loops[1:]): out.append(t if L.SRC.area([V[i] for i in t]) > 0 else t[::-1])
    return P, out
def flat(p, P): return max(abs(p['f'](a.x + (b.x - a.x) * k, a.y + (b.y - a.y) * k) - (p['f'](a.x, a.y) * (1 - k) + p['f'](b.x, b.y) * k)) for a in P for b in P for k in (.33, .5, .67))
def flush():
    """Mesh the recorded curved plates."""
    base = max(L.CUR.pans, key=lambda p: p['w'])['w'] if L.CUR.pans else 0; first = {}
    for p in L.CUR.pans:
        P, f, H = p['P'], p['f'], p['holes']; g = min(L.T('pan_step', .13), p['w'] * .30); curved = flat(p, P); ex = []; edge = [P]
        if p['bev']:
            for b in (max(p['bev'], .006), .0045, .003):       # sharp tips need a narrower turned edge
                I = [Vector(q) for q in L.SRC.inset(P, b)]
                try: tri([I] + H, [])
                except ValueError: continue
                if len(I) == len(P): edge.append(I); break
        top = edge[-1]
        if curved > .003:
            x0, x1 = min(q.x for q in top), max(q.x for q in top); z0, z1 = min(q.y for q in top), max(q.y for q in top); nx, nz = max(1, round((x1 - x0) / g)), max(1, round((z1 - z0) / g))
            for i in range(nx + 1):
                for j in range(nz + 1):
                    q = Vector((x0 + (x1 - x0) * (i + (.25 if j % 2 else -.25)) / nx, z0 + (z1 - z0) * j / nz))
                    if inside(q, top) and min((q - a).length for a in top + [h for k in H for h in k]) > g * .38 and not any(inside(q, h) for h in H): ex.append(q)
            if max(a.x for a in P) * min(a.x for a in P) < 0 and p['name'] in L.T('ridge', ('body', 'field')) and L.CUR.name_.startswith('steel'): ex = [Vector((0, q)) for q in (.30, .10, -.10, -.28)]
        V, T = tri([top] + H, ex); y = lambda q, d=0.: Vector((q.x, -p['y0'] - f(q.x, q.y) + d, q.y)); v = [y(q) for q in V]; F = [list(t) for t in T]; n = len(top); lit = [.07 if p['name'] in ('corner', 'boss') else 0] * len(F); rings = [(list(range(n)))]
        if len(edge) > 1: k = len(v); v += [y(q, p['bev'] * .8) for q in P]; F += [[k + i, k + (i + 1) % n, (i + 1) % n, i] for i in range(n)]; lit += [.12] * n; rings = [list(range(k, k + n))]
        out = rings[0]; full = p['w'] > base * .97 or p['name'] in ('block', 'column', 'core', 'backing', 'terrace', 'sag') and (p['w'] > base * .5 or p['name'] == 'sag') and p['name'] != 'terrace'; k = len(v)
        thin = p['th'] <= .0035
        if full:                                    # closed back
            v += [y(q, p['th']) for q in P] + [y(q, p['th']) for h in H for q in h] + [y(q, p['th']) for q in ex]; o2 = {**{i: k + i for i in range(len(V))}}; F += [[o2[i] for i in t][::-1] for t in T]; lit += [-.04] * len(T)
        elif not thin: v += [y(q, max(p['th'], .004)) for q in P]
        if full or not thin:
            F += [[k + i, k + (i + 1) % n, out[(i + 1) % n], out[i]] for i in range(n)]; lit += [-.05] * n
            j0 = n
            for h in H:
                m_ = len(h); s = 1 if L.SRC.area(h) > 0 else -1
                for i in range(m_):
                    a, b = j0 + i, j0 + (i + 1) % m_; F.append(([a, b, k + b, k + a] if s > 0 else [b, a, k + a, k + b]) if full else [a, b]) if full else None
                    lit += [-.1] if full else []
                j0 += m_
        q = p['part']; q['v'] = v if not p.get('M') else [p['M'] @ a for a in v]; q['f'] = F; q['tone'] = lit; q['vt'] = [0.] * len(v); q['smooth'] = p['sharp'] if p['sharp'] < 34 else 40; q['closed'] = bool(full)
        if thin: q['v'] = [Vector((a.x, a.y - .0006, a.z)) for a in q['v']]
    L.CUR.pans = []


def nail(x, z, f, y0, m, r=1.1): L.dome((x / 100, -f(x / 100, z / 100) - y0, z / 100), (0, -1, 0), r * 1.1 / 100, r * .7 / 100, m)
def finish(bm, name, m, sharp=32, tone=None):
    bm.verts.index_update(); v = [x.co.copy() for x in bm.verts]; F = [[x.index for x in f.verts] for f in bm.faces]
    n = sum(((v[f[1]] - v[f[0]]).cross(v[f[2]] - v[f[0]]) for f in F), Vector()); F = [f[::-1] for f in F] if n.y > 0 else F; bm.free()
    L.CUR.add(v, F, closed=False, smooth=sharp, **L.kw(m, name)); return L.CUR.parts[-1]
def cord(A, B, m, r=.32, sag=0., **k):
    """Laces that run across the top or bottom of a stock face up or down instead of sideways."""
    a, b = Vector(A), Vector(B)
    if L.CUR.name_.endswith('_crossbow') and abs(a.y - b.y) > 3:
        s = 1 if a.z > 6 else -1; M = Matrix(((0, 1, 0), (1, 0, 0), (0, 0, 1))); n = len(L.CUR.parts); L.cord((a.x, s * 2.3, a.y), (b.x, s * 2.3, b.y), m, r)
        for v in L.CUR.parts[-1]['v']: y = v.y * 100; v.y, v.z = v.z, (a.z + (y * s - 2.3) * s) / 100
        L.CUR.parts[-1]['f'] = [q[::-1] for q in L.CUR.parts[-1]['f']]; return
    if L.CUR.name_.endswith('copper_crossbow'): a.y *= .84; b.y *= .84
    return L.cord(tuple(a), tuple(b), m, r, sag, **k)
def loft(name, R, m, *a, **k):
    if name == 'mesh': R = [[r[0], r[2], r[3]] for r in (R[0], R[4], R[7], R[9])]; L.CUR.loft(R, cap=(False, False), smooth=70, **L.kw(m, name)); return
    return L.loft(name, R, m, *a, **k)
class Bpy:                                         # the few scene calls a concept makes, applied to the recorded parts
    class data:
        class objects:
            @staticmethod
            def remove(p): L.CUR.parts = [q for q in L.CUR.parts if q is not p.o]
def patch(mod):
    """Swap the shape builders inside a loaded concept module."""
    for k, q in dict(limb=limb, pan=pan, nail=nail, finish=finish, cut=pcut, grain=lambda *a, **k: None, cord=cord, loft=loft, bpy=Bpy).items(): setattr(mod, k, q)
    if hasattr(mod, 'Shield'): mod.Shield.back = lambda s: None
    return mod
def begin(name): L.start(name).pans = []


# ---- fitting to the hand, from the character thread's tests ----
def fit_bow(it):
    """String at x .15 so it clears the wrist: the limbs bend back a little more toward the tips."""
    S = [v for p in it.parts if p['node'] == 'string' for v in p['v']]; x = sum(v.x for v in S) / len(S); top = max(abs(v.z) for v in S); d = .15 - x
    for p in it.parts:
        for v in p['v']: v.x += d * (1 if p['node'] == 'string' else min(1.1, abs(v.z) / top) ** 2)
    it.empties.update(string_top=(.15, 0, top), string_bot=(.15, 0, -top), nock=(.15, 0, 0))
def fit_staff(it): it.empties['tip'] = (0, 0, max(v.z for p in it.parts for v in p['v']))
def fit_crossbow(it, lim=.10):
    """Stock ends within 10 cm behind the grip so it clears the chest and shoulder."""
    g = next(p for p in it.parts if p['name'] == 'hand_grip'); it.parts.remove(g)      # wood shows only above and below the wrap
    for P, r in (([(.005, -.084), (.004, -.078), (.003, -.062)], [(.0150, .0150), (.0182, .0182), (.0170, .0170)]), ([(0, .026), (-.002, .050)], [(.0165, .0165), (.0178, .0178)])): it.tube(P, r, role='wood', n=6, smooth=50, name='hand_grip', cap=(True, False)); it.parts[-1]['mat'] = g['mat']
    x = max(v.x for p in it.parts for v in p['v']); k = min(1, (lim - .045) / (x - .045))
    for p in it.parts:
        for v in p['v']:
            if v.x > .045: v.x = .045 + (v.x - .045) * k
    if it.family == 'deepwrought': it.move((-.030, 0, 0), ['string'])      # meets the tips of the angular limbs
    S = [v for p in it.parts if p['node'] == 'string' for v in p['v']]; e = max(abs(v.y) for v in S); sx = sum(v.x for v in S) / len(S); z = sum(v.z for v in S) / len(S)
    it.empties.update(grip_L=(-.27, 0, .055), string_top=(sx, -e, z), string_bot=(sx, e, z), nock=(sx, 0, z), tip=(min(v.x for p in it.parts for v in p['v']), 0, z))
def fit_shield(it):
    it.shield_back(); h = L.SRC.METALS[it.family][5]; r = L.SRC.RAMPS[{'charwire': 'umberleather'}.get(h, h)]
    for p in it.parts:
        if p['name'] in ('handle', 'strap'): p['mat'] = it.zone('wrap', r)
def fit_tool(it):
    if it.id == 'net_tool':      # the bag hangs on the other side of the hoop, so it hangs down in the scoop
        for p in it.parts:
            if p['name'] not in ('grip_wrap', 'handle'): p['v'] = [Vector((-v.x, -v.y, v.z)) for v in p['v']]
    for p in it.parts:
        if p['name'] == 'grip_wrap' and it.id in ('net_tool', 'prybar_tool') and max(v.z for v in p['v']) < .2:
            for v in p['v']: v.x *= 1.13; v.y *= 1.13
    it.empties['tip'] = (0, 0, max(v.z for p in it.parts for v in p['v']))
