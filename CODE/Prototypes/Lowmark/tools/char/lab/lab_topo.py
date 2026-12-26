# EXPERIMENT (character rigging lab): close small holes and set level modular cut lines
# on an intact quad mesh. No face is split and nothing is separated: a ring of existing
# edges is found at each cut, its vertices slide along the surface until the ring is
# level, and the ring is stored as a point attribute ("cut_<name>") on the master.
import math, heapq
import numpy as np, bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

# name: (from joint, to joint, search range along that line, radius, middle of the body?)
CUTS = {'neck': ('neck', 'head', .4, .85, .1, True), 'waist': ('hips', 'spine1', .15, .65, .32, True),
        'sleeve': ('upperarm', 'forearm', .42, .72, .13, False), 'forearm': ('forearm', 'hand', .25, .45, .09, False), 'wrist': ('forearm', 'hand', .84, 1.0, .08, False),
        'thigh': ('thigh', 'shin', .45, .75, .17, False), 'shin': ('shin', 'foot', .35, .65, .12, False), 'ankle': ('shin', 'foot', .8, .97, .1, False)}


def close_holes(o, most=8):
    bm = bmesh.new(); bm.from_mesh(o.data); e = [x for x in bm.edges if x.is_boundary]; n0 = len(bm.faces)
    if e: bmesh.ops.holes_fill(bm, edges=e, sides=most)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    left = sum(1 for x in bm.edges if not x.is_manifold); add = len(bm.faces) - n0; bm.to_mesh(o.data); bm.free(); return add, left


def search(bm, ns, Q, ax, R, half):
    """Cheapest closed ring of edges round the axis at Q (or front-to-back half ring on x >= 0)."""
    sec = [v.co - Q for v in bm.verts if abs((v.co - Q).dot(ax)) < .012]; sec = [d - ax * d.dot(ax) for d in sec]; sec = [d for d in sec if d.length < R]
    if sec: Q = Q + sum(sec, Vector()) / len(sec)      # the joint line can run near the skin: use the section's middle
    u = Vector((0, -1, 0)); u = (u - ax * u.dot(ax)).normalized(); w = ax.cross(u); H = {}; An = {}
    for v in bm.verts:
        d = v.co - Q; h = d.dot(ax)
        if abs(h) < .05 and (d - ax * h).length < R and (ns is None or v in ns) and (not half or v.co.x > -1e-4): H[v] = h; An[v] = math.atan2(d.dot(w), d.dot(u))
    mid = [v for v in H if abs(v.co.x) < 1e-4] if half else None; best = None
    starts = sorted((v for v in (mid if half else H) if abs(An[v]) < (.6 if half else .35)), key=lambda v: abs(H[v]))[:3]
    for s in starts:
        dist = {(s, 0): 0}; prev = {}; q = 0; hp = [(0, 0, s, 0)]; end = None
        while hp:
            d, _, v, wn = heapq.heappop(hp)
            if d > dist[(v, wn)]: continue
            if (abs(v.co.x) < 1e-4 and abs(An[v]) > 2.4) if half else (v is s and abs(wn) == 1): end = (v, wn); break
            pe = prev.get((v, wn)); last = bm.edges.get((pe[0], v)) if pe else None
            for e in v.link_edges:
                x = e.other_vert(v)
                if x not in H or half and abs(v.co.x) < 1e-4 and abs(x.co.x) < 1e-4: continue      # never run along the midline
                dn = An[x] - An[v]; wx = 0 if half else wn + (1 if dn < -math.pi else -1 if dn > math.pi else 0)
                if abs(wx) > 1: continue
                corner = .02 if last and set(last.link_faces) & set(e.link_faces) else 0      # two sides of one quad flatten it
                nd = d + e.calc_length() * (1 + 60 * abs(H[x])) + corner
                if nd < dist.get((x, wx), 9e9): dist[(x, wx)] = nd; prev[(x, wx)] = (v, wn); q += 1; heapq.heappush(hp, (nd, q, x, wx))
        if end is None: continue
        p = [end[0]]; k = end
        while k in prev and k != (s, 0): k = prev[k]; p.append(k[0])
        if not half: p = p[:-1]
        cor = sum(1 for i in range(len(p)) if (0 < i < len(p) - 1 or not half) and any(p[i - 1] in f.verts and p[(i + 1) % len(p)] in f.verts for f in p[i].link_faces))
        hs = [H[v] for v in p]; sc = (max(hs) - min(hs)) + .006 * cor
        if best is None or sc < best[0]: best = (sc, [v.index for v in p], max(hs) - min(hs), cor)
    return best


