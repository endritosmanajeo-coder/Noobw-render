# THE MOON HAS A FACE — "In this town, never let the moon see your face" (Noob W, Blender studio). 2026-12-20
import sys, json, math, random, time, os; sys.path.insert(0, '/home/claude/bl')
from studio import *; import studio
from moonhill import *
from lipsync import letters_to_shapes
import wardrobe as WD_
from wardrobe import pattern_mat as PM_
import soundfile as sf
P = '/home/claude/p18'
TM = json.load(open(P + '/build/timing.json')); LN = TM['lines']; END = TM['end']; WD = TM['words']
def L(i): return LN[f'{i:02d}'][0]
def LE(i): return LN[f'{i:02d}'][1]
def WT(word, after=0.0):   # start time of the first spoken word matching `word` after time `after`
    for w, t0, t1, who in WD:
        if t0 >= after and w.lower().strip('.,!?') == word: return t0
    return after
a_, sr_ = sf.read(P + '/build/voice.wav'); hop = sr_ / FPS; nF = int(len(a_) / hop) + 2
rms = np.array([np.sqrt(np.mean(a_[int(i * hop):int((i + 1) * hop)] ** 2)) if int(i * hop) < len(a_) else 0 for i in range(nF)])
EN = np.clip(rms / (np.percentile(rms[rms > 0], 90) + 1e-9), 0, 1.5); MOUTH = {}
for w, t0, t1, who in WD:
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
        while t_ < 80:
            ev.append(t_)
            if r_.random() < 0.22: ev.append(t_ + 0.28)
            t_ += r_.uniform(1.6, 4.4)
        _BL[seed] = ev
    return any(0 <= T - e < 0.1 for e in _BL[seed])
def act(ch, kind, T, who=None, look=(0, 0), blink=True, seed=0): ch.face(kind, mouth(who, T) if who else None, blinking(T, seed) if blink else False, look)
def dart(T, seed=0, amp=18): return (amp if int(T * 2.6 + seed) % 2 else -amp, 0)

studio.FACE['gran'] = ('small', 'worried', 'o_small', ('wrinkles',))
studio.FACE['miamoon'] = ('lashes_big', None, 'wide', ('blush',))

t0 = time.time(); SC = reset_scene((540, 960), 4); _c = SC.cycles; _c.max_bounces = 3; _c.diffuse_bounces = 1; _c.glossy_bounces = 1; _c.transparent_max_bounces = 6; _c.use_light_tree = True; _c.use_adaptive_sampling = False; _c.denoising_prefilter = 'FAST'
SC.view_settings.view_transform = 'AgX'
try: SC.view_settings.look = 'AgX - Punchy'
except Exception:
    try: SC.view_settings.look = 'Medium High Contrast'
    except Exception: pass
WRLD, WBG = sky_world(0.4, 9, 200); SUN = sun(1.0, 24, 180, (0.65, 0.75, 1.0), 1.0); RAMP = [n for n in WRLD.node_tree.nodes if n.type == 'VALTORGB'][0].color_ramp.elements
rng = random.Random(5); W = build_moonhill(rng); MOON = Moon(90.0); MOON.halo.hide_render = True
FILL = light('AREA', (0, -40, 30), 0, (0.55, 0.65, 1.0), 30, name='fill'); KEY = light('AREA', (0, 0, -50), 0, (0.75, 0.85, 1.0), 3, name='key')
for l_ in (KEY, FILL):
    for a_v in ('visible_camera', 'visible_glossy', 'visible_transmission'):
        try: setattr(l_, a_v, False)
        except Exception: pass
CAST = dict(noobw=dict(shirt='#0d69ac', pants='#4b974b', logo='W', phones=True, face='smile'),
            mia=dict(skin='#ffcc99', shirt='#ff8fc8', pants='#6a4c93', arms='shirt', hair='glb:pig', hairc='#3b2414', face='lily', boots='#ffffff'),
            gran=dict(skin='#eab892', shirt='#7d5a9e', pants='#3d3d4d', arms='shirt', hair='glb:bob', hairc='#dfe3e6', glasses=True, face='gran', boots='#2b1d14'))
