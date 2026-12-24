# armtest.py: only the boy, no town (little memory): does the arm go in front of the body?
import sys, math; sys.path.insert(0, '/home/claude/bl')
from family import *
import cv2; from mathutils import Matrix, Vector
SC = reset_scene((240, 300), 8); import face3d as F3; N = Kid('noob', TN.NOOB, 0.8); F3.upgrade(N); src = open('/home/claude/p37/shots.py').read(); B0 = dict(TN.BODY0); B0.update(TN.Face.D0); yaw_to = lambda dx, dy: math.atan2(dx, -dy)
def seg(t, a, b): return clamp((t - a) / max(1e-6, b - a))
exec(src[src.index("def grab(ch, v"):src.index("def what(p, d):")]); exec(src[src.index("def kid(ch, T, v"):src.index("def look(p, t")])
light('AREA', (-4, 0, 9), 900, size=5, name='a'); w = D.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.4, .45, .5, 1); SC.world = w; cam = make_cam(); RP = (1.6, 8.0); im_ = SC.render.image_settings
q = Vector((RP[0] - .22, RP[1] - .20, 4.0)); obj('rope', cyl_mesh(.27, 12, 16), (1.6, 8.0, 8.1), (0, 0, 0), None, mat('#222222')); out = []
for view in (0, 1):
    for g in (0, .12, .25, .4, .55, .7, .85, 1):
        v = {**B0, **dict(x=.25, y=7.6, ry=yaw_to(.95, -.55), up=.2, yaw=.1)}; grab(N, v, 1.0, g, R=q + Vector((0, -.03, .32)), L=q + Vector((-.02, .04, -.28))); kid(N, 1.0, v); p = Vector((-1.2, 2.2, 3.6)) if view == 0 else Vector((4.6, 3.2, 4.4)); cam.location = p; cam.rotation_euler = (Vector((.5, 7.6, 3.1)) - p).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = 40; f = '/dev/shm/p37/arm.png'; im_.file_format = 'PNG'; SC.render.filepath = f; bpy.ops.render.render(write_still=True); out.append(cv2.imread(f))
cv2.imwrite('/home/claude/p37/build/arm.jpg', np.vstack([np.hstack(out[:8]), np.hstack(out[8:])]))
