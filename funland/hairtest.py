import sys; sys.path.insert(0, '/home/claude/bl')
from studio import *
S = reset_scene((300, 300), 8); sky_world(0.55); sun(3.4); obj('g', box_mesh(200, 200, 1, 0, 0), (0, 0, -0.5), (0, 0, 0), None, mat('#7cbf5a', 0.8))
specs = [dict(hair='u_messy', hairc='#3d2616', hairc2='#6e4a2e', shirt='#e74c3c'), dict(hair='u_pigtails', hairc='#2b1a10', hairc2='#5a3a22', shirt='#9b59b6', face='lily', bow='#ff4f9a'),
 dict(hair='u_wolf', hairc='#e0b12a', hairc2='#f7e08a', shirt='#2c3e50', face='smug'), dict(hair='u_spiky', hairc='#d35400', hairc2='#f5b041', shirt='#27ae60', face='happy'),
 dict(hair='u_bacon', hairc='#6e2c00', hairc2='#c0662a', shirt='#16a085'), dict(hair='u_long', hairc='#4a2c1a', hairc2='#8e5a34', shirt='#ff6fae', face='kid2')]
for i, sp in enumerate(specs): c = Char(f'h{i}', sp); c.place(-11.25 + i * 4.5, 0, 0, 0.25 * (i - 2.5) * 0)
cam = make_cam()
for j, x in enumerate([-11.25 + 4.5 * i for i in range(6)]):
    cam_set(cam, (x, -6.0, 5.4), (x, 0, 4.85), 50); S.render.filepath = f'/home/claude/p10/out/hair{j}.jpg'; bpy.ops.render.render(write_still=True)