C = {k: Char(k, v) for k, v in CAST.items()}; N, MI, GR = C['noobw'], C['mia'], C['gran']
SK = ['#f5cd30', '#eab892', '#cc8e69', '#7c5c46', '#ffcc99', '#f5cd30']; SH_ = ['#e74c3c', '#27ae60', '#f39c12', '#16a085', '#2980b9', '#d35400']
PN = ['#2c3e50', '#34495e', '#7f8c8d', '#1f3a93', '#5d4037', '#212121']; HR = [('short', '#3e2723'), ('long', '#f1c40f'), ('cap', None), ('bun', '#5d4037'), ('spiky', '#212121'), ('short', '#d35400')]
HR = [('glb:messy', '#5a3620'), ('glb:long', '#f0d58a'), ('glb:afro', '#2b1d14'), ('glb:pony', '#c0392b'), ('glb:slick', '#1c1c1c'), ('glb:spiky', '#d35400')]
TP = [Char(f'tp{i}', dict(skin=SK[i], shirt=SH_[i], pants=PN[i], arms='shirt', hair=HR[i][0], hairc=HR[i][1], face='kid1', boots='#2b1d14')) for i in range(6)]
# ---- WARDROBE: they were taken from their beds -> everyone in night clothes (Noob W keeps his design)
_mia = PM_('stars', '#ffb3d9', '#ffe066')
WD_.dress(MI, top=_mia, bottom=_mia, arms=_mia, collar='#ffffff', buttons=4, cuffs='#ffffff', slippers=('bunny', '#f4f1ea'))
_gr = PM_('dots', '#c9b3e6', '#ffffff')
WD_.dress(GR, top=_gr, bottom=_gr, gown=_gr, cardigan='#c99a2e', curlers='#ff8fb8', slippers=('plain', '#7b2d3b'))
_TPO = [dict(p=('stripes', '#5dade2', '#ffffff'), cap='#c0392b', cuffs='#ffffff', slippers=('plain', '#1f3a5a')),
        dict(p=('checks', '#c0392b', '#1c1c1c'), robe=('#8d6e63', 'knit'), belt='#3e2723', slippers=('plain', '#5d6d7e')),
        dict(p=('dots', '#58d68d', '#ffffff'), mask='#2c3e50', collar='#ffffff', buttons=4, slippers=('plain', '#145a32')),
        dict(p=('stripes', '#f5b7b1', '#ffffff'), cap='#16a085', slippers=('bunny', '#f4f1ea')),
        dict(p=('plain', '#aab7b8', '#ffffff'), robe=('#1f3a93', 'knit'), belt='#f4d03f', slippers=('plain', '#1c2833')),
        dict(p=('checks', '#2980b9', '#1a5276'), cap='#f4d03f', buttons=4, collar='#1a5276', slippers=('plain', '#784212'))]
for ch_, o_ in zip(TP, _TPO):
    pm_ = PM_(*o_.pop('p')); WD_.dress(ch_, top=pm_, bottom=pm_, arms=pm_, **o_)
CAN, CANL = WD_.candle('gcandle')
cam = make_cam()
CURT = [0.0]
_pose0 = Char.pose
def _alive(self, **kw):
    T = CURT[0]; sd = (sum(map(ord, self.name)) % 17) * 0.37
    for k_, amp, f_, o_ in (('up', 0.035, 0.5, 0), ('tilt', 0.04, 0.4, 1), ('yaw', 0.05, 0.35, 2), ('side', 0.015, 0.3, 3), ('aL', 0.03, 0.45, 4), ('aR', 0.03, 0.45, 5)):
        kw[k_] = kw.get(k_, 0.0) + amp * wob(T, f_, sd + o_)
    kw['bob'] = kw.get('bob', 0.0) + 0.025 * math.sin(T * 2 * math.pi * 0.28 + sd)
    _pose0(self, **kw)
