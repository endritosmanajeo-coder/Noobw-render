# EVERY HUG SWAPS YOUR AGES (Noob W, 2026-12-21/22). New world: a sunny hillside village at golden hour (GPT village kit: dance floor,
# string lights, bunting, cake with 90 candles, stairs, terraces, olive + cypress trees, plaster houses), far hills + golden sky.
# Cast: Noob (kid -> 90), Grandma (90 -> little girl), the beanie neighbour, the coral dance teacher, villagers, salsa dancers (CMU mocap).
# Creepy extra: THE KNITTER, a huge knitted face with button eyes that appears in the golden swirl of every swap (and hides in the photo).
import sys, json, math, random, time, os; sys.path.insert(0, '/home/claude/bl')
from studio import *; import studio
import gptkit as GK, facekit as FK, mocap as MC, lipsync2 as LS
from mathutils import Vector
import soundfile as sf
P = '/home/claude/p23'; AS = '/home/claude/assets/'; SM = AS + 'facekit/seamless/'; SRC = AS + 'facekit/src/'
MODE = sys.argv[1] if len(sys.argv) > 1 else 'stills'
TM = json.load(open(P + '/build/timing.json')); LN = TM['lines']; END = TM['end']; WDS = TM['words']
def L(i): return LN[f'{i:02d}'][0]
def LE(i): return LN[f'{i:02d}'][1]
def WT(word, after=0.0, default=None):
    ws = (word,) if isinstance(word, str) else tuple(word)
    for w, t0, t1, who in WDS:
        if t0 >= after - 0.01 and w.lower().strip('.,!?:') in ws: return t0
    return after if default is None else default
a_, sr_ = sf.read(P + '/build/voice.wav'); hop = sr_ / FPS; nF = int(len(a_) / hop) + 2
rms = np.array([np.sqrt(np.mean(a_[int(i * hop):int((i + 1) * hop)] ** 2)) if int(i * hop) < len(a_) else 0 for i in range(nF)])
EN = np.clip(rms / (np.percentile(rms[rms > 0], 90) + 1e-9), 0, 1.5); MOUTH = LS.track(WDS, FPS, nF, EN)
def mouth(who, T): return MOUTH.get(who, {}).get(int(T * FPS))
_BL = {}
def blinking(T, seed):
    if seed not in _BL:
        r_ = random.Random(100 + seed); t_ = r_.uniform(0.3, 1.5); ev = []
        while t_ < 90:
            ev.append(t_)
            if r_.random() < 0.22: ev.append(t_ + 0.28)
            t_ += r_.uniform(1.6, 4.4)
        _BL[seed] = ev
    return any(0 <= T - e < 0.1 for e in _BL[seed])

# ---------------------------------------------------------------- scene
t0 = time.time(); SC = reset_scene((540, 960), 4); _c = SC.cycles; _c.max_bounces = 3; _c.diffuse_bounces = 1; _c.glossy_bounces = 1; _c.transparent_max_bounces = 6; _c.use_adaptive_sampling = False; _c.denoising_prefilter = 'FAST'
SC.view_settings.view_transform = 'AgX'
try: SC.view_settings.look = 'AgX - Punchy'
except Exception: pass
WRLD, WBG = sky_world(0.55, 14, 240); SUN = sun(3.2, 15, 238, (1.0, 0.78, 0.55))
def tex(p, scale, name, rough=0.8, tint=None):
    m = D.materials.new(name); m.use_nodes = True; nt = m.node_tree; N_ = nt.nodes; b = N_['Principled BSDF']
    tc = N_.new('ShaderNodeTexCoord'); mp = N_.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale,) * 3
    t = N_.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(p); t.projection = 'BOX'; t.projection_blend = 0.3
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], t.inputs['Vector'])
    if tint:
        mx = N_.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
        nt.links.new(t.outputs['Color'], mx.inputs['A']); mx.inputs['B'].default_value = (*lin(tint), 1); nt.links.new(mx.outputs['Result'], b.inputs['Base Color'])
    else: nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough; return m
M = {'plaster': tex(SM + 'plaster.png', 0.12, 'plaster'), 'roof': tex(SM + 'roof_tiles.png', 0.22, 'roof', 0.6), 'stone': tex(SM + 'stone.png', 0.16, 'stone'),
     'wood': tex(SM + 'planks.png', 0.2, 'wood', 0.7), 'metal': mat('#2b2b30', 0.4, metal=0.7), 'glass': mat('#8fc7e8', 0.05, spec=0.9), 'shutter': mat('#2a9d8f', 0.6),
     'leaf': mat('#5f9a3e', 0.8), 'flower': mat('#ff5fa2', 0.6), 'bark': mat('#6b4a2b', 0.9), 'lamp': mat('#ffe2a8', 0.3, emit=6.0), 'fabric': mat('#e63946', 0.5),
     'ribbon': mat('#ffd35c', 0.4), 'candle': mat('#f4f1ea', 0.5), 'flame': mat('#ff9a1a', 0.3, emit=5.0), 'frosting': mat('#ffc8dd', 0.35), 'cake': mat('#e9c46a', 0.7),
     'fabric2': mat('#457b9d', 0.6), 'trim': mat('#f1faee', 0.5), 'frame': mat('#c9a227', 0.35, metal=0.5)}
PLASTER2 = tex(SM + 'plaster.png', 0.12, 'plaster2', tint='#ffd2b0'); PLASTER3 = tex(SM + 'plaster.png', 0.12, 'plaster3', tint='#cfe8ff')
PHOTO_IMG = bpy.data.images.load(P + '/build/photo.png') if os.path.exists(P + '/build/photo.png') else None
def place(name, loc, yaw=0.0, scale=1.0, over=None):
    me = GK.load_glb(f'{AS}gpt3d/village/{name}.glb'); o = obj(name, me, loc, (0, 0, yaw), None, None, scale=(scale,) * 3)
    for s in o.material_slots:
        n = (s.material.name if s.material else 'stone').lower().split('.')[0]; s.link = 'OBJECT'
        if n == 'photo' and o.data.uv_layers: o.data.uv_layers.active_index = 0; o.data.uv_layers[0].active_render = True
        if n == 'photo': s.material = img_mat(PHOTO_IMG, 0.6, alpha=False, name='photo_im')[0] if PHOTO_IMG else mat('#d9cbb0', 0.8)
        else: s.material = (over or {}).get(n) or M.get(n) or mat('#cccccc', 0.6)
    return o
part('ground', (420, 420, 0.2), (0, 40, -0.1), M['stone'], None, bev=0.0)
GRASS = noise_mat('#6f9e3c', '#9cbf4a', 0.05, 0.9, 'grass')
for (x, y, sx, sy, sz) in ((-70, 95, 70, 40, 16), (40, 110, 80, 45, 22), (110, 80, 50, 30, 12), (-140, 70, 60, 35, 14), (0, 150, 120, 50, 30)):
    obj('hill', sphere_mesh(1.0, 48), (x, y, -2), (0, 0, 0), None, GRASS, scale=(sx, sy, sz))
FL = place('dance_floor', (0, 6, 0)); place('string_lights', (0, 6, 7.5)); place('bunting', (0, 14, 8.5)); place('string_lights', (0, -1, 7.2), 0.0, 1.0)
place('cafe_table', (14, -2, 0)); CAKE = place('birthday_cake', (14, -2, 3.34), 0.0, 0.7); place('presents', (17.6, 2.4, 0), 0.6); place('balloons', (17.8, -4.6, 0))
PF = place('photo_frame', (12.2, -0.6, 3.34), 0.4, 0.6); PF0 = (PF.location.copy(), PF.rotation_euler.copy(), PF.scale.copy())
place('house_a', (-14, 30, 0), 0.0); place('house_b', (8, 34, 0), 0.05, 1.0, {'plaster': PLASTER2}); place('house_a', (28, 32, 0), -0.08, 1.0, {'plaster': PLASTER3})
place('house_b', (-36, 44, 6.4), 0.1); place('house_a', (44, 46, 0), -0.2, 1.0, {'plaster': PLASTER2}); place('house_b', (-52, 26, 0), 0.4, 1.0, {'plaster': PLASTER3})
place('stairs_straight', (-26, 18, 0), math.pi / 2); place('terrace_wall', (22, 17, 0)); place('terrace_wall', (-40, 34, 0), 0.0)
for (x, y, s_) in ((-20, 8, 1.0), (30, 4, 0.9), (-30, -6, 1.1)): place('olive_tree', (x, y, 0), x * 0.1, s_)
for (x, y, s_) in ((20, 12, 1.0), (24, 14, 0.85), (-44, 12, 1.0), (36, 20, 0.9), (60, 60, 1.4), (-60, 64, 1.3)): place('cypress_tree', (x, y, 0), 0.4, s_)
for (x, y, r) in ((-9, -2, 0.0), (9, 13, math.pi), (-9, -16, 0.0), (12, -16, 0.0)): place('lamp_post', (x, y, 0), r)
place('bench', (-22, 4, 0), 1.2); place('cafe_table', (-12, -4, 0)); place('chair', (-9.6, -2.4, 0), 2.2); place('flower_basket', (-5, 22, 0)); place('flower_basket', (18, 22, 0)); place('chair', (16.5, 0.2, 0), 2.6)
# sky + far hills painting on cards that always sit behind the subject
SKY, _ = img_plane('sky', bpy.data.images.load(SRC + 'sky_golden.png'), 560, 190, (0, 300, 60), emit=1.0); SKY.visible_shadow = False
FAR, _ = img_plane('far', bpy.data.images.load(SRC + 'town_far_distant.png'), 300, 120, (0, 200, 30), emit=0.9); FAR.visible_shadow = False
for o_ in (SKY, FAR):
    b_ = o_.material_slots[0].material.node_tree.nodes['Principled BSDF']; b_.inputs['Base Color'].default_value = (0, 0, 0, 1); b_.inputs['Roughness'].default_value = 1.0
