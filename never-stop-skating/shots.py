# NEVER STOP SKATING — "On Christmas Day, you never stop moving on the frozen lake" (Noob W, Blender studio). 2026-12-15
import sys, json, math, random, time; sys.path.insert(0, '/home/claude/bl')
from studio import *; import studio
from icelake import *
from snowtown import _n, Snow
from lipsync import letters_to_shapes
import soundfile as sf
TM = json.load(open('/home/claude/p14/build/timing.json')); LN = TM['lines']; END = TM['end']
def L(i): return LN[f'{i:02d}'][0]
def LE(i): return LN[f'{i:02d}'][1]
a_, sr_ = sf.read('/home/claude/p14/build/voice.wav'); hop = sr_ / FPS; nF = int(len(a_) / hop) + 2
rms = np.array([np.sqrt(np.mean(a_[int(i * hop):int((i + 1) * hop)] ** 2)) if int(i * hop) < len(a_) else 0 for i in range(nF)])
EN = np.clip(rms / (np.percentile(rms[rms > 0], 90) + 1e-9), 0, 1.5); MOUTH = {}
for w, t0, t1, who in TM['words']:
    sq = letters_to_shapes(w); f0 = int(t0 * FPS); f1 = max(f0 + 1, int(t1 * FPS)); tr = MOUTH.setdefault(who, {})
    for f in range(f0, f1):
        sh = sq[min(len(sq) - 1, int((f - f0) / max(1, f1 - f0) * len(sq)))]
        if sh in 'DCE' and EN[min(f, nF - 1)] < 0.25: sh = 'B'
        tr[f] = sh
def mouth(who, T): return MOUTH.get(who, {}).get(int(T * FPS))
def blinking(T, seed): per = 2.6 + (seed % 5) * 0.41; return ((T + seed * 0.77) % per) < 0.1
def act(ch, kind, T, who=None, look=(0, 0), blink=True, seed=0): ch.face(kind, mouth(who, T) if who else None, blinking(T, seed) if blink else False, look)
def dart(T, seed=0, amp=18): return (amp if int(T * 2.4 + seed) % 2 else -amp, 0)
t0 = time.time(); SC = reset_scene((540, 960), 4); _c = SC.cycles; _c.max_bounces = 3; _c.diffuse_bounces = 1; _c.glossy_bounces = 1; _c.transparent_max_bounces = 6; _c.use_light_tree = True; _c.use_adaptive_sampling = False; _c.denoising_prefilter = 'FAST'
WRLD, WBG = sky_world(0.35, 7, 20); SUN = sun(2.6, 7, 20, (1.0, 0.62, 0.38), 4.0); RAMP = [n for n in WRLD.node_tree.nodes if n.type == 'VALTORGB'][0].color_ramp.elements
rng = random.Random(7); W = build_icelake(rng); BL = Below(); BL.hide()
FILL = light('AREA', (0, -30, 30), 0, (0.6, 0.65, 1.0), 30, name='fill'); KEY = light('AREA', (0, 0, -50), 0, (1.0, 0.85, 0.7), 3, name='key')
UND = light('AREA', (0, 0, -60), 0, (0.6, 0.85, 1.0), 4, name='under')
for l_ in (UND, KEY, FILL):
    for a_v in ('visible_camera', 'visible_glossy', 'visible_transmission'):
        try: setattr(l_, a_v, False)
        except Exception: pass
CAST = dict(noobw=dict(shirt='#0d69ac', pants='#4b974b', logo='W', phones=True, face='smile', boots='#f4f1ea'),
            mila=dict(skin='#ffcc99', shirt='#8e44ad', pants='#2c3e50', arms='shirt', hair='glb:pony', hairc='#c0392b', face='lily', boots='#ffffff'),
            keeper=dict(skin='#eab892', shirt='#5d4037', pants='#3e2723', arms='shirt', hair='glb:gpa', hairc='#dfe3e6', face='grandpa', boots='#2b1d14'))