Char.pose = _alive
def make_fog():
    g = D.node_groups.new('FOG', 'ShaderNodeTree')
    g.interface.new_socket('Shader', in_out='INPUT', socket_type='NodeSocketShader'); g.interface.new_socket('Shader', in_out='OUTPUT', socket_type='NodeSocketShader')
    N_ = g.nodes; gi = N_.new('NodeGroupInput'); go = N_.new('NodeGroupOutput'); cd = N_.new('ShaderNodeCameraData'); mr = N_.new('ShaderNodeMapRange'); mr.clamp = True
    pw = N_.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 0.85; mu = N_.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'
    em = N_.new('ShaderNodeEmission'); ms = N_.new('ShaderNodeMixShader'); Lk = g.links.new
    Lk(cd.outputs['View Distance'], mr.inputs['Value']); Lk(mr.outputs['Result'], pw.inputs[0]); Lk(pw.outputs[0], mu.inputs[0]); Lk(mu.outputs[0], ms.inputs['Fac'])
    Lk(gi.outputs[0], ms.inputs[1]); Lk(em.outputs[0], ms.inputs[2]); Lk(ms.outputs[0], go.inputs[0]); return mr, mu, em
FMR, FMU, FEM = make_fog()
SKIPFOG = ('moon_m', 'moonface_m', 'mcloud_m', 'mist_m', 'beam_m', 'smoke_m')
for m_ in list(D.materials):
    if not m_.use_nodes or m_.name in SKIPFOG or m_.name.startswith('im_'): continue
    nt_ = m_.node_tree; out_ = next((n for n in nt_.nodes if n.type == 'OUTPUT_MATERIAL'), None)
    if out_ is None or not out_.inputs['Surface'].is_linked: continue
    b_ = nt_.nodes.get('Principled BSDF')
    if b_ is not None and not b_.inputs['Emission Strength'].is_linked and b_.inputs['Emission Strength'].default_value > 1.5: continue
    src_ = out_.inputs['Surface'].links[0].from_socket; gn_ = nt_.nodes.new('ShaderNodeGroup'); gn_.node_tree = D.node_groups['FOG']
    nt_.links.new(src_, gn_.inputs[0]); nt_.links.new(gn_.outputs[0], out_.inputs['Surface'])
for m_ in D.materials: m_.cycles.emission_sampling = 'NONE'
print('built', round(time.time() - t0, 1), 'objects', len(D.objects), flush=True)

def night(haze=1.0, moon_e=1.9):
    RAMP[0].color = (0.05, 0.07, 0.14, 1); RAMP[1].color = (0.006, 0.008, 0.025, 1); WBG.inputs['Strength'].default_value = 0.10
    SUN.data.energy = 0.9; SUN.data.color = (0.62, 0.74, 1.0); FILL.data.energy = 160; set_windows(W, 2.8); SC.view_settings.exposure = 0.35
    FMR.inputs['From Min'].default_value = 20; FMR.inputs['From Max'].default_value = 260; FMU.inputs[1].default_value = 0.55 * haze; FEM.inputs['Color'].default_value = (0.03, 0.045, 0.09, 1)
    for l in W['lamps']: l.data.energy = 260
    T_ = CURT[0]; W['lamps'][1].data.energy = 260 * (0.15 if (math.sin(T_ * 31) > 0.86 or math.sin(T_ * 7.3 + 1) > 0.97) else 1.0)
    W['smoke_map'].inputs['Location'].default_value = (0.0, -T_ * 0.16, 0.0)
    for o_ in W['smoke']: o_.hide_render = False
    W['stars'].hide_render = False; MOON.strength(moon_e); KEY.data.energy = 0; W['mist_a'].default_value = 0.32
