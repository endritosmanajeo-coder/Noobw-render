import sys, time, math; sys.path.insert(0, '/home/claude/bl')
import bpy, numpy as np
from mathutils import Vector
import colossus as CO
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3; sc.render.threads_mode = 'AUTO'; sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Punchy'
except Exception as e: print(e)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.05, .075, .10, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .5
def light(p, t, e, c, size): l = bpy.data.lights.new('l', 'AREA'); l.energy = e; l.color = c; l.size = size; o = bpy.data.objects.new('l', l); sc.collection.objects.link(o); o.location = p; o.rotation_euler = (Vector(t) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); return o
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam
def view(p, t, lens): cam.location = p; cam.rotation_euler = (Vector(t) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens
what = sys.argv[1]; out = sys.argv[2]; new = 'new' in sys.argv
m = CO.skin_mat(); tx = CO.eye_tex('/home/claude/p37/build/eye.png')
if what == 'head':
    me = CO.load('head', CO.head, new); o = CO.put('head', me, m); [CO.eyeball(f'e{i}', CO.ER, tx, loc=tuple(e)) for i, e in enumerate(CO.EYE)]
    light((-14, -10, 10), (0, 0, 0), 2600, (.75, .86, 1), 5); light((12, 8, 9), (0, 0, 0), 3600, (.55, .75, 1), 4); light((3, -16, -12), (0, 0, -3), 420, (1, .72, .45), 6); T = (0, -1, -1.2); views = [((0, -34, 0), T, 62), ((-22, -25, 3), T, 62), ((-34, 0, 0), (0, 1.5, -4), 48)]
else:
    me = CO.load('hand', CO.hand, new); o = CO.put('hand', me, m); light((-14, -10, 16), (0, -3, 0), 3000, (.75, .86, 1), 5); light((12, 14, 9), (0, -3, 0), 3600, (.55, .75, 1), 4); light((3, -18, -8), (0, -5, -3), 420, (1, .72, .45), 6); views = [((0, -34, 9), (-.5, -4, -.6), 52), ((-24, -20, 12), (-.5, -3, -.6), 50), ((0, -9, -34), (0, -4, 0), 50)]
sc.render.resolution_x, sc.render.resolution_y = 560, 640
for i, (p, t, l) in enumerate(views): view(p, t, l); sc.render.filepath = f'/home/claude/p37/build/t{i}.png'; t0 = time.time(); bpy.ops.render.render(write_still=True); print('picture', i, round(time.time() - t0, 1), flush=True)
import cv2; cv2.imwrite(out, np.hstack([cv2.imread(f'/home/claude/p37/build/t{i}.png') for i in range(len(views))]), [cv2.IMWRITE_JPEG_QUALITY, 88])
