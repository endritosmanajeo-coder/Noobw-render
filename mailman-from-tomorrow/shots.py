# THE MAILMAN FROM TOMORROW — "In this town, the mail comes from tomorrow" (Noob W, Blender studio). 2026-12-15
import sys, json, math, random, time, re; sys.path.insert(0, '/home/claude/bl')
from studio import *; import studio
from mailtown import *
from icelake import scarf
from snowtown import Snow
from lipsync import letters_to_shapes
import soundfile as sf
P = '/home/claude/p16'
TM = json.load(open(P + '/build/timing.json')); LN = TM['lines']; END = TM['end']
def L(i): return LN[f'{i:02d}'][0]
def LE(i): return LN[f'{i:02d}'][1]
a_, sr_ = sf.read(P + '/build/voice.wav'); hop = sr_ / FPS; nF = int(len(a_) / hop) + 2
rms = np.array([np.sqrt(np.mean(a_[int(i * hop):int((i + 1) * hop)] ** 2)) if int(i * hop) < len(a_) else 0 for i in range(nF)])
EN = np.clip(rms / (np.percentile(rms[rms > 0], 90) + 1e-9), 0, 1.5); MOUTH = {}
for w, t0, t1, who in TM['words']:
    sq = letters_to_shapes(w); f0 = int(t0 * FPS); f1 = max(f0 + 1, int(t1 * FPS)); tr = MOUTH.setdefault(who, {})
    for f in range(f0, f1):
        sh = sq[min(len(sq) - 1, int((f - f0) / max(1, f1 - f0) * len(sq)))]
        if sh in 'DCE' and EN[min(f, nF - 1)] < 0.25: sh = 'B'
        tr[f] = sh
def mouth(who, T): return MOUTH.get(who, {}).get(int(T * FPS))
def energy(T): return float(EN[min(int(T * FPS), nF - 1)])
def blinking(T, seed): per = 2.6 + (seed % 5) * 0.41; return ((T + seed * 0.77) % per) < 0.1
def act(ch, kind, T, who=None, look=(0, 0), blink=True, seed=0): ch.face(kind, mouth(who, T) if who else None, blinking(T, seed) if blink else False, look)
def dart(T, seed=0, amp=18): return (amp if int(T * 2.6 + seed) % 2 else -amp, 0)
t0 = time.time(); SC = reset_scene((540, 960), 4); _c = SC.cycles; _c.max_bounces = 3; _c.diffuse_bounces = 1; _c.glossy_bounces = 1; _c.transparent_max_bounces = 6; _c.use_light_tree = True; _c.use_adaptive_sampling = False; _c.denoising_prefilter = 'FAST'
WRLD, WBG = sky_world(0.4, 9, 200); SUN = sun(2.2, 9, 200, (1.0, 0.72, 0.55), 3.0); RAMP = [n for n in WRLD.node_tree.nodes if n.type == 'VALTORGB'][0].color_ramp.elements
rng = random.Random(11); W = build_mailtown(rng); V = build_void(random.Random(5)); MM = Mailman()
FILL = light('AREA', (0, -40, 30), 0, (0.6, 0.65, 1.0), 30, name='fill'); KEY = light('AREA', (0, 0, -50), 0, (1.0, 0.85, 0.7), 3, name='key')
for l_ in (KEY, FILL, V['keyL']):
    for a_v in ('visible_camera', 'visible_glossy', 'visible_transmission'):
        try: setattr(l_, a_v, False)
        except Exception: pass
CAST = dict(noobw=dict(shirt='#0d69ac', pants='#4b974b', logo='W', phones=True, face='smile'),
            kai=dict(skin='#8d5524', shirt='#2e8b57', pants='#34495e', arms='shirt', face='smile'))
C = {k: Char(k, v) for k, v in CAST.items()}; N, KAI = C['noobw'], C['kai']
def beanie(ch, col='#c0262d'):
    M = mat(col, 0.95); obj(ch.name + '_bn', sphere_mesh(0.66, 24), (0, 0, 1.1), (0, 0, 0), ch.neck, M, scale=(1, 1, 0.75))
    obj(ch.name + '_bnr', torus_mesh(0.64, 0.13), (0, 0, 0.98), (0, 0, 0), ch.neck, mat('#9e1d23', 0.95)); obj(ch.name + '_pom', sphere_mesh(0.24, 14), (0, 0, 1.68), (0, 0, 0), ch.neck, mat('#f4f1ea', 0.98))