def day():
    RAMP[0].color = (0.78, 0.86, 0.97, 1); RAMP[1].color = (0.32, 0.55, 0.9, 1); WBG.inputs['Strength'].default_value = 0.9
    SUN.data.energy = 3.6; SUN.data.color = (1.0, 0.92, 0.8); FILL.data.energy = 0; set_windows(W, 0.0); SC.view_settings.exposure = 0.35
    FMR.inputs['From Min'].default_value = 40; FMR.inputs['From Max'].default_value = 400; FMU.inputs[1].default_value = 0.22; FEM.inputs['Color'].default_value = (0.75, 0.84, 0.95, 1)
    for l in W['lamps']: l.data.energy = 0
    for o_ in W['smoke']: o_.hide_render = True
    W['stars'].hide_render = True; MOON.strength(0.9); KEY.data.energy = 0; W['mist_a'].default_value = 0.16
def sun_from(vec, elev_deg=None):
    d = Vector(vec).normalized(); SUN.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
def key(pos, look, e=600, col=(0.75, 0.85, 1.0)):
    KEY.location = pos; KEY.data.energy = e; KEY.data.color = col; d_ = Vector(look) - Vector(pos); KEY.rotation_euler = d_.to_track_quat('-Z', 'Y').to_euler()
KS = 0.8; KM = 0.6
def yaw_to(dx, dy): return math.atan2(dx, -dy)
def head(ch): bpy.context.view_layer.update(); return ch.head.matrix_world.translation.copy()
def moon_at(loc, cam_pos=None, near=None):
    f_ = near if near is not None else 1.0 - 0.26 * clamp(CURT[0] / END)
    MOON.place(Vector(loc) * f_); sun_from(Vector(loc)); MOON.drift = CURT[0] * 0.05; MOON.roll = 0.07 * math.sin(CURT[0] * 0.55) + 0.03 * math.sin(CURT[0] * 1.7)
_SAC = []
_r = random.Random(77); _t = 0.0
while _t < 80: _SAC.append((_t, (_r.uniform(-0.35, 0.35), _r.uniform(-0.25, 0.25)))); _t += _r.uniform(0.45, 1.3)
def saccade(T):
    cur = (0.0, 0.0); prev = (0.0, 0.0)
    for t_, v in _SAC:
        if t_ > T: break
        prev, cur, ts_ = cur, v, t_
    else: ts_ = 0.0
    k = min(1.0, (T - ts_) / 0.07) if _SAC and T >= _SAC[0][0] else 1.0
    return (prev[0] + (cur[0] - prev[0]) * k, prev[1] + (cur[1] - prev[1]) * k)
def mset(oL, oR=None, look=(0, 0), smile=0.0, glow=0.0, sac=1.0):
    sx, sy = saccade(CURT[0]); MOON.set(oL, oR, (look[0] + sac * sx, look[1] + sac * sy), smile, glow)
def shoot(pos, look, lens, **kw):
    cam_set(cam, pos, look, lens, **kw); bpy.context.view_layer.update(); MOON.aim(cam.matrix_world.translation)
def snap(t, at, dur=0.12): return eout(seg(t, at, at + dur))
def park():
    park_all(); KEY.data.energy = 0; KEY.location = (0, 0, -50); W['beam'].location = (0, -900, 0)
    for o_ in W['dust']: o_.location = (0, -900, 0)
    CAN.location = (0, -900, 0)
    for n in W['houses']: shutters(W, n, 0.0)
