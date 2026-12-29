# Weapon mesh kit for the 29 December 2026 handoff. Blender 5.3, background.
# Axes (Blender): origin at the main grip, +Z to the tip, striking edge -X, front face -Y. Metres. Exported +Y up.
# One mesh per item. Every real piece is its own part: own vertices, own _PART number, one intended base colour (COLOR_0).
import bpy, bmesh, math, json, os
from mathutils.geometry import delaunay_2d_cdt
from mathutils import Vector
TAU = 2 * math.pi


def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(((x + .055) / 1.055) ** 2.4 if x > .04045 else x / 12.92 for x in c)
def interp(keys, t):
    """Smooth (monotone-ish) curve through (t, value) keys; value may be a tuple."""
    K = sorted(keys); t = max(K[0][0], min(K[-1][0], t)); i = max(j for j in range(len(K) - 1) if K[j][0] <= t) if t < K[-1][0] else len(K) - 2
    tup = isinstance(K[0][1], (tuple, list)); val = [k[1] if tup else (k[1],) for k in K]; T = [k[0] for k in K]
    def slope(j, c):
        if j in (0, len(K) - 1): a = min(j, len(K) - 2); return (val[a + 1][c] - val[a][c]) / (T[a + 1] - T[a])
        d0, d1 = (val[j][c] - val[j - 1][c]) / (T[j] - T[j - 1]), (val[j + 1][c] - val[j][c]) / (T[j + 1] - T[j]); return 0 if d0 * d1 <= 0 else 2 * d0 * d1 / (d0 + d1)
    h = T[i + 1] - T[i]; s = (t - T[i]) / h; out = []
    for c in range(len(val[0])):
        a, b, m, n = val[i][c], val[i + 1][c], slope(i, c) * h, slope(i + 1, c) * h
        out.append((2 * s ** 3 - 3 * s * s + 1) * a + (s ** 3 - 2 * s * s + s) * m + (3 * s * s - 2 * s ** 3) * b + (s ** 3 - s * s) * n)
    return tuple(out) if tup else out[0]


