import sys, math; sys.path.insert(0, '/home/claude/bl')
from studio import *; import gptkit as GK, facekit as FK
SC = reset_scene((270, 360), 3); SC.view_settings.view_transform = 'AgX'
sky_world(0.6, 25, 210); sun(3.0, 30, 210); part('g', (40, 40, 0.1), (0, 0, -0.05), mat('#9a8f7a', 0.9), None, bev=0.0)
gr = Char('gran', dict(skin='#f1c27d', shirt='#7b3fa0', pants='#7b3fa0', arms='shirt', face='smile')); GK.hair(gr, 'hair_gran_bun', '#e6e6ea', accent='#ff6fae'); GK.glasses(gr)
FK.set_face(gr, eyes='eyes_old_smile', mouth='mouth_old_smile', brows=None, extras=('cheeks',))
cane = GK.prop('cane_w', height=3.2, loc=(2.3, -0.4, 0)); gr.pose(aR=0.3)
cam = make_cam(); cam_set(cam, (4, -13, 4), (0.6, 0, 3.0), 32)
for i, (n, p, s) in enumerate((('fire2', (-2.6, 1.5, 1.0), 2.2), ('smoke1', (-2.6, 1.8, 3.4), 2.6), ('sparkle', (2.4, -0.5, 5.2), 1.4), ('heart', (0.0, -0.8, 6.6), 1.0))):
    GK.billboard(n, p, s, cam, emit=1.5 if 'fire' in n or 'sparkle' in n else 0.6)
SC.render.filepath = '/home/claude/p22/out/kit_test.png'; bpy.ops.render.render(write_still=True); print('OK')