def street_folk(T, rise=0.0, face='kid1', look=(0, 0), spin=0.0, tilt=0.0):
    POS = [(-2.6, 24), (2.4, 28), (-0.6, 33), (3.0, 37), (-3.2, 41), (0.8, 46)]
    for i, (ch, (x, y)) in enumerate(zip(TP, POS)):
        r_ = rise * (0.75 + 0.25 * ((i * 37) % 5) / 4)
        ch.place(x, y, r_ * 9.0, yaw_to(0.1 * (i - 2.5), 1) + spin * math.sin(T * 0.7 + i), KS)
        ch.pose(up=0.6 * min(1, rise * 3) + tilt, sL=0.5 * min(1, rise * 2), sR=0.5 * min(1, rise * 2), lL=0.2 * rise, lR=-0.15 * rise, bob=0.0)
        ch.face(face, None, False, look)

# ---------------- shots ----------------
def c00(t, d, T):   # HOOK: Noob faces us; behind him the moon's eyes SNAP open; he freezes, eyes roll up; dolly-zoom: the moon looms
    night(); SC.view_settings.exposure = 0.7; MP = Vector((14, 250, 195)); moon_at(MP); o = snap(t, 0.35); mset(o, o, (0, 0.6 * o), 0.0, glow=o, sac=0.0 if t < 0.8 else 1.0)
    MOON.cloud_k = 0.6; turn = eio(seg(t, 0.75, 1.7))
    N.place(0, 8, 0, yaw_to(1.4, -3.0), KS); N.pose(up=-0.1 + 0.3 * turn, yaw=0.55 * turn, aL=0.15, aR=0.15, lean=-0.06)
    act(N, 'scared' if t > 0.4 else 'worried', T, None, blink=False, look=lerp((0, 0), (-16, -18), turn) if t > 0.4 else dart(T, 0, 18))
    hp = head(N); pk = 0.6 * snap(t, 0.35, 0.18) * (1 - seg(t, 0.6, 1.2)); dz = 1.0 + 0.4 * eio(seg(t, 0.45, d))
    th = -0.28 * eio(seg(t, 0.4, d)); C_ = hp + (Quaternion((0, 0, 1), th) @ Vector((1.6, -3.0, -0.9))) * dz; dv = (MP - C_).normalized() * 0.47 + (hp - C_).normalized() * 0.53
    shoot(C_, C_ + dv * 10, (20 + 4 * pk) * dz, shake=0.003 + 0.01 * pk, t=T); key(hp + Vector((2.0, -3, 1.6)), hp, 700)
def s01b(t, d, T):  # "...and it looked right at me": extreme close-up, the pupils slide onto the camera
    night(); moon_at((0, 470, 175)); k = eio(seg(t, 0.1, 0.9 * d)); mset(1, 1, (lerp(-1, 0, k), lerp(0.6, 0, k)), 0.0, glow=1, sac=0.0); MOON.cloud_k = 0.35
    cz = eout(seg(t, 0.0, 0.3)); c_ = Vector(MOON.root.location); shoot(Vector((lerp(6, 0, k), 140, lerp(120, 150, k))), c_ + Vector((0, 0, 14 * 0.74)), lerp(28, 74, cz) + 12 * k, shake=0.002 + 0.012 * (1 - seg(t, 0.0, 0.5)), t=T)
def s02(t, d, T):   # the rule: we glide down the street; shutter after shutter SLAMS shut, a wave racing from the moon toward us
    night(); moon_at((-20, 470, 150)); mset(0.3 + 0.25 * math.sin(T * 1.3) ** 2, None, (0, 0.4), 0.0)
    for i, n in enumerate(W['houses']):
        if n == 'nh': shutters(W, n, 0.0); continue
        row = int(n[2:]); t0_ = 0.25 + (8 - row) * 0.19 + (0.06 if n[1] == 'R' else 0.0); shutters(W, n, back(seg(t, t0_, t0_ + 0.22), 2.4))
    k = eio(t / d); shoot(Vector((lerp(1.8, 0.4, k), lerp(-6, 16, k), lerp(1.4, 9.5, k))), Vector((-2, 120, lerp(30, 22, k))), 19, roll=lerp(0.06, -0.03, k), shake=0.0018, t=T)
