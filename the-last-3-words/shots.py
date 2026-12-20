# THE LAST 3 WORDS — "In this town, you're born with a number. It's how many words you get to say." (Noob W, 2026-12-20)
# New world: a snowy city street at night (brick blocks, fire escapes, bakery, lamps, cars), a fire across the street, the morning after.
# 24 shots, a new picture every ~1.5 s, a move in every shot, camera in every space (drone, gutter, fire escape, inside Noob's room,
# through the window, the counter macro, over the shoulder, the queue tracking shot, the final crane).
import sys, json, math, random, time, os; sys.path.insert(0, '/home/claude/bl')
from studio import *; import studio
import citynight as CN
from lipsync import letters_to_shapes
import wardrobe as WD_
from wardrobe import pattern_mat as PM_
import soundfile as sf
P = '/home/claude/p21'
TM = json.load(open(P + '/build/timing.json')); LN = TM['lines']; END = TM['end']; WDS = TM['words']
def L(i): return LN[f'{i:02d}'][0]
def LE(i): return LN[f'{i:02d}'][1]
def WT(word, after=0.0, default=None):
    ws = (word,) if isinstance(word, str) else tuple(word)
    for w, t0, t1, who in WDS:
        if t0 >= after - 0.01 and w.lower().strip('.,!?:') in ws: return t0
    return after if default is None else default
def WE(word, after=0.0, default=None):
    ws = (word,) if isinstance(word, str) else tuple(word)
    for w, t0, t1, who in WDS:
        if t0 >= after - 0.01 and w.lower().strip('.,!?:') in ws: return t1
    return after if default is None else default
a_, sr_ = sf.read(P + '/build/voice.wav'); hop = sr_ / FPS; nF = int(len(a_) / hop) + 2
rms = np.array([np.sqrt(np.mean(a_[int(i * hop):int((i + 1) * hop)] ** 2)) if int(i * hop) < len(a_) else 0 for i in range(nF)])
EN = np.clip(rms / (np.percentile(rms[rms > 0], 90) + 1e-9), 0, 1.5); MOUTH = {}
for w, t0, t1, who in WDS:
    sq = letters_to_shapes(w); f0 = int(t0 * FPS); f1 = max(f0 + 1, int(t1 * FPS)); tr = MOUTH.setdefault(who, {})
    for f in range(f0, f1):
        sh = sq[min(len(sq) - 1, int((f - f0) / max(1, f1 - f0) * len(sq)))]
        if sh in 'DCE' and EN[min(f, nF - 1)] < 0.25: sh = 'B'
        tr[f] = sh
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
def act(ch, kind, T, who=None, look=(0, 0), blink=True, seed=0): ch.face(kind, mouth(who, T) if who else None, blinking(T, seed) if blink else False, look)

t0 = time.time(); SC = reset_scene((540, 960), 4); _c = SC.cycles; _c.max_bounces = 3; _c.diffuse_bounces = 1; _c.glossy_bounces = 1; _c.transparent_max_bounces = 6; _c.use_light_tree = True; _c.use_adaptive_sampling = False; _c.denoising_prefilter = 'FAST'
SC.view_settings.view_transform = 'AgX'
try: SC.view_settings.look = 'AgX - Punchy'
except Exception: pass
WRLD, WBG = sky_world(0.1, 9, 200); RAMP = [n for n in WRLD.node_tree.nodes if n.type == 'VALTORGB'][0].color_ramp.elements
W = CN.build_city(random.Random(3))
KS = 0.5
CAST = dict(noobw=dict(shirt='#0d69ac', pants='#4b974b', logo='W', phones=True, face='smile'),
            kd=dict(skin='#ffcc99', shirt='#e67e22', pants='#34495e', arms='shirt', hair='glb:spiky', hairc='#2b1a10', face='smug'),
            mom=dict(skin='#f1c27d', shirt='#9b59b6', pants='#9b59b6', arms='shirt', hair='glb:long', hairc='#5a3825', face='lily'),
            girl=dict(skin='#ffdbac', shirt='#f78fb3', pants='#f78fb3', arms='shirt', hair='glb:pig', hairc='#e0a96d', face='kid2'),
            old=dict(skin='#e0ac69', shirt='#7f8c8d', pants='#2c3e50', arms='shirt', hair='glb:gpa', hairc='#d9d9d9', face='grandpa'),
            man=dict(skin='#8d5524', shirt='#27ae60', pants='#2c3e50', arms='shirt', hair='glb:slick', hairc='#111111', face='mayor'))
C = {k: Char(k, v) for k, v in CAST.items()}; N, KD, MOM, GIRL, OLD, MAN = (C[k] for k in ('noobw', 'kd', 'mom', 'girl', 'old', 'man'))
WD_.dress(KD, top=PM_('stripes', '#e67e22', '#f4f1ea', 2.2), cap='#c0392b')
WD_.dress(MOM, robe=('#9b59b6', 'knit'), slippers=('plain', '#f4f1ea'), curlers='#f78fb3')
WD_.dress(GIRL, top=PM_('stars', '#f78fb3', '#fff3b0', 2.5), bottom=PM_('stars', '#f78fb3', '#fff3b0', 2.5), arms=PM_('stars', '#f78fb3', '#fff3b0', 2.5), slippers=('plain', '#ffffff'))
WD_.dress(OLD, cardigan='#7f8c8d', slippers=('checks', '#5d4037'))
WD_.dress(MAN, robe=('#27ae60', 'knit'), bottom=PM_('checks', '#2c3e50', '#34495e', 2.0))
NEIGH = [MOM, GIRL, OLD, MAN, KD]
LUCK = D.fonts.load('/root/.fonts/LuckiestGuy-Regular.ttf')
CM = mat('#8ff6ff', 0.3, emit=7.0); CM_RED = mat('#ff2a10', 0.3, emit=4.0); CM_DEAD = mat('#6c7a89', 0.5, emit=0.6); CM_GOLD = mat('#ffd35c', 0.3, emit=9.0)
CTR = {}
for ch in C.values():
    o = text('ctr_' + ch.name, '0', (0, -900, 0), 0.9, CM, None, extrude=0.04); o.data.font = LUCK; o.data.align_x = 'CENTER'; o.data.align_y = 'CENTER'; CTR[ch.name] = o
