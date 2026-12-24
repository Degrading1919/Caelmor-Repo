# Character pipeline: a held item (Tripo or hand-made GLB) into kit/items/<id>.glb.
#   blender -b --factory-startup -P tools/char/import_item.py -- <src.glb> --id crew_hatchet [--tex 512]
# The source keeps its geometry, origin and axes (convention: origin at the grip,
# haft or blade along +Y, edge facing -X; core/wield.js turns it into the hand's
# grip frame). Textures are scaled down to --tex and the file is meshopt-compressed.
import bpy, sys, os, argparse
argv = sys.argv[sys.argv.index('--') + 1:]
ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('--id', required=True); ap.add_argument('--tex', type=int, default=512)
A = ap.parse_args(argv)
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
OUT = os.path.join(ROOT, 'kit', 'items', A.id + '.glb')
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.abspath(A.src))
for im in bpy.data.images:
    if max(im.size) > A.tex: im.scale(A.tex, A.tex)
meshes = [o for o in bpy.data.objects if o.type == 'MESH']
for o in meshes: o.name = A.id
lo = [min((o.matrix_world @ v.co)[i] for o in meshes for v in o.data.vertices) for i in range(3)]
hi = [max((o.matrix_world @ v.co)[i] for o in meshes for v in o.data.vertices) for i in range(3)]
print('[import_item] bounds (Blender, Z up)', [round(x, 3) for x in lo], [round(x, 3) for x in hi], 'tris', sum(len(p.vertices) - 2 for o in meshes for p in o.data.polygons))
os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_yup=True, export_image_format='JPEG', export_image_quality=85,
                          export_meshopt_compression_enable=True, export_animations=False)
print('[import_item] wrote', OUT, os.path.getsize(OUT))