def s03(t, d, T):   # MIA on the garden wall, pointing up: "Noob, look! The moon is smiling at us!" (moon huge behind her, grinning)
    night(); SC.view_settings.exposure = 0.6; MP = Vector((-9, 250, 200)); moon_at(MP); mset(1, 1, (0.3, -0.2), 0.45 + 0.25 * eio(t / d), glow=0.5)
    MI.place(-0.6, -3.0, 1.3, yaw_to(-0.9, -1.0), KM); MI.pose(aL=2.7 + 0.12 * math.sin(T * 9), aR=0.3, up=0.25, bob=0.08 * abs(math.sin(T * 7))); act(MI, 'lily', T, 'mia', seed=2, look=(-10, -12))
    N.place(1.6, -5.2, 0, yaw_to(-0.3, 1), KS); N.pose(up=0.45); act(N, 'worried', T, seed=1, look=(0, -14))
    mp = head(MI); k = eio(t / d); C_ = mp + Quaternion((0, 0, 1), lerp(-0.45, 0.25, k)) @ Vector((-1.5, -3.0 + 0.4 * k, -0.8)); dv = (MP - C_).normalized() * 0.5 + (mp - C_).normalized() * 0.5
    shoot(C_, C_ + dv * 10, 21, shake=0.002, t=T); key(mp + Vector((-1.5, -3, 1.0)), mp, 520, (1.0, 0.82, 0.62))
def s04a(t, d, T):  # "My little sister waved at it": from behind, tiny Mia waving up at the giant moon
    night(); moon_at((-15, 470, 165)); mset(1, 1, (0, 0.55), 0.35)
    MI.place(-0.6, -3.0, 1.3, yaw_to(0, 1), KM); MI.pose(sR=2.4 + 0.5 * math.sin(T * 8), aL=0.1, up=0.5); act(MI, 'lily', T, seed=2)
    N.place(2.4, -4.4, 0, yaw_to(-0.2, 1), KS); N.pose(up=0.4); act(N, 'worried', T, seed=1)
    mp = head(MI); k = eout(t / d); shoot(mp + Vector(lerp((1.6, -7.0, -1.3), (0.8, -2.4, -0.3), k)), mp + Vector((-0.6, 6, 3.6)), lerp(21, 26, k), shake=0.002, t=T)
def s04b(t, d, T):  # "...and the moon WINKED back": close-up, the grin spreads, one eye closes
    night(); moon_at((0, 470, 175)); tw = WT('winked', L(4)) - (L(4) - 0.1) + 0.1
    wk = math.sin(math.pi * seg(t, tw, tw + 0.35)); mset(1, 1 - wk, (0, 0.5), eout(seg(t, 0.0, tw + 0.3)) * 0.8, glow=0.5)
    c_ = Vector((0, 470, 175)); k = eio(t / d); shoot(Vector((0, lerp(90, 120, k), 140)), Vector(MOON.root.location) + Vector((0, 0, -4)), lerp(40, 48, k) + 9 * wk, shake=0.002 + 0.01 * wk, t=T)
