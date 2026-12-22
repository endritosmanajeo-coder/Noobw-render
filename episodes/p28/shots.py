# DON'T BLINK WHEN THE LIGHTS FLICKER (Noob W). A snowy town at night; THE TALL MAN (GPT Pack 15) moves only when you blink.
import sys, json, math, random, time, os; sys.path.insert(0, '/home/claude/bl')
from studio import *; import studio
import gptkit as GK, facekit as FK, mocap as MC, lipsync2 as LS, bendy as BD
from mathutils import Vector
import soundfile as sf
from PIL import Image as PI, ImageDraw as PD, ImageFont as PFt, ImageOps
P = '/home/claude/p28'; AS = '/home/claude/assets/'; SM = AS + 'facekit/seamless/'; SRC = AS + 'facekit/src/'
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


# ---------------------------------------------------------------- scene: Lantern Lane, a snowy town at night (new world: winter)
t0 = time.time(); SC = reset_scene((540, 960), 4); _c = SC.cycles; _c.max_bounces = 4; _c.diffuse_bounces = 1; _c.glossy_bounces = 1; _c.transparent_max_bounces = 8; _c.use_adaptive_sampling = False; _c.denoising_prefilter = 'FAST'
SC.view_settings.view_transform = 'AgX'
try: SC.view_settings.look = 'AgX - Punchy'
except Exception: pass
WRLD, WBG = sky_world(0.35, 4, 200, ground='#c8d4e8'); MOON = sun(1.6, 32, 40, (0.62, 0.72, 1.0))          # cool moonlight, readable (snow bounces it)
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

from mathutils import Quaternion
import re
def _q(ax, deg): return Quaternion(ax, math.radians(deg))
SNOWG = noise_mat('#e8eef8', '#cfd9ea', 0.5, 0.9, 'snowg'); ROAD = noise_mat('#8a93a6', '#a7b0c2', 0.6, 0.85, 'road_snow')
part('ground', (600, 600, 0.2), (0, 0, -0.1), SNOWG, None, bev=0.0); part('road', (600, 9, 0.05), (0, 0, 0.02), ROAD, None, bev=0.0)
PLAST = [tex(SM + 'plaster.png', 0.12, f'pl{i}', tint=c) for i, c in enumerate(('#ffd2b0', '#cfe8ff', '#ffe5a8', '#e8d0ff', '#c8f0d8', '#ffc8c8'))]
ROOF = mat('#f4f7fc', 0.8); WIN = mat('#ffcf7a', 0.4, emit=3.0); WINB = mat('#2b2f45', 0.4); DOOR = mat('#6b4a2b', 0.6)
def house(x, side, k):
    y = side * 15.0; yf = y - side * 5.0; pm = PLAST[k % len(PLAST)]
    part('house', (12, 10, 11), (x, y, 5.5), pm, None, bev=0.15); part('roof_snow', (13.2, 11.4, 1.4), (x, y, 11.6), ROOF, None, bev=0.5)
    part('chim', (1.4, 1.4, 3), (x + 3, y, 13), pm, None, bev=0.1); part('chim_snow', (1.7, 1.7, 0.4), (x + 3, y, 14.6), ROOF, None, bev=0.15)
    for wx in (-3.2, 3.2):
        lit = (k + int(wx > 0)) % 3 != 0
        part('win', (2.4, 0.2, 2.6), (x + wx, yf - side * 0.02, 6.0), WIN if lit else WINB, None, bev=0.05); part('sill', (2.9, 0.6, 0.3), (x + wx, yf - side * 0.3, 4.6), ROOF, None, bev=0.1)
    part('door', (2.2, 0.2, 3.8), (x, yf - side * 0.02, 1.9), DOOR, None, bev=0.05)
for k in range(-5, 6):
    house(k * 14.0, 1, k + 5); house(k * 14.0 + 7, -1, k + 8)
# string lights (Christmas) across the street
BULBC = ['#ff4d4d', '#ffd35c', '#5cff8a', '#5cc8ff', '#ff70d6']
for k in range(-4, 5):
    x0 = k * 14.0 + 3.5
    for j in range(13):
        u = j / 12.0; obj('xbulb', sphere_mesh(0.16, 8), (x0, lerp(-9.6, 9.6, u), 9.5 - 2.2 * math.sin(u * math.pi)), (0, 0, 0), None, mat(BULBC[(j + k) % 5], 0.3, emit=6.0))
