"""Caelmor concept kit: small modeling, painting and rendering helpers for equipment concepts (Blender 5.3, background).

Conventions: metres. Origin = centre of the main grip. +Z runs up the item, cutting edge or striking face to -X, thickness Y.
Outlines are written in centimetres with a tiny path language: M x,z  L x,z ...  C a b end  Q a end.
The look is a painted preview (emission through a palette ramp), not a final texture.
"""
import bpy, bmesh, math, os, json, re
from mathutils import Vector, Matrix
from mathutils.geometry import intersect_line_line_2d
sc = None; M = {}; CUR = None; TAU = 2 * math.pi
DAB = 1.   # brush contrast; large worn plates use less

METALS = {  # shadow, dark, body, light, accent; then grip and haft names
 'copper':      ('#4e2519', '#8f4a2c', '#b8653a', '#eaa878', '#6f9a80', 'rawhide', 'timber'),
 'iron':        ('#211f1f', '#3e3b39', '#55524e', '#a09b94', '#8a5a3c', 'brownleather', 'timber'),
 'steel':       ('#2e343c', '#6a7480', '#929ca5', '#eef3f6', '#2f3a4a', 'navyleather', 'riverash'),
 'cinderbrand': ('#0f0e12', '#201e25', '#302e37', '#8b8896', '#7d3a2c', 'bonehide', 'charwood'),
 'stillsilver': ('#4b7484', '#a9c0c6', '#dce6e6', '#ffffff', '#5fb0a0', 'reed', 'stillwillow'),
 'skirl':       ('#232f47', '#465c80', '#6580a8', '#c3d3ea', '#e6dcc2', 'wool', 'stormwood'),
 'mirewrought': ('#1d1c12', '#383a1e', '#525629', '#c9cb90', '#b85c34', 'peathide', 'bogoak'),
 'ashsteel':    ('#342924', '#6f5e53', '#a08c7c', '#dccdbd', '#e0641e', 'umberleather', 'ventpine'),
 'hollowglass': ('#0b090a', '#1b1719', '#2c2628', '#6b5f62', '#c62f3c', 'charwire', 'glasswood'),
 'deepwrought': ('#2a1c27', '#5b3e50', '#80596f', '#c3a3b6', '#b08a45', 'greyhide', 'deepwrought'),
 'dawnmetal':   ('#8c7040', '#d3b46c', '#efd896', '#fffdf2', '#fffaf0', 'ivory', 'dawnmetal'),
}
RAMPS = {  # grips, woods and small materials: shadow, dark, body, light
 'rawhide': ('#6d5333', '#b08f60', '#d9bf8c', '#f3e3bd'), 'brownleather': ('#24150d', '#4d3020', '#70482f', '#a97a55'),
 'navyleather': ('#10141c', '#222b3a', '#34425a', '#6c7d99'), 'bonehide': ('#5d564b', '#978e7d', '#bdb3a0', '#e6dfd0'),
 'reed': ('#26392a', '#4a6a4b', '#6f9169', '#b1c79c'), 'wool': ('#8f8163', '#cbbf9f', '#e6dcc2', '#f8f3e4'),
 'peathide': ('#17110c', '#30251b', '#4a3a2a', '#7d6850'), 'umberleather': ('#20120c', '#4a2c1e', '#6b4330', '#a37456'),
 'charwire': ('#060506', '#171416', '#2b2629', '#6a6266'), 'greyhide': ('#4a4745', '#7c7874', '#a29d97', '#cfcac3'),
 'ivory': ('#a08c66', '#d8c8a4', '#f0e6cd', '#fffdf5'),
 'timber': ('#3a2415', '#6e4a2c', '#956a42', '#c89e6c'), 'riverash': ('#5a4a34', '#9c8461', '#c2aa82', '#e8d9b8'),
 'charwood': ('#0e0b0b', '#231d1c', '#3a3130', '#6f625e'), 'stillwillow': ('#3d4a40', '#75877a', '#a3b3a0', '#d9e2cf'),
 'stormwood': ('#353d47', '#757f88', '#a3abb0', '#dde3e6'), 'bogoak': ('#0f0c0a', '#29211b', '#41352b', '#75644f'),
 'ventpine': ('#2c1712', '#5b3326', '#80503a', '#b98a66'), 'glasswood': ('#0c0809', '#231a1c', '#3a2d30', '#77646a'),
 'glass': ('#2b070e', '#5c101c', '#8e1c29', '#ee5a4e'), 'glassedge': ('#8d1c2a', '#e05a58', '#ff9a7a', '#ffd9cc'),
 'horn': ('#8a7a58', '#c7b68f', '#e6dcc2', '#fbf7ea'), 'mudstone': ('#3a3029', '#6a594b', '#8d7a68', '#b9a792'),
 'pebble': ('#4c4a48', '#7d7a76', '#a19d97', '#cfcbc4'), 'brass': ('#4c3514', '#86652f', '#b08a45', '#e4c98a'),
 'verdigris': ('#38574a', '#547f69', '#6f9a80', '#a9ccb4'), 'rust': ('#40200f', '#6a3a22', '#8a5a3c', '#b98862'),
 'bogrust': ('#5a2a14', '#94482a', '#b85c34', '#e39a68'), 'brand': ('#2e120d', '#592419', '#7d3a2c', '#a8604f'),
 'riverglass': ('#1f5a52', '#3f8c7f', '#5fb0a0', '#c9efe6'), 'seam': ('#8a3208', '#c44f12', '#e0641e', '#ff9a4a'),
 'ember': ('#7a3a08', '#c96a18', '#e8892c', '#ffd08a'), 'enamel': ('#161c25', '#222b38', '#2f3a4a', '#55657c'),
 'boarhide': ('#2a1a11', '#4e3221', '#6b4630', '#a5764f'), 'homespun': ('#5f5239', '#a39472', '#cbbd9e', '#e9dfc6'),
 'goatleather': ('#4f3a21', '#8d6b40', '#b8935f', '#dfc08e'), 'fleece': ('#8f8266', '#cfc3a6', '#ece2cc', '#fffaf0'), 'ridgewool': ('#342d26', '#665b4f', '#8c7f70', '#bdb1a1'), 'wovenstripe': ('#4a2616', '#7f4629', '#955835', '#b57a50'), 'nightwool': ('#141416', '#27282b', '#3d3f43', '#606368'),
 'ashhound': ('#1b1918', '#393634', '#55524f', '#8d8882'), 'ashfur': ('#1b1918', '#3f3c39', '#6a6662', '#cfc8bd'), 'houndleather': ('#1a1310', '#33261e', '#4b392e', '#7d6555'), 'riverwarden': ('#182a38', '#345168', '#4a6f8c', '#9dbccf'), 'riverdeep': ('#13212c', '#273e50', '#345168', '#6d8fa6'), 'riverdark': ('#10181f', '#1d2a35', '#2c3c49', '#526676'), 'riverlight': ('#4a6f8c', '#7fa3ba', '#9dbccf', '#d5e6ee'), 'reedsash': ('#2f3d26', '#5a7048', '#7f9a68', '#a5ba8c'), 'reedpale': ('#4a6a4b', '#7f9a68', '#a3b98a', '#d5e0bf'), 'reedhide': ('#1d2218', '#38402c', '#525c40', '#87936d'),
 'serpent': ('#0d2225', '#1e4346', '#2c5f60', '#7db0aa'), 'serpentdark': ('#0b1719', '#15292b', '#213d3f', '#4c6f6c'), 'serpentbelly': ('#4f5c4a', '#8b9b80', '#b9c9a8', '#e0ead2'), 'fenhide': ('#17130d', '#2e271c', '#463c2c', '#7a6d54'), 'echohewn': ('#302a42', '#6b5e85', '#9788b0', '#cfc5df'), 'echodark': ('#17141f', '#2a2538', '#3d3650', '#685f80'), 'creamwool': ('#7d7460', '#b9ae95', '#ddd3bb', '#f6f0e0'),
 'fellstag': ('#3a1b0e', '#7a3c1f', '#a9592f', '#d9925f'), 'stagdark': ('#25110a', '#4d2615', '#6e371e', '#a4643f'), 'staglight': ('#a08c6c', '#cdb994', '#e9d9bd', '#fbf3e2'), 'memorywarden': ('#141d13', '#243120', '#33452f', '#869a72'), 'memorylight': ('#1d281a', '#38482f', '#4c5f3f', '#94a87e'), 'memorydark': ('#11160f', '#20271c', '#30392a', '#58644c'), 'ironbloom': ('#6a5c2f', '#948246', '#b7a45e', '#dccd92'),
 'glassworn': ('#3a0a13', '#5c101c', '#8a1d29', '#a83a3a'), 'glassdull': ('#5c101c', '#7d2430', '#9c4446', '#b06a60'),
 'string': ('#6d6250', '#a99b80', '#d1c5aa', '#f3ecdb'), 'innerlight': ('#e9d7a4', '#fff2cc', '#fffaf0', '#ffffff'),
}
WOODS = {'timber', 'riverash', 'charwood', 'stillwillow', 'stormwood', 'bogoak', 'ventpine', 'glasswood'}