BGS = [dict(skin='#ffcc99', shirt='#e74c3c', pants='#2c3e50', arms='shirt', hair='glb:messy', hairc='#5a3620', face='kid1', boots='#e74c3c'),
       dict(skin='#7c5c46', shirt='#f1c40f', pants='#34495e', arms='shirt', hair='glb:afro', hairc='#2b1d14', face='kid3', boots='#f4f1ea'),
       dict(skin='#f5cd30', shirt='#16a085', pants='#7f8c8d', hair='glb:bob', hairc='#e8c27a', face='kid2', boots='#16a085'),
       dict(skin='#eab892', shirt='#2980b9', pants='#1b2631', arms='shirt', hair='glb:slick', hairc='#1c1c1c', face='smile', boots='#2b1d14'),
       dict(skin='#ffcc99', shirt='#d35400', pants='#4a235a', arms='shirt', hair='glb:long', hairc='#f0d58a', face='lily', boots='#ffffff'),
       dict(skin='#c68642', shirt='#ecf0f1', pants='#922b21', arms='shirt', hair='glb:pig', hairc='#3b2414', face='kid2', boots='#922b21')]
C = {k: Char(k, v) for k, v in CAST.items()}; N, MI, KP = C['noobw'], C['mila'], C['keeper']
NR = Char('noobr', CAST['noobw']); MI2 = Char('mila2', CAST['mila'])
BG = [Char(f'bg{i}', s) for i, s in enumerate(BGS)]; BGR = [Char(f'bgr{i}', BGS[i]) for i in range(4)]
for ch in [N, MI, KP, NR, MI2] + BG + BGR: add_skates(ch)
scarf(MI, '#1abc9c', '#f4f1ea'); scarf(MI2, '#1abc9c', '#f4f1ea'); scarf(KP, '#7f8c8d', '#2c3e50', tail=False); beard(KP)
for i, ch in enumerate(BG[:3]): scarf(ch, ('#c0392b', '#2980b9', '#f39c12')[i], '#f4f1ea', tail=False)
for i, ch in enumerate(BGR[:3]): scarf(ch, ('#c0392b', '#2980b9', '#f39c12')[i], '#f4f1ea', tail=False)
earmuffs(BG[3]); earmuffs(BGR[3]); earmuffs(BG[5], '#e91e63')
WH = mat('#ffffff', 0.6); LACE = part('mila_lace', (0.7, 0.1, 0.1), (0, -0.66, -1.62), WH, MI.hip['R'], bev=0.03)
CHALK = part('chalk', (0.12, 0.12, 0.35), (0, -0.2, -2.05), WH, KP.sh['R'], bev=0.03)
cam = make_cam(); SNOW = Snow(1800, 0.07, (44, 52, 30))
def snow(T, dens=1.0): SNOW.update(cam, T, wind=(1.2, 0.4), fall=2.2, dens=dens, glow=0.5)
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
def mood(dusk=0.0, T=0.0, haze=1.0, uw=False):
    RAMP[0].color = (*lerp((1.0, 0.52, 0.3), (0.03, 0.05, 0.12), dusk), 1); RAMP[1].color = (*lerp((0.3, 0.27, 0.62), (0.004, 0.006, 0.025), dusk), 1)
    WBG.inputs['Strength'].default_value = lerp(0.35, 0.05, dusk); SUN.data.energy = lerp(2.6, 0.15, dusk); SUN.data.color = lerp((1.0, 0.62, 0.38), (0.55, 0.65, 1.0), dusk)
    FILL.data.energy = lerp(2500, 900, dusk); FILL.data.color = lerp((0.75, 0.7, 1.0), (0.45, 0.55, 1.0), dusk)
    for l_ in W['lights']: l_.data.energy = lerp(150, 900, dusk)
    W['hutL'].data.energy = lerp(300, 900, dusk); set_bulbs(lerp(0.6, 1.0, dusk)); SC.view_settings.exposure = lerp(0.0, 0.15, dusk)
    FMR.inputs['From Min'].default_value = 25; FMR.inputs['From Max'].default_value = 160; FMU.inputs[1].default_value = 0.35 * haze
    FEM.inputs['Color'].default_value = (*lerp((0.95, 0.6, 0.45), (0.02, 0.03, 0.07), dusk), 1)
    if uw: FMR.inputs['From Min'].default_value = 1.5; FMR.inputs['From Max'].default_value = 30; FMU.inputs[1].default_value = 0.75; FEM.inputs['Color'].default_value = (0.05, 0.22, 0.32, 1)