class Item:
    def __init__(s, id, name): s.id, s.name, s.parts, s.empties, s.notes = id, name, [], {}, []

    def part(s, name, material, colour, v, f, smooth=35, fcol=None, closed=True, node=''):
        """fcol: optional colour per face (an inlay inside a larger piece)."""
        s.parts.append(dict(name=name, mat=material, col=colour, v=[Vector(p) for p in v], f=[list(x) for x in f], smooth=smooth, fcol=fcol, closed=closed, node=node)); return s.parts[-1]

    def loft(s, name, mat, col, rings, cap=(True, True), **k):
        v, idx, f = [], [], []
        for r in rings: idx.append(list(range(len(v), len(v) + len(r)))); v += list(r)
        for a, b in zip(idx, idx[1:]):
            n = max(len(a), len(b))
            for i in range(n):
                j = (i + 1) % n; f.append(([a[i], a[j]] if len(a) > 1 else [a[0]]) + ([b[j], b[i]] if len(b) > 1 else [b[0]]))
        if cap[0] and len(idx[0]) > 2: f.append(idx[0][::-1])
        if cap[1] and len(idx[-1]) > 2: f.append(idx[-1])
        return s.part(name, mat, col, v, f, **k)

    def turned(s, name, mat, col, secs, n=8, oval=1., **k):
        """Round part along Z: secs of (z, radius[, x offset, y offset])."""
        R = []
        for q in secs:
            z, r = q[:2]; ox, oy = (q[2:] + (0, 0))[:2] if len(q) > 2 else (0, 0)
            R.append([(ox, oy, z)] if r < 1e-4 else [(ox + r * math.cos(a), oy + r * oval * math.sin(a), z) for a in [(j + .5) / n * TAU for j in range(n)]])
        return s.loft(name, mat, col, R, **k)

    def rod(s, name, mat, col, path, section, up=(0, -1, 0), **k):
        """Sweep. section(i, t) gives points (a across, b toward the front); path of 3D points."""
        P = [Vector(p) for p in path]; R = []
        for i, p in enumerate(P):
            d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); u = Vector(up); u = (u - d * u.dot(d)).normalized(); w = u.cross(d)
            q = section(i, i / (len(P) - 1)); R.append([p + w * a + u * b for a, b in q] if len(q) > 1 else [p])
        return s.loft(name, mat, col, R, **k)

    def grid(s, name, mat, rows, colours, hole=None, **k):
        """Two-faced blade. rows: list of (z, [(x, y), ...]) from the middle to the edge (right side; mirrored left). The first
        column is the middle or, in hole rows, the rim of a real opening. The last column is the cutting edge (y 0).
        hole: (first row, last row) whose first column stands off the middle. colours: one per strip."""
        v, f, fc = [], [], []; key = {}
        def vid(x, y, z):
            q = (round(x, 6), round(y, 6), round(z, 6))
            if q not in key: key[q] = len(v); v.append((x, y, z))
            return key[q]
        def face(ids, c):
            ids = [a for i, a in enumerate(ids) if a != ids[i - 1]]
            if len(set(ids)) > 2: f.append(ids); fc.append(c)
        for (z0, A), (z1, B) in zip(rows, rows[1:]):
            for sx in (1, -1):
                for sy in (-1, 1):
                    for j in range(len(A) - 1):
                        q = [vid(sx * A[j][0], sy * A[j][1], z0 if len(A[j]) < 3 else A[j][2]), vid(sx * A[j + 1][0], sy * A[j + 1][1], z0 if len(A[j + 1]) < 3 else A[j + 1][2]), vid(sx * B[j + 1][0], sy * B[j + 1][1], z1 if len(B[j + 1]) < 3 else B[j + 1][2]), vid(sx * B[j][0], sy * B[j][1], z1 if len(B[j]) < 3 else B[j][2])]
                        face(q if sx * sy < 0 else q[::-1], colours[j])
                if A[0][0] > 1e-6 or B[0][0] > 1e-6:       # wall of the opening
                    a, b = A[0], B[0]; q = [vid(sx * a[0], -a[1], z0), vid(sx * b[0], -b[1], z1), vid(sx * b[0], b[1], z1), vid(sx * a[0], a[1], z0)]; face(q if sx > 0 else q[::-1], colours[-1] if len(colours) == len(A) else colours[0])
        for (z, A), up in ((rows[0], 0), (rows[-1], 1)):   # close the ends
            for sx in (1, -1):
                for j in range(len(A) - 1):
                    zz = [q[2] if len(q) > 2 else z for q in (A[j], A[j + 1])]; q = [vid(sx * A[j][0], -A[j][1], zz[0]), vid(sx * A[j + 1][0], -A[j + 1][1], zz[1]), vid(sx * A[j + 1][0], A[j + 1][1], zz[1]), vid(sx * A[j][0], A[j][1], zz[0])]
                    face(q[::-1] if (sx > 0) != bool(up) else q, colours[min(j, len(colours) - 1)])
        return s.part(name, mat, colours[-1], v, f, fcol=fc, **k)

    def plate(s, name, mat, col, rim, lines=(), holes=(), inset=None, edge=None, regions=(), warp=None, **k):
        """Two-faced solid drawn from the front, for blades and heads of any outline. Points are (x, z, h), h = half the thickness there.
        rim: closed outline, h 0 = cutting edge. holes: real openings. lines: creases inside, open polylines. inset (width, h): a second line all round,
        width a number or one per rim point (0 = none there; a rim point may carry its own as a fourth number). edge: colour between rim and inset. regions: (closed polygon, colour) tested at the middle of each face. warp(x, y, z) bends the result."""
        L = [list(rim)] + [list(h) for h in holes]; area = lambda P: sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1])) / 2; L = [P if area(P) > 0 else P[::-1] for P in L]
        if inset:
            w, h = inset; n = len(L[0]); w = [w] * n if not isinstance(w, (list, tuple)) else (list(w) if area(list(rim)) > 0 else list(w)[::-1]); w = [p[3] if len(p) > 3 else a for p, a in zip(L[0], w)]; I = []
            for i, p in enumerate(L[0]):
                a, b = Vector(L[0][i - 1][:2]), Vector(L[0][(i + 1) % n][:2]); q = Vector(p[:2]); d0, d1 = (q - a).normalized(), (b - q).normalized(); m = Vector((-d0.y - d1.y, d0.x + d1.x)); m = m.normalized() if m.length > 1e-6 else Vector((-d0.y, d0.x)); c = max(.45, m.dot(Vector((-d1.y, d1.x)))); I.append((*(q + m * w[i] / c), h if not callable(h) else h(*(q + m * w[i] / c))) if w[i] else None)
            seg = [[I[i], I[(i + 1) % n]] for i in range(n) if I[i] and I[(i + 1) % n]]
        else: seg = []
        P, H, E, key = [], [], [], {}
        def pid(p):
            q = (round(p[0], 5), round(p[1], 5))
            if q not in key: key[q] = len(P); P.append(Vector(p[:2])); H.append(p[2])
            return key[q]
        R = [[pid(p) for p in Q] for Q in L]
        for Q in R: E += [(Q[i - 1], Q[i]) for i in range(len(Q))]
        for Q in seg + [list(q) for q in lines]:
            I = [pid(p) for p in Q]; E += [(a, b) for a, b in zip(I, I[1:]) if a != b]
        def inside(c, Q): return sum((a[1] > c.y) != (b[1] > c.y) and c.x < (b[0] - a[0]) * (c.y - a[1]) / (b[1] - a[1]) + a[0] for a, b in zip(Q, Q[1:] + Q[:1])) % 2 == 1
        A_ = set(R[0]) if not (inset and inset[0] == 0) else {R[0][i] for i in range(len(R[0])) if w[i]};      # inset width 0: only the points with their own width carry the edge band
        B_ = {pid(p) for q in seg for p in q}
        V, _, T, O, _, _ = delaunay_2d_cdt(P, E, [], 0, 1e-6)
        if len(V) != len(P):
            bad = [tuple(round(x, 4) for x in V[i]) for i, o in enumerate(O) if len(o) != 1]; os.environ.get('WVERB') and print('  CROSSING', s.id, name, bad[:6])
        def between(p):                             # crossing lines make a new point: its height lies on the line it sits on, the rim first
            best = None
            for a, b in E:
                d = P[b] - P[a]; l = d.length
                if l < 1e-7: continue
                t = (p - P[a]).dot(d) / l / l
                if -1e-4 < t < 1.0001 and abs((p - P[a]).cross(d) / l if hasattr(d, 'cross') else 0) < 2e-6: return H[a] + (H[b] - H[a]) * t
            return H[min(range(len(P)), key=lambda j: (P[j] - p).length)]
        hh = [max(H[j] for j in o) if o else between(V[i]) for i, o in enumerate(O)]
        F = []
        for t in T:
            c = sum((V[i] for i in t), Vector((0, 0))) / 3
            if not inside(c, L[0]) or any(inside(c, h) for h in L[1:]): continue
            a = sum(V[t[i]].x * V[t[(i + 1) % 3]].y - V[t[(i + 1) % 3]].x * V[t[i]].y for i in range(3))
            if abs(a) > 1e-9: F.append((t if a > 0 else t[::-1], c))
        V = list(V)
        for t, c in [q for q in F if all(hh[i] < 1e-6 for i in q[0])]:      # a corner with no thickness anywhere: give its middle a little
            F.remove((t, c)); m = len(V); V.append(c); hh.append(.0018); F += [([t[i], t[(i + 1) % 3], m], c) for i in range(3)]
        v = [(p.x, -h, p.y) for p, h in zip(V, hh)]; n = len(v); twin = [i if hh[i] < 1e-6 else None for i in range(n)]
        for i in range(n):
            if twin[i] is None: twin[i] = len(v); v.append((V[i].x, hh[i], V[i].y))
        f, fc = [], []
        band = (lambda t: all(i < len(O) and O[i] and (O[i][0] in A_ or O[i][0] in B_) for i in t) and any(i < len(O) and O[i] and O[i][0] in A_ for i in t)) if edge else (lambda t: False)
        for t, c in F:
            q = edge if band(t) else next((g for r, g in regions if inside(c, [p[:2] for p in r])), col); f += [list(t), [twin[i] for i in t][::-1]]; fc += [q, q]
        ED = {}
        for t, _ in F:
            for i in range(3): ED[(t[i], t[(i + 1) % 3])] = 1
        for a, b in ED:                             # walls stand on every open border of the front
            if (b, a) not in ED:
                q = [b, a] + ([twin[a]] if twin[a] != a else []) + ([twin[b]] if twin[b] != b else [])
                if len(q) > 2: f.append(q); m = (V[a] + V[b]) / 2; fc.append(edge if edge and O[a:a + 1] and O[a] and O[a][0] in A_ else next((g for r, g in regions if inside(m, [p[:2] for p in r])), col))
        if warp: v = [warp(*p) for p in v]
        return s.part(name, mat, col, v, f, fcol=fc, **k)

    def ring_x(s, name, mat, col, secs, n=8, turn=.5, **k):
        """Part along X: secs of (x, half height, half depth, z), or (x, 0, 0, z) for a point."""
        return s.loft(name, mat, col, [[(x, 0, z)] if a < 1e-4 else [(x, b * math.sin(t), z + a * math.cos(t)) for t in [(j + turn) / n * TAU for j in range(n)]] for x, a, b, z in secs], **k)

    def move(s, d, only=None):
        for p in s.parts:
            if not only or p['name'] in only: p['v'] = [v + Vector(d) for v in p['v']]

    def arm_fittings(s, mat, col, cx=.09, gap=.106, r=.0165, x_strap=.20, metal=None, wider=0):
        """Upright handle at the origin and a strap round the forearm; numbers from the character thread's fit test (models/tools/amk.py)."""
        back = max(v.y for p in s.parts for v in p['v'] if -.12 - cx < v.x < .34 - cx and abs(v.z) < .10); s.move((cx, -gap - back, 0)); b = -gap - .003
        P = [(b, -.078), (-.030, -.066), (0, -.052), (0, .052), (-.030, .066), (b, .078)]; K = [.8, .9, 1, 1, .9, .8]; R = []
        for i, (y, z) in enumerate(P):
            a, c = P[max(i - 1, 0)], P[min(i + 1, 5)]; d = Vector((0, c[0] - a[0], c[1] - a[1])).normalized(); w = Vector((1, 0, 0)); u = d.cross(w); R.append([Vector((0, y, z)) + (w * math.cos(t) + u * math.sin(t)) * r * K[i] for t in [(j + .5) / 6 * TAU for j in range(6)]])
        s.loft('handle', mat, col, R, cap=(False, False), smooth=60, closed=False); w = .022
        P = [(z + math.copysign(wider / 2, z + .01), y + (wider * .6 if y > 0 else 0)) for z, y in [(-.074, b), (-.074, -.045), (-.062, .008), (-.034, .034), (.014, .034), (.042, .008), (.054, -.045), (.054, b)]]; t = .0045; c = (-.010, -.025)
        inner = [(z - math.copysign(t, z - c[0]), y if y < -.05 else y - t * max(0, (y - c[1]) / .06)) for z, y in P]
        s.loft('strap', mat, col, [[(x_strap - w, y, z), (x_strap + w, y, z), (x_strap + w, y2, z2), (x_strap - w, y2, z2)] for (z, y), (z2, y2) in zip(P, inner)], cap=(False, False), smooth=50, closed=False)

    # ---- build, audit, export ----
    def build(s, coll):
        s.open = 0; s.tris = {}; s.kids = []; ob = s.mesh('', coll); s.string = None
        if any(p['node'] for p in s.parts): s.string = s.mesh('string', coll); s.string.parent = ob; s.kids.append(s.string)      # its own node: the game moves the string
        for n, p in s.empties.items(): e = bpy.data.objects.new(n, None); e.location = p; e.parent = ob; e.empty_display_size = .03; coll.objects.link(e); s.kids.append(e)
        return ob
    def mesh(s, node, coll):
        bm = bmesh.new(); lp = bm.faces.layers.int.new('p'); lc = bm.faces.layers.int.new('c'); cols = []
        for i, p in enumerate(s.parts):
            if p['node'] != node: continue
            b2 = bmesh.new(); a, c = b2.faces.layers.int.new('p'), b2.faces.layers.int.new('c'); V = [b2.verts.new(v) for v in p['v']]
            for k, q in enumerate(p['f']):
                h = p['fcol'][k] if p['fcol'] else p['col']
                if h not in cols: cols.append(h)
                try: g = b2.faces.new([V[x] for x in q])
                except ValueError: continue
                g[a] = i; g[c] = cols.index(h); g.smooth = True
            bmesh.ops.remove_doubles(b2, verts=b2.verts, dist=2e-5); bmesh.ops.dissolve_degenerate(b2, edges=b2.edges, dist=1e-5); bmesh.ops.delete(b2, geom=[v for v in b2.verts if not v.link_faces], context='VERTS')
            bmesh.ops.recalc_face_normals(b2, faces=b2.faces)
            if not p['closed']:                       # open shells: face away from the middle of the part
                m = sum((v.co for v in b2.verts), Vector()) / len(b2.verts); b2.normal_update()
                if sum((q.calc_center_median() - m).dot(q.normal) * q.calc_area() for q in b2.faces) < 0: bmesh.ops.reverse_faces(b2, faces=b2.faces)
            if p['closed']: n = sum(1 for e in b2.edges if len(e.link_faces) != 2); s.open += n; n and print('  OPEN', s.id, p['name'], n, [tuple(round(c, 4) for c in v.co) for e in b2.edges if len(e.link_faces) != 2 for v in e.verts][:6])
            bmesh.ops.triangulate(b2, faces=b2.faces, quad_method='SHORT_EDGE'); s.tris[p['name']] = s.tris.get(p['name'], 0) + len(b2.faces)
            for e in b2.edges: e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(9) < math.radians(p['smooth'])
            t = bpy.data.meshes.new('t'); b2.to_mesh(t); b2.free(); bm.from_mesh(t); bpy.data.meshes.remove(t)
        me = bpy.data.meshes.new(s.id + node); bm.to_mesh(me); bm.free(); col = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); part = me.attributes.new('_PART', 'FLOAT', 'POINT')
        P = [x.value for x in me.attributes['p'].data]; C = [x.value for x in me.attributes['c'].data]
        for f in me.polygons:
            for l in f.loop_indices: col.data[l].color = (*lin(cols[C[f.index]]), 1); part.data[me.loops[l].vertex_index].value = P[f.index]
        for n in 'pc': me.attributes.remove(me.attributes[n])
        me.color_attributes.active_color = me.color_attributes['Col']; me.materials.append(material()); ob = bpy.data.objects.new(node or s.id, me); coll.objects.link(ob)
        if not node: s.ob = ob; ob['caelmor'] = json.dumps(dict(id=s.id, name=s.name))
        return ob
    def audit(s):
        me = s.ob.data; me.calc_loop_triangles(); lo, hi = [9] * 3, [-9] * 3; cn = me.corner_normals
        for v in me.vertices:
            for i in range(3): lo[i] = min(lo[i], v.co[i]); hi[i] = max(hi[i], v.co[i])
        gv = len({(l.vertex_index, *[round(x, 2) for x in cn[i].vector], *[round(x, 2) for x in me.color_attributes['Col'].data[i].color]) for i, l in enumerate(me.loops)})
        return dict(id=s.id, name=s.name, tris=sum(s.tris.values()), gpu_verts=gv, open_edges=s.open, slivers=sum(t.area < 2e-7 for t in me.loop_triangles), size=[round(b - a, 3) for a, b in zip(lo, hi)], min=[round(x, 3) for x in lo], max=[round(x, 3) for x in hi],
                    anchors={k: [round(x, 3) for x in v] for k, v in s.empties.items()}, parts=[dict(n=i, name=p['name'], material=p['mat'], colour=p['col'], inlays=sorted(set(p['fcol']) - {p['col']}) if p['fcol'] else [], tris=s.tris[p['name']]) for i, p in enumerate(s.parts)])
    def export(s, fp):
        bpy.ops.object.select_all(action='DESELECT')
        for o in [s.ob] + s.kids: o.select_set(True)
        # Blender allows a name once: several items in one file would leave with grip_L.001, which the game does not find.
        for n in [*s.empties, 'string']:
            for o in [o for o in bpy.data.objects if o.name == n and o not in s.kids]: o.name = n + '.other'
        for n, o in zip(([s.string and 'string'] if s.string else []) + list(s.empties), s.kids): o.name = n
        bpy.ops.export_scene.gltf(filepath=fp, export_format='GLB', use_selection=True, export_yup=True, export_animations=False, export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_attributes=True, export_extras=True, export_texcoords=False)


def material():
    m = bpy.data.materials.get('Caelmor item')
    if m: return m
    m = bpy.data.materials.new('Caelmor item'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links.new; b = N['Principled BSDF']; a = N.new('ShaderNodeVertexColor'); a.layer_name = 'Col'; L(a.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .6; m.use_backface_culling = True; return m