def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(((x + .055) / 1.055) ** 2.4 if x > .04045 else x / 12.92 for x in c) + (1,)

def reset():
    global sc
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; M.clear()

def start(name):
    """Begin a new item; every part made after this goes into its own collection."""
    global CUR
    CUR = bpy.data.collections.new(name); sc.collection.children.link(CUR); return CUR

def paint(name):
    """Painted look: form, height, cavity, worn edges and broad brush strokes mapped to a four-value ramp."""
    if name in M: return M[name]
    base = name.split('.')[0]; ramp = METALS[base][:4] if base in METALS else RAMPS[base]
    if name.endswith('.dark') or name.endswith('.dark.g'): ramp = (ramp[0], ramp[0], ramp[1], ramp[1])
    if name.endswith('.edge'): ramp = (ramp[1], ramp[2], ramp[3], ramp[3])
    metal = base in METALS; wood = base in WOODS; accent = name in ('seam', 'ember', 'glassedge', 'innerlight', 'riverglass')
    p = dict(amp=.13, edge=.62, ao=.62, squash=.34, base=.30, light=.50, streak=(2.2, 1, 7.5), scale=3.2) if metal else \
        dict(amp=.34, edge=.22, ao=.6, squash=1, base=.36, light=.42, streak=(34, 34, 1.5), scale=1.5) if wood else \
        dict(amp=.05, edge=.3, ao=.2, squash=.6, base=.5, light=.35, streak=(1, 1, 1), scale=8) if accent else \
        dict(amp=.12, edge=.22, ao=.8, squash=1, base=.40, light=.46, streak=(1, 1, 1), scale=22)
    if base in ('dawnmetal', 'stillsilver'): p.update(amp=.05, base=.36, streak=(1, 1, 2), scale=2)
    if base == 'ashsteel': p.update(amp=.07, light=.62, scale=9, streak=(1, 1, 1))
    if base in ('iron', 'mirewrought', 'copper'): p.update(scale=13 if base != 'copper' else 11, streak=(1, 1, 1), amp=.08 if base != 'copper' else .07)
    if base == 'deepwrought': p.update(amp=.06, light=.6)
    if base in ('linen', 'softhide', 'darkhide', 'mannequin'): p.update(amp=.035, scale=7, base=.30, light=.42)
    if base in ('boarhide', 'homespun', 'mossdye', 'undermoss', 'pondcloth', 'cindercloth', 'poolcloth', 'bogcloth', 'charcloth', 'sootcloth', 'stonecloth', 'duskcloth', 'goatleather', 'fleece', 'ridgewool', 'wovenstripe', 'nightwool', 'ashhound', 'houndleather', 'riverwarden', 'riverdeep', 'riverdark', 'riverlight', 'reedhide', 'reedsash', 'serpentdark', 'serpentbelly', 'fenhide', 'echohewn', 'echodark', 'creamwool', 'ashfur', 'fellstag', 'stagdark', 'memorywarden', 'memorylight', 'memorydark'): p.update(amp=.045, scale=8, base=.32, light=.44)
    if base.startswith('hair'): p.update(amp=.03, scale=30, streak=(1, 1, .3), base=.26, light=.46, edge=.30, ao=.75)
    if base == 'mirewrought': p.update(edge=.80, amp=.045, scale=2.6, patina=.34)      # broad soft shifts that lighten toward the edges
    if base == 'stillsilver' and DAB < 1: p.update(base=.17, light=.56, ao=.95)   # large plates need the blue-gray shadow side
    if base == 'dawnmetal' and DAB < 1: p.update(base=.36, light=.60, amp=.015, ao=.8)   # near-white gold on top, warm shadow below
    if base in ('cinderbrand', 'hollowglass') and DAB < 1: p.update(amp=.07)
    if base == 'deepwrought' and DAB < 1: p.update(base=.21, light=.50, amp=.055, scale=7, edge=.5)   # old stone-like metal, darker and mottled
    if base in ('fellstag', 'memorywarden', 'memorylight') and DAB < 1: p.update(amp=.035, scale=7, base=.24, light=.42)
    if base == 'serpent' and DAB < 1: p.update(amp=.03, scale=6, base=.24, light=.42)
    if base == 'steel': p.update(streak=(9, 1, .8), scale=4, amp=.08)
    if base == 'stormwood': p.update(amp=.07, light=.30, base=.42)
    if base in ('stave_stormwood', 'stave_stillwillow', 'stave_goatwillow'): p.update(amp=.08, light=.36, base=.38)
    if base == 'stave_firstwood': p.update(amp=.03, light=.40, base=.40)
    if name.startswith('glass') and not wood: p.update(squash=.5, edge=.95, base=.14, light=.40, amp=.06, scale=6, streak=(1, 1, 3))
    m = bpy.data.materials.new(name); m.use_nodes = True; T = m.node_tree; N = T.nodes; N.clear(); L = T.links.new
    m.diffuse_color = lin(ramp[2])
    def f(op, a, b=0., c=0.):
        n = N.new('ShaderNodeMath'); n.operation = op
        for i, x in enumerate((a, b, c)):
            if isinstance(x, (int, float)): n.inputs[i].default_value = x
            else: L(x, n.inputs[i])
        return n.outputs[0]
    def dot(a, b):
        n = N.new('ShaderNodeVectorMath'); n.operation = 'DOT_PRODUCT'; L(a, n.inputs[0])
        if isinstance(b, tuple): n.inputs[1].default_value = b
        else: L(b, n.inputs[1])
        return n.outputs['Value']
    geo = N.new('ShaderNodeNewGeometry'); key = Vector((-.45, -.58, .68)).normalized()
    sq = N.new('ShaderNodeVectorMath'); sq.operation = 'MULTIPLY'; L(geo.outputs['Normal'], sq.inputs[0]); sq.inputs[1].default_value = (1, p['squash'], 1)
    nn = N.new('ShaderNodeVectorMath'); nn.operation = 'NORMALIZE'; L(sq.outputs[0], nn.inputs[0]); form = dot(nn.outputs[0], tuple(key))
    ao = N.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = .05; ao.samples = 10
    bv = N.new('ShaderNodeBevel'); bv.inputs['Radius'].default_value = .0040; bv.samples = 8
    wear = f('MINIMUM', f('MULTIPLY', f('SUBTRACT', 1., dot(bv.outputs[0], geo.outputs['True Normal'])), 3.2), 1.)
    pos = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); ga = N.new('ShaderNodeAttribute'); ga.attribute_name = 'grain'   # '.g' woods carry their own grain direction
    L(ga.outputs['Vector'] if '.g' in name else pos.outputs['Object'], mp.inputs[0]); mp.inputs['Scale'].default_value = p['streak']
    if metal: mp.inputs['Rotation'].default_value = (0, .5, 0)
    no = N.new('ShaderNodeTexNoise'); L(mp.outputs[0], no.inputs['Vector']); no.inputs['Scale'].default_value = p['scale']; no.inputs['Detail'].default_value = 1.6; no.inputs['Distortion'].default_value = .35
    # push the noise toward flat brush dabs with soft borders
    dab = N.new('ShaderNodeMapRange'); dab.interpolation_type = 'SMOOTHSTEP'; L(no.outputs[0], dab.inputs[0]); dab.inputs[1].default_value = .36; dab.inputs[2].default_value = .64; dab.inputs[3].default_value = -1; dab.inputs[4].default_value = 1
    att = N.new('ShaderNodeAttribute'); att.attribute_name = 'tone'
    v = f('ADD', p['base'], f('MULTIPLY', form, p['light']))
    v = f('ADD', v, f('MULTIPLY', dab.outputs[0], p['amp'] * DAB))
    v = f('SUBTRACT', v, f('MULTIPLY', f('SUBTRACT', 1., ao.outputs['AO']), p['ao']))
    v = f('ADD', v, f('MULTIPLY', f('MULTIPLY', wear, ao.outputs['AO']), p['edge']))
    if p.get('patina'):
        b2 = N.new('ShaderNodeBevel'); b2.inputs['Radius'].default_value = .020; b2.samples = 12
        v = f('ADD', v, f('MULTIPLY', f('MINIMUM', f('MULTIPLY', f('SUBTRACT', 1., dot(b2.outputs[0], geo.outputs['True Normal'])), 2.2), 1.), p['patina']))
    v = f('ADD', v, att.outputs['Fac'])
    cr = N.new('ShaderNodeValToRGB'); L(v, cr.inputs[0]); e = cr.color_ramp.elements
    while len(e) < 4: e.new(.5)
    for el, q, c in zip(e, (.06, .30, .54, .98), ramp): el.position = q; el.color = lin(c)
    em = N.new('ShaderNodeEmission'); L(cr.outputs[0], em.inputs[0]); o = N.new('ShaderNodeOutputMaterial'); L(em.outputs[0], o.inputs[0])
    M[name] = m; return m