def key(pos, look, e=2500, col=(1.0, 0.85, 0.7)):
    KEY.location = pos; KEY.data.energy = e; KEY.data.color = col; d_ = Vector(look) - Vector(pos); KEY.rotation_euler = d_.to_track_quat('-Z', 'Y').to_euler()
def under(pos, look, e=300):
    UND.location = pos; UND.data.energy = e; d_ = Vector(look) - Vector(pos); UND.rotation_euler = d_.to_track_quat('-Z', 'Y').to_euler()
KZ = 0.25; KS = 0.8
def yaw_to(dx, dy): return math.atan2(dx, -dy)
def skate(ch, ph, lean=0.32, amp=1.0, **kw):
    w = math.sin(ph); P = dict(aL=-0.55 * w * amp, aR=0.55 * w * amp, lL=0.4 * max(0, w) * amp, lR=0.4 * max(0, -w) * amp, lean=lean, side=0.09 * w * amp, bob=-0.12); P.update(kw); ch.pose(**P)
LOOP_C = (0.0, -6.0); LOOP_R = 18.0
def loop_pos(th, R=LOOP_R): return LOOP_C[0] + R * math.cos(th), LOOP_C[1] + R * math.sin(th), yaw_to(-math.sin(th), math.cos(th))
def on_loop(ch, th, T, R=LOOP_R, seed=0.0, kind=None, amp=1.0):
    x, y, yw = loop_pos(th, R); ch.place(x, y, KZ, yw, KS); skate(ch, T * 3.2 + seed, amp=amp)
    if kind: act(ch, kind, T, seed=int(seed * 3))
def mirror(r, ch, face=None):
    p = ch.root.location; r.root.location = (p.x, p.y, -p.z - 0.45); r.root.rotation_euler = ch.root.rotation_euler.copy(); s_ = ch.root.scale.x; r.root.scale = (s_, s_, -s_)
    for k_ in ('L', 'R'): r.sh[k_].rotation_euler = ch.sh[k_].rotation_euler.copy(); r.hip[k_].rotation_euler = ch.hip[k_].rotation_euler.copy()
    r.neck.rotation_euler = ch.neck.rotation_euler.copy(); r.body.rotation_euler = ch.body.rotation_euler.copy(); r.body.location = ch.body.location.copy()
    if face: r.face(face)
    elif ch.cur: r.face(ch.cur[0], ch.cur[1], ch.cur[2], ch.cur[3])
def crowd(T, n=6, refl=True, skip=()):
    for i in range(n):
        if i in skip: continue
        th = 0.7 + i * 6.283 / n + T * 0.33 + 0.25 * math.sin(i * 1.7); on_loop(BG[i], th, T, LOOP_R + (i % 3 - 1) * 2.6, seed=i * 1.3, kind=BGS[i]['face'])
        if refl and i < 4: mirror(BGR[i], BG[i])
def trapped(ch, x, y, T, kind='lily_scared', who=None, bang=0.0, yaw=0.0):
    """upright under the ice, face turned up against it, hands pressed on the underside"""
    ch.place(x, y, -5.9 - 0.15 * math.sin(T * 1.3), yaw, KS); D.objects[ch.name + '_scarf'].scale = (0, 0, 0); D.objects[ch.name + '_stail'].scale = (0, 0, 0); b = abs(math.sin(T * 9)) * bang
    ch.pose(aL=2.75 - 0.5 * b, aR=2.75 - 0.5 * abs(math.sin(T * 9 + 1.3)) * bang, lean=-0.55, up=1.0, lL=0.2 * math.sin(T * 2), lR=-0.2 * math.sin(T * 2), bob=0.0)
    act(ch, kind, T, who, blink=False)
def uview(ch, yw, dist=3.6, dz=-0.9, side=0.6, lens=26, T=0.0, roll=0.1):
    hp = head(ch); f = Vector((math.sin(yw), -math.cos(yw), 0)); r = Vector((math.cos(yw), math.sin(yw), 0))
    cam_set(cam, hp + f * dist + r * side + Vector((0, 0, dz)), hp + Vector((0, 0, 0.25)), lens, roll=roll, shake=0.004, t=T)
    under(hp + f * 2.0 + Vector((0, 0, -1.2)), hp, 380); return hp
