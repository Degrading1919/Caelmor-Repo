# Worn equipment: measures a fitting body, authors garments and plates against it, and binds them to its bones.
# The same authoring code runs on the male and the female body, so one design is fitted twice instead of scaled.
# Blender axes: Z up, the body faces -Y, the character's left is +X, metres, A-pose. Left pieces are authored and mirrored.
import bpy, math, os, json
from mathutils import Vector, Matrix, geometry
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
import amk
TAU = 2 * math.pi
CUT = dict(neck=(1.521, 1.439), waist=(1.014, 1.061), sleeve=(1.251, 1.154), forearm=(1.061, 1.040), wrist=(.951, .983), thigh=(.695, .684), shin=(.276, .248), ankle=(.179, .178))
SOCKET = dict(male=(0, -.027, 1.612), female=(0, -.045, 1.568))


class Body:
    """Rest mesh, bones, weights and measuring helpers for one fitting body."""
    def __init__(s, g, path):
        s.g = g; s.k = 0 if g == 'male' else 1; s.cut = {k: v[s.k] for k, v in CUT.items()}; s.socket = Vector(SOCKET[g])
        with bpy.data.libraries.load(path, link=False) as (a, b): b.objects = ['body', 'Armature']
        s.ob, s.arm = b.objects; [bpy.context.scene.collection.objects.link(o) for o in b.objects]; s.ob.name, s.arm.name = g + '_body', g + '_armature'
        me = s.ob.data; s.V = [v.co.copy() for v in me.vertices]; s.N = [v.normal.copy() for v in me.vertices]; me.calc_loop_triangles(); s.T = [tuple(t.vertices) for t in me.loop_triangles]; s.tree = BVHTree.FromPolygons(s.V, s.T); nm = [x.name.replace('mixamorig:', '') for x in s.ob.vertex_groups]
        s.W = [{nm[x.group]: x.weight for x in v.groups if x.weight > 1e-4} for v in me.vertices]; s.dom = [max(w, key=w.get) if w else 'Hips' for w in s.W]
        s.J = {x.name.replace('mixamorig:', ''): s.arm.matrix_world @ x.head_local for x in s.arm.data.bones}; s.E = {x.name.replace('mixamorig:', ''): s.arm.matrix_world @ x.tail_local for x in s.arm.data.bones}
    def ray(s, o, d, far=.4):
        """Distance to the last skin surface that is still the same limb: the first exit from inside the body."""
        o, d = Vector(o), Vector(d).normalized(); h = s.tree.ray_cast(o, d, far); return h[3] if h[0] is not None else None
    def snap(s, p, off):
        c, n, i, _ = s.tree.find_nearest(Vector(p)); return c + n * off
    def weights(s, p, side=0):
        """Skin weights at the nearest point of the body, blended inside the triangle."""
        c, n, i, _ = s.tree.find_nearest(Vector(p)); t = s.T[i]; b = geometry.barycentric_transform(c, *[s.V[x] for x in t], Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))); w = {}
        for x, k in zip(t, b):
            for q, z in s.W[x].items(): w[q] = w.get(q, 0) + max(0, k) * z
        return w
    def zone(s, bones, f=lambda v: True): return [v for v, d in zip(s.V, s.dom) if d in bones and f(v)]
    def slab(s, z, h, bones):
        """Extents (half width, front y, back y) of the body slice z +- h, only skin that follows the given bones."""
        q = s.zone(bones, lambda v: abs(v.z - z) < h); return max(abs(v.x) for v in q), min(v.y for v in q), max(v.y for v in q)
    def frame(s, bone, t, ref=(-1, 0, -.3)):
        """Point on a limb and its (inward, front, along) directions."""
        a, b = s.J[bone], s.E[bone]; d = (b - a).normalized(); w = Vector(ref); w = (w - d * w.dot(d)).normalized(); f = d.cross(w); f = -f if f.y > 0 else f; return a.lerp(b, t), w, f, d
    def ring(s, c, w, f, n, off, start=.5, cap=.12, minx=None):
        """n skin points round a centre, from the inward side over the front; pushed out so the flat sides clear the skin."""
        out = []
        for i in range(n):
            a = (i + start) / n * TAU; d = w * math.cos(a) + f * math.sin(a); r = min(s.ray(c, d) or cap, cap) / math.cos(math.pi / n) ** .6 + off; p = c + d * r
            if minx is not None: p.x = max(minx, p.x)
            out.append(p)
        return out


