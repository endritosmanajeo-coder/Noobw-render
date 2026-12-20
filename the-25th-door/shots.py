# THE 25TH DOOR — "Every advent calendar has 24 doors. Ours had 25." (Noob W, Blender studio). 2026-12-20, for Dec 21.
# 18 shots, every shot moves twice, a transition on every cut (in-camera here + fx.py), camera in every space:
# floor (worm's eye), ceiling (drone), inside the calendar (door POV), through the door (fly-through), the photo (zoom-through),
# the cardboard world inside door 25, and the giant pull-back (Noob's house is behind door 21 of someone else's calendar).
import sys, json, math, random, time, os; sys.path.insert(0, '/home/claude/bl')
from studio import *; import studio
from advent import *
from mailtown import set_windows, htext, HAND
from lipsync import letters_to_shapes
import wardrobe as WD_
from wardrobe import pattern_mat as PM_
import soundfile as sf
P = '/home/claude/p19'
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
        while t_ < 80:
            ev.append(t_)
            if r_.random() < 0.22: ev.append(t_ + 0.28)
            t_ += r_.uniform(1.6, 4.4)
        _BL[seed] = ev
    return any(0 <= T - e < 0.1 for e in _BL[seed])
def act(ch, kind, T, who=None, look=(0, 0), blink=True, seed=0): ch.face(kind, mouth(who, T) if who else None, blinking(T, seed) if blink else False, look)
def dart(T, seed=0, amp=18): return (amp if int(T * 2.6 + seed) % 2 else -amp, 0)

t0 = time.time(); SC = reset_scene((540, 960), 4); _c = SC.cycles; _c.max_bounces = 3; _c.diffuse_bounces = 1; _c.glossy_bounces = 1; _c.transparent_max_bounces = 6; _c.use_light_tree = True; _c.use_adaptive_sampling = False; _c.denoising_prefilter = 'FAST'
SC.view_settings.view_transform = 'AgX'
try: SC.view_settings.look = 'AgX - Punchy'
except Exception: pass
WRLD, WBG = sky_world(0.1, 9, 200); RAMP = [n for n in WRLD.node_tree.nodes if n.type == 'VALTORGB'][0].color_ramp.elements
RAMP[0].color = (0.02, 0.02, 0.04, 1); RAMP[1].color = (0.0, 0.0, 0.01, 1); WBG.inputs['Strength'].default_value = 0.05
rng = random.Random(7); W = build_livingroom(rng); build_cardboard(W); build_giant(W)
CAL = W['cal']; CAL2 = W['cal2']; GCAL = W['gcal']
EYE = CalEye('eye1', 1.12); FING = Fingers('fg', 4, 3, 0.55, 0.07); FING2 = Fingers('fg2', 3, 3, 0.55, 0.07)
KEY = light('AREA', (0, 0, -50), 0, (1.0, 0.85, 0.7), 2.5, name='key'); FLASH = light('SPOT', (0, 0, -50), 0, (1.0, 0.93, 0.8), 0.1, name='flash'); FLASH.data.spot_size = 0.75; FLASH.data.spot_blend = 0.4
for l_ in (KEY,):
    for a_v in ('visible_camera', 'visible_glossy', 'visible_transmission'):
        try: setattr(l_, a_v, False)
        except Exception: pass
CAST = dict(noobw=dict(shirt='#0d69ac', pants='#4b974b', logo='W', phones=True, face='smile'),
            pip=dict(skin='#ffcc99', shirt='#58b368', pants='#58b368', arms='shirt', hair='glb:messy', hairc='#6b3e26', glasses=True, face='kid1'))
