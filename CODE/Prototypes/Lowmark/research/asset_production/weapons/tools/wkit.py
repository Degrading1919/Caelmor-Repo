# Weapon mesh kit for the 29 December 2026 handoff. Blender 5.3, background.
# Axes (Blender): origin at the main grip, +Z to the tip, striking edge -X, front face -Y. Metres. Exported +Y up.
# One mesh per item. Every real piece is its own part: own vertices, own _PART number, one intended base colour (COLOR_0).
import bpy, bmesh, math, json, os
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

    def part(s, name, material, colour, v, f, smooth=35, fcol=None, closed=True):
        """fcol: optional colour per face (an inlay inside a larger piece)."""
        s.parts.append(dict(name=name, mat=material, col=colour, v=[Vector(p) for p in v], f=[list(x) for x in f], smooth=smooth, fcol=fcol, closed=closed)); return s.parts[-1]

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

    def move(s, d, only=None):
        for p in s.parts:
            if not only or p['name'] in only: p['v'] = [v + Vector(d) for v in p['v']]

    def arm_fittings(s, mat, col, cx=.09, gap=.106, r=.0165, x_strap=.20, metal=None):
        """Upright handle at the origin and a strap round the forearm; numbers from the character thread's fit test (models/tools/amk.py)."""
        back = max(v.y for p in s.parts for v in p['v'] if -.12 - cx < v.x < .34 - cx and abs(v.z) < .10); s.move((cx, -gap - back, 0)); b = -gap - .003
        P = [(b, -.078), (-.030, -.066), (0, -.052), (0, .052), (-.030, .066), (b, .078)]; K = [.8, .9, 1, 1, .9, .8]; R = []
        for i, (y, z) in enumerate(P):
            a, c = P[max(i - 1, 0)], P[min(i + 1, 5)]; d = Vector((0, c[0] - a[0], c[1] - a[1])).normalized(); w = Vector((1, 0, 0)); u = d.cross(w); R.append([Vector((0, y, z)) + (w * math.cos(t) + u * math.sin(t)) * r * K[i] for t in [(j + .5) / 6 * TAU for j in range(6)]])
        s.loft('handle', mat, col, R, cap=(False, False), smooth=60, closed=False); w = .022
        P = [(-.074, b), (-.074, -.045), (-.062, .008), (-.034, .034), (.014, .034), (.042, .008), (.054, -.045), (.054, b)]; t = .0045; c = (-.010, -.025)
        inner = [(z - math.copysign(t, z - c[0]), y if y < -.05 else y - t * max(0, (y - c[1]) / .06)) for z, y in P]
        s.loft('strap', mat, col, [[(x_strap - w, y, z), (x_strap + w, y, z), (x_strap + w, y2, z2), (x_strap - w, y2, z2)] for (z, y), (z2, y2) in zip(P, inner)], cap=(False, False), smooth=50, closed=False)

    # ---- build, audit, export ----
    def build(s, coll):
        bm = bmesh.new(); lp = bm.faces.layers.int.new('p'); lc = bm.faces.layers.int.new('c'); cols = []; s.open = 0; s.tris = {}
        for i, p in enumerate(s.parts):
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
            if p['closed']: n = sum(1 for e in b2.edges if len(e.link_faces) != 2); s.open += n; n and print('  OPEN', s.id, p['name'], n)
            bmesh.ops.triangulate(b2, faces=b2.faces, quad_method='SHORT_EDGE'); s.tris[p['name']] = s.tris.get(p['name'], 0) + len(b2.faces)
            for e in b2.edges: e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(9) < math.radians(p['smooth'])
            t = bpy.data.meshes.new('t'); b2.to_mesh(t); b2.free(); bm.from_mesh(t); bpy.data.meshes.remove(t)
        me = bpy.data.meshes.new(s.id); bm.to_mesh(me); bm.free(); col = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); part = me.attributes.new('_PART', 'FLOAT', 'POINT')
        P = [x.value for x in me.attributes['p'].data]; C = [x.value for x in me.attributes['c'].data]
        for f in me.polygons:
            for l in f.loop_indices: col.data[l].color = (*lin(cols[C[f.index]]), 1); part.data[me.loops[l].vertex_index].value = P[f.index]
        for n in 'pc': me.attributes.remove(me.attributes[n])
        me.color_attributes.active_color = me.color_attributes['Col']; me.materials.append(material()); ob = s.ob = bpy.data.objects.new(s.id, me); coll.objects.link(ob); ob['caelmor'] = json.dumps(dict(id=s.id, name=s.name)); s.kids = []
        for n, p in s.empties.items(): e = bpy.data.objects.new(n, None); e.location = p; e.parent = ob; e.empty_display_size = .03; coll.objects.link(e); s.kids.append(e)
        return ob
    def audit(s):
        me = s.ob.data; me.calc_loop_triangles(); lo, hi = [9] * 3, [-9] * 3; cn = me.corner_normals
        for v in me.vertices:
            for i in range(3): lo[i] = min(lo[i], v.co[i]); hi[i] = max(hi[i], v.co[i])
        gv = len({(l.vertex_index, *[round(x, 2) for x in cn[i].vector], *[round(x, 2) for x in me.color_attributes['Col'].data[i].color]) for i, l in enumerate(me.loops)})
        return dict(id=s.id, name=s.name, tris=len(me.loop_triangles), gpu_verts=gv, open_edges=s.open, slivers=sum(t.area < 2e-7 for t in me.loop_triangles), size=[round(b - a, 3) for a, b in zip(lo, hi)], min=[round(x, 3) for x in lo], max=[round(x, 3) for x in hi],
                    anchors={k: [round(x, 3) for x in v] for k, v in s.empties.items()}, parts=[dict(n=i, name=p['name'], material=p['mat'], colour=p['col'], inlays=sorted(set(p['fcol']) - {p['col']}) if p['fcol'] else [], tris=s.tris[p['name']]) for i, p in enumerate(s.parts)])
    def export(s, fp):
        bpy.ops.object.select_all(action='DESELECT')
        for o in [s.ob] + s.kids: o.select_set(True)
        # Blender allows a name once: several items in one file would leave with grip_L.001, which the game does not find.
        for n in s.empties:
            for o in [o for o in bpy.data.objects if o.name == n and o not in s.kids]: o.name = n + '.other'
        for n, o in zip(s.empties, s.kids): o.name = n
        bpy.ops.export_scene.gltf(filepath=fp, export_format='GLB', use_selection=True, export_yup=True, export_animations=False, export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_attributes=True, export_extras=True, export_texcoords=False)


def material():
    m = bpy.data.materials.get('Caelmor item')
    if m: return m
    m = bpy.data.materials.new('Caelmor item'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links.new; b = N['Principled BSDF']; a = N.new('ShaderNodeVertexColor'); a.layer_name = 'Col'; L(a.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .6; m.use_backface_culling = True; return m