def finish(bm, name, m, sharp=32, tone=None):
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    for fc in bm.faces: fc.smooth = not fc.tag
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(paint(m)); me.set_sharp_from_angle(angle=math.radians(sharp))
    if tone:
        a = me.attributes.new('tone', 'FLOAT', 'POINT')
        for i, v in enumerate(me.vertices): a.data[i].value = tone(v.co)
    o = bpy.data.objects.new(name, me); CUR.objects.link(o); return o

def loft(name, rings, m, sharp=32, closed=False, tone=None):
    bm = bmesh.new(); R = [[bm.verts.new(p) for p in r] for r in rings]; n = len(R[0])
    for a, b in list(zip(R, R[1:])) + ([(R[-1], R[0])] if closed else []):
        for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    if not closed: bm.faces.new(R[0][::-1]); bm.faces.new(R[-1])
    return finish(bm, name, m, sharp, tone)

def bez(P, t):
    P = [Vector(p) for p in P]
    while len(P) > 1: P = [a.lerp(b, t) for a, b in zip(P, P[1:])]
    return P[0]

def path(s, n=7):
    """Path text in centimetres to a list of 2D points in metres."""
    out = []
    for c, a in re.findall(r'([MLCQ])([^MLCQ]*)', s):
        P = [Vector((float(x) / 100, float(y) / 100)) for x, y in re.findall(r'(-?[\d.]+),(-?[\d.]+)', a)]
        if c in 'ML': out += P
        else:
            k = 3 if c == 'C' else 2
            for i in range(0, len(P), k): q = [out[-1]] + P[i:i + k]; out += [bez(q, j / n) for j in range(1, n + 1)]
    if (out[0] - out[-1]).length < 1e-5: out.pop()
    return out

