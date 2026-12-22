# old Noob vs new Noob: same scene, same camera. python3 look_test.py old|new [vt] [pct]
import sys, time; sys.path.insert(0, '/home/claude/bl')
from studio import *; import studio, bendy as BD, toon as TN, facekit as FK
W = sys.argv[1]; VT = sys.argv[2] if len(sys.argv) > 2 else 'AgX'
SC = reset_scene((540, 960) if W == 'old' else (720, 1280), 4); SC.cycles.use_adaptive_sampling = False; SC.cycles.diffuse_bounces = 1; SC.cycles.glossy_bounces = 1; SC.cycles.denoising_prefilter = 'FAST' if W == 'old' else 'ACCURATE'
SC.view_settings.view_transform = VT
if VT == 'AgX': SC.view_settings.look = 'AgX - Punchy'
wd = D.worlds.new('w'); SC.world = wd; wd.use_nodes = True; wd.node_tree.nodes['Background'].inputs[0].default_value = (0.10, 0.16, 0.34, 1); wd.node_tree.nodes['Background'].inputs[1].default_value = 0.55
part('floor', (40, 30, 0.2), (0, 0, -0.1), noise_mat('#7a4f30', '#94623c', 0.6, 0.7), None, bev=0.0); part('wall', (40, 0.4, 20), (0, 5, 10), noise_mat('#24526b', '#2c6180', 0.5, 0.9), None, bev=0.0); part('skirt', (40, 0.2, 0.8), (0, 4.75, 0.4), mat('#e9dcc6', 0.7), None, bev=0.03)
light('POINT', (5, 2.5, 5), 500, (1.0, 0.7, 0.4), 0.8); cam = make_cam()
if W == 'old':
    ch = Char('n', dict(shirt='#0d69ac', pants='#4b974b', logo='W', phones=True, face='smile')); BD.bendify(ch); ch.place(-1.2, 0, 0, 0.35, 0.8); ch.pose(aL=0.4, aR=1.6, eR=0.9, eL=0.4, up=0.1); FK.set_face(ch, eyes='happy', mouth='grin', brows='brow_neutral', t=0)
    c2 = Char('m', dict(shirt='#0d69ac', pants='#4b974b', logo='W', phones=True, face='smile')); BD.bendify(c2); c2.place(1.3, -0.4, 0, -0.3, 0.8); c2.pose(aL=1.3, aR=1.3, eL=1.0, eR=1.0, up=0.1); FK.set_face(c2, eyes='terrified', mouth='scream', brows='brow_worried', extras=('sweat',), t=0)
    k = light('AREA', (3, -7, 6), 500, (1.0, 0.85, 0.7), 3.0); k.rotation_euler = (Vector((0, 0, 3)) - k.location).to_track_quat('-Z', 'Y').to_euler()
else:
    SP = dict(TN.NOOB, style='soft' if W == 'soft' else 'block'); a = TN.Kid('n', SP); b = TN.Kid('m', SP)
    va = dict(TN.BODY0, x=-1.25, ry=0.35, aL=0.35, sL=0.25, eL=0.5, aR=1.5, sR=0.35, eR=1.5, up=0.1, tilt=0.08); a.pose(va); a.fc.draw(dict(w=0.0, ll=0.25, o=0.55, mc=1.0, mw=1.15, by=0.6, bc=0.5))
    vb = dict(TN.BODY0, x=1.3, y=-0.4, ry=-0.3, aL=1.5, aR=1.5, sL=0.3, sR=0.3, eL=1.5, eR=1.5, up=0.12, sq=-0.08, hs=0.1); b.pose(vb); b.fc.draw(dict(w=1.0, es=1.05, pu=0.7, o=1.0, mw=1.05, mc=-0.2, by=0.6, bt=0.9, sweat=1.0), 0.3)
    R = TN.Rig(); R.only([o for q in (a, b) for o in q.root.children_recursive]); R.set((0, 0, 3.0), (0.4, -11, 3.4), key=520, rim=1200, fill=200)
cam_set(cam, Vector((0.4, -11.0, 3.4)), Vector((0.05, 0, 2.35)), 33 if W == 'old' else 33)
t = time.time(); render_frames(lambda f: None, [0], f'/home/claude/p29/out/look_{W}_{VT[:3]}'); print('SEC', round(time.time() - t, 1))
