"""TRIAL, step 1 (Blender, background): temporary UVs and buffers for one benchmark piece, straight from its GLB.
blender -b --factory-startup -P prep_piece.py -- <work folder> <name> <texture size>       reads <work>/<name>.glb, writes <name>.npz and <name>_uv.glb. Throwaway: the source GLB is not changed."""
import bpy, sys, os, math, json, time
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools')); import prep
W, name, S = sys.argv[sys.argv.index('--') + 1:]; W = os.path.abspath(W); S = int(S); t0 = time.time()
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{W}/{name}.glb'); o = bpy.data.objects[name]
for x in list(bpy.data.objects):
    if x is not o: bpy.data.objects.remove(x)
o.parent = None; o.modifiers.clear(); o.vertex_groups.clear(); me = o.data; col = me.color_attributes[0]; fc = [tuple(np.mean([col.data[i].color[:3] for i in p.loop_indices], 0)) for p in me.polygons]
bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=1e-5); bpy.ops.object.mode_set(mode='OBJECT'); me = o.data; print('faces kept', len(me.polygons), 'of', len(fc))
co0 = [tuple(v.co) for v in me.vertices]; comp = prep.components(me); tw, th = prep.unwrap(o, comp, 8 / 2048, S); B, clash = prep.rasterise(o, comp, tw, th)
for lim in (45, 33, 22):
    if clash: tw, th = prep.unwrap(o, comp, 8 / 2048, S, lim); B, clash = prep.rasterise(o, comp, tw, th)
B.update(prep.bake_ao([o], o, tw, th)); me.calc_loop_triangles(); T = np.array([t.vertices[:] for t in me.loop_triangles]); L = np.array([t.loops[:] for t in me.loop_triangles]); co = np.array([v.co[:] for v in me.vertices]); uv = np.array([d.uv[:] for d in me.uv_layers[0].data]); cn = np.array([c.vector[:] for c in me.corner_normals]); pz = np.array([d.value for d in me.attributes['_PART'].data]); C = np.array(comp); col = me.color_attributes[0]
parts = []
for c in range(C.max() + 1):
    f = np.nonzero(C == c)[0]; vs = sorted({v for i in f for v in me.polygons[i].vertices}); p = co[vs]; parts.append(dict(id=c, zone=int(round(np.median(pz[vs]))), col=np.median([col.data[i].color[:3] for k in f for i in me.polygons[k].loop_indices], 0).tolist(), lo=p.min(0).tolist(), hi=p.max(0).tolist(), n=len(f)))
np.savez(f'{W}/{name}.npz', edges=prep.edges(o, comp), info=json.dumps(dict(parts=parts)), T=T, UV=uv[L], CO=co, CN=cn[L], TC=C[[t.polygon_index for t in me.loop_triangles]], **B)
o.data.materials.clear(); bpy.ops.export_scene.gltf(filepath=f'{W}/{name}_uv.glb', export_format='GLB', use_selection=True, export_yup=True, export_attributes=False, export_vertex_color='NONE', export_materials='NONE', export_animations=False)
area = sum(p.area for p in me.polygons); px = (B['tri'] >= 0).sum(); print('PIECE', name, tw, th, 'overlap', clash, 'px/cm', round(math.sqrt(px / (area * 1e4)), 1), 'parts', len(parts), round(time.time() - t0), 's')
for p in parts: print('PART', p['id'], p['zone'], [round(x, 2) for x in p['col']], [round(x, 2) for x in p['lo']], [round(x, 2) for x in p['hi']], p['n'])