C = {k: Char(k, v) for k, v in CAST.items()}; N, PI = C['noobw'], C['pip']
_dino = PM_('dots', '#58b368', '#7fd18b')
WD_.dress(PI, top=_dino, bottom=_dino, arms=_dino, spikes='#f39c12', slippers=('plain', '#3f8f4f'), cuffs='#f4f1ea')
FL = obj('flashlight', cyl_mesh(0.13, 0.65, 14), (0, -0.05, -1.75), (math.pi / 2, 0, 0), N.sh['R'], mat('#2b2b30', 0.4, metal=0.6))
obj('flashlens', cyl_mesh(0.15, 0.05, 14), (0, -0.4, -1.75), (math.pi / 2, 0, 0), N.sh['R'], mat('#fff4d6', 0.2, emit=6.0))
PHOTO, PHT = img_plane('polaroid', bimg('polaroid', polaroid_img()), 0.85, 1.02, (0, -900, 0))
NOTE = htext('notetxt', '', (1.28, 13.18, 1.64), 0.25, mat('#2a1f1a', 0.6), None, (0, 0, 0.12), HAND)
NOTE_FULL = 'one door a day.\nNEVER open 25.'
SLIP = part('lost_slipper', (0.55, 0.72, 0.22), (-0.6, 2.4, 1.72), PM_('plain', '#3f8f4f'), None, bev=0.1, seg=3)
HOLE_GLOW = mat('#ffd9a0', 0.5, emit=5.0); HOLE_DARK = CAL['holes']['25'].material_slots[0].material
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
def room(lights=1.0, exposure=0.5, haze=0.0):
    SC.view_settings.exposure = exposure; T = CURT[0]
    W['lamp'].data.energy = 160 * lights; W['moonL'].data.energy = 320; W['fireL'].data.energy = 380 * (0.85 + 0.15 * math.sin(T * 17) * math.sin(T * 5.3)) * max(0.35, lights)
    for i, l in enumerate(W['treeL']): l.data.energy = 70 * (0.75 + 0.25 * math.sin(T * 3 + i * 2))
    for i, f in enumerate(W['fire']): f.scale = (1, 1, 0.85 + 0.2 * math.sin(T * (11 + i * 3) + i))
    FMR.inputs['From Min'].default_value = 8; FMR.inputs['From Max'].default_value = 60; FMU.inputs[1].default_value = 0.2 * haze; FEM.inputs['Color'].default_value = (0.04, 0.03, 0.05, 1)
    W['cbL'].data.energy = 0; W['cbFill'].data.energy = 0; W['gL'].data.energy = 0
def cardboard(exposure=0.4):
    SC.view_settings.exposure = exposure; W['lamp'].data.energy = 0; W['moonL'].data.energy = 0; W['fireL'].data.energy = 0
    for l in W['treeL']: l.data.energy = 0
    W['cbL'].data.energy = 9000; W['cbFill'].data.energy = 1500; W['gL'].data.energy = 0
    FMR.inputs['From Min'].default_value = 20; FMR.inputs['From Max'].default_value = 90; FMU.inputs[1].default_value = 0.35; FEM.inputs['Color'].default_value = (0.08, 0.06, 0.05, 1)
def giant(exposure=0.5):
    SC.view_settings.exposure = exposure; W['lamp'].data.energy = 0; W['moonL'].data.energy = 0; W['fireL'].data.energy = 0
    for l in W['treeL']: l.data.energy = 0
    W['cbL'].data.energy = 0; W['cbFill'].data.energy = 0; W['gL'].data.energy = 2.5e5; set_windows({'winmat': W['ghouse_win']}, 3.0)
    FMR.inputs['From Min'].default_value = 60; FMR.inputs['From Max'].default_value = 900; FMU.inputs[1].default_value = 0.4; FEM.inputs['Color'].default_value = (0.05, 0.04, 0.06, 1)
def key(pos, look, e=500, col=(1.0, 0.85, 0.7)):
    KEY.location = pos; KEY.data.energy = e; KEY.data.color = col; d_ = Vector(look) - Vector(pos); KEY.rotation_euler = d_.to_track_quat('-Z', 'Y').to_euler()
def flash(pos, look, e=900):
    FLASH.location = pos; FLASH.data.energy = e; d_ = Vector(look) - Vector(pos); FLASH.rotation_euler = d_.to_track_quat('-Z', 'Y').to_euler()
KS = 0.8; KM = 0.6
def yaw_to(dx, dy): return math.atan2(dx, -dy)
def head(ch): bpy.context.view_layer.update(); return ch.head.matrix_world.translation.copy()
def wpos(o, off=(0, 0, 0)): bpy.context.view_layer.update(); return o.matrix_world @ Vector(off)
def shoot(pos, look, lens, **kw): cam_set(cam, pos, look, lens, **kw)
def snap(t, at, dur=0.12): return eout(seg(t, at, at + dur))
def door(cal, num, k): cal['doors'][num].rotation_euler.z = -1.95 * k
def topdoor(cal, k, bulge=0.0, breathe=0.0):
    cal['top'].rotation_euler.z = -1.75 * k; b = bulge + breathe; cal['top_panel'].scale = (1 + 0.25 * b, 1 + 4.0 * b, 1 + 0.25 * b)