def head(ch): bpy.context.view_layer.update(); return ch.head.matrix_world.translation.copy()
def wpos(o, off): bpy.context.view_layer.update(); return o.matrix_world @ Vector(off)
def park():
    park_all(); BL.hide(); KEY.data.energy = 0; KEY.location = (0, 0, -50); UND.data.energy = 0; UND.location = (0, 0, -60)
    LACE.location = (0, -0.66, -1.62); LACE.rotation_euler = (0, 0, 0); LACE.scale = (1, 1, 1)
    D.objects['mila2_scarf'].scale = (1, 0.8, 1); D.objects['mila2_stail'].scale = (1, 1, 1)
RACE_Y = -21.0
# ---------------- shots ----------------
H0 = (5.0, -14.0)
def c00(t, d, T):   # HOOK: from under the ice, a girl bangs on it; a skater glides right over her
    mood(0.1, T, uw=True); yw = 0.4; trapped(MI2, H0[0], H0[1], T, 'lily_scared', None, 1.0, yaw=yw); MI2.pose(aL=2.75 - 0.5 * abs(math.sin(T * 9)), aR=2.75 - 0.5 * abs(math.sin(T * 9 + 1.3)), lean=-0.2, up=0.45)
    f = Vector((math.sin(yw), -math.cos(yw), 0)); BG[0].place(H0[0] + f.x * 1.2 + lerp(-9, 9, t / d), H0[1] + f.y * 1.2 + 1.0, KZ, yaw_to(1, 0), KS); skate(BG[0], T * 3.2); act(BG[0], 'kid1', T)
    k = eout(t / d); uview(MI2, yw, lerp(4.4, 3.4, k), 0.35, 0.7, 26, T)
def s01(t, d, T):   # wide: the lake at sunset, everyone circling
    mood(0.0, T); snow(T, 0.5); crowd(T); on_loop(MI, 4.3 + T * 0.33, T, kind='lily'); on_loop(N, 4.1 + T * 0.33, T, LOOP_R - 2.5, seed=2, kind='smile'); mirror(NR, N); mirror(MI2, MI)
    k = eio(t / d); a = math.radians(lerp(-112, -84, k)); cam_set(cam, (47 * math.cos(a), 47 * math.sin(a) - 6, lerp(30, 23, k)), (0, 6, 0), 24, shake=0.001, t=T)
def s02a(t, d, T):  # the ice keeper's chalkboard: SKATERS 41
    mood(0.05, T); snow(T, 0.7); B = W['board']; bp = wpos(B, (2.9, -0.9, 0)); hy = W['hut'].rotation_euler.z
    KP.place(bp.x, bp.y, 0.3, hy + 0.35, KS); KP.pose(aR=1.7 + 0.12 * math.sin(T * 9), sR=0.35, up=0.1, lean=0.05); act(KP, 'grandpa', T, seed=4)
    k = eio(t / d); cam_set(cam, wpos(B, (lerp(1.4, 0.4, k), lerp(-8.5, -6.0, k), 4.3)), wpos(B, (0.2, 0, 4.3)), 30, shake=0.002, t=T)
    key(wpos(B, (-3, -6, 7)), wpos(B, (0, 0, 4.4)), 700, (1.0, 0.8, 0.6))
def s02b(t, d, T):  # "one more than there are": a reflection with nobody above it
    mood(0.08, T); snow(T, 0.6); crowd(T); th = 5.0 + T * 0.33; on_loop(BG[4], th - 0.32, T, seed=7, kind='lily')
    gx, gy, gyaw = loop_pos(th); BGR[2].place(gx, gy, KZ, gyaw, KS); skate(BGR[2], T * 3.2 + 1.0); BGR[2].face('widegrin'); mirror(BGR[2], BGR[2], 'widegrin')
    cx, cy, _ = loop_pos(th - 0.05, LOOP_R - 9); k = eio(t / d)
    cam_set(cam, (cx, cy, 7.5 - 1.5 * k), (gx, gy, -1.5), 30, shake=0.002, t=T); under((gx, gy, -0.5), (gx, gy, -4), 200)