def set_cuts(o, J, log=print):
    """J: left-side and centre joints. Returns the report; edits vertex positions only."""
    me = o.data; bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    surf = BVHTree.FromBMesh(bm); P0 = np.array([v.co for v in bm.verts]); kd = KDTree(len(P0))
    for i, c in enumerate(P0): kd.insert(c, i)
    kd.balance(); mirror = [kd.find((-c[0], c[1], c[2]))[1] for c in P0]
    for i, c in enumerate(P0):                         # exact midline, so half rings meet
        if abs(c[0]) < 1.5e-3 and mirror[i] == i: bm.verts[i].co.x = 0
    rep, rings = {}, {}
    for n, (a, b, lo, hi, R, half) in CUTS.items():
        whole = False; A, B = Vector(J[a]), Vector(J[b]); ax = (B - A); L = ax.length; ax.normalize()
        if n == 'neck': ax = (ax + Vector((0, 0, 1))).normalized()      # between level and square to the neck
        if n == 'waist': ax = Vector((0, 0, 1)); L = B.z - A.z
        got = [(r, t) for t in np.linspace(lo, hi, 13) if (r := search(bm, None, A + ax * L * t, ax, R, half))]
        if not got and half:                           # no clean midline to split on: go all the way round
            half = False; whole = True; got = [(r, t) for t in np.linspace(lo, hi, 13) if (r := search(bm, None, A + ax * L * t, ax, R, False))]
        if not got: rep[n] = None; log('cut', n, 'no ring'); continue
        (sc, ring, spread, cor), t = min(got, key=lambda g: g[0][0]); Q = A + ax * L * t
        h = {i: (bm.verts[i].co - Q).dot(ax) for i in ring}; m = (max(h.values()) + min(h.values())) / 2
        mv = {i: m - x for i, x in h.items()}; front = set(ring); done = set(ring)
        for f in (.55, .25, .1):                       # neighbours follow part of the way
            nx = {}
            for i in front:
                for e in bm.verts[i].link_edges:
                    j = e.other_vert(bm.verts[i]).index
                    if j not in done: nx.setdefault(j, []).append(mv[i])
            for j, x in nx.items(): mv[j] = sum(x) / len(x) * .6
            done |= set(nx); front = set(nx)
        for i, d in mv.items():
            v = bm.verts[i]; c = v.co.copy()
            for _ in range(4):                         # slide on the surface, back to the plane
                c = c + ax * ((m if i in h else (v.co - Q).dot(ax) + d) - (c - Q).dot(ax)); c = surf.find_nearest(c)[0]
            if i in h: c = c + ax * (m - (c - Q).dot(ax))
            if half and abs(v.co.x) < 1e-4: c.x = 0
            v.co = c
        for i in list(mv):
            j = mirror[i]
            if j not in mv and not whole or half and P0[i][0] > 0: bm.verts[j].co = Vector((-bm.verts[i].co.x, bm.verts[i].co.y, bm.verts[i].co.z))
        full = sorted(set(ring) if whole else set(ring) | {mirror[i] for i in ring}); rings[n] = full
        k = len(ring) if not half else len(full); rep[n] = {'verts': k, 'at': round(float(t), 2), 'uneven_before_mm': round(spread * 1000, 1), 'corners': cor}
    thin = lambda f: len(f.verts) == 4 and min(l.calc_angle() for l in f.loops) < math.radians(12)
    now = [v.co.copy() for v in bm.verts]
    for v, c in zip(bm.verts, P0): v.co = c
    fold0 = sum(map(thin, bm.faces))
    for v, c in zip(bm.verts, now): v.co = c
    fold = 0
    for f in bm.faces:
        fold += thin(f)
    P1 = np.array([v.co for v in bm.verts]); off = max((surf.find_nearest(Vector(c))[3] for c in P1), default=0)
    rep['_'] = {'largest_shape_change_mm': round(off * 1000, 2), 'largest_slide_mm': round(float(np.linalg.norm(P1 - P0, axis=1).max()) * 1000, 1), 'moved': int((np.linalg.norm(P1 - P0, axis=1) > 1e-5).sum()), 'thin_quads_before_after': [fold0, fold]}
    bm.to_mesh(me); bm.free()
    for n, r in rings.items():
        at = me.attributes.new('cut_' + n, 'BOOLEAN', 'POINT'); f = np.zeros(len(me.vertices), bool); f[r] = True; at.data.foreach_set('value', f)
    return rep
