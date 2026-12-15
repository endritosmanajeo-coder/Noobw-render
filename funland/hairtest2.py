import sys; sys.path.insert(0, '/home/claude/bl')
from studio import *
S = reset_scene((300, 300), 8); sky_world(0.55); sun(3.4); S.view_settings.exposure = -0.35; obj('g', box_mesh(200, 200, 1, 0, 0), (0, 0, -0.5), (0, 0, 0), None, mat('#7cbf5a', 0.8))
keys = ['messy', 'spiky', 'slick', 'afro', 'long', 'pony', 'pig', 'bob', 'blue', 'gpa']
for i, k in enumerate(keys): c = Char(f'h{i}', dict(hair='glb:' + k, hairc=['#5a3620','#f2c94c','#1e1e24','#2b1d14','#7a4a2a','#e8c27a','#ff8fc0','#b5652a','#2a7fd4','#cfcfcf'][i], shirt='#3498db', face='smile')); c.place(-20.25 + i * 4.5, 0, 0, 0)
cam = make_cam()
for j in range(10):
    x = -20.25 + 4.5 * j; cam_set(cam, (x + 2.0, -5.6, 5.5), (x, 0, 4.85), 48); S.render.filepath = f'/home/claude/p10/out/gh{j}.jpg'; bpy.ops.render.render(write_still=True)