def s03(t, d, T):   # MILA: "Noob! Race you to the island!"
    mood(0.1, T); snow(T, 0.6); x = -10 + 5.0 * t; MI.place(x, RACE_Y, KZ, yaw_to(1, 0), KS); skate(MI, T * 3.4, lean=0.2, aR=1.9)
    MI.pose(aL=-0.4 * math.sin(T * 3.4), aR=2.1, sR=0.2, lean=0.2, bob=-0.12, yaw=-0.25, up=0.1); act(MI, 'lily', T, 'mila', seed=2); mirror(MI2, MI)
    N.place(x - 3.2, RACE_Y + 2.6, KZ, yaw_to(1, 0), KS); skate(N, T * 3.4 + 1.5); act(N, 'smile', T); mirror(NR, N); crowd(T, refl=False, skip=(0, 1))
    hp = head(MI); cam_set(cam, (hp.x + 6.0, hp.y - 2.2, 3.4), (hp.x, hp.y, hp.z - 0.4), 32, fstop=3.2, focus=hp, shake=0.002, t=T); key((hp.x + 4, hp.y - 4, 6), hp, 500)
def s04(t, d, T):   # race: Mila was the fastest skater in town
    mood(0.12, T); snow(T, 0.8); mx = -2 + 11.0 * t; nx = -1 + 8.5 * t
    MI.place(mx, RACE_Y, KZ, yaw_to(1, 0), KS); skate(MI, T * 4.2, lean=0.45, amp=1.3); act(MI, 'lily', T, seed=2); mirror(MI2, MI)
    N.place(nx, RACE_Y + 2.4, KZ, yaw_to(1, 0), KS); skate(N, T * 4.0 + 1.5, lean=0.4, amp=1.2); act(N, 'grin', T); mirror(NR, N)
    cp = Vector((nx + 7.0, RACE_Y - 5.5, 1.1)); cam_set(cam, cp, (lerp(nx, mx, 0.6), RACE_Y + 1, 2.0), 22, roll=-0.05, shake=0.003, t=T)
MS = [0.0, 0.0]
def mila_stop_pos(): return -2 + 11.0 * (L(5) - 0.1 - (L(4) - 0.1)) + 4.0
def s05a(t, d, T):  # CLOSE: the lace snaps
    mood(0.15, T); snow(T, 0.5); mx = mila_stop_pos() - 3.0 * (1 - eout(t / d)); MI.place(mx, RACE_Y, KZ, yaw_to(1, 0), KS); skate(MI, T * 4.2 * (1 - t / d), lean=0.3)
    act(MI, 'lily', T, seed=2); mirror(MI2, MI); s_ = seg(t, d * 0.35, d * 0.75)
    LACE.location = (0.3 * s_, -0.66 - 0.6 * s_, -1.62 + 0.9 * math.sin(s_ * math.pi)); LACE.rotation_euler = (2.5 * s_, 1.8 * s_, 3 * s_)
    bp = wpos(MI.hip['R'], (0, -0.6, -1.9)); cam_set(cam, bp + Vector((1.6, -1.9, 0.5)), bp, 40, fstop=2.4, focus=bp, shake=0.003, t=T); key(bp + Vector((2, -2, 3)), bp, 300)
def s05b(t, d, T):  # ...and she stopped
    mood(0.15, T); snow(T, 0.6); mx = mila_stop_pos(); MI.place(mx, RACE_Y, KZ, yaw_to(1, 0) - 0.3 * eout(t / d), KS); w = math.sin(t * 7) * (1 - t / d)
    MI.pose(sL=1.2 + 0.3 * w, sR=1.2 - 0.3 * w, lean=-0.15 * w, side=0.15 * w, lL=0.1, up=-0.5); act(MI, 'lily_scared', T, blink=False, look=(0, 14))
    LACE.location = (0, 0, -900); mirror(MI2, MI); crowd(T, refl=True)
    hp = head(MI); k = eio(t / d); cam_set(cam, (hp.x + 6.0, hp.y - 3.6 + 0.8 * k, 3.6), (hp.x, hp.y, hp.z - 1.2), 30, shake=0.003, t=T)
