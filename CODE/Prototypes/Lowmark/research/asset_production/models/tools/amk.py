# Caelmor asset modelling kit (Blender 5.3, background). Shapes are authored as points; the kit turns
# them into economical closed meshes, paints provisional tones, audits and exports.
# Axes (Blender): origin at the centre of the main grip, +Z to the tip, striking edge -X, thickness Y. Metres.
import bpy, bmesh, math, os, json, random
from mathutils import Vector, geometry
from mathutils.bvhtree import BVHTree
import palettes as P
ROLES = ['metal', 'wood', 'wrap', 'accent', 'dark']


def lin(h):
    if isinstance(h, str): h = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(((x + .055) / 1.055) ** 2.4 if x > .04045 else x / 12.92 for x in h)
def hx(h): return [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
def ramp(r, v):
    pos = (.05, .30, .54, .98); c = [hx(x) for x in r]; v = max(pos[0], min(pos[3], v))
    for i in range(3):
        if v <= pos[i + 1]:
            t = (v - pos[i]) / (pos[i + 1] - pos[i]); return lin([a + (b - a) * t for a, b in zip(c[i], c[i + 1])])
    return lin(c[3])
def flat_ramp(h):
    c = hx(h); return ['#%02x%02x%02x' % tuple(int(255 * max(0, min(1, f(x)))) for x in c) for f in (lambda x: x * .35, lambda x: x * .72, lambda x: x, lambda x: x + (1 - x) * .5)]


def bez(pts, t):
    q = [Vector(p) for p in pts]
    while len(q) > 1: q = [a.lerp(b, t) for a, b in zip(q, q[1:])]
    return q[0]
def curve(pts, n, a=0., b=1.):
    """n points along a Bezier through control points; a, b trim it."""
    return [tuple(bez(pts, a + (b - a) * i / (n - 1))) for i in range(n)]


STAMP = 0                                          # creation order, shared with lowkit plates
class Item:
    def __init__(s, id, name, cat, family, wood=None, budget=1000, **ramps):
        s.id, s.name, s.cat, s.family, s.budget = id, name, cat, family, budget; s.parts, s.empties, s.mats = [], {}, []
        m = P.METAL.get(family); w = wood or (m and m['wood']) or family; acc = m['acc'] if m else P.WOOD[w][3]
        s.ramps = {'metal': m['metal'] if m else P.METAL['iron']['metal'], 'wood': P.WOOD[w], 'wrap': m['wrap'] if m else P.METAL['iron']['wrap'], 'accent': flat_ramp(acc), 'dark': None}
        s.ramps['dark'] = tuple(['#%02x%02x%02x' % tuple(int(255 * x * .55) for x in hx(s.ramps['metal'][0]))] + list(s.ramps['metal'][:3])); s.ramps.update({k: v for k, v in ramps.items() if v})

    def add(s, v, f, role='metal', tone=0., vtone=None, smooth=38, node='', closed=True, ao=1., ramp=None, shift=0., name=''):
        """tone: one number or one per face (added light). vtone: one per vertex. smooth: corner angle kept soft."""
        global STAMP; STAMP += 1
        s.parts.append(dict(n=STAMP, v=[Vector(p) for p in v], f=[list(x) for x in f], role=role, tone=tone if isinstance(tone, (list, tuple)) else [tone] * len(f), vt=vtone or [0.] * len(v), smooth=smooth, node=node, closed=closed, ao=ao, mat=s.zone(role, ramp, shift), name=name or role)); return s.parts[-1]

    def zone(s, role, ramp=None, shift=0.):
        """Index of a (zone, ramp, light shift) used by this item."""
        k = (role, tuple(ramp or s.ramps[role]), shift)
        if k not in s.mats: s.mats.append(k)
        return s.mats.index(k)

    # ---- shapes --------------------------------------------------------------------------
    def loft(s, rings, role='metal', cap=(True, True), closed=False, **k):
        """Join rings of equal count; a ring of one point is a tip."""
        v, idx, f = [], [], []
        for r in rings: idx.append(list(range(len(v), len(v) + len(r)))); v += list(r)
        for a, b in list(zip(idx, idx[1:])) + ([(idx[-1], idx[0])] if closed else []):
            n = max(len(a), len(b))
            for i in range(n):
                j = (i + 1) % n
                q = ([a[i], a[j]] if len(a) > 1 else [a[0]]) + ([b[j], b[i]] if len(b) > 1 else [b[0]]); f.append(q)
        if not closed:
            if cap[0] and len(idx[0]) > 2: f.append(idx[0][::-1])
            if cap[1] and len(idx[-1]) > 2: f.append(idx[-1])
        return s.add(v, f, role, **k)

    def tube(s, path, r, role='wood', n=8, cap=(True, True), turn=0., **k):
        """A swept rod. r per point: number or (x radius, y radius). First point's ring is level for vertical paths."""
        path = [Vector(p if len(p) == 3 else (p[0], 0, p[1])) for p in path]; R = r if isinstance(r, list) else [r] * len(path); rings = []; side = None
        for i, p in enumerate(path):
            d = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
            if side is None: side = Vector((1, 0, 0)) if abs(d.x) < .8 else Vector((0, 0, 1))
            side = (side - d * side.dot(d)).normalized(); up = d.cross(side); a, b = R[i] if isinstance(R[i], tuple) else (R[i], R[i])
            rings.append([p] if max(a, b) < 1e-4 else [p + side * a * math.cos(t) + up * b * math.sin(t) for t in [(j + .5) / n * 2 * math.pi + turn * i for j in range(n)]])
        return s.loft(rings, role, cap, **k)

    def prism(s, secs, role='metal', cut=.35, **k):
        """Stacked eight-corner boxes along Z: secs of (z, half x, half y[, x offset]). cut 0 gives four corners."""
        rings = []
        for q in secs:
            z, a, b = q[:3]; o = q[3] if len(q) > 3 else 0; c = min(a, b) * cut
            rings.append([(o + x, y, z) for x, y in ([(-a, -b), (a, -b), (a, b), (-a, b)] if not cut else [(-a + c, -b), (a - c, -b), (a, -b + c), (a, b - c), (a - c, b), (-a + c, b), (-a, b - c), (-a, -b + c)])])
        k.setdefault('smooth', 30); return s.loft(rings, role, **k)

    def wrap(s, z0, z1, r, turns=7, n=6, tilt=.006, role='wrap', puff=1.10, oval=1., x=0., **k):
        """Continuous binding: slanted puffed coils in one closed tube, grooves painted darker."""
        rings, vt, h = [], [], (z1 - z0) / turns
        for i in range(turns * 2 + 1):
            g = i % 2 == 0; rr = r * (.97 if g else puff); z = z0 + h * i / 2; e = 0 if i in (0, turns * 2) else 1
            rings.append([(x + rr * oval * math.cos(a), rr * math.sin(a), z + e * tilt * math.cos(a)) for a in [(j + .5) / n * 2 * math.pi for j in range(n)]]); vt += [-.24 if g else .08] * n
        return s.loft(rings, role, vtone=vt, smooth=80, **k)

    def blade(s, secs, role='metal', kind='hex', bev=.3, tone_edge=.34, **k):
        """Straight blade along Z. secs: (z, x left, x right, half thickness); the last may be a tip (z, x).
        kind: 'dia' ridge down the middle, 'hex' flat face with two ground bevels, 'ridge' both."""
        rings, m = [], {'dia': 4, 'hex': 6, 'ridge': 8}[kind]
        for q in secs:
            if len(q) == 2: rings.append([(q[1], 0, q[0])]); continue
            z, a, b, t = q[:4]; w = (b - a) * bev; c = q[4] if len(q) > 4 else (a + b) / 2
            rings.append([(a, 0, z), (c, -t, z), (b, 0, z), (c, t, z)] if m == 4 else [(a, 0, z), (a + w, -t, z), (b - w, -t, z), (b, 0, z), (b - w, t, z), (a + w, t, z)] if m == 6
                         else [(a, 0, z), (a + w, -t * .62, z), (c, -t, z), (b - w, -t * .62, z), (b, 0, z), (b - w, t * .62, z), (c, t, z), (a + w, t * .62, z)])
        lit = {4: [.10, -.06, -.06, .10], 6: [tone_edge, 0, tone_edge, tone_edge, 0, tone_edge], 8: [tone_edge, .05, -.05, tone_edge, tone_edge, -.05, .05, tone_edge]}[m]
        tn = [lit[i] for _ in rings[1:] for i in range(m)] + [0, 0]; nf = (len(rings) - 1) * m + (len(rings[0]) > 2) + (len(rings[-1]) > 2); k.setdefault('smooth', 20)
        return s.loft(rings, role, tone=tn[:nf], **k)

    def plate(s, pts, t, role='metal', bev=.01, rim=0., holes=(), y=0., tone_edge=.34, tone=0., at=None, **k):
        """A flat authored outline in XZ with a bevelled border and real holes.
        pts: (x, z[, bevel width, rim half thickness]) where the extras describe the edge leaving that point;
        rim 0 is a cutting edge. t: half thickness, number or f(x, z). at: maps (x, y, z) to space."""
        q = [tuple(p) + (bev, rim)[len(p) - 2:] if len(p) < 4 else tuple(p) for p in pts]
        if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(q, q[1:] + q[:1])) < 0: q = [(q[i][0], q[i][1]) + tuple(q[i - 1][2:]) for i in range(len(q) - 1, -1, -1)]
        n = len(q); T = t if callable(t) else (lambda x, z: t); at = at or (lambda x, yy, z: (x, yy, z)); O = [Vector(p[:2]) for p in q]; I = []
        nrm = lambda i: (lambda d: Vector((-d.y, d.x)))((O[(i + 1) % n] - O[i]).normalized())
        for i in range(n):
            a, b = nrm(i - 1), nrm(i); wa, wb = q[i - 1][2], q[i][2]; det = a.x * b.y - a.y * b.x
            if abs(det) < .05: off = (a + b).normalized() * (wa + wb) / 2
            else: off = Vector((wa * b.y - wb * a.y, a.x * wb - b.x * wa)) / det
            I.append(off)
        sc = [1.] * n; H = [[Vector(p[:2]) for p in h] for h in holes]
        for _ in range(14):                       # shrink borders that would cross, instead of folding
            J = [O[i] + I[i] * sc[i] for i in range(n)]; bad = set()
            for i in range(n):
                j = (i + 1) % n
                if (J[j] - J[i]).dot(O[j] - O[i]) <= 0: bad |= {i, j}
                for m in range(n):
                    o = (m + 1) % n
                    if len({i, j, m, o}) == 4 and geometry.intersect_line_line_2d(J[i], J[j], J[m], J[o]): bad |= {i, j, m, o}
            if not bad: break
            for i in bad: sc[i] *= .78
        else: print('[plate] WARNING border still crosses', s.id)
        v, f, tn = [], [], []; L = Vector((-.55, .83))
        def put(x, yy, z): v.append(at(x, y + yy, z)); return len(v) - 1
        of, ob, jf, jb = [], [], [], []
        for i in range(n):
            r = min(q[i][3], q[i - 1][3]); a = put(O[i].x, -r, O[i].y); of.append(a); ob.append(put(O[i].x, r, O[i].y) if r > 0 else a)
            h = max(T(J[i].x, J[i].y), r); jf.append(put(J[i].x, -h, J[i].y)); jb.append(put(J[i].x, h, J[i].y))
        r_edge = lambda i: q[i][3]
        for i in range(n):
            j = (i + 1) % n; lit = (tone_edge if r_edge(i) == 0 else tone_edge * .42) + tone - .10 * nrm(i).dot(L)
            f.append([of[i], of[j], jf[j], jf[i]]); tn.append(lit); f.append([ob[j], ob[i], jb[i], jb[j]]); tn.append(lit)
            w = list(dict.fromkeys([of[j], of[i], ob[i], ob[j]]))
            if len(w) > 2: f.append(w); tn.append(lit - .06)
        def fits(h): return all(sum(((a.y > p.y) != (c.y > p.y)) and p.x < (c.x - a.x) * (p.y - a.y) / (c.y - a.y) + a.x for a, c in zip(J, J[1:] + J[:1])) % 2 for p in h) and not any(geometry.intersect_line_line_2d(a, b, c, d) for a, b in zip(h, h[1:] + h[:1]) for c, d in zip(J, J[1:] + J[:1]))
        for m, h in enumerate(H):                 # an opening stays inside the bevelled border
            g = sum(h, Vector((0, 0))) / len(h)
            for _ in range(14):
                if fits(h): break
                h = [g + (p - g) * .9 for p in h]
            H[m] = h
        hf, hb = [], []
        for h in H:
            hf.append([put(p.x, -T(p.x, p.y), p.y) for p in h]); hb.append([put(p.x, T(p.x, p.y), p.y) for p in h]); m = len(h)
            for i in range(m): j = (i + 1) % m; f.append([hf[-1][i], hf[-1][j], hb[-1][j], hb[-1][i]]); tn.append(-.22)
        C = J + [p for h in H for p in h]; E, b = [(i, (i + 1) % n) for i in range(n)], n
        for h in H: E += [(b + i, b + (i + 1) % len(h)) for i in range(len(h))]; b += len(h)
        cf, cb = jf + sum(hf, []), jb + sum(hb, []); r = geometry.delaunay_2d_cdt(C, E, [], 1 if not H else 0, 1e-7); inside = lambda p, poly: sum(((a.y > p.y) != (c.y > p.y)) and p.x < (c.x - a.x) * (p.y - a.y) / (c.y - a.y) + a.x for a, c in zip(poly, poly[1:] + poly[:1])) % 2
        for tri in r[2]:
            c = sum((r[0][i] for i in tri), Vector((0, 0))) / 3
            if not inside(c, J) or any(inside(c, h) for h in H): continue
            o = [r[3][i][0] for i in tri]; f.append([cf[i] for i in o]); tn.append(tone); f.append([cb[i] for i in o[::-1]]); tn.append(tone)
        k.setdefault('smooth', 24); return s.add(v, f, role, tone=tn, **k)

    def box(s, c, h, role='metal', cut=.0, **k):
        x, y, z = c; return s.prism([(z - h[2], h[0], h[1]), (z + h[2], h[0], h[1])], role, cut, **k) if not (x or y) else s._shift(s.prism([(z - h[2], h[0], h[1]), (z + h[2], h[0], h[1])], role, cut, **k), (x, y, 0))
    def _shift(s, p, d): p['v'] = [v + Vector(d) for v in p['v']]; return p
    def rivet(s, x, z, y, r=.006, h=.004, n=5, role='metal', tone=.16):
        """A dome head on both faces, five sides."""
        for sg in (-1, 1): s.loft([[(x + r * math.cos(a), sg * (y - .001), z + r * math.sin(a)) for a in [j / n * 2 * math.pi for j in range(n)]], [(x, sg * (y + h), z)]], role, cap=(False, False), closed=False, tone=tone, smooth=60)['closed'] = False

    def move(s, d, only=None):
        for p in s.parts:
            if not only or p['name'] in only: s._shift(p, d)
    def shield_back(s, drop=('hand_grip',), cx=.09, gap=.106, r=.0165, x_strap=.20):
        """Put the shield on the left arm: upright handle at the origin, face in front (-Y), strap round the forearm.
        gap, strap centre and opening come from the character thread's fit test on both bodies (fist reaches .074, forearm 9 to 10 cm thick)."""
        s.parts = [p for p in s.parts if p['name'] not in drop]; back = max(v.y for p in s.parts for v in p['v'] if -.12 - cx < v.x < .34 - cx and abs(v.z) < .10); s.move((cx, -gap - back, 0)); b = -gap - .003
        s.tube([(0, b, -.078), (0, -.030, -.066), (0, 0, -.052), (0, 0, .052), (0, -.030, .066), (0, b, .078)], [r * .8, r * .9, r, r, r * .9, r * .8], role='wrap', n=6, smooth=60, name='handle', cap=(False, False)); w = .022
        P = [(-.074, b), (-.074, -.045), (-.062, .008), (-.034, .034), (.014, .034), (.042, .008), (.054, -.045), (.054, b)]; t = .0045; c = (-.010, -.025)
        inner = [(z - math.copysign(t, z - c[0]), y if y < -.05 else y - t * max(0, (y - c[1]) / .06)) for z, y in P]
        s.loft([[(x_strap - w, y, z), (x_strap + w, y, z), (x_strap + w, y2, z2), (x_strap - w, y2, z2)] for (z, y), (z2, y2) in zip(P, inner)], role='wrap', smooth=50, name='strap', cap=(False, False))

    # ---- build ---------------------------------------------------------------------------
    def build(s, coll):
        """One object per node ('' is the item): material zones stay as slots, tones in Col, zone in _PART."""
        out = []; bv, bf = [], []
        for p in s.parts:      # 'ghost' parts cast no baked shade: a thin rib over a corner of a plate would darken the whole face
            if not p.get('ghost'): bf += [[len(bv) + i for i in f] for f in p['f']]; bv += p['v']
        tree = BVHTree.FromPolygons(bv, bf); rnd = random.Random(7); lo, hi = min(v.z for v in bv), max(v.z for v in bv)
        dirs = [Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized() for _ in range(28)]; key = Vector((-.42, -.62, .66)).normalized(); s.open = 0
        reach = max(.02, min(.07, (hi - lo) * .07))
        for node in dict.fromkeys(p['node'] for p in s.parts):
            bm = bmesh.new(); lt = bm.faces.layers.float.new('t'); vt = bm.verts.layers.float.new('v'); lr = bm.faces.layers.int.new('r'); la = bm.faces.layers.float.new('a')
            for p in [p for p in s.parts if p['node'] == node]:
                b2 = bmesh.new(); a, b, c, d = b2.faces.layers.float.new('t'), b2.verts.layers.float.new('v'), b2.faces.layers.int.new('r'), b2.faces.layers.float.new('a'); V = [b2.verts.new(v) for v in p['v']]
                for v, x in zip(V, p['vt']): v[b] = x
                for f, x in zip(p['f'], p['tone']):
                    try: g = b2.faces.new([V[i] for i in f])
                    except ValueError: continue
                    g[a] = x; g[c] = p['mat']; g[d] = p['ao']; g.smooth = True
                bmesh.ops.remove_doubles(b2, verts=b2.verts, dist=2e-5); bmesh.ops.dissolve_degenerate(b2, edges=b2.edges, dist=1e-5)
                if p['closed']: bmesh.ops.recalc_face_normals(b2, faces=b2.faces); s.open += sum(1 for e in b2.edges if len(e.link_faces) != 2)
                for e in b2.edges: e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(9) < math.radians(p['smooth'])
                tmp = bpy.data.meshes.new('t'); b2.to_mesh(tmp); b2.free(); bm.from_mesh(tmp); bpy.data.meshes.remove(tmp)
            me = bpy.data.meshes.new(s.id + node); bm.to_mesh(me); bm.free()
            zones = [s.mats[x.value][0] for x in me.attributes['r'].data]; used = [r for r in ROLES if r in zones]
            for r in used: me.materials.append(role_mat(s.family, r))
            for poly, x in zip(me.polygons, zones): poly.material_index = used.index(x)
            col = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); part = me.attributes.new('_PART', 'FLOAT', 'POINT'); cn = me.corner_normals; cache = {}
            for poly in me.polygons:
                r, t0, ka = me.attributes['r'].data[poly.index].value, me.attributes['t'].data[poly.index].value, me.attributes['a'].data[poly.index].value
                for li in poly.loop_indices:
                    vi = me.loops[li].vertex_index; zr, rp, sh = s.mats[r]; co = me.vertices[vi].co; nn = cn[li].vector; kk = (vi, round(nn.x, 1), round(nn.y, 1), round(nn.z, 1))
                    if kk not in cache:
                        o = co + (nn + poly.normal) * .0012; hit = tot = 0
                        for q in dirs:
                            q = q if q.dot(nn) > 0 else -q
                            w = q.dot(nn); tot += w; h = tree.ray_cast(o, q, reach)
                            if h[0] is not None: hit += w * (1 - h[3] / reach * .6)
                        cache[kk] = hit / tot
                    m = Vector((nn.x, -abs(nn.y) * (.5 if zr in ('metal', 'accent') else 1), nn.z)); m.normalize(); v = .27 + sh + t0 + me.attributes['v'].data[vi].value + .40 * m.dot(key) + .10 * ((co.z - lo) / max(1e-6, hi - lo) - .5) - .42 * ka * max(0, cache[kk] - .12)
                    col.data[li].color = (*ramp(rp, v), 1); part.data[vi].value = ROLES.index(zr)
            for nme in 'tvra': me.attributes.remove(me.attributes[nme])
            me.color_attributes.active_color = me.color_attributes['Col']; ob = bpy.data.objects.new(s.id + (('__' + node) if node else ''), me); coll.objects.link(ob); out.append(ob)
        for o in out[1:]: o.parent = out[0]
        for nme, p in s.empties.items():
            e = bpy.data.objects.new(s.id + '.' + nme, None); e.empty_display_size = .03; e.location = p; e.parent = out[0]; e['anchor'] = nme; coll.objects.link(e)
        out[0]['caelmor'] = json.dumps(dict(id=s.id, name=s.name, category=s.cat, family=s.family)); s.obs = out; return out

    def audit(s):
        tris = verts = thin = 0; lo, hi = [9] * 3, [-9] * 3
        for o in s.obs:
            me = o.data; me.calc_loop_triangles(); tris += len(me.loop_triangles); thin += sum(1 for t in me.loop_triangles if t.area < 2e-8); cn = me.corner_normals
            verts += len({(l.vertex_index, *[round(x, 2) for x in cn[i].vector], *[round(x, 2) for x in me.color_attributes['Col'].data[i].color]) for i, l in enumerate(me.loops)})
            for v in me.vertices:
                for i in range(3): lo[i] = min(lo[i], v.co[i]); hi[i] = max(hi[i], v.co[i])
        return dict(id=s.id, name=s.name, category=s.cat, family=s.family, tris=tris, budget=s.budget, gpu_verts=verts, zones=len({p['role'] for p in s.parts}), draw_calls=len(s.obs), open_edges=s.open, sliver_tris=thin,
                    size=[round(b - a, 3) for a, b in zip(lo, hi)], min=[round(x, 3) for x in lo], max=[round(x, 3) for x in hi], anchors={k: [round(x, 3) for x in v] for k, v in s.empties.items()})

    def export(s, path):
        """GLB with one material; +Y up, so Blender Z becomes the haft axis the game expects."""
        bpy.ops.object.select_all(action='DESELECT'); one = one_mat(); keep = []
        for o in s.obs:
            keep.append((o, o.data)); o.data = o.data.copy(); o.data.materials.clear(); o.data.materials.append(one)
            for p in o.data.polygons: p.material_index = 0
        for o in [s.obs[0]] + list(s.obs[0].children): o.select_set(True)
        ren = {o: o.name for o in s.obs[0].children}; loc = s.obs[0].location.copy(); s.obs[0].location = (0, 0, 0)
        for o in ren: o.name = o['anchor'] if 'anchor' in o else o.name.split('__')[-1]
        bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_yup=True, export_animations=False, export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_attributes=True, export_extras=True, export_texcoords=False)
        for o, n in ren.items(): o.name = n
        s.obs[0].location = loc
        for o, m in keep: t = o.data; o.data = m; bpy.data.meshes.remove(t)


def _mat(name):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links.new; b = N['Principled BSDF']; a = N.new('ShaderNodeVertexColor'); a.layer_name = 'Col'; L(a.outputs[0], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = .62; b.inputs['Metallic'].default_value = 0; b.inputs['Specular IOR Level'].default_value = .3; m.use_backface_culling = True; return m
def role_mat(family, role): return _mat(family + ' ' + role)
def one_mat(): return _mat('Caelmor item')