TOPC = lambda: wpos(CAL['root'], (0, -0.62, CAL['topz']))                     # world centre of door 25
def park():
    park_all(); KEY.data.energy = 0; FLASH.data.energy = 0; FING.hide(); FING2.hide(); EYE.obj.location = (0, -900, 0); PHOTO.location = (0, -900, 0)
    W['tooth'].location = (0, -900, 0); W['key'].location = (0, -900, 0); W['ghand'].hide(); W['gthumb'].hide(); W['geye'].obj.location = (0, -900, 0)
    for c_ in (CAL, CAL2, GCAL):
        for n_ in c_['doors']: door(c_, n_, 0.0)
        topdoor(c_, 0.0)
    NOTE.data.body = NOTE_FULL; SLIP.location = (0, -900, 0); W['blanket'].scale = (1, 1, 1); CAL['holes']['25'].material_slots[0].material = HOLE_DARK
    for o in D.objects:
        if o.name.startswith('tape'): o.scale = (1, 1, 1)
def eye_in(cal, k_open, o, look=(0, 0), size_obj=EYE):
    """creature eye in the gap of the big door"""
    c_ = wpos(cal['root'], (0, -0.6, cal['topz'])); s_ = cal['root'].scale[0]; size_obj.obj.location = c_ + Vector((0.22 * s_, -0.015 * s_, 0)); size_obj.obj.rotation_euler = (0, 0, 0)
    size_obj.set(o, look)
def fingers_out(cal, F, out, curl, T, side=1, wig=1.0):
    s_ = cal['root'].scale[0]; base = wpos(cal['root'], (side * 0.55, -0.75, cal['topz'] + 0.45)); F.pose(base, 0.32 * s_, out, curl, wig, T, aim=(side * 0.35, -1.0, 0.55))
    for (b, js) in F.f: b.scale = (s_, s_, s_ * max(0.001, out))

# ---------------------------------------------------------------- shots
def c00(t, d, T):   # HOOK: Noob faces us in the dark living room; behind him door 25: fingers curl out, an eye SNAPS open; dolly-zoom
    room(0.55, 0.85); o = snap(t, 0.35); topdoor(CAL, 0.3 + 0.45 * o, 0.12); eye_in(CAL, 0.3, o, (0.2, 0.3) if t < 0.8 else (0.35 * math.sin(T * 3), 0.25))
    fingers_out(CAL, FING, 0.25 + 0.75 * eout(seg(t, 0.0, 0.5)), 0.4 + 0.5 * eio(seg(t, 0.3, 1.3)), T, 1, 1.0)
    N.place(0.9, 9.7, 0, yaw_to(0.35, -1), KS); turn = eio(seg(t, 0.8, 1.8))
    N.pose(aR=0.9, sR=0.15, aL=0.15, up=0.15 + 0.2 * turn, yaw=-0.6 * turn, lean=-0.05); act(N, 'scared' if t > 0.4 else 'worried', T, None, blink=False, look=lerp((0, 0), (18, -16), turn) if t > 0.4 else dart(T, 0, 16))
    hp = head(N); tc = TOPC(); dz = 1.0 + 0.45 * eio(seg(t, 0.45, d))
    C_ = hp + Quaternion((0, 0, 1), -0.2 * eio(seg(t, 0.3, d))) @ Vector((-1.9, -8.6, -0.8)) * dz; dv = (tc - C_).normalized() * 0.58 + (hp - C_).normalized() * 0.42
    pk = 0.6 * snap(t, 0.35, 0.18) * (1 - seg(t, 0.6, 1.2)); shoot(C_, C_ + dv * 10, (30 + 5 * pk) * dz, shake=0.003 + 0.01 * pk, t=T)
    key(hp + Vector((-1.5, -3, 1.2)), hp, 650, (1.0, 0.8, 0.6)); flash(wpos(FL, (0, -0.5, 0)), tc, 700)