BIG = text('ctr_big', '3', (0, -900, 0), 1.0, CM, None, extrude=0.08); BIG.data.font = LUCK; BIG.data.align_x = 'CENTER'; BIG.data.align_y = 'CENTER'
RING = obj('ring', torus_mesh(1.0, 0.04), (0, -900, 0), (0, 0, 0), None, mat('#8ff6ff', 0.3, emit=12.0))
FIREWIN = mat('#ff4a00', 0.4, emit=3.0); SNOWM = mat('#ffffff', 0.6, emit=1.2)
rs_ = random.Random(11); FLAKES = [(obj('flake', sphere_mesh(0.035, 6), (0, -900, 0), (0, 0, 0), None, SNOWM), (rs_.uniform(0, 26), rs_.uniform(0, 26), rs_.uniform(0, 26), rs_.uniform(0.7, 1.4), rs_.uniform(0, 6.3))) for _ in range(260)]
KEY = light('AREA', (0, 0, -50), 0, (1.0, 0.85, 0.7), 2.0, name='key'); RIMF = light('AREA', (0, 0, -50), 0, (1.0, 0.5, 0.15), 3.0, name='rimfire')
for l_ in (KEY, RIMF):
    for a_v in ('visible_camera', 'visible_glossy', 'visible_transmission'):
        try: setattr(l_, a_v, False)
        except Exception: pass
CURT = [0.0]; LEGSBACK = [False]
_pose0 = Char.pose
def _alive(self, **kw):
    T = CURT[0]
    if self is N and LEGSBACK[0]: kw['lL'] = kw.get('lL', 0.0) - 0.9; kw['lR'] = kw.get('lR', 0.0) - 0.9
    sd = (sum(map(ord, self.name)) % 17) * 0.37
    for k_, amp, f_, o_ in (('up', 0.035, 0.5, 0), ('tilt', 0.04, 0.4, 1), ('yaw', 0.05, 0.35, 2), ('side', 0.015, 0.3, 3), ('aL', 0.03, 0.45, 4), ('aR', 0.03, 0.45, 5)):
        kw[k_] = kw.get(k_, 0.0) + amp * wob(T, f_, sd + o_)
    kw['bob'] = kw.get('bob', 0.0) + 0.025 * math.sin(T * 2 * math.pi * 0.28 + sd)
    _pose0(self, **kw)
Char.pose = _alive
cam = make_cam()
_sm = W['sparks'][0].material_slots[0].material.node_tree.nodes['Principled BSDF']; _sm.inputs['Emission Color'].default_value = (*lin('#ff7a10'), 1); _sm.inputs['Emission Strength'].default_value = 4.0; _sm.inputs['Base Color'].default_value = (*lin('#ff7a10'), 1)
def make_fog():
    g = D.node_groups.new('FOG', 'ShaderNodeTree')
    g.interface.new_socket('Shader', in_out='INPUT', socket_type='NodeSocketShader'); g.interface.new_socket('Shader', in_out='OUTPUT', socket_type='NodeSocketShader')
    N_ = g.nodes; gi = N_.new('NodeGroupInput'); go = N_.new('NodeGroupOutput'); cd = N_.new('ShaderNodeCameraData'); mr = N_.new('ShaderNodeMapRange'); mr.clamp = True
    pw = N_.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 0.85; mu = N_.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'
    em = N_.new('ShaderNodeEmission'); ms = N_.new('ShaderNodeMixShader'); Lk = g.links.new
    Lk(cd.outputs['View Distance'], mr.inputs['Value']); Lk(mr.outputs['Result'], pw.inputs[0]); Lk(pw.outputs[0], mu.inputs[0]); Lk(mu.outputs[0], ms.inputs['Fac'])
    Lk(gi.outputs[0], ms.inputs[1]); Lk(em.outputs[0], ms.inputs[2]); Lk(ms.outputs[0], go.inputs[0]); return mr, mu, em
FMR, FMU, FEM = make_fog()
for m_ in list(D.materials):
    if not m_.use_nodes or m_.name.startswith('im_') or m_.name.startswith('ink'): continue
    nt_ = m_.node_tree; out_ = next((n for n in nt_.nodes if n.type == 'OUTPUT_MATERIAL'), None)
    if out_ is None or not out_.inputs['Surface'].is_linked: continue
    b_ = nt_.nodes.get('Principled BSDF')
    if b_ is not None and (b_.inputs['Alpha'].default_value < 0.99 or b_.inputs['Alpha'].is_linked): continue
    if b_ is not None and not b_.inputs['Emission Strength'].is_linked and b_.inputs['Emission Strength'].default_value > 1.5: continue
    src_ = out_.inputs['Surface'].links[0].from_socket; gn_ = nt_.nodes.new('ShaderNodeGroup'); gn_.node_tree = D.node_groups['FOG']
    nt_.links.new(src_, gn_.inputs[0]); nt_.links.new(gn_.outputs[0], out_.inputs['Surface'])
for m_ in D.materials: m_.cycles.emission_sampling = 'NONE'
print('built', round(time.time() - t0, 1), 'objects', len(D.objects), flush=True)

