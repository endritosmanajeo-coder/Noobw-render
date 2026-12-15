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
    if i == 0: WR.place(0, -40, 0, 0.3, 0.75); WR.pose(tilt=0.5, hup=0.1, arms=((0.4, 0.25, 0.6), (0.15, 0.35, 0.3))); WR.ribbons(1.0); cam_set(cam, (5, -58, 4.0), (0, -40, 7.5), 30)
    if i == 1: WR.place(0, -40, 0, 0.3, 0.75); WR.crawl(0.6, 1.0); WR.ribbons(1.3, amp=0.9); cam_set(cam, (6, -54, 2.0), (0, -40, 3.5), 30)
    if i == 2: WR.place(0, -40, 0, 0.0, 0.75); WR.pose(tilt=-0.5, hup=0.2); WR.ribbons(2.0); bpy.context.view_layer.update(); hp = WR.head.matrix_world.translation; cam_set(cam, hp + Vector((0.8, -4.2, 0.6)), hp + Vector((0, 0, 0.8)), 40)
    if i == 3: WR.place(0, -40, 0, 0.2, 0.75); WR.pose(hup=-0.3, arms=((1.3, 0.2, 0.4), (1.3, 0.2, 0.4))); WR.ribbons(3.0, target=(0, -50, 3), reach=0.8); cam_set(cam, (0, -52, 3.6), (0, -40, 7), 26)
    if i == 4:
        pb = W['pipbox']['root']; pb.location = (2, 0, 3); W['pslit'].scale = (1, 1, 1); C['pip'].place(2, 1.2, 0, 0, 0.82); cam_set(cam, (2.6, -3.0, 3.6), (2, 0, 3.4), 40)
    W['snowfall'].update(cam, 2.0 + i)
for i in range(5):
    shot(i); SC.render.filepath = f'/home/claude/p11/out/tw_{i}.jpg'; SC.render.image_settings.file_format = 'JPEG'; bpy.ops.render.render(write_still=True)
print('done', round(time.time() - t0, 1), flush=True)