def s01(t, d, T):   # "Ours had twenty-five": CRASH ZOOM into the gap of door 25 -> the eye fills the frame -> into the pupil
    room(0.5, 0.75); topdoor(CAL, 0.72, 0.14, 0.03 * math.sin(T * 5)); eye_in(CAL, 0.3, 1.0, (0.0, 0.0)); fingers_out(CAL, FING, 1.0, 0.9, T, 1, 1.0)
    tc = TOPC(); cz = eout(seg(t, 0.0, 0.35)); inn = ein(seg(t, d - 0.45, d))
    shoot(tc + Vector((0.9 - 0.55 * cz, lerp(-4.5, -1.6, cz) + 1.2 * inn, -0.4 + 0.3 * cz)), tc + Vector((0.24, 0, 0.0)), lerp(26, 45, cz) + 60 * inn, shake=0.002 + 0.01 * (1 - seg(t, 0, 0.5)), t=T)
    flash(tc + Vector((0.6, -3.5, -1.0)), tc, 800)
def s02(t, d, T):   # the note: top-down DRONE over the cabinet, handwriting writes itself, the camera spins down onto it
    room(0.6, 0.7); n_ = int(len(NOTE_FULL) * clamp((t - 0.15) / (d * 0.75))); NOTE.data.body = NOTE_FULL[:max(1, n_)]
    nc = Vector((2.0, 12.75, 1.62)); k = eio(t / d); r_ = lerp(0.9, -0.15, k)
    shoot(nc + Vector((0.25 * math.sin(r_), -0.25 * math.cos(r_), lerp(3.2, 1.7, k))), nc + Vector((0, 0.02, 0)), 30, roll=lerp(0.9, 0.12, k), shake=0.0015, t=T)
    flash(nc + Vector((-1.0, -2.0, 2.5)), nc, 600)
def s03(t, d, T):   # INSIDE THE CALENDAR: looking out through door 5 at Pip: "Noob! Door five has a tooth in it!"
    room(0.6, 0.75); door(CAL, 5, 1.0); hp5 = wpos(CAL['holes'][5])
    PI.place(hp5.x - 0.1, hp5.y - 1.7, 0, yaw_to(0, 1), KM); PI.pose(aR=2.0 + 0.1 * math.sin(T * 9), aL=0.4, up=0.35, bob=0.05 * abs(math.sin(T * 7))); act(PI, 'kid1', T, 'pip', seed=3, look=(0, 6))
    W['tooth'].location = wpos(PI.sh['R'], (0, -0.1, -1.95)); W['tooth'].scale = (1.6, 1.3, 2.2)
    k = eio(t / d); shoot(hp5 + Vector((0.05, -0.06, 0.0)), head(PI) + Vector((0, 0, -0.15 * k)), lerp(17, 21, k), roll=lerp(-0.08, 0.05, k), shake=0.002, t=T)
    key(head(PI) + Vector((-1.2, -2, 0.8)), head(PI), 380, (1.0, 0.82, 0.62))
def s03b(t, d, T):  # Noob, disgusted (comedy), the tooth held up big in the foreground; rack focus from tooth to Noob
    room(0.6, 0.75); door(CAL, 5, 1.0)
    N.place(1.4, 10.2, 0, yaw_to(-0.5, -1), KS); N.pose(lean=-0.15, up=0.1, aL=0.5, sL=0.4); act(N, 'shocked', T, None, seed=1, look=(-10, 0))
    PI.place(-0.4, 10.6, 0, yaw_to(0.8, -0.6), KM); PI.pose(aR=1.7, up=0.2); act(PI, 'grin', T, None, seed=3)
    tp = head(N) + Vector((-0.9, -1.6, -0.35)); W['tooth'].location = tp; hp = head(N); k = eio(t / d)
    C_ = hp + Vector((-1.6 + 0.6 * k, -3.6, -0.3)); foc = tp if t < 0.3 * d else hp
    shoot(C_, hp + Vector((-0.3, 0, -0.2)), 30, fstop=1.8, focus=foc, shake=0.003, t=T); key(hp + Vector((1.5, -3, 1.0)), hp, 420)
def s04a(t, d, T):  # "Door twelve had a key": macro slider along the calendar; door 12 swings open, a gold key glints
    room(0.55, 0.75); kk = eout(seg(t, 0.1, 0.5)); door(CAL, 12, kk); dc = wpos(CAL['holes'][12])
    W['key'].location = dc + Vector((0.0, -0.08, 0.0)); W['key'].rotation_euler = (0, 0.3 * math.sin(T * 4), 0.4)
    k = eio(t / d); shoot(dc + Vector((lerp(1.3, 0.4, k), -1.2, lerp(0.5, 0.1, k))), dc + Vector((0, 0.1, 0)), 40, shake=0.0015, t=T)
    flash(dc + Vector((-0.8, -2.0, 0.6)), dc, 450)