def s05(t, d, T):   # "Then everyone who looked up started to float": a moonbeam, dust rising, limp bodies drifting up toward the moon
    night(); MP = Vector((-10, 470, 175)); moon_at(MP); mset(1, 1, (0, 0.8), 0.6 + 0.4 * eio(t / d), glow=1)
    rise = eio(seg(t, 0.1, d)); street_folk(T, rise, 'stare', (0, -18), spin=0.35)
    for i, ch in enumerate(TP):
        ch.root.rotation_euler.x = 0.25 * rise * math.sin(T * 0.9 + i); ch.root.rotation_euler.y = 0.2 * rise * math.sin(T * 0.7 + i * 2)
        ch.pose(up=0.7 * min(1, rise * 3), sL=0.35 + 0.15 * math.sin(T * 2 + i), sR=0.35 + 0.15 * math.sin(T * 2.3 + i), lL=0.25 * rise, lR=-0.2 * rise)
    bc = Vector((0, 35, 0)); dirm = (MP - bc).normalized(); W['beam'].location = bc + dirm * 58; W['beam'].rotation_euler = dirm.to_track_quat('Z', 'Y').to_euler()
    r_ = random.Random(9)
    for k_, o_ in enumerate(W['dust']):
        x0, y0, sp = r_.uniform(-5, 5), r_.uniform(28, 46), r_.uniform(1.5, 3.5); z_ = (r_.uniform(0, 14) + T * sp) % 14
        o_.location = (x0 + 0.4 * math.sin(T * 1.3 + k_), y0, z_)
    k = eio(t / d); shoot(Vector((lerp(2.5, 0.6, k), lerp(12, 15, k), lerp(0.9, 5.5, k))), Vector((0, 34, lerp(6, 16, k))), 21, roll=0.24 * k, shake=0.002, t=T)
def s06(t, d, T):   # GRAN at her window, shutters half shut: "Don't look at it! It takes whoever it sees!"
    night(); moon_at((300, 380, 160)); mset(1, 1, (0.6, 0.3), 0.6)
    shutters(W, 'nh', 0.55 - 0.1 * math.sin(T * 10) ** 2)
    GR.place(-2.75, -15.75, 0.55, yaw_to(0, 1), 0.86); GR.pose(up=0.1, aL=0.9, aR=0.9, lean=0.15); act(GR, 'gran', T, 'gran', seed=4, blink=False, look=dart(T, 2, 10))
    gp = head(GR); k = eio(t / d); tt = WT('takes', L(6)) - (L(6) - 0.1); sz = eout(seg(t, tt - 0.05, tt + 0.12)); CAN.location = gp + Vector((1.05, 0.55, -1.75)); CANL.data.energy = 18 * (0.8 + 0.2 * math.sin(T * 21) * math.sin(T * 6.1))
    shoot(gp + Vector((0.5, 3.6 - 0.7 * k, 0.1)), gp + Vector((0, 0, 0.1)), 30 + 18 * sz, fstop=3.2, focus=gp, shake=0.0035 + 0.006 * sz, t=T); key(gp + Vector((2.5, 3, 1.2)), gp, 260 * (0.8 + 0.2 * math.sin(T * 23) * math.sin(T * 7.3)), (1.0, 0.72, 0.45))
def s07(t, d, T):   # from the doorway: Noob grabs Mia from behind, hands over her eyes, dragging her in while she starts to float up
    night(); moon_at((-10, 470, 175)); mset(1, 1, (0.0, 0.6), 0.75, glow=1)
    k = eio(seg(t, 0.3, d)); y = lerp(-2.6, -9.5, k); lift = 1.0 * eout(seg(t, 0.0, 0.5)) * (1 - 0.7 * k) + 0.12 * math.sin(T * 5)
    MI.place(0.0, y, lift, yaw_to(0, -1), KM); MI.pose(sL=0.55, sR=0.55, up=0.35, lL=0.3 + 0.2 * math.sin(T * 6), lR=-0.25 + 0.2 * math.sin(T * 6 + 1), bob=0.0)
    MI.face('lily_scared', None, False, (0, -8))
    N.place(-0.85, y + 0.95, 0, yaw_to(0.25, -1), KS); N.pose(aL=0.75, aR=1.6, sL=0.05, sR=0.3, up=0.15, lean=-0.16, lL=0.35 * math.sin(T * 11), lR=-0.35 * math.sin(T * 11))
    act(N, 'scared', T, None, blink=False, look=(0, -12))
    np_ = head(N); shoot(Vector((lerp(-3.0, -2.2, k), y - 4.4, 1.6)), Vector((-0.3, y + 0.6, 3.5)), 22, roll=0.04 * math.sin(T * 3), shake=0.006, t=T); key(np_ + Vector((1.5, -4, 1.5)), np_, 380)