# the warning sign (drawn), on a post at the plaza entrance
from PIL import Image as PI, ImageDraw as PD, ImageFont as PFt
def make_sign():
    im = PI.new('RGBA', (512, 640), (255, 211, 92, 255)); d = PD.Draw(im); f1 = PFt.truetype('/root/.fonts/LuckiestGuy-Regular.ttf', 92); f2 = PFt.truetype('/root/.fonts/LuckiestGuy-Regular.ttf', 64)
    d.rectangle((10, 10, 502, 630), outline=(40, 30, 20, 255), width=16); d.text((256, 92), 'NO HUGS!', font=f1, fill=(200, 30, 30, 255), anchor='mm')
    for (cx, h) in ((170, 230), (340, 120)):                                   # a tall figure and a small figure
        d.ellipse((cx - 34, 470 - h - 70, cx + 34, 470 - h - 2), fill=(40, 30, 20, 255)); d.rectangle((cx - 40, 470 - h, cx + 40, 470), fill=(40, 30, 20, 255))
    for k, (a0, a1, y) in enumerate(((200, 340, 232), (20, 160, 300))):        # swap arrows
        d.arc((150, y - 80, 360, y + 80), a0, a1, fill=(200, 30, 30, 255), width=14)
    d.polygon(((352, 228), (378, 250), (340, 262)), fill=(200, 30, 30, 255)); d.polygon(((158, 304), (132, 282), (170, 270)), fill=(200, 30, 30, 255))
    d.text((256, 560), 'AGES SWAP', font=f2, fill=(40, 30, 20, 255), anchor='mm'); im.save(P + '/build/sign.png')
make_sign(); SIGN, _ = img_plane('sign', bpy.data.images.load(P + '/build/sign.png'), 3.2, 4.0, (7.0, -12.0, 5.2), rot=(0, 0, 0.25))
part('signpost', (0.25, 0.25, 4.0), (7.0, -11.88, 2.0), M['wood'], None, rot=(0, 0, 0.25))

# ---------------------------------------------------------------- the CITY, far west of the hills (Noob's home, morning)
CX, CY = -330.0, -40.0
def make_win():
    im = PI.new('RGB', (256, 256), (214, 210, 200)); d = PD.Draw(im)
    for (x0, y0) in ((22, 20), (150, 20), (22, 148), (150, 148)):
        for k in range(96): c = (int(70 + k * 0.9), int(100 + k * 0.8), int(150 + k * 0.6)); d.line((x0, y0 + k, x0 + 84, y0 + k), fill=c)
        d.rectangle((x0, y0, x0 + 84, y0 + 96), outline=(245, 245, 240), width=6); d.line((x0 + 42, y0, x0 + 42, y0 + 96), fill=(245, 245, 240), width=4)
    im.save(P + '/build/win.png')
make_win(); r_ = random.Random(21)
part('cityground', (240, 240, 0.2), (CX, CY, -0.1), noise_mat('#8d8a84', '#a3a09a', 0.3, 0.9, 'concrete'), None, bev=0.0)
part('street', (240, 16, 0.12), (CX, CY, 0.0), noise_mat('#34363b', '#45474c', 0.8, 0.95, 'asphalt'), None, bev=0.0)
WHITE = mat('#f2f2ee', 0.6); YEL = mat('#ffd35c', 0.6)
for x in range(-110, 110, 9): part('lane', (4.5, 0.35, 0.02), (CX + x, CY, 0.07), YEL, None, bev=0.0)
for k in range(8): part('zebra', (1.6, 13.0, 0.02), (CX + 18 + k * 3.2 - 11, CY, 0.08), WHITE, None, bev=0.0)
for sgn in (-1, 1): part('sidewalk', (240, 6.0, 0.4), (CX, CY + sgn * 11.0, 0.1), noise_mat('#c9c4ba', '#d9d4ca', 2.0, 0.9, 'pave'), None, bev=0.05)
PAL = ['#d9cbb0', '#9fb4c7', '#c97b63', '#7fb3a6', '#e0b85c', '#b9a3c9', '#8f9aa6', '#e6dccb']
for sgn in (-1, 1):
    x = CX - 118
    while x < CX + 112:
        w = r_.uniform(16, 28); h = r_.choice([38, 52, 66, 80, 96, 120]); dpt = r_.uniform(18, 26)
        bm = tex(P + '/build/win.png', 1 / 14, 'facade', 0.5, tint=r_.choice(PAL))
        part('tower', (w - 1.0, dpt, h), (x + w / 2, CY + sgn * (14.5 + dpt / 2), h / 2), bm, None, bev=0.3)
        part('roofcap', (w - 0.6, dpt + 0.4, 1.2), (x + w / 2, CY + sgn * (14.5 + dpt / 2), h + 0.6), mat('#5b5f66', 0.7), None, bev=0.2)
        x += w
for k, x in enumerate(range(-100, 110, 26)):
    for sgn in (-1, 1): place('lamp_post', (CX + x + (13 if sgn > 0 else 0), CY + sgn * 9.4, 0.3), 0.0 if sgn < 0 else math.pi)
for x in (-60, -20, 50, 90): place('olive_tree', (CX + x, CY - 10.5, 0.3), x * 0.1, 0.8)
CARS = []
for k, (col, lane, x0, v) in enumerate((('#e63946', -3.6, -90, 9.0), ('#2a9d8f', -3.6, -30, 9.0), ('#ffd35c', 3.6, 60, -8.0), ('#3f6fb5', 3.6, 10, -8.0), ('#f4a261', 3.6, -70, -8.0))):
    car = empty('car', (0, -900, 0)); body = mat(col, 0.25, spec=0.7)
    part('cbody', (8.0, 3.6, 2.0), (0, 0, 1.7), body, car, bev=0.45); part('ccab', (4.4, 3.3, 1.7), (-0.4, 0, 3.4), mat('#1c2733', 0.1, spec=0.9), car, bev=0.4)
    for (wx, wy) in ((-2.6, -1.8), (2.6, -1.8), (-2.6, 1.8), (2.6, 1.8)): obj('wheel', cyl_mesh(0.85, 0.6, 24, 0.1), (wx, wy, 0.85), (math.pi / 2, 0, 0), car, mat('#18181a', 0.8))
    CARS.append((car, lane, x0, v))
def cars(T):
    for car, lane, x0, v in CARS:
        x = ((x0 + v * T) + 110) % 220 - 110; car.location = (CX + x, CY + lane, 0.06); car.rotation_euler = (0, 0, 0 if v > 0 else math.pi)
BUS = Vector((CX + 14.0, CY - 10.0, 0.3))
part('shelter_roof', (9.0, 3.4, 0.35), (BUS.x, BUS.y - 1.0, 6.6), mat('#2f3640', 0.5), None, bev=0.1); part('shelter_back', (9.0, 0.15, 5.6), (BUS.x, BUS.y - 2.6, 3.6), M['glass'], None, bev=0.0)
for xx in (-4.3, 4.3): part('shelter_post', (0.25, 0.25, 6.4), (BUS.x + xx, BUS.y - 2.5, 3.3), mat('#2f3640', 0.5), None, bev=0.05)
SIGN2, _ = img_plane('sign2', bpy.data.images.load(P + '/build/sign.png'), 2.8, 3.5, (BUS.x - 6.6, BUS.y - 0.4, 5.4), rot=(0, 0, math.pi + 0.35)); part('signpost2', (0.22, 0.22, 3.8), (BUS.x - 6.6, BUS.y - 0.3, 1.9), mat('#2f3640', 0.5), None, rot=(0, 0, 0.35))
BILL, _ = img_plane('billboard', bpy.data.images.load(P + '/build/sign.png'), 20, 25, (CX - 40, CY - 14.3, 46), rot=(0, 0, math.pi), emit=0.6)
for (x, y, sx, sy, sz) in ((-215, -110, 50, 45, 26), (-170, -30, 40, 40, 20), (-130, 10, 40, 35, 14), (-250, 40, 60, 40, 30)):
    obj('hill2', sphere_mesh(1.0, 48), (x, y, -2), (0, 0, 0), None, GRASS, scale=(sx, sy, sz))
