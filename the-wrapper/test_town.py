import sys, math, random, time; sys.path.insert(0, '/home/claude/bl')
from studio import *; import studio
from snowtown import *
t0 = time.time(); SC = reset_scene((270, 480), 4); c_ = SC.cycles; c_.max_bounces = 3; c_.diffuse_bounces = 1; c_.glossy_bounces = 1; c_.use_adaptive_sampling = False; c_.denoising_prefilter = 'FAST'
WRLD, WBG = sky_world(0.08, 30, 200); SUN = sun(0.35, 25, 200, (0.55, 0.65, 1.0)); RAMP = [n for n in WRLD.node_tree.nodes if n.type == 'VALTORGB'][0].color_ramp.elements
RAMP[0].color = (0.05, 0.07, 0.16, 1); RAMP[1].color = (0.005, 0.008, 0.03, 1)
rng = random.Random(3); W = build_snowtown(rng); WR = Wrapper()
moon = light('AREA', (20, -20, 60), 25000, (0.55, 0.65, 1.0), 60, name='moon')
for h in W['houses']: h.set_dark(0)
W['starL'].data.energy = 3000; W['treeL'].data.energy = 9000
for L_ in W['lamps']: L_.data.energy = 900
CAST = dict(noobw=dict(shirt='#0d69ac', pants='#4b974b', logo='W', phones=True, face='smile'),
            rex=dict(skin='#eab892', shirt='#c0392b', stripe='#f4f1e8', pants='#2c3e50', arms='shirt', hair='glb:slick', hairc='#6b3e1e', face='smug'),
            pip=dict(skin='#ffcc99', shirt='#f5b7b1', pants='#8e7cc3', arms='shirt', hair='glb:pig', hairc='#e8c27a', face='lily'),
            nova=dict(skin='#cc8e69', shirt='#1f2a44', pants='#111111', arms='shirt', hair='glb:bob', hairc='#e8e8f0', face='determined'))
C = {k: Char(k, v) for k, v in CAST.items()}
cam = make_cam(); print('built', round(time.time() - t0, 1), len(D.objects), flush=True)
def shot(i):
    park_all(); WR.hide(True)
    if i == 0: cam_set(cam, (0, -32, 11), (0, 30, 12), 24)
    if i == 1:
        for k, (n, x) in enumerate((('noobw', -3), ('rex', 1.2), ('pip', 4.6), ('nova', 8.0))):
            C[n].place(x, 4, 0, 0.0, 0.82 if n == 'pip' else 1.0)
        cam_set(cam, (2.5, -9, 4.2), (2.5, 6, 4.5), 30)
    if i == 2: WR.place(-11, 20, 0, 0.3); WR.pose(tilt=0.45, arms=((0.3, 0.2, 0.5), (0.1, 0.3, 0.2))); WR.ribbons(1.0); cam_set(cam, (-6, 2, 2.5), (-11, 20, 8.5), 26)
    if i == 3: WR.place(6, -2, 0, 0.0); WR.crawl(0.6, 1.0); WR.ribbons(1.3); cam_set(cam, (15, -14, 3.0), (6, -2, 4.0), 30)
    if i == 4: cam_set(cam, (-1, 4, 4.5), (-2, 16, 4.0), 30)
    W['snowfall'].update(cam, 2.0 + i)
for i in range(5):
    shot(i); SC.render.filepath = f'/home/claude/p11/out/tt_{i}.jpg'; SC.render.image_settings.file_format = 'JPEG'; bpy.ops.render.render(write_still=True)
print('done', round(time.time() - t0, 1), flush=True)