# ---------------------------------------------------------------- moods
NW = W['nwin_pos']; DY = 6.0              # Noob's window / his front door (y)                      # Noob's window (world)
FD = Vector((16.9, 6.0, 0.3))           # door of the burning block
FWIN = [o.matrix_world.translation.copy() for o in W['fire_wins']]
def night(exposure=0.6, haze=0.25):
    SC.view_settings.exposure = exposure; T = CURT[0]
    RAMP[0].color = (0.03, 0.04, 0.09, 1); RAMP[1].color = (0.004, 0.006, 0.02, 1); WBG.inputs['Strength'].default_value = 0.06
    W['moonL'].data.energy = 0.9; W['moonL'].data.color = (0.55, 0.68, 1.0); W['moonL'].rotation_euler = (math.radians(55), 0, math.radians(150))
    for l in W['lamps']: l.data.energy = 320
    W['signL'].data.energy = 140 * (0.85 + 0.15 * (int(T * 7) % 5 != 0)); W['groomL'].data.energy = 60
    CN.LIT.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 3.2
    FMR.inputs['From Min'].default_value = 15; FMR.inputs['From Max'].default_value = 120; FMU.inputs[1].default_value = haze; FEM.inputs['Color'].default_value = (0.03, 0.035, 0.06, 1)
def morning(exposure=0.35):
    SC.view_settings.exposure = exposure
    RAMP[0].color = (*lin('#ffd9b8'), 1); RAMP[1].color = (*lin('#7fb2ef'), 1); WBG.inputs['Strength'].default_value = 0.9
    W['moonL'].data.energy = 4.0; W['moonL'].data.color = (1.0, 0.86, 0.68); W['moonL'].rotation_euler = (math.radians(70), 0, math.radians(235))
    for l in W['lamps']: l.data.energy = 0
    W['signL'].data.energy = 0; W['groomL'].data.energy = 0; CN.LIT.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0.4
    FMR.inputs['From Min'].default_value = 25; FMR.inputs['From Max'].default_value = 160; FMU.inputs[1].default_value = 0.3; FEM.inputs['Color'].default_value = (0.85, 0.82, 0.8, 1)
def fire(level, T, smoke=None):
    for k, f in enumerate(W['flames']):
        s_ = level * (0.8 + 0.35 * math.sin(T * (13 + k % 5 * 3) + k) * math.sin(T * 7.1 + k * 0.7))
        f.scale = (max(0.001, level), max(0.001, level), max(0.001, s_)); f.rotation_euler = (0.08 * math.sin(T * 9 + k), 0.08 * math.sin(T * 8 + k * 2), 0)
    for k, l in enumerate(W['fireL']): l.data.energy = 900 * level * (0.8 + 0.2 * math.sin(T * 17 + k) * math.sin(T * 5.3 + k))
    for o in W['fire_wins']: o.material_slots[0].material = FIREWIN if level > 0.05 else CN.DARK
    W['smoke_a'].default_value = 0.85 * (level if smoke is None else smoke); W['smoke_map'].inputs['Location'].default_value = (0, -T * 0.12, 0)
    for k, sm in enumerate(W['smoke']): sm.scale = (1 + 0.1 * math.sin(T + k), 1 + 0.15 * math.sin(T * 0.7 + k), 1)
    rs = random.Random(5)
    for k, sp in enumerate(W['sparks']):
        if level < 0.1: sp.location = (0, -900, 0); continue
        b = FWIN[k % len(FWIN)]; ph = (T * rs.uniform(0.4, 0.9) + rs.random()) % 1.0
        sp.location = (b.x - 0.6 - ph * rs.uniform(1, 3), b.y + rs.uniform(-1.2, 1.2) + 0.6 * math.sin(T * 3 + k), b.z + ph * rs.uniform(4, 9))
def snow(T, amt=1.0):
    bpy.context.view_layer.update(); cp = cam.matrix_world.translation
    for k, (o, (u, v, w, sp, ph)) in enumerate(FLAKES):
        if k > amt * len(FLAKES): o.location = (0, -900, 0); continue
        x = cp.x + ((u - cp.x + 0.4 * math.sin(T * 0.8 + ph)) % 26) - 13; y = cp.y + ((v - cp.y) % 26) - 13; z = cp.z + ((w - T * sp - cp.z) % 26) - 13
        o.location = (x, y, max(0.05, z))
def key(pos, look, e=500, col=(1.0, 0.85, 0.7)):
    KEY.location = pos; KEY.data.energy = e; KEY.data.color = col; d_ = Vector(look) - Vector(pos); KEY.rotation_euler = d_.to_track_quat('-Z', 'Y').to_euler()
def firerim(look, e=700):
    p = Vector(look) + Vector((6, 0, 1.5)); RIMF.location = p; RIMF.data.energy = e; RIMF.rotation_euler = (Vector(look) - p).to_track_quat('-Z', 'Y').to_euler()
def yaw_to(dx, dy): return math.atan2(dx, -dy)
def head(ch): bpy.context.view_layer.update(); return ch.head.matrix_world.translation.copy()
def shoot(pos, look, lens, **kw): cam_set(cam, pos, look, lens, **kw)
def snap(t, at, dur=0.12): return eout(seg(t, at, at + dur))
def face_cam(o):
    bpy.context.view_layer.update(); d = cam.matrix_world.translation - o.location; o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
def counter(ch, val, m=None, size=0.9, up=1.15, pop=0.0):
    o = CTR[ch.name]; o.data.body = str(val); o.data.materials.clear(); o.data.materials.append(m or (CM_DEAD if val == 0 else CM))
    hp = head(ch); o.location = hp + Vector((0, 0, up * KS * 2)); s_ = size * KS * (1 + 0.6 * pop); o.scale = (s_, s_, s_); face_cam(o)
def big(val, pos, size, m=None, pop=0.0):
    BIG.data.body = str(val); BIG.data.materials.clear(); BIG.data.materials.append(m or CM); BIG.location = pos; s_ = size * (1 + 0.5 * pop); BIG.scale = (s_, s_, s_); face_cam(BIG)
