import sys, math, numpy as np, bpy, cv2, os, time
sys.path.insert(0, '/home/claude/bl'); bpy.ops.wm.read_factory_settings(use_empty=True)
from mathutils import Vector, Matrix
import flesh as FL, teller as TR
SC = bpy.context.scene; SC.render.engine = 'CYCLES'; SC.cycles.samples = int(os.environ.get('SPP', 6)); SC.cycles.use_denoising = True; SC.render.resolution_x, SC.render.resolution_y = 450, 640; SC.view_settings.view_transform = 'AgX'; SC.view_settings.look = 'AgX - Medium High Contrast'
W = bpy.data.worlds.new('w'); SC.world = W; W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (.0015, .003, .008, 1)
def lamp(loc, e, s, to, col, kind='AREA', ang=30): l = bpy.data.lights.new('l', kind); l.energy = e; l.color = col; (setattr(l, 'size', s) if kind == 'AREA' else (setattr(l, 'shadow_soft_size', s), setattr(l, 'spot_size', math.radians(ang)), setattr(l, 'spot_blend', .7))); o = bpy.data.objects.new('l', l); SC.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(to) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); SC.collection.objects.link(cam); SC.camera = cam; cam.data.lens = 40
lamp((1.0, -11, -15), 5200, .6, (0, -2.5, -2), (1.0, .88, .70)); lamp((-14, 9, 8), 1500, 4, (0, 0, 0), (.40, .60, 1.0)); lamp((3, -18, 4), 160, 6, (0, 0, 0), (.6, .7, 1.0))
G = TR.Teller(int(os.environ.get('LV', 2))); print('mouth', G.h.mz, G.h.cw, 'eye', G.h.eyes0[1], 'inner', G.i.mz)
def cam_(c, t): cam.location = c; cam.rotation_euler = (Vector(t) - Vector(c)).to_track_quat('-Z', 'Y').to_euler()
exec(open('/home/claude/p58/face58_list.py').read())