def s06(t, d, T):   # under the ice, her reflection... kept skating
    mood(0.18, T); snow(T, 0.5); mx = mila_stop_pos(); MI.place(mx, RACE_Y, KZ, yaw_to(1, 0) - 0.3, KS); MI.pose(sL=1.1, sR=1.1, up=-0.7); act(MI, 'lily_scared', T, blink=False, look=(0, 22))
    LACE.location = (0, 0, -900); k = eio(seg(t, 0.4, d)); rx = mx + 9.0 * k
    MI2.place(rx, RACE_Y, -KZ - 0.45, yaw_to(1, 0) - 0.3 * (1 - k), KS); MI2.root.scale = (KS, KS, -KS); skate(MI2, T * 3.4 * (k > 0.02), lean=0.3 * min(1, k * 4)); MI2.face('widegrin')
    cam_set(cam, (mx + 1.5 + 2.5 * k, RACE_Y - 6.5, 8.5), (mx + 3.0 + 3.5 * k, RACE_Y, -1.2), 28, shake=0.002, t=T); under((mx + 3 + 4 * k, RACE_Y - 1, -0.6), (mx + 3 + 4 * k, RACE_Y, -5), 220)
def s07(t, d, T):   # REFLECTION: "My turn."
    mood(0.2, T); snow(T, 0.4); mx = mila_stop_pos(); MI.place(mx, RACE_Y, KZ, yaw_to(1, 0) - 0.3, KS); MI.pose(sL=1.0, sR=1.0, up=-0.9); act(MI, 'lily_scared', T, blink=False, look=(0, 24))
    LACE.location = (0, 0, -900); trapped(MI2, mx + 2.2, RACE_Y - 1.8, T, 'widegrin', 'mila_r', 0.0, yaw=0.3); MI2.pose(aL=2.9, aR=2.9, lean=-0.6, up=1.1)
    k = eout(t / d); hp = head(MI2); cam_set(cam, (hp.x + 0.3, hp.y - 1.3, lerp(4.2, 2.6, k)), (hp.x, hp.y + 0.2, hp.z), 30, roll=0.1, shake=0.003, t=T)
    under((hp.x, hp.y - 1.2, -0.5), hp, 240)
def s08(t, d, T):   # she stood up, smiled... and skated away (no reflection under her any more)
    mood(0.22, T); snow(T, 0.5); mx = mila_stop_pos(); k = eio(seg(t, d * 0.35, d)); LACE.location = (0, 0, -900)
    q_ = min(1, k * 4); MI.place(mx + 10 * k * k, RACE_Y - 1.0 * k, KZ, lerp(yaw_to(-5, 3.4), yaw_to(1, 0) - 2 * math.pi, q_), KS)
    if k < 0.02: MI.pose(up=0.15, aL=0.1, aR=0.1)
    else: skate(MI, T * 3.4, lean=0.3, yaw=lerp(0, -math.pi * 0.85, q_))
    act(MI, 'widegrin', T, blink=False, look=(-20, 0)); N.place(mx - 5.0, RACE_Y + 3.4, KZ, yaw_to(1, -0.6), KS); N.pose(up=-0.1, aL=0.2, aR=0.2); act(N, 'worried', T)
    np_ = head(N); mp = head(MI); v_ = (mp - np_); v_.z = 0; v_.normalize(); pr_ = Vector((-v_.y, v_.x, 0)); cam_set(cam, np_ - v_ * 3.2 + pr_ * 2.4 + Vector((0, 0, 0.6)), mp.lerp(np_, 0.1), 50, fstop=3.0, focus=mp, shake=0.002, t=T); key((mx - 2, RACE_Y - 6, 6), mp, 500)
def s09(t, d, T):   # but under the ice, someone was banging
    mood(0.25, T); snow(T, 0.4); mx = mila_stop_pos(); trapped(MI2, mx, RACE_Y, T, 'lily_scared', None, 1.0, yaw=0.3)
    N.place(mx - 2.6, RACE_Y - 3.8, KZ, yaw_to(0.5, 1), KS); N.pose(up=-0.9, lean=0.25); act(N, 'shocked', T, blink=False, look=(0, 25))
    k = eout(t / d); cam_set(cam, (mx + 1.6, RACE_Y - 3.6 + 1.0 * k, 7.0 - 1.4 * k), (mx, RACE_Y + 0.3, -1.5), 30, roll=-0.08, shake=0.004 + 0.01 * abs(math.sin(T * 9)), t=T)
    under((mx, RACE_Y - 1, -0.6), (mx, RACE_Y, -4), 280)
