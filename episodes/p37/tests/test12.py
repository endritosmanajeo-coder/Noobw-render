import sys, time, math; sys.path.insert(0, '/home/claude/bl')
exec(open('/home/claude/p37/test1.py').read().split("what = sys.argv[1]")[0])
import cv2, longhair as LH, air as AI, nightsky as NS
from mathutils import Matrix
out = sys.argv[1]; pick = sys.argv[2] if len(sys.argv) > 2 else '012'; sc.cycles.samples = int(sys.argv[3]) if len(sys.argv) > 3 else 6; big = len(sys.argv) > 4
F = CO.Face(3, CO.skin_mat()); P, N, V, TF = CO.scalp(9000); M = LH.Mane(P, N, V, TF, part=.62); S = NS.Sky(d=(.20, .90, .16), size=8.5); sc.world = S.world
Mh = CO.world((0, 60, 292), rx=9, rz=-6, ry=4); F.o.matrix_world = Matrix(Mh.tolist()); M.start(Mh, settle=2.5); M.draw(); F.set(wide=1.35, open=.04, wide_mouth=.45, smile=.3); F.pupil(.030); F.look(.10, .06)
def sun(d, e, c, ang=.02): l = bpy.data.lights.new('s', 'SUN'); l.energy = e; l.color = c; l.angle = ang; o = bpy.data.objects.new('s', l); sc.collection.objects.link(o); o.rotation_euler = Vector([-q for q in d]).to_track_quat('-Z', 'Y').to_euler()
sun((.35, .85, .42), 9.0, (.62, .76, 1.0)); sun((-.75, -.50, .42), 3.4, (.62, .78, 1.0), .25); sun((.45, -.62, -.60), .40, (1, .66, .42), .35)
fc = bpy.data.collections.new('faceonly'); [fc.objects.link(o) for o in [F.o] + F.eyes + [q[0] for q in F.teeth]]
def spot(p, t, e, c, size): o = light(p, t, e, c, size); o.light_linking.receiver_collection = fc; return o
spot((-60, -120, 330), (0, 30, 285), 5.2e6, (.70, .86, 1.0), 45); spot((90, -60, 250), (0, 30, 280), 1.3e6, (.50, .72, 1.0), 40)
for e in F.eyes: e.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .16
cam.data.clip_end = 1e6; ims = []; sc.render.resolution_x, sc.render.resolution_y = (720, 1280) if big else (450, 800); A = AI.Air()
for i, (p, t, l) in enumerate([((-30, -215, 246), (2, 40, 278), 46), ((-26, -96, 246), (0, 40, 285), 38), ((8, -50, 268), (4, 36, 285), 40)]):
    if str(i) not in pick: continue
    view(p, t, l); S.at(p); bpy.context.view_layer.update(); t0 = time.time(); rgb, dist = AI.grab(sc); c = AI.camera(cam, sc); t1 = time.time(); im = AI.grade(A.render(rgb, dist, c, 3.0, moon=tuple(S.d), moonc=(.85, 1.05, 1.4)), bloom=.12); print('picture', i, round(t1 - t0, 1), 'air', round(time.time() - t1, 2), 'bright', im.mean().round(1), flush=True); ims.append(im)
cv2.imwrite(out, np.hstack(ims), [cv2.IMWRITE_JPEG_QUALITY, 92])