GIFT = empty('gift', (0, -900, 0)); part('giftbox', (1.2, 1.2, 1.0), (0, 0, 0.5), mat('#e63946', 0.5), GIFT, bev=0.08)
part('giftrib1', (1.25, 0.22, 1.04), (0, 0, 0.5), YEL, GIFT, bev=0.02); part('giftrib2', (0.22, 1.25, 1.04), (0, 0, 0.5), YEL, GIFT, bev=0.02)
SKYN = [n_ for n_ in WRLD.node_tree.nodes if n_.type == 'TEX_SKY'][0]
def light_for(city):          # morning city light vs golden afternoon in the town (0..1 blends)
    c = city; SUN.data.energy = lerp(3.2, 3.6, c); SUN.data.color = tuple(lerp(a, b, c) for a, b in zip((1.0, 0.78, 0.55), (1.0, 0.95, 0.88)))
    SUN.rotation_euler = (math.radians(90 - lerp(15, 44, c)), 0, math.radians(lerp(238, 268, c))); SKYN.sun_elevation = math.radians(lerp(14, 38, c))
    SKY.hide_render = c > 0.5; FAR.hide_render = c > 0.5

# ---------------------------------------------------------------- cast
SOFT = '#f3d36b'
CAST = dict(noobw=dict(shirt='#0d69ac', pants='#4b974b', logo='W', phones=True, face='smile'),
            gran=dict(skin=SOFT, shirt='#8e5bb5', pants='#8e5bb5', arms='shirt', face='smile'),
            girl=dict(skin=SOFT, shirt='#8e5bb5', pants='#8e5bb5', arms='shirt', face='smile'),
            nb=dict(skin='#6b4423', shirt='#ff7a1a', pants='#3f6fb5', arms='shirt', face='smug'),
            dt=dict(skin='#ff8a75', shirt='#1fb5ad', pants='#1fb5ad', arms='shirt', face='smile'),
            e1=dict(skin='#ffdbac', shirt='#e9c46a', pants='#264653', arms='shirt', face='smile'),
            e2=dict(skin='#c68642', shirt='#e76f51', pants='#2a9d8f', arms='shirt', face='smile'),
            e3=dict(skin='#e0ac69', shirt='#6d6875', pants='#3d405b', arms='shirt', face='smile'),
            e4=dict(skin='#8d5524', shirt='#f4a261', pants='#457b9d', arms='shirt', face='smile'))
C = {k: Char(k, v) for k, v in CAST.items()}; N, GM, YG, NB, DT, E1, E2, E3, E4 = (C[k] for k in CAST)
FLORAL = tex(SM + 'fabric_floral.png', 0.9, 'floral', tint='#d9b3ff'); KNIT = tex(SM + 'fabric_knit.png', 1.2, 'knit', 0.9, tint='#c9a6e8')
TRACK = tex(SM + 'fabric_tracksuit.png', 1.0, 'track', tint='#7fe0d8'); FLAN = tex(SM + 'fabric_flannel.png', 1.0, 'flannel')
GRAN_OUT = [('cardigan_torso', ['body'], {'fabric': KNIT, 'trim': '#f4f1ea', 'button': '#ffd35c'}), ('cardigan_sleeve', ['armL', 'armR'], {'fabric': KNIT, 'trim': '#f4f1ea'}),
            ('dress_skirt', ['body'], {'fabric': FLORAL, 'trim': '#f4f1ea', 'fabric2': FLORAL}), ('shoe_dance', ['legL', 'legR'], {'fabric': '#d62828', 'sole': '#3b2a1e', 'trim': '#8e1b1b', 'button': '#ffd35c', 'fabric2': '#d62828'})]
GK.outfit(GM, GRAN_OUT, skin=SOFT); GK.hair(GM, 'hair_gran_bun', '#e6e6ea', accent='#ff6fae'); GK.glasses(GM)
YG_PIECES = GK.outfit(YG, GRAN_OUT, skin=SOFT); GK.hair(YG, 'hair_gran_bun', '#6b3e1e', accent='#ff6fae'); GK.glasses(YG)
for o in YG_PIECES:                                     # Grandma's clothes are now far too big for her
    o.scale = (o.scale.x * 1.22, o.scale.y * 1.22, o.scale.z * (1.12 if 'skirt' in o.name else 1.22))
    if 'shoe' in o.name: o.scale = (o.scale.x * 1.25, o.scale.y * 1.35, o.scale.z * 1.1)
YG_SKIRT = [o for o in YG_PIECES if 'skirt' in o.name][0]; GM_SKIRT = [o for o in D.objects if o.name.startswith('gran_dress_skirt')][0]
for o in D.objects:
    if o.name.startswith('girl_glasses'): o.scale = (o.scale.x * 1.3, o.scale.y * 1.3, o.scale.z * 1.3); o.location.z -= 0.08
GK.outfit(NB, [('puffer_torso', ['body'], {'fabric': '#ff7a1a', 'fabric2': '#ff7a1a', 'trim': '#2b2b2b', 'metal': '#cccccc'}), ('puffer_sleeve', ['armL', 'armR'], {'fabric': '#ff7a1a', 'trim': '#2b2b2b'})], skin='#6b4423')
GK.hair(NB, 'hat_beanie', '#2e9e4a', hat='#2e9e4a')
GK.outfit(DT, [('track_jacket_torso', ['body'], {'fabric': TRACK, 'fabric2': '#ffffff', 'trim': '#ffffff', 'metal': '#dddddd'}), ('track_sleeve', ['armL', 'armR'], {'fabric': TRACK, 'trim': '#ffffff'}),
               ('track_pants_leg', ['legL', 'legR'], {'fabric': TRACK, 'fabric2': '#ffffff', 'trim': '#ffffff'}), ('shoe_dance', ['legL', 'legR'], {'fabric': '#e9c46a', 'sole': '#3b2a1e', 'trim': '#c9a227', 'button': '#ffffff', 'fabric2': '#e9c46a'})], skin='#ff8a75')
GK.hair(DT, 'hair_curly_kid', '#f4f4f4')
GK.outfit(E1, [('apron_torso', ['body'], {'fabric': '#f4f1ea', 'fabric2': '#e76f51', 'trim': '#e76f51'})]); GK.hair(E1, 'hair_long_wavy', '#7a4a2a')
GK.outfit(E2, [('overalls_torso', ['body'], {'fabric': '#3f6fb5', 'button': '#ffd35c', 'metal': '#cccccc', 'trim': '#2b4f8a'}), ('overalls_leg', ['legL', 'legR'], {'fabric': '#3f6fb5', 'trim': '#2b4f8a'})]); GK.hair(E2, 'hair_space_buns', '#2b1a10', accent='#ff6fae')
GK.outfit(E3, [('cardigan_torso', ['body'], {'fabric': FLAN, 'trim': '#3d405b', 'button': '#e9c46a'}), ('cardigan_sleeve', ['armL', 'armR'], {'fabric': FLAN, 'trim': '#3d405b'})]); GK.hair(E3, 'hair_old_man_sides', '#dcdcdc')
GK.outfit(E4, [('hoodie_torso', ['body'], {'fabric': '#f4a261', 'fabric2': '#e76f51', 'trim': '#ffffff'}), ('hoodie_sleeve', ['armL', 'armR'], {'fabric': '#f4a261', 'trim': '#ffffff'})]); GK.hair(E4, 'hair_curly_kid', '#1a1a1a')
BP = GK.wear(N, 'backpack', 'body', {'fabric': '#e63946', 'fabric2': '#1d3557', 'metal': '#cccccc', 'trim': '#ffd35c', 'button': '#ffd35c'})
CANE = GK.prop('cane_w', 2.6, {'wood': '#8a5a2b', 'metal': '#c9a227', 'carve': '#f4f1ea'}, (0, -900, 0)); CANE.parent = None
_cz = [v.co.z for v in CANE.data.vertices]; CANE_MIN, CANE_H = min(_cz), max(_cz) - min(_cz)
# Noob's headphones on a pivot so they can slip down his old head
PHP = empty('phones_pivot', (0, 0, 0.62), N.neck)
for o in [o for o in D.objects if o.name.startswith('noobw_') and any(k in o.name for k in ('_band', '_cup', '_pad'))]:
    mw = o.matrix_world.copy(); o.parent = PHP; bpy.context.view_layer.update(); o.matrix_world = mw
