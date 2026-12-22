# YOUR REFLECTION BLINKS FIRST (Noob W, for Dec 28). Mirror Street at sunset: every shop window holds a reflection world.
# The Noob we follow lives in the BACKWARDS world (every shop sign is mirrored from the very first shot = rewatch clue).
# His "reflection" is the real Noob, trapped. He touches the glass, they swap, the signs read normally - and he is the one inside now.
# New body standard (bendy limbs), new monster: THE GLASS SMILE (only ever seen inside reflections). Strict QA: facing check + shotqa.
import sys, json, math, random, time, os; sys.path.insert(0, '/home/claude/bl')
from studio import *; import studio
import gptkit as GK, facekit as FK, mocap as MC, lipsync2 as LS, bendy as BD
from mathutils import Vector
import soundfile as sf
from PIL import Image as PI, ImageDraw as PD, ImageFont as PFt, ImageOps
P = '/home/claude/p26'; AS = '/home/claude/assets/'; SM = AS + 'facekit/seamless/'; SRC = AS + 'facekit/src/'
MODE = sys.argv[1] if len(sys.argv) > 1 else 'stills'
TM = json.load(open(P + '/build/timing.json')); LN = TM['lines']; END = TM['end']; WDS = TM['words']
def L(i): return LN[f'{i:02d}'][0]
def LE(i): return LN[f'{i:02d}'][1]
def WT(word, after=0.0, default=None):
    ws = (word,) if isinstance(word, str) else tuple(word)
    for w, t0, t1, who in WDS:
        if t0 >= after - 0.01 and w.lower().strip('.,!?:') in ws: return t0
    return after if default is None else default
_BL = {}
def blinking(T, seed):
    if seed not in _BL:
        r_ = random.Random(100 + seed); t_ = r_.uniform(0.3, 1.5); ev = []
        while t_ < 90: ev.append(t_); t_ += r_.uniform(1.6, 4.4)
        _BL[seed] = ev
    return any(0 <= T - e < 0.1 for e in _BL[seed])
F1 = '/root/.fonts/LuckiestGuy-Regular.ttf'

# ---------------------------------------------------------------- scene: Mirror Street at sunset
t0 = time.time(); SC = reset_scene((540, 960), 4); _c = SC.cycles; _c.max_bounces = 4; _c.diffuse_bounces = 1; _c.glossy_bounces = 2; _c.transparent_max_bounces = 8; _c.use_adaptive_sampling = False; _c.denoising_prefilter = 'FAST'
SC.view_settings.view_transform = 'AgX'
try: SC.view_settings.look = 'AgX - Punchy'
except Exception: pass
WRLD, WBG = sky_world(1.0, 12, 180); SUN = sun(4.2, 14, 180, (1.0, 0.72, 0.5))       # low warm sun from the street side, lighting the shopfronts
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
def alpha_mat(col, a, emit=0.0, name='am', rough=0.4, spec=0.5):
    m = D.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*lin(col), 1)
    b.inputs['Alpha'].default_value = a; b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = spec
    if emit: b.inputs['Emission Color'].default_value = (*lin(col), 1); b.inputs['Emission Strength'].default_value = emit
    return m
STONE = tex(SM + 'stone.png', 0.16, 'stone'); PLAST = [tex(SM + 'plaster.png', 0.12, f'pl{i}', tint=c) for i, c in enumerate(('#ffd2b0', '#cfe8ff', '#ffe5a8', '#e8d0ff', '#c8f0d8', '#ffc8c8'))]
part('ground', (500, 500, 0.2), (0, -40, -0.1), STONE, None, bev=0.0)
part('road', (500, 14, 0.06), (0, -16, 0.02), noise_mat('#3a3d42', '#4a4d52', 0.8, 0.9, 'asphalt'), None, bev=0.0)
GLASS = alpha_mat('#a8c8e8', 0.06, 0.0, 'glass', rough=0.03, spec=0.35); DARKIN = mat('#3a2a2a', 0.9); WOOD = mat('#6b4a2b', 0.6)
SHOPS = [('BAKERY', '#e76f51'), ('TOYS', '#2a9d8f'), ('BOOKS', '#264653'), ('FLOWERS', '#e9c46a'), ('CLOCKS', '#8e5bb5'), ('HATS', '#d62828'), ('CANDY', '#ff70a6')]
def sign_imgs(txt, col):
    im = PI.new('RGB', (512, 128), col); d = PD.Draw(im); d.rectangle((6, 6, 505, 121), outline=(255, 245, 220), width=8)
    d.text((256, 66), txt, font=PFt.truetype(F1, 78), fill=(255, 250, 235), anchor='mm'); a = f'{P}/build/sign_{txt}.png'; b = f'{P}/build/sign_{txt}_m.png'
    im.save(a); ImageOps.mirror(im).save(b); return bpy.data.images.load(a), bpy.data.images.load(b)
