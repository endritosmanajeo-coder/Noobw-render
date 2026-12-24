import sys, time, math; sys.path.insert(0, '/home/claude/bl')
import bpy, numpy as np, cv2
from mathutils import Vector, Matrix
from family import *
import colossus as CO, story37 as ST, townsfolk as TF, face3d as F3
SC = reset_scene((360, 520), 8); SC.render.image_settings.file_format = 'PNG'; SC.render.use_file_extension = False; C = make_cam(); C.data.clip_end = 1e5; t0 = time.time(); L = ST.Lulu(); print('lulu', round(time.time() - t0, 1)); FT = ST.Foot(CO.skin_mat('footskin', s=1.0), 3); print('foot', FT.V.min(0), FT.V.max(0), round(time.time() - t0, 1)); FT.pose(CO.world((60, 0, 0), k=1.0)); T = ST.Tram(); T.e.location = (-60, 0, 0); S = ST.sole_map(); print('sole', S[0].shape, S[0].max(), S[1:]); cv2.imwrite('/dev/shm/p37/sole.png', S[0] * 255)
B = TF.people('baker'); B = B['baker'] if isinstance(B, dict) else B; F3.upgrade(B); w = bpy.data.worlds.new('w'); SC.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.10, .13, .18, 1); B0 = {**TN.BODY0, **TN.Face.D0}
def view(p, t, l): C.location = p; C.rotation_euler = (Vector(t) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); C.data.lens = l
def kid(ch, T, v): q = {**B0, **v}; ch.pose(q, T); ch.fc.draw(q, T)
def L_(p, t, e, s_, c=(1, 1, 1)): o = light('AREA', p, e, c, s_); o.rotation_euler = (Vector(t) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); return o
L_((-4, -6, 7), (0, 0, 2), 900, 3); L_((5, 4, 6), (0, 0, 2), 900, 2, (.7, .8, 1)); L_((40, -25, 25), (60, -5, 2), 14000, 10); L_((75, 10, 20), (60, -5, 2), 12000, 8, (.7, .8, 1)); L_((60, -8, -25), (60, -5, 0), 6000, 10); L_((-80, -40, 30), (-60, 0, 4), 30000, 12); ims = []
def snap(n): SC.render.filepath = f'/dev/shm/p37/{n}.png'; bpy.ops.render.render(write_still=True); ims.append(cv2.imread(f'/dev/shm/p37/{n}.png'))
kid(B, 1, dict(x=9, y=0)); kid(L.c, 1, dict(w=1.0)); L.hair(0, 1.0); view((0, -7, 2.0), (0, 0, 1.3), 40); snap('l0'); L.hair(1, 1.0); kid(L.c, 1, dict(w=1.1, es=1.1, o=.35, mc=1, by=.6)); snap('l1'); view((9, -11, 3), (9, 0, 2.4), 45); snap('b'); view((60, -14, -13), (60, -5, 1), 45); snap('f0'); view((40, -22, 9), (60, -4, 2), 45); snap('f1'); view((-90, -34, 12), (-60, 0, 4), 45); snap('tr')
cv2.imwrite('/home/claude/p37/build/people1.jpg', np.hstack(ims), [cv2.IMWRITE_JPEG_QUALITY, 88])