# THE KNITTER: a huge knitted face with button eyes and a stitched grin
KN = empty('knitter', (0, -900, 0)); KNM = tex(SM + 'fabric_knit.png', 0.9, 'knitm', 0.95, tint='#8f8697'); BTN = mat('#5a0f14', 0.35); HOLE = mat('#120406', 0.9); PUP = mat('#ff3b2f', 0.3, emit=6.0)
obj('kn_head', sphere_mesh(1.0, 48), (0, 0, 0), (0, 0, 0), KN, KNM, scale=(3.2, 2.2, 3.8))
for x in (-1.25, 1.25):
    obj('kn_eye', cyl_mesh(0.78, 0.25, 40, 0.06), (x, -2.12, 0.9), (math.pi / 2, 0, 0), KN, BTN)
    for (hx, hz) in ((-0.22, 0.22), (0.22, 0.22), (-0.22, -0.22), (0.22, -0.22)): obj('kn_hole', cyl_mesh(0.11, 0.1, 16), (x + hx, -2.26, 0.9 + hz), (math.pi / 2, 0, 0), KN, HOLE)
    obj('kn_pupil', sphere_mesh(0.07, 12), (x + 0.22, -2.3, 1.12), (0, 0, 0), KN, PUP)
for k in range(11):
    a = math.radians(-60 + 12 * k); obj('kn_stitch', box_mesh(0.12, 0.08, 0.55, 0.02), (2.0 * math.sin(a), -2.0 * math.cos(a) * 0.98 - 0.05, -1.1 - 0.75 * math.cos(a) + 0.75), (0, a * 0.6, 0), KN, HOLE)
for k in range(9): obj('kn_yarn', box_mesh(0.09, 0.09, 4.5, 0.02), (-2.0 + 0.5 * k, -1.2, -4.8 - 0.4 * (k % 3)), (0.1 * math.sin(k), 0.15 * math.cos(k), 0), KN, KNM)
# golden swirl particles
GOLD = mat('#ffb627', 0.3, emit=3.5); SPARK = [obj('spark', sphere_mesh(0.045, 8), (0, -900, 0), (0, 0, 0), None, GOLD) for _ in range(110)]
KEY = light('AREA', (0, 0, -50), 0, (1.0, 0.85, 0.7), 3.0, name='key')
for a_v in ('visible_camera', 'visible_glossy', 'visible_transmission'):
    try: setattr(KEY, a_v, False)
    except Exception: pass
CL = {k: MC.Clip(f'{AS}mocap/{k}.bvh') for k in ('142_07', '137_33', '142_09', '79_69', '60_01', '61_01', '60_02', '61_02', '142_15', '13_14')}
CURT = [0.0]
_pose0 = Char.pose
def _alive(self, **kw):                      # breathing, sway and small head moves on every procedural pose
    T = CURT[0]; sd = (sum(map(ord, self.name)) % 17) * 0.37
    for k_, amp, f_, o_ in (('up', 0.035, 0.5, 0), ('tilt', 0.04, 0.4, 1), ('yaw', 0.05, 0.35, 2), ('side', 0.015, 0.3, 3), ('aL', 0.03, 0.45, 4), ('aR', 0.03, 0.45, 5)):
        kw[k_] = kw.get(k_, 0.0) + amp * wob(T, f_, sd + o_)
    kw['bob'] = kw.get('bob', 0.0) + 0.025 * math.sin(T * 2 * math.pi * 0.28 + sd)
    _pose0(self, **kw)
Char.pose = _alive
cam = make_cam()
for m_ in D.materials: m_.cycles.emission_sampling = 'NONE'
print('built', round(time.time() - t0, 1), 'objects', len(D.objects), flush=True)

