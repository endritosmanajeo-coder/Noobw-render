import sys, math; sys.path.insert(0, '/home/claude/bl')
from studio import *; import studio, mocap as MC, bendy as BD, gptkit as GK
from mathutils import Vector
SC = reset_scene((540, 960), 6); SC.view_settings.view_transform = 'AgX'; sky_world(0.8, 35, 200); sun(3.0, 40, 220)
part('floor', (80, 80, 0.2), (0, 0, -0.1), mat('#cfc8bb', 0.8), None, bev=0.0)
N = BD.bendify(Char('noobw', dict(shirt='#0d69ac', pants='#4b974b', logo='W', phones=True, face='smile')))
G = BD.bendify(Char('gran', dict(skin='#f3d36b', shirt='#8e5bb5', pants='#8e5bb5', arms='shirt', face='smile')), 'adult')
GK.hair(G, 'hair_gran_bun', '#e6e6ea')
cam = make_cam()
def a(f):
    T = f / 24
    if f == 0: N.place(-2.2, 0, 0, 0, 1); N.walk(1.2); G.place(2.4, 0, 0, 0, 1); G.pose(aL=1.2, aR=1.2, eL=1.4, eR=1.4, kL=0.6, kR=0.2, lL=0.5)
    elif f == 1: N.place(-2.2, 0, 0, 0, 1); MC.apply(N, MC.Clip('/home/claude/assets/mocap/60_01.bvh'), 4.0, -2.2, 0, 0, 0, 1, travel=False); G.place(2.4, 0, 0, 0, 1); MC.apply(G, MC.Clip('/home/claude/assets/mocap/13_14.bvh'), 1.0, 2.4, 0, 0, 0, 1, travel=False)
    cam_set(cam, Vector((0.3, -16, 3.6)), Vector((0, 0, 2.8)), 32)
render_frames(a, [0, 1], '/home/claude/p26/bt')
