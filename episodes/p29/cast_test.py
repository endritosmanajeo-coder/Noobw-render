# portraits of the cast: python3 cast_test.py dad|mom|tm|bed
import sys, time; sys.path.insert(0, '/home/claude/p29')
from cast import *
W = sys.argv[1]
SC = reset_scene((540, 960) if W != 'bed' else (720, 900), 4); SC.cycles.use_adaptive_sampling = False; SC.cycles.diffuse_bounces = 1; SC.cycles.glossy_bounces = 1; SC.cycles.denoising_prefilter = 'FAST'; SC.view_settings.view_transform = 'Khronos PBR Neutral'
wd = D.worlds.new('w'); SC.world = wd; wd.use_nodes = True; wd.node_tree.nodes['Background'].inputs[0].default_value = (0.14, 0.2, 0.40, 1); wd.node_tree.nodes['Background'].inputs[1].default_value = 0.8
part('floor', (60, 40, 0.2), (0, 0, -0.1), noise_mat('#7a4f30', '#94623c', 0.6, 0.7), None, bev=0.0); part('wall', (60, 0.4, 30), (0, 8, 15), noise_mat('#24526b', '#2c6180', 0.5, 0.9), None, bev=0.0)
cam = make_cam(); R = TN.Rig(); S = dict(TN.BODY0); fr = []
if W == 'dad':
    d = make_dad(); pl = make_plunger(); R.only(list(d.root.children_recursive)); R.set((0, 0, 4), (0, -12, 4), key=260, rim=600, fill=120)
    A = dict(S, ry=0.12, aR=2.5, sR=0.5, eR=0.55, aL=-0.35, sL=0.55, eL=1.2, up=0.12, lL=0.35, lR=-0.25, lean=-0.06); d.pose(A); d.fc.draw(dict(w=0, mc=1.0, o=0.45, mw=1.1, by=0.5, bt=-0.7)); moustache(d, 0.9); hold(d, 'R', pl, rx=math.pi)
    cam_set(cam, Vector((0.8, -13, 3.6)), Vector((0.1, 0, 3.1)), 34); fr = [('a', lambda: None)]
    def b(): d.pose(dict(S, ry=0.0, up=0.1)); d.fc.draw(dict(w=1.0, es=1.05, pu=0.6, o=0.0, wv=1, mc=-0.6, mw=0.7, by=0.6, bt=0.9, sweat=1), 0.2); moustache(d, -1.0); hold(d, 'R', pl, rx=math.pi - 0.3); cam_set(cam, Vector((0.7, -6.0, 5.0)), Vector((0, 0, 4.75)), 46)
    fr.append(('b', b))
if W == 'mom':
    d = make_mom(); R.only(list(d.root.children_recursive)); R.set((0, 0, 4), (0, -12, 4), key=260, rim=600, fill=120)
    d.pose(dict(S, ry=-0.1, aL=-0.25, sL=0.75, eL=1.75, aR=-0.25, sR=0.75, eR=1.75, up=0.02)); d.fc.draw(dict(w=0.75, es=1.0, pu=0.8, lu=0.36, lt=-0.8, o=0.0, mc=-0.5, by=-0.2, bt=-0.9, gy=0.1)); cam_set(cam, Vector((0.8, -13, 3.6)), Vector((0.1, 0, 3.1)), 34); fr = [('a', lambda: None)]
    def b(): cam_set(cam, Vector((-1.2, -6.0, 5.2)), Vector((0, 0, 4.85)), 44)
    def c(): cam_set(cam, Vector((-1.6, -5.0, 0.7)), Vector((0, -0.2, 0.4)), 40)
    fr += [('b', b), ('c', c)]
if W == 'tm':
    m = Monster(); R.only(m.all); R.set((0, 0, 9), (0, -9, 9), key=260, rim=600, fill=160); m.pose(dict(m.B0)); cam_set(cam, Vector((0.0, -22, 6)), Vector((0, 0, 5.4)), 32); fr = [('a', lambda: None)]
    def b(): m.pose(dict(m.B0, jaw=16, lid=0.25, gx=0.6, hy=-10)); cam_set(cam, Vector((0.5, -5.2, 9.6)), Vector((0, 0, 9.4)), 42)
    def c(): m.pose(dict(m.B0, jaw=-2, lid=-0.5, lidlow=-0.4, eye=1.45, gx=0.0, gy=-0.2)); cam_set(cam, Vector((0.5, -5.2, 9.6)), Vector((0, 0, 9.4)), 42)
    fr += [('b', b), ('c', c)]
for n, f in fr:
    f(); bpy.context.view_layer.update(); t = time.time(); render_frames(lambda f_: None, [0], f'/home/claude/p29/out/ct_{W}_{n}'); print('SEC', n, round(time.time() - t, 1), flush=True)