def ring(pos, k):
    if k <= 0 or k >= 1: RING.location = (0, -900, 0); return
    RING.location = pos; s_ = 0.3 + 6 * k; RING.scale = (s_, s_, s_); face_cam(RING)
def park():
    LEGSBACK[0] = False; park_all(); KEY.data.energy = 0; RIMF.data.energy = 0; BIG.location = (0, -900, 0); RING.location = (0, -900, 0)
    for o in CTR.values(): o.location = (0, -900, 0)
    fire(0.0, 0.0)
    for sp in W['sparks']: sp.scale = (1, 1, 1)
def noob_window(lean=0.0, yaw=0.0):
    LEGSBACK[0] = lean > 0.3
    N.place(NW.x - 0.9 + 0.5 * lean, NW.y, NW.z - 2.4, yaw_to(1, 0) + yaw, KS)
def walker(ch, x, y, yaw, T, speed=1.0, ph=0.0, z=0.3):
    ch.place(x, y, z, yaw, KS); ch.walk(T * 7 * speed + ph, 0.5)

# ---------------------------------------------------------------- shots
def c00(t, d, T):   # HOOK: Noob leans out of his window into the fire-glow, a big glowing "3" above him; CRASH ZOOM + counter slam 3->2
    night(0.42, 0.2); fire(1.0, T); snow(T); noob_window(0.6)
    N.pose(lean=-0.35, aL=1.2, aR=1.2, sL=0.3, sR=0.3, up=0.25); act(N, 'shocked', T, None, blink=False, look=(14, -10))
    rs = random.Random(9)
    for k, sp in enumerate(W['sparks']):                          # embers blowing past him, between us and the window
        ph = (T * rs.uniform(0.5, 1.0) + rs.random()) % 1.0
        sp.location = (NW.x + rs.uniform(0.3, 1.6), NW.y + rs.uniform(-2.8, 2.8) + 0.8 * math.sin(T * 2 + k), NW.z - 2.5 + ph * 5.5); sp.scale = (0.9, 0.9, 0.9)
    hp = head(N); o = snap(t, 0.35, 0.15); v = 3 if t < 0.35 else 2
    counter(N, v, CM_RED if t >= 0.35 else CM, 1.6, 1.05, pop=snap(t, 0.35, 0.1) * (1 - seg(t, 0.5, 0.9)))
    k = eout(seg(t, 0.0, 0.5)); C_ = hp + Vector((lerp(9.0, 4.2, k), lerp(-2.2, -1.2, k), lerp(-2.4, -0.9, k)))
    shoot(C_, hp + Vector((0, 0, 0.55)), lerp(26, 34, k) + 6 * o, shake=0.004 + 0.012 * o * (1 - seg(t, 0.5, 1.0)), t=T)
    key(hp + Vector((3, -2, 1.0)), hp, 420 * (0.8 + 0.2 * math.sin(T * 15) * math.sin(T * 6.1)), (1.0, 0.42, 0.12)); firerim(hp, 600)
    ring(hp + Vector((0, 0, 1.2)), seg(t, 0.35, 0.8))
def s01(t, d, T):   # "you're born with a number": DRONE down the snowy street, every person has a glowing number over their head
    night(0.7); fire(0.0, T); snow(T)
    for i, (ch, x, y, yaw, sp, val) in enumerate(((MOM, 10.5, 14, math.pi, 0.8, 4812), (GIRL, 11.6, 12.5, math.pi, 1.0, 9120), (OLD, -11, 18, 0, 0.6, 37), (MAN, -10, 9, math.pi, 0.9, 2306), (KD, 9.0, 4, 0, 1.1, 15570))):
        walker(ch, x, y + (T * 1.2 * sp if yaw == 0 else -T * 1.2 * sp), yaw, T, sp, i); counter(ch, val, size=2.0, up=1.3)
    k = eio(t / d); shoot(Vector((lerp(3.0, 5.0, k), lerp(-4, 2, k), lerp(8.5, 4.5, k))), Vector((10, lerp(12, 10, k), 1.8)), lerp(22, 26, k), roll=lerp(-0.12, 0.03, k), shake=0.0015, t=T)
def s02(t, d, T):   # "It's how many words you get to say": man at the bakery talks, his number TICKS DOWN as he speaks; macro push
    night(0.7); snow(T); MAN.place(-14.2, 29.5, 0.3, yaw_to(1, 0.3), KS); MAN.pose(aR=0.9 + 0.2 * math.sin(T * 6), up=0.1)
    nw = int((t / d) * 7); act(MAN, 'mayor', T, None, seed=4); MAN.face('mayor', 'ABCD'[int(T * 9) % 4]); counter(MAN, 2306 - nw, size=1.0, pop=0.4 * ((t * 7 / d) % 1 < 0.25))
    hp = head(MAN); k = eio(t / d); shoot(hp + Vector((lerp(4.2, 3.0, k), lerp(-2.6, -1.8, k), lerp(-0.6, -0.4, k))), hp + Vector((0, 0.3, 0.45)), 30, shake=0.002, t=T)
    key(hp + Vector((2, 1, 1.2)), hp, 380, (1.0, 0.6, 0.8))
def s02b(t, d, T):  # "Ever.": the man's number goes 1... 0 and turns grey; low angle, snow falling past
    night(0.65); snow(T); OLD.place(-12.5, 18, 0.3, yaw_to(1, -0.2), KS); OLD.pose(up=-0.15, aL=0.2); act(OLD, 'grandpa_worried', T, None, seed=5, look=(0, 10))
    z = snap(t, 0.25 * d, 0.1); counter(OLD, 1 if t < 0.25 * d else 0, CM if t < 0.25 * d else CM_DEAD, 1.3, pop=z * (1 - seg(t, 0.35 * d, d)))
    hp = head(OLD); k = eio(t / d); shoot(hp + Vector((lerp(3.0, 2.4, k), -0.6, -1.6)), hp + Vector((0, 0, 0.9)), 24, roll=0.08, shake=0.002, t=T); key(hp + Vector((2, -1, 2)), hp, 350, (0.7, 0.8, 1.0))