def s10(t, d, T):   # from UNDER the ice: "Noob! That's not me!"
    mood(0.25, T, uw=True); mx = mila_stop_pos(); yw = 0.3; trapped(MI2, mx, RACE_Y, T, 'lily_scared', 'mila_u', 1.0, yaw=yw); MI2.pose(aL=2.75 - 0.5 * abs(math.sin(T * 9)), aR=2.75 - 0.5 * abs(math.sin(T * 9 + 1.3)), lean=-0.2, up=0.4)
    f = Vector((math.sin(yw), -math.cos(yw), 0)); N.place(mx + f.x * 1.6, RACE_Y + f.y * 1.6, KZ, yaw_to(-f.x, -f.y), KS); N.pose(up=-0.9, lean=0.3); act(N, 'shocked', T, blink=False)
    k = eio(t / d); uview(MI2, yw, lerp(3.4, 2.8, k), 0.3, -0.5, 26, T, -0.1)
def s11(t, d, T):   # I ran to the keeper. He didn't even look up.
    mood(0.3, T); snow(T, 0.8); B = W['board']; tgt = wpos(B, (0.0, -3.8, 0)); st = Vector((tgt.x + 14, tgt.y + 12, 0)); k = seg(t, 0, d)
    p = st.lerp(tgt, k * 0.85); N.place(p.x, p.y, KZ, yaw_to(*(tgt - st).xy), KS); skate(N, T * 4.4, lean=0.5, amp=1.3); act(N, 'scared', T)
    bp = wpos(B, (2.9, -0.9, 0)); KP.place(bp.x, bp.y, 0.3, W['hut'].rotation_euler.z + 0.35, KS); KP.pose(aR=1.7 + 0.12 * math.sin(T * 9), sR=0.35, up=0.1); act(KP, 'grandpa', T, seed=4)
    np_ = head(N); cam_set(cam, np_ + Vector(((st - tgt).x, (st - tgt).y, 0)).normalized() * 6.5 + Vector((0, 0, 1.8)), tgt + Vector((0, 0, 3.0)), 26, shake=0.004, t=T)
def s12(t, d, T):   # KEEPER: "Forty one."
    mood(0.33, T); snow(T, 0.6); B = W['board']; bp = wpos(B, (2.9, -0.9, 0)); hy = W['hut'].rotation_euler.z
    KP.place(bp.x, bp.y, 0.3, hy + 0.35, KS); KP.pose(aR=1.7 + 0.12 * math.sin(T * 9), sR=0.35, up=0.05); act(KP, 'grandpa', T, 'keeper', seed=4, blink=False)
    hp = head(KP); k = eio(t / d); cam_set(cam, wpos(B, (lerp(3.6, 3.1, k), lerp(-5.4, -4.4, k), 4.2)), wpos(B, (1.6, 0, 4.3)), 28, fstop=3.0, focus=hp, shake=0.002, t=T)
    key(wpos(B, (0, -5, 7)), hp, 500, (1.0, 0.8, 0.6))
def s13(t, d, T):   # hours later, at night: Noob alone, still skating
    mood(lerp(0.6, 1.0, eio(t / d)), T, 0.6); snow(T, 1.0); th = 1.0 + T * 0.3; on_loop(N, th, T, seed=0, amp=0.8)
    skate(N, T * 2.6, lean=0.45, amp=0.8, up=-0.3); act(N, 'sad', T, seed=1); mirror(NR, N)
    k = eio(t / d); a = math.radians(lerp(-60, -20, k)); cam_set(cam, (30 * math.cos(a), 30 * math.sin(a) - 6, lerp(14, 8, k)), head(N), 30, shake=0.002, t=T)
