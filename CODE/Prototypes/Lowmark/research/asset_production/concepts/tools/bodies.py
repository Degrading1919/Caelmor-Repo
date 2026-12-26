"""Fitting bodies for worn concepts. The body files stay on the design PC and are only read here, never saved or committed."""
import os, math
from kit import *
import kit
kit.DAB = .5
LOW = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../'))
RAMPS.update({'woad': ('#1a232c', '#2f4152', '#48627a', '#7f9bb0'), 'mannequin': ('#5f5b57', '#837e78', '#9d9891', '#bab5ae'), 'linen': ('#3b2d20', '#655039', '#86694c', '#b39470'), 'softhide': ('#1d120b', '#3f2819', '#5f3f29', '#91694a'), 'darkhide': ('#150e09', '#2b1e15', '#43301f', '#6c523a')})

class Body:
    """Body mesh plus measuring helpers. Metres; faces -Y; the character's left is +X."""
    def __init__(s, sex):
        fp = f'{LOW}/.work/char/fit/{sex}_fit.blend'
        with bpy.data.libraries.load(fp) as (a, b): b.objects = ['body', 'Armature']
        s.sex = sex; o, arm = b.objects; s.V = [v.co.copy() for v in o.data.vertices]; s.N = [v.normal.copy() for v in o.data.vertices]; s.F = [tuple(p.vertices) for p in o.data.polygons]
        nm = [g.name.replace('mixamorig:', '') for g in o.vertex_groups]
        s.G = [nm[max(v.groups, key=lambda g: g.weight).group] if v.groups else '' for v in o.data.vertices]
        s.B = {q.name.replace('mixamorig:', ''): (q.head_local.copy(), q.tail_local.copy()) for q in arm.data.bones}
        s.H = max(v.z for v in s.V)
    def group(s, *names): return [i for i, g in enumerate(s.G) if any(g.startswith(n) for n in names)]
    def skin(s, name, m, keep=lambda v, g: True, off=0., sharp=80, grow=None):
        """A copy of part of the body, pushed out by off metres: mannequin, cloth and leather layers."""
        K = [keep(v, g) for v, g in zip(s.V, s.G)]; bm = bmesh.new(); M_ = {}
        for f in s.F:
            if all(K[i] for i in f):
                for i in f:
                    if i not in M_: M_[i] = bm.verts.new(s.V[i] + s.N[i] * (off + (grow(s.V[i]) if grow else 0)))
                try: bm.faces.new([M_[i] for i in f])
                except ValueError: pass
        return finish(bm, name, m, sharp)
    def section(s, P0, P1, t, ids, half=.02, side=Vector((1, 0, 0))):
        """Extents of a limb across the axis P0 to P1 at t: centre, side axis, front axis and four radii."""
        A = (P1 - P0).normalized(); C = P0.lerp(P1, t); X = (side - A * side.dot(A)).normalized(); Y = A.cross(X)
        if Y.y > 0: Y = -Y      # Y points to the front
        Q = [s.V[i] - C for i in ids if abs((s.V[i] - C).dot(A)) < half]
        if not Q: return C, X, Y, (.03, .03, .03, .03)
        x = [q.dot(X) for q in Q]; y = [q.dot(Y) for q in Q]; return C, X, Y, (min(x), max(x), min(y), max(y))

def boxy(sec, off, sq=4., n=20, a0=0., a1=TAU, back=None, scale=(1, 1), push=(0, 0)):
    """Superellipse ring round a section: sq 2 is round, 6 nearly square. a0..a1 cuts an open plate."""
    C, X, Y, (x0, x1, y0, y1) = sec; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; rx, ry = (x1 - x0) / 2 * scale[0] + off, (y1 - y0) / 2 * scale[1] + off; full = abs(a1 - a0 - TAU) < 1e-6; out = []
    for j in range(n):
        a = a0 + (a1 - a0) * j / (n if full else n - 1); c, d = math.cos(a), math.sin(a)
        out.append(C + X * (cx + push[0] + rx * math.copysign(abs(c) ** (2 / sq), c)) + Y * (cy + push[1] + ry * math.copysign(abs(d) ** (2 / sq), d)))
    return out

def shell(name, rings, m, th=.006, closed=True, sharp=26, bev=.0022, tone=None):
    """A plate with real thickness from rings of points; closed=False leaves the ring open, as a plate strapped on one side."""
    bm = bmesh.new(); R = [[bm.verts.new(p) for p in r] for r in rings]; n = len(R[0])
    for a, b in zip(R, R[1:]):
        for i in range(n if closed else n - 1): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); c = sum((v.co for v in bm.verts), Vector()) / len(bm.verts); f = max(bm.faces, key=lambda f: f.calc_area())
    if sum((q.calc_center_median() - c).dot(q.normal) * q.calc_area() for q in bm.faces) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    bm.normal_update(); fs = bm.faces[:]; old = {v: v.normal.copy() for v in bm.verts}; g = bmesh.ops.duplicate(bm, geom=fs)
    vm = g['vert_map']; inner = [q for q in g['geom'] if isinstance(q, bmesh.types.BMFace)]
    for v, nn in old.items(): vm[v].co = v.co - nn * th
    bmesh.ops.reverse_faces(bm, faces=inner)
    for e in [e for e in bm.edges if e.is_boundary and e.verts[0] in old]:
        a, b = e.verts; bm.faces.new((a, b, vm[b], vm[a]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if bev:
        E = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(sharp + 6)]; bmesh.ops.bevel(bm, geom=E, offset=bev, segments=1, affect='EDGES', clamp_overlap=True)
    return finish(bm, name, m, sharp, tone)

def stud(P, N_, m, r=.007, h=.0045):
    """Dome rivet at a point with a normal."""
    N_ = N_.normalized(); X = N_.orthogonal().normalized(); Y = N_.cross(X)
    return loft('rivet', [[P + X * (r * f * math.cos(a)) + Y * (r * f * math.sin(a)) + N_ * (h * g) for a in [j * TAU / 9 for j in range(9)]] for f, g in ((1, -.6), (1, .2), (.72, .8), (.2, 1.05))], m, 60)

def slab(name, C, X, Y, outline, m, th=.006, bev=.0025, curve=0., r=.002):
    """Flat plate in the plane X (right), Y (up) at C, outline in cm; curve bends it back at the sides."""
    X, Y = Vector(X).normalized(), Vector(Y).normalized(); Z = X.cross(Y); o = plate(name, outline, m, th=th, edge=max(.0008, th - bev), bev=bev, r=r)
    for v in o.data.vertices:
        x, y, z = v.co.x, v.co.z, -v.co.y; v.co = Vector(C) + X * x + Y * y + Z * (z - curve * x * x)
    o.data.update(); return o
