import sys, time, math; sys.path.insert(0, '/home/claude/bl')
exec(open('/home/claude/p37/test1.py').read().split("what = sys.argv[1]")[0])
import cv2, longhair as LH, air as AI
from mathutils import Matrix
sc.cycles.samples = 6; out = sys.argv[1]; F = CO.Face(3, CO.skin_mat()); P, N, V, TF = CO.scalp(9000); t0 = time.time(); M = LH.Mane(P, N, V, TF, part=float(sys.argv[2]) if len(sys.argv) > 2 else .35); print('mane', round(time.time() - t0, 1))
Mh = CO.world((0, 60, 292), rx=float(sys.argv[3]) if len(sys.argv) > 3 else 10, rz=-8, ry=4); F.o.matrix_world = Matrix(Mh.tolist()); t0 = time.time(); M.start(Mh, settle=2.5); print('start', round(time.time() - t0, 1)); M.draw(); F.set(wide=1.2, open=.12); F.pupil(.030)
w.node_tree.nodes['Background'].inputs[0].default_value = (.010, .020, .034, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1.0
def sun(d, e, c, ang=.02): l = bpy.data.lights.new('s', 'SUN'); l.energy = e; l.color = c; l.angle = ang; o = bpy.data.objects.new('s', l); sc.collection.objects.link(o); o.rotation_euler = Vector([-q for q in d]).to_track_quat('-Z', 'Y').to_euler()
sun((-.35, .80, .48), 6.0, (.62, .76, 1.0)); sun((-.80, -.45, .30), 1.7, (.50, .70, 1.0), .25); sun((.25, -.70, -.66), 1.15, (1, .62, .32), .35)
sc.render.resolution_x, sc.render.resolution_y = 450, 800; cam.data.clip_end = 5000; ims = []
for i, (p, t, l) in enumerate([((-34, -230, 238), (0, 40, 272), 50), ((-20, -96, 232), (0, 40, 282), 40), ((10, -52, 262), (2, 36, 284), 40)]):
    view(p, t, l); bpy.context.view_layer.update(); t0 = time.time(); rgb, dist = AI.grab(sc); c = AI.camera(cam, sc); t1 = time.time(); A = AI.Air() if i == 0 else A; im = AI.grade(A.render(rgb, dist, c, 3.0)); print('picture', i, round(t1 - t0, 1), 'air', round(time.time() - t1, 2), flush=True); ims.append(im)
cv2.imwrite(out, np.hstack(ims), [cv2.IMWRITE_JPEG_QUALITY, 90])
