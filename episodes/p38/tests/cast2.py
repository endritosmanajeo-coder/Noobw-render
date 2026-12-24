import sys, os, time, math; sys.path.insert(0, '/home/claude/bl'); sys.path.insert(0, '/home/claude/p29')
from family import *; import cv2; from mathutils import Matrix, Vector; import air as AI, doubletown as DT
W_ = int(os.environ.get('W', 480)); H_ = W_ * 16 // 9; _s = open('/home/claude/p29/shots.py').read(); SC = reset_scene((W_, H_), int(os.environ.get('SPP', 3))); exec(_s[_s.index("SC.render.resolution_percentage"):_s.index("import bedroom; H = ")]); SC.cycles.max_bounces = 4; SC.render.resolution_x, SC.render.resolution_y, SC.render.resolution_percentage = W_, H_, 100
PI = math.pi; t0 = time.time(); exec(open('/home/claude/p38/cast38.py').read()); print('cast', round(time.time() - t0, 1), flush=True); PE = [o for c in CAST.values() for o in c.root.children_recursive] + DG.all; PC = BL.Parcel(BM); W = DT.build(PE + PC.all); cam = make_cam(); cam.data.clip_end = 1e6; print('all', round(time.time() - t0, 1), flush=True)
def look(p, t, lens, roll=0.0):
    p, t = Vector(p), Vector(t); cam.location = p; cam.rotation_euler = (t - p).to_track_quat('-Z', 'Y').to_euler(); cam.rotation_euler.rotate_axis('Z', roll); cam.data.lens = lens
def kid(c, v, T_=0.0): q = {**TN.BODY0, **TN.Face.D0, **BL.shin(v)}; c.pose(q, T_); c.fc.draw(q, T_)
low = [('N', 0, -3, dict(o=.3, w=.4)), ('DA', -3.6, -1.5, dict(aR=2.6, o=.6)), ('MO', 3.7, -1.6, dict(aL=.9)), ('BA', -6.3, 2, {}), ('GR', 6.2, 1.5, {}), ('GU', -2.2, 3.4, {}), ('OT', 1.8, 3.2, dict(aL=2.8, aR=2.8, o=1)), ('PI', 4.6, 4.8, {}), ('ZI', -5.0, 5.6, {}), ('CL', 0, 6.6, {})]
def lower(on): [BL.crowd(CAST[k], on) for k in ('N', 'DA', 'MO', 'LU', 'BA', 'GR', 'GU', 'OT', 'PI', 'ZI', 'CL')]; LU.show(on); [BL.vis(o, on) for o in LU.c.root.children_recursive]; [BL.vis(o, on) for o in DG.all]
def uppers(on): [BL.crowd(CAST[k], on) for k in ('WI', 'WO', 'WA', 'WM', 'WE', 'WT', 'WD', 'BB')]
for k, x, y, v in low: kid(CAST[k], dict(x=x, y=y, **v))
kid(LU.c, dict(x=1.7, y=-5)); LU.hair(1.0); DG.pose((-1.9, -5.6, 0), .6, .3, run=0.0); BB_ = obj('copyboot', BL._boot(BM, True, False), (0, -.28, -.02), (0, 0, PI / 2), DG.mouth); BB_.scale = (.8, .8, .8); PC.set((3.6, -4.2, 6.2), .4)
UPW = [('WI', 0, 1.5, dict(o=.35, w=.2)), ('WO', 0, -3, dict(o=.45, w=.25, mc=.9, mw=1.25, by=.4)), ('WT', -2.7, -2.4, dict(o=.45, w=.25, mc=.9, mw=1.25, by=.4)), ('WD', 2.7, -2.4, dict(o=.45, w=.25, mc=.9, mw=1.25, by=.4)), ('WA', 3.4, 2, {}), ('WM', -3.4, 1.4, dict(o=.5, aL=2.7)), ('WE', 5.0, 0, dict(aR=2.7)), ('BB', .1, -20, {})]; [kid(CAST[k], dict(x=x, y=y, **v)) for k, x, y, v in UPW]; ims = []
for p, t, l, u, w in [((0, -15.5, 3.6), (0, 0, 3.0), 30, 1, 1), ((0, -15.5, 3.6), (0, 0, 3.3), 52, 1, 1)]:
    t1 = time.time(); lower(not w); uppers(bool(w)); [setattr(o, 'hide_render', bool(w)) for o in PC.all + [BB_]]; DT.world(W, bool(u)); look(p, t, l, PI if len(ims) == 1 else 0); bpy.context.view_layer.update(); rgb, dist = AI.grab(SC); ims.append(DT.grade(DT.haze(rgb, dist, AI.camera(cam, SC)))); print(round(time.time() - t1, 1), 's', flush=True)
ims.append(ims[1][::-1, ::-1].copy()); cv2.imwrite(sys.argv[1], np.hstack(ims), [cv2.IMWRITE_JPEG_QUALITY, 90])