beanie(KAI); scarf(KAI, '#f1c40f', '#f4f1ea')
RM = mat('#c0262d', 0.9)
for sd in ('L', 'R'): part('kai_mit' + sd, (1.1, 1.1, 0.55), (0, 0, -1.72), RM, KAI.sh[sd], bev=0.15)
# props: envelope, the warning letter (in Noob's hands), the new letter on the desk, the blank letter + pen for the Mailman
ENV = envelope('env', (0, 0, -900), (0, 0, 0))
L1, L1T = letter('let1', '', (0, 0, -900), (0, 0, 0), size=(3.0, 2.6), ts=0.3)
L2, L2T = letter('let2', '', (0, 0, -900), (0, 0, 0), size=(3.2, 2.3), ts=0.42, date='Dec 27')
LB, _ = letter('letb', '', (0, 0, -900), (0, 0, 0), size=(2.4, 1.7), date='')
PEN = empty('pen', (0, 0, -900)); obj('pen_b', cyl_mesh(0.07, 1.6, 12), (0, 0, 0.8), (0, 0, 0), PEN, mat('#14161f', 0.3)); obj('pen_t', cone_mesh(0.07, 0.0, 0.25, 12), (0, 0, -0.1), (math.pi, 0, 0), PEN, mat('#c79b45', 0.3, metal=1.0))
BALL = obj('snowball', sphere_mesh(0.32, 14), (0, 0, -900), (0, 0, 0), None, mat('#f7fbff', 0.7))
cam = make_cam(); SNOW = Snow(1800, 0.06, (44, 52, 30))
def snow(T, dens=1.0): SNOW.update(cam, T, wind=(0.8, 0.3), fall=2.0, dens=dens, glow=0.4)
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
    if not m_.use_nodes or m_.name in ('flake',): continue
    nt_ = m_.node_tree; out_ = next((n for n in nt_.nodes if n.type == 'OUTPUT_MATERIAL'), None)
    if out_ is None or not out_.inputs['Surface'].is_linked: continue
    b_ = nt_.nodes.get('Principled BSDF')
    if b_ is not None and not b_.inputs['Emission Strength'].is_linked and b_.inputs['Emission Strength'].default_value > 1.5: continue
    src_ = out_.inputs['Surface'].links[0].from_socket; gn_ = nt_.nodes.new('ShaderNodeGroup'); gn_.node_tree = D.node_groups['FOG']
    nt_.links.new(src_, gn_.inputs[0]); nt_.links.new(gn_.outputs[0], out_.inputs['Surface'])
