# movement: old way (left) vs new way (right). Same story: looks around, hears something, jumps, lands shaking.
import sys, time; sys.path.insert(0, '/home/claude/bl')
from studio import *; import studio, bendy as BD, toon as TN, facekit as FK
SC = reset_scene((432, 540), 3); SC.cycles.use_adaptive_sampling = False; SC.cycles.diffuse_bounces = 1; SC.cycles.glossy_bounces = 1; SC.cycles.denoising_prefilter = 'FAST'; SC.view_settings.view_transform = 'Khronos PBR Neutral'
wd = D.worlds.new('w'); SC.world = wd; wd.use_nodes = True; wd.node_tree.nodes['Background'].inputs[0].default_value = (0.14, 0.2, 0.36, 1); wd.node_tree.nodes['Background'].inputs[1].default_value = 0.7
part('floor', (40, 30, 0.2), (0, 0, -0.1), noise_mat('#7a4f30', '#94623c', 0.6, 0.7), None, bev=0.0); part('wall', (40, 0.4, 20), (0, 5, 10), noise_mat('#24526b', '#2c6180', 0.5, 0.9), None, bev=0.0); part('skirt', (40, 0.2, 0.8), (0, 4.75, 0.4), mat('#e9dcc6', 0.7), None, bev=0.03)
cam = make_cam(); ch = Char('o', dict(shirt='#0d69ac', pants='#4b974b', logo='W', phones=True, face='smile')); BD.bendify(ch); a = TN.Kid('n', TN.NOOB)
R = TN.Rig(); R.only([o for q in (a,) for o in q.root.children_recursive]); R.set((0, 0, 3.0), (0, -11, 3.4), key=200, rim=520, fill=80)
A = TN.Act([(0.0, 'set', dict(x=1.5, ry=-0.1, w=0, mc=0.7, by=0.1)), (0.35, 'pop', dict(gx=-0.9, yaw=-0.55, tilt=-0.08)), (0.95, 'pop', dict(gx=0.0, yaw=0.0, tilt=0.0, mc=0.1)),
            (1.25, 'snap', dict(w=1.0, pu=0.75, by=0.7, bt=0.5, o=0.12, mw=0.6, up=0.12)),
            (1.42, 'snap', dict(sq=0.22, lean=0.12)), (1.52, 'snap', dict(sq=-0.24, z=1.0, o=1.0, mw=1.1, es=1.1, pu=0.6, bt=0.9, aL=2.6, aR=2.6, sL=0.7, sR=0.7, eL=0.5, eR=0.5, lL=0.5, lR=-0.4, kL=0.9, kR=0.9, lean=-0.1, hs=0.12)),
            (1.86, 'ease', dict(z=0.0), 0.13), (1.98, 'snap', dict(sq=0.30, lL=0, lR=0, kL=0, kR=0, hs=-0.05, o=0.3)), (2.10, 'pop', dict(sq=0.06, aL=1.5, aR=1.5, sL=0.1, sR=0.1, eL=1.7, eR=1.7, o=0.0, wv=1.0, mc=-0.5, mw=0.9, tr=1.0, sweat=1.0, lean=0.10))])
def old(t):
    k1 = eio(seg(t, 0.35, 0.7)) - eio(seg(t, 0.95, 1.3)); j = seg(t, 1.45, 1.95); jump = math.sin(math.pi * j) if 0 < j < 1 else 0.0; fr = eio(seg(t, 1.35, 1.6)); hug = eio(seg(t, 2.05, 2.4))
    ch.place(-1.5, 0, 0.8 * jump, 0.1, 0.8); ch.pose(yaw=-0.5 * k1, aL=lerp(1.6 * fr, 1.3, hug), aR=lerp(1.6 * fr, 1.3, hug), eL=0.3 + 0.9 * hug, eR=0.3 + 0.9 * hug, up=0.05 + 0.1 * fr)
    FK.set_face(ch, eyes='terrified' if t > 1.45 else 'neutral', mouth='scream' if 1.45 < t < 2.05 else 'wavy' if t >= 2.05 else 'smile', brows='brow_worried' if t > 1.45 else 'brow_neutral', t=t)
def apply(f):
    t = f / 24.0; old(t); a.act(A, t); cam_set(cam, Vector((0, -11.5, 3.3)), Vector((0, 0, 2.65)), 46)
if sys.argv[1] == 'still': render_frames(apply, [int(x) for x in sys.argv[2].split(',')], '/home/claude/p29/out/mv')
else:
    SC.frame_start, SC.frame_end = 0, 71; studio.APPLY[0] = apply; SC.render.use_overwrite = False; SC.render.filepath = '/home/claude/p29/out/mvfr/m_'; bpy.ops.render.render(animation=True)
print('DONE')