def s04b(t, d, T):  # "Door eighteen had a photo of us...": Pip holds up the polaroid; SNAP ZOOM into the photo (zoom-through)
    room(0.55, 0.75); door(CAL, 18, 1.0)
    PI.place(0.6, 9.6, 0, yaw_to(-0.2, -1), KM); PI.pose(aR=1.55, aL=1.55, sL=0.2, sR=0.2, up=0.1); act(PI, 'scared', T, None, seed=3, look=(0, 10))
    hp = head(PI); pp = hp + Vector((0.0, -1.1, -0.25)); PHOTO.location = pp; PHOTO.rotation_euler = (0, 0.05 * math.sin(T * 2), 0)
    zi = ein(seg(t, 0.55 * d, d)); k = eio(t / d)
    shoot(pp + Vector((0.4 - 0.4 * zi, lerp(-3.4, -2.4, k) + 2.0 * zi, 0.45 - 0.45 * zi)), pp + Vector((0, 0, 0.1 - 0.1 * zi)), lerp(28, 34, k) + 40 * zi, shake=0.002, t=T)
    key(pp + Vector((0.8, -2.5, 1.2)), pp, 450, (0.9, 0.95, 1.0))
def s04c(t, d, T):  # "...Sleeping.": the REAL shot from the ceiling: the two asleep on the sofa, fingers reaching from the calendar
    room(0.35, 0.6); N.place(0.5, 2.7, -0.3, yaw_to(0, 1), KS); N.pose(up=-0.35, tilt=0.25, aL=0.2, aR=0.2, lL=1.4, lR=1.4, lean=-0.25); N.face('sleep')
    PI.place(-1.3, 2.6, 0.05, yaw_to(0, 1), KM); PI.pose(up=-0.3, tilt=-0.3, lL=1.4, lR=1.4, lean=-0.2); PI.face('sleep')
    topdoor(CAL, 0.3, 0.15); fingers_out(CAL, FING, 1.0, 0.5, T, 1, 0.6); FING.root.location = Vector((0.4, 6.0, 3.2)); FING.root.rotation_euler = (math.pi * 0.55, 0, math.pi)
    FING.root.location = Vector((-0.4, 4.6, 2.9)); FING.root.rotation_euler = (math.radians(115), 0, math.pi)
    k = eio(t / d); c_ = Vector((-0.4, 3.3, 1.3)); shoot(c_ + Vector((0.0, 0.1, lerp(7.2, 6.2, k))), c_, 22, roll=lerp(0.0, 0.25, k), shake=0.001, t=T)
    key(c_ + Vector((2, -2, 4)), c_, 250, (0.6, 0.7, 1.0))
def tl(t, d, T, b, cpos, lens, roll=0.0):
    room(0.4, 0.65); topdoor(CAL, 0.0, b, 0.03 * math.sin(T * 6)); tc = TOPC()
    for o in D.objects:
        if o.name.startswith('tape'): o.scale = (1, 1 + 6 * b, 1)
    k = eio(t / d); shoot(cpos(k), tc + Vector((0, 0, -0.2)), lens, roll=roll, shake=0.002 + 0.004 * b, t=T); key(tc + Vector((1.5, -3, -1)), tc, 300, (0.7, 0.8, 1.0))
def s05a(t, d, T): tl(t, d, T, 0.06, lambda k: Vector((lerp(-1.5, -1.0, k), lerp(5.0, 6.5, k), 0.35)), 18)                                    # worm's eye from the floor
def s05b(t, d, T): tl(t, d, T, 0.13, lambda k: Vector((lerp(2.4, 1.8, k), lerp(3.2, 4.4, k), 3.1)), 26, 0.05)                               # over the sofa back
def s05c(t, d, T):
    tl(t, d, T, 0.24, lambda k: Vector((lerp(0.9, 0.5, k), lerp(9.8, 10.8, k), lerp(5.6, 6.3, k))), 24, -0.06)                              # close, low: it's bulging
    fingers_out(CAL, FING2, 0.5 + 0.5 * eio(t / d), 0.6, T, -1, 1.2)