def s03(t, d, T):   # "So people save them.": top-down: two neighbours pass in silence and just nod, numbers glowing
    night(0.7); snow(T); walker(MOM, 11.2, 6 + 2.0 * (t - d / 2), 0, T, 0.7); walker(OLD, 12.6, 9 - 2.0 * (t - d / 2), math.pi, T, 0.6, 1)
    MOM.face('lily'); OLD.face('grandpa'); counter(MOM, 4812); counter(OLD, 37)
    k = eio(t / d); c_ = Vector((11.9, 7.5, 1.7)); shoot(c_ + Vector((-5.5, lerp(-3.0, 1.0, k), 0.6)), c_, 28, shake=0.0015, t=T); key(c_ + Vector((-3, -2, 3)), c_, 420, (1.0, 0.85, 0.7))
def s04(t, d, T):   # "For sorry.": KD hands a ball back to Girl: "sorry", his number ticks -1; dolly across
    night(0.75); snow(T); KD.place(10.8, 14.0, 0.3, yaw_to(0.3, 1), KS); KD.pose(aR=1.4, aL=0.2, up=-0.1); KD.face('sad')
    GIRL.place(11.3, 15.6, 0.3, yaw_to(-0.3, -1), KS); GIRL.pose(aL=0.8, up=0.15); act(GIRL, 'kid2', T, None, seed=6)
    o = snap(t, 0.35 * d); counter(KD, 15570 - (1 if t > 0.35 * d else 0), size=1.0, pop=o * (1 - seg(t, 0.5 * d, d))); counter(GIRL, 9120)
    k = eio(t / d); c_ = Vector((11.0, 14.8, 1.6)); shoot(c_ + Vector((lerp(-3.6, -3.2, k), lerp(-2.5, 1.0, k), 0.4)), c_, 26, shake=0.0015, t=T); key(c_ + Vector((-3, -2, 3)), c_, 450, (1.0, 0.85, 0.7))
def s05(t, d, T):   # "For I love you.": Mom kneels and hugs Girl, Mom's number ticks down 3 times, gold; orbit
    night(0.75); snow(T); GIRL.place(-11.0, 21.0, 0.3, yaw_to(0, -1), KS); GIRL.pose(aL=1.2, aR=1.2, sL=0.4, sR=0.4); GIRL.face('happy')
    MOM.place(-11.0, 20.25, 0.0, yaw_to(0, 1), KS); MOM.pose(aL=1.3, aR=1.3, sL=0.3, sR=0.3, lean=0.15); MOM.face('happy')
    n = min(3, int(seg(t, 0.1 * d, 0.7 * d) * 3.99)); counter(MOM, 4812 - n, CM_GOLD, 1.0, pop=0.3 * ((seg(t, 0.1 * d, 0.7 * d) * 4) % 1 < 0.3)); counter(GIRL, 9120)
    c_ = Vector((-11.0, 20.6, 1.7)); th = lerp(-0.7, 0.5, eio(t / d)); shoot(c_ + Quaternion((0, 0, 1), th) @ Vector((0, -5.0, 0.6)), c_, 32, shake=0.0015, t=T)
    key(c_ + Vector((2, -3, 2)), c_, 520, (1.0, 0.8, 0.6))
def s06(t, d, T):   # KID: "Why don't you ever talk, Noob?" (he wastes words: his number drops on every word); whip in
    night(0.75); snow(T); KD.place(-11.8, 10.0, 0.3, yaw_to(0.2, -1), KS); KD.pose(aR=0.6 + 0.3 * math.sin(T * 5), lean=0.1, up=0.1); act(KD, 'smug', T, 'kd', seed=7, look=(10, 0))
    N.place(-11.0, 7.6, 0.3, yaw_to(-0.2, 1), KS); N.pose(up=-0.15); act(N, 'worried', T, None, seed=1, look=(0, -8)); counter(N, 3, size=0.9)
    nw = sum(1 for w, a, b, who in WDS if who == 'kd' and a <= T); counter(KD, 15569 - nw, size=1.0, pop=0.4 * any(0 <= T - a < 0.1 for w, a, b, who in WDS if who == 'kd'))
    hp = head(KD); k = eout(seg(t, 0, 0.4)); shoot(hp + Vector((lerp(5.0, 2.8, k), lerp(-3.0, -1.4, k), 0.1)), hp + Vector((0, 0, 0.3)), 32, roll=lerp(0.25, 0.0, k), shake=0.002, t=T)
    key(hp + Vector((3, -1, 1.5)), hp, 420, (1.0, 0.85, 0.7))
def s07(t, d, T):   # "Because I was born with three.": Noob alone in the snow, the "3" above him; slow push in, then the 3 slams bigger
    night(0.7, 0.35); snow(T); N.place(-11.0, 7.6, 0.3, yaw_to(0.6, -1), KS); N.pose(up=-0.25, aL=0.1, aR=0.1); act(N, 'sad', T, None, seed=1, look=(0, -14))
    o = snap(t, 0.65 * d); counter(N, 3, size=1.0 + 0.6 * o)
    hp = head(N); k = eio(t / d); shoot(hp + Vector((lerp(5.5, 3.2, k), lerp(-4.0, -2.2, k), lerp(0.8, 0.5, k))), hp + Vector((0, 0, 0.55 + 0.25 * o)), lerp(28, 36, k), shake=0.0015, t=T)
    key(hp + Vector((2, -2, 2.0)), hp, 360, (0.7, 0.8, 1.0))
