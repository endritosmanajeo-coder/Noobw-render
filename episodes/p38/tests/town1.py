import sys, os, time, math; sys.path.insert(0, '/home/claude/bl'); sys.path.insert(0, '/home/claude/p29')
from family import *; import cv2; from mathutils import Matrix, Vector; import air as AI, doubletown as DT
W_ = int(os.environ.get('W', 360)); H_ = W_ * 16 // 9; _s = open('/home/claude/p29/shots.py').read(); SC = reset_scene((W_, H_), int(os.environ.get('SPP', 3))); exec(_s[_s.index("SC.render.resolution_percentage"):_s.index("import bedroom; H = ")]); SC.cycles.max_bounces = 4; SC.render.resolution_x, SC.render.resolution_y, SC.render.resolution_percentage = W_, H_, 100
t0 = time.time(); W = DT.build(); cam = make_cam(); cam.data.clip_end = 1e6
def look(p, t, lens, roll=0.0):
    p, t = Vector(p), Vector(t); cam.location = p; cam.rotation_euler = (t - p).to_track_quat('-Z', 'Y').to_euler(); cam.rotation_euler.rotate_axis('Z', roll); cam.data.lens = lens
V = [((0.4, -31, 1.4), (0, 0, 34), 17, False), ((0, -13, 3.0), (0, 10, 6), 22, False), ((0, 0, 62), (0, 2, 0), 20, False), ((0, -12, 4), (0, 20, 14), 20, True), ((60, -150, 46), (0, 0, 46), 24, False)]; ims = []
for p, t, l, u in V:
    t1 = time.time(); DT.world(W, u); look(p, t, l); bpy.context.view_layer.update(); rgb, dist = AI.grab(SC); C_ = AI.camera(cam, SC); np.savez('/dev/shm/p38/v%d.npz' % len(ims), rgb=rgb, dist=np.asarray(dist), **{k: np.asarray(v) for k, v in C_.items()}); im = DT.haze(rgb, dist, C_); ims.append(DT.grade(im)); print(round(time.time() - t1, 1), 's mean', ims[-1].mean().round(), flush=True)
cv2.imwrite(sys.argv[1], np.hstack(ims), [cv2.IMWRITE_JPEG_QUALITY, 90])