def rounded(P, r, lim=28):
    """Replace hard corners with short arcs so outlines feel cast and ground, not cut from blocks."""
    out = []; n = len(P)
    for i, p in enumerate(P):
        a, b = P[i - 1] - p, P[(i + 1) % n] - p; ang = math.degrees(math.pi - a.angle(b, math.pi)) if a.length and b.length else 0
        if r and lim < ang < 125:
            d = min(r, a.length * .4, b.length * .4); q = [p + a.normalized() * d, p, p + b.normalized() * d]; out += [bez(q, t) for t in (0, .5, 1)]
        else: out.append(p)
    return out

def area(P): return sum(a.x * b.y - b.x * a.y for a, b in zip(P, P[1:] + P[:1])) / 2

def inset(P, bev):
    n = len(P); out = []
    for i, p in enumerate(P):
        a, b = P[i - 1], P[(i + 1) % n]; d1 = (p - a).normalized(); d2 = (b - p).normalized()
        n1, n2 = Vector((-d1.y, d1.x)), Vector((-d2.y, d2.x)); q = n1 + n2
        q = q.normalized() if q.length > 1e-4 else -d1
        s = max(.2, q.dot(n1)); w = bev(p) if callable(bev) else bev; w = w / s
        hit = 9.
        for j in range(n):
            if j == i or j == (i - 1) % n: continue
            x = intersect_line_line_2d(p + q * 1e-5, p + q * 2, P[j], P[(j + 1) % n])
            if x: hit = min(hit, (x - p).length)
        w = min(w, hit * .46)
        if s < .5: w = min(w, .6 * ((a + b) / 2 - p).length + .002)
        out.append(p + q * w)
    # a bevel wider than a corner's radius turns the corner inside out: gather those points into one
    bad = [(out[(i + 1) % n] - out[i]).dot(P[(i + 1) % n] - P[i]) <= 0 for i in range(n)]
    if any(bad) and not all(bad):
        i0 = next(i for i in range(n) if not bad[i]) + 1; run = []
        for k in range(n):
            i = (i0 + k) % n; run.append(i)
            if not bad[i]:
                c = sum((out[j] for j in run), Vector((0, 0))) / len(run)
                for j in run: out[j] = c.copy()
                run = []
    return out