SIGNS = []; SHOPX = {}
for k, (nm_, col) in enumerate(SHOPS):
    x0 = (k - 3) * 14.0; pm = PLAST[k % len(PLAST)]; SHOPX[nm_] = x0
    for (sx, x) in ((2.5, -5.75), (2.5, 5.75)): part('pillar', (sx, 1.0, 22), (x0 + x, 0.5, 11), pm, None, bev=0.15)
    part('top', (14, 1.0, 12.8), (x0, 0.5, 15.6), pm, None, bev=0.15)
    part('roofc', (14.4, 11, 1.0), (x0, 5.5, 22.4), mat('#5b4636', 0.7), None, bev=0.2)
    part('room_floor', (9.4, 9, 0.1), (x0, 5.0, 0.03), WOOD, None, bev=0.0); part('room_back', (9.4, 0.4, 10), (x0, 9.3, 6), mat(col, 0.9), None, bev=0.0)
    for x in (-4.7, 4.7): part('room_side', (0.4, 9, 10), (x0 + x, 5.0, 6), DARKIN, None, bev=0.0)
    part('room_ceil', (9.4, 9, 0.4), (x0, 5.0, 10.4), DARKIN, None, bev=0.0)
    for j in range(3): part('shelf', (7.0, 1.2, 0.25), (x0, 8.4, 3.2 + 2.2 * j), WOOD, None, bev=0.05)
    for j in range(9): part('item', (0.7, 0.7, 0.9), (x0 - 3 + 0.75 * j, 8.4, 3.8 + 2.2 * (j % 3)), mat(['#ffd35c', '#ff70a6', '#70d6ff', '#8ac926', '#ff9770'][j % 5], 0.5), None, bev=0.1)
    light('POINT', (x0, 5.5, 9.0), 900, (1.0, 0.8, 0.55), 1.5, name='shoplamp')
    obj('glass', quad_mesh(9.0, 9.2), (x0, -0.02, 4.6), (0, 0, 0), None, GLASS)
    ia, ib = sign_imgs(nm_, col); sg, st_ = img_plane('sign', ia, 7.5, 1.9, (x0, -0.05, 12.6), emit=0.5); SIGNS.append((st_, ia, ib))
for k in range(-4, 5): part('facade_far', (13.5, 10, 26), (k * 14.0, -38, 13), PLAST[(k + 9) % len(PLAST)], None, bev=0.2)
for x in (-35, -21, -7, 7, 21, 35): place_ = None
def lamp(x, y):
    part('lp', (0.3, 0.3, 9), (x, y, 4.5), mat('#2b2b30', 0.5), None, bev=0.05); obj('lpb', sphere_mesh(0.6, 16), (x, y, 9.3), (0, 0, 0), None, mat('#ffe2a8', 0.3, emit=5.0))
for x in (-28, -14, 0, 14, 28): lamp(x + 7, -7.5)
SKY, _ = img_plane('sky', bpy.data.images.load(SRC + 'sky_golden.png'), 560, 190, (0, -300, 60), emit=1.0); SKY.visible_shadow = False
def backwards(on):
    for st_, ia, ib in SIGNS: st_.image = ib if on else ia
# fog writing "HELP ME" inside the bakery glass
FOGI = []
for k, txt in enumerate(('', 'HE', 'HELP', 'HELP M', 'HELP ME')):
    im = PI.new('RGBA', (512, 512), (235, 240, 245, 70)); d = PD.Draw(im)
    if txt: d.text((256, 250), txt, font=PFt.truetype(F1, 110), fill=(235, 240, 245, 0), anchor='mm', stroke_width=0)
    a = np.array(im); im2 = PI.new('RGBA', (512, 512), (0, 0, 0, 0)); d2 = PD.Draw(im2)
    if txt: d2.text((256, 250), txt, font=PFt.truetype(F1, 110), fill=(30, 40, 60, 210), anchor='mm')
    out = PI.alpha_composite(im, im2); p_ = f'{P}/build/fog{k}.png'; out.save(p_); FOGI.append(bpy.data.images.load(p_))