def s08(t, d, T):   # "Then one night": HIGH WIDE crane down over the sleeping street, every window going dark one by one
    night(0.6, 0.3); snow(T); fire(0.0, T); k = eio(t / d)
    for i, (o, f, c) in enumerate(sum(W['wins'].values(), [])):
        if random.Random(i).random() < seg(t, 0, d) * 1.3: o.material_slots[0].material = CN.DARK
    shoot(Vector((lerp(-4, -1, k), lerp(-26, -18, k), lerp(30, 20, k))), Vector((2, 14, 4)), 20, roll=lerp(0.05, -0.04, k), shake=0.001, t=T)
def s09(t, d, T):   # "the building across the street caught fire": FIRE BURSTS out of the windows, crash zoom from the gutter
    night(0.75, 0.2); snow(T); b = seg(t, 0.15 * d, 0.45 * d); fire(eout(b), T, smoke=b)
    k = eout(seg(t, 0.12 * d, 0.5 * d)); C_ = Vector((lerp(3.0, 6.5, k), lerp(-6.0, -1.0, k), 0.6)); shoot(C_, Vector((16.5, 6, lerp(5.0, 7.0, k))), lerp(22, 30, k), roll=0.12, shake=0.002 + 0.01 * snap(t, 0.15 * d, 0.2), t=T)
def s10(t, d, T):   # "Everyone was asleep.": tracking shot along the upper windows (fire escape level), dark rooms, smoke curling past
    night(0.65, 0.3); snow(T); fire(1.0, T); k = eio(t / d)
    shoot(Vector((13.0, lerp(-2.0, 12.0, k), 12.5)), Vector((17.0, lerp(1.0, 14.0, k), 12.0)), 26, roll=-0.05, shake=0.0015, t=T); firerim(Vector((15, 6, 9)), 500)
def s11(t, d, T):   # "If I used my three words,": INSIDE Noob's room: he's at the window, fire flickering on his face; dolly-zoom
    night(0.7); fire(1.0, T); noob_window(0.0); N.pose(aL=0.7, aR=0.7, up=0.1); act(N, 'worried', T, None, blink=False, look=(10, -4))
    counter(N, 3, size=0.8, up=1.05); hp = head(N); dz = 1.0 + 0.6 * eio(t / d)
    C_ = hp + Vector((-2.2 * dz, -1.0 * dz, 0.15)); shoot(C_, hp + Vector((0.6, 0, 0.1)), 26 * dz, shake=0.0015, t=T)
    key(hp + Vector((-1.2, 1.2, 1.0)), hp, 160, (1.0, 0.8, 0.6)); firerim(hp, 1200 * (0.8 + 0.2 * math.sin(T * 13)))
def s12(t, d, T):   # "I'd never speak again.": MACRO on his "3", Noob's face soft behind it; the 3 flickers like it's dying
    night(0.7); fire(1.0, T); noob_window(0.0); N.pose(up=-0.1); act(N, 'sad', T, None, seed=1, look=(-6, -10))
    hp = head(N); fl = (int(T * 12) % 7 == 0); counter(N, 3, CM_DEAD if fl else CM, 0.8, 1.05)
    cp = CTR['noobw'].location.copy(); k = eio(t / d); shoot(cp + Vector((lerp(1.9, 1.3, k), -0.5, -0.15)), cp + Vector((0, 0, -0.05)), 42, fstop=2.0, focus=cp, shake=0.0015, t=T)
    firerim(hp, 1100)
def s13(t, d, T):   # "WAKE": CRASH ZOOM, Noob leans out of the window and SCREAMS; 3 -> 2 shatters red
    night(0.55); fire(1.0, T); snow(T); noob_window(0.7); N.pose(lean=-0.4, aL=1.4, aR=1.4, sL=0.5, sR=0.5, up=0.35); act(N, 'angry', T, 'noob', blink=False)
    hp = head(N); o = snap(t, 0.0, 0.1); counter(N, 2, CM_RED, 1.4, 1.05, pop=1 - seg(t, 0, 0.4)); ring(hp + Vector((0, 0, 1.2)), seg(t, 0.0, 0.5))
    shoot(hp + Vector((lerp(6.0, 3.6, eout(seg(t, 0, 0.3))), -0.6, -0.4)), hp + Vector((0, 0, 0.35)), 30, shake=0.02 * (1 - seg(t, 0, d)), t=T); firerim(hp, 600); key(hp + Vector((3, -1, 1)), hp, 160, (1.0, 0.7, 0.45))
def s14(t, d, T):   # "UP!": OVER HIS SHOULDER across the street: the burning block, the lights of the upper floors POP ON (they woke up); 2 -> 1
    night(0.8); fire(1.0, T); snow(T); noob_window(0.7); N.pose(lean=-0.4, aL=1.4, aR=1.4, sL=0.5, sR=0.5, up=0.25); act(N, 'angry', T, 'noob', blink=False)
    hp = head(N); counter(N, 1, CM_RED, 1.2, 1.05, pop=1 - seg(t, 0, 0.4))
    for o, f, c in W['wins']['gR1']:
        if f >= 3 and random.Random(f * 10 + c).random() < seg(t, 0.15, d) * 1.5: o.material_slots[0].material = CN.LIT
    shoot(hp + Vector((-1.5, -0.35, 0.55)), Vector((17, NW.y + 1.5, 8.0)), 22, roll=0.06, shake=0.006, t=T); firerim(hp, 500)
