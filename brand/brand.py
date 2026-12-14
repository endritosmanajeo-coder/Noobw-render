# Noob W brand kit renders: banner lineup (cast + monsters) and profile close-up. python3 brand.py banner|logo
import sys, math, random; sys.path.insert(0, '/home/claude/bl')
from studio import *; import studio
from funland import Grins
from snowtown import Wrapper
mode = sys.argv[1]
res = (2560, 1440) if mode == 'banner' else (1200, 1200)
SC = reset_scene(res, 24 if mode == 'logo' else 12); c_ = SC.cycles; c_.max_bounces = 4; c_.use_adaptive_sampling = False; c_.denoising_prefilter = 'ACCURATE'
WRLD, WBG = sky_world(0.25, 20, 200); RAMP = [n for n in WRLD.node_tree.nodes if n.type == 'VALTORGB'][0].color_ramp.elements
RAMP[0].color = (0.16, 0.05, 0.32, 1); RAMP[1].color = (0.01, 0.01, 0.05, 1)
SC.render.film_transparent = (mode == 'logo')
floor = obj('floor', cyl_mesh(80, 0.2, 64), (0, 0, -0.1), (0, 0, 0), None, mat('#08050f', 0.9, 0.2))
CAST = dict(noobw=dict(shirt='#0d69ac', pants='#4b974b', logo='W', phones=True, face='grin'),
            ivy=dict(shirt='#f5b7b1', pants='#5d6d7e', hair='glb:long', hairc='#4a2c1a', hairvar=dict(length=1.25), face='happy'),
            zip=dict(shirt='#2ecc71', pants='#2c3e50', hair='v2_propeller', capc='#e74c3c', face='happy', sleeves=True),
            max=dict(skin='#eab892', shirt='#8e44ad', pants='#1c1c1c', arms='shirt', hair='glb:slick', hairc='#f1c40f', face='cool'),
            pip=dict(skin='#ffcc99', shirt='#f5b7b1', pants='#8e7cc3', arms='shirt', hair='glb:pig', hairc='#e8c27a', face='lily'),
            nova=dict(skin='#cc8e69', shirt='#1f2a44', pants='#111111', arms='shirt', hair='glb:bob', hairc='#e8e8f0', face='determined'))
C = {k: Char(k, v) for k, v in CAST.items()}; cam = make_cam()
key = light('AREA', (-6, -22, 16), 16000 if mode == 'logo' else 6000, (1.0, 0.95, 0.9), 14, name='key'); key.rotation_euler = (math.radians(55), 0, math.radians(-15))
for x, col in ((-16, (0.5, 0.3, 1.0)), (16, (0.2, 0.9, 1.0))):
    r = light('AREA', (x, 10, 9), 9000 if mode == 'logo' else 7000, col, 8, name='rimL'); r.rotation_euler = (math.radians(-70), 0, math.radians(180 + (25 if x < 0 else -25)))
if mode == 'banner':
    G = Grins(); G.place(-19.5, 13, 0.4, 1.55); G.pose(wave=0.6, tilt=0.18)
    WR = Wrapper(); WR.place(12.5, 12, 0, -0.35, 0.78); WR.pose(tilt=-0.45, hup=0.15, arms=((0.6, 0.35, 0.8), (0.3, 0.5, 0.6))); WR.ribbons(1.2, amp=0.9)
    lay = [('noobw', 0.0, 0.0, 0.0, 1.15), ('ivy', -2.9, 1.7, 0.25, 1.0), ('max', 3.3, 1.7, -0.25, 1.0), ('zip', -5.4, 3.2, 0.35, 1.0), ('nova', 5.4, 3.2, -0.35, 1.0), ('pip', -2.7, -1.6, 0.3, 0.82)]
    for n, x, y, yaw, sc in lay: C[n].place(x, y, 0, yaw, sc)
    C['noobw'].pose(aR=2.3, sR=0.35, aL=0.1, sL=0.25, tilt=0.08); C['zip'].pose(sL=2.5, sR=2.5); C['ivy'].pose(sR=0.4, tilt=-0.1); C['max'].pose(aL=1.2, sL=0.2, up=0.05)
    C['nova'].pose(tilt=0.06); C['pip'].pose(sL=1.6, aL=0.4)
    spot = light('SPOT', (-2, -12, 22), 90000, (1.0, 0.92, 0.8), 2, name='spot'); spot.data.spot_size = 0.75; spot.data.spot_blend = 0.6; spot.rotation_euler = (math.radians(30), 0, math.radians(-8))
    fill = light('POINT', (0, 18, 3), 12000, (0.9, 0.2, 0.3), 6, name='redglow')
    cam_set(cam, (-4.6, -33, 4.2), (-4.6, 0, 3.1), 32)
else:
    for n in C:
        if n != 'noobw': C[n].place(0, 0, -900)
    floor.location = (0, 0, -900); C['noobw'].place(0, 0, 0, -0.3, 1.0); C['noobw'].pose(tilt=0.1, up=0.06)
    cam_set(cam, (1.5, -5.6, 5.35), (0.0, 0, 4.55), 50)
SC.render.filepath = f'/home/claude/brand/{mode}_raw.png'; SC.render.image_settings.file_format = 'PNG'; SC.render.image_settings.color_mode = 'RGBA'
bpy.ops.render.render(write_still=True); print('RENDERED', mode, flush=True)