FOG, FOGT = img_plane('fog', FOGI[0], 4.5, 4.5, (SHOPX['BAKERY'], 0.06, 4.4), rot=(0, 0, math.pi), emit=0.3)
# a living room with a standing mirror and a sheet (for "never touch a mirror")
RM = Vector((140.0, 0.0, 0.0))
part('rm_floor', (24, 20, 0.3), (RM.x, RM.y, 0.15), mat('#b5835a', 0.6), None, bev=0.0); part('rm_back', (24, 0.5, 14), (RM.x, RM.y + 10, 7), tex(SM + 'plaster.png', 0.12, 'rmw', tint='#ffe9d6'), None, bev=0.0)
for x in (-12, 12): part('rm_side', (0.5, 20, 14), (RM.x + x, RM.y, 7), mat('#ffe9d6', 0.9), None, bev=0.0)
part('mirror_frame', (5.2, 0.4, 8.2), (RM.x + 3, RM.y + 9.4, 4.6), mat('#c9a227', 0.35, metal=0.6), None, bev=0.15)
obj('mirror', quad_mesh(4.4, 7.4), (RM.x + 3, RM.y + 9.15, 4.6), (0, 0, 0), None, mat('#ffffff', 0.02, metal=1.0))
SHEET = part('sheet', (5.6, 0.3, 8.6), (0, -900, 0), mat('#f4f1ea', 0.9), None, bev=0.12)
light('POINT', (RM.x, RM.y, 12), 1500, (1.0, 0.85, 0.65), 2.0, name='rmlamp')
# THE GLASS SMILE (upgraded 21 Dec): the GPT Pack 15 "Face Wall" - a giant face (11 m wide, nearly twice Noob's height)
# that rises out of the floor at the back of the reflection world, too big for the room. Its lids blink slowly (it blinks FIRST).
import re
from mathutils import Quaternion
GS_ = empty('glass_smile', (0, -900, 0)); _b = set(D.objects)
bpy.ops.import_scene.gltf(filepath=AS + 'gpt3d/monsters15/the_face_wall.glb'); _imp = set(D.objects) - _b
FW = {re.sub(r'\.\d{3}$', '', o.name): o for o in _imp}
for o in _imp:
    if o.parent is None or o.parent not in _imp: o.parent = GS_; o.matrix_parent_inverse.identity(); o.location = (0, 0, 0)
for n_ in ('head', 'jaw'): add_ink(FW[n_], 0.05)
FWR = {n_: FW[n_].rotation_quaternion.copy() for n_ in ('jaw', 'eyeball.L', 'eyeball.R', 'eyelid_upper.L', 'eyelid_upper.R', 'eyelid_lower.L', 'eyelid_lower.R')}
def _q(ax, deg): return Quaternion(ax, math.radians(deg))
def glass_smile(x, rise, T, grin=None, look=None):
    if rise <= 0: GS_.location = (0, -900, 0); return
    s_ = 0.9; GS_.scale = (s_, s_, s_); GS_.rotation_euler = (0, 0.02 * math.sin(T * 1.1), 0)
    GS_.location = (BX + 0.3 * (x - BX) + 0.12 * math.sin(T * 0.7), 6.6, lerp(-8.0, 0.3, eout(rise)))
    g = rise if grin is None else grin
    FW['jaw'].rotation_quaternion = FWR['jaw'] @ _q((1, 0, 0), lerp(0.0, 18.0, eio(min(1.0, g))))
    ph = (T + 0.6) % 2.9; b_ = max(0.0, 1.0 - abs(ph - 0.3) / 0.3) if ph < 0.6 else 0.0      # slow heavy blink every 2.9 s
    for sd in 'LR':
        FW['eyelid_upper.' + sd].rotation_quaternion = FWR['eyelid_upper.' + sd] @ _q((1, 0, 0), 39 * b_)
        FW['eyelid_lower.' + sd].rotation_quaternion = FWR['eyelid_lower.' + sd] @ _q((1, 0, 0), -39 * b_)
        if look is None: FW['eyeball.' + sd].rotation_quaternion = FWR['eyeball.' + sd] @ _q((0, 0, 1), 7 * math.sin(T * 0.9)); continue
        bpy.context.view_layer.update(); eb = FW['eyeball.' + sd]; lp = eb.parent.matrix_world.inverted() @ Vector(look); dv = lp - eb.location   # target in the head's space
        yw = max(-35.0, min(35.0, math.degrees(math.atan2(dv.x, -dv.y)))); pt = max(-30.0, min(30.0, math.degrees(math.atan2(-dv.z, math.hypot(dv.x, dv.y)))))
        eb.rotation_quaternion = FWR['eyeball.' + sd] @ _q((0, 0, 1), yw) @ _q((1, 0, 0), pt)   # the eyes TRACK the character
BLIND = part('blind', (9.2, 0.12, 9.4), (SHOPX['HATS'], 0.15, 13.9), mat('#7a2e2e', 0.8), None, bev=0.02)
KEY = light('AREA', (0, 0, -50), 0, (1.0, 0.85, 0.7), 3.0, name='key')
for a_v in ('visible_camera', 'visible_glossy', 'visible_transmission'):
    try: setattr(KEY, a_v, False)
    except Exception: pass

