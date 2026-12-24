import sys, time, math; sys.path.insert(0, '/home/claude/bl')
import bpy, numpy as np, cv2
from mathutils import Vector, Matrix
from family import *
import nighttown as NT, air as AI
t0 = time.time(); SC = reset_scene((360, 640), 6); SC.render.threads_mode = 'AUTO'; H = NT.build(); print('town', round(time.time() - t0, 1), 's; keys', sorted(k for k in H if isinstance(k, str))[:60]); print('ropes', len(H['ropes']), [tuple(np.round(q, 1)) for q in H['ropes'][:3]]); C = make_cam(); SC.camera = C; C.data.clip_end = 1e5
def view(p, t, l): C.location = p; C.rotation_euler = (Vector(t) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); C.data.lens = l; bpy.context.view_layer.update()
NT.tick(H, 1.0); NT.power(H, 1.0); A = AI.Air(360, 640); ims = []; SC.cycles.samples = 6
for i, (p, t, l, k) in enumerate([((0, -14, 2.6), (0, 60, 34), 24, {}), ((-4, -3, 1.2), (3, 20, 5), 24, {}), ((30, -40, 70), (0, 40, 5), 28, {}), ((6, 16, 3), (-4, -10, 9), 24, {})]):
    view(p, t, l); t1 = time.time(); rgb, dist = AI.grab(SC); t2 = time.time(); im = AI.grade(A.render(rgb, dist, AI.camera(C, SC), 1.0, lamps=NT.lampdata(H), rain=.5, **k)); print(i, 'render', round(t2 - t1, 1), 'air', round(time.time() - t2, 2), 'mean', im.mean().round(1), flush=True); ims.append(im)
cv2.imwrite('/home/claude/p37/build/town1.jpg', np.hstack(ims), [cv2.IMWRITE_JPEG_QUALITY, 90])