# street lamps that FLICKER (shared bulb material + one point light each)
LAMPM = mat('#ffe2a8', 0.3, emit=7.0); LAMPS = []
def lamp(x, y):
    part('lp', (0.32, 0.32, 9), (x, y, 4.5), mat('#1f2230', 0.5), None, bev=0.05); part('lp_arm', (0.25, 1.6, 0.25), (x, y - math.copysign(0.7, y), 9.0), mat('#1f2230', 0.5), None, bev=0.05)
    obj('lpb', sphere_mesh(0.55, 16), (x, y - math.copysign(1.4, y), 8.6), (0, 0, 0), None, LAMPM); part('lp_snow', (0.5, 1.8, 0.15), (x, y - math.copysign(0.7, y), 9.2), ROOF, None, bev=0.05)
    LAMPS.append(light('POINT', (x, y - math.copysign(1.4, y), 8.2), 900, (1.0, 0.78, 0.5), 0.6, name='lamp'))
for k in range(-6, 7): lamp(k * 12.0, -5.6); lamp(k * 12.0 + 6, 5.6)
def flicker(T, amt):
    """amt 0 = steady, 1 = violent. Returns True when the lamps are OFF this frame (dark frame)"""
    off = amt > 0 and ((int(T * 15) * 7919 + int(T * 7) * 31) % 100) < 42 * amt
    LAMPM.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0.15 if off else 7.0
    for l_ in LAMPS: l_.data.energy = 60 if off else 900
    return off
