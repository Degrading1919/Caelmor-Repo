# Gray review pictures: front, three-quarter, side, back and black outline of each item.
import bpy, math, os
from mathutils import Vector
VIEWS = dict(front=(0, 0), three=(38, 12), side=(90, 0), back=(180, 0), low=(-35, -12))
def run(items, out, res=1100, colour=False):
    os.makedirs(out, exist_ok=True); S = bpy.context.scene; S.render.engine = 'BLENDER_WORKBENCH'; S.render.film_transparent = False; S.render.image_settings.file_format = 'PNG'; sh = S.display.shading; sh.light = 'STUDIO'; sh.show_cavity = True; sh.cavity_type = 'BOTH'; sh.show_shadows = True; sh.color_type = 'VERTEX' if colour else 'SINGLE'; sh.single_color = (.62, .62, .62); S.display.render_aa = '16'; S.view_settings.view_transform = 'Standard'
    w = bpy.data.worlds.new('w'); w.color = (.09, .085, .1); S.world = w
    cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'; cam = bpy.data.objects.new('c', cd); S.collection.objects.link(cam); S.camera = cam
    for it in items:
        for o in items:
            for x in [o.ob] + [k for k in o.kids if k.type == 'MESH']: x.hide_render = o is not it
        P = [v.co for v in it.ob.data.vertices]; lo = Vector([min(p[i] for p in P) for i in range(3)]); hi = Vector([max(p[i] for p in P) for i in range(3)]); c = (lo + hi) / 2; h = hi.z - lo.z; wide = max(hi.x - lo.x, hi.y - lo.y)
        flat = hi.z - lo.z < .5 * wide
        if flat: h = wide * .72
        S.render.resolution_y = res; S.render.resolution_x = int(res * min(1.2, max(.32, wide / h * 1.12))); cd.ortho_scale = h * 1.05
        if S.render.resolution_x > res: cd.ortho_scale *= S.render.resolution_x / res
        for n, (yaw, pitch) in ({**VIEWS, 'front': (0, 89), 'three': (-40, 32), 'side': (0, 0), 'low': (-140, -20)} if flat else VIEWS).items():      # a crossbow lies down: above, three-quarter, side
            a, b = math.radians(yaw), math.radians(pitch); d = Vector((math.sin(a) * math.cos(b), -math.cos(a) * math.cos(b), math.sin(b))); cam.location = c + d * 4; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); S.render.filepath = os.path.join(out, f'{it.id}_{n}.png'); bpy.ops.render.render(write_still=True)