def s15(t, d, T):   # "FIRE!": LOW HERO ANGLE from the street, the number hits 0, a shockwave ring, snow blasts outward
    night(0.55); fire(1.0, T); snow(T); noob_window(0.7); N.pose(lean=0.1, aL=1.3, aR=1.3, sL=0.35, sR=0.35, up=-0.25); act(N, 'angry', T, 'noob', blink=False)
    hp = head(N); z = snap(t, 0.25 * d, 0.1); counter(N, 1 if t < 0.25 * d else 0, CM_RED if t < 0.25 * d else CM_DEAD, 1.3, 1.05, pop=z * (1 - seg(t, 0.4 * d, d))); ring(hp + Vector((0, 0, 1.2)), seg(t, 0.25 * d, 0.8 * d))
    k = eio(t / d); shoot(hp + Vector((lerp(3.6, 2.8, k), lerp(-1.8, -1.2, k), lerp(-0.9, -0.6, k))), hp + Vector((0, 0, 0.3)), lerp(22, 26, k), roll=lerp(-0.12, 0.0, k), shake=0.004 + 0.012 * z, t=T)
    firerim(hp, 600); key(hp + Vector((4, -3, -2)), hp, 200, (1.0, 0.7, 0.45))
def s16(t, d, T):   # "Everyone got out.": neighbours run out of the burning block in pyjamas, tracking low along the street
    night(0.8); fire(1.0, T); snow(T)
    for i, ch in enumerate((MOM, GIRL, OLD, MAN, KD)):
        tt = max(0.0, t - 0.15 * i); p = Vector((FD.x - 1.0 - 2.2 * tt * (1.6 if ch is not OLD else 1.0), FD.y + (i - 2) * 1.2 + 0.4 * tt, 0.3))
        ch.place(p.x, p.y, p.z, yaw_to(-1, 0.15), KS); ch.run(T * 9 + i, 0.8) if ch is not OLD else ch.walk(T * 7, 0.5); ch.face('scared' if ch is not GIRL else 'lily_scared' if False else 'scared')
    k = eio(t / d); shoot(Vector((lerp(8.0, 7.2, k), lerp(1.0, 2.5, k), 1.4)), Vector((lerp(14, 12, k), 6.3, 1.7)), 24, roll=0.05, shake=0.003, t=T)
    firerim(Vector((12, 6, 2)), 900)
def s17(t, d, T):   # "And my number hit zero.": TOP-DOWN on Noob in his room, the grey 0 flickers out; slow spin
    night(0.55, 0.3); fire(0.5, T); noob_window(0.0); N.place(NW.x - 2.2, NW.y, NW.z - 2.4, yaw_to(-0.3, 1), KS); N.pose(up=-0.45, aL=0.1, aR=0.1); act(N, 'sad', T, None, seed=1, look=(0, -14))
    hp = head(N); counter(N, 0, CM_DEAD, 0.9, 1.05)
    k = eio(t / d); shoot(hp + Vector((0.05, 0.1, lerp(1.6, 1.3, k))), hp, 14, roll=lerp(0.0, 0.5, k), shake=0.001, t=T); key(hp + Vector((1.0, 0.5, 2.0)), hp, 140, (0.6, 0.7, 1.0))
def s18(t, d, T):   # "So how am I talking to you right now?": Noob turns and LOOKS INTO THE CAMERA (4th wall), push in
    night(0.65); fire(0.0, T, smoke=0.3); noob_window(0.0); N.place(NW.x - 1.8, NW.y + 0.2, NW.z - 2.4, yaw_to(1, -0.25), KS)
    turn = eio(seg(t, 0.0, 0.5 * d)); N.pose(yaw=0.5 * (1 - turn), up=0.05); act(N, 'smile' if t > 0.6 * d else 'worried', T, None, seed=1, look=(0, 0))
    hp = head(N); counter(N, 0, CM_DEAD, 0.8, 1.05); k = eio(t / d)
    shoot(hp + Vector((lerp(3.2, 2.0, k), -0.7, 0.1)), hp + Vector((0, 0, 0.1)), 32, shake=0.001, t=T); key(hp + Vector((2.0, -1.0, 1.2)), hp, 240, (1.0, 0.85, 0.7))
QUEUE = [(MOM, 4811), (GIRL, 9119), (OLD, 36), (MAN, 2305), (KD, 15560)]
def queue(T, n_given):
    for i, (ch, v) in enumerate(QUEUE):
        y = DY + 2.6 + i * 1.9; ch.place(-12.6, y, 0.3, yaw_to(-1, -0.15), KS); ch.pose(up=0.25 if i < n_given else 0.1, aR=0.9 if i == n_given - 1 else 0.0); ch.face('happy' if i < n_given else ('grandpa' if ch is OLD else 'smile'))
        counter(ch, v - (1 if i < n_given else 0), CM_GOLD if i < n_given else CM, 0.9)
def s19(t, d, T):   # "The next morning, the whole street lined up outside my door.": MORNING, bright: crane down the queue of neighbours
    morning(0.4); fire(0.0, T, smoke=0.0); snow(T, 0.3); queue(T, 0)
    N.place(-14.0, DY, 0.3, yaw_to(1, 0.4), KS); N.pose(up=0.1); act(N, 'shocked', T, None, seed=1, look=(0, 8)); counter(N, 0, CM_DEAD, 0.9)
    k = eio(t / d); shoot(Vector((lerp(-3.0, -6.0, k), lerp(26, 18, k), lerp(12, 3.2, k))), Vector((-12.8, lerp(10, 9, k), lerp(0.5, 2.0, k))), 24, roll=lerp(0.1, 0.0, k), shake=0.001, t=T)
def s20(t, d, T):   # "And each of them gave me one word.": TRACK along the queue: each neighbour's number ticks -1, Noob's climbs +1 +1 +1...
    morning(0.4); snow(T, 0.3); g = int(seg(t, 0.05 * d, 0.85 * d) * 5.99); queue(T, g)
    N.place(-12.6, DY + 0.6, 0.3, yaw_to(0, 1), KS); N.pose(up=0.15); act(N, 'happy' if g >= 3 else 'shocked', T, None, seed=1); counter(N, g * 8 if g > 0 else 0, CM_GOLD if g else CM_DEAD, 1.1 + 0.2 * (g > 0), pop=0.4 * ((seg(t, 0.05 * d, 0.85 * d) * 6) % 1 < 0.25))
    k = eio(t / d); y = lerp(DY + 9.0, DY + 1.5, k); shoot(Vector((-6.5, y - 3.0, 2.2)), Vector((-12.6, y, 1.6)), 28, shake=0.0015, t=T)