SKY, _ = img_plane('sky', bpy.data.images.load(SRC + 'sky_night.png'), 560, 190, (0, -300, 60), emit=1.0); SKY.visible_shadow = False
# falling snow: two stacked sheets of small flakes that follow the shot and wrap
import bmesh
def flakes(n, seed):
    me = bpy.data.meshes.new('flakes'); bm = bmesh.new(); r = random.Random(seed)
    for _ in range(n):
        x, y, z = r.uniform(-18, 18), r.uniform(-18, 18), r.uniform(0, 16); s = r.uniform(0.04, 0.09)
        vs = [bm.verts.new((x + dx * s, y, z + dz * s)) for dx, dz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; bm.faces.new(vs)
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('snow', me); bpy.context.collection.objects.link(o); o.data.materials.append(mat('#ffffff', 0.5, emit=1.2)); o.visible_shadow = False; return o
SNOW = [flakes(1600, 3), flakes(1600, 4)]
def snow(c, T):
    for i, o in enumerate(SNOW): o.location = (c.x, c.y, ((-(T * 1.1) + i * 16) % 32) - 16 + c.z - 6)
# the dog's leash in the snow (the dog is never shown)
LEASH = empty('leash', (24.0, -3.0, 0.05))
for j in range(14): part('leash_seg', (0.55, 0.12, 0.05), (j * 0.42 - 2.6, 0.5 * math.sin(j * 0.7), 0.04), mat('#c0262d', 0.5), LEASH, bev=0.02)
obj('collar', cyl_mesh(0.42, 0.14, 24, 0.03), (2.9, 0.4, 0.07), (0, 0, 0), LEASH, mat('#c0262d', 0.4))
obj('tag', cyl_mesh(0.12, 0.03, 16, 0.01), (3.25, 0.4, 0.15), (math.pi / 2, 0, 0), LEASH, mat('#ffd35c', 0.2, metal=0.8))
for j in range(7): part('paw', (0.28, 0.32, 0.02), (-4.2 - j * 0.8, 0.25 * (-1) ** j, 0.03), mat('#9fb0c8', 0.9), LEASH, bev=0.05)
# bedroom (for the ending) far away at RM; its window looks out on its own snowy yard where HE stands
RM = Vector((300.0, 0.0, 0.0))
part('rm_floor', (14, 12, 0.3), (RM.x, RM.y, 0.15), mat('#8a6a4a', 0.6), None, bev=0.0)
for sx in (-1, 1):
    part('rm_wall', (4.8, 0.4, 10), (RM.x + sx * 4.6, RM.y + 6, 5), tex(SM + 'plaster.png', 0.12, 'rmw', tint='#cfd8ff'), None, bev=0.0)
part('rm_wall_lo', (4.4, 0.4, 3.0), (RM.x, RM.y + 6, 1.5), mat('#cfd8ff', 0.9), None, bev=0.0); part('rm_wall_hi', (4.4, 0.4, 2.6), (RM.x, RM.y + 6, 8.7), mat('#cfd8ff', 0.9), None, bev=0.0)
part('rm_frame', (4.6, 0.5, 0.3), (RM.x, RM.y + 5.9, 3.05), mat('#f4f1ea', 0.5), None, bev=0.05); part('rm_frame2', (0.3, 0.5, 4.6), (RM.x, RM.y + 5.9, 5.2), mat('#f4f1ea', 0.5), None, bev=0.05)
for sx in (-1, 1): part('rm_side', (0.4, 12, 10), (RM.x + sx * 7, RM.y, 5), mat('#cfd8ff', 0.9), None, bev=0.0)
part('bed', (4.2, 6.5, 1.4), (RM.x - 3.6, RM.y + 0.5, 0.9), mat('#3d5a99', 0.8), None, bev=0.2); part('pillow', (2.6, 1.4, 0.6), (RM.x - 3.6, RM.y + 3.0, 1.9), mat('#f4f1ea', 0.8), None, bev=0.25)
NL = light('POINT', (RM.x - 1.5, RM.y + 2, 3), 160, (1.0, 0.75, 0.45), 0.5, name='nightlight'); obj('nlb', sphere_mesh(0.3, 12), (RM.x - 1.5, RM.y + 2, 3), (0, 0, 0), None, mat('#ffd38a', 0.3, emit=6.0))
part('yard', (80, 60, 0.2), (RM.x, RM.y + 38, -0.1), SNOWG, None, bev=0.0); light('POINT', (RM.x + 3, RM.y + 14, 9), 1500, (0.6, 0.72, 1.0), 2.0, name='yardmoon')
for k in range(3): part('fence', (0.3, 0.3, 2.2), (RM.x - 6 + k * 6, RM.y + 22, 1.1), mat('#5b4636', 0.7), None, bev=0.05)
# THE TALL MAN (GPT Pack 15): 3x Noob's height; barely moves his torso, fingers hang to the snow, head follows late
TM_ = empty('tall_man', (0, -900, 0)); _b = set(D.objects)
bpy.ops.import_scene.gltf(filepath=AS + 'gpt3d/monsters15/the_tall_man.glb'); _imp = set(D.objects) - _b
TMO = {re.sub(r'\.\d{3}$', '', o.name): o for o in _imp}
for o in _imp:
    if o.parent is None or o.parent not in _imp: o.parent = TM_; o.matrix_parent_inverse.identity(); o.location = (0, 0, 0)
for n_ in ('head', 'chest', 'belly'): add_ink(TMO[n_], 0.03)
TMR = {n_: o.rotation_quaternion.copy() for n_, o in TMO.items() if o.rotation_mode == 'QUATERNION'}
for n_, o in TMO.items():
    if o.rotation_mode != 'QUATERNION': o.rotation_mode = 'QUATERNION'; TMR[n_] = o.rotation_quaternion.copy()
TMS = 1.8
def _track(o, target, lim=40.0):
    bpy.context.view_layer.update(); lp = o.parent.matrix_world.inverted() @ Vector(target); dv = lp - o.location
    yw = max(-lim, min(lim, math.degrees(math.atan2(dv.x, -dv.y)))); pt = max(-lim, min(lim, math.degrees(math.atan2(-dv.z, math.hypot(dv.x, dv.y)))))
    o.rotation_quaternion = TMR[o.name if o.name in TMR else re.sub(r'\.\d{3}$', '', o.name)] @ _q((0, 0, 1), yw) @ _q((1, 0, 0), pt)
def tall_man(x, y, yaw, T, bend=0.0, reach=0.0, look=None, snowy=0.0):
    """bend 0..1 = folds down over someone; reach 0..1 = long fingers come forward; look = world point his head/eyes follow"""
    if x is None: TM_.location = (0, -900, 0); return
    TM_.location = (x, y, 0); TM_.rotation_euler = (0, 0, yaw); TM_.scale = (TMS,) * 3
    TMO['belly'].rotation_quaternion = TMR['belly'] @ _q((1, 0, 0), 38 * bend)
    TMO['chest'].rotation_quaternion = TMR['chest'] @ _q((1, 0, 0), 22 * bend)
    for sd, ph in (('L', 0.0), ('R', 1.3)):
        TMO['upperarm.' + sd].rotation_quaternion = TMR['upperarm.' + sd] @ _q((1, 0, 0), -55 * reach - 3 * math.sin(T * 0.7 + ph))
        TMO['forearm.' + sd].rotation_quaternion = TMR['forearm.' + sd] @ _q((1, 0, 0), -25 * reach)
    if look is not None:
        _track(TMO['neck'], look, 35.0)
        for sd in 'LR': _track(TMO['eyeball.' + sd], look, 30.0)
    else: TMO['neck'].rotation_quaternion = TMR['neck'] @ _q((0, 1, 0), 12)      # head cocked, wrong
    TMO['jaw'].rotation_quaternion = TMR['jaw'] @ _q((1, 0, 0), 8 + 6 * bend)
KEY = light('AREA', (0, 0, -50), 0, (0.75, 0.85, 1.0), 3.0, name='key')
for a_v in ('visible_camera', 'visible_glossy', 'visible_transmission'):
    try: setattr(KEY, a_v, False)
    except Exception: pass

# ---------------------------------------------------------------- cast (Version A jointed body)
CAST = dict(noobw=dict(shirt='#0d69ac', pants='#4b974b', logo='W', phones=True, face='smile'),
            sis=dict(skin='#ffd2b0', shirt='#ff70a6', pants='#7b5cd6', arms='shirt', face='smile'),
            mom=dict(skin='#ffd2b0', shirt='#2a9d8f', pants='#264653', arms='shirt', face='smile'))
C = {k: BD.bendify(Char(k, v)) for k, v in CAST.items()}; N, SIS, MO = (C[k] for k in CAST)
def hairdo(ch, name):
    _b = set(D.objects); bpy.ops.import_scene.gltf(filepath=AS + 'gpt3d/hair22b/' + name + '.glb'); _h = set(D.objects) - _b
    for o in _h:
        if o.parent is None or o.parent not in _h: o.parent = ch.neck; o.matrix_parent_inverse.identity(); o.location = (0, 0, 0); o.rotation_euler = (0, 0, 0); o.scale = (1, 1, 1)
hairdo(SIS, '04_twin_braids'); hairdo(MO, '06_rounded_bob')
SS = 0.62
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
    bpy.context.view_layer.update(); snow(cam.matrix_world.translation + (cam.matrix_world.to_quaternion() @ Vector((0, 0, -12))), CURT[0])
    _backdrop()
def _backdrop():
    bpy.context.view_layer.update(); cp = cam.matrix_world.translation; d = cam.matrix_world.to_quaternion() @ Vector((0, 0, -1)); d.z = 0
    if d.length < 1e-3: d = Vector((0, -1, 0))
    d.normalize(); SKY.location = cp + d * 290 + Vector((0, 0, 55)); SKY.rotation_euler = (0, 0, math.atan2(-d.x, d.y))
def face(ch, T, eyes='happy', rest='smile', brows='brow_neutral', extras=(), look=(0, 0), seed=0):
    kw = dict(eyes=eyes, mouth=rest, brows=brows, extras=tuple(extras), look=look, t=T)
    if blinking(T, seed): kw['blink'] = True
    FK.set_face(ch, **kw)

CURT = [0.0]
def park():
    park_all(); KEY.data.energy = 0; tall_man(None, 0, 0, 0); flicker(0, 0)
X0 = 0.0
def eyes_N(T, eyes='scared', mouth='o_small', blink=False, extras=(), tremble=0.0):
    FK.set_face(N, eyes=eyes, mouth=mouth, brows='brow_neutral', extras=tuple(extras), t=T, blink=blink, tremble=tremble)
def walk_pair(T, x, y=-1.6):
    stand(N, x, y, yaw_to(1, 0), NS, dict(aL=0.35, eL=0.2)); N.walk(T * 6, 0.45)
    stand(SIS, x - 1.1, y - 0.2, yaw_to(1, 0), SS, dict(aR=0.6, eR=0.2)); SIS.walk(T * 7, 0.5)
    FACING.append(('noob walks +x', N, Vector((x + 10, y, 0)))); FACING.append(('sister walks +x', SIS, Vector((x + 10, y, 0))))

def c00(t, d, T):   # HOOK: the Tall Man folded over Noob, fingers inches from his face, the lamp stuttering; Noob frozen, eyes wide, tears
    off = flicker(T, 0.6); stand(N, X0, -1.5, yaw_to(0.3, -1), NS, dict(up=0.3, aL=0.3, aR=0.3, eL=0.6, eR=0.6)); eyes_N(T, 'terrified', 'o_small', extras=('tear_stream',), tremble=0.6)
    tall_man(X0 + 0.6, 1.4, yaw_to(-0.2, -1), T, bend=1.0, reach=0.9, look=head(N)); k = eio(t / d); hp = head(N)
    FACING.append(('noob faces camera', N, hp + Vector((2, -9, 0))))
    shoot(hp + Vector((lerp(2.4, 1.8, k), -lerp(9.0, 7.6, k), -1.2)), hp + Vector((0.2, 1.6, 2.6)), 24, shake=0.004, t=T); key(hp + Vector((3, -6, 2)), hp, 700)
def s01(t, d, T):   # "In this town, when the streetlights flicker...": CRANE down Lantern Lane, snow falling, the lamps stutter in a wave. (clue: HE stands far down the street)
    flicker(T, 0.35 * seg(t, 0.4 * d, d)); tall_man(X0 + 66, 3.0, yaw_to(-1, 0), T); k = eio(t / d)
    shoot(Vector((lerp(-40, -26, k), lerp(-22, -14, k), lerp(30, 9, k))), Vector((lerp(-6, 6, k), 0, lerp(6, 5, k))), lerp(18, 26, k), roll=lerp(0.15, 0, k), t=T)
def s02(t, d, T):   # "...you don't blink. Because every time you blink, he gets closer.": the lights die in beats; each beat he is CLOSER
    k = seg(t, 0, d); step = min(3, int(k * 4)); ph = (k * 4) % 1.0; off = flicker(T, 0.0) or False
    dark = ph < 0.14 and step > 0
    LAMPM.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0.15 if dark else 7.0
    for l_ in LAMPS: l_.data.energy = 60 if dark else 900
    dist = [40, 26, 15, 7][step]; tall_man(X0 + dist, 1.0, yaw_to(-1, 0), T, bend=0.15 * step, look=Vector((X0 - 6, -1, 4)))
    shoot(Vector((X0 - 6, -1.5, 4.0)), Vector((X0 + 20, 1.0, 6.0)), 30, t=T)
def s03(t, d, T):   # "Our neighbour's dog blinked. They only found the leash.": MACRO slide over a red leash and collar in the snow; paw prints just... stop
    flicker(T, 0.15); lp = LEASH.location; k = eio(t / d)
    shoot(lp + Vector((lerp(-4.5, 1.5, k), -3.2, 1.6)), lp + Vector((lerp(-3.5, 2.6, k), 0.3, 0.0)), 35, t=T); key(lp + Vector((0, -3, 5)), lp, 400, (1.0, 0.85, 0.7))
def s04(t, d, T):   # "Me? I blink all the time. I can't help it.": CLOSE-UP, Noob blinks and blinks, sheepish grin, snowflakes on him
    flicker(T, 0); stand(N, X0 - 20, -1.5, yaw_to(0.2, -1), NS, dict(up=0.1, aR=0.4, eR=1.6)); bl = (T * 5.5) % 1.0 < 0.35; eyes_N(T, 'happy' if not bl else 'neutral', 'grin', blink=bl)
    hp = head(N); k = eio(t / d); FACING.append(('noob to camera', N, hp + Vector((1, -5, 0))))
    shoot(hp + Vector((lerp(0.9, 0.6, k), -lerp(4.6, 3.8, k), 0.1)), hp + Vector((0, 0, -0.2)), 42, t=T); key(hp + Vector((2, -4, 2)), hp, 300, (1.0, 0.85, 0.7))
def s05(t, d, T):   # "Mom said: if the lights flicker, hold your sister's hand and don't blink.": warm doorway, Mom kneels and puts the sister's hand in Noob's
    flicker(T, 0); x = 0 * 14.0; yd = 8.6
    stand(MO, x, yd, yaw_to(0, -1), 1.0, dict(aL=1.0, eL=0.6, aR=1.0, eR=0.6, up=0.05)); face(MO, T, 'worried', 'flat', seed=6)
    stand(N, x + 1.3, yd - 2.4, yaw_to(-0.2, 1), NS, dict(aL=0.8, eL=0.3)); face(N, T, 'neutral', 'flat', seed=1)
    stand(SIS, x - 0.6, yd - 2.1, yaw_to(0.4, 1), SS, dict(aR=0.9, eR=0.2)); face(SIS, T, 'lash_neutral', 'smile', seed=3)
    FACING.append(('mom to kids', MO, Vector((x, yd - 3, 0)))); k = eio(t / d)
    shoot(Vector((x + lerp(4.0, 3.2, k), yd - 8.0, 4.2)), Vector((x, yd - 1.0, 3.2)), 28, t=T); key(Vector((x + 2, yd - 5, 6)), Vector((x, yd, 3)), 500, (1.0, 0.8, 0.6))
def s06(t, d, T):   # "Then one night, walking home, the lights started flickering.": TRACK beside them, hand in hand; the lamps start to stutter
    flicker(T, 0.5 * seg(t, 0.3 * d, d)); x = lerp(X0 - 14, X0 - 8, t / d); walk_pair(T, x); face(N, T, 'neutral', 'smile', seed=1); face(SIS, T, 'lash_neutral', 'smile', seed=3)
    hp = head(N); shoot(hp + Vector((3.0, -9.0, 0.6)), hp + Vector((-0.6, 0, -0.8)), 26, t=T)
def s07(t, d, T):   # "My sister blinked.": EXTREME CLOSE-UP on her face; the light dies; her eyes close
    off = flicker(T, 0.9); stand(SIS, X0, -1.8, yaw_to(0, -1), SS, dict()); bl = t > 0.45 * d
    FK.set_face(SIS, eyes='lash_scared', mouth='o_small', brows='brow_neutral', blink=bl, t=T); sp = head(SIS); FACING.append(('sister to camera', SIS, sp + Vector((0, -5, 0))))
    shoot(sp + Vector((0.25, -2.6, 0.05)), sp, 50, t=T); key(sp + Vector((1, -3, 1)), sp, 120)
def s08(t, d, T):   # "And he was right behind her.": CRASH ZOOM out/up - he is folded right over her, fingers above her head
    flicker(T, 0.25); stand(SIS, X0, -1.8, yaw_to(0, -1), SS, dict(up=0.2)); FK.set_face(SIS, eyes='lash_scared', mouth='o_small', brows='brow_neutral', t=T)
    tall_man(X0 + 0.3, 0.6, yaw_to(0, -1), T, bend=0.9, reach=0.7, look=head(SIS)); o = eout(seg(t, 0, 0.3)); sp = head(SIS)
    shoot(sp + Vector((0.6, -lerp(2.8, 9.5, o), lerp(0.0, -1.4, o))), sp + Vector((0, 1.2, lerp(0.0, 3.4, o))), lerp(50, 22, o), shake=0.006 * (1 - seg(t, 0.3, 0.9)), t=T); key(sp + Vector((2, -4, 3)), sp, 500)
def s09(t, d, T):   # "So I covered her eyes with my hands.": Noob steps in front of her and covers her eyes; he stares the monster down
    flicker(T, 0.2); k = eout(seg(t, 0, 0.5 * d))
    stand(SIS, X0, -1.8, yaw_to(0, -1), SS, dict(up=0.2)); FK.set_face(SIS, eyes='lash_scared', mouth='o_small', brows='brow_neutral', blink=True, t=T)
    stand(N, X0 + 0.1, lerp(-4.0, -2.9, k), yaw_to(0, 1), NS, dict(aL=lerp(0.2, 1.25, k), aR=lerp(0.2, 1.25, k), eL=lerp(0.1, 0.55, k), eR=lerp(0.1, 0.55, k), up=0.1))
    face(N, T, 'determined', 'flat', seed=1); tall_man(X0 + 0.3, 0.6, yaw_to(0, -1), T, bend=0.9, reach=0.7, look=head(N))
    FACING.append(('noob to sister', N, Vector((X0, -1.8, 0)))); sp = head(SIS)
    shoot(sp + Vector((lerp(3.6, 3.0, t / d), -3.2, 0.4)), sp + Vector((-0.3, -0.4, 0.2)), 30, t=T); key(sp + Vector((3, -4, 2)), sp, 400)
def s10(t, d, T):   # "And I kept mine open, until my tears froze.": CLOSE on Noob's face (from the monster's side): wide eyes, tears running, freezing
    flicker(T, 0.3); stand(N, X0 + 0.1, -2.9, yaw_to(0, 1), NS, dict(aL=1.25, aR=1.25, eL=0.55, eR=0.55, up=0.1)); eyes_N(T, 'terrified', 'flat', extras=('tear_stream',), tremble=0.4)
    tall_man(X0 + 0.3, 0.6, yaw_to(0, -1), T, bend=0.9, reach=0.7, look=head(N)); hp = head(N); k = eio(t / d)
    FACING.append(('noob to camera side', N, hp + Vector((0, 4, 0))))
    shoot(hp + Vector((lerp(1.0, 0.6, k), lerp(4.2, 3.4, k), 0.3)), hp, 45, t=T); key(hp + Vector((1, 3, 2)), hp, 220)
def s11(t, d, T):   # "But I couldn't hold them anymore.": his face trembles harder, eyes start to shut; the monster's long fingers inch closer
    flicker(T, 0.45); stand(N, X0 + 0.1, -2.9, yaw_to(0, 1), NS, dict(aL=1.25, aR=1.25, eL=0.55, eR=0.55, up=0.15)); eyes_N(T, 'worried', 'wavy', extras=('tear_stream',), tremble=1.0, blink=(t > 0.8 * d))
    tall_man(X0 + 0.3, 0.6, yaw_to(0, -1), T, bend=0.95, reach=0.8 + 0.2 * t / d, look=head(N)); hp = head(N); k = eio(t / d)
    shoot(hp + Vector((lerp(-0.9, -0.6, k), lerp(3.4, 2.8, k), 0.5)), hp + Vector((0, 0, -0.1)), 50, shake=0.004, t=T); key(hp + Vector((-1, 3, 2)), hp, 220)
def s12(t, d, T):   # "So I closed them. And I never opened them again.": eyes SHUT. Wide low shot: the Tall Man FROZEN mid-reach, an inch away
    flicker(T, 0.0); stand(N, X0 + 0.1, -2.9, yaw_to(0, 1), NS, dict(aL=1.25, aR=1.25, eL=0.55, eR=0.55, up=0.05)); eyes_N(T, 'neutral', 'flat', blink=True)
    stand(SIS, X0, -1.8, yaw_to(0, -1), SS, dict(up=0.2)); FK.set_face(SIS, eyes='lash_scared', mouth='o_small', brows='brow_neutral', blink=True, t=T)
    tall_man(X0 + 0.3, 0.6, yaw_to(0, -1), 7.0, bend=0.95, reach=1.0, look=head(N)); hp = head(N); k = eio(t / d)
    shoot(Vector((X0 + lerp(7.5, 6.0, k), -9.5, 1.2)), Vector((X0 + 0.2, -0.5, 6.0)), 20, t=T); key(Vector((X0 + 4, -6, 5)), hp, 500)
def s13(t, d, T):   # "Because you can't blink if your eyes never open.": WIDE - she leads him home, his eyes shut; behind them HE stands frozen, snow settling on him
    flicker(T, 0.0); x = lerp(X0 - 3, X0 - 9, t / d); stand(N, x, -2.0, yaw_to(-1, 0), NS, dict(aR=0.5, eR=0.2)); N.walk(T * 5, 0.35); eyes_N(T, 'neutral', 'flat', blink=True)
    stand(SIS, x - 1.1, -2.1, yaw_to(-1, 0), SS, dict(aL=0.7, eL=0.2)); SIS.walk(T * 6, 0.45); face(SIS, T, 'lash_neutral', 'flat', seed=3)
    tall_man(X0 + 0.3, 0.6, yaw_to(0, -1), 7.0, bend=0.95, reach=1.0, look=head(N))
    FACING.append(('noob walks -x', N, Vector((x - 10, -2, 0)))); k = eio(t / d)
    shoot(Vector((X0 + lerp(10, 7, k), -15, 4.5)), Vector((lerp(X0 - 2, X0 - 6, k), 0, 4.0)), 24, t=T)
def s14(t, d, T):   # "I haven't opened them since. My sister says he's still outside my window.": the bedroom - Noob sits on the bed, eyes shut; she stands at the window
    flicker(T, 0.0); stand(N, RM.x - 3.6, RM.y + 0.2, yaw_to(1, -0.3), NS, dict(up=0.05), z=1.6); eyes_N(T, 'neutral', 'flat', blink=True)
    stand(SIS, RM.x + 0.6, RM.y + 4.6, yaw_to(0, 1), SS, dict(aL=1.6, eL=0.4)); face(SIS, T, 'lash_scared', 'flat', seed=3)
    tall_man(RM.x + 0.8, RM.y + 13.0, yaw_to(0, -1), T, bend=0.35, look=head(SIS)); k = eio(t / d)
    shoot(Vector((RM.x + lerp(4.5, 3.6, k), RM.y - 5.2, 4.2)), Vector((RM.x - 0.4, RM.y + 4.0, 3.4)), 24, t=T); key(Vector((RM.x + 2, RM.y - 2, 6)), Vector((RM.x - 2, RM.y + 2, 2)), 260, (1.0, 0.8, 0.6))
def s14b(t, d, T):  # "...still outside my window.": THROUGH THE WINDOW - the Tall Man in the yard, white with snow, head tilted, staring in
    flicker(T, 0.0); tall_man(RM.x + 0.8, RM.y + 13.0, yaw_to(0, -1), T, bend=0.35, look=Vector((RM.x, RM.y + 5, 4))); k = eio(t / d)
    shoot(Vector((RM.x + 0.2, RM.y + lerp(2.6, 3.6, k), 4.6)), Vector((RM.x + 0.6, RM.y + 13, 8.0)), lerp(28, 36, k), t=T)
def s15(t, d, T):   # "Waiting for me to blink.": SLOW PUSH on Noob's shut eyes... and one eyelid TWITCHES open
    flicker(T, 0.0); stand(N, RM.x - 3.6, RM.y + 0.2, yaw_to(1, -0.3), NS, dict(up=0.05), z=1.6); hp = head(N); tw = t > 0.82 * d
    eyes_N(T, 'scared' if tw else 'neutral', 'flat', blink=not tw)
    k = eio(t / d); f_ = fwd(N.root.rotation_euler.z); shoot(hp + f_ * lerp(4.0, 2.6, k) + Vector((0.2, 0, 0.1)), hp, 45, t=T); key(hp + f_ * 3 + Vector((1, 0, 2)), hp, 220, (1.0, 0.8, 0.6))
def s16(t, d, T): c00(t + 0.1, d + 0.3, T)               # loop back to the hook

SH_ = [(0.0, c00), (L(1) + 1.2, s01), (WT(('blink', 'blink.'), L(1) + 1.6, LE(1) - 0.5) - 0.05, s02), (L(3) - 0.1, s03), (L(4) - 0.1, s04), (L(5) - 0.1, s05), (L(6) - 0.1, s06),
       (L(7) - 0.05, s07), (L(8) - 0.05, s08), (L(9) - 0.1, s09), (L(10) - 0.1, s10), (L(11) - 0.1, s11), (L(12) - 0.1, s12), (L(13) - 0.1, s13), (L(14) - 0.1, s14),
       (WT(('says',), L(14) + 1.0, LE(14) - 1.6) - 0.05, s14b), (L(15) - 0.1, s15), (END - 1.0, s16)]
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