for m_ in D.materials: m_.cycles.emission_sampling = 'NONE'
print('built', round(time.time() - t0, 1), 'objects', len(D.objects), flush=True)
# ---------------- helpers ----------------
def mood(kind='dawn', T=0.0, lamps=1.0, porch=1.0, inside=False, flick=False):
    if kind == 'dawn':
        RAMP[0].color = (1.0, 0.66, 0.58, 1); RAMP[1].color = (0.3, 0.44, 0.8, 1); WBG.inputs['Strength'].default_value = 0.45
        SUN.data.energy = 2.4; SUN.data.color = (1.0, 0.74, 0.56); set_windows(W, 0.5); W['hallL'].data.color = (1.0, 0.9, 0.8); FILL.data.energy = 1500; FILL.data.color = (0.7, 0.75, 1.0)
        le = 0.0; pe = 0.0; W['hallL'].data.energy = 700 if inside else 0; W['moonIn'].data.energy = 0; SC.view_settings.exposure = 0.0
        FMR.inputs['From Min'].default_value = 30; FMR.inputs['From Max'].default_value = 220; FMU.inputs[1].default_value = 0.4; FEM.inputs['Color'].default_value = (1.0, 0.75, 0.68, 1)
    elif kind == 'night':
        RAMP[0].color = (0.05, 0.07, 0.16, 1); RAMP[1].color = (0.006, 0.008, 0.026, 1); WBG.inputs['Strength'].default_value = 0.12
        SUN.data.energy = 0.35; SUN.data.color = (0.55, 0.66, 1.0); set_windows(W, 2.5); FILL.data.energy = 350; FILL.data.color = (0.45, 0.55, 1.0)
        le = 700 * lamps; pe = 260 * porch; W['hallL'].data.energy = 160 if inside else 0; W['hallL'].data.color = (0.5, 0.6, 1.0); W['moonIn'].data.energy = 1800 if inside else 0; SC.view_settings.exposure = 0.55 if inside else 0.25
        FMR.inputs['From Min'].default_value = 25; FMR.inputs['From Max'].default_value = 200; FMU.inputs[1].default_value = 0.45; FEM.inputs['Color'].default_value = (0.03, 0.045, 0.1, 1)
    else:   # void
        RAMP[0].color = (0, 0, 0, 1); RAMP[1].color = (0, 0, 0, 1); WBG.inputs['Strength'].default_value = 0.0; SUN.data.energy = 0.0; set_windows(W, 0.0); FILL.data.energy = 0
        le = 0; pe = 0; W['hallL'].data.energy = 0; W['moonIn'].data.energy = 0; SC.view_settings.exposure = 0.3
        FMR.inputs['From Min'].default_value = 9; FMR.inputs['From Max'].default_value = 60; FMU.inputs[1].default_value = 0.9; FEM.inputs['Color'].default_value = (0.01, 0.015, 0.03, 1)
    if flick: le *= (0.15 if (int(T * 13) % 5 in (1, 3)) else 1.0)
    for l_ in W['lamps']: l_.data.energy = le
    W['porchL'].data.energy = pe; W['gapL'].data.energy = pe * 1.6; W['lanb'].scale = (1, 1, 1) if pe > 0 else (0.0, 0.0, 0.0)
    W['gapm'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 3.0 if pe > 0 else 0.0
    W['moon'].scale = (1, 1, 1) if kind == 'night' else (0, 0, 0); W['lampL'].data.energy = 0; W['deskL'].data.energy = 0
    V['keyL'].data.energy = 0; V['warm'].data.energy = 0; KEY.data.energy = 0
def key(pos, look, e=2500, col=(1.0, 0.85, 0.7)):
    KEY.location = pos; KEY.data.energy = e; KEY.data.color = col; d_ = Vector(look) - Vector(pos); KEY.rotation_euler = d_.to_track_quat('-Z', 'Y').to_euler()
KS = 0.8
def yaw_to(dx, dy): return math.atan2(dx, -dy)
def head(ch): bpy.context.view_layer.update(); return ch.head.matrix_world.translation.copy()
def slot():
    bpy.context.view_layer.update(); M = MM.head.matrix_world; return M @ Vector((0, -0.86, 1.3)), (M.to_3x3() @ Vector((0, -1, 0))).normalized()
def wpos(o, off=(0, 0, 0)): bpy.context.view_layer.update(); return o.matrix_world @ Vector(off)
def idle(ch, T, seed=0.0, **kw): ch.pose(bob=0.03 * math.sin(T * 2.2 + seed), **kw)
def door(a): W['door'].rotation_euler = (0, 0, a)
KNOCKS = []
def knock_shake(T):
    a = 0.0
    for kt in KNOCKS:
        dt = T - kt
        if 0 <= dt < 0.25: a += 0.012 * math.exp(-dt * 18) * math.sin(dt * 90)
    door(a); W['flap'].rotation_euler = (abs(a) * 25, 0, 0)
def write_on(tobj, full, words, T, sign_t=None):
    """reveal `full` word by word in sync with spoken `words` [(word, t0, t1)]"""
    toks = [m_ for m_ in re.finditer(r"\S+", full)]; n = 0; wi = 0
    norm = lambda x: re.sub(r"[^a-z']", '', x.lower())
    for m_ in toks:
        tok = norm(m_.group(0)); t0_, t1_ = None, None
        for j in range(wi, len(words)):
            if norm(words[j][0]) == tok: t0_, t1_ = words[j][1], words[j][2]; wi = j + 1; break
        if t0_ is None:
            if sign_t is None: continue
            t0_, t1_ = sign_t, sign_t + 0.5
        if T >= t1_: n = m_.end()
        elif T >= t0_: n = m_.start() + int(len(m_.group(0)) * (T - t0_) / max(0.05, t1_ - t0_)); break
        else: break
    tobj.data.body = full[:n]; return n
def line_words(i, who):
    a, b = L(i) - 0.05, LE(i) + 0.05; return [(w, t0_, t1_) for w, t0_, t1_, wh in TM['words'] if wh == who and a <= t0_ <= b]
def park():
    park_all(); MM.hide(); MM.eyes_on(False); MM.pose(); KEY.data.energy = 0; KEY.location = (0, 0, -50); door(0.0); W['flap'].rotation_euler = (0, 0, 0)
    for o in (ENV, L1, L2, LB, PEN, BALL): o.location = (0, 0, -900); o.parent = None
    for fp in W['prints']: fp.scale = (0, 0, 0)
    W['mitten'].location = (0, 0, -900); KNOCKS.clear(); V['root'].location = (0, 900, -300)
    W['mnh'].rotation_euler = (0, 0, 0); W['hrh'].rotation_euler = (0, 0, 0)
    D.objects['kai_scarf'].location.z = 0.05
    for n_ in ('coat', 'hat_r', 'rack'): D.objects[n_].scale = (1, 1, 1)
def prints(on=True):
    for fp in W['prints']: fp.scale = (0.7, 1.15, 0.08) if on else (0, 0, 0)
def clock(hh, mm_):
    W['hrh'].rotation_euler = (0, -(hh % 12 + mm_ / 60) / 12 * 6.283, 0); W['mnh'].rotation_euler = (0, -mm_ / 60 * 6.283, 0)
STOOP = {}
def stoop(key_, target, slot_z, lean_max=1.3):
    if key_ in STOOP: return STOOP[key_]
    best = None; tg = Vector(target)
    for li in range(0, int(lean_max / 0.05) + 1):
        ln = li * 0.05; bh = None
        for hi in range(-12, 13):
            hu = hi * 0.1; MM.pose(lean=ln, hup=hu); sp, fw = slot(); d_ = (tg - sp).normalized(); err = 1 - fw.dot(d_)
            if bh is None or err < bh[0]: bh = (err, hu, sp.z)
        sc = bh[0] * 4 + abs(bh[2] - slot_z)
        if best is None or sc < best[0]: best = (sc, ln, bh[1])
    STOOP[key_] = (best[1], best[2]); return STOOP[key_]
def mm_walk(x, y, yaw, T, speed=1.0, **kw): MM.place(x, y, 0.0, yaw); MM.walk(T * 3.0 * speed, 0.8, **kw)
# ---------------- shots ----------------
def c00(t, d, T):   # HOOK: the Mailman's slot-face, close; the flap snaps open, eyes glint, a letter slides out
    mood('night', T); snow(T, 0.8); k = eout(t / d); MM.place(0.4, -17.6, 0.0, math.pi); f = clamp((t - 0.35) / 0.12)
    MM.pose(lean=0.08, hup=0.05, armL=(0.0, 0.1, 0.1), armR=(0.0, 0.1, 0.1), flap=f); MM.eyes_on(t > 0.45)
    sp, fw = slot(); cp = sp + fw * lerp(2.9, 1.95, k) + Vector((0.22, 0, -0.22)); cam_set(cam, cp, sp + Vector((0, 0, -0.05)), 30, roll=0.06, shake=0.004, t=T)
    s_ = clamp((t - 0.5) / (d - 0.5)); ENV.location = sp + fw * (-0.3 + 0.75 * eout(s_)) + Vector((0, 0, -0.1)) if t > 0.5 else Vector((0, 0, -900)); ENV.rotation_euler = (0, 0, math.pi); ENV.scale = (0.36, 0.36, 0.36)
    key(sp + fw * 3 + Vector((2.0, 0, 1.5)), sp, 200, (1.0, 0.75, 0.45))
def s01(t, d, T):   # dawn: pastel village, the Mailman delivering, Noob & Kai in a snowball fight
    mood('dawn', T); snow(T, 0.6); k = eio(t / d); mm_walk(lerp(-34, -14, t / d), -18.5, yaw_to(1, 0), T, hyaw=0.0)
    N.place(-3.5, -9.0, 0, yaw_to(0.8, -0.3), KS); KAI.place(4.0, -12.0, 0, yaw_to(-0.9, 0.35), KS); ph = clamp(t / (d * 0.5))
    KAI.pose(aR=lerp(-2.6, 1.4, eout(ph)) if ph < 1 else 1.4, aL=0.3, lean=0.1 * math.sin(ph * 3)); act(KAI, 'grin', T, seed=2)
    dodge = clamp((t - d * 0.45) / 0.4); N.pose(lean=-0.3 * dodge, side=0.25 * dodge, aL=1.2 * dodge, aR=0.3); act(N, 'grin' if dodge < 0.5 else 'shocked', T)
    if 0.25 < ph < 1.9: bp = Vector((4.0, -12.0, 3.6)).lerp(Vector((-3.0, -9.2, 3.8)), clamp((t - d * 0.25) / (d * 0.3))); BALL.location = bp + Vector((0, 0, 1.6 * math.sin(math.pi * clamp((t - d * 0.25) / (d * 0.3)))))
    cam_set(cam, lerp(Vector((16, -46, 24)), Vector((9, -30, 7.5)), k), lerp(Vector((0, -4, 6)), Vector((0, -10, 3.2)), k), 24, shake=0.001, t=T)
def s02a(t, d, T):  # the Mailman stops at the gate and turns his slot toward the kids
    mood('dawn', T); snow(T, 0.6); MM.place(-0.4, -18.2, 0, yaw_to(1, 0)); h = eio(clamp(t / (d * 0.6)))
    MM.pose(hyaw=1.35 * h, hup=-0.1 * h, armR=(0.05, 0.1, 0.25)); MM.eyes_on(False)
    N.place(-1.8, -10.5, 0, yaw_to(0.1, -1), KS); KAI.place(1.9, -11.2, 0, yaw_to(-0.2, -1), KS); N.pose(up=0.25, aL=0.1); KAI.pose(up=0.25, aR=0.5)
    act(N, 'worried', T, blink=False, look=dart(T)); act(KAI, 'shocked', T, blink=False)
    sp, fw = slot(); k = eio(t / d); cam_set(cam, Vector((0.6, -7.0 + 0.6 * k, 3.2)), sp.lerp(Vector((0, -11, 4)), 0.35), 30, fstop=4.0, focus=sp, shake=0.002, t=T)
def s02b(t, d, T):  # inside: the flap pushes open and a letter drops onto the floor
    mood('dawn', T, inside=True); s_ = clamp(t / (d * 0.55)); W['flap'].rotation_euler = (-0.0, 0, 0)
    p0 = Vector((0.0, 0.8, 3.95)); p1 = Vector((0.6, 1.8, 0.06)); q = eout(s_) if s_ < 1 else 1.0
    ENV.location = p0.lerp(p1, q) + Vector((0, 0, 1.2 * math.sin(math.pi * q) * 0.4)); ENV.rotation_euler = (lerp(0, -math.pi / 2, q), 0, lerp(0, math.pi + 0.35, q)); ENV.scale = (1, 1, 1)
    if t < 0.2: ENV.location = p0 + Vector((0, -0.6 + 3 * t, 0))
    q_ = eio(t / d); cam_set(cam, lerp(Vector((2.2, 5.4, 1.0)), Vector((1.3, 3.4, 2.4)), q_), lerp(Vector((0.4, 1.2, 1.6)), Vector((0.6, 1.8, 0.06)), q_), 30, fstop=3.2, focus=Vector((0.6, 1.8, 0.1)), shake=0.001, t=T)
FULL1 = "Don't open the door\ntonight.\nNo matter who it is.\n\n          - Noob"
def s03a(t, d, T):  # the letter writes itself as we hear it
    mood('dawn', T, inside=True); N.place(-2.6, 3.0, 0, yaw_to(0.25, -1), KS); N.pose(aL=1.25, aR=1.25, sL=-0.15, sR=-0.15, up=-0.35); act(N, 'worried', T, blink=False)
    L1.parent = N.body; L1.location = (0, -1.9, 0.55); L1.rotation_euler = (-0.95, 0, math.pi); L1.scale = (1, 1, 1)
    write_on(L1T, FULL1, line_words(3, 'noob'), T, LE(3) - 0.2)
    L1.scale = (0.75, 0.75, 0.75); lp = wpos(L1); hp = head(N); fwd = Vector((0.24, -0.97, 0)); k = eio(t / d)
    lt = wpos(L1, (-0.3, 0, 0.3)); cam_set(cam, hp + fwd * lerp(0.75, 0.95, k) + Vector((0.0, 0, 0.35)), lt, 24, fstop=5.6, focus=lp, shake=0.0015, t=T); key(lp + Vector((1.5, 2.5, 2.5)), lp, 120)
def s03b(t, d, T):  # outside: Kai waves at the window for him to come out; inside, Noob stares at the letter
    mood('dawn', T, inside=True); snow(T, 0.5); N.place(-4.7, 2.1, 0, yaw_to(0, -1), KS); N.pose(aL=1.25, aR=1.25, up=-0.3); act(N, 'scared', T, blink=False, look=dart(T, 1, 12))
    L1.parent = N.body; L1.location = (0, -2.2, 1.2); L1.rotation_euler = (0.35, 0, math.pi); L1T.data.body = FULL1
    KAI.place(-2.6, -1.8, 0, yaw_to(-0.7, 1), KS); KAI.pose(aR=2.8 + 0.25 * math.sin(T * 9), sR=0.3, up=0.1); act(KAI, 'grin', T, seed=2)
    k = eio(t / d); cam_set(cam, Vector((-1.6 - 0.4 * k, -9.0 + 0.8 * k, 4.3)), Vector((-4.2, 0.3, 4.0)), 30, fstop=5.6, focus=Vector((-4.5, 1.0, 3.8)), shake=0.001, t=T)
def s04(t, d, T):   # midnight: someone knocks
    mood('night', T, inside=True); clock(12, 0); N.place(5.6, 5.2, 3.0, yaw_to(-0.4, -1), KS); N.pose(up=-0.2, aL=0.15); act(N, 'scared', T, blink=False, look=(0, 10))
    KAI.place(0.2, -1.9, 0.05, yaw_to(0, 1), KS); KAI.pose(aR=1.8, aL=0.2); knock_shake(T)
    k = eio(t / d); cam_set(cam, lerp(Vector((6.6, 8.6, 7.6)), Vector((6.2, 7.8, 7.2)), k), Vector((0.0, 0.6, 2.8)), 24, shake=0.002, t=T); key(Vector((-4.9, -2.0, 6.0)), Vector((0, 4, 0)), 300, (0.55, 0.7, 1.0))
def s05(t, d, T):   # KAI outside: "Noob! It's Kai! Open up, it's freezing out here!"
    mood('night', T); snow(T, 1.2); KAI.place(0.1, -2.55, 0.05, yaw_to(0.05, 1), KS); b = abs(math.sin(T * 7.5))
    KAI.pose(aR=0.5 + 0.2 * b, aL=1.35 + 0.35 * b, sR=0.2, lean=0.12 + 0.06 * b, up=0.1, yaw=0.12 * math.sin(T * 1.7)); act(KAI, 'scared', T, 'kai', blink=False); knock_shake(T)
    D.objects['kai_scarf'].location.z = -0.16; hp = head(KAI); k = eio(t / d)
    cam_set(cam, Vector((0.55, -0.3, 3.95)) + Vector((0.1 * k, 0, -0.05 * k)), hp + Vector((0, 0, -0.05)), 22, roll=-0.08, shake=0.007, t=T)
    key(Vector((2.7, -0.5, 6.2)), hp, 150, (1.0, 0.72, 0.42))
def s06(t, d, T):   # inside: the letters are never wrong. I didn't move.
    mood('night', T, inside=True); N.place(1.6, 4.2, 0, yaw_to(-0.3, -1), KS); N.pose(aL=1.1, aR=1.1, up=0.05); act(N, 'scared', T, blink=False, look=dart(T, 2, 14))
    L1.parent = N.body; L1.location = (0, -2.0, 0.8); L1.rotation_euler = (0.6, 0, math.pi); L1T.data.body = FULL1
    KAI.place(0.15, -1.9, 0.05, yaw_to(0, 1), KS); KAI.pose(aR=1.8 + 0.3 * abs(math.sin(T * 6)), aL=1.5); knock_shake(T)
    hp = head(N); k = eio(t / d); cam_set(cam, hp + Vector((-2.7 + 0.3 * k, -1.3 + 0.3 * k, 0.15)), hp, 34, fstop=2.6, focus=hp, shake=0.0025, t=T)
    key(hp + Vector((-3, -3, 1.5)), hp, 90, (0.55, 0.7, 1.0))
def s07(t, d, T):   # PEEPHOLE: "Please, Noob... it's right behind me." — and far behind him, the Mailman waits under the lamp
    mood('night', T, flick=t > d * 0.62); snow(T, 1.0); KAI.place(0.45, -1.45, 0.05, yaw_to(-0.1, 1), KS); KAI.pose(up=0.5, aL=0.9, aR=0.9, lean=0.05)
    act(KAI, 'scared', T, 'kai_w', blink=False, look=(-14, 6)); MM.place(-8.6, -14.0, 0.0, yaw_to(0.45, 1)); MM.pose(hup=0.05, tilt=0.12 * eio(t / d)); MM.eyes_on(True)
    cam_set(cam, Vector((-0.02, -0.32, 4.05)), Vector((-0.8, -6.0, 3.4)), 11, shake=0.0015, t=T); key(Vector((0.8, -0.4, 6.0)), head(KAI), 120, (1.0, 0.72, 0.42))
def s08(t, d, T):   # "Then... silence." — the light under the door: two small feet, then two enormous ones... then dark
    q = t / d; porch_ = 0.0 if q > 0.78 else 1.0; mood('night', T, inside=True, porch=porch_)
    KAI.place(lerp(0.15, 0.15, q), -1.0, 0.05, yaw_to(0, 1), KS); KAI.pose(lL=0.1 * math.sin(T * 5), lR=-0.1 * math.sin(T * 5))
    if q > 0.35: MM.place(lerp(-1.5, 0.1, eio(clamp((q - 0.35) / 0.3))), -1.6, 0.0, math.pi); MM.pose()
    if q > 0.55: KAI.root.location = (0, 0, -900)
    cam_set(cam, Vector((1.2, 4.6, 0.55)), Vector((0.1, 0.5, 0.12)), 30, fstop=3.0, focus=Vector((0, 0.8, 0.05)), shake=0.001, t=T)
def s09(t, d, T):   # dawn: Kai's footprints come up to the door... and stop. A red mitten. The door opens on Noob.
    mood('dawn', T); snow(T, 0.4); prints(True); W['mitten'].location = (0.55, -1.25, 0.2); k = eio(t / d); o = eio(clamp((t - d * 0.7) / (d * 0.3)))
    door(1.25 * o); N.place(0.1, 1.6, 0, yaw_to(0, -1), KS); N.pose(up=-0.4 * o, aL=0.2); act(N, 'shocked', T, blink=False, look=(0, 16))
    cam_set(cam, lerp(Vector((1.3, -15.0, 1.1)), Vector((1.0, -6.0, 1.5)), k), lerp(Vector((0, -9, 0.3)), Vector((0.2, -0.5, 2.2)), k), 26, shake=0.002, t=T)
def s10(t, d, T):   # THE MAILMAN stoops into the doorway: "Your turn to write tomorrow's letter."
    for n_ in ('coat', 'hat_r', 'rack'): D.objects[n_].scale = (0, 0, 0)
    mood('dawn', T, inside=True); prints(True); W['mitten'].location = (0.55, -1.25, 0.2); door(1.35); N.place(0.1, 1.9, 0, yaw_to(0, -1), KS); N.pose(up=0.35); act(N, 'scared', T, blink=False)
    st = eio(clamp(t / (d * 0.35))); MM.place(0.0, -4.4, 0.0, math.pi); fl = clamp(energy(T) * 1.3) if L(10) - 0.05 < T < LE(10) + 0.05 else 0.0
    ln, hu = stoop('door', head(N), 5.4); MM.pose(lean=ln * st, hup=hu * st, armR=(-1.05 * st, 0.05, -0.5 * st), armL=(0.1, 0.1, 0.2), flap=fl); MM.eyes_on(fl > 0.25)
    bpy.context.view_layer.update(); LB.parent = MM.hand['R']; LB.location = (0.0, -0.25, -1.4); LB.rotation_euler = (math.pi / 2, 0, 0); LB.scale = (1.0, 1.0, 1.0)
    PEN.parent = MM.hand['R']; PEN.location = (0.35, -0.3, -1.1); PEN.rotation_euler = (0.3, 0.5, 0)
    sp, fw = slot(); hp = head(N); k = eio(t / d); cam_set(cam, Vector((3.5 - 0.3 * k, 2.6, 4.0)), sp.lerp(hp, 0.45) + Vector((0, -0.6, 0)), 24, fstop=4.0, focus=sp, shake=0.002, t=T)
    key(sp + Vector((2, 4, 2)), sp, 160, (1.0, 0.85, 0.7))
def s11a(t, d, T):  # into the slot...
    mood('dawn', T, inside=True); door(1.35); N.place(0.1, 1.9, 0, yaw_to(0, -1), KS); MM.place(0.0, -4.4, 0.0, math.pi)
    ln, hu = stoop('door', head(N), 5.4); N.root.location = (0, 0, -900); MM.pose(lean=ln, hup=hu, armR=(-1.05, 0.05, -0.5), flap=1.0); MM.eyes_on(t < d * 0.5); sp, fw = slot(); k = ein(t / d)
    cam_set(cam, sp + fw * lerp(3.0, 0.05, k) + Vector((0, 0, lerp(-0.4, 0, k))), sp - fw * 2, lerp(30, 40, k), shake=0.002, t=T)
def s11b(t, d, T):  # ...inside his head: thousands of letters
    mood('void', T); V['root'].location = (0, 900, -300); R0 = Vector((0, 900, -300)); V['keyL'].data.energy = 2600; V['warm'].data.energy = 900
    for o, p, ph in V['cards']: o.location = p + Vector((0.3 * math.sin(T * 0.6 + ph), 0, 0.4 * math.sin(T * 0.5 + ph))); o.rotation_euler.y = 0.3 * math.sin(T * 0.4 + ph)
    for o, p, ph in V['read']: o.location = p + Vector((0.2 * math.sin(T * 0.5 + ph), 0, 0.3 * math.sin(T * 0.4 + ph)))
    k = t / d; cp = R0 + Vector((0.3 * math.sin(T), lerp(-6, 16, k), 0.4 * math.sin(T * 0.7))); cam_set(cam, cp, cp + Vector((0, 10, 0)), 24, roll=0.05 * math.sin(T), shake=0.001, t=T)
    V['keyL'].location = Vector((2, lerp(-4, 18, k), 6)) + R0; V['keyL'].rotation_euler = (0.6, 0, 0)
def s12(t, d, T):   # close: every letter says the same thing, every letter is dated tomorrow
    mood('void', T); V['root'].location = (0, 900, -300); R0 = Vector((0, 900, -300)); V['keyL'].data.energy = 6000; V['warm'].data.energy = 2000
    for o, p, ph in V['cards']: o.location = p
    for o, p, ph in V['read']: o.location = p + Vector((0.2 * math.sin(T * 0.5 + ph), 0, 0.3 * math.sin(T * 0.4 + ph)))
    k = eio(t / d); i0 = 2; p0 = V['read'][i0][1]; p1 = V['read'][i0 + 2][1]; tg = R0 + p0.lerp(p1, k)
    cam_set(cam, tg + Vector((0.0, -2.7, 0.25)), tg, 32, fstop=2.4, focus=tg, roll=0.05, shake=0.001, t=T); V['keyL'].location = tg + Vector((-1.2, -4.5, 2.0)); V['keyL'].rotation_euler = (tg - V['keyL'].location).to_track_quat('-Z', 'Y').to_euler()
def sit_desk(T):
    N.place(-4.15, 7.5, 0.42, yaw_to(-1, 0), KS); N.pose(lL=1.5, lR=1.5, bob=-0.12, aL=1.15, aR=1.15, up=-0.3)
def s13(t, d, T):   # night, at the desk with Kai's mitten: "I've lived this night a thousand times."
    mood('night', T, inside=True, porch=0.0); W['deskL'].data.energy = 160; clock(11, 50); sit_desk(T); act(N, 'sad', T, seed=1, look=(0, 12))
    bpy.context.view_layer.update(); W['mitten'].location = wpos(N.body, (0, -2.0, 1.35)); W['mitten'].rotation_euler = (0.2, 0, 1.2)
    hp = head(N); k = eio(t / d); cam_set(cam, hp + Vector((-2.4 + 0.3 * k, -1.8 + 0.8 * k, 0.5)), hp + Vector((-0.3, 0, -0.35)), 32, fstop=2.4, focus=hp, shake=0.001, t=T)
    key(Vector((-6.4, 8.4, 4.4)), hp, 120, (1.0, 0.75, 0.45))
FULL2 = "Open the door.\n\n      - Noob"
def s14(t, d, T):   # "So tonight, I wrote a new letter." — the pen writes it
    mood('night', T, inside=True, porch=0.0); W['deskL'].data.energy = 220; sit_desk(T); N.pose(lL=1.5, lR=1.5, bob=-0.12, aL=1.05, aR=1.25, up=-0.6)
    L2.location = (-5.9, 7.5, 3.13); L2.rotation_euler = (-math.pi / 2, 0, math.pi / 2); L2.scale = (1, 1, 1)
    ws = [("Open", L(14) + 0.35, L(14) + 0.75), ("the", L(14) + 0.75, L(14) + 0.95), ("door.", L(14) + 0.95, L(14) + 1.5)]
    n = write_on(L2T, FULL2, ws, T, L(14) + 1.7); prog = min(1.0, n / 14.0)
    PEN.location = wpos(L2, (-1.35 + 2.6 * prog, -0.2, 0.36 + 0.03 * math.sin(T * 30))); PEN.rotation_euler = (0.5, -0.4, 0.3)
    lp = wpos(L2); k = eio(t / d); cam_set(cam, lp + Vector((1.6 - 0.3 * k, 0.4, 3.4 - 0.5 * k)), lp + Vector((0.1, 0, 0)), 34, fstop=2.8, focus=lp, roll=0.0, shake=0.001, t=T)
    key(Vector((-6.4, 8.6, 4.6)), lp, 200, (1.0, 0.75, 0.45))
def s15(t, d, T):   # "Would you open the door?" — the door swings open; Kai on the step... and something tall behind him
    mood('night', T, inside=True); o = eio(clamp((t - 0.25) / (d * 0.55))) * 1.4; door(o); N.place(1.35, 2.0, 0, yaw_to(-0.2, -1), KS); N.pose(aR=0.9 * (1 - o / 1.4) + 0.2, up=0.1)
    act(N, 'scared', T, 'noob', blink=False); KAI.place(-0.35, -2.2, 0.05, yaw_to(0.1, 1), KS); KAI.pose(up=0.1, aL=0.1, aR=0.1); act(KAI, 'stare', T, blink=False)
    MM.place(-0.2, -10.0, 0.0, math.pi); MM.pose(hup=-0.15); MM.eyes_on(True)
    k = eio(t / d); cam_set(cam, Vector((0.9, 6.2 - 0.9 * k, 4.6)), Vector((0.1, -2.5, 4.4)), 26, shake=0.002, t=T); key(Vector((0.5, -14.0, 7.0)), Vector((0.2, -1.0, 4.0)), 9000 * clamp(o), (0.6, 0.75, 1.0))
SH_ = [(0.0, c00), (1.9, s01), (L(2) - 0.1, s02a), (L(2) + 2.2, s02b), (L(3) - 0.1, s03a), (L(4) - 0.1, s04), (L(5) - 0.1, s05), (L(6) - 0.1, s06),
       (L(7) - 0.1, s07), (L(8) - 0.1, s08), (L(9) - 0.1, s09), (L(10) - 0.1, s10), (L(11) - 0.1, s11a), (L(11) + 1.3, s11b), (L(12) - 0.1, s12), (L(13) - 0.1, s13), (L(14) - 0.1, s14), (L(15) - 0.1, s15)]
SHOTS = SH_; FB = [round(s * FPS) for s, _ in SHOTS] + [round(END * FPS)]
KN = [L(4) + 1.35, L(4) + 1.62, L(4) + 1.89, L(5) + 0.1, L(5) + 0.45, L(5) + 0.8, L(5) + 1.6, L(5) + 1.95, L(6) + 0.3, L(6) + 1.2]
LAST = [-1]
def apply(f):
    i = max(j for j in range(len(SHOTS)) if FB[j] <= f); T = f / FPS; s0 = FB[i] / FPS; d = (FB[i + 1] - FB[i]) / FPS
    if LAST[0] != i: park(); LAST[0] = i
    KNOCKS[:] = KN; SHOTS[i][1](T - s0, d, T)
if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'stills'
    json.dump({'names': [s[1].__name__ for s in SHOTS], 'fb': FB, 'end': END, 'knocks': KN}, open(P + '/build/cuts.json', 'w'))
    if mode == 'stills':
        import os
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