def s06(t, d, T):   # Pip, ear to the calendar: "Noob... it's whispering my name." ORBIT round him, the door breathing above
    room(0.4, 0.7); topdoor(CAL, 0.0, 0.24, 0.05 * math.sin(T * 4.2))
    PI.place(-0.9, 12.35, 0, yaw_to(-0.2, -1), KM); PI.pose(tilt=0.45, up=0.15, aL=1.7, sL=0.3); act(PI, 'scared', T, 'pip', seed=3, look=(-12, 6), blink=False)
    hp = head(PI); k = eio(t / d); th = lerp(-0.9, 0.7, k)
    shoot(hp + Quaternion((0, 0, 1), th) @ Vector((0.0, -2.6, 0.15)), hp + Vector((0, 0.2, 0.1)), 30, fstop=2.2, focus=hp, shake=0.002, t=T); key(hp + Vector((-1.5, -2, 1)), hp, 380, (0.7, 0.8, 1.0))
def s07a(t, d, T):  # "Tonight, I woke up.": Noob's eyes SNAP open on the sofa (handheld ECU)
    room(0.25, 0.6); N.place(0.5, 2.7, -0.3, yaw_to(0, 1), KS); N.pose(up=-0.2 + 0.3 * snap(t, 0.2, 0.2), lL=1.4, lR=1.4, lean=-0.25); N.face('sleep' if t < 0.2 else 'shocked')
    hp = head(N); k = eio(t / d); shoot(hp + Vector((0.5, 2.6 - 0.4 * k, 0.4)), hp, 30 + 8 * snap(t, 0.2, 0.15), shake=0.006, t=T); key(hp + Vector((1.2, 2.0, 1.2)), hp, 300, (0.7, 0.8, 1.0))
def s07b(t, d, T):  # "Pip was gone.": WHIP to the empty spot: the blanket flat, one dino slipper left behind (top-down)
    room(0.25, 0.6); W['blanket'].scale = (1, 1, 0.45); SLIP.location = (-0.6, 2.4, 1.72); SLIP.rotation_euler = (0, 0, 0.6)
    k = eio(t / d); c_ = Vector((-0.9, 2.3, 1.6)); shoot(c_ + Vector((0.2, -0.6, lerp(3.6, 2.6, k))), c_, 26, roll=lerp(-0.4, 0.0, eout(t / d)), shake=0.004, t=T); key(c_ + Vector((1, -2, 3)), c_, 250, (0.7, 0.8, 1.0))
def s07c(t, d, T):  # "And door twenty-five was open.": worm's eye from the floor, then FLY THROUGH the open door into the light
    room(0.25, 0.65); topdoor(CAL, 0.85, 0.24); tc = TOPC(); EYE.obj.location = (0, -900, 0); CAL['holes']['25'].material_slots[0].material = HOLE_GLOW
    for o in D.objects:
        if o.name.startswith('tape'): o.scale = (0.001, 0.001, 0.001)
    k = eio(seg(t, 0.0, 0.55 * d)); f = ein(seg(t, 0.45 * d, d))
    p0 = Vector((0.3, 6.5, 0.3)); p1 = tc + Vector((0.0, -3.2, -1.2)); p2 = tc + Vector((0.05, 1.5, 0.0))
    pos = Vector(lerp(p0, p1, k)); pos = Vector(lerp(pos, p2, f)); shoot(pos, tc + Vector((0, 0.5, 0.0)), 22 + 8 * f, roll=0.15 * f, shake=0.003, t=T)
    key(tc + Vector((0, 1.0, 0)), tc + Vector((0, -2, 0)), 600 * (0.4 + f), (1.0, 0.85, 0.6))
def s08(t, d, T):   # "Inside was another calendar. With twenty-six doors.": the cardboard world, CRANE UP the giant calendar
    cardboard(0.45); N.place(200.0, 22.0, 0, yaw_to(0, 1), KS); N.pose(up=0.6, aL=0.2, aR=0.2); act(N, 'shocked', T, None, seed=1, look=(0, -18))
    topdoor(CAL2, 0.2, 0.05); k = eio(t / d); tcz = CAL2['topz'] * CAL2['root'].scale[0]
    shoot(Vector((lerp(203.0, 201.0, k), lerp(15.0, 12.0, k), lerp(1.2, 9.0, k))), Vector((200.0, 33.0, lerp(6.0, tcz, k))), lerp(20, 24, k), roll=lerp(-0.05, 0.03, k), shake=0.0015, t=T)