TORSO = ('Hips', 'Spine', 'Spine1', 'Spine2')
def orient(v, f, out):
    """Give every connected sheet one consistent winding, then let the majority of faces decide which side is out."""
    E = {}
    for i, q in enumerate(f):
        for a, b in zip(q, q[1:] + q[:1]): E.setdefault((min(a, b), max(a, b)), []).append(i)
    f = [list(q) for q in f]; seen = set()
    for s0 in range(len(f)):
        if s0 in seen: continue
        seen.add(s0); st, isl = [s0], [s0]
        while st:
            i = st.pop(); q = f[i]
            for a, b in zip(q, q[1:] + q[:1]):
                for j in E[min(a, b), max(a, b)]:
                    if j in seen: continue
                    w = f[j]
                    if (a, b) in zip(w, w[1:] + w[:1]): f[j] = w[::-1]
                    seen.add(j); st.append(j); isl.append(j)
        t = 0
        for i in isl:
            q = f[i]; n = Vector()
            for k in range(len(q)): n += v[q[k]].cross(v[q[(k + 1) % len(q)]])
            t += n.dot(out(sum((v[k] for k in q), Vector()) / len(q)).normalized())
        if t < 0:
            for i in isl: f[i] = f[i][::-1]
    return f
def whole(v, f):
    """Mirror a left half and join it along the middle, so the surface shades as one piece."""
    v = [Vector(p) for p in v]; m = {}; w = list(v)
    for i, p in enumerate(v):
        if abs(p.x) < 1e-5: p.x = 0; m[i] = i
        else: m[i] = len(w); w.append(Vector((-p.x, p.y, p.z)))
    return w, [list(q) for q in f] + [[m[i] for i in q][::-1] for q in f]
def flip(n): return n.replace('Left', '#').replace('Right', 'Left').replace('#', 'Right')
def mix(a, b, t): return a + (b - a) * t


