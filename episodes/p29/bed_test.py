# the money shot: who is under the blanket? python3 bed_test.py 2|3
import sys, time; sys.path.insert(0, '/home/claude/p29')
from cast import *
W = sys.argv[1]; SC = reset_scene((540, 960), 4); SC.cycles.use_adaptive_sampling = False; SC.cycles.diffuse_bounces = 1; SC.cycles.glossy_bounces = 1; SC.cycles.denoising_prefilter = 'FAST'; SC.view_settings.view_transform = 'Khronos PBR Neutral'
wd = D.worlds.new('w'); SC.world = wd; wd.use_nodes = True; wd.node_tree.nodes['Background'].inputs[0].default_value = (0.14, 0.2, 0.40, 1); wd.node_tree.nodes['Background'].inputs[1].default_value = 0.8
part('floor', (60, 40, 0.2), (0, 0, -0.1), noise_mat('#7a4f30', '#94623c', 0.6, 0.7), None, bev=0.0); part('wall', (60, 0.4, 30), (0, 7.2, 15), noise_mat('#24526b', '#2c6180', 0.5, 0.9), None, bev=0.0)
wood = mat('#9a6238', 0.5); part('mattress', (6.6, 7.7, 1.2), (2, 2.45, 1.8), mat('#f4efe6', 0.8), None, bev=0.2); part('frame', (7.1, 8.1, 0.8), (2, 2.45, 0.9), wood, None, bev=0.1); part('headb', (7.2, 0.4, 5.0), (2, 6.6, 3.1), wood, None, bev=0.25)
for x in (0.4, 3.6): part('pillow', (2.6, 1.0, 1.7), (x, 5.9, 3.2), mat('#ffffff', 0.8), None, bev=0.4, rot=(-0.35, 0, 0))
cam = make_cam(); n = Kid('noob', TN.NOOB, 0.8); d = make_dad(); m = Monster(); B = Blanket(); R = TN.Rig(); R.only(list(n.root.children_recursive) + list(d.root.children_recursive) + m.all)
S = dict(TN.BODY0); scare = dict(w=1.0, es=1.05, pu=0.62, o=0, wv=1, mc=-0.5, mw=0.7, by=0.6, bt=0.9, sweat=1)
xs = dict(n=0.55, d=2.35) if W == '3' else dict(n=1.2, d=3.1)
B.set([(xs['n'], 1.75, 0.95), (xs['d'], 1.85, 1.15)] + ([(4.35, 2.1, 1.15)] if W == '3' else []), edge=4.35)
def sit(ch, x, eye):                                   # put the eyes a little above the blanket edge
    s_ = ch.s; head_c = 2.0 + 0.62 * ch.spec.get('head', 1.14); ch.pose(dict(S, x=x, y=5.05, z=eye - s_ * (2 + head_c) , up=0.02, aL=1.0, aR=1.0)); ch.fc.draw(scare, 0.2)
sit(n, xs['n'], B.edge_z(xs['n']) + 0.42); sit(d, xs['d'], B.edge_z(xs['d']) + 0.50); moustache(d, -0.8)
if W == '3':
    ez = B.edge_z(4.35); m.pose(dict(m.B0, x=4.35, y=5.3, z=ez - 1.55 * 6.0 + 0.25, jaw=-2, lid=-0.5, lidlow=-0.4, eye=1.4, hs=1.35)); m.show(('head', 'jaw', 'eyeball', 'eyelid'))
else: m.pose(dict(m.B0, x=2.15, y=5.9, z=-3.2, jaw=16, lid=0.2, hs=1.35, gx=0.3)); m.show(('head', 'jaw', 'eyeball', 'eyelid', 'neck'))
R.set((2, 5, 4), (2, -7, 4), key=300, rim=500, fill=140); cam_set(cam, Vector((2.0, -7.0, 5.2)), Vector((2.0, 5.0, 3.9)), 33)
bpy.context.view_layer.update(); t = time.time(); render_frames(lambda f: None, [0], f'/home/claude/p29/out/bed_{W}'); print('SEC', round(time.time() - t, 1))