# ---------------------------------------------------------------- helpers
FZ = 0.743                                   # dance floor surface
NS, OS_, GS, YS = 0.8, 0.85, 0.95, 0.6       # Noob kid, Noob old, Grandma, little Grandma
OLD = [False]
def yaw_to(dx, dy): return math.atan2(dx, -dy)
def head(ch): bpy.context.view_layer.update(); return ch.head.matrix_world.translation.copy()
def shoot(pos, look, lens, **kw): cam_set(cam, pos, look, lens, **kw)
def key(pos, look, e=300, col=(1.0, 0.85, 0.7)):
    KEY.location = pos; KEY.data.energy = e; KEY.data.color = col; KEY.rotation_euler = (Vector(look) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
def backdrop():
    bpy.context.view_layer.update(); cp = cam.matrix_world.translation; d = cam.matrix_world.to_quaternion() @ Vector((0, 0, -1)); d.z = 0
    if d.length < 1e-3: d = Vector((0, 1, 0))
    d.normalize(); yaw = math.atan2(-d.x, d.y)
    SKY.location = cp + d * 290 + Vector((0, 0, 55)); SKY.rotation_euler = (0, 0, yaw)
    FAR.location = cp + d * 190 + Vector((0, 0, 22)); FAR.rotation_euler = (0, 0, yaw)
def face(ch, T, eyes='happy', who=None, rest='smile', style='kid', brows='brow_neutral', extras=(), look=(0, 0), seed=0, blink=True):
    m = FK.talk_mouth(mouth(who, T), style, rest) if who else rest
    kw = dict(eyes=eyes, mouth=m, brows=brows, extras=tuple(extras), look=look, t=T)
    if blink and blinking(T, seed): kw['blink'] = True
    FK.set_face(ch, **kw)
def noob_face(T, eyes='happy', who=None, rest='smile', extras=(), look=(0, 0), brows='brow_neutral'):
    if OLD[0]: face(N, T, 'eyes_old' if eyes not in ('eyes_old_teary', 'eyes_old_smile') else eyes, who, rest if rest.startswith('mouth_old') else 'mouth_old_smile', 'kid', 'brow_old', ('wrinkles', 'moustache', 'crows_feet') + tuple(extras), look, 1, False)
    else: face(N, T, eyes, who, rest, 'kid', brows, extras, look, 1)
def gran_face(T, eyes='eyes_old_smile', who=None, rest='mouth_old_smile', extras=()):
    face(GM, T, eyes, who, rest, 'lips', None, ('wrinkles', 'cheeks') + tuple(extras), seed=2, blink=False)
def girl_face(T, eyes='lash_happy', who=None, rest='grin', extras=()):
    face(YG, T, eyes, who, rest, 'kid', None, ('freckles', 'cheeks') + tuple(extras), seed=3)
BPK = [o for o in D.objects if o.name.startswith('noobw_backpack')]
def old_noob(on):
    for o in BPK: o.hide_render = on
    OLD[0] = on; PHP.rotation_euler = (-0.38, 0.0, 0.0) if on else (0, 0, 0); PHP.location = (0, 0, 0.67) if on else (0, 0, 0.62)
def cane(ch, on=True, side='R'):
    """the W walking stick, standing on the ground with its handle in the hand"""
    if not on: CANE.location = (0, -900, 0); return
    bpy.context.view_layer.update(); hand = ch.sh[side].matrix_world @ Vector((0, 0, -1.8)); gz = ch.root.location.z; h = max(0.6, hand.z - gz)
    s_ = h / CANE_H; CANE.scale = (s_, s_, s_); CANE.location = (hand.x, hand.y, gz - CANE_MIN * s_); CANE.rotation_euler = (0, 0, ch.root.rotation_euler.z)
def cane_top():
    bpy.context.view_layer.update(); return CANE.location + Vector((0, 0, (CANE_MIN + CANE_H * 0.92) * CANE.scale.z))
def gold(center, k, T, r0=2.2, h=7.0, n=110):
    if k <= 0:
        for s in SPARK: s.location = (0, -900, 0)
        return
    for i, s in enumerate(SPARK[:n]):
        u = (i / n + T * 0.35) % 1.0; a = i * 2.39996 + T * 3.2; r = r0 * (0.4 + 0.6 * math.sin(math.pi * u)) * (0.6 + 0.4 * k)
        s.location = center + Vector((r * math.cos(a), r * math.sin(a), u * h * k)); sc = 0.6 + 0.8 * math.sin(math.pi * u); s.scale = (sc, sc, sc)
def knitter(pos, k, T, yaw=0.0):
    if k <= 0: KN.location = (0, -900, 0); return
    KN.location = pos + Vector((0.25 * wob(T, 0.5, 1), 0, 0.3 * wob(T, 0.4, 2))); s_ = 0.2 + 0.8 * eout(k); KN.scale = (s_, s_, s_); KN.rotation_euler = (0.05 * wob(T, 0.6, 3), 0.12 * math.sin(T * 1.3), yaw)
def hug(a, b, ka=1.0, kb=1.0):
    a.pose(aL=1.3 * ka, aR=1.3 * ka, sL=0.15 * ka, sR=0.15 * ka, up=-0.05, lean=0.1 * ka, tilt=0.15 * ka)
    b.pose(aL=1.45 * kb, aR=1.45 * kb, sL=0.1 * kb, sR=0.1 * kb, up=0.25 * kb, lean=0.06 * kb, tilt=-0.12 * kb)
def pair(a, sa, b, sb, cx, cy, z, yaw):
    """two characters facing each other along the yaw axis, touching chests (a at -, b at +)"""
    d = 0.5 * sa + 0.5 * sb + 0.12; fx, fy = math.sin(yaw), -math.cos(yaw)
    a.place(cx - fx * d / 2, cy - fy * d / 2, z, yaw, sa); b.place(cx + fx * d / 2, cy + fy * d / 2, z, yaw + math.pi, sb)
def skirt_swing(o, clip, t, gain=1.0):
    """follow-through on a skirt: the hem lags behind the body's lean and bounce (driver = lean + bob only, never travel)"""
    def st(tt):
        p = MC.pose_at(clip, max(0.0, tt)); e = p['body'].to_euler(); return (e.x, e.y, p['dz'])
    import bounce as BO
    r = BO.lag_rotation(st, t, freq=2.4, damping=0.32, gain=1.0)
    o.rotation_euler = (max(-0.35, min(0.35, gain * (0.8 * r[0] + 0.25 * r[2]))), max(-0.35, min(0.35, gain * 0.8 * r[1])), 0)
def mocap(ch, k, t, x, y, z, yaw, s, **kw): MC.apply(ch, CL[k], t, x, y, z, yaw, s, **kw)
def park():
    park_all(); KEY.data.energy = 0; gold(None, 0, 0); knitter(None, 0, 0); cane(None, False); old_noob(False)
    for o in BPK: o.hide_render = False
    PF.location, PF.rotation_euler, PF.scale = PF0[0].copy(), PF0[1].copy(), PF0[2].copy(); YG_SKIRT.rotation_euler = (0, 0, 0); GM_SKIRT.rotation_euler = (0, 0, 0)
    BP.location = (0, 0, 0); BP.rotation_euler = (0, 0, 0)
    for o in D.objects:
        if o.name.startswith('noobw_backpack'): o.hide_render = False
def flames(T, on=1.0):
    b_ = M['flame'].node_tree.nodes['Principled BSDF']; b_.inputs['Emission Strength'].default_value = on * 5.0 * (0.8 + 0.2 * math.sin(T * 23) * math.sin(T * 7.7))
H = Vector((2.0, 3.0, FZ))                   # the hug spot on the dance floor, string lights above
STB = Vector((-19.0, 18.0, 0.0))             # bottom of the big stairs (they climb toward -x)

# ---------------------------------------------------------------- shots
def hook_frame(t, d, T, ang0, ang1, lens=30):   # old Noob hugging the tiny laughing girl in Grandma's clothes, golden swirl, orbit
    old_noob(True); pair(N, OS_, YG, YS, H.x, H.y, H.z, 0.35); hug(N, YG, 1.0, 1.0); noob_face(T, 'eyes_old_smile', None, 'mouth_old_smile'); girl_face(T, 'lash_happy', None, 'grin', ('sparkles' if False else 'cheeks',))
    hp = head(N); gp = head(YG); ctr = (hp + gp) / 2 + Vector((0, 0, -0.15)); k = eio(seg(t, 0, d)); a = lerp(ang0, ang1, k); r = lerp(6.6, 5.6, k)
    gold(ctr + Vector((0, 0, -2.6)), 1.0, T, 2.6, 6.0); shoot(ctr + Vector((r * math.sin(a), -r * math.cos(a), lerp(0.4, 1.2, k))), ctr, lens, shake=0.002, t=T)
    key(ctr + Vector((3, -4, 3)), ctr, 260, (1.0, 0.8, 0.55)); flames(T)
def c00(t, d, T): hook_frame(t, d, T, -0.1, 0.75, lerp(26, 32, eout(seg(t, 0, 0.5))))
def s01(t, d, T):   # "Every hug swaps your ages.": AERIAL DESCENT between the city towers down to the busy street
    cars(T); k = eio(t / d)
    for ch, x, y, ph in ((E1, 2, -8.6, 0), (E2, 6, -9.2, 1), (E3, 22, 8.8, 2), (E4, 26, 9.4, 3)): ch.place(CX + x + 0.7 * T * (1 if ph % 2 else -1), CY + y, 0.3, yaw_to(1 if ph % 2 else -1, 0), 1.0 if ph % 2 == 0 else 0.72); ch.walk(T * 6 + ph, 0.45)
    shoot(Vector((CX - lerp(70, 28, k), CY + lerp(6, 1, k), lerp(140, 12, k))), Vector((CX + lerp(-10, 10, k), CY + lerp(0, -4, k), lerp(0, 5, k))), lerp(16, 22, k), roll=lerp(0.25, 0.0, k), shake=0.001, t=T)
def s02(t, d, T):   # "That's why nobody here hugs...": SIDE TRACK along the sidewalk, people bump ELBOWS instead of hugging, a car whips past
    cars(T); k = eio(t / d)
    for (a, sa, b, sb, x) in ((E1, 1.0, E2, 0.72, -10.0), (E3, 1.0, E4, 0.72, -3.5)):
        pair(a, sa, b, sb, CX + x, CY - 11.0, 0.3, math.pi / 2); bump = max(0, math.sin(min(1, t / (0.6 * d)) * math.pi))
        a.pose(aR=0.4, sR=0.9 + 0.5 * bump, up=0.1, lean=-0.05); b.pose(aL=0.4, sL=0.9 + 0.5 * bump, up=0.25)
        face(a, T, 'happy', None, 'smile', seed=4); face(b, T, 'happy', None, 'grin', seed=5)
    pass
    key(Vector((CX - 7, CY - 4, 7)), Vector((CX - 7, CY - 11, 3)), 500, (1, 0.95, 0.9)); shoot(Vector((CX + lerp(-12.5, -1.5, k), CY - 2.6, 4.4)), Vector((CX + lerp(-9.5, -4.0, k), CY - 11.0, 4.0)), 18, shake=0.0015, t=T)
def s03(t, d, T):   # "...hugs their grandparents.": QUICK ZOOM into the NO HUGS sign at the bus stop, Noob waits with Grandma's present
    cars(T); N.place(BUS.x - 3.6, BUS.y - 0.6, 0.3, yaw_to(-0.6, 1), NS); N.pose(aL=1.1, aR=1.1, up=0.1); noob_face(T, 'happy', look=(-8, 6))
    bpy.context.view_layer.update(); GIFT.location = N.root.matrix_world @ Vector((0, -1.3, 2.4)); GIFT.rotation_euler = (0, 0, N.root.rotation_euler.z); GIFT.scale = (0.8 * NS / 0.8,) * 3
    k = eout(seg(t, 0, 0.55 * d)); sp = Vector((BUS.x - 6.6, BUS.y - 0.4, 5.4)); dv = Vector((-math.sin(0.35), math.cos(0.35), 0))
    key(Vector((BUS.x - 4, BUS.y + 6, 7)), Vector((BUS.x - 4, BUS.y, 3)), 450, (1, 0.95, 0.9)); shoot(sp + dv * lerp(15, 6.0, k) + Vector((lerp(2.0, 0.6, k), 0, lerp(-2.4, -0.8, k))), sp + Vector((lerp(2.0, 1.4, k), 0, lerp(-1.6, -0.9, k))), lerp(22, 32, k), shake=0.003 * (1 - k), t=T); 
def s04(t, d, T):   # "My grandma was turning ninety...": TRAVEL - the camera rockets up out of the city, over the green hills and dives into Grandma's town, onto the cake
    k = eio(t / d); light_for(1 - seg(k, 0.25, 0.75)); cars(T); flames(T)
    GM.place(11.0, 0.8, 0, yaw_to(-0.3, -1), GS); GM.pose(up=0.1, lean=0.12, aR=0.25); cane(GM); gran_face(T, 'eyes_old_smile')
    N.place(8.6, -0.2, 0, yaw_to(0.6, -1), NS); N.pose(up=0.25, aL=0.2); noob_face(T, 'happy', None, 'grin', look=(10, 0))
    pts = [Vector((CX + 10, CY - 2, 8)), Vector((CX + 60, CY + 5, 95)), Vector((-200, -20, 80)), Vector((-80, -15, 55)), Vector((2, -16, 16)), Vector((13.6, -6.2, 6.2))]
    def cr(u):
        u = min(0.9999, max(0.0, u)) * (len(pts) - 1); i = int(u); f = u - i; p = [pts[max(0, i - 1)], pts[i], pts[min(len(pts) - 1, i + 1)], pts[min(len(pts) - 1, i + 2)]]
        return 0.5 * ((2 * p[1]) + (-p[0] + p[2]) * f + (2 * p[0] - 5 * p[1] + 4 * p[2] - p[3]) * f * f + (-p[0] + 3 * p[1] - 3 * p[2] + p[3]) * f ** 3)
    c = cr(k); ahead = cr(k + 0.06); look = ahead.lerp(Vector((14, -2, 4.0)), seg(k, 0.7, 1.0)); look.z -= lerp(8, 0, seg(k, 0.5, 1.0))
    shoot(c, look, lerp(20, 30, seg(k, 0.7, 1.0)), roll=0.18 * math.sin(k * math.pi), t=T); key(Vector((14, -6, 8)), Vector((14, -2, 4)), 200 * seg(k, 0.7, 1.0))
def s05(t, d, T):   # "...tomorrow.": ORBIT reveal of Grandma by her cake, Noob beside her, both smiling
    flames(T); GM.place(11.0, 0.8, 0, yaw_to(-0.3, -1), GS); GM.pose(up=0.1, lean=0.12, aR=0.25); cane(GM); gran_face(T, 'eyes_old_smile')
    N.place(8.6, -0.2, 0, yaw_to(0.6, -1), NS); N.pose(up=0.25, aL=0.2); noob_face(T, 'happy', None, 'grin', look=(10, 0))
    gp = head(GM); k = eio(t / d); a = lerp(-0.7, -0.2, k); shoot(gp + Vector((7.5 * math.sin(a), -7.5 * math.cos(a), -0.8)), gp + Vector((-1.2, 0, -0.9)), 30, t=T); key(gp + Vector((2, -4, 2)), gp, 250)
def s06(t, d, T):   # "She couldn't even climb the stairs...": STAIR-LEVEL angle, her foot struggles at the first step
    flames(T); tr = 0.06 * math.sin(T * 31); GM.place(STB.x + 0.6, STB.y, 0, yaw_to(-1, 0), GS); GM.pose(lL=0.55 + 0.12 * math.sin(T * 2.2) + tr, lean=0.32, up=-0.15, aR=0.5); cane(GM)
    gran_face(T, 'eyes_old_teary'); N.place(STB.x + 2.6, STB.y + 2.8, 0, yaw_to(-1, -0.6), NS); N.pose(up=0.15, aL=0.4); noob_face(T, 'sad', look=(-10, 0))
    gp = head(GM); k = eio(t / d); shoot(Vector((STB.x + lerp(7.5, 6.0, k), STB.y - 2.2, 1.4)), Vector((STB.x - 4.0, STB.y + 0.3, lerp(3.2, 3.8, k))), 24, shake=0.0015, t=T); key(gp + Vector((-3, -4, 2)), gp, 200)
def s07(t, d, T):   # "...anymore.": MACRO PUSH onto the faded W carved in her walking stick (the rewatch clue)
    flames(T); GM.place(STB.x + 0.6, STB.y, 0, yaw_to(-1, 0), GS); GM.pose(lean=0.3, up=-0.15, aR=0.5); cane(GM)
    cp = cane_top(); k = eio(t / d)
    shoot(cp + Vector((-lerp(1.3, 1.0, k), -lerp(1.05, 0.8, k), 0.35)), cp, lerp(42, 55, k), t=T); key(cp + Vector((1, -2, 1)), cp, 90)
def s08(t, d, T):   # GRANDMA: "I wish I could dance again.": OVER HER SHOULDER toward the salsa dancers under the string lights
    flames(T); GM.place(-2.0, -8.5, 0, yaw_to(0.15, 1), GS); GM.pose(up=0.2, lean=0.1, aR=0.4); cane(GM); gran_face(T, 'eyes_old_teary', 'gm')
    for (a, b, ca, cb, x, y, ph) in ((DT, E3, '60_01', '61_01', -3.0, 7.0, 0.0), (E1, NB, '60_02', '61_02', 3.5, 4.0, 2.0)):
        mocap(a, ca, ph + T, x, y, FZ, 0.0, 0.42, absolute=True); mocap(b, cb, ph + T, x, y, FZ, 0.0, 0.42, absolute=True)
        a.root.scale = (0.95,) * 3; b.root.scale = (0.95,) * 3
    gp = head(GM); k = eio(t / d); shoot(gp + Vector((lerp(1.6, 1.0, k), lerp(-3.6, -2.6, k), 0.9)), Vector((0, 5.5, 3.2)), lerp(30, 36, k), t=T)
def s09(t, d, T):   # "Just once.": CLOSE-UP of Grandma, a tear, lips moving; slow push
    flames(T); GM.place(-2.0, -8.5, 0, yaw_to(0.15, 1), GS); GM.pose(up=0.12, lean=0.08, aR=0.4); cane(GM); gran_face(T, 'eyes_old_teary', 'gm', extras=('tear',))
    gp = head(GM); k = eio(t / d); fwd = Vector((math.sin(yaw_to(0.15, 1)), -math.cos(yaw_to(0.15, 1)), 0))
    shoot(gp + fwd * lerp(4.4, 3.4, k) + Vector((0.6, 0, 0.1)), gp + Vector((0, 0, 0.05)), 40, t=T); key(gp + fwd * 3 + Vector((2, 0, 2)), gp, 160, (1.0, 0.8, 0.6))
def s10(t, d, T):   # "Everyone said I'd waste...": DUTCH ANGLE, the beanie neighbour blocks Noob's path, arms out, head shaking
    flames(T); N.place(-6, -14, 0, yaw_to(0, 1), NS); N.pose(up=0.2); noob_face(T, 'sad', look=(0, 6))
    NB.place(-6, -10.8, 0, yaw_to(0, -1), NS); NB.pose(sL=1.3, sR=1.3, yaw=0.35 * math.sin(T * 9), up=0.1); face(NB, T, 'determined', None, 'frown', brows='brow_angry', seed=6)
    hp = head(NB); k = eio(t / d); shoot(hp + Vector((lerp(6.0, 5.2, k), lerp(-7.4, -6.6, k), -1.3)), hp + Vector((-0.8, 0, -0.5)), 28, roll=0.22, shake=0.002, t=T)
def s11(t, d, T):   # "...my whole childhood.": FAST PAN across the teacher and the villagers shaking their heads at him
    flames(T)
    for i, (ch, x, s_) in enumerate(((DT, -1.0, 1.1), (E3, 1.8, 1.0), (E1, 4.6, 1.0), (E4, 7.0, 0.72))):
        ch.place(x, -6.5, 0, yaw_to(0, -1), s_); ch.pose(aL=0.6, aR=0.6, sL=-0.2, sR=-0.2, yaw=0.3 * math.sin(T * 7 + i), up=-0.05); face(ch, T, 'suspicious', None, 'frown', brows='brow_one', seed=7 + i)
    k = eio(t / d); shoot(Vector((lerp(-2, 7, k), -18.0, 3.6)), Vector((lerp(0, 5, k), -6.5, 4.0)), 28, shake=0.002, t=T)
def s12(t, d, T):   # "But she spent hers...": OVERHEAD, Grandma sews up Noob's torn backpack on the cafe table, Noob watching
    flames(T, 0.0); GM.place(-12.0, -2.4, 0, yaw_to(0, -1), GS); s_ = math.sin(T * 6); GM.pose(aL=1.0 + 0.12 * s_, aR=1.1 - 0.12 * s_, sL=-0.3, sR=-0.3, up=-0.35, lean=0.18); gran_face(T, 'eyes_old_smile')
    for o in D.objects:
        if o.name.startswith('noobw_backpack'): o.hide_render = True
    BPT.location = (-12.0, -4.0, 3.36); BPT.rotation_euler = (math.pi / 2, 0, 0.3); N.place(-9.2, -6.4, 0, yaw_to(-1, 0.8), NS); N.pose(up=0.3); noob_face(T, 'happy', look=(-6, 6))
    k = eio(t / d); shoot(Vector((lerp(-12.6, -11.6, k), lerp(-7.0, -6.0, k), lerp(14, 11.5, k))), Vector((-11.8, -3.6, 3.3)), 26, roll=lerp(-0.4, -0.2, k), t=T); key(Vector((-12, -6, 10)), Vector((-12, -4, 3.3)), 220)
def s13(t, d, T):   # "...taking care of me.": CLOSE on Noob as he notices her trembling hands (foreground, shaking)
    flames(T, 0.0); GM.place(-12.0, -2.4, 0, yaw_to(0, -1), GS); tr = 0.05 * math.sin(T * 37); GM.pose(aL=1.05 + tr, aR=1.15 - tr, sL=-0.3, sR=-0.3, up=-0.35, lean=0.18); gran_face(T, 'eyes_old_smile')
    for o in D.objects:
        if o.name.startswith('noobw_backpack'): o.hide_render = True
    BPT.location = (-12.0, -4.0, 3.36); BPT.rotation_euler = (math.pi / 2, 0, 0.3)
    N.place(-9.6, -5.6, 0, yaw_to(-1, 0.9), NS); N.pose(up=-0.2, tilt=0.1); noob_face(T, 'teary', look=(-4, -8), brows='brow_sad')
    hp = head(N); f = Vector((math.sin(yaw_to(-1, 0.9)), -math.cos(yaw_to(-1, 0.9)), 0)); k = eio(t / d); shoot(hp + f * lerp(2.1, 1.75, k) + Vector((f.y, -f.x, 0)) * 0.5 + Vector((0, 0, 0.15)), hp + Vector((0, 0, -0.15)), 30, t=T); key(hp + f * 2 + Vector((0, 0, 2)), hp, 160)
def s14(t, d, T):   # "So I hugged her...": LOW ANGLE, Noob touches his headphones (his sign), then opens his arms wide
    flames(T); GM.place(H.x + 1.6, H.y + 0.9, H.z, yaw_to(-1, -0.4), GS); GM.pose(up=0.1, lean=0.1, aR=0.3); cane(GM); gran_face(T, 'eyes_old_teary')
    N.place(H.x - 1.4, H.y - 0.6, H.z, yaw_to(1, 0.4), NS); k1 = eout(seg(t, 0, 0.35 * d)); k2 = back(seg(t, 0.45 * d, 0.85 * d))
    N.pose(aL=lerp(0, 2.7, k1) * (1 - k2) + 0.6 * k2, aR=lerp(0, 2.7, k1) * (1 - k2) + 0.6 * k2, sL=1.25 * k2, sR=1.25 * k2, up=0.2); noob_face(T, 'determined' if k2 < 0.5 else 'loving')
    hp = head(N); f = Vector((math.sin(yaw_to(1, 0.4)), -math.cos(yaw_to(1, 0.4)), 0)).normalized(); k = eio(t / d); shoot(hp + f * lerp(2.4, 2.0, k) + Vector((f.y, -f.x, 0)) * 2.8 + Vector((0, 0, -2.4)), hp + Vector((0, 0, -0.5)), 22, t=T); key(hp + f * 3 + Vector((0, 0, 1)), hp, 220)
def s15(t, d, T):   # "...as tight as I could.": GENTLE ORBIT around the embrace (kid Noob + old Grandma)
    flames(T); pair(N, NS, GM, GS, H.x, H.y, H.z, 0.9); hug(GM, N, 1.0, 1.0); noob_face(T, 'loving'); gran_face(T, 'eyes_old_teary', extras=('tear',))
    ctr = (head(N) + head(GM)) / 2 + Vector((0, 0, -0.4)); k = eio(t / d); a = lerp(0.9 + math.pi - 0.7, 0.9 + math.pi + 0.1, k); shoot(ctr + Vector((6.2 * math.sin(a), -6.2 * math.cos(a), 1.2)), ctr, 30, t=T)
    key(ctr + Vector((3, -4, 3)), ctr, 240); gold(ctr + Vector((0, 0, -2.5)), seg(t, 0.6 * d, d) * 0.6, T, 2.4, 5.0)
def s16(t, d, T):   # "Suddenly, she was little.": VERTICAL CRANE through the golden swirl; the KNITTER's face looms behind them
    flames(T); k = eio(t / d); sw = seg(t, 0, 0.5 * d)
    if t < 0.5 * d: pair(N, NS, GM, GS, H.x, H.y, H.z, 0.9); hug(GM, N); noob_face(T, 'scared'); gran_face(T, 'eyes_old_teary')
    else: old_noob(True); pair(N, OS_, YG, YS, H.x, H.y, H.z, 0.9); hug(N, YG); noob_face(T, 'eyes_old'); girl_face(T, 'lash_happy', None, 'gasp')
    ctr = (head(N) + head(YG if t >= 0.5 * d else GM)) / 2; gold(ctr + Vector((0, 0, -3.0)), 1.0, T, 3.0 * (1.2 - 0.4 * sw), 8.0)
    knitter(H + Vector((-3.0, 6.5, 6.5)), seg(t, 0.15 * d, 0.6 * d) * (1 - seg(t, 0.85 * d, d)), T, 0.35)
    shoot(ctr + Vector((-3.0, -5.5, lerp(-1.0, 5.5, k))), ctr + Vector((-1.0, 3.0, lerp(0.0, 3.0, k))), lerp(24, 20, k), roll=lerp(-0.1, 0.12, k), shake=0.004, t=T)
def s17(t, d, T):   # FLOOR-LEVEL reveal: tiny feet inside Grandma's giant red shoes, wiggling
    flames(T); old_noob(True); YG.place(H.x + 0.4, H.y + 0.4, H.z, yaw_to(0, -1), YS); YG.pose(lL=0.25 * math.sin(T * 9), lR=-0.25 * math.sin(T * 9), aL=0.5, aR=0.5, up=-0.4); girl_face(T, 'lash_happy', None, 'grin')
    N.place(H.x - 1.8, H.y + 1.4, H.z, yaw_to(0.6, -1), OS_); N.pose(lean=0.2, up=-0.3); noob_face(T, 'eyes_old', rest='mouth_old_surprised')
    fp = Vector(YG.root.location); k = eio(t / d); shoot(fp + Vector((lerp(0.7, 0.3, k), -lerp(2.8, 2.3, k), 0.62)), fp + Vector((0, 0, lerp(0.2, 0.75, k))), 26, t=T); key(fp + Vector((1, -3, 1)), fp, 120)
def s18(t, d, T):   # OLD NOOB: "And I was ninety.": CRASH ZOOM on his old face, headphones slipping, white brows
    flames(T); old_noob(True); N.place(H.x - 1.8, H.y + 1.4, H.z, yaw_to(0.3, -1), OS_); N.pose(lean=0.2, up=0.05, aL=0.9, aR=0.9); cane(N, True, 'R'); noob_face(T, 'eyes_old', 'old', 'mouth_old_surprised')
    hp = head(N); o = eout(seg(t, 0, 0.18)); fwd = Vector((math.sin(yaw_to(0.3, -1)), -math.cos(yaw_to(0.3, -1)), 0))
    shoot(hp + fwd * lerp(9.0, 3.6, o) + Vector((0.4, 0, 0.2)), hp + Vector((0, 0, 0.05)), lerp(26, 38, o), shake=0.006 * (1 - seg(t, 0.2, 0.7)), t=T); key(hp + fwd * 3 + Vector((2, 0, 2)), hp, 180)
def s19(t, d, T):   # OLD NOOB: "Then she showed me...": the little girl runs to the table and grabs the old photo frame
    flames(T); old_noob(True); k = eio(seg(t, 0, 0.7 * d)); x = lerp(6.0, 11.4, k); YG.place(x, -0.8, 0, yaw_to(1, 0) if k < 0.95 else yaw_to(0.4, -1), YS)
    if k < 0.95: YG.run(T * 9, 0.8)
    else: YG.pose(aL=1.2, aR=1.2, up=0.2)
    if t > 0.75 * d: PF.location = Vector(YG.root.location) + Vector((0.3, -0.7, 1.0)); PF.rotation_euler = (0, 0, yaw_to(0.4, -1)); PF.scale = (0.42,) * 3
    girl_face(T, 'lash_happy', None, 'smile'); N.place(5.0, -3.6, 0, yaw_to(1, 0.2), OS_); N.pose(lean=0.2, aR=0.6); cane(N, True); noob_face(T, 'eyes_old', rest='mouth_old_surprised')
    gp = head(YG); shoot(Vector((lerp(4.0, 8.5, k), -9.0, 3.4)), gp + Vector((0.5, 0, -0.8)), 28, shake=0.002, t=T)
def s20(t, d, T):   # "...an old photo.": OVER OLD NOOB'S SHOULDER toward the frame she holds up
    flames(T); old_noob(True); N.place(9.0, -4.2, 0, yaw_to(0.5, 1), OS_); N.pose(lean=0.22, up=-0.1); cane(N, True); noob_face(T, 'eyes_old')
    YG.place(10.6, -1.6, 0, yaw_to(-0.5, -1), YS); YG.pose(aL=1.35, aR=1.35, up=0.35); girl_face(T, 'lash_teary', None, 'smile')
    bpy.context.view_layer.update(); yp = YG.root.matrix_world.translation; PF.location = yp + Vector((-0.4, -0.85, 1.0)); PF.rotation_euler = (0, 0, yaw_to(-0.5, -1)); PF.scale = (0.42,) * 3
    hp = head(N); f = Vector((0.447, 0.894, 0)); k = eio(t / d); shoot(hp - f * lerp(2.0, 1.6, k) + Vector((f.y, -f.x, 0)) * 2.5 + Vector((0, 0, 0.9)), PF.location + Vector((0, 0, 0.6)), lerp(28, 34, k), t=T)
def s21(t, d, T):   # GIRL: "You were ninety when I found you...": EXTREME PUSH into the photograph (old Noob, the W cane, a little girl... and button eyes)
    flames(T); old_noob(True); YG.place(10.6, -1.6, 0, yaw_to(-0.5, -1), YS); YG.pose(aL=1.35, aR=1.35, up=0.35); girl_face(T, 'lash_teary', 'girl')
    bpy.context.view_layer.update(); yp = YG.root.matrix_world.translation; PF.location = yp + Vector((-0.4, -0.85, 1.0)); PF.rotation_euler = (0, 0, yaw_to(-0.5, -1)); PF.scale = (0.42,) * 3
    bpy.context.view_layer.update(); pc = PF.matrix_world @ Vector((0, 0, 1.75)); nrm = Vector((-0.447, -0.894, 0)); k = eio(t / d)
    shoot(pc + nrm * lerp(4.2, 1.5, k), pc, lerp(30, 42, k), t=T); key(pc + nrm * 3 + Vector((1, 0, 2)), pc, 90, (1.0, 0.9, 0.75))
def s22(t, d, T):   # "...too.": CLOSE-UP of the little girl, teary smile
    flames(T); YG.place(10.6, -1.6, 0, yaw_to(-0.5, -1), YS); YG.pose(aL=0.4, aR=0.4, up=0.25, tilt=0.15); girl_face(T, 'lash_teary', 'girl', 'smile', ('tear',))
    gp = head(YG); k = eio(t / d); fwd = Vector((math.sin(yaw_to(-0.5, -1)), -math.cos(yaw_to(-0.5, -1)), 0)); shoot(gp + fwd * lerp(3.4, 2.7, k) + Vector((0.3, 0, -0.1)), gp, 40, t=T); key(gp + fwd * 2 + Vector((1.5, 0, 1.5)), gp, 120)
def s23(t, d, T):   # OLD NOOB: "Who would you give your childhood to?": she finally DANCES, with him, under the lights (salsa mocap), crane up
    flames(T); old_noob(True); tt = 3.0 + T * 0.8
    mocap(N, '61_01', tt, H.x, H.y, H.z, 0.0, 0.42, absolute=True); mocap(YG, '60_01', tt, H.x, H.y, H.z, 0.0, 0.42, absolute=True)
    N.root.scale = (OS_,) * 3; YG.root.scale = (YS,) * 3; skirt_swing(YG_SKIRT, CL['60_01'], tt, 1.4); noob_face(T, 'eyes_old_smile'); girl_face(T, 'lash_happy', None, 'grin')
    bpy.context.view_layer.update(); ctr = (head(N) + head(YG)) / 2; k = eio(t / d)
    shoot(ctr + Vector((lerp(3.2, 5.5, k), lerp(-5.2, -8.0, k), lerp(-0.4, 3.2, k))), ctr + Vector((0, lerp(0, 1.5, k), lerp(-0.6, 0.4, k))), lerp(28, 24, k), t=T)
    gold(ctr + Vector((0, 0, -3.0)), 0.4, T, 4.0, 6.0); key(ctr + Vector((3, -4, 3)), ctr, 200)
def s24(t, d, T): hook_frame(t, d, T, 0.8, -0.1, 26)          # match cut back to the hook composition = the loop

W1 = WT(('ages', 'ages.'), L(1) + 0.3, LE(1) - 0.3)
SH_ = [(0.0, c00), (L(1) - 0.15, s01), (L(2) - 0.1, s02), (WT('hugs', L(2) + 0.4, LE(2) - 0.9) - 0.05, s03),
       (L(3) - 0.1, s04), (WT('tomorrow', L(3) + 0.8, LE(3) - 0.7) - 0.05, s05),
       (L(4) - 0.1, s06), (WT('stairs', L(4) + 0.6, LE(4) - 0.7) - 0.05, s07),
       (L(5) - 0.1, s08), (WT('just', L(5) + 0.8, LE(5) - 0.7) - 0.05, s09),
       (L(6) - 0.1, s10), (WT('whole', L(6) + 0.6, LE(6) - 0.8) - 0.05, s11),
       (L(7) - 0.1, s12), (WT('taking', L(7) + 0.4, LE(7) - 0.9) - 0.05, s13),
       (L(8) - 0.1, s14), (WT(('as', 'tight'), L(8) + 0.5, LE(8) - 0.9) - 0.05, s15),
       (L(9) - 0.1, s16), (LE(9) - 0.05, s17), (L(10) - 0.05, s18),
       (L(11) - 0.1, s19), (WT('old', L(11) + 0.6, LE(11) - 0.5) - 0.05, s20),
       (L(12) - 0.25, s21), (WT(('too', 'too.'), L(12) + 1.0, LE(12) - 0.3) - 0.05, s22),
       (L(13) - 0.1, s23), (END - 1.0, s24)]
SHOTS = SH_; FB = [round(s * FPS) for s, _ in SHOTS] + [round(END * FPS)]
assert all(FB[i] < FB[i + 1] for i in range(len(FB) - 1)), FB
BPT = GK.load_glb(f'{AS}gpt3d/wardrobe/backpack.glb'); BPT = obj('backpack_table', BPT, (0, -900, 0), (0, 0, 0), None, None, scale=(0.55,) * 3)
for s in BPT.material_slots: s.link = 'OBJECT'; s.material = mat('#e63946', 0.6)
LAST = [-1]
def apply(f):
    i = max(j for j in range(len(SHOTS)) if FB[j] <= f); T = f / FPS; s0 = FB[i] / FPS; d = (FB[i + 1] - FB[i]) / FPS
    if LAST[0] != i: park(); BPT.location = (0, -900, 0); GIFT.location = (0, -900, 0); LAST[0] = i
    light_for(1.0 if SHOTS[i][1].__name__ in ('s01', 's02', 's03') else 0.0); CURT[0] = T; SHOTS[i][1](T - s0, d, T); backdrop()
if __name__ == '__main__' and MODE != 'none':
    if MODE == 'render' or not os.environ.get('NOCUTS'): json.dump({'names': [s[1].__name__ for s in SHOTS], 'fb': FB, 'end': END}, open(P + '/build/cuts.json', 'w'))
    os.makedirs(P + '/out/st', exist_ok=True)
    if MODE == 'photo':                       # the old photograph: old Noob with the W cane and a little girl, the Knitter's button eyes in the dark doorway
        park(); old_noob(True); N.place(-14.5, 25.0, 0, yaw_to(0, -1), OS_); N.pose(lean=0.15, aR=0.5, up=0.05); cane(N, True); noob_face(0, 'eyes_old_smile')
        YG.place(-11.5, 24.6, 0, yaw_to(-0.2, -1), YS); YG.pose(aL=0.3, aR=-0.2, up=0.2); girl_face(0, 'lash_happy', None, 'smile')
        for o in YG_PIECES: o.hide_render = True
        knitter(Vector((-6.8, 27.5, 5.0)), 0.42, 0, -0.5); SC.render.resolution_x, SC.render.resolution_y = 540, 632
        shoot(Vector((-12.0, 15.5, 3.8)), Vector((-12.4, 25.0, 3.4)), 34); backdrop(); SC.render.filepath = P + '/build/photo_raw.png'; bpy.ops.render.render(write_still=True)
        from PIL import Image as PI2, ImageOps, ImageFilter
        im = PI2.open(P + '/build/photo_raw.jpg').convert('L'); im = ImageOps.autocontrast(im, 2); sep = ImageOps.colorize(im, '#2b1d0e', '#f3e2c0').filter(ImageFilter.GaussianBlur(0.6))
        w, h = sep.size; yy, xx = np.mgrid[0:h, 0:w]; v = 1 - 0.55 * (((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2) ** 1.4
        arr = np.clip(np.asarray(sep).astype(np.float32) * v[..., None] + np.random.default_rng(3).normal(0, 6, (h, w, 1)), 0, 255).astype(np.uint8)
        out = PI2.new('RGB', (w + 60, h + 60), (238, 228, 205)); out.paste(PI2.fromarray(arr), (30, 30)); out.save(P + '/build/photo.png'); print('photo saved')
    elif MODE == 'stills':
        if os.environ.get('FAST'): SC.render.resolution_percentage = 50
        sel = [int(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else range(len(SHOTS))
        for i in sel:
            f = (FB[i] + FB[i + 1]) // 2; LAST[0] = -1; render_frames(apply, [f], f'{P}/out/st/s{i:02d}')
    elif MODE == 'frames':
        SC.render.resolution_percentage = 50
        for f in [int(x) for x in sys.argv[2].split(',')]: LAST[0] = -1; render_frames(apply, [f], f'{P}/out/st/f{f:04d}')
    elif MODE == 'render':
        a, b = int(sys.argv[2]), int(sys.argv[3]); SC.frame_start = FB[a]; SC.frame_end = FB[b] - 1; studio.APPLY[0] = apply
        SC.render.use_overwrite = False; SC.render.use_placeholder = True; SC.render.filepath = P + '/out/fr/g_'; bpy.ops.render.render(animation=True)
    print('DONE', flush=True)