class Worn(amk.Item):
    """A worn item: parts carry a bind, either 'skin' (weights copied from the body) or fixed bone weights (rigid)."""
    def __init__(s, body, id, name, slot, family, budget, **r):
        super().__init__(id, name, slot, family, budget=budget, **r); s.b = body
    def put(s, v, f, role, bind='skin', out=None, both=True, **k):
        """Add a sheet or a solid; out(p) gives the outward direction used to orient open sheets; both mirrors it to the right."""
        v = [Vector(p) for p in v]; f = [list(dict.fromkeys(q)) for q in f]; f = [q for q in f if len(q) > 2]
        if out:
            f = orient(v, f, out)
        k.setdefault('closed', not out); p = s.add(v, f, role, **k); p['bind'] = bind
        if both:
            kk = dict(k); m = s.add([(-q.x, q.y, q.z) for q in v], [q[::-1] for q in f], role, **kk); m['bind'] = bind if bind == 'skin' else {flip(n): w for n, w in bind.items()}; m['mat'] = p['mat']
        return p
    def grid(s, R, role, c, bind='skin', loop=False, lip=0., both=True, tone=0., lip_tone=.26, sides='tblr', **k):
        """Rows of points as an outward facing sheet round the centre c (point or function); lip folds the border inward so plates look thick."""
        n = len(R[0]); v = [Vector(p) for r in R for p in r]; I = lambda i, j: i * n + j % n; m = n if loop else n - 1; f = [[I(i, j), I(i, j + 1), I(i + 1, j + 1), I(i + 1, j)] for i in range(len(R) - 1) for j in range(m)]; cc = c if callable(c) else (lambda p, q=Vector(c): p - q); tn = [tone] * len(f) if not isinstance(tone, list) else list(tone)
        if lip:
            H = len(R) - 1; B = []
            if 't' in sides: B.append([I(0, j) for j in range(n)] + ([I(0, 0)] if loop else []))
            if 'b' in sides: B.append([I(H, j) for j in range(n)] + ([I(H, 0)] if loop else []))
            if not loop: B += [[I(i, 0) for i in range(H + 1)]] * ('l' in sides) + [[I(i, n - 1) for i in range(H + 1)]] * ('r' in sides)
            new = {}
            def inn(a):
                if a not in new: d = cc(v[a]); new[a] = len(v); v.append(v[a] - d.normalized() * lip)
                return new[a]
            mid = sum(v, Vector()) / len(v); L = []
            for e in B:
                for a, b in zip(e, e[1:]): L.append([a, b, inn(b), inn(a)])
            nf = len(f); f += L; tn += [lip_tone] * len(L)
            def out(q, F=None): return cc(q)
            g = []
            for x, q in enumerate(f):                       # borders face away from the middle of the sheet
                ce = sum((v[i] for i in q), Vector()) / len(q); nn = Vector()
                for i in range(len(q)): nn += v[q[i]].cross(v[q[(i + 1) % len(q)]])
                g.append(q if nn.dot(cc(ce) if x < nf else ce - mid) >= 0 else q[::-1])
            return s.put(v, g, role, bind, None, both, tone=tn, closed=False, **k)
        return s.put(v, f, role, bind, cc, both, tone=tn, **k)
    def block(s, c, h, axes=None, role='metal', cut=.25, bind='skin', both=True, **k):
        """A chamfered box: centre, half sizes, axes (right, out, up). The chamfered front catches the light; the hidden back is left out."""
        x, o, u = [Vector(a).normalized() for a in (axes or ((1, 0, 0), (0, -1, 0), (0, 0, 1)))]; c = Vector(c); e = min(h[0], h[2]) * cut; P = lambda a, b, d: c + x * a + o * b + u * d; hx, hy, hz = h
        v = [P(-hx, -hy, -hz), P(hx, -hy, -hz), P(hx, -hy, hz), P(-hx, -hy, hz), P(-hx, hy - e, -hz), P(hx, hy - e, -hz), P(hx, hy - e, hz), P(-hx, hy - e, hz), P(-hx + e, hy, -hz + e), P(hx - e, hy, -hz + e), P(hx - e, hy, hz - e), P(-hx + e, hy, hz - e)]
        f = [[8, 9, 10, 11]]; t = [0]
        for a, b in ((0, 4), (4, 8)):
            for i in range(4): f.append([a + i, a + (i + 1) % 4, b + (i + 1) % 4, b + i]); t.append(.0 if a == 0 else .24)
        ctr = c - o * hy; k.setdefault('smooth', 24); return s.put(v, f, role, bind, lambda p: (p - ctr), both, tone=t, **k)
    def stud(s, p, o, r=.007, h=.005, n=5, role='metal', bind='skin', both=True, tone=.26, **k):
        """Dome rivet standing on p, facing o."""
        o = Vector(o).normalized(); a = o.orthogonal().normalized(); b = o.cross(a); p = Vector(p); v = [p - o * .001 + a * r * math.cos(i / n * TAU) + b * r * math.sin(i / n * TAU) for i in range(n)] + [p + o * h]
        return s.put(v, [[i, (i + 1) % n, n] for i in range(n)], role, bind, lambda q: q - (p - o * .02), both, tone=tone, smooth=70, name='rivet', **k)
    def clear(s, skin, margin=.003, rounds=12, only=None):
        """Push sheets outward wherever skin (or an inner layer) would show through. Rigid plates move face by face as well."""
        src = [(v, n) for v, n, d in zip(s.b.V, s.b.N, s.b.dom) if skin(v, d)]; moved = 0
        for p in s.parts:
            if only and p['name'] not in only: continue
            for _ in range(rounds):
                tr = [(q[0], q[i], q[i + 1]) for q in p['f'] for i in range(1, len(q) - 1)]; t = BVHTree.FromPolygons(p['v'], tr); push = {}
                lo = [min(v[i] for v in p['v']) - .03 for i in range(3)]; hi = [max(v[i] for v in p['v']) + .03 for i in range(3)]
                for q, qn in src:
                    if any(q[i] < lo[i] or q[i] > hi[i] for i in range(3)): continue
                    c, n, i, d = t.find_nearest(q, .035)
                    if c is None: continue
                    d = q - c; h = d.dot(n)
                    if h > -margin and (d - n * h).length < .004 and qn.dot(n) > .35:
                        for x in tr[i]:
                            if x not in push or push[x].length < h + margin: push[x] = n * (h + margin)
                if not push: break
                for x, d in push.items():
                    mid = abs(p['v'][x].x) < 1e-5; p['v'][x] = p['v'][x] + d * .7; moved += 1
                    if mid: p['v'][x].x = 0
        return moved
    def build(s, coll):
        obs = super().build(coll); pts = [(v, p) for p in s.parts for v in p['v']]; kd = KDTree(len(pts)); [kd.insert(v, i) for i, (v, _) in enumerate(pts)]; kd.balance()
        for o in obs:
            G = {}
            for v in o.data.vertices:
                b = pts[kd.find(v.co)[1]][1]['bind']; w = s.b.weights(v.co) if b == 'skin' else dict(b); w = dict(sorted(w.items(), key=lambda q: -q[1])[:4]); t = sum(w.values()) or 1
                for n, x in w.items():
                    if x / t > .01: G.setdefault(n, o.vertex_groups.new(name='mixamorig:' + n) if n not in G else G[n]).add([v.index], x / t, 'REPLACE')
            if any(p['name'] == 'jaw' for p in s.parts):         # facial hair: what follows the jaw, as a group in the source file and as _JAW in the GLB
                j = [v.index for v in o.data.vertices if pts[kd.find(v.co)[1]][1]['name'] == 'jaw']; o.vertex_groups.new(name='jaw').add(j, 1, 'REPLACE'); at = o.data.attributes.new('_JAW', 'FLOAT', 'POINT'); [setattr(at.data[i], 'value', 1.) for i in j]
            if s.cat != 'head': m = o.modifiers.new('Armature', 'ARMATURE'); m.object = s.b.arm; o.parent = s.b.arm
        return obs
    def export(s, path):
        """Skinned GLB on the shared skeleton; helmets are plain meshes with the head socket as origin."""
        o = s.obs[0]; me = o.data; t = me.copy(); t.materials.clear(); t.materials.append(amk.one_mat())
        for p in t.polygons: p.material_index = 0
        o.data = t; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); d = s.b.arm.data; keep = d.pose_position; d.pose_position = 'REST'
        if s.cat == 'head': t.transform(Matrix.Translation(-s.b.socket))
        else: s.b.arm.select_set(True)
        bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_yup=True, export_animations=False, export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_attributes=True, export_extras=True, export_texcoords=False, export_skins=s.cat != 'head', export_def_bones=False)
        d.pose_position = keep; o.data = me; bpy.data.meshes.remove(t)


