import sys, os, math; sys.path[:0] = ['/home/claude/bl', '/home/claude/p29']; import numpy as np, bpy, time
from studio import *; import studio; from mathutils import Vector
_s = open('/home/claude/p29/shots.py').read(); W_, H_ = 720, 1280; t0 = time.time(); SC = reset_scene((W_, H_), int(os.environ.get('SPP', 2))); exec(_s[_s.index("SC.render.resolution_percentage"):_s.index("import bedroom; H = ")])
import kevin as KV; kind = os.environ.get('KIND', 'kevin'); K = KV.Mountain(kind); print('made in', round(time.time() - t0, 1)); K.place((0, 0, 0), 1.0); K.show(True); cam = make_cam()
w = D.worlds.new('w'); SC.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (*lin('#22408f'), 1); w.node_tree.nodes['Background'].inputs[1].default_value = .55
def spot(p, to, e, c, size): o = light('AREA', p, e, c, size); o.rotation_euler = (Vector(to) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False; return o
spot((-38, -46, 48), (0, 0, 16), 52000, (.72, .82, 1.0), 16); spot((14, -40, -6), (0, 0, 15), 16000, (1.0, .72, .42), 14); spot((36, 26, 44), (0, 0, 20), 60000, (.55, .75, 1.0), 12)
E1 = [dict(k=1.6, pu=.20, ba=.9, lid=.16, lidlow=.16, er=.7, sm=-.5), dict(op=1., wd=1., ba=1., lid=.10, lidlow=.22, er=1., k=1.6, pu=.16, wind=.4), dict(op=0., sm=-.9, br=.9, ba=-1., lt=.5, lid=.12, lidlow=.0, pu=.50, er=-1., k=.25, gy=-.35), dict(op=.35, sm=1., br=.5, lid=.12, lidlow=.42, pu=.46, er=.5, k=.3)]
if os.environ.get('HANDS'):
    from mathutils import Matrix
    hl, hr = KV.Hand('l'), KV.Hand('r'); ar = KV.Arm()
def apply(f):
    K.pose(.3 + f, **E1[f]); cam_set(cam, (6, -78, 15), (0, 0, 16.4), 48)
    if os.environ.get('HANDS'): hl.show(True); hr.show(True); hl.pose(Matrix.Translation((-13, -16, 13)) @ Matrix.Rotation(.2 * f, 4, 'Z'), curl=(.05 + .3 * f,) * 3, spread=.2 - .04 * f, thumb=.1 + .3 * f); hr.pose(Matrix.Translation((12, -18, 9)) @ Matrix.Rotation(PI if f > 1 else 0, 4, 'Z'), curl=(.1 + .25 * f,) * 3, spread=.2, thumb=.1 + .25 * f); ar.show(True); ar.set((-13, 0, 10), (-13, -15.6, 11.5), 4.2, 1.9, (-.6, 0, -1), .22, .3)
fr = [int(x) for x in os.environ.get('F', '0,1,2,3').split(',')]; render_frames(apply, fr, f'/home/claude/p53/out/k_{kind}')
import cv2; a = [cv2.imread(f'/home/claude/p53/out/k_{kind}_{f:04d}.jpg') for f in fr]; cv2.imwrite(f'/home/claude/p53/out/k_{kind}.jpg', np.hstack(a), [1, 90]); print('ok', round(time.time() - t0, 1))