# ---------------------------------------------------------------- cast (all on the new bendy body)
CAST = dict(noobw=dict(shirt='#0d69ac', pants='#4b974b', logo='W', phones=True, face='smile'), noobr=dict(shirt='#0d69ac', pants='#4b974b', logo='W', phones=True, face='smile'),
            girl=dict(skin='#ffd2b0', shirt='#ff70a6', pants='#3d405b', arms='shirt', face='smile', hair='glb:pig', hairc='#6b3e1e'),
            girlr=dict(skin='#ffd2b0', shirt='#ff70a6', pants='#3d405b', arms='shirt', face='smile', hair='glb:pig', hairc='#6b3e1e'),
            mom=dict(skin='#c68642', shirt='#2a9d8f', pants='#264653', arms='shirt', face='smile'), kid=dict(skin='#c68642', shirt='#ffd35c', pants='#3f6fb5', arms='shirt', face='smile'),
            keeper=dict(skin='#e0ac69', shirt='#f4f1ea', pants='#6d6875', arms='shirt', face='smile'))
C = {k: BD.bendify(Char(k, v)) for k, v in CAST.items()}; N, R, G, GR, MO, KD, KP = (C[k] for k in CAST)
GK.hair(MO, 'hair_long_wavy', '#2b1a10'); GK.hair(KD, 'hair_space_buns', '#2b1a10', accent='#ff6fae'); _b = set(D.objects); bpy.ops.import_scene.gltf(filepath=AS + 'gpt3d/hair22b/17_silver_sides.glb'); _h = set(D.objects) - _b
for o in _h:
    if o.parent is None or o.parent not in _h: o.parent = KP.neck; o.matrix_parent_inverse.identity(); o.location = (0, 0, 0); o.rotation_euler = (0, 0, 0); o.scale = (1, 1, 1)

GK.outfit(KP, [('apron_torso', ['body'], {'fabric': '#f4f1ea', 'fabric2': '#e76f51', 'trim': '#e76f51'})])
# s17 upgrade (21 Dec): the trapped Noob's smile stretches TOO WIDE (GPT face piece 16B); his drawn mouth is removed while it shows
_b = set(D.objects); bpy.ops.import_scene.gltf(filepath=AS + 'gpt3d/faces16b/too_wide_smile.glb'); WIDE = list(set(D.objects) - _b)
WIDE_ROOT = [o for o in WIDE if o.parent is None or o.parent not in WIDE]
for o in WIDE_ROOT: o.parent = R.neck; o.matrix_parent_inverse.identity(); o.location = (0, 0, 0); o.rotation_euler = (0, 0, 0); o.scale = (1, 1, 1)
_b = set(D.objects); bpy.ops.import_scene.gltf(filepath=AS + 'gpt3d/faces16b/hollow_sockets.glb'); HOL = list(set(D.objects) - _b)
for o in HOL:
    if o.parent is None or o.parent not in HOL: o.parent = R.neck; o.matrix_parent_inverse.identity(); o.location = (0, 0, 0); o.rotation_euler = (0, 0, 0); o.scale = (1, 1, 1)
BLANKF = studio.bimg('fk_blank', np.zeros((512, 512, 4), np.float32))
def wide_smile(k):
    for o in HOL: o.hide_render = k <= 0.01
    for o in WIDE: o.hide_render = k <= 0.01
    for o in WIDE_ROOT: o.scale = (lerp(0.35, 1.0, k), 1.0, lerp(0.7, 1.0, k))
wide_smile(0)
CURT = [0.0]
cam = make_cam()
for m_ in D.materials: m_.cycles.emission_sampling = 'NONE'
print('built', round(time.time() - t0, 1), 'objects', len(D.objects), flush=True)