def s08(t, d, T):   # MORNING: everyone is back, facing away... then only their HEADS swivel all the way round, with the moon's grin
    day(); moon_at((-60, 520, 260)); mset(0, 0, (0, 0), 0.8, sac=0.0)
    street_folk(T, 0.0, 'kid1', (0, 0))
    for i, ch in enumerate(TP):
        t0_ = 0.5 * d + i * 0.07; tn = eout(seg(t, t0_, t0_ + 0.3)); ch.root.rotation_euler.z = yaw_to(0, 1)
        ch.pose(yaw=math.pi * 0.97 * tn, up=0.05); ch.face('widegrin' if tn > 0.5 else 'kid1', None, False, (0, 0))
    k = eio(t / d); cz = eout(seg(t, 0.5 * d, 0.5 * d + 0.16)); shoot(Vector((0.4, lerp(10, 15, k), 3.2)), Vector((0, 36, 3.6)), lerp(30, 35, k) + 16 * cz, shake=0.0015 + 0.006 * cz * (1 - seg(t, 0.5 * d + 0.2, 0.5 * d + 0.8)), t=T)
def s09(t, d, T):   # "And my sister keeps asking me to look up": Mia turns, the moon's grin on her face; tilt up to the moon -> loop
    day() if t < 0.5 * d else night(); MI.place(0.6, 6.0, 0, yaw_to(-0.2, -1), KM); tilt = eout(seg(t, 0.55 * d, 0.55 * d + 0.4))
    MI.pose(aR=2.8 if t > 0.25 * d else 0.4, up=0.2); MI.face('miamoon' if t > 0.15 * d else 'lily', None, False, (0, -6))
    moon_at((-10, 470, 175) if t >= 0.5 * d else (-60, 520, 260), near=0.55 if t >= 0.5 * d else None); o = snap(t, 0.85 * d, 0.12); mset(o, o, (0, 0.6 * o), 0.0, glow=o)
    mp = head(MI); bpy.context.view_layer.update(); mo_ = MOON.root.matrix_world.translation.copy()
    shoot(mp + Vector((0.3, -3.2, 0.1 - 0.6 * tilt)), Vector(lerp(mp, mo_, tilt)), 26 - 4 * tilt + 7 * o, shake=0.002 + 0.008 * o * (1 - seg(t, 0.85 * d + 0.15, d)), t=T)
    key(mp + Vector((-2, -3, 1.5)), mp, 0 if t < 0.5 * d else 340, (0.75, 0.85, 1.0))
NAMES = None
SH_ = [(0.0, c00), (WT('and', L(1) + 0.5) - 0.05, s01b), (L(2) - 0.1, s02), (L(3) - 0.1, s03), (L(4) - 0.1, s04a), (WT('and', L(4) + 0.3) - 0.05, s04b),
       (L(5) - 0.1, s05), (L(6) - 0.1, s06), (L(7) - 0.1, s07), (L(8) - 0.1, s08), (L(9) - 0.1, s09)]
SHOTS = SH_; FB = [round(s * FPS) for s, _ in SHOTS] + [round(END * FPS)]
LAST = [-1]
def apply(f):
    i = max(j for j in range(len(SHOTS)) if FB[j] <= f); T = f / FPS; s0 = FB[i] / FPS; d = (FB[i + 1] - FB[i]) / FPS
    if LAST[0] != i: park(); LAST[0] = i
    CURT[0] = T; MOON.cloud_k = 1.0; SHOTS[i][1](T - s0, d, T)
if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'stills'
    if mode != 'stills' or not os.environ.get('NOCUTS'): json.dump({'names': [s[1].__name__ for s in SHOTS], 'fb': FB, 'end': END}, open(P + '/build/cuts.json', 'w'))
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
