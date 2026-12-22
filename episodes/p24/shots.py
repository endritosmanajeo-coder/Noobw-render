# THE RAIN ERASES PEOPLE (Noob W, for Dec 23). ~55 s, slower, many places: a pastel chalk city (plaza under hundreds of umbrellas,
# the umbrella vendor's street, a home where the family eats under umbrellas, the blackboard alley), rain that erases people into clean
# white gaps, and a NEW original monster: THE SMUDGE, a storm cloud with an eraser grin. Noob shelters a girl, gets erased, she draws him back.
import sys, json, math, random, time, os; sys.path.insert(0, '/home/claude/bl')
from studio import *; import studio
import gptkit as GK, facekit as FK, mocap as MC, lipsync2 as LS, bendy as BD
from mathutils import Vector
import soundfile as sf
from PIL import Image as PI, ImageDraw as PD, ImageFont as PFt
P = '/home/claude/p24'; AS = '/home/claude/assets/'; SM = AS + 'facekit/seamless/'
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
        while t_ < 90: ev.append(t_); t_ += r_.uniform(1.6, 4.4)
        _BL[seed] = ev
    return any(0 <= T - e < 0.1 for e in _BL[seed])

# ---------------------------------------------------------------- scene: overcast chalk city
t0 = time.time(); SC = reset_scene((540, 960), 4); _c = SC.cycles; _c.max_bounces = 3; _c.diffuse_bounces = 1; _c.glossy_bounces = 1; _c.transparent_max_bounces = 8; _c.use_adaptive_sampling = False; _c.denoising_prefilter = 'FAST'
SC.view_settings.view_transform = 'AgX'
try: SC.view_settings.look = 'AgX - Punchy'
except Exception: pass
WRLD, WBG = sky_world(1.15, 30, 200); SUN = sun(3.6, 62, 200, (0.88, 0.92, 1.0))
SKYN = [n_ for n_ in WRLD.node_tree.nodes if n_.type == 'TEX_SKY'][0]
F1 = '/root/.fonts/LuckiestGuy-Regular.ttf'
def chalk_ground():                      # blackboard pavement with chalk doodles
    r = random.Random(4); im = PI.new('RGB', (1024, 1024), (44, 58, 56)); d = PD.Draw(im)
    for _ in range(900): x, y = r.randrange(1024), r.randrange(1024); d.point((x, y), fill=(60 + r.randrange(20), 76, 72))
    cols = [(240, 240, 235), (255, 190, 210), (170, 220, 255), (255, 235, 150), (190, 240, 190)]
    for _ in range(26):
        c = r.choice(cols); x, y = r.randrange(80, 944), r.randrange(80, 944); k = r.randrange(4)
        if k == 0: d.ellipse((x - 30, y - 30, x + 30, y + 30), outline=c, width=4)
        elif k == 1: [d.line((x + 18 * math.cos(a), y + 18 * math.sin(a), x + 40 * math.cos(a), y + 40 * math.sin(a)), fill=c, width=4) for a in np.linspace(0, 6.28, 9)]
        elif k == 2: [d.rectangle((x, y + 44 * j, x + 44, y + 44 * j + 44), outline=c, width=4) for j in range(3)]
        else: d.line([(x + 12 * j, y + (14 if j % 2 else 0)) for j in range(8)], fill=c, width=4)
    im.save(P + '/build/chalk_ground.png')
def chalk_person(path, closed=False, hand=False, noob=False):   # a chalk drawing (the mother, or Noob) on transparent ground
    im = PI.new('RGBA', (512, 768), (0, 0, 0, 0)); d = PD.Draw(im); W_ = (245, 245, 238, 235)
    if noob:
        d.rounded_rectangle((176, 70, 336, 230), 28, outline=(255, 220, 80, 240), width=9); d.arc((150, 40, 362, 250), 200, 340, fill=(255, 150, 40, 240), width=12)
        d.ellipse((140, 120, 180, 190), outline=(255, 150, 40, 240), width=9); d.ellipse((332, 120, 372, 190), outline=(255, 150, 40, 240), width=9)
        d.rectangle((150, 240, 362, 470), outline=(90, 160, 255, 240), width=9); d.text((256, 350), 'W', font=PFt.truetype(F1, 110), fill=W_, anchor='mm')
        d.rectangle((170, 470, 250, 700), outline=(110, 200, 110, 240), width=9); d.rectangle((262, 470, 342, 700), outline=(110, 200, 110, 240), width=9)
        d.arc((215, 150, 297, 205), 20, 160, fill=W_, width=7); d.ellipse((215, 120, 233, 138), fill=W_); d.ellipse((279, 120, 297, 138), fill=W_)
    else:
        d.ellipse((186, 60, 326, 210), outline=W_, width=9); d.line((256, 210, 256, 230), fill=W_, width=8)
        d.line([(186, 120), (150, 260), (140, 420)], fill=(40, 40, 40, 0), width=1); d.line([(190, 100), (150, 250), (130, 420)], fill=(30, 30, 30, 235), width=22)   # long black braid
        d.polygon([(256, 230), (150, 560), (362, 560)], outline=(255, 215, 90, 235), width=9)                      # sunflower dress
        for (x, y) in ((220, 380), (290, 430), (240, 500), (300, 520)): d.ellipse((x - 16, y - 16, x + 16, y + 16), outline=(255, 215, 90, 235), width=6)
        d.line((200, 300, 120, 420), fill=W_, width=9); d.line((312, 300, 392, 420), fill=W_, width=9); d.line((220, 560, 210, 720), fill=W_, width=9); d.line((292, 560, 302, 720), fill=W_, width=9)
        if closed: d.arc((215, 110, 245, 140), 0, 180, fill=W_, width=7); d.arc((267, 110, 297, 140), 0, 180, fill=W_, width=7)
        else: d.ellipse((220, 112, 240, 132), fill=W_); d.ellipse((272, 112, 292, 132), fill=W_)
        d.arc((222, 140, 290, 185), 20, 160, fill=W_, width=7)
    im.save(path)