def s09(t, d, T):   # PIP in the doorway of door 26, high up: "Noob! Help me!" SNAP ZOOM
    cardboard(0.5); topdoor(CAL2, 0.9, 0.05); s_ = CAL2['root'].scale[0]; dc = wpos(CAL2['root'], (0, -0.6, CAL2['topz']))
    PI.place(dc.x + 0.2, dc.y - 0.6, dc.z - 0.6 * s_ + 0.15, yaw_to(0.1, -1), KM * 1.0); PI.pose(aL=2.6 + 0.3 * math.sin(T * 9), aR=2.4 + 0.3 * math.sin(T * 9 + 1), up=0.2)
    act(PI, 'scared', T, 'pip', seed=3, look=(0, -10), blink=False); hp = head(PI); sz = snap(t, 0.15, 0.15)
    shoot(hp + Vector((0.8, -11.0 + 3.5 * sz, -1.6 + 0.6 * sz)), hp + Vector((0, 0, -0.6)), 24 + 9 * sz, shake=0.003 + 0.006 * sz, t=T); key(hp + Vector((-2, -4, 2)), hp, 700, (0.9, 0.85, 1.0))
def s10(t, d, T):   # "And today, someone is opening door twenty-one.": Noob's house at night -> PULL BACK through the frame of door 21
    giant(0.55); door(GCAL, 21, eout(seg(t, 0.0, 0.6)) * 0.9); S = GCAL['root'].scale[0]; ctr = W['g21']
    tab = wpos(GCAL['doors'][21], (0.68, -0.06, 0.0))
    W['ghand'].pose(tab + Vector((1.5 * S * 0.0, -6, 6)), 2.2, 1.0, 0.9, 0.3, T, aim=(0.6, -0.4, -0.7)); W['gthumb'].pose(tab + Vector((-2, -8, -4)), 1.0, 1.0, 0.6, 0.2, T, aim=(0.3, -0.5, 0.8))
    k = eio(seg(t, 0.25 * d, d)); o_ = snap(t, 0.86 * d, 0.12)
    W['geye'].obj.location = wpos(GCAL['root'], (0, -0.64, GCAL['topz'])); W['geye'].set(o_, (0.0, 0.25)); topdoor(GCAL, 0.35 * o_ + 0.05, 0.0)
    pos = ctr + Vector((lerp(3.0, -40.0, k), lerp(-40.0, -560.0, k), lerp(-4.0, 60.0, k))); look = ctr + Vector((0, 0, lerp(-4.0, 70.0, k)))
    shoot(pos, look, lerp(28, 22, k), roll=lerp(0.0, -0.06, k), shake=0.0015, t=T)

SH_ = [(0.0, c00), (WT(('ours', 'hours'), L(1) + 1.0, L(1) + 2.6) - 0.05, s01), (L(2) - 0.1, s02), (L(3) - 0.1, s03), (WT('tooth', L(3), LE(3) - 0.6) - 0.05, s03b),
       (L(4) - 0.1, s04a), (WT(('eighteen', '18'), L(4) + 0.6, L(4) + 1.4) - 0.05, s04b), (WT('sleeping', L(4) + 1.5, LE(4) - 0.7) - 0.1, s04c),
       (L(5) - 0.1, s05a), (L(5) + (LE(5) - L(5)) / 3, s05b), (L(5) + 2 * (LE(5) - L(5)) / 3, s05c), (L(6) - 0.1, s06),
       (L(7) - 0.1, s07a), (WT(('pip', 'pip.', 'pips', 'pipp'), L(7) + 0.4, L(7) + 1.2) - 0.05, s07b), (WT('and', L(7) + 1.5, L(7) + 2.2) - 0.05, s07c),
       (L(8) - 0.1, s08), (L(9) - 0.1, s09), (L(10) - 0.1, s10)]
SHOTS = SH_; FB = [round(s * FPS) for s, _ in SHOTS] + [round(END * FPS)]
assert all(FB[i] < FB[i + 1] for i in range(len(FB) - 1)), FB
LAST = [-1]
def apply(f):
    i = max(j for j in range(len(SHOTS)) if FB[j] <= f); T = f / FPS; s0 = FB[i] / FPS; d = (FB[i + 1] - FB[i]) / FPS
    if LAST[0] != i: park(); LAST[0] = i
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
