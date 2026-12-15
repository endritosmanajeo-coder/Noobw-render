import sys; sys.path.insert(0, '/home/claude/bl')
from studio import *
S = reset_scene((300, 300), 8); sky_world(0.55); sun(3.4); S.view_settings.exposure = -0.35; obj('g', box_mesh(200, 200, 1, 0, 0), (0, 0, -0.5), (0, 0, 0), None, mat('#7cbf5a', 0.8))
V = [('messy', dict(vol=1.12, messy=1.0), '#5a3620'), ('long', dict(length=1.6, vol=1.05), '#2b1d14'), ('bob', dict(fringe=0.5), '#e0a040'), ('slick', dict(vol=1.15, messy=0.8), '#c0392b'), ('pony', dict(length=1.3), '#1e1e24')]
for i, (k, v, c_) in enumerate(V): ch = Char(f'v{i}', dict(hair='glb:' + k, hairvar=v, hairc=c_, shirt='#e67e22', face='smile')); ch.place(-9 + i * 4.5, 0, 0, 0); rim((-9 + i * 4.5, 0, 5.2), name=f'rim{i}')
cam = make_cam()
for j in range(5):
    x = -9 + 4.5 * j; cam_set(cam, (x + 2.0, -5.6, 5.5), (x, 0, 4.85), 48); S.render.filepath = f'/home/claude/p10/out/gv{j}.jpg'; bpy.ops.render.render(write_still=True)