def s21(t, d, T):   # "I've got three left.": Noob at his door in the sun, ECU with his number: 3 (gold); he smiles
    morning(0.42); snow(T, 0.3); queue(T, 5); N.place(-13.4, DY, 0.3, yaw_to(1, -0.3), KS); N.pose(up=0.1); act(N, 'smile', T, None, seed=1, look=(0, 0)); counter(N, 3, CM_GOLD, 1.0)
    hp = head(N); k = eio(t / d); shoot(hp + Vector((lerp(2.8, 2.2, k), -1.3, 0.25)), hp + Vector((0, 0, 0.35)), 34, shake=0.001, t=T); key(hp + Vector((2, -2, 2)), hp, 200, (1.0, 0.9, 0.75))
def s22(t, d, T):   # "And I already know what they'll be.": FINAL CRANE UP: Noob with the street around him, the sun over the rooftops
    morning(0.42); snow(T, 0.3); queue(T, 5); N.place(-13.0, DY, 0.3, yaw_to(1, -0.1), KS); N.pose(up=0.35); N.face('happy'); counter(N, 3, CM_GOLD, 1.3)
    hp = head(N); k = eio(t / d); shoot(hp + Vector((lerp(4.5, 13.0, k), lerp(-2.0, -12.0, k), lerp(0.5, 14.0, k))), hp + Vector((0, lerp(0, 6, k), lerp(0.4, 2.0, k))), lerp(30, 22, k), roll=lerp(0.0, -0.05, k), shake=0.001, t=T)

W8 = WT(('number', 'number.'), L(1) + 0.5, L(1) + 2.2) - 0.05
SH_ = [(0.0, c00), (W8 - 0.9, s01), (WT(("it's", 'its', 'it'), W8, W8 + 0.5) - 0.05, s02), (WT(('ever', 'ever.'), W8 + 0.8, LE(1) - 0.5) - 0.05, s02b),
       (L(2) - 0.1, s03), (WT('for', L(2) + 0.5, L(2) + 1.2) - 0.05, s04), (WT('for', WT('for', L(2) + 0.5) + 0.3, LE(2) - 0.9) - 0.05, s05),
       (L(3) - 0.1, s06), (L(4) - 0.1, s07),
       (L(5) - 0.1, s08), (WT('building', L(5) + 0.4, L(5) + 1.0) - 0.05, s09), (WT('everyone', L(5) + 1.5, LE(5) - 1.2) - 0.05, s10),
       (L(6) - 0.1, s11), (WT(("i'd", 'id', 'i'), L(6) + 1.0, (L(6) + LE(6)) / 2) - 0.05, s12),
       (L(7) - 0.03, s13), (WT(('up', 'up!'), L(7) + 0.2, L(7) + 0.5) - 0.03, s14), (WT(('fire', 'fire!'), L(7) + 0.4, L(7) + 0.9) - 0.03, s15),
       (L(8) - 0.1, s16), (WT('and', L(8) + 0.6, (L(8) + LE(8)) / 2) - 0.05, s17), (L(9) - 0.1, s18),
       (L(10) - 0.1, s19), (WT('and', L(10) + 2.0, LE(10) - 1.4) - 0.05, s20), (L(11) - 0.1, s21), (WT('and', L(11) + 0.6, LE(11) - 1.2) - 0.05, s22)]
SHOTS = SH_; FB = [round(s * FPS) for s, _ in SHOTS] + [round(END * FPS)]
assert all(FB[i] < FB[i + 1] for i in range(len(FB) - 1)), FB
LAST = [-1]
def apply(f):
    i = max(j for j in range(len(SHOTS)) if FB[j] <= f); T = f / FPS; s0 = FB[i] / FPS; d = (FB[i + 1] - FB[i]) / FPS
    if LAST[0] != i:
        park(); LAST[0] = i
        for o, f_, c in sum(W['wins'].values(), []):
            if o.name not in [x.name for x in W['fire_wins']]: o.material_slots[0].material = CN.LIT if random.Random(sum(map(ord, o.name))).random() < 0.45 else CN.DARK
    CURT[0] = T; SHOTS[i][1](T - s0, d, T)
if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'stills'
    if mode == 'render' or not os.environ.get('NOCUTS'): json.dump({'names': [s[1].__name__ for s in SHOTS], 'fb': FB, 'end': END}, open(P + '/build/cuts.json', 'w'))
    os.makedirs(P + '/out/st', exist_ok=True)
    if mode == 'stills':
        if os.environ.get('FAST'): SC.render.resolution_percentage = 50
        sel = [int(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else range(len(SHOTS))
        for i in sel:
            f = (FB[i] + FB[i + 1]) // 2; LAST[0] = -1; render_frames(apply, [f], f'{P}/out/st/s{i:02d}')
    elif mode == 'frames':
        SC.render.resolution_percentage = 50
        for f in [int(x) for x in sys.argv[2].split(',')]: LAST[0] = -1; render_frames(apply, [f], f'{P}/out/st/f{f:04d}')
    elif mode == 'render':
        a, b = int(sys.argv[2]), int(sys.argv[3]); SC.frame_start = FB[a]; SC.frame_end = FB[b] - 1; studio.APPLY[0] = apply
        SC.render.use_overwrite = False; SC.render.use_placeholder = True; SC.render.filepath = P + '/out/fr/g_'; bpy.ops.render.render(animation=True)
    print('DONE', flush=True)