# ---- shared soft layers: one shirt and one pair of trousers per body, reused by every family ----
def shirt(it, off=.008, role='wrap', sleeve='wrist', hem=.055, collar=.018, name='shirt', loose=0., **k):
    """Shirt with a set-in sleeve in one surface: 18 columns round the body, 10 round the arm."""
    b = it.b; J = b.J; sh = J['LeftArm']; d = (b.E['LeftArm'] - sh).normalized(); n0 = (Vector((1, 0, 0)) * .8 + d * .35).normalized(); w = Vector((-1, 0, -.3)); w = (w - n0 * w.dot(n0)).normalized(); f = n0.cross(w); f = -f if f.y > 0 else f
    H = b.ring(sh + Vector((-.010, 0, 0)), w, f, 10, off, .5, .085); H = [p if (q := b.snap(p, off)) is None or (p - q).length < .004 else q for p in H]      # armhole: 0,1.. go from the armpit over the front
    A3, A4, A5, A6, B6, C6, C5, C4, C3, B3 = H[1], H[0], H[9], H[8], H[7], H[6], H[5], H[4], H[3], H[2]
    def level(z, js=range(10), extra=0.):
        q = b.ray((0, 0, z), (0, -1, 0)), b.ray((0, 0, z), (0, 1, 0)); yc = (q[1] - q[0]) / 2; out = {}
        for j in js:
            a = -math.pi / 2 + math.pi * j / 9; dr = Vector((math.cos(a), math.sin(a) * .8, 0)).normalized(); r = b.ray((0, yc, z), dr) + off + extra + .002; p = Vector((0, yc, z)) + dr * r
            if j in (0, 9): p.x = 0
            out[j] = p
        return out
    za = (A3.z + A6.z) / 2; zw = b.cut['waist']; Z = [zw - hem, zw + .005, mix(zw, za, .36), mix(zw, za, .70)]; rows = [level(z, extra=loose * (1 - i / 4) + (.011 + .010 * b.k, .008, 0, 0)[i]) for i, z in enumerate(Z)]
    A = level(za, (0, 1, 2, 7, 8, 9)); A.update({3: A3, 4: A4, 5: A5, 6: A6}); lerp = lambda p, q, t: b.snap(Vector(p).lerp(Vector(q), t), off)
    nz = b.cut['neck']; nk = lambda z, o: (lambda c: [Vector((0 if j in (0, 9) else (c + dr * (min(b.ray(c, dr) or .07, .068) + o)).x, (c + dr * (min(b.ray(c, dr) or .07, .068) + o)).y, z)) for j in range(10) for a in [-math.pi / 2 + math.pi * j / 9] for dr in [Vector((math.cos(a), math.sin(a), 0))]])(Vector((0, b.J['Neck'].lerp(b.E['Neck'], max(0, min(1, (z - b.J['Neck'].z) / (b.E['Neck'].z - b.J['Neck'].z)))).y, z)))
    N1 = nk(nz + collar, .007); N0 = nk(nz - .028, .010)
    front = lambda z: Vector((0, -b.ray((0, 0, z), (0, -1, 0)) - off, z)); back = lambda z: Vector((0, b.ray((0, 0, z), (0, 1, 0)) + off, z))
    zc = min(C3.z, N0[0].z - .03); Bf, Bb, Cf, Cb = front(mix(za, zc, .5)), back((B6.z + za) / 2 + .02), front(zc), back(min(C6.z, N0[9].z - .03))
    B = {0: Bf, 1: lerp(Bf, B3, .36), 2: lerp(Bf, B3, .70), 3: B3, 6: B6, 7: lerp(Bb, B6, .70), 8: lerp(Bb, B6, .36), 9: Bb}; C = {0: Cf, 1: lerp(Cf, C3, .36), 2: lerp(Cf, C3, .70), 3: C3, 4: C4, 5: C5, 6: C6, 7: lerp(Cb, C6, .70), 8: lerp(Cb, C6, .36), 9: Cb}
    M = {j: lerp(C[j], N0[j], .55) for j in range(10)}; M[0].x = M[9].x = 0
    R = rows + [A, B, C, M, dict(enumerate(N0)), dict(enumerate(N1))]; V, ix, F = [], {}, []
    for i, r in enumerate(R):
        for j, p in r.items(): ix[i, j] = len(V); V.append(p)
    for i in range(len(R) - 1):
        for j in range(9):
            q = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]
            if all(x in ix for x in q) and not (i in (4, 5) and 3 <= j < 6): F.append([ix[x] for x in q])
    # sleeve rings continue from the armhole in the same order
    prev = [ix[4, 4], ix[4, 3], ix[5, 3], ix[6, 3], ix[6, 4], ix[6, 5], ix[6, 6], ix[5, 6], ix[4, 6], ix[4, 5]]; S = [('LeftArm', t) for t in (.13, .32, .60, .88)] + [('LeftForeArm', t) for t in (.0, .13, .50)]
    fa, fb = J['LeftForeArm'], b.E['LeftForeArm']; end = lambda z, a, c: (z - a.z) / (c.z - a.z); S.append(('LeftForeArm', end(b.cut['wrist'] - .017, fa, fb)))
    if sleeve == 'elbow': S = S[:6]
    elif sleeve == 'short': S = S[:3] + [('LeftArm', end(b.cut['sleeve'] - .017, J['LeftArm'], fa))]
    for i, (bn, t) in enumerate(S):
        c, w1, f1, d1 = b.frame(bn, t)
        if bn == 'LeftForeArm' and t == 0:                          # elbow ring lies on the bisector
            d2 = (d1 + d).normalized(); w1 = (w1 - d2 * w1.dot(d2)).normalized(); f1 = d2.cross(w1); f1 = -f1 if f1.y > 0 else f1
        cur = [len(V) + q for q in range(10)]; V += b.ring(c, w1, f1, 10, off + loose * .6, .5, .075); F += [[prev[q], prev[(q + 1) % 10], cur[(q + 1) % 10], cur[q]] for q in range(10)]; prev = cur
    axis = lambda p: p - (Vector((0, mix(J['Spine'].y, J['Neck'].y, .5), min(p.z, nz - .06))) if abs(p.x) < abs(sh.x) - .02 else min((geometry.intersect_point_line(p, *q)[0] for q in ((sh, fa), (fa, fb))), key=lambda c: (c - p).length))
    k.setdefault('smooth', 60); V, F = whole(V, F); ax = lambda p: (lambda q: Vector((q.x * (1 if p.x >= 0 else -1), q.y, q.z)))(axis(Vector((abs(p.x), p.y, p.z)))); return it.put(V, F, role, 'skin', ax, False, name=name, **k)

