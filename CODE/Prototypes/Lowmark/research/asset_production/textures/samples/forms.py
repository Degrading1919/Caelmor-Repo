"""Material samples, step 1 (Blender, background): small armour-like forms, UVs and per-texel buffers.

blender -b --factory-startup -P forms.py -- <work folder> <texel density, px per cm> [names]
Each form is built from separate plates. Every plate carries `flow`: metres across from its centre line, metres down from its top. The painter works in that space.
These are test forms for the texture method, not armour models.
"""
import bpy, sys, os, math, json
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools'))
import prep
A = sys.argv[sys.argv.index('--') + 1:]; W = os.path.abspath(A[0]); DENS = float(A[1]); os.makedirs(W, exist_ok=True); pi = math.pi


class Form:
    def __init__(s): s.V, s.F, s.flow, s.part, s.info = [], [], [], [], []
    def plate(s, name, zone, fn, nu, nv, w, h, thick=.004, cut=None):
        """fn(a, b) -> point; a across -1..1, b down 0..1. w(b), h: real width and height, for flow. A closed slab with a rim."""
        p = len(s.info); base = len(s.V); a = np.linspace(-1, 1, nu); b = np.linspace(0, 1, nv); g = np.array([[fn(x, y) for x in a] for y in b], float)
        du = np.gradient(g, axis=1); dv = np.gradient(g, axis=0); n = np.cross(dv, du); n /= np.linalg.norm(n, axis=2, keepdims=True).clip(1e-9); wd = np.array([np.linalg.norm(np.diff(r, axis=0), axis=1).sum() for r in g]); ht = np.linalg.norm(np.diff(g[:, nu // 2], axis=0), axis=1).sum()
        for side in (g, g - n * thick):
            for j in range(nv):
                for i in range(nu): s.V.append(side[j, i]); s.flow.append((a[i] * wd[j] / 2, b[j] * ht)); s.part.append(p)
        I = lambda k, j, i: base + k * nu * nv + j * nu + i
        for j in range(nv - 1):
            for i in range(nu - 1): s.F.append((I(0, j, i), I(0, j + 1, i), I(0, j + 1, i + 1), I(0, j, i + 1))); s.F.append((I(1, j, i), I(1, j, i + 1), I(1, j + 1, i + 1), I(1, j + 1, i)))
        ring = [(0, i) for i in range(nu)] + [(j, nu - 1) for j in range(1, nv)] + [(nv - 1, i) for i in range(nu - 2, -1, -1)] + [(j, 0) for j in range(nv - 2, 0, -1)]
        for q, r in zip(ring, ring[1:] + ring[:1]): s.F.append((I(0, *q), I(0, *r), I(1, *r), I(1, *q)))
        s.info.append(dict(name=name, zone=zone, h=ht, w=float(wd.max())))
    def tube(s, name, zone, fn, nu, nv):
        """Closed round part; fn(angle, b)."""
        p = len(s.info); base = len(s.V); g = np.array([[fn(2 * pi * i / nu, j / (nv - 1)) for i in range(nu)] for j in range(nv)], float); ht = np.linalg.norm(np.diff(g.mean(1), axis=0), axis=1).sum(); R = np.linalg.norm(g - g.mean(1, keepdims=True), axis=2).mean()
        for j in range(nv):
            for i in range(nu): t = 2 * pi * i / nu; t = t - 2 * pi if t > pi else t; s.V.append(g[j, i]); s.flow.append((t * R, j / (nv - 1) * ht)); s.part.append(p)
        for j in range(nv - 1):
            for i in range(nu): k = (i + 1) % nu; s.F.append((base + j * nu + i, base + (j + 1) * nu + i, base + (j + 1) * nu + k, base + j * nu + k))
        s.F.append(tuple(base + i for i in range(nu))); s.F.append(tuple(base + (nv - 1) * nu + i for i in range(nu - 1, -1, -1))); s.info.append(dict(name=name, zone=zone, h=ht, w=2 * pi * R, round=True))


def wrap(R, dy, z0, z1, half, bulge=0., point=0., ridge=0., flare=0., lift=0.):
    """A curved plate hung round a vertical axis: pointed lower edge, centre ridge, flare toward the bottom. Front is -Y."""
    def f(a, b):
        t = a * half; r = R + bulge * math.sin(pi * min(1, b * 1.05)) + flare * b * b + ridge * max(0, 1 - abs(a) * 7) + lift
        return (r * math.sin(t), dy - r * math.cos(t) * .82, z0 + (z1 - z0) * b - point * (1 - abs(a)) * b)
    return f


def steel():
    s = Form(); s.plate('breast', 0, wrap(.150, 0, .44, .21, 1.25, .022, .030, .012), 33, 14, None, None, .006); s.plate('collar', 0, wrap(.135, 0, .475, .43, 1.3, 0, .012, .004, .022), 25, 4, None, None, .006)
    for k in range(3): s.plate(f'fauld{k}', 0, wrap(.146 + .012 * k, 0, .235 - .052 * k, .165 - .052 * k, 1.3, 0, .016, .006, .020), 25, 6, None, None, .005)
    s.plate('belt', 2, wrap(.176, 0, .238, .208, 1.33, 0, 0), 25, 3, None, None, .005)
    for k in range(3):      # shoulder lames, off to one side
        def lame(a, b, k=k): t = a * 1.25; r = .083 - .004 * k + .016 * b; e = .25 + .42 * k + .52 * b; return (.25 + r * math.sin(e) * math.sin(t) * 1.05, -r * math.sin(e) * math.cos(t) * 1.05, .40 + r * math.cos(e) * 1.05 - .022 * k)
        s.plate(f'lame{k}', 0, lame, 17, 7, None, None, .005)
    return s
def mail():
    s = Form(); s.tube('sleeve', 0, lambda t, b: ((.066 + .010 * math.sin(pi * b * .9) - .012 * b + .0035 * math.sin(b * 19)) * math.sin(t), -(.066 + .010 * math.sin(pi * b * .9) - .012 * b + .0035 * math.sin(b * 19)) * math.cos(t) - .05 * b * b, .44 - .40 * b), 24, 22); return s
def leather():
    s = Form(); s.tube('glove', 1, lambda t, b: ((.036 + .004 * math.sin(b * 5)) * math.sin(t), -(.036 + .004 * math.sin(b * 5)) * math.cos(t), .46 - .42 * b), 16, 8)
    s.plate('bracer', 2, lambda a, b: ((.052 - .010 * b + .007 * (1 - b) ** 3) * math.sin(a * 2.6), -(.052 - .010 * b + .007 * (1 - b) ** 3) * math.cos(a * 2.6), .42 - .26 * b + .035 * (1 - abs(a)) * (1 - b)), 25, 10, None, None, .004)
    for k, z in enumerate((.345, .235)): s.plate(f'strap{k}', 1, lambda a, b, z=z: ((.0535 - .038 * (.42 - z)) * math.sin(a * 2.9), -(.0535 - .038 * (.42 - z)) * math.cos(a * 2.9), z - .022 * b), 25, 3, None, None, .003)
    for k, z in enumerate((.345, .235)): s.plate(f'buckle{k}', 0, lambda a, b, z=z: (a * .015, -(.0595 - .038 * (.42 - z)) - .002, z + .004 - .030 * b), 3, 3, None, None, .004)
    return s
def leaf(cx, cy, cz, yaw, w, L, tilt=.35, bend=.25, side=0.):
    """One overlapping scale: narrow root, broad middle, pointed tip, gently cupped."""
    def f(a, b):
        prof = max(.02, math.sin(pi * min(1, .20 + .80 * b)) ** .72) if b > .38 else .62 + .38 * math.sin(pi / 2 * b / .38); x = a * w / 2 * prof; y = -(.018 * (1 - (a * prof) ** 2)) - L * math.sin(tilt) * b * (1 - bend * b); z = -L * b * math.cos(tilt) + side * b * 0
        c, s = math.cos(side * b), math.sin(side * b); x, z = c * x - s * z * .35, z; q, r = math.cos(yaw), math.sin(yaw); return (cx + q * x - r * y, cy + r * x + q * y, cz + z)
    return f
def serpent():
    s = Form(); s.tube('under', 2, lambda t, b: ((.112 + .03 * b) * math.sin(t), -(.112 + .03 * b) * .85 * math.cos(t) + .02, .46 - .36 * b), 24, 6)
    for row, (z, n, r) in enumerate(((.255, 5, .150), (.345, 6, .136), (.455, 5, .118))):
        for k in range(n): t = (k - (n - 1) / 2) * (2.5 / n); s.plate(f'scale{row}_{k}', 0, leaf(r * math.sin(t), -r * .85 * math.cos(t) + .02 + .006 * (k % 2), z, t, .118, .165, .22 + .10 * (row == 0), .3, .25), 9, 10, None, None, .004)
    s.plate('strap', 1, wrap(.170, .02, .165, .140, 1.4), 25, 3, None, None, .004); return s
def cloth():
    s = Form(); amp = lambda b: .004 + .019 * b
    def skirt(c0, c1, r0, r1, folds, ph, z1, dy=0.): return lambda a, b: (lambda t, r: (r * math.sin(t), -r * .85 * math.cos(t) + dy, .47 - (.47 - z1) * b))(c0 + (c1 - c0) * (a + 1) / 2, r0 + (r1 - r0) * b + amp(b) * math.sin(folds * (c0 + (c1 - c0) * (a + 1) / 2) + ph) + .35 * amp(b) * math.sin(folds * 2.3 * (c0 + (c1 - c0) * (a + 1) / 2) + ph * 2))
    s.plate('under', 1, skirt(-.62, .62, .098, .150, 17, .6, .03), 49, 12, None, None, .004); s.plate('left', 0, skirt(-1.7, -.30, .106, .176, 9, .0, .02), 45, 14, None, None, .004); s.plate('right', 0, skirt(.30, 1.7, .106, .176, 9, 1.4, .02), 45, 14, None, None, .004)
    s.plate('tabard', 3, lambda a, b: (a * (.040 + .010 * b), -.112 - .070 * b - .006 * math.sin(pi * (a + 1) / 2), .47 - .30 * b - .030 * (1 - abs(a)) * b), 13, 8, None, None, .004); s.plate('sash', 3, wrap(.122, 0, .490, .455, 1.72), 25, 3, None, None, .006); return s


def build(name, s):
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in s.V], [], s.F); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    q = me.attributes.new('_PART', 'FLOAT', 'POINT'); q.data.foreach_set('value', [float(s.info[p]['zone']) for p in s.part]); [setattr(p, 'use_smooth', True) for p in me.polygons]
    bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT'); me.set_sharp_from_angle(angle=math.radians(38)); return o


for name in (A[2].split(',') if len(A) > 2 else ('steel', 'mail', 'leather', 'serpent', 'cloth')):
    s = globals()[name](); o = build(name, s); me = o.data; comp = [s.part[p.vertices[0]] for p in me.polygons]; area = sum(p.area for p in me.polygons); S = 2048
    tw, th = prep.unwrap(o, prep.components(me), 8 / 2048, S); B, clash = prep.rasterise(o, comp, tw, th); me.calc_loop_triangles()
    T = np.array([t.vertices[:] for t in me.loop_triangles]); co = np.array([v.co[:] for v in me.vertices]); fl = np.array(s.flow); m = B['tri'] >= 0; t = T[B['tri'][m]]; a, b, c = (co[t[:, k]] for k in range(3)); P = B['P'][m]; n = np.cross(b - a, c - a); d = (n * n).sum(1).clip(1e-18); w1 = (np.cross(P - a, c - a) * n).sum(1) / d; w2 = (np.cross(b - a, P - a) * n).sum(1) / d; U = np.zeros((*m.shape, 2), np.float32)
    f0, f1, f2 = (fl[t[:, k]].copy() for k in range(3)); r = np.array([s.info[p]['w'] if s.info[p].get('round') else 0 for p in s.part])[t[:, 0]]
    for f in (f1, f2): d0 = f[:, 0] - f0[:, 0]; f[:, 0] -= np.where(r > 0, np.round(d0 / np.where(r > 0, r, 1)) * r, 0)
    U[m] = f0 * (1 - w1 - w2)[:, None] + f1 * w1[:, None] + f2 * w2[:, None]
    B.update(prep.bake_ao([o], o, tw, th)); uv = np.array([d.uv[:] for d in me.uv_layers[0].data]) * (tw, th); q = np.array([t.loops[:] for t in me.loop_triangles]); e1, e2 = uv[q[:, 1]] - uv[q[:, 0]], uv[q[:, 2]] - uv[q[:, 0]]; px = np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]).sum() / 2; den = math.sqrt(px / (area * 1e4))
    np.savez(f'{W}/{name}.npz', flow=U, edges=prep.edges(o, comp), info=json.dumps(dict(parts=s.info, density=den)), **B)
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.ops.export_scene.gltf(filepath=f'{W}/{name}.glb', export_format='GLB', use_selection=True, export_yup=True, export_tangents=False, export_attributes=True, export_materials='NONE')
    print('FORM', name, 'tris', len(T), 'size', tw, th, 'px/cm', round(den, 1), 'overlap', clash)