def sky_card():
    r = random.Random(9); im = PI.new('RGB', (1024, 512), (92, 104, 124)); d = PD.Draw(im)
    for _ in range(70): x, y, s_ = r.randrange(1024), r.randrange(380), r.randrange(60, 200); g = r.randrange(105, 150); d.ellipse((x - s_, y - s_ // 2, x + s_, y + s_ // 2), fill=(g, g + 8, g + 22))
    im.save(P + '/build/sky_storm.png')
chalk_ground(); chalk_person(P + '/build/mom.png'); chalk_person(P + '/build/mom_blink.png', closed=True); chalk_person(P + '/build/noob_chalk.png', noob=True); sky_card()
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
def alpha_mat(col, a, emit=0.0, name='am'):
    m = D.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*lin(col), 1)
    b.inputs['Alpha'].default_value = a; b.inputs['Roughness'].default_value = 0.4
    if emit: b.inputs['Emission Color'].default_value = (*lin(col), 1); b.inputs['Emission Strength'].default_value = emit
    try: m.blend_method = 'BLEND'
    except Exception: pass
    return m
BOARD = tex(P + '/build/chalk_ground.png', 1 / 22, 'board', 0.9); WET = mat('#2c3a3a', 0.15, spec=0.8)
part('ground', (700, 700, 0.2), (0, 0, -0.1), BOARD, None, bev=0.0)
def make_win():
    im = PI.new('RGB', (256, 256), (236, 230, 220)); d = PD.Draw(im)
    for (x0, y0) in ((30, 34), (150, 34), (30, 150), (150, 150)):
        d.rectangle((x0, y0, x0 + 76, y0 + 84), fill=(70, 86, 110)); d.rectangle((x0, y0, x0 + 76, y0 + 84), outline=(255, 255, 255), width=7); d.line((x0 + 38, y0, x0 + 38, y0 + 84), fill=(255, 255, 255), width=4)
    im.save(P + '/build/win.png')
make_win(); R_ = random.Random(23); PASTEL = ['#ffc8dd', '#bde0fe', '#cdb4db', '#caffbf', '#ffd6a5', '#fdffb6', '#a0c4ff', '#ffadad']
def house(x, y, w, dpt, h, yaw=0.0):
    e = empty('house', (x, y, 0), None, (0, 0, yaw)); fm = tex(P + '/build/win.png', 1 / 12, 'fac', 0.7, tint=R_.choice(PASTEL))
    part('hwall', (w, dpt, h), (0, 0, h / 2), fm, e, bev=0.25)
    roof = part('hroof', (w * 0.74, dpt + 1.6, w * 0.74), (0, 0, h), mat(R_.choice(['#ff8fa3', '#7bdff2', '#b388eb', '#ffd166', '#f7aef8']), 0.75), e, bev=0.08); roof.rotation_euler = (0, math.pi / 4, 0)
    return e
for k in range(-4, 5):                                   # plaza ring + side streets
    house(k * 24, 44, 20, 16, R_.choice([22, 28, 34])); house(k * 24, -44, 20, 16, R_.choice([22, 28, 34]))
for k in range(-3, 4): house(-58, k * 22, 16, 18, R_.choice([20, 26, 30])); house(58, k * 22, 16, 18, R_.choice([20, 26, 30]))
ALY = Vector((-75.0, 0.0, 0.0))                          # the narrow alley (runs along y between two wall rows)
for k in range(-4, 5): house(ALY.x - 16, k * 18, 14, 16, R_.choice([26, 32, 40])); house(ALY.x + 16, k * 18, 14, 16, R_.choice([26, 32, 40]))
STR = Vector((0.0, -80.0, 0.0))                          # the vendor street (runs along x)
for k in range(-4, 5): house(k * 22, STR.y - 16, 20, 14, R_.choice([22, 30])); house(k * 22, STR.y + 16, 20, 14, R_.choice([22, 30]))
HOME = Vector((110.0, 0.0, 0.0))                         # the family's room (open on the camera side)
part('hfloor', (26, 22, 0.4), (HOME.x, HOME.y, 0.2), mat('#c69c72', 0.6), None, bev=0.0)
for (sx, sy, x, y) in ((26, 0.6, 0, 11), (0.6, 22, -13, 0), (0.6, 22, 13, 0)): part('hwall_in', (sx, sy, 16), (HOME.x + x, HOME.y + y, 8), mat('#ffe5ec', 0.85), None, bev=0.0)
part('hceil', (26, 22, 0.5), (HOME.x, HOME.y, 16.2), mat('#fff3f7', 0.9), None, bev=0.0)
part('htable', (8, 4.5, 0.4), (HOME.x, HOME.y + 2, 3.2), mat('#8d5a3b', 0.5), None, bev=0.1); part('htleg', (7, 3.6, 3.0), (HOME.x, HOME.y + 2, 1.5), mat('#6b4226', 0.6), None, bev=0.05)
for k in range(4): part('plate', (1.0, 1.0, 0.12), (HOME.x - 3 + 2 * k, HOME.y + 1.8, 3.47), mat('#ffffff', 0.3), None, bev=0.05)
HL = light('POINT', (HOME.x, HOME.y, 13), 1800, (1.0, 0.85, 0.65), 2.0, name='homelamp')
# umbrellas
def umbrella(col, r=2.2, name='umb'):
    e = empty(name, (0, -900, 0)); cm = mat(col, 0.45)
    obj(name + '_can', cone_mesh(r, 0.06, r * 0.42, 12), (0, 0, 0), (0, 0, 0), e, cm)
    obj(name + '_tip', cyl_mesh(0.05, 0.5, 8), (0, 0, r * 0.42 + 0.2), (0, 0, 0), e, mat('#333333', 0.5))
    obj(name + '_shaft', cyl_mesh(0.05, r * 1.3, 8), (0, 0, -r * 0.6), (0, 0, 0), e, mat('#333333', 0.5)); return e
UCOL = ['#ff595e', '#ffca3a', '#8ac926', '#1982c4', '#6a4c93', '#ff70a6', '#70d6ff', '#ff9770']
for k in range(70):                                       # hundreds-of-umbrellas plaza, seen from above
    a = R_.uniform(0, 6.28); rr = R_.uniform(4, 34); u = umbrella(R_.choice(UCOL), R_.uniform(1.6, 2.2)); u.location = (rr * math.cos(a), rr * 0.9 * math.sin(a), R_.uniform(5.6, 6.6)); u.rotation_euler = (R_.uniform(-0.15, 0.15), R_.uniform(-0.15, 0.15), 0)
for j in range(3):                                         # umbrella bridges strung across the plaza
    for k in range(12):
        u = umbrella(R_.choice(UCOL), 1.4); u.location = (-40 + k * 7.3, -18 + j * 18, 24 + 2.5 * math.sin(k * 0.55)); u.rotation_euler = (math.pi, 0, 0)
    part('wire', (90, 0.08, 0.08), (0, -18 + j * 18, 26.5), mat('#333333', 0.5), None, bev=0.0)
U_N = umbrella('#ffd35c', 2.6, 'nu'); U_P = [umbrella(c_, 2.0, f'pu{i}') for i, c_ in enumerate(('#ff595e', '#1982c4', '#8ac926', '#6a4c93', '#ff70a6', '#70d6ff'))]
VBAG = empty('vbag', (0, -900, 0)); part('vbagbox', (2.2, 1.2, 3.0), (0, 0, 0), mat('#6b4226', 0.6), VBAG, bev=0.2)
for k in range(9): u = obj('mini', cone_mesh(0.55, 0.03, 0.3, 10), (-0.8 + 0.8 * (k % 3), 0.2, 1.6 + 0.35 * (k // 3)), (0.3 * ((k % 3) - 1), 0, 0), VBAG, mat(UCOL[k % 8], 0.5))
# chalk drawings in the alley
MOMI = bpy.data.images.load(P + '/build/mom.png'); MOMB = bpy.data.images.load(P + '/build/mom_blink.png')
MOM, MOMT = img_plane('mom', MOMI, 3.6, 5.4, (ALY.x + 1.2, ALY.y + 3.0, 0.06), rot=(-math.pi / 2, 0, 0.2), emit=0.4)
for k, (x, y, s_, rt) in enumerate(((-3.0, -2.0, 0.7, -0.4), (2.6, -4.0, 0.6, 0.6), (-2.4, 7.0, 0.65, 2.8), (3.2, 8.0, 0.55, 3.6))):
    img_plane('momtry', MOMI, 3.6 * s_, 5.4 * s_, (ALY.x + x, ALY.y + y, 0.05), rot=(-math.pi / 2, 0, rt), emit=0.25)
NCH, NCHT = img_plane('noobchalk', bpy.data.images.load(P + '/build/noob_chalk.png'), 2.6, 3.9, (ALY.x - 1.6, ALY.y - 1.0, 0.07), rot=(-math.pi / 2, 0, -0.3), emit=0.45)
NCH.hide_render = True
CBOX = empty('chalkbox', (ALY.x - 0.4, ALY.y + 1.0, 0.0)); part('cbx', (1.2, 0.7, 0.3), (0, 0, 0.15), mat('#d62828', 0.6), CBOX, bev=0.05)
for k, c_ in enumerate(('#ffffff', '#ffc8dd', '#bde0fe', '#fdffb6')): part('chalk', (0.14, 0.55, 0.14), (-0.42 + 0.2 * k, 0, 0.36), mat(c_, 0.8), CBOX, bev=0.04)
obj('chalk_phones', torus_mesh(0.2, 0.05), (0.42, 0, 0.36), (math.pi / 2, 0, 0), CBOX, mat('#ff8c1a', 0.6))   # rewatch clue: orange chalk shaped like his headphones
HAND = empty('mom_hand', (0, -900, 0)); part('mh', (0.5, 0.4, 1.4), (0, 0, 0.7), alpha_mat('#f5f5ee', 0.85, 0.8, 'chalkhand'), HAND, bev=0.12)
# THE SMUDGE: a storm cloud with an eraser grin, above the alley
SM_ = empty('smudge', (ALY.x, ALY.y + 34, 46)); CLD = mat('#6f7888', 0.9)
for k in range(16): a = k * 0.9; obj('cl', sphere_mesh(1.0, 24), (math.cos(a) * R_.uniform(3, 9), R_.uniform(-2, 2), math.sin(a) * R_.uniform(1.5, 4.5)), (0, 0, 0), SM_, CLD, scale=(R_.uniform(4, 7),) * 3)
EYES = []
for x in (-3.4, 3.4):
    e1 = obj('sm_eye', sphere_mesh(1.3, 24), (x, -6.4, 2.2), (0, 0, 0), SM_, mat('#0d0d12', 0.2)); obj('sm_hi', sphere_mesh(0.35, 12), (x + 0.5, -7.6, 2.8), (0, 0, 0), e1, mat('#ffffff', 0.2, emit=2.0)); EYES.append(e1)
LIDS = [part('sm_lid', (2.8, 0.3, 0.3), (x, -6.6, 2.2), mat('#1b1d24', 0.6), SM_, bev=0.1) for x in (-3.4, 3.4)]
MOUTHL = part('sm_mouthL', (4.2, 1.2, 1.3), (-2.0, -6.6, -1.4), mat('#ff8fab', 0.6), SM_, bev=0.35); MOUTHR = part('sm_mouthR', (4.2, 1.2, 1.3), (2.0, -6.6, -1.4), mat('#ff8fab', 0.6), SM_, bev=0.35)
def smudge(smile, eyes_open, T):
    SM_.location = (ALY.x + 1.5 * math.sin(T * 0.3), ALY.y + 34, 46 + 0.8 * math.sin(T * 0.5))
    for e in EYES: e.hide_render = not eyes_open
    for l_ in LIDS: l_.hide_render = eyes_open
    MOUTHL.rotation_euler = (0, -0.45 * smile, 0); MOUTHR.rotation_euler = (0, 0.45 * smile, 0); MOUTHL.location.z = MOUTHR.location.z = -1.4 + 0.5 * smile
    s_ = 1 + 0.25 * smile; MOUTHL.scale = MOUTHR.scale = (s_, 1, 1)
# rain: streaks that fall around the camera
RAINM = alpha_mat('#d6e6ff', 0.28, 0.8, 'rain'); RAIN = [obj('rain', box_mesh(0.012, 0.012, 0.9, 0.0), (0, -900, 0), (0, 0, 0), None, RAINM) for _ in range(320)]
RR = [(random.random(), random.random(), random.random()) for _ in RAIN]
def rain(T, k):
    bpy.context.view_layer.update(); cp = cam.matrix_world.translation; fw = cam.matrix_world.to_quaternion() @ Vector((0, 0, -1)); n = int(len(RAIN) * k)
    for i, o in enumerate(RAIN):
        if i >= n: o.location = (0, -900, 0); continue
        u, v, w = RR[i]; d = 4.5 + 16 * u; side = (v - 0.5) * d * 1.3; c = cp + fw * d
        z = c.z + 9 - ((T * 22 + w * 18) % 18); o.location = (c.x + side * fw.y, c.y - side * fw.x, z); o.rotation_euler = (0.08, 0, 0)
SKYC, _ = img_plane('sky', bpy.data.images.load(P + '/build/sky_storm.png'), 600, 300, (0, 300, 60), emit=1.0); SKYC.visible_shadow = False
KEY = light('AREA', (0, 0, -50), 0, (1.0, 0.95, 0.9), 3.0, name='key')
for a_v in ('visible_camera', 'visible_glossy', 'visible_transmission'):
    try: setattr(KEY, a_v, False)
    except Exception: pass
GHOST = alpha_mat('#ffffff', 0.12, 0.6, 'ghost'); CHALK = alpha_mat('#fbfbf5', 0.7, 1.2, 'chalkbody')

# ---------------------------------------------------------------- cast
CAST = dict(noobw=dict(shirt='#0d69ac', pants='#4b974b', logo='W', phones=True, face='smile'),
            girl=dict(skin='#ffd2b0', shirt='#ffe14d', pants='#ffe14d', arms='shirt', face='smile', hair='glb:bob', hairc='#151515'),
            vend=dict(skin='#9b7fd1', shirt='#d62828', pants='#3d405b', arms='shirt', face='smile'),
            e1=dict(skin='#ffdbac', shirt='#e9c46a', pants='#264653', arms='shirt', face='smile'), e2=dict(skin='#c68642', shirt='#e76f51', pants='#2a9d8f', arms='shirt', face='smile'),
            e3=dict(skin='#e0ac69', shirt='#6d6875', pants='#3d405b', arms='shirt', face='smile'), e4=dict(skin='#8d5524', shirt='#f4a261', pants='#457b9d', arms='shirt', face='smile'))
C = {k: Char(k, v) for k, v in CAST.items()}; N, GI, VD, E1, E2, E3, E4 = (C[k] for k in CAST)
BD.bendify(N); BD.bendify(E4)          # real forearms, so 'a drop takes a finger' / 'my fingers went first' erase only the hand end
GK.outfit(GI, [('puffer_torso', ['body'], {'fabric': '#ffe14d', 'fabric2': '#ffe14d', 'trim': '#e0b400', 'metal': '#cccccc'}), ('puffer_sleeve', ['armL', 'armR'], {'fabric': '#ffe14d', 'trim': '#e0b400'}),
               ('rain_boot', ['legL', 'legR'], {'fabric': '#d62828', 'sole': '#3b1a1a', 'trim': '#8e1b1b', 'fabric2': '#d62828'})], skin='#ffd2b0')
GK.outfit(VD, [('apron_torso', ['body'], {'fabric': '#d62828', 'fabric2': '#ffd35c', 'trim': '#ffd35c'})], skin='#9b7fd1')
GK.outfit(E1, [('cardigan_torso', ['body'], {'fabric': '#e9c46a', 'trim': '#264653', 'button': '#ffffff'}), ('cardigan_sleeve', ['armL', 'armR'], {'fabric': '#e9c46a', 'trim': '#264653'})]); GK.hair(E1, 'hair_long_wavy', '#7a4a2a')
GK.outfit(E2, [('overalls_torso', ['body'], {'fabric': '#3f6fb5', 'button': '#ffd35c', 'metal': '#cccccc', 'trim': '#2b4f8a'}), ('overalls_leg', ['legL', 'legR'], {'fabric': '#3f6fb5', 'trim': '#2b4f8a'})]); GK.hair(E2, 'hair_space_buns', '#2b1a10', accent='#ff6fae')
GK.outfit(E3, [('hoodie_torso', ['body'], {'fabric': '#6d6875', 'fabric2': '#3d405b', 'trim': '#ffffff'}), ('hoodie_sleeve', ['armL', 'armR'], {'fabric': '#6d6875', 'trim': '#ffffff'})]); GK.hair(E3, 'hair_quiff', '#1a1a1a')
GK.outfit(E4, [('scarf', ['body'], {'fabric': '#ff70a6', 'trim': '#ffffff'})]); GK.hair(E4, 'hair_curly_kid', '#1a1a1a')
CURT = [0.0]
_pose0 = Char.pose
def _alive(self, **kw):
    T = CURT[0]; sd = (sum(map(ord, self.name)) % 17) * 0.37
    for k_, amp, f_, o_ in (('up', 0.035, 0.5, 0), ('tilt', 0.04, 0.4, 1), ('yaw', 0.05, 0.35, 2), ('side', 0.015, 0.3, 3), ('aL', 0.03, 0.45, 4), ('aR', 0.03, 0.45, 5)):
        kw[k_] = kw.get(k_, 0.0) + amp * wob(T, f_, sd + o_)
    kw['bob'] = kw.get('bob', 0.0) + 0.025 * math.sin(T * 2 * math.pi * 0.28 + sd)
    _pose0(self, **kw)
Char.pose = _alive
cam = make_cam()
for m_ in D.materials: m_.cycles.emission_sampling = 'NONE'
# Noob's body parts grouped for the erase effect (by which rig joint they hang from)
def _phones(o): return o.name.startswith(('noobw_band', 'noobw_cup', 'noobw_pad')) or o.name in ('noobw_cap', 'noobw_cap.001')   # headphones stay visible
def _under(root):
    out = []
    for o in D.objects:
        p_ = o.parent
        while p_ is not None and p_ != root: p_ = p_.parent
        if p_ == root and o.type in ('MESH', 'CURVE') and not o.name.startswith('noobw_band') and not _phones(o): out.append(o)
    return out
PARTS = {'armR': _under(N.sh['R']), 'armL': _under(N.sh['L']), 'foreL': _under(N.el['L']), 'head': [o for o in _under(N.neck) if 'band' not in o.name]}
PARTS['body'] = [o for o in D.objects if o.name.startswith('noobw_') and o.type == 'MESH' and o not in sum(PARTS.values(), []) and not _phones(o) and not o.name.startswith('noobw_band')]
ORIG = {o: [s.material for s in o.material_slots] for o in sum(PARTS.values(), [])}
def erase(state):          # state: {'armR': 'ghost'|'chalk'|None, ...}
    state = dict(state); state.setdefault('foreL', state.get('armL'))
    for g, objs in PARTS.items():
        st = state.get(g)
        for o in objs:
            for i, s in enumerate(o.material_slots): s.link = 'OBJECT'; s.material = GHOST if st == 'ghost' else CHALK if st == 'chalk' else ORIG[o][i]
print('built', round(time.time() - t0, 1), 'objects', len(D.objects), flush=True)

# ---------------------------------------------------------------- helpers
NS, GS = 0.8, 0.6
def yaw_to(dx, dy): return math.atan2(dx, -dy)
def head(ch): bpy.context.view_layer.update(); return ch.head.matrix_world.translation.copy()
def fwd(yaw): return Vector((math.sin(yaw), -math.cos(yaw), 0))
def shoot(pos, look, lens, **kw): cam_set(cam, pos, look, lens, **kw)
def key(pos, look, e=300, col=(1.0, 0.95, 0.9)):
    KEY.location = pos; KEY.data.energy = e; KEY.data.color = col; KEY.rotation_euler = (Vector(look) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
def backdrop():
    bpy.context.view_layer.update(); cp = cam.matrix_world.translation; d = cam.matrix_world.to_quaternion() @ Vector((0, 0, -1)); d.z = 0
    if d.length < 1e-3: d = Vector((0, 1, 0))
    d.normalize(); SKYC.location = cp + d * 300 + Vector((0, 0, 70)); SKYC.rotation_euler = (0, 0, math.atan2(-d.x, d.y))
def face(ch, T, eyes='happy', who=None, rest='smile', brows='brow_neutral', extras=(), look=(0, 0), seed=0):
    m = FK.talk_mouth(mouth(who, T), 'kid', rest) if who else rest; kw = dict(eyes=eyes, mouth=m, brows=brows, extras=tuple(extras), look=look, t=T)
    if blinking(T, seed): kw['blink'] = True
    FK.set_face(ch, **kw)
def noob_face(T, eyes='happy', rest='smile', look=(0, 0), brows='brow_neutral', extras=()): face(N, T, eyes, None, rest, brows, extras, look, 1)
def girl_face(T, eyes='lash_neutral', who=None, rest='smile', extras=()): face(GI, T, eyes, who, rest, None, ('freckles', 'cheeks') + tuple(extras), seed=3)
def hold(u, ch, side='R', up=1.2, tilt=(0, 0)):
    bpy.context.view_layer.update(); h = ch.sh[side].matrix_world @ Vector((0, 0, -1.8)); u.location = h + Vector((0, 0, up)); u.rotation_euler = (tilt[0], tilt[1], 0)
def walker(ch, s_, x, y, yaw, T, ph, u=None, speed=0.45):
    ch.place(x, y, 0, yaw, s_); ch.walk(T * 6 + ph, speed)
    if u: ch.pose(aR=0.9, up=0.1); hold(u, ch, 'R', 1.6 * s_ / 0.8)
def park():
    park_all(); KEY.data.energy = 0; erase({}); rain(0, 0); NCH.hide_render = True; HAND.location = (0, -900, 0); MOMT.image = MOMI
    for u in [U_N, VBAG] + U_P: u.location = (0, -900, 0)
    SUN.data.energy = 3.6; SUN.data.color = (0.88, 0.92, 1.0); smudge(0, False, 0)
def sunbreak(k): SUN.data.energy = lerp(3.6, 5.0, k); SUN.data.color = tuple(lerp(a, b, k) for a, b in zip((0.85, 0.9, 1.0), (1.0, 0.85, 0.6)))
GSP = ALY + Vector((0.6, 1.6, 0))
FACING = []                                      # (who, character, what they must face): checked in stills mode                  # where the girl kneels and draws
def girl_draw(T, eyes='lash_neutral', who=None, rest='smile', extras=(), tgt='mom'):
    tg = NCH.location if tgt == 'noob' else MOM.location
    GI.place(GSP.x, GSP.y, -0.55, yaw_to(tg.x - GSP.x, tg.y - GSP.y), GS); FACING.append(('girl', GI, tg)); GI.pose(lL=1.2, lR=1.2, aR=0.9 + 0.15 * math.sin(T * 7), aL=0.3, lean=0.35, up=-0.3); girl_face(T, eyes, who, rest, extras)
def noob_shelter(T, step=0.0, eyes='determined'):
    N.place(GSP.x + 0.2 + 1.8 * step, GSP.y - 2.2 - 0.8 * step, 0, yaw_to(-0.3, 1), NS); N.pose(aR=2.2, aL=0.2, up=0.1, lean=0.08); noob_face(T, eyes)
    bpy.context.view_layer.update(); U_N.location = Vector((GSP.x + 0.2, GSP.y + 0.2, 6.6)); U_N.rotation_euler = (0.12, 0.18 + 0.1 * step, 0)

# ---------------------------------------------------------------- shots
def c00(t, d, T):   # HOOK: half-erased Noob holds the giant yellow umbrella over the tiny girl drawing his missing arm; heavy rain; the Smudge grins
    girl_draw(T, 'lash_teary', tgt='noob'); noob_shelter(T, 0.6, 'scared'); erase({'armL': 'ghost', 'body': 'ghost'}); NCH.hide_render = False; smudge(1.0, True, T)
    hp = head(N); k = eio(t / d); c = (hp + head(GI)) / 2; shoot(c + Vector((-lerp(5.6, 4.6, k), lerp(-8.0, -6.6, k), lerp(0.6, 1.2, k))), c + Vector((0.4, 0, -1.2)), 24, shake=0.003, t=T)
    rain(T, 1.0); key(c + Vector((-3, -4, 4)), c, 1600, (1.0, 0.92, 0.75)); SUN.data.energy = 4.0
def s01(t, d, T):   # "Rain erases people here.": AERIAL GLIDE above hundreds of umbrellas, light drizzle
    k = eio(t / d); shoot(Vector((lerp(-30, 10, k), lerp(-40, -20, k), lerp(46, 34, k))), Vector((lerp(-6, 6, k), lerp(-4, 6, k), 4)), 22, roll=lerp(0.2, 0.05, k), t=T); rain(T, 0.25)
def s02(t, d, T):   # "One drop takes a finger.": MACRO, a raindrop lands on a yellow hand and leaves a clean white gap
    E4.place(2, -30, 0, yaw_to(0, -1), 0.72); E4.pose(aR=1.3, up=0.1); face(E4, T, 'scared', None, 'o_small', seed=5)
    hit = seg(t, 0.35 * d, 0.5 * d); ob = _under(E4.el['R'])
    for o in ob:
        for s in o.material_slots: s.link = 'OBJECT'; s.material = GHOST if hit > 0.5 else s.material
    bpy.context.view_layer.update(); hp = E4.el['R'].matrix_world @ Vector((0, 0, -0.8)); k = eio(t / d)
    shoot(hp + Vector((lerp(2.2, 1.5, k), -lerp(2.8, 2.0, k), 0.6)), hp, 50, t=T); key(hp + Vector((1, -2, 2)), hp, 200)
    drop = RAIN[0]; drop.location = hp + Vector((0, 0, lerp(6, 0.3, seg(t, 0, 0.45 * d)))); drop.scale = (3, 3, 0.6)
def s03(t, d, T):   # "A storm takes everything.": SIDE PAN, a floating umbrella and two empty boots walk on - the person under it is gone
    for o in RAIN[:1]: o.scale = (1, 1, 1)
    x = lerp(-8, 8, t / d); U_P[0].location = (x, -24, 6.2); U_P[0].rotation_euler = (0, 0.1 * math.sin(T * 6), 0)
    E1.place(x, -24, 0, yaw_to(1, 0), 1.0); E1.walk(T * 6, 0.5); erase({})
    for o in [o for o in D.objects if o.name.startswith('e1_') and o.type == 'MESH' and 'boot' not in o.name and 'leg' not in o.name]: o.hide_render = True
    k = eio(t / d); shoot(Vector((lerp(-10, 6, k), -33.5, 4.2)), Vector((lerp(-6, 8, k), -24, 3.5)), 28, t=T); rain(T, 0.9); key(Vector((x, -31, 7)), Vector((x, -24, 3)), 300)
def s04(t, d, T):   # "That's why everyone carries an umbrella.": TRACKING down the vendor's street, crowd under umbrellas, vendor with his umbrella backpack
    for i, (ch, s_, x, y, ph) in enumerate(((E1, 1.0, -8, STR.y - 4, 0), (E2, 0.72, -2, STR.y + 4, 1), (E3, 1.0, 6, STR.y - 3, 2), (E4, 0.72, 12, STR.y + 3, 3))):
        walker(ch, s_, x + 0.8 * T * (1 if i % 2 else -1), y, yaw_to(1 if i % 2 else -1, 0), T, ph, U_P[i + 1])
    VD.place(3.0, STR.y, 0, yaw_to(-0.4, -1), 1.05); VD.pose(aL=0.7, aR=0.2, up=0.15); face(VD, T, 'happy', None, 'grin', extras=('moustache',), seed=8)
    bpy.context.view_layer.update(); VBAG.location = VD.body.matrix_world @ Vector((0, 1.2, 1.2)); VBAG.rotation_euler = (0, 0, VD.root.rotation_euler.z)
    k = eio(t / d); shoot(Vector((lerp(-12, -2, k), STR.y - 7.5, 7.0)), Vector((lerp(-4, 4, k), STR.y + 1, 3.0)), 18, shake=0.0015, t=T); rain(T, 0.35); key(Vector((0, STR.y - 8, 9)), Vector((2, STR.y, 3)), 400)
def s05(t, d, T):   # "Even indoors.": WHIP into a home, the family eats dinner under their umbrellas
    for i, (ch, s_, x, y, yw) in enumerate(((E1, 1.0, -3.0, 5.2, 0.0), (E2, 0.72, 0.5, 5.0, 0.0), (E3, 1.0, 4.0, 5.2, 0.0))):
        ch.place(HOME.x + x, HOME.y + y, 0.4, yaw_to(0, -1), s_); ch.pose(aR=1.2, aL=0.8 + 0.2 * math.sin(T * 5 + i), up=-0.1); hold(U_P[i + 1], ch, 'R', 2.4 * s_); face(ch, T, 'worried', None, 'wavy', seed=10 + i)
    k = eio(t / d); shoot(Vector((HOME.x + lerp(-5, 3, k), HOME.y - 9.5, 6.0)), Vector((HOME.x + lerp(-2, 1, k), HOME.y + 3, 5.0)), 24, t=T); key(Vector((HOME.x, HOME.y - 6, 12)), Vector((HOME.x, HOME.y + 3, 4)), 300, (1, 0.85, 0.7))
def s06(t, d, T):   # "And nobody looks up at the clouds.": SLOW TILT UP from the alley rooftops to the SMUDGE, eyes closed, sleeping
    smudge(0.0, False, T); k = eio(t / d); c = Vector((ALY.x, ALY.y - 30, 3)); shoot(c, Vector((ALY.x, ALY.y + 10, lerp(8, 44, k))), lerp(28, 24, k), shake=0.001, t=T); rain(T, 0.1)
def s07(t, d, T):   # "Today, I found a girl...": TRACKING behind Noob, yellow umbrella up, into the blackboard alley
    k = eio(t / d); N.place(ALY.x - 0.5, lerp(ALY.y - 24, ALY.y - 12, k), 0, yaw_to(0, 1), NS); N.walk(T * 6, 0.5); N.pose(aR=2.2); hold(U_N, N, 'R', 1.4)
    hp = head(N); shoot(hp + Vector((1.8, -6.5, 1.4)), hp + Vector((0, 8, -1)), 26, shake=0.002, t=T); rain(T, 0.15); girl_draw(T)
def s08(t, d, T):   # "...without one.": REVEAL over his shoulder - the girl kneels on the pavement, drawing, no umbrella
    girl_draw(T); N.place(GSP.x - 0.4, GSP.y - 6.0, 0, yaw_to(0.1, 1), NS); N.pose(aR=2.2, up=0.1); hold(U_N, N, 'R', 1.4); noob_face(T, 'worried')
    hp = head(N); k = eio(t / d); shoot(hp + Vector((lerp(-3.6, -3.0, k), -lerp(5.8, 4.8, k), 1.6)), Vector((GSP.x, GSP.y, 1.0)), lerp(28, 34, k), t=T); rain(T, 0.12)
def s09(t, d, T):   # GIRL: "Nobody remembers what my mommy looked like.": CLOSE-UP, chalk in hand, lips moving
    girl_draw(T, 'lash_sad', 'girl', 'frown'); gp = head(GI); k = eio(t / d); f = fwd(GI.root.rotation_euler.z)
    shoot(gp + f * lerp(3.0, 2.4, k) + Vector((0.5, 0, 0.2)), gp, 40, t=T); key(gp + f * 2 + Vector((1, 0, 2)), gp, 220); rain(T, 0.1)
def s10(t, d, T):   # "She was drawing a woman on the pavement.": TOP-DOWN glide over her chalk mothers, again and again
    girl_draw(T); k = eio(t / d); shoot(Vector((ALY.x + lerp(-2, 1.5, k), ALY.y + lerp(-2, 4, k), lerp(16, 11, k))), Vector((ALY.x + lerp(-1, 1.2, k), ALY.y + lerp(-1, 3.2, k), 0)), 28, roll=lerp(-0.3, 0.2, k), t=T); key(Vector((ALY.x, ALY.y, 12)), ALY, 300)
def s11(t, d, T):   # "Over and over.": MACRO on the chalk box (the orange piece shaped like headphones = rewatch clue)
    girl_draw(T); cp = CBOX.location + Vector((0, 0, 0.4)); k = eio(t / d); shoot(cp + Vector((lerp(1.6, 1.1, k), -lerp(1.8, 1.2, k), 0.9)), cp, 50, t=T); key(cp + Vector((1, -1, 2)), cp, 80)
def s12(t, d, T):   # "Then the cloud smiled.": CRASH ZOOM on the Smudge - its eyes open, the eraser grin stretches
    o = eout(seg(t, 0, 0.25)); sm = seg(t, 0.3 * d, 0.8 * d); smudge(sm, t > 0.2 * d, T); bpy.context.view_layer.update(); c = SM_.matrix_world.translation + Vector((0, -6, 0.5))
    shoot(c + Vector((0, -lerp(60, 22, o), lerp(-30, -8, o))), c, lerp(24, 34, o), shake=0.006 * (1 - seg(t, 0.25, 0.8)), t=T); rain(T, 0.0)
def s13(t, d, T):   # "It started pouring.": WHIP - the rain slams into the alley, puddles, chalk running
    girl_draw(T, 'lash_scared', None, 'o_small'); smudge(1.0, True, T); k = eio(t / d); shoot(Vector((ALY.x + lerp(4, -3, k), ALY.y - 10, lerp(9, 5, k))), Vector((GSP.x, GSP.y, 1.5)), 22, shake=0.005, t=T); rain(T, 1.0)
def s14(t, d, T):   # "My umbrella barely covered her.": Noob holds the big umbrella over her; it is too small for both
    girl_draw(T, 'lash_scared', None, 'o_small'); noob_shelter(T, 0.0, 'scared'); c = (head(N) + head(GI)) / 2; k = eio(t / d)
    shoot(c + Vector((lerp(5.0, 4.0, k), -lerp(6.0, 5.0, k), 1.0)), c + Vector((0, 0, -0.4)), 28, shake=0.003, t=T); rain(T, 1.0); key(c + Vector((2, -4, 3)), c, 450)
def s15(t, d, T):   # "So I stayed outside it.": LOW ANGLE - he touches his headphones, then steps back into the rain, arm still holding it over her
    girl_draw(T, 'lash_scared'); k1 = seg(t, 0, 0.35 * d); st = seg(t, 0.4 * d, d); noob_shelter(T, st, 'determined')
    if k1 < 1: N.pose(aL=2.6 * eout(k1), aR=2.2, up=0.1)
    hp = head(N); f = fwd(N.root.rotation_euler.z); shoot(hp + f * 3.2 + Vector((f.y, -f.x, 0)) * 2.4 + Vector((0, 0, -2.6)), hp + Vector((0, 0, -0.4)), 22, t=T); rain(T, 1.0); key(hp + f * 3 + Vector((0, 0, 1)), hp, 300)
def s16(t, d, T):   # "My fingers went first.": MACRO on his hand turning into a clean white gap
    girl_draw(T); noob_shelter(T, 1.0, 'scared'); erase({'foreL': 'ghost' if t > 0.4 * d else None}); bpy.context.view_layer.update(); hp = N.el['L'].matrix_world @ Vector((0, 0, -0.7)); k = eio(t / d)
    shoot(hp + Vector((lerp(-3.0, -2.6, k), lerp(3.4, 3.0, k), 2.6)), hp, 35, t=T); rain(T, 1.0); key(hp + Vector((-1, -2, 2)), hp, 150)
def s17(t, d, T):   # "Then my arm.": SIDE - the whole arm and body fade, the umbrella hand stays
    girl_draw(T); noob_shelter(T, 1.0, 'scared'); erase({'armL': 'ghost', 'body': 'ghost' if t > 0.45 * d else None}); hp = head(N); k = eio(t / d)
    f = fwd(N.root.rotation_euler.z); sd = Vector((f.y, -f.x, 0)); shoot(hp + f * lerp(7.5, 6.5, k) + sd * 2.2 + Vector((0, 0, -1.2)), hp + Vector((0, 0, -1.9)), 26, t=T); rain(T, 1.0); key(hp + f * 3 + Vector((0, 0, 2)), hp, 250)
def s18(t, d, T):   # "Then my face.": CLOSE-UP, his face fades away, only the orange headphones are left floating
    girl_draw(T); noob_shelter(T, 1.0, 'teary'); erase({'armL': 'ghost', 'body': 'ghost', 'head': 'ghost' if t > 0.5 * d else None}); hp = head(N); f = fwd(N.root.rotation_euler.z); k = eio(t / d)
    shoot(hp + f * lerp(3.2, 2.5, k) + Vector((0.4, 0, 0.1)), hp, 40, t=T); rain(T, 1.0); key(hp + f * 2 + Vector((1, 0, 2)), hp, 200)
def s19(t, d, T):   # "I thought nobody would ever remember me.": CRANE UP - only a floating umbrella and headphones over the drawing girl, the Smudge grinning
    girl_draw(T, 'lash_sad'); noob_shelter(T, 1.0, 'teary'); erase({'armL': 'ghost', 'armR': 'ghost', 'body': 'ghost', 'head': 'ghost'}); smudge(1.0, True, T); k = eio(t / d)
    shoot(Vector((GSP.x + lerp(3, 6, k), GSP.y - lerp(6, 14, k), lerp(4, 22, k))), Vector((GSP.x, GSP.y, lerp(2, 6, k))), 26, t=T); rain(T, 0.8)
def s20(t, d, T):   # "Then I felt something drawing my fingers back.": MACRO - chalk lines draw his hand, it comes back in chalk
    girl_draw(T, 'lash_happy', tgt='noob'); noob_shelter(T, 1.0, 'scared'); erase({'armL': 'ghost', 'foreL': 'chalk', 'armR': 'ghost', 'body': 'ghost', 'head': 'ghost'}); NCH.hide_render = False
    bpy.context.view_layer.update(); hp = N.el['L'].matrix_world @ Vector((0, 0, -0.7)); k = eio(t / d); shoot(hp + Vector((lerp(-3.0, -2.6, k), lerp(3.4, 3.0, k), 2.6)), hp, 35, t=T); rain(T, 0.5); key(hp + Vector((-1, -2, 2)), hp, 200)
def s21(t, d, T):   # TOP-DOWN on the pavement: she has drawn HIM, headphones and all
    girl_draw(T, 'lash_happy', tgt='noob'); NCH.hide_render = False; k = eio(t / d); c = NCH.location.copy()
    shoot(c + Vector((lerp(0.8, 0.2, k), -lerp(1.5, 0.6, k), lerp(8, 6, k))), c, 30, roll=lerp(0.4, 0.1, k), t=T); rain(T, 0.3); key(c + Vector((0, -1, 6)), c, 200)
def s22(t, d, T):   # GIRL: "Mommy taught me how to draw people home.": CLOSE-UP, proud smile
    girl_draw(T, 'lash_happy', 'girl', 'smile', tgt='noob'); NCH.hide_render = False; sunbreak(seg(t, 0, d) * 0.5); gp = head(GI); f = fwd(GI.root.rotation_euler.z); k = eio(t / d)
    shoot(gp + f * lerp(2.9, 2.4, k) + Vector((-0.5, 0, 0.2)), gp, 40, t=T); key(gp + f * 2 + Vector((1, 0, 2)), gp, 240, (1, 0.9, 0.75))
def s23(t, d, T):   # Noob is back - colour floods into him, the rain stops, sun breaks through, he looks at his hands
    girl_draw(T, 'lash_happy', None, 'grin', tgt='noob'); sunbreak(0.5 + 0.5 * seg(t, 0, d)); NCH.hide_render = False
    erase({'armL': 'chalk', 'armR': 'chalk', 'body': 'chalk', 'head': 'chalk'} if t < 0.35 * d else {})
    N.place(GSP.x + 2.2, GSP.y - 2.6, 0, yaw_to(-0.5, 1), NS); N.pose(aL=1.2, aR=1.2, up=0.2); noob_face(T, 'sparkle' if t > 0.35 * d else 'shocked'); U_N.location = (GSP.x + 3.6, GSP.y - 3.6, 0.4); U_N.rotation_euler = (1.3, 0, 0.4)
    hp = head(N); f = fwd(N.root.rotation_euler.z); k = eio(t / d); shoot(hp + f * lerp(5.5, 4.2, k) + Vector((1.2, 0, -0.4)), hp + Vector((0, 0, -0.6)), 28, t=T); key(hp + f * 3 + Vector((0, 0, 2)), hp, 300, (1, 0.9, 0.75))
def s24(t, d, T):   # "And her drawing on the pavement... blinked.": SLOW PUSH down onto the chalk mother - she blinks, a chalk hand rises
    sunbreak(1.0); girl_draw(T, 'lash_happy'); bl = WT(('blinked', 'blinked.'), L(15) + 0.5, LE(15) - 0.4) - (CURT[0] - t)
    MOMT.image = MOMB if bl <= t < bl + 0.22 else MOMI; HAND.location = MOM.location + Vector((0.9, -0.6, -1.2 + 1.1 * seg(t, bl + 0.3, d))); HAND.rotation_euler = (0.2, -0.3, 0)
    c = MOM.location.copy(); k = eio(t / d); shoot(c + Vector((0.3, -lerp(3.0, 1.2, k), lerp(9.0, 6.2, k))), c, lerp(28, 34, k), t=T); key(c + Vector((0, -2, 6)), c, 160)
def s25(t, d, T):   # "Could you draw someone you love from memory?": CRANE UP out of the alley to the umbrella bridges, sun through the clouds
    sunbreak(1.0); girl_draw(T, 'lash_happy'); N.place(GSP.x + 2.2, GSP.y - 2.6, 0, yaw_to(-0.5, 1), NS); N.pose(aL=0.3, up=0.2); noob_face(T, 'happy'); smudge(0.0, False, T)
    k = eio(t / d); shoot(Vector((ALY.x + lerp(1, 3, k), ALY.y - lerp(9, 32, k), lerp(5, 44, k))), Vector((ALY.x + lerp(0, 2, k), lerp(0, 20, k), lerp(2, 30, k))), lerp(26, 20, k), t=T)
def s26(t, d, T): c00(t + 0.2, d + 0.4, T)                 # match back to the hook = loop

SH_ = [(0.0, c00), (L(1) - 0.15, s01), (L(2) - 0.1, s02), (WT(('a', 'storm'), L(2) + 1.0, LE(2) - 1.2) - 0.05, s03),
       (L(3) - 0.1, s04), (WT(('even',), L(3) + 1.2, LE(3) - 0.6) - 0.05, s05), (L(4) - 0.1, s06), (L(5) - 0.1, s07), (WT(('girl',), L(5) + 0.5, LE(5) - 0.5) - 0.05, s08),
       (L(6) - 0.1, s09), (L(7) - 0.1, s10), (WT(('over',), L(7) + 1.2, LE(7) - 0.4) - 0.05, s11), (L(8) - 0.3, s12), (L(9) - 0.1, s13), (WT(('my',), L(9) + 0.6, LE(9) - 0.8) - 0.05, s14),
       (L(10) - 0.1, s15), (L(11) - 0.1, s16), (WT(('then',), L(11) + 0.6, LE(11) - 1.2) - 0.05, s17), (WT(('then',), WT(('then',), L(11) + 0.6, LE(11) - 1.2) + 0.3, LE(11) - 0.5) - 0.05, s18),
       (L(12) - 0.1, s19), (L(13) - 0.1, s20), (WT(('drawing',), L(13) + 0.4, LE(13) - 0.6) - 0.05, s21), (L(14) - 0.1, s22), (LE(14) + 0.05, s23), (L(15) - 0.3, s24), (L(16) - 0.1, s25), (END - 1.0, s26)]
SHOTS = SH_; FB = [round(s * FPS) for s, _ in SHOTS] + [round(END * FPS)]
assert all(FB[i] < FB[i + 1] for i in range(len(FB) - 1)), list(zip([s[1].__name__ for s in SHOTS], FB))
LAST = [-1]
def apply(f):
    i = max(j for j in range(len(SHOTS)) if FB[j] <= f); T = f / FPS; s0 = FB[i] / FPS; d = (FB[i + 1] - FB[i]) / FPS
    if LAST[0] != i: park(); LAST[0] = i
    for o in D.objects:
        if o.name.startswith('e1_') and o.hide_render and SHOTS[i][1].__name__ != 's03': o.hide_render = False
    CURT[0] = T; SHOTS[i][1](T - s0, d, T); backdrop()
if __name__ == '__main__' and MODE != 'none':
    json.dump({'names': [s[1].__name__ for s in SHOTS], 'fb': FB, 'end': END}, open(P + '/build/cuts.json', 'w'))
    os.makedirs(P + '/out/st', exist_ok=True)
    if MODE == 'stills':
        if os.environ.get('FAST'): SC.render.resolution_percentage = 50
        sel = [int(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else range(len(SHOTS))
        for i in sel:
            f = (FB[i] + FB[i + 1]) // 2; LAST[0] = -1; FACING.clear(); apply(f); bpy.context.view_layer.update()
            for who, ch, tg in FACING:
                fw = fwd(ch.root.rotation_euler.z); dv = (Vector(tg) - ch.root.matrix_world.translation); dv.z = 0; c = fw.dot(dv.normalized())
                print(f'FACING {SHOTS[i][1].__name__} {who}: {c:+.2f} ' + ('OK' if c > 0.7 else 'WRONG'), flush=True)
            render_frames(apply, [f], f'{P}/out/st/s{i:02d}')
    elif MODE == 'render':
        a, b = int(sys.argv[2]), int(sys.argv[3]); SC.frame_start = FB[a]; SC.frame_end = FB[b] - 1; studio.APPLY[0] = apply
        SC.render.use_overwrite = False; SC.render.use_placeholder = True; SC.render.filepath = P + '/out/fr/g_'; bpy.ops.render.render(animation=True)
    print('DONE', flush=True)
