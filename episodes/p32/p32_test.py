import sys, os, time; sys.path.insert(0, '/home/claude/bl'); t0 = time.time()
from studio import *; import studio, bpy, math; from mathutils import Vector
SC = reset_scene(tuple(int(q) for q in os.environ.get('RES','360,640').split(',')), int(os.environ.get('SPP','4'))); SC.render.resolution_percentage = 100; SC.view_settings.view_transform = 'Khronos PBR Neutral' if 'Khronos PBR Neutral' in [i.identifier for i in SC.view_settings.bl_rna.properties['view_transform'].enum_items] else SC.view_settings.view_transform
import bigtown as BT; H = BT.build(); print('built', round(time.time() - t0, 1), 'objects', len(bpy.data.objects), 'faces', sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'))
cd = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', cd); SC.collection.objects.link(cam); SC.camera = cam; cd.sensor_fit = 'HORIZONTAL'; cd.sensor_width = 20.25; cd.clip_end = 2000
SC.render.image_settings.file_format = 'JPEG'; SC.render.image_settings.quality = 92
def shot(name, p, l, lens, md='day'):
    BT.mood(H, md); BT.lamps(H, 1.0 if md in ('dusk', 'night') else 0); BT.windows(H, 1.0 if md in ('dusk', 'night') else .12); cam.location = p; cam.rotation_euler = (Vector(l) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); cd.lens = lens; t = time.time(); SC.render.filepath = f'/home/claude/p32_{name}.jpg'; bpy.ops.render.render(write_still=True); print(name, round(time.time() - t, 1), 's', flush=True)
for a in sys.argv[1:]: n, p, l, f, md = a.split(':'); shot(n, [float(q) for q in p.split(',')], [float(q) for q in l.split(',')], float(f), md)