def plate(name, outline, m, th=.012, edge=.0015, bev=.012, y=0, r=.004, n=7, top=None, tone=None, sharp=26):
    """Flat part from an outline: knife or rolled edge, one bevel, then a broad quiet face. th and edge are half thicknesses."""
    P = path(outline, n) if isinstance(outline, str) else [Vector(p) for p in outline]
    if area(P) < 0: P = P[::-1]
    P = rounded(P, r)
    if area(P) < 0: P = P[::-1]
    I = inset(P, bev); h = th if callable(th) else (lambda p: th); e = edge if callable(edge) else (lambda p: edge)
    bm = bmesh.new(); k = len(P)
    rows = [[bm.verts.new((p.x, y + s * z(q), p.y)) for p, q in zip(X, P)] for X, s, z in ((I, -1, h), (P, -1, e), (P, 1, e), (I, 1, h))]
    for A, B in zip(rows, rows[1:]):
        for i in range(k):
            vs = [A[i], A[(i + 1) % k], B[(i + 1) % k], B[i]]
            if len({tuple(v.co) for v in vs}) > 2: bm.faces.new(vs)
    for row in (rows[0], rows[3]): bm.faces.new(row).tag = True   # flat face: keeps the broad plane quiet
    return finish(bm, name, m, sharp, tone)