# ---------------------------------------------------------------- helpers
NS = 0.8
FACING = []
def yaw_to(dx, dy): return math.atan2(dx, -dy)
def fwd(yaw): return Vector((math.sin(yaw), -math.cos(yaw), 0))
def head(ch): bpy.context.view_layer.update(); return ch.head.matrix_world.translation.copy()
def shoot(pos, look, lens, **kw): cam_set(cam, pos, look, lens, **kw)
def key(pos, look, e=300, col=(1.0, 0.85, 0.7)):
    KEY.location = pos; KEY.data.energy = e; KEY.data.color = col; KEY.rotation_euler = (Vector(look) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
def backdrop():
    bpy.context.view_layer.update(); cp = cam.matrix_world.translation; d = cam.matrix_world.to_quaternion() @ Vector((0, 0, -1)); d.z = 0
    if d.length < 1e-3: d = Vector((0, -1, 0))
    d.normalize(); SKY.location = cp + d * 290 + Vector((0, 0, 55)); SKY.rotation_euler = (0, 0, math.atan2(-d.x, d.y))
def face(ch, T, eyes='happy', rest='smile', brows='brow_neutral', extras=(), look=(0, 0), seed=0):
    kw = dict(eyes=eyes, mouth=rest, brows=brows, extras=tuple(extras), look=look, t=T)
    if blinking(T, seed): kw['blink'] = True
    FK.set_face(ch, **kw)
MIRROR_KEYS = {'aL': 'aR', 'aR': 'aL', 'sL': 'sR', 'sR': 'sL', 'lL': 'lR', 'lR': 'lL', 'eL': 'eR', 'eR': 'eL', 'kL': 'kR', 'kR': 'kL'}
def mirrored(kw): return {MIRROR_KEYS.get(k, k): (-v if k in ('yaw', 'tilt', 'side', 'twist') else v) for k, v in kw.items()}
def stand(ch, x, y, yaw, s=NS, kw=None, z=0.0):
    ch.place(x, y, z, yaw, s); ch.pose(**(kw or {}))
def reflect(src_xy, s=NS, yaw_out=0.0):
    """mirror position across the glass plane y=0, and the facing"""
    x, y = src_xy; return x, -y, math.pi - yaw_out
def park():
    park_all(); KEY.data.energy = 0; glass_smile(0, 0, 0); wide_smile(0); FOG.hide_render = True; BLIND.location.z = 13.9; FOGT.image = FOGI[0]; SHEET.location = (0, -900, 0); backwards(True)
BX = SHOPX['BAKERY']
def noob_pair(T, kwN, kwR, d=2.6, x=BX, eN='happy', eR='happy', mN='smile', mR='smile', exR=()):
    """Noob outside the bakery facing the glass (+y), his 'reflection' inside at the mirrored spot facing out (-y)"""
    stand(N, x, -d, yaw_to(0, 1), NS, kwN); stand(R, x, d, yaw_to(0, -1), NS, mirrored(kwR))
    face(N, T, eN, mN, seed=1); face(R, T, eR, mR, extras=exR, seed=1)
    FACING.append(('noob', N, Vector((x, 0, 0)))); FACING.append(('reflection', R, Vector((x, -d, 0))))
def wave(T, lag=0.0):
    tt = T - lag; return dict(sR=1.9 + 0.35 * math.sin(tt * 9), eR=0.6 + 0.4 * math.sin(tt * 9), up=0.1)

# ---------------------------------------------------------------- shots
def c00(t, d, T):   # HOOK (v2): Noob faces US, terrified - but his "reflection" behind him ALSO faces us (impossible), hollow-eyed, smiling too wide,
    #                 and the giant face behind it is already opening its mouth, eyes on Noob. Readable in 0.5 s on a phone.
    k = eio(t / d); cp = Vector((BX + lerp(1.2, 0.9, k), lerp(-10.8, -9.2, k), 3.9))
    stand(N, BX - 0.8, -2.2, yaw_to(0.15, -1), NS, dict(up=0.25, aL=0.45, aR=0.45, eL=0.9, eR=0.9, tilt=-0.08)); face(N, T, 'terrified', 'o_small', extras=('sweat',), seed=1)
    stand(R, BX + 1.1, 2.3, yaw_to(-0.1, -1), NS, dict(aL=0.15, aR=0.15, tilt=0.22)); wide_smile(1.0); R.ftex.image = BLANKF
    FACING.append(('noob faces camera', N, cp)); FACING.append(('reflection faces camera', R, cp))
    glass_smile(BX + 1.2, 1.0, T, grin=0.55 + 0.45 * k, look=head(N))
    shoot(cp, Vector((BX + 0.25, 0.4, 3.5)), lerp(30, 34, k), shake=0.003, t=T); key(Vector((BX + 2, -6, 6)), Vector((BX, -1, 3.5)), 600)
def s01(t, d, T):   # "In this town, never stare at your reflection.": CRANE DOWN Mirror Street at sunset, shop windows glowing (signs backwards!)
    k = eio(t / d); stand(G, -16, -4, yaw_to(1, 0.2), 0.62, dict(up=0.1)); G.walk(T * 6, 0.45)
    shoot(Vector((lerp(-34, -22, k), lerp(-30, -22, k), lerp(28, 7, k))), Vector((lerp(-6, 0, k), 0, lerp(8, 6, k))), lerp(18, 24, k), roll=lerp(0.18, 0, k), t=T)
def s02(t, d, T):   # "Because sometimes, it stares back longer.": OVER HER SHOULDER - the girl turns away from the toy shop, her reflection keeps staring at us
    x = SHOPX['TOYS']; tr = seg(t, 0.1 * d, 0.5 * d); stand(G, x + 0.4, -2.2, lerp(yaw_to(0, 1), yaw_to(0.2, -1), eio(tr)), 0.62, dict(up=0.1)); face(G, T, 'lash_neutral', 'smile', seed=3)
    stand(GR, x + 0.4, 2.2, yaw_to(0, -1), 0.62, dict(up=-0.15)); face(GR, T, 'lash_neutral', 'frown', seed=3); FACING.append(('girl reflection', GR, Vector((x, -6, 0))))
    k = eio(t / d); shoot(Vector((x + lerp(-3.0, -2.0, k), -7.5, 3.4)), Vector((x + 0.4, 1.8, 2.6)), lerp(28, 36, k), t=T); key(Vector((x - 2, -5, 5)), Vector((x, 1, 2)), 300)
def s03(t, d, T):   # "Mine started moving late.": SIDE 3/4 - Noob waves at the bakery window, the reflection waves one beat later
    noob_pair(T, wave(T), wave(T, 0.35)); k = eio(t / d); c = Vector((BX, 0, 3.0))
    shoot(Vector((BX + lerp(8.0, 6.8, k), -7.5, 3.8)), Vector((BX + 0.2, -1.0, 3.0)), 26, t=T); key(Vector((BX + 4, -5, 6)), c, 400)
def s04(t, d, T):   # "Then it stopped copying me.": RACK between them - Noob grins, the reflection just stands there, blank
    noob_pair(T, dict(up=0.15, aL=0.2, aR=0.2), dict(up=-0.1), eN='happy', mN='grin', eR='neutral', mR='flat'); k = eio(t / d); hp = head(N)
    shoot(hp + Vector((lerp(1.6, 2.2, k), -2.6, 0.3)), Vector((BX, lerp(-1.0, 1.8, k), hp.z - 0.2)), 34, t=T); key(hp + Vector((2, -3, 2)), hp, 260)
def s05(t, d, T):   # "It was crying.": CLOSE-UP through the glass on the reflection, tears, Noob's grin reflected faintly in the glass
    noob_pair(T, dict(up=0.15), dict(up=-0.2, tilt=0.1), eN='happy', mN='grin', eR='teary', mR='wavy', exR=('tear',)); rp = head(R); k = eio(t / d)
    shoot(rp + Vector((lerp(0.7, 0.4, k), -lerp(4.0, 3.2, k), 0.1)), rp, 40, t=T); key(rp + Vector((1, -2, 2)), rp, 160)
def s06(t, d, T):   # "It wrote on the glass. Help me.": MACRO - a finger writes HELP ME in the fog from the inside
    noob_pair(T, dict(up=0.1), dict(aL=1.5, eL=0.3, up=0.0), 1.6, eN='shocked', mN='o_small', eR='teary', mR='wavy'); w = seg(t, 0.1 * d, 0.85 * d); FOG.hide_render = False; FOGT.image = FOGI[min(4, int(w * 5))]
    fc = FOG.location.copy(); k = eio(t / d); shoot(fc + Vector((lerp(3.4, 2.6, k), -lerp(5.6, 4.6, k), 0.6)), fc + Vector((-0.3, 0, 0)), 32, t=T); key(fc + Vector((0, -3, 2)), fc, 200)
def s07(t, d, T):   # "Everyone said: never touch a mirror.": a mom yanks a sheet over the living-room mirror and pulls her kid away
    k = seg(t, 0.05 * d, 0.6 * d); SHEET.location = (RM.x + 3, RM.y + 9.0, lerp(13.0, 4.6, eout(k)))
    stand(MO, RM.x + 0.4, RM.y + 6.6, yaw_to(0.5, 1), 1.0, dict(aL=2.6, aR=2.4, eL=0.3, eR=0.3, up=0.1)); face(MO, T, 'scared', 'frown', seed=6); FACING.append(('mom', MO, Vector((RM.x + 3, RM.y + 9.4, 0))))
    stand(KD, RM.x - 1.6 - 1.2 * seg(t, 0.4 * d, d), RM.y + 5.0, yaw_to(-0.6, -1), 0.7, dict(aR=0.8, up=0.2)); face(KD, T, 'shocked', 'o_small', seed=7)
    k2 = eio(t / d); shoot(Vector((RM.x - lerp(4.2, 3.2, k2), RM.y + 0.5, 4.8)), Vector((RM.x + 1.2, RM.y + 7.8, 4.0)), 28, t=T); key(Vector((RM.x - 2, RM.y, 9)), Vector((RM.x + 2, RM.y + 8, 4)), 300)
def s08(t, d, T):   # "...never touch a mirror.": WHIP - the old shopkeeper pulls the blind down on the hat shop, shaking his head at Noob
    x = SHOPX['HATS']; BLIND.location.z = lerp(13.9, 4.7, eout(seg(t, 0.1 * d, 0.7 * d))); stand(KP, x - 1.0, -1.8, yaw_to(-0.6, -1), 1.0, dict(up=0.05, yaw=0.35 * math.sin(T * 7))); face(KP, T, 'suspicious', 'frown', 'brow_one', seed=8)
    stand(N, x - 4.0, -5.2, yaw_to(0.5, 1), NS, dict(up=0.1)); face(N, T, 'worried', 'wavy', seed=1); FACING.append(('keeper', KP, Vector((x - 4.0, -5.2, 0))))
    k = eio(t / d); shoot(Vector((x + lerp(3.0, 1.5, k), -9.0, 4.0)), Vector((x - 2.0, -2.5, 3.6)), 26, shake=0.002, t=T); key(Vector((x, -6, 7)), Vector((x - 1, -2, 3)), 350)
def s09(t, d, T):   # "Then, behind it, something smiled.": CRASH ZOOM - the Glass Smile rises behind the crying reflection
    noob_pair(T, dict(up=0.1), dict(up=-0.15), eN='scared', mN='o_small', eR='teary', mR='wavy', exR=('tear',)); glass_smile(BX + 0.6, seg(t, 0.15 * d, 0.7 * d), T, grin=seg(t, 0.4 * d, d) ** 1.6, look=head(N))
    o = eout(seg(t, 0, 0.22)); c = Vector((BX + 0.6, 4.0, 4.6)); shoot(c + Vector((0.4, -lerp(16, 9.5, o), lerp(-1.0, -0.4, o))), c, lerp(24, 32, o), shake=0.006 * (1 - seg(t, 0.25, 0.8)), t=T)
def s10(t, d, T):   # "So I touched the glass anyway.": LOW ANGLE - he touches his headphones (his sign), then reaches for the glass
    k1 = seg(t, 0, 0.4 * d); k2 = seg(t, 0.45 * d, d)
    kwN = dict(aL=2.7 * eout(k1) * (1 - k2), eL=1.6 * eout(k1) * (1 - k2), aR=1.45 * eout(k2), eR=0.25, up=0.15)
    noob_pair(T, kwN, dict(aR=1.45 * eout(k2), eR=0.25), 1.7, eN='determined', mN='flat', eR='teary', mR='wavy'); hp = head(N)
    shoot(hp + Vector((2.6, -3.6, -2.6)), hp + Vector((0.2, 1.0, -0.3)), 22, t=T); key(hp + Vector((2, -3, 0)), hp, 300)
def s11(t, d, T):   # MACRO - his hand meets the reflection's hand on the glass, a ripple of light
    noob_pair(T, dict(aR=1.45, eR=0.25, up=0.1), dict(aR=1.45, eR=0.25), 1.7, eN='determined', mN='flat', eR='teary', mR='smile'); bpy.context.view_layer.update()
    hp = N.el['R'].matrix_world @ Vector((0, 0, -1.0)); sd_ = 1.0 if hp.x >= head(N).x else -1.0; k = eio(t / d); shoot(hp + Vector((sd_ * lerp(2.4, 1.6, k), -2.2, 0.5)), hp + Vector((0, 1.0, 0)), 40, t=T); key(hp + Vector((1, -2, 1)), hp, 220, (1.0, 0.95, 0.85))
def s12(t, d, T):   # "And suddenly, I was on the other side.": FLASH - now we are INSIDE the bakery, looking out through the glass at the Noob outside
    noob_pair(T, dict(up=0.1, aR=0.2), dict(aL=1.4, aR=1.4, eL=0.2, eR=0.2, up=-0.1), 1.9, eN='happy', mN='smile', eR='shocked', mR='o_small'); rp = head(R)
    k = eio(t / d); shoot(rp + Vector((lerp(-2.6, -2.0, k), lerp(3.4, 2.8, k), 0.6)), Vector((BX + 0.6, -3.0, rp.z - 0.5)), 26, shake=0.003, t=T); key(Vector((BX, 5, 8)), rp, 300)
def s13(t, d, T):   # "Outside, every sign could finally be read.": MACRO on the BAKERY sign - the letters flip the right way round
    backwards(t < 0.45 * d); x = BX; k = eio(t / d); shoot(Vector((x + lerp(-2.5, 1.5, k), -9.0, 12.0)), Vector((x, 0, 12.6)), 34, t=T); key(Vector((x, -6, 14)), Vector((x, 0, 12.6)), 300)
def s14(t, d, T):   # WIDE - the whole street, every sign readable now, the real Noob walking away into the sunset
    backwards(False); k = eio(t / d); stand(N, lerp(BX + 1, BX - 7, k), -4.5, yaw_to(-1, 0), NS); N.walk(T * 6, 0.5); face(N, T, 'happy', 'smile', seed=1)
    shoot(Vector((BX + lerp(10, 4, k), -28, 6.5)), Vector((BX + lerp(0, -8, k), -2, 5)), 22, t=T)
def s15(t, d, T):   # "Because the real me...": FOLLOW the real Noob, he glances back at the window and smiles
    backwards(False); k = eio(t / d); x = lerp(BX - 3, BX - 9, k); stand(N, x, -4.5, lerp(yaw_to(-1, 0), yaw_to(0.4, 1), seg(t, 0.5 * d, d)), NS); N.walk(T * 6, 0.45 * (1 - seg(t, 0.5 * d, d)))
    face(N, T, 'happy', 'smile', seed=1); hp = head(N); shoot(hp + Vector((-3.6, -4.2, 0.4)), hp + Vector((0.4, 0, -0.4)), 30, t=T); key(hp + Vector((-2, -3, 2)), hp, 220)
def s16(t, d, T):   # "...was never the one you were watching.": INSIDE THE GLASS - the Noob we followed, trapped, palms on the glass, the Glass Smile behind him
    backwards(False); stand(R, BX, 1.6, yaw_to(0, -1), NS, dict(aL=1.5, aR=1.5, eL=0.3, eR=0.3, up=0.05)); face(R, T, 'scared', 'wavy', extras=('tear',), seed=1)
    glass_smile(BX + 1.0, 1.0, T, grin=0.3 + 0.7 * seg(t, 0, d), look=head(R)); rp = head(R); k = eio(t / d); shoot(rp + Vector((lerp(1.0, 0.5, k), -lerp(7.5, 5.0, k), 0.2)), rp + Vector((0, 0, -0.2)), 30, t=T); key(rp + Vector((1, -4, 2)), rp, 250)
def s17(t, d, T):   # "Are you sure you are the real one?": SLOW PUSH into the window - a beat late, the trapped Noob smiles at YOU
    backwards(False); stand(R, BX, 1.6, yaw_to(0, -1), NS, dict(aL=1.5, aR=1.5, eL=0.3, eR=0.3)); ws = eout(seg(t, 0.55 * d, 0.85 * d)); wide_smile(ws); face(R, T, 'neutral', 'flat', seed=1)
    if ws > 0.01: R.ftex.image = BLANKF; R.pose(aL=1.5, aR=1.5, eL=0.3, eR=0.3, tilt=0.22 * ws)
    rp = head(R); k = eio(t / d); shoot(rp + Vector((0.2, -lerp(6.0, 3.6, k), 0.1)), rp, 34, t=T); key(rp + Vector((0, -3, 2)), rp, 260)
def s18(t, d, T): c00(t + 0.1, d + 0.3, T)               # loop back to the hook

SH_ = [(0.0, c00), (L(1) + 1.35, s01), (L(2) - 0.1, s02), (L(3) - 0.1, s03), (L(4) - 0.1, s04), (L(5) - 0.15, s05), (L(6) - 0.1, s06), (L(7) - 0.1, s07),
       (WT(('never',), L(7) + 0.6, LE(7) - 1.0) - 0.05, s08), (L(8) - 0.2, s09), (L(9) - 0.1, s10), (WT(('glass',), L(9) + 0.5, LE(9) - 0.5) - 0.05, s11),
       (L(10) - 0.1, s12), (L(11) - 0.1, s13), (WT(('could',), L(11) + 0.5, LE(11) - 0.8) - 0.05, s14), (L(12) - 0.1, s15), (WT(('never',), L(12) + 0.8, LE(12) - 1.0) - 0.05, s16), (L(13) - 0.1, s17), (END - 1.0, s18)]
SHOTS = SH_; FB = [round(s * FPS) for s, _ in SHOTS] + [round(END * FPS)]
assert all(FB[i] < FB[i + 1] for i in range(len(FB) - 1)), list(zip([s[1].__name__ for s in SHOTS], FB))
LAST = [-1]
def apply(f):
    i = max(j for j in range(len(SHOTS)) if FB[j] <= f); T = f / FPS; s0 = FB[i] / FPS; d = (FB[i + 1] - FB[i]) / FPS
    if LAST[0] != i: park(); LAST[0] = i
    CURT[0] = T; SHOTS[i][1](T - s0, d, T); backdrop()
if __name__ == '__main__' and MODE != 'none':
    json.dump({'names': [s[1].__name__ for s in SHOTS], 'fb': FB, 'end': END}, open(P + '/build/cuts.json', 'w'))
    os.makedirs(P + '/out/st', exist_ok=True)
    if MODE == 'stills':
        if os.environ.get('FAST'): SC.render.resolution_percentage = 50
        sel = [int(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else range(len(SHOTS))
        for i in sel:
            for frac in ((0.15, 0.5, 0.85) if os.environ.get('THREE') else (0.5,)):
                f = int(FB[i] + frac * (FB[i + 1] - FB[i])); LAST[0] = -1; FACING.clear(); apply(f); bpy.context.view_layer.update()
                for who, ch, tg in FACING:
                    fw = fwd(ch.root.rotation_euler.z); dv = (Vector(tg) - ch.root.matrix_world.translation); dv.z = 0; c = fw.dot(dv.normalized()) if dv.length > 1e-3 else 1
                    print(f'FACING {SHOTS[i][1].__name__} f{f} {who}: {c:+.2f} ' + ('OK' if c > 0.6 else 'WRONG'), flush=True)
                render_frames(apply, [f], f'{P}/out/st/s{i:02d}')
    elif MODE == 'render':
        a, b = int(sys.argv[2]), int(sys.argv[3]); SC.frame_start = FB[a]; SC.frame_end = FB[b] - 1; studio.APPLY[0] = apply
        SC.render.use_overwrite = False; SC.render.use_placeholder = True; SC.render.filepath = P + '/out/fr/g_'; bpy.ops.render.render(animation=True)
    print('DONE', flush=True)
