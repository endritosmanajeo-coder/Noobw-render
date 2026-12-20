import sys, math; sys.path.insert(0, '/home/claude/bl')
from studio import *; import mocap as MC
SC = reset_scene((180, 320), 2); SC.view_settings.view_transform = 'AgX'
sky_world(0.6); sun(3.0); part('ground', (40, 40, 0.1), (0, 0, -0.05), mat('#7fae5a', 0.9), None, bev=0.0)
N = Char('noobw', dict(shirt='#0d69ac', pants='#4b974b', logo='W', phones=True, face='smile'))
cam = make_cam()
CL = sys.argv[1].split(','); TS = [float(x) for x in sys.argv[2].split(',')]
for c in CL:
    clip = MC.Clip(f'/home/claude/assets/mocap/{c}.bvh')
    for t in TS:
        MC.apply(N, clip, t * clip.dur, 0, 0, 0, 0, 1.0, travel=False)
        for view, pos in (('f', (4.0, -12, 3.8)), ('s', (12.5, -1.5, 3.8))):
            cam_set(cam, pos, (0, 0, 2.6), 33)
            SC.render.filepath = f'/home/claude/p22/out/mc_{c}_{t:.2f}_{view}.png'; bpy.ops.render.render(write_still=True)
print('OK')
