import sys, time, math; sys.path.insert(0, '/home/claude/bl')
import bpy, numpy as np, cv2
from mathutils import Vector, Matrix
from family import *
import nighttown as NT, air as AI, field37 as FD
SC = reset_scene((360, 640), 5); H = NT.build(log=False); [setattr(o, 'hide_render', True) for o in SC.objects]; C = make_cam(); C.data.clip_end = 1e6; F = FD.build(H); FD.show(F, True); SC.world = F['world']; A = AI.Air(360, 640); ims = []
def view(p, t, l): C.location = p; C.rotation_euler = (Vector(t) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); C.data.lens = l; bpy.context.view_layer.update()
at = lambda n, x, y, z: (FD.AT[n][0] + x, FD.AT[n][1] + y, z)
for i, (p, t, l, su) in enumerate([(at('gone', 1, -84, 5.2), at('gone', -1.5, 0, 8), 24, (.85, -.35, -.26)), (at('row', -8, -178, 46), at('row', 0, 160, -30), 26, (.85, -.40, -.22)), (at('ring', 10, -300, 290), at('ring', 0, -8, 0), 34, (.85, -.30, -.30)), (at('lake', -50, -330, 120), at('lake', 0, 30, 0), 28, (.80, -.50, -.26)), (at('wall', 20, -186, 8), at('wall', 0, 120, 112), 21, (.86, .34, -.40))]):
    FD.sun(F, su); view(p, t, l); t1 = time.time(); rgb, dist = AI.grab(SC); t2 = time.time(); im = AI.grade(1.35 * FD.haze(rgb, dist, AI.camera(C, SC), sun=[-q for q in su])); print(i, 'render', round(t2 - t1, 1), 'air', round(time.time() - t2, 2), 'mean', im.mean().round(), flush=True); ims.append(im)
cv2.imwrite('/home/claude/p37/build/field3.jpg', np.hstack(ims), [cv2.IMWRITE_JPEG_QUALITY, 88])
