import sys, time, math; sys.path.insert(0, '/home/claude/bl')
import bpy, numpy as np, cv2
from mathutils import Vector, Matrix
from family import *
import nighttown as NT, air as AI, ropes as RO, face3d as F3
SC = reset_scene((450, 800), 6); H = NT.build(log=False); C = make_cam(); C.data.clip_end = 1e6; N_ = Kid('noob', TN.NOOB, .8); F3.upgrade(N_); t0 = time.time(); R = RO.RopeField(H['ropes']); HR = RO.HeroRope(1.6, 8, 2.1); print('ropes', round(time.time() - t0, 1))
def view(p, t, l): C.location = p; C.rotation_euler = (Vector(t) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); C.data.lens = l; bpy.context.view_layer.update()
N_.pose({**B0, 'x': .75, 'y': 7.1, 'z': 0, 'ry': yaw_to(.8, .9), 'rx': -.12, 'px': -.25}, 1.0); N_.face({**FD0, 'mw': .3, 'mo': .2, 'er': 1.1}, 1.0); N_.reach(1, (1.35, 7.85, 4.1)); N_.reach(-1, (1.5, 7.75, 3.5))
NT.tick(H, 1.0); A = AI.Air(450, 800); ims = []
for i, (p, t, l, T) in enumerate([((-3.8, -5.5, 1.7), (1.4, 12, 9.2), 21, 1.0), ((.2, 3.6, 3.4), (1.5, 8, 4.3), 34, 1.0), ((1.0, 6.75, 4.0), (1.62, 8, 4.2), 30, 1.0)]):
    t1 = time.time(); R.set(T, skip=(0,)); HR.set(T, tight=1, tagyaw=.2); t2 = time.time(); view(p, t, l); rgb, dist = AI.grab(SC); t3 = time.time(); im = AI.grade(A.render(rgb, dist, AI.camera(C, SC), T, lamps=NT.lampdata(H), rain=.5)); print(i, 'ropes', round(t2 - t1, 2), 'render', round(t3 - t2, 1), 'air', round(time.time() - t3, 2), 'mean', im.mean().round(1), flush=True); ims.append(im)
cv2.imwrite('/home/claude/p37/build/rope1.jpg', np.hstack(ims), [cv2.IMWRITE_JPEG_QUALITY, 90])