def cut(o, outline, grow=.006, n=7, depth=.2):
    """Real opening with a chamfered lip."""
    P = path(outline, n) if isinstance(outline, str) else [Vector(p) for p in outline]
    if area(P) < 0: P = P[::-1]
    big = [p - (q - p) for p, q in zip(P, inset(P, grow))]
    ys = [abs(v.co.y) for v in o.data.vertices]; t = max(ys)
    bm = bmesh.new(); R = [[bm.verts.new((p.x, y, p.y)) for p in X] for X, y in ((big, -t - .004), (P, -t * .45), (P, t * .45), (big, t + .004))]; k = len(P)
    for A, B in zip(R, R[1:]):
        for i in range(k): bm.faces.new((A[i], A[(i + 1) % k], B[(i + 1) % k], B[i]))
    bm.faces.new(R[0][::-1]); bm.faces.new(R[-1]); c = finish(bm, 'cutter', o.data.materials[0].name)
    md = o.modifiers.new('cut', 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.object = c; md.solver = 'MANIFOLD'
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me
    bpy.data.objects.remove(c); me.set_sharp_from_angle(angle=math.radians(26)); return o

def decal(name, outline, m, y, th=.0012, n=7, r=0, tone=None):
    """Painted detail shown as a paper-thin shape on both sides: grooves, brands, seams, rust."""
    for s in (-1, 1): plate(name, outline, m, th=th, edge=th * .4, bev=.0012, y=s * y, r=r, n=n, tone=tone)

def stroke(name, P, w, m, y, n=12, taper=True):
    """Painted line along a curve (centimetres), thin at both ends; y may be a function of t."""
    P = [Vector(p) / 100 for p in P]; A, B = [], []
    for i in range(n):
        t = i / (n - 1); c = bez(P, t); d = (bez(P, min(1, t + .01)) - bez(P, max(0, t - .01))).normalized(); q = Vector((-d.y, d.x)) * w / 2 * (max(.12, math.sin(math.pi * t) ** .6) if taper else 1); A.append((c + q, t)); B.append((c - q, t))
    for s in (-1, 1):
        yy = y if callable(y) else (lambda t: y)
        loft(name, [[(a.x, s * (yy(t) - .002), a.y), (a.x, s * (yy(t) + .0009), a.y), (b.x, s * (yy(t) + .0009), b.y), (b.x, s * (yy(t) - .002), b.y)] for (a, t), (b, _) in zip(A, B)], m)

def fin(name, P, up, dn, th, m, k=.45, n=12, ridge=False, e=.0010, cm=True):
    """Curved, tapering blade or horn along a centre curve; up and dn are widths either side, th half thickness."""
    g = lambda q: q if callable(q) else (lambda t: q); up, dn, th = g(up), g(dn), g(th)
    if cm: P = [Vector(p) / 100 for p in P]
    rings = []
    for i in range(n):
        t = i / (n - 1); c = bez(P, t); d = (bez(P, min(1, t + .01)) - bez(P, max(0, t - .01))).normalized(); q = Vector((-d.y, d.x))
        u, w, y = max(up(t), .0008), max(dn(t), .0008), max(th(t), .0009); ee = min(e, y * .7)
        S = [(u, -ee), (0, -y), (-w, -ee), (-w, ee), (0, y), (u, ee)] if ridge else [(u, -ee), (u * k, -y), (-w * k, -y), (-w, -ee), (-w, ee), (-w * k, y), (u * k, y), (u, ee)]
        rings.append([(c.x + q.x * a, b, c.y + q.y * a) for a, b in S])
    return loft(name, rings, m, 24)

def ring(rx, ry, z, x=0, n=12, sq=2., tilt=0, ph=0):
    """Superellipse ring: sq 2 is round, 4 is a soft square."""
    out = []
    for j in range(n):
        a = j / n * TAU + ph; c, s = math.cos(a), math.sin(a)
        X = rx * math.copysign(abs(c) ** (2 / sq), c); Y = ry * math.copysign(abs(s) ** (2 / sq), s); out.append((x + X, Y, z + tilt * X))
    return out

def octa(hx, hy, z, x=0, c=.30, tilt=0):
    k = min(hx, hy) * c; a, b = hx - k, hy - k
    return [(x + u, v, z + tilt * u) for u, v in ((-a, -hy), (a, -hy), (hx, -b), (hx, b), (a, hy), (-a, hy), (-hx, b), (-hx, -b))]

def block(name, st, m, c=.30, x=0, tilt=0, sharp=24):
    """Chamfered solid from stations (z, half x, half y) in centimetres, stacked upward."""
    return loft(name, [octa(a / 100, b / 100, z / 100, x / 100 if not callable(x) else x(z) / 100, c, tilt) for z, a, b in st], m, sharp)

def slab_x(name, st, m, z=0, c=.30, sharp=24, lean=0):
    """Chamfered solid along X from stations (x, half z, half y[, z offset]) in centimetres: faces, necks, polls."""
    rings = []
    for s in st:
        x, a, b = s[:3]; dz = s[3] if len(s) > 3 else 0
        rings.append([(x / 100 + lean * u, v, (z + dz) / 100 + u) for u, v, _ in octa(a / 100, b / 100, 0, 0, c)])
    return loft(name, rings, m, sharp)

def haft(z0, z1, r, wood, bend=0., twist=0., knots=0, taper=.0, straight=(-14, 14), n=40, sides=14, gr=None):
    if twist: n, sides = 64, 24
    """Round-oval shaft with grain along its length. The grip zone stays straight. Returns the centre line x(z in cm)."""
    s1 = straight[1]
    def cx(z): return bend * math.sin(max(0, min(1, (z - s1) / max(1, z1 - s1))) * math.pi) / 100
    rings = []
    for i in range(n):
        t = i / (n - 1); z = z0 + (z1 - z0) * t; R = r / 100 * (1 - taper * t); free = max(0, min(1, (z - s1) / 6)); rr = []
        if gr:   # narrower core under the hand, blending into the full haft
            d = max(straight[0] - z, z - s1, 0) / 3.5; d = min(1, d); R = gr / 100 + (R - gr / 100) * d * d * (3 - 2 * d)
        for j in range(sides):
            a = j / sides * TAU; k = 1.
            if twist: k += free * .13 * max(0, math.cos(a + z * twist)) ** 5
            if knots: k += free * .10 * math.sin(z * .55 + a) * math.sin(z * .23)
            rr.append((cx(z) + R * 1.10 * k * math.cos(a), R * .94 * k * math.sin(a), z / 100))
        rings.append(rr)
    loft('haft', rings, wood, 40, tone=(lambda c: .17 * math.sin(math.atan2(c.y, c.x - cx(c.z * 100)) * 3 + c.z * 100 * twist * 3) + .06 * math.sin(math.atan2(c.y, c.x - cx(c.z * 100)) * 5 + c.z * 100 * twist * 5 + 1)) if twist else None); return cx

def wrap(z0, z1, r, m, pitch=2.2, bulge=.28, style='strap', x=0):
    """One continuous spiral wrap that thins into the shaft at both ends."""
    n = int((z1 - z0) / pitch * 7) + 2; sides = 16; rings = []; T = {}
    for i in range(n):
        z = z0 + (z1 - z0) * i / (n - 1); e = min(1, (z - z0) / 1.1, (z1 - z) / 1.1) ** .5 if z0 < z < z1 else 0; rr = []
        for j in range(sides):
            a = j / sides * TAU; f = ((z - z0) / pitch - a / TAU) % 1
            b = math.sin(math.pi * f) ** .55 if style == 'cord' else (min(1, f / .16) if f < .5 else 1 - .55 * (f - .5) * 2 * .7)
            R = (r * (1.0 + .02) + bulge * (.25 + .75 * b) * e) / 100
            p = (x / 100 + R * 1.10 * math.cos(a), R * .96 * math.sin(a), z / 100); rr.append(p); T[tuple(round(q, 5) for q in p)] = (b - .75) * .38
        rings.append(rr)
    return loft('grip_wrap', rings, m, 50, tone=lambda c: T.get(tuple(round(q, 5) for q in c), 0))

def cord(A, B, m, r=.32, sag=0.):
    a, b = Vector(A) / 100, Vector(B) / 100; d = (b - a).normalized(); u = d.cross(Vector((0, 1, 0))); u = u.normalized() if u.length > .01 else Vector((1, 0, 0)); w = d.cross(u); rr = []
    for f, t in ((.55, 0), (1, .14), (1, .5), (1, .86), (.55, 1)):
        p = a.lerp(b, t) + Vector((0, math.copysign(sag / 100, a.y) * math.sin(math.pi * t), 0)); rr.append([tuple(p + (u * math.cos(q) + w * math.sin(q)) * r / 100 * f) for q in [k * TAU / 8 for k in range(8)]])
    return loft('lacing', rr, m, 60)

def cross_lace(x, z, w, h, y, m, r=.32):
    for s in (-1, 1): cord((x - w, s * y, z - h), (x + w, s * y, z + h), m, r); cord((x - w, s * (y + r * .7), z + h), (x + w, s * (y + r * .7), z - h), m, r)

def rivet(x, z, y, m, r=.85):
    for s in (-1, 1): loft('rivet', [[((x + r * f * math.cos(a)) / 100, s * (y + h) / 100, (z + r * f * math.sin(a)) / 100) for a in [k * TAU / 8 for k in range(8)]] for f, h in ((1.05, -.2), (1, .15), (.62, .5), (.15, .62))], m, 50)

def fit_z(before, z, kx, kz):
    """Scale the parts added since `before` about the haft at height z (cm)."""
    X = Matrix.Translation((0, 0, z / 100)) @ Matrix.Diagonal((kx, kx, kz, 1)) @ Matrix.Translation((0, 0, -z / 100))
    for o in CUR.objects:
        if o not in before: o.data.transform(X)

def tri_count(col):
    n = 0
    for o in col.objects: o.data.calc_loop_triangles(); n += len(o.data.loop_triangles)
    return n

VIEWS = {'side': (0, -1, 0), 'three': (-.68, -.80, .32), 'front': (-1, 0, 0), 'top': (0, -.02, 1), 'game': (-.30, -.80, .53), 'back34': (.68, -.80, .32)}
def render(items, out, ppm=1500, views=('side',), samples=20, pad=.012):
    """Render each item alone on transparent film at a fixed scale. Writes <item>_<view>.png and meta.json with the grip origin in pixels."""
    out = os.path.abspath(out); os.makedirs(out, exist_ok=True); mf = os.path.join(out, 'meta.json'); meta = json.load(open(mf)) if os.path.exists(mf) else {}
    sc.render.engine = 'CYCLES'; sc.cycles.samples = samples; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 0; sc.render.film_transparent = True
    sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.use_persistent_data = True
    cam = bpy.data.objects.get('ConceptCamera')
    if not cam: cam = bpy.data.objects.new('ConceptCamera', bpy.data.cameras.new('ConceptCamera')); sc.collection.objects.link(cam)
    sc.camera = cam; cam.data.type = 'ORTHO'
    for c in sc.collection.children: c.hide_render = True
    for c in items:
        c.hide_render = False
        for v in views:
            p = ppm[v] if isinstance(ppm, dict) else ppm
            d = Vector(VIEWS[v]).normalized(); q = (-d).to_track_quat('-Z', 'Y' if v != 'top' else 'Y'); R = q @ Vector((1, 0, 0)); U = q @ Vector((0, 1, 0))
            pts = [o.matrix_world @ w.co for o in c.objects for w in o.data.vertices]
            us = [w.dot(R) for w in pts]; vs = [w.dot(U) for w in pts]; x0, x1, y0, y1 = min(us) - pad, max(us) + pad, min(vs) - pad, max(vs) + pad
            W, H = max(8, round((x1 - x0) * p)), max(8, round((y1 - y0) * p)); sc.render.resolution_x, sc.render.resolution_y = W, H
            cam.data.ortho_scale = max(W, H) / p; cam.rotation_euler = q.to_euler(); cam.location = R * (x0 + x1) / 2 + U * (y0 + y1) / 2 + d * 5
            sc.render.filepath = os.path.join(out, f'{c.name}_{v}.png'); bpy.ops.render.render(write_still=True)
            meta[f'{c.name}_{v}'] = dict(w=W, h=H, ppm=p, ox=-x0 * p, oy=y1 * p, tris=tri_count(c), size=[round(max(a[i] for a in pts) - min(a[i] for a in pts), 4) for i in range(3)])
        c.hide_render = True
    for c in sc.collection.children: c.hide_render = False
    json.dump(meta, open(mf, 'w'), indent=1)

def save(fp):
    os.makedirs(os.path.dirname(fp), exist_ok=True); bpy.context.preferences.filepaths.save_version = 0
    x = 0
    bpy.ops.wm.save_as_mainfile(filepath=fp, compress=True)