def s14(t, d, T):   # my reflection is slowing down... waiting. And something far below opens its eyes.
    mood(1.0, T, 0.6); snow(T, 0.8); th = 1.0 + T * 0.3; on_loop(N, th, T, amp=0.8); skate(N, T * 2.6, lean=0.45, amp=0.8, up=-0.6); act(N, 'scared', T, blink=False, look=(0, 22))
    lag = 0.04 + 0.22 * eio(t / d); x, y, yw = loop_pos(th - lag); NR.place(x, y, -KZ - 0.45, yw, KS); NR.root.scale = (KS, KS, -KS)
    skate(NR, T * 2.6 * (1 - eio(t / d)), lean=0.3 * (1 - eio(t / d))); NR.pose(up=-1.0 * eio(t / d)); NR.face('widegrin')
    BL.place(x, y, -13.5, yw, 1.0); BL.eyes_open(eio(seg(t, d * 0.45, d * 0.9)))
    np_ = head(N); cam_set(cam, Vector((np_.x, np_.y, 0)) + Vector((0, 0, lerp(9, 13, eio(t / d)))) + Vector((math.cos(th) * 3, math.sin(th) * 3, 0)), (x, y, -3.5), 26, roll=0.1, shake=0.003, t=T)
    under((x, y, -1.0), (x, y, -12), lerp(200, 900, eio(t / d)))
def s15(t, d, T):   # "Would you stop?"
    mood(1.0, T, 0.6); snow(T, 1.0); th = 1.0 + T * 0.3; on_loop(N, th, T, amp=0.8); skate(N, T * 2.6, lean=0.35, amp=0.7); act(N, 'scared', T, 'noob', blink=False)
    hp = head(N); fwd = Vector((-math.sin(th), math.cos(th), 0)); k = eio(t / d)
    cam_set(cam, hp + fwd * lerp(4.5, 3.2, k) + Vector((0, 0, 0.2)), hp, 32, fstop=2.6, focus=hp, shake=0.003, t=T); key(hp + fwd * 3 + Vector((1.5, 0, 2.5)), hp, 260, (1.0, 0.75, 0.5))
SH_ = [(0.0, c00), (1.9, s01), (L(2) - 0.1, s02a), (L(2) + 2.0, s02b), (L(3) - 0.1, s03), (L(4) - 0.1, s04), (L(5) - 0.1, s05a), (L(5) + 1.1, s05b), (L(6) - 0.1, s06), (L(7) - 0.1, s07),
       (L(8) - 0.1, s08), (L(9) - 0.1, s09), (L(10) - 0.1, s10), (L(11) - 0.1, s11), (L(12) - 0.1, s12), (L(13) - 0.1, s13), (L(14) - 0.1, s14), (L(15) - 0.1, s15)]
SHOTS = SH_; FB = [round(s * FPS) for s, _ in SHOTS] + [round(END * FPS)]
LAST = [-1]
def apply(f):
    i = max(j for j in range(len(SHOTS)) if FB[j] <= f); T = f / FPS; s0 = FB[i] / FPS; d = (FB[i + 1] - FB[i]) / FPS
    if LAST[0] != i: park(); LAST[0] = i
    SHOTS[i][1](T - s0, d, T)
if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'stills'
    json.dump({'names': [s[1].__name__ for s in SHOTS], 'fb': FB, 'end': END}, open('/home/claude/p14/build/cuts.json', 'w'))
    if mode == 'stills':
        import os
        if os.environ.get('FAST'): SC.render.resolution_percentage = 50
        sel = [int(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else range(len(SHOTS))
        for i in sel:
            f = (FB[i] + FB[i + 1]) // 2; LAST[0] = -1; render_frames(apply, [f], f'/home/claude/p14/out/st/s{i:02d}')
    elif mode == 'frames':
        SC.render.resolution_percentage = 50
        for f in [int(x) for x in sys.argv[2].split(',')]: LAST[0] = -1; render_frames(apply, [f], f'/home/claude/p14/out/st/f{f:04d}')
    elif mode == 'render':
        a, b = int(sys.argv[2]), int(sys.argv[3]); SC.frame_start = FB[a]; SC.frame_end = FB[b] - 1; studio.APPLY[0] = apply
        SC.render.use_overwrite = False; SC.render.use_placeholder = True; SC.render.filepath = '/home/claude/p14/out/fr/g_'; bpy.ops.render.render(animation=True)
    print('DONE', flush=True)
