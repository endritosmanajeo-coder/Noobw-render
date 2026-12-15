import sys, math, random, time; sys.path.insert(0, '/home/claude/bl')
from studio import *; import studio
from bellstreet import *
t0 = time.time(); SC = reset_scene((270, 480), 4); c_ = SC.cycles; c_.max_bounces = 3; c_.diffuse_bounces = 1; c_.glossy_bounces = 1; c_.use_adaptive_sampling = False; c_.denoising_prefilter = 'FAST'
WRLD, WBG = sky_world(0.08, 25, 200); SUN = sun(0.3, 25, 200, (0.55, 0.65, 1.0)); RAMP = [n for n in WRLD.node_tree.nodes if n.type == 'VALTORGB'][0].color_ramp.elements
RAMP[0].color = (0.05, 0.07, 0.16, 1); RAMP[1].color = (0.005, 0.008, 0.03, 1)
W = build_bellstreet(random.Random(4)); BM = Bellman(); moon = light('AREA', (20, 60, 60), 20000, (0.55, 0.65, 1.0), 60, name='moon')
W['fireL'].data.energy = 1500; W['roomL'].data.energy = 300; W['moonin'].data.energy = 3000; W['porchL'].data.energy = 400
for L_ in W['lamps']: L_.data.energy = 600
for m_ in D.materials: m_.cycles.emission_sampling = 'NONE'
N = Char('noobw', dict(shirt='#0d69ac', pants='#4b974b', logo='W', phones=True, face='smile')); LEO = Char('leo', dict(skin='#ffcc99', shirt='#c0392b', stripe='#f4f1e8', pants='#f4f1e8', arms='shirt', hair='glb:messy', hairc='#6b3e1e', face='happy'))
cam = make_cam(); print('built', round(time.time() - t0, 1), len(D.objects), flush=True)
def shot(i):
    park_all(); BM.hide()
    if i == 0: BM.place(0.3, 7.6, 0, math.pi, 0.62); BM.pose(lean=0.35, hup=-0.1, arms=((1.6, 0.1, 0.4), (1.3, 0.2, 0.6))); BM.ring(1.0); LEO.place(0.6, 4.6, 0, math.pi, 0.8); LEO.pose(aR=1.6, sR=0.1); cam_set(cam, (-1.2, 1.2, 3.6), (0.2, 6.5, 3.6), 32)
    if i == 1: N.place(-1.0, 0, 0, 0.3); LEO.place(1.2, 0.6, 0, -0.3, 0.8); cam_set(cam, (0.5, -5.5, 3.6), (0, 1, 3.4), 28)
    if i == 2: BM.place(10, 22, 0, -0.4, 1.0); BM.walk(1.0); BM.ring(2.0); cam_set(cam, (14, 4, 2.0), (10, 22, 7), 26)
    if i == 3: cam_set(cam, (0, 16, 5), (0, 40, 4), 26)
    if i == 4: BM.place(-5, 30, 0, 0.0, 1.0); BM.pose(tilt=-0.4); bpy.context.view_layer.update(); hp = BM.head.matrix_world.translation; cam_set(cam, hp + Vector((0.6, -4.5, 0.2)), hp, 40)
    W['snowfall'].update(cam, 2.0 + i)
for i in range(5):
    shot(i); SC.render.filepath = f'/home/claude/p12/out/tb_{i}.jpg'; SC.render.image_settings.file_format = 'JPEG'; bpy.ops.render.render(write_still=True)
print('done', round(time.time() - t0, 1), flush=True)