def trousers(it, off=.007, role='wrap', top=.018, end='ankle', name='trousers', **k):
    """Trousers: 18 columns at the waist, 11 round each leg, with a crotch gusset."""
    b = it.b; J = b.J; hj, kn, an = J['LeftUpLeg'], J['LeftLeg'], b.E['LeftLeg']; h = b.tree.ray_cast(Vector((.001, hj.y, .45)), Vector((0, 0, 1)), 1); zc = h[0].z; V, F = [], []
    def level(z):
        q = b.ray((0, 0, z), (0, -1, 0)), b.ray((0, 0, z), (0, 1, 0)); yc = (q[1] - q[0]) / 2; o = []
        for j in range(10):
            a = -math.pi / 2 + math.pi * j / 9; dr = Vector((math.cos(a), math.sin(a) * .8, 0)).normalized(); p = Vector((0, yc, z)) + dr * (b.ray((0, yc, z), dr) + off + .002); p.x = 0 if j in (0, 9) else p.x; o.append(p)
        return o
    zt = b.cut['waist'] + top; Z = [zt, mix(zt, zc, .36), mix(zt, zc, .68), zc + .035]; rows = [level(z) for z in Z]
    for r in rows: V += r
    for i in range(3): F += [[i * 10 + j, i * 10 + j + 1, i * 10 + j + 11, i * 10 + j + 10] for j in range(9)]
    K = len(V); V.append(Vector((0, hj.y + .01, zc - off))); prev = [K] + [30 + j for j in range(10)]; S = []
    t = lambda z, a, c: (z - a.z) / (c.z - a.z); ze = {'ankle': b.cut['ankle'] - .02, 'shin': b.cut['shin'] - .017, 'thigh': b.cut['thigh'] - .017}[end]
    for z in [zc - .035, mix(zc, kn.z, .5), kn.z + .055, kn.z, kn.z - .055, mix(kn.z, an.z, .42), ze]:
        if z >= ze: S.append(('LeftUpLeg', t(z, hj, kn)) if z > kn.z else ('LeftLeg', t(z, kn, an)))
    for bn, u in S:
        c, w, f, d = b.frame(bn, u, (-1, 0, 0)); cur = [len(V) + q for q in range(11)]; V += b.ring(c, w, f, 11, off, 0, .13, .003); F += [[prev[q], prev[(q + 1) % 11], cur[(q + 1) % 11], cur[q]] for q in range(11)]; prev = cur
    axis = lambda p: p - (Vector((0, J['Hips'].y, p.z)) if p.z > zc + .01 else min((geometry.intersect_point_line(p, *q)[0] for q in ((hj, kn), (kn, an))), key=lambda c: (c - p).length))
    k.setdefault('smooth', 60); V, F = whole(V, F); ax = lambda p: (lambda q: Vector((q.x * (1 if p.x >= 0 else -1), q.y, q.z)))(axis(Vector((abs(p.x), p.y, p.z)))); return it.put(V, F, role, 'skin', ax, False, name=name, **k)
