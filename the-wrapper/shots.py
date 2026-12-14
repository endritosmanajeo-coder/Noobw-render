# THE WRAPPER — "every present you open makes someone disappear" (Noob W, Blender studio). 2026-12-14
import sys, json, math, random, time; sys.path.insert(0, '/home/claude/bl')
from studio import *; import studio
from snowtown import *
from snowtown import _n
from lipsync import letters_to_shapes
import soundfile as sf
TM = json.load(open('/home/claude/p11/build/timing.json')); LN = TM['lines']; END = TM['end']
def L(i): return LN[f'{i:02d}'][0]
def LE(i): return LN[f'{i:02d}'][1]
a_, sr_ = sf.read('/home/claude/p11/build/voice.wav'); hop = sr_ / FPS; nF = int(len(a_) / hop) + 2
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
def idle(ch, T, seed=0.0, **kw):
    kw.setdefault('bob', 0.03 * math.sin(T * 2.2 + seed)); kw.setdefault('aL', 0.05 * math.sin(T * 1.7 + seed)); kw.setdefault('aR', -0.05 * math.sin(T * 1.7 + seed)); ch.pose(**kw)
def jump(t, t0, dur=0.55, h=1.4):
    """anticipation crouch -> airtime -> landing squash. returns (z, squash)"""
    a = t - t0
    if a < -0.16 or a > dur + 0.22: return 0.0, 1.0
    if a < 0: return 0.0, 1 - 0.2 * math.sin(math.pi / 2 * (a + 0.16) / 0.16)
    if a <= dur: u = a / dur; return h * 4 * u * (1 - u), 1 + 0.12 * math.sin(math.pi * u)
    v = (a - dur) / 0.22; return 0.0, 1 - 0.22 * math.sin(math.pi * v)
def squash(ch, sq, base=1.0): k = 1 / math.sqrt(max(0.3, sq)); ch.root.scale = (base * k, base * k, base * sq)
# ---------------- build ----------------
t0 = time.time(); SC = reset_scene((540, 960), 4); _c = SC.cycles; _c.max_bounces = 3; _c.diffuse_bounces = 1; _c.glossy_bounces = 1; _c.transparent_max_bounces = 4; _c.use_light_tree = True; _c.use_adaptive_sampling = False; _c.denoising_prefilter = 'FAST'
WRLD, WBG = sky_world(0.08, 25, 200); SUN = sun(0.3, 25, 200, (0.55, 0.65, 1.0)); RAMP = [n for n in WRLD.node_tree.nodes if n.type == 'VALTORGB'][0].color_ramp.elements
nt = WRLD.node_tree; cr_ = [n for n in nt.nodes if n.type == 'VALTORGB'][0]; b2 = cr_.outputs['Color'].links[0].to_node     # stars on the camera-visible sky
tc_ = _n(nt, 'ShaderNodeTexCoord'); vo = _n(nt, 'ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 260; sr2 = _n(nt, 'ShaderNodeValToRGB'); E_ = sr2.color_ramp.elements
E_[0].position = 0.0; E_[0].color = (1, 1, 1, 1); E_[1].position = 0.045; E_[1].color = (0, 0, 0, 1); nt.links.new(tc_.outputs['Generated'], vo.inputs['Vector']); nt.links.new(vo.outputs['Distance'], sr2.inputs['Fac'])
STARK = _n(nt, 'ShaderNodeMath'); STARK.operation = 'MULTIPLY'; STARK.inputs[1].default_value = 1.0; ad = _n(nt, 'ShaderNodeMix'); ad.data_type = 'RGBA'; ad.blend_type = 'ADD'; ad.inputs['Factor'].default_value = 1.0
nt.links.new(sr2.outputs['Color'], STARK.inputs[0]); nt.links.new(cr_.outputs['Color'], ad.inputs['A']); nt.links.new(STARK.outputs[0], ad.inputs['B']); nt.links.new(ad.outputs['Result'], b2.inputs['Color'])
rng = random.Random(3); W = build_snowtown(rng); WR = Wrapper(); SNOW = W['snowfall']; SCR = W['scraps']
MOON = light('AREA', (20, -20, 60), 0, (0.55, 0.65, 1.0), 60, name='moon'); RED = light('POINT', (0, 0, -50), 0, (1.0, 0.08, 0.1), 2, name='red')
KEY = light('AREA', (0, 0, -50), 0, (1.0, 0.85, 0.7), 3, name='key')
tag(W['rexbox']['root'], ['TO: REX'], (0.6, -1.76, 1.75), 0.42)
rb = W['rexbox']['root']; PPR = paper_mat('#f4f1e8', '#e3dccb', 'stripes', 5.0, 'crumple')
part('rexpaper', (3.1, 3.1, 0.08), (0, 0, 3.4 * 0.82 - 0.06), PPR, rb, bev=0.02)
for k in range(9): obj('crump', sphere_mesh(0.55, 10), (rng.uniform(-1.1, 1.1), rng.uniform(-1.1, 1.1), 3.4 * 0.82 - 0.02), (rng.uniform(0, 3), rng.uniform(0, 3), 0), rb, PPR, scale=(rng.uniform(0.8, 1.3), rng.uniform(0.7, 1.2), 0.45))
REXWRAP = present('rexwrap', (2.6, 2.2, 5.9), (0, 0, -900), 0.0, 0, 0)
STACK = [present(f'stk{k}', s_, (0, 0, -900), 0.0, k + 3, k + 1) for k, s_ in enumerate(((1.5, 1.2, 0.9), (1.2, 1.0, 0.8), (0.9, 0.8, 0.7)))]
BXR = [Ribbon(f'bx_rib{i}', 22, 0.24, ['#c8102e', '#e8c547', '#c8102e', '#efe8d6'][i]) for i in range(4)]
HIDEB = obj('hidebank', sphere_mesh(1.0, 18), (0, 0, -900), (0, 0, 0), None, W['snow'], scale=(4.2, 1.5, 1.6))
CAST = dict(noobw=dict(shirt='#0d69ac', pants='#4b974b', logo='W', phones=True, face='smile'),
            rex=dict(skin='#eab892', shirt='#c0392b', stripe='#f4f1e8', pants='#2c3e50', arms='shirt', hair='glb:slick', hairc='#6b3e1e', face='smug'),
            pip=dict(skin='#ffcc99', shirt='#f5b7b1', pants='#8e7cc3', arms='shirt', hair='glb:pig', hairc='#e8c27a', face='lily'),
            nova=dict(skin='#cc8e69', shirt='#1f2a44', pants='#111111', arms='shirt', hair='glb:bob', hairc='#e8e8f0', face='determined'))
C = {k: Char(k, v) for k, v in CAST.items()}; N, REX, PIP, NOVA = C['noobw'], C['rex'], C['pip'], C['nova']
KC = [('#ffcc99', '#16a085', 'glb:messy', '#5a3620', 'happy'), ('#7c5c46', '#e67e22', 'glb:afro', '#2b1d14', 'grin'), ('#f5cd30', '#9b59b6', 'glb:pony', '#e8c27a', 'kid1'), ('#eab892', '#2980b9', 'glb:spiky', '#b5652a', 'kid2')]
KIDS = [Char(f'k{i}', dict(skin=s, shirt=c, pants='#2c3e50', arms='shirt', hair=h, hairc=hc, face=f)) for i, (s, c, h, hc, f) in enumerate(KC)]
cam = make_cam()
# depth haze on every surface + emissive things only glow (no light sampling)
def make_fog():
    g = D.node_groups.new('FOG', 'ShaderNodeTree')
    g.interface.new_socket('Shader', in_out='INPUT', socket_type='NodeSocketShader'); g.interface.new_socket('Shader', in_out='OUTPUT', socket_type='NodeSocketShader')
    N_ = g.nodes; gi = N_.new('NodeGroupInput'); go = N_.new('NodeGroupOutput'); cd = N_.new('ShaderNodeCameraData'); mr = N_.new('ShaderNodeMapRange'); mr.clamp = True
    pw = N_.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 0.85; mu = N_.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'
    em = N_.new('ShaderNodeEmission'); ms = N_.new('ShaderNodeMixShader'); Lk = g.links.new
    Lk(cd.outputs['View Distance'], mr.inputs['Value']); Lk(mr.outputs['Result'], pw.inputs[0]); Lk(pw.outputs[0], mu.inputs[0]); Lk(mu.outputs[0], ms.inputs['Fac'])
    Lk(gi.outputs[0], ms.inputs[1]); Lk(em.outputs[0], ms.inputs[2]); Lk(ms.outputs[0], go.inputs[0]); return mr, mu, em
FMR, FMU, FEM = make_fog(); NFOG = 0
for m_ in list(D.materials):
    if not m_.use_nodes or m_.name.startswith(('void', 'flake')): continue
    nt_ = m_.node_tree; out_ = next((n for n in nt_.nodes if n.type == 'OUTPUT_MATERIAL'), None)
    if out_ is None or not out_.inputs['Surface'].is_linked: continue
    b_ = nt_.nodes.get('Principled BSDF')
    if b_ is not None and not b_.inputs['Emission Strength'].is_linked and b_.inputs['Emission Strength'].default_value > 1.5: continue
    src_ = out_.inputs['Surface'].links[0].from_socket; gn_ = nt_.nodes.new('ShaderNodeGroup'); gn_.node_tree = D.node_groups['FOG']
    nt_.links.new(src_, gn_.inputs[0]); nt_.links.new(gn_.outputs[0], out_.inputs['Surface']); NFOG += 1
for m_ in D.materials: m_.cycles.emission_sampling = 'NONE'
def fog(start, end, dens, col): FMR.inputs['From Min'].default_value = start; FMR.inputs['From Max'].default_value = end; FMU.inputs[1].default_value = dens; FEM.inputs['Color'].default_value = (*col, 1)
print('built', round(time.time() - t0, 1), 'objects', len(D.objects), 'fog', NFOG, flush=True)
# ---------------- world state ----------------
NIGHT_SKY = ((0.05, 0.07, 0.16), (0.005, 0.008, 0.03)); HOR_SKY = ((0.07, 0.025, 0.06), (0.008, 0.0, 0.01)); DAY_SKY = ((0.78, 0.86, 0.95), (0.3, 0.5, 0.82))
DARK = {0: L(6) + 1.95, 5: 3.05}
for k, hi in enumerate((1, 9, 2, 8, 3, 7)): DARK[hi] = L(7) + 0.35 + k * 0.42
def mood(day=0.0, horror=0.0, T=0.0, flick=0.0):
    sky = [lerp(lerp(NIGHT_SKY[j], HOR_SKY[j], horror), DAY_SKY[j], day) for j in range(2)]; RAMP[0].color = (*sky[0], 1); RAMP[1].color = (*sky[1], 1)
    WBG.inputs['Strength'].default_value = lerp(0.08, 0.75, day); STARK.inputs[1].default_value = (1 - day) * (1 - 0.5 * horror)
    SUN.data.energy = lerp(0.3, 2.4, day); SUN.data.color = lerp((0.55, 0.65, 1.0), (1.0, 0.93, 0.82), day); MOON.data.energy = lerp(lerp(26000, 13000, horror), 0, day)
    fl = 1.0 if flick <= 0 else (0.25 + 0.75 * (math.sin(T * 41) > -0.3) * (math.sin(T * 13) > -0.6))
    on = (1 - day) * fl; set_bulbs(lerp(lerp(1.0, 0.45, horror), 0.35, day) * fl)
    for Lp in W['lamps']: Lp.data.energy = 900 * (1 - day) * lerp(1, 0.6, horror) * fl
    W['treeL'].data.energy = 9000 * on * (1 - 0.6 * horror); W['starL'].data.energy = 3000 * on; RED.data.energy = 0
    for i, h in enumerate(W['houses']):
        k = clamp((T - DARK[i]) / 0.18) if i in DARK else 0.0
        if k > 0 and k < 1: k = float(int(T * 40) % 2)                 # flicker while dying
        h.set_dark(max(k, day, 0.0 if horror < 0.5 else 0.6 * horror), 1 - day)
    SC.view_settings.exposure = lerp(lerp(0.35, 0.15, horror), 0.0, day)
    hc = RAMP[0].color; ws = WBG.inputs['Strength'].default_value
    fog(lerp(lerp(24, 18, horror), 40, day), lerp(lerp(170, 120, horror), 260, day), lerp(lerp(0.55, 0.72, horror), 0.42, day), (hc[0] * ws * 1.1, hc[1] * ws * 1.1, hc[2] * ws * 1.1))
def snow(T, dens=1.0): SNOW.update(cam, T, dens=dens, glow=lerp(0.8, 0.25, 0))
def helix(cx, cy, z0, z1, R, n, ph, grow, start):
    out = []
    for j in range(n):
        u = j / (n - 1)
        if u > grow: out.append(out[-1] if out else start); continue
        a = ph + u * 9.0; out.append((cx + math.cos(a) * R, cy + math.sin(a) * R, z1 + (z0 - z1) * u))
    return out
def bxr_hide():
    for r_ in BXR: r_.hide(True)
def park():
    park_all(); WR.hide(True); bxr_hide(); SCR.burst((0, 0, 0), -1)
    for p_ in W['presents']: p_['root'].scale = (1, 1, 1)
    for s_ in STACK: s_['root'].location = (0, 0, -900)
    REXWRAP['root'].location = (0, 0, -900); REXWRAP['root'].scale = (1, 1, 1); HIDEB.location = (0, 0, -900)
    W['pipbox']['root'].location = (0, 0, -900); W['youbox']['root'].location = (0, 0, -900); W['pslit'].scale = (0, 1, 1)
    for e in W['peyes']: e.scale = (0, 0, 0)
    W['rexbox']['lid'].rotation_euler = (0, 0, 0); W['noobbox']['lid'].rotation_euler = (0, 0, 0)
    for e in W['neyes']: e.scale = (0, 0, 0)
    W['rexbox']['root'].location = (TC.x + 6.0, TC.y - 18.0, 0); W['rexbox']['root'].scale = (1, 1, 1); KEY.data.energy = 0; KEY.location = (0, 0, -50)
def key(pos, look, e=2500, col=(1.0, 0.85, 0.7)):
    KEY.location = pos; KEY.data.energy = e; KEY.data.color = col; d_ = Vector(look) - Vector(pos); KEY.rotation_euler = d_.to_track_quat('-Z', 'Y').to_euler()
WHOLE = None
def wr_head(T, base=0.0, amp=0.55, step=0.55):
    """bird-like head: holds, then snaps to a new angle"""
    k = int(T / step); u = (T - k * step) / step; r1 = random.Random(k).uniform(-1, 1); r0 = random.Random(k - 1).uniform(-1, 1)
    return base + amp * (r0 + (r1 - r0) * clamp(u / 0.18))
# ---------------- shots ----------------
def c00(t, d, T):   # cold open: The Wrapper lunges at the lens
    mood(horror=1, T=T); WR.place(-30, -60, 0, 0.0, 0.75); WR.pose(tilt=0.35 * math.sin(T * 30), hup=-0.25, arms=((1.5, 0.3, 0.3), (1.5, 0.3, 0.3))); WR.ribbons(T, amp=1.2, target=(-30, -75, 10), reach=0.7)
    bpy.context.view_layer.update(); hp = WR.head.matrix_world.translation; k = ein(t / d)
    cam_set(cam, hp + Vector((0.3, -7.5 + 4.6 * k, 0.8)), hp + Vector((0, 0, 0.85)), 32, roll=0.12, shake=0.03, t=T); key(hp + Vector((2, -4, 3)), hp, 900, (1.0, 0.3, 0.3)); snow(T)
def s01a(t, d, T):  # crane down from the stars onto the town square
    mood(T=T); k = eio(t / d); cam_set(cam, lerp((0, -48, 46), (2, -26, 14), k), lerp((0, 40, 30), (0, 30, 10), k), 24, shake=0.001, t=T); snow(T)
def s01b(t, d, T):  # a present pops open... and a house goes dark behind it
    mood(T=T); p = W['presents'][3]['root']; P = p.location; SCR.burst((P.x, P.y, 1.2), t - 0.25)
    for i_, k_ in enumerate(KIDS[:2]): k_.place(P.x - 1.8 + 3.6 * i_, P.y - 2.8, 0, math.pi + (0.4 if i_ else -0.4)); act(k_, 'happy', T, seed=i_); idle(k_, T, aL=1.3, aR=1.3)
    k = eio(t / d); cam_set(cam, lerp((P.x + 3.0, P.y - 9.5, 6.2), (P.x + 2.2, P.y - 7.5, 5.6), k), (P.x - 2, P.y + 6, 2.0), 28, shake=0.002, t=T); snow(T)
def s02(t, d, T):   # nobody stops opening them
    mood(T=T); SCR.burst((4, 16.5, 1.0), (t % 0.9) - 0.05)
    for i_, k_ in enumerate(KIDS):
        x, y = (-0.5 + i_ * 3.2, 13.6 - (i_ % 2) * 0.8); k_.place(x, y, 0, math.pi + 0.3 * math.sin(i_)); act(k_, ['grin', 'happy'][i_ % 2], T, seed=i_)
        k_.pose(aL=1.2 + 0.4 * math.sin(T * 14 + i_), aR=1.2 - 0.4 * math.sin(T * 14 + i_), lean=0.25, bob=-0.2)
    a = 0.4 + t * 0.35; cam_set(cam, (5 + math.sin(a) * 11, 8 - math.cos(a) * 9, 4.8), (4, 15, 3.0), 28, shake=0.006, t=T); snow(T)
def s03a(t, d, T):  # every night, new presents appear
    mood(T=T); P_ = W['presents']
    for i_, p_ in enumerate(P_): s_ = back(seg(t, 0.05 + i_ * 0.055, 0.3 + i_ * 0.055), 1.5); p_['root'].scale = (max(0.001, s_),) * 3
    k = eio(t / d); cam_set(cam, lerp((0, -2, 9), (0, 1, 8), k), (0, 22, 3.5), 26, shake=0.001, t=T); snow(T)
def s03b(t, d, T):  # ...with our names on them (the tag on the giant box)
    mood(T=T); bpy.context.view_layer.update(); tg = W['noobbox']['root'].matrix_world @ Vector((2.0, -3.58, 3.6)); k = eio(t / d)
    cam_set(cam, tg + Vector((-0.9, -6.8, 0.9)).lerp(Vector((-0.5, -4.6, 0.5)), k), tg, 45, fstop=2.0, focus=tg, shake=0.002, t=T); key(tg + Vector((-2, -4, 2)), tg, 450); snow(T)
def s04(t, d, T):   # REX: "Twelve presents! All mine!"
    mood(T=T); z, sq = jump(t, 2.1, 0.5, 1.2); REX.place(6, 6, z, 0.15); squash(REX, sq); act(REX, 'grin' if t < 2.0 else 'widegrin', T, 'rex', seed=3)
    REX.pose(aL=1.3, aR=1.3, sL=0.3, sR=0.3, up=0.12, bob=-0.25 * (sq < 1))
    bpy.context.view_layer.update(); hp = REX.root.matrix_world.translation
    for k_, s_ in enumerate(STACK): s_['root'].location = (hp.x + 0.15 * (k_ - 1) + 0.9, hp.y - 1.6, hp.z + 1.3 + [0, 0.85, 1.55][k_] * sq); s_['root'].rotation_euler = (0, 0, 0.2 * k_)
    k = eio(t / d); cam_set(cam, lerp((7.5, -3.5, 3.2), (6.8, -1.0, 4.0), k), (6, 6, 4.3 + z * 0.6), 34, shake=0.004, t=T, fstop=2.8); key((10, 0, 9), (6, 6, 4)); snow(T)
def s05(t, d, T):   # that's Rex. He opens everything. (Noob W deadpan in the foreground)
    mood(T=T); REX.place(7, 13.3, 0, math.pi + 0.3); act(REX, 'widegrin', T, seed=3); REX.pose(aL=1.4 + 0.5 * math.sin(T * 16), aR=1.4 - 0.5 * math.sin(T * 16), lean=0.3)
    SCR.burst((7.8, 15.2, 1.4), (t % 0.8) - 0.05); N.place(2.6, 5.5, 0, -0.5); act(N, 'smile' if t < 0.6 else 'sleep', T, 'noob', seed=1); idle(N, T, yaw=0.35, up=0.05)
    k = eio(t / d); cam_set(cam, lerp((0.8, 0.8, 4.4), (1.3, 1.6, 4.5), k), (5.5, 11, 4.2), 30, fstop=3.2, focus=(2.6, 5.5, 4.6), shake=0.002, t=T); key((-1, 1, 8), (2.6, 5.5, 4.5), 1500); snow(T)
def s06a(t, d, T):  # PIP: "Rex... the Millers' house just went dark."
    mood(T=T); REX.place(7.2, 13.0, 0, math.pi + 0.3); act(REX, 'widegrin', T, seed=3); REX.pose(aL=1.4 + 0.4 * math.sin(T * 14), aR=1.4, lean=0.3)
    PIP.place(5.0, 10.3, 0, -0.5, 0.82); act(PIP, 'lily_scared', T, 'pip', look=(14, 0), seed=5); PIP.pose(aR=1.5, sR=0.2 + 0.15 * math.sin(T * 9), yaw=0.5, up=0.05)
    k = eio(t / d); cam_set(cam, lerp((2.6, 6.0, 3.3), (3.0, 6.8, 3.4), k), (5.0, 10.3, 3.5), 38, fstop=2.6, shake=0.002, t=T); key((2, 7, 7), (5, 10.3, 3.5), 1500); snow(T)
def s06b(t, d, T):  # the Millers' windows die
    mood(T=T); h = W['houses'][0].root.location; k = eio(t / d)
    cam_set(cam, lerp((22, 6, 4.0), (26, 4.8, 4.3), k), (h.x, h.y, 4.0), 32, shake=0.002, t=T); snow(T)
def s07(t, d, T):   # every present Rex opened, another house went dark
    mood(T=T); REX.place(7.2, 13.0, 0, math.pi + 0.3); act(REX, 'widegrin', T, seed=3); REX.pose(aL=1.4 + 0.5 * math.sin(T * 14), aR=1.4, lean=0.3)
    SCR.burst((7.6, 15.0, 1.4), ((t - 0.3) % 0.42)); k = eio(t / d)
    cam_set(cam, lerp((-8, -24, 38), (-4, -12, 44), k), (0, 26, 0), 22, shake=0.001, t=T); snow(T, 0.7)
def s08(t, d, T):   # NOVA steps out of the dark: "Stop opening them. You're feeding it."
    mood(T=T); y = lerp(-1.5, 1.2, eout(seg(t, 0, 0.9))); NOVA.place(-1.5, y, 0, 0.1); act(NOVA, 'determined', T, 'nova', blink=False)
    (NOVA.walk(T * 6, 0.3) if t < 0.9 else idle(NOVA, T, up=0.05)); key((-5, -4, 6), (-1.5, 1, 4.5), 2200, (0.7, 0.8, 1.0))
    k = eio(t / d); cam_set(cam, lerp((-0.2, -6.5, 4.4), (-0.6, -5.0, 4.6), k), (-1.5, y, 4.4), 40, fstop=2.4, shake=0.001, t=T); snow(T)
def s09(t, d, T):   # She moved here last Christmas. Nobody remembers her moving in.
    mood(T=T); NOVA.place(-1.5, 1.2, 0, 0.1); act(NOVA, 'determined', T, blink=False); NOVA.pose(up=0.04)
    N.place(2.0, -1.4, 0, -0.75); act(N, 'worried', T, 'noob', look=(-16, 0) if t > 0.8 else (0, 0), seed=1); idle(N, T, yaw=-0.35)
    k = eio(t / d); cam_set(cam, lerp((3.9, -5.6, 4.9), (2.9, -4.6, 4.8), k), (0.2, 0.6, 4.5), 32, fstop=3.0, focus=(-1.5, 1.2, 4.6), shake=0.001, t=T); key((-5, -4, 6), (-1.5, 1, 4.5), 2200, (0.7, 0.8, 1.0)); snow(T)
def s10(t, d, T):   # NOVA close: "Never open the one with your name on it." — her eyes slide to the giant box
    mood(T=T); NOVA.place(-1.5, 1.2, 0, 0.1); act(NOVA, 'determined', T, 'nova', look=(-18, -6) if t > 1.2 else (0, 0), blink=False); NOVA.pose(up=0.03, yaw=-0.12 * eio(seg(t, 1.2, 1.6)))
    k = eio(t / d); cam_set(cam, lerp((-1.1, -2.9, 4.75), (-1.3, -2.4, 4.72), k), (-1.5, 1.2, 4.68), 50, fstop=2.0, focus=(-1.5, 0.6, 4.7), shake=0.001, t=T); key((-4, -3, 6), (-1.5, 1, 4.6), 1400, (0.7, 0.8, 1.0)); snow(T)
def s11(t, d, T):   # Rex found the one with his name on it
    mood(T=T); REX.place(5.6, 8.6, 0, math.pi * (1 - eio(seg(t, 0.2, 0.7))) + 0.0); act(REX, 'shocked', T, look=(0, -8), seed=3); REX.pose(up=-0.1)
    k = eio(t / d); cam_set(cam, lerp((10, 2, 3.4), (9, 3.6, 3.6), k), (6, 10.5, 2.6), 30, shake=0.002, t=T); key((10, 4, 8), (6, 10, 2), 2000); snow(T)
def s12(t, d, T):   # REX: "It's the biggest one yet!" — he jumps
    mood(T=T); z, sq = jump(t, 0.55, 0.45, 1.1); REX.place(5.6, 8.6, z, 0.0); squash(REX, sq); act(REX, 'widegrin', T, 'rex', seed=3); REX.pose(sL=2.6 * (z > 0.05) + 0.3, sR=2.6 * (z > 0.05) + 0.3, bob=-0.3 * (sq < 0.95))
    k = eio(t / d); cam_set(cam, lerp((6.2, 2.6, 2.6), (6.0, 3.3, 2.8), k), (5.6, 8.6, 4.2 + 0.5 * z), 32, shake=0.006, t=T, fstop=3); key((8, 3, 8), (5.6, 8.6, 4)); snow(T)
def s13a(t, d, T):  # he opens it
    mood(T=T); lid = W['rexbox']['lid']; lid.rotation_euler = (-1.7 * back(seg(t, 0.3, 0.75), 1.3), 0, 0); SCR.burst((6, 12, 3.2), t - 0.35)
    REX.place(5.8, 9.3, 0, math.pi); act(REX, 'widegrin', T, seed=3); REX.pose(aL=1.6 - 0.8 * seg(t, 0.3, 0.6), aR=1.6 - 0.8 * seg(t, 0.3, 0.6), up=-0.3, lean=0.15)
    k = eio(t / d); cam_set(cam, lerp((1.5, 5.5, 6.0), (2.2, 6.6, 6.2), k), (6, 11.5, 3.0), 30, shake=0.003, t=T); key((2, 6, 9), (6, 11, 3)); snow(T)
def s13b(t, d, T):  # POV into the box: just paper
    mood(T=T); W['rexbox']['lid'].rotation_euler = (-1.7, 0, 0); k = eio(t / d)
    cam_set(cam, lerp((6.1, 10.4, 7.6), (6.05, 11.0, 6.4), k), (6.0, 12.1, 2.7), 36, roll=0.05, shake=0.002, t=T); key((6, 9, 9), (6, 12, 2.6), 350); snow(T, 0.5)
def s14(t, d, T):   # then the paper wrapped him
    mood(T=T); W['rexbox']['lid'].rotation_euler = (-1.9, 0, 0); top = (6.0, 12.0, 3.0)
    if t < 1.05: REX.place(5.8, 9.3, 0, 0.0); act(REX, 'shocked', T, look=dart(T, 3)); REX.pose(sL=0.4, sR=0.4, aL=0.3, aR=0.3, lean=-0.1 - 0.15 * seg(t, 0.2, 0.8), bob=0.05)
    g = eout(seg(t, 0.05, 0.85))
    for i_, r_ in enumerate(BXR):
        r_.hide(t > 1.1); r_.set(helix(5.8, 9.3, 6.6, 0.4, 1.7 - 0.4 * g, r_.n, i_ * math.pi / 2 + T * 5, g, top))
    w = back(seg(t, 0.85, 1.15), 1.4); REXWRAP['root'].location = (5.8, 9.3, 0) if w > 0.001 else (0, 0, -900); REXWRAP['root'].scale = (max(0.001, w),) * 3
    cam_set(cam, (9.5, 1.5, 4.2), (5.8, 9.3, 3.6), 30, shake=0.01 + 0.02 * (0.8 < t < 1.2), t=T); key((9, 3, 9), (5.8, 9.3, 3)); snow(T)
def s15(t, d, T):   # PIP: "Rex?! REX!"
    mood(T=T); W['rexbox']['lid'].rotation_euler = (-1.9, 0, 0); REXWRAP['root'].location = (5.8, 9.3, 0); REXWRAP['root'].rotation_euler = (0, 0, 0.04 * math.sin(T * 9))
    x = lerp(1.0, 4.0, eout(seg(t, 0, 0.8))); PIP.place(x, 7.4, 0, -1.9, 0.82); act(PIP, 'lily_scared', T, 'pip', seed=5); (PIP.run(T * 12) if t < 0.8 else PIP.pose(aL=1.5, aR=1.5, sL=0.4, sR=0.4))
    N.place(-0.8, 4.2, 0, -0.6); act(N, 'scared', T, look=(16, 0), seed=1); idle(N, T); NOVA.place(-2.6, 5.3, 0, -0.4); act(NOVA, 'determined', T, blink=False); NOVA.pose()
    cam_set(cam, (2.6, -3.5, 4.4), (4.0, 8.0, 3.8), 30, shake=0.008, t=T, roll=-0.04); key((4, -2, 8), (4, 8, 3)); snow(T)
def s16(t, d, T):   # next morning: a new present under the tree
    mood(day=1, T=T); W['rexbox']['lid'].rotation_euler = (-1.9, 0, 0); W['pipbox']['root'].location = (1.8, 13.2, 0); W['pipbox']['root'].rotation_euler = (0, 0, 0.15)
    REXWRAP['root'].location = (10.5, 13.0, 0); REXWRAP['root'].rotation_euler = (0, 0, -0.3)
    k = eio(t / d); cam_set(cam, lerp((3.5, -14, 6.5), (2.8, -6, 4.0), k), (2.0, 16, 2.0), 30, shake=0.001, t=T); snow(T, 0.45)
def s17(t, d, T):   # "To Pip. From Rex."
    mood(day=1, T=T); pb = W['pipbox']['root']; pb.location = (1.8, 13.2, 0); pb.rotation_euler = (0, 0, 0.15); bpy.context.view_layer.update()
    tg = pb.matrix_world @ Vector((0.3, -0.71, 0.42)); k = eio(t / d)
    cam_set(cam, tg + Vector((-0.5, -2.6, 0.3)).lerp(Vector((-0.2, -1.6, 0.15)), k), tg, 50, fstop=2.0, focus=tg, shake=0.001, t=T); snow(T, 0.45)
def s18(t, d, T):   # that's when we saw it — night falls, the lights stutter
    mood(horror=1, T=T, flick=1); REXWRAP['root'].location = (10.5, 13.0, 0)
    for ch, x, kind, sd in ((N, -1.2, 'scared', 1), (PIP, 1.0, 'lily_scared', 5), (NOVA, 3.2, 'determined', 7)):
        ch.place(x, 2.5, 0, math.pi + 0.35, 0.82 if ch is PIP else 1.0); act(ch, kind, T, look=(0, -10), seed=sd); ch.pose(up=0.35 * eio(seg(t, 0.1, 0.5)))
    cam_set(cam, (1.0, 8.5, 3.0), (1.0, 2.5, 4.6), 30, roll=0.05, shake=0.004, t=T); key((1, 7, 6), (1, 2.5, 4.5), 1800, (1.0, 0.4, 0.4)); snow(T)
def s19(t, d, T):   # THE WRAPPER rises beside the tree
    mood(horror=1, T=T, flick=1); u = eout(seg(t, 0, 0.75)); WR.place(17, 30, 0, -0.9, 0.78)
    WR.pose(hz=lerp(2.5, 7.6, u), lean=lerp(1.2, 0.05, u), tilt=wr_head(T, 0.2), hup=lerp(-0.8, 0.15, u), arms=((lerp(0.2, 0.9, u), lerp(0.1, 0.6, u), 0.5), (lerp(0.2, 0.7, u), lerp(0.1, 0.8, u), 0.4)), legs=((lerp(1.2, 0, u), lerp(2.2, 0, u)), (lerp(1.2, 0, u), lerp(2.2, 0, u))))
    WR.ribbons(T, amp=1.0, grow=lerp(0.2, 1.0, u)); RED.location = (12, 20, 3); RED.data.energy = 9000
    cam_set(cam, (11.5, 15.5, 1.0), (16.5, 29, 8.5), 20, roll=-0.06, shake=0.006 + 0.02 * (t < 0.3), t=T); snow(T)
def s20a(t, d, T):  # NOVA, hiding: "Don't move. It hunts the sound of tearing paper."
    mood(horror=1, T=T); HIDEB.location = (-5, 3.2, 0)
    for ch, x, kind, sd in ((N, -7.4, 'scared', 1), (NOVA, -5.0, 'determined', 7), (PIP, -2.8, 'lily_scared', 5)):
        ch.place(x, 0.8, 0, math.pi, 0.82 if ch is PIP else 1.0); act(ch, kind, T, 'nova' if ch is NOVA else None, look=dart(T, sd) if ch is not NOVA else (0, 0), seed=sd, blink=ch is not NOVA); ch.pose(bob=-0.9, lL=1.0, lR=1.0, up=0.1)
    NOVA.pose(bob=-0.9, lL=1.0, lR=1.0, aR=2.2, sR=0.1, up=0.0, yaw=0.0)
    k = eio(t / d); cam_set(cam, lerp((-4.6, 5.2, 4.3), (-4.8, 4.6, 4.1), k), (-5.0, 0.8, 3.0), 36, fstop=2.6, focus=(-5.0, 0.8, 3.1), shake=0.002, t=T); key((-5, 6, 7), (-5, 1, 3), 900, (0.6, 0.7, 1.0)); snow(T)
def s20b(t, d, T):  # its head tilts like a bird, ribbons sniffing the air
    mood(horror=1, T=T); WR.place(14, 22, 0, -1.2, 0.78); WR.pose(tilt=wr_head(T, 0, 0.7, 0.45), hyaw=wr_head(T + 9, 0, 0.5, 0.6), hup=0.1, arms=((0.3, 0.3, 0.6), (0.2, 0.4, 0.5)), lean=0.15)
    WR.ribbons(T, amp=1.1); bpy.context.view_layer.update(); hp = WR.head.matrix_world.translation; RED.location = hp + Vector((3, -4, -2)); RED.data.energy = 3000
    k = eio(t / d); cam_set(cam, hp + Vector((-5.5, -6.5, -1.5)).lerp(Vector((-4.2, -5.0, -1.0)), k), hp + Vector((0, 0, -0.5)), 34, roll=0.07, shake=0.002, t=T); snow(T)
def s21a(t, d, T):  # Pip's present starts tearing... from the inside
    mood(horror=1, T=T); PIP.place(-2.8, 0.8, 0, 0.0, 0.82); act(PIP, 'lily_scared', T, look=(0, 14), seed=5); PIP.pose(aL=1.2, aR=1.2, bob=-0.4, up=-0.25)
    pb = W['pipbox']['root']; bpy.context.view_layer.update(); hp = PIP.root.matrix_world.translation; pb.location = (hp.x, hp.y - 1.15, 1.9); pb.rotation_euler = (0.1, 0, 0); pb.scale = (0.8,) * 3
    W['pslit'].scale = (max(0.001, eout(seg(t, 0.3, 1.3))), 1, 1 + 2 * seg(t, 0.8, 1.4))
    for e in W['peyes']: e.scale = (1,) * 3 if t > 1.0 else (0, 0, 0)
    k = eio(t / d); tgt = Vector((hp.x - 0.2, hp.y - 1.7, 2.6)); cam_set(cam, tgt + Vector((0.6, -3.0, 0.8)).lerp(Vector((0.3, -2.0, 0.5)), k), tgt, 40, fstop=2.4, focus=tgt, shake=0.003 + 0.004 * t, t=T); key(tgt + Vector((1, -3, 3)), tgt, 700, (1.0, 0.5, 0.5)); snow(T)
def s21b(t, d, T):  # its head SNAPS toward them
    mood(horror=1, T=T); WR.place(14, 22, 0, -1.2, 0.78); sn = eout(seg(t, 0.15, 0.3)); WR.pose(tilt=0.6 * (1 - sn), hyaw=lerp(0.5, -0.45, sn), hup=0.05, lean=0.25 * sn, arms=((0.3 + 0.8 * sn, 0.3, 0.6), (0.2 + 0.8 * sn, 0.4, 0.5)))
    WR.ribbons(T, amp=1.2, target=(-4, 1, 3), reach=0.6 * sn); bpy.context.view_layer.update(); hp = WR.head.matrix_world.translation; RED.location = hp + Vector((3, -4, -2)); RED.data.energy = 4000
    cam_set(cam, hp + Vector((-3.6, -4.2, -0.6)).lerp(Vector((-2.6, -3.0, -0.3)), eout(seg(t, 0.15, 0.4))), hp + Vector((0, 0, 0.3)), 34, roll=0.1, shake=0.004 + 0.03 * (0.15 < t < 0.4), t=T); snow(T)
def s22(t, d, T):   # WE RAN — it crawls after us
    mood(horror=1, T=T); y0 = -2 - t * 10.5
    for ch, x, kind, sd in ((N, -1.2, 'scared', 1), (PIP, 0.8, 'lily_scared', 5), (NOVA, 2.6, 'determined', 7)):
        ch.place(x, y0 - (0.6 if ch is NOVA else 0), 0, 0.0, 0.82 if ch is PIP else 1.0); ch.run(T * 13 + sd); act(ch, kind, T, look=(0, 0), seed=sd)
    WR.place(0.5, y0 + 11 - 1.5 * t, 0, 0.0, 0.78); WR.crawl(T * 11, 1.0); WR.ribbons(T, amp=1.3, target=(0, y0, 3), reach=0.5)
    cam_set(cam, (0.6, y0 - 7.5, 2.3), (0.6, y0 + 3, 3.6), 24, roll=-0.05 + 0.03 * math.sin(T * 7), shake=0.018, t=T); snow(T)
def s23(t, d, T):   # but the biggest present had my name on it
    mood(horror=1, T=T); x = -3.4; y = lerp(-1.5, 3.2, eout(seg(t, 0, 0.8))); N.place(x, y, 0, math.pi); act(N, 'scared', T, seed=1); (N.run(T * 12) if t < 0.8 else N.pose(up=0.45 * eio(seg(t, 0.8, 1.4))))
    k = eio(t / d); cam_set(cam, lerp((-1.9, -4.6, 1.3), (-2.3, -3.2, 1.1), k), (-4.5, 10.5, 5.0), 24, roll=0.04, shake=0.003, t=T); key((-1, 2, 9), (-4.5, 8, 4), 2500, (1.0, 0.45, 0.45)); snow(T)
def s24(t, d, T):   # "I didn't open it." — he backs away, shaking his head
    mood(horror=1, T=T); y = 3.2 - 0.9 * eio(seg(t, 0.2, d)); N.place(-3.4, y, 0, 0.0); act(N, 'scared', T, 'noob', look=dart(T, 1), seed=1); idle(N, T, yaw=0.35 * math.sin(T * 9) * (t < 0.9), up=0.05)
    cam_set(cam, (-3.2, y - 3.2, 4.7), (-3.4, y, 4.6), 42, fstop=2.4, focus=(-3.4, y, 4.7), shake=0.003, t=T); key((-1, y - 3, 7), (-3.4, y, 4.5), 1200, (1.0, 0.5, 0.5)); snow(T)
def s25(t, d, T):   # something inside opened it for me
    mood(horror=1, T=T); lid = W['noobbox']['lid']; o = back(seg(t, 0.25, 1.2), 1.2); lid.rotation_euler = (-1.25 * o - 0.03 * math.sin(T * 40) * (t < 0.3), 0, 0)
    for e in W['neyes']: e.scale = (1,) * 3 if t > 0.75 else (0, 0, 0)
    N.place(-3.4, 2.3, 0, math.pi); act(N, 'shocked', T, seed=1); N.pose(up=0.5, lean=-0.15, sL=0.5, sR=0.5)
    bpy.context.view_layer.update(); top = W['noobbox']['root'].matrix_world @ Vector((0, 0, 7.0 * 0.82)); tgt = (-3.4, 2.3, 4.8); g = eout(seg(t, 0.8, d))
    for i_, r_ in enumerate(BXR):
        r_.hide(t < 0.8); r_.set(ribbon_path(np.array(top) + np.array([(i_ - 1.5) * 1.2, -1.5, 0.2]), (0.2 * (i_ - 1.5), -1.0, 0.9), 9.0, r_.n, T, 0.9, 2.4, i_ * 1.7, tgt, 0.75, g))
    k = ein(t / d); cam_set(cam, lerp((-0.5, -3.0, 9.0), (-2.2, 0.5, 10.6), k), (-4.5, 10.5, 5.6), 26, roll=0.06, shake=0.004 + 0.02 * k, t=T); key((-1, 2, 9), (-4.5, 8, 5), 2500, (1.0, 0.4, 0.4)); snow(T)
def s26a(t, d, T):  # "Merry Christmas." — its face, inches away
    mood(horror=1, T=T); WR.place(-30, -60, 0, 0.0, 0.75); WR.pose(tilt=-0.35 + 0.08 * math.sin(T * 3), hup=-0.15); WR.ribbons(T, amp=0.8)
    hole = D.objects['wr_hole']; e_ = EN[min(int(T * FPS), nF - 1)]; hole.scale = (1 + 0.25 * e_, 1, 1.2 * (1 + 0.35 * e_))
    bpy.context.view_layer.update(); hp = WR.head.matrix_world.translation; k = eio(t / d)
    cam_set(cam, hp + Vector((0.2, -5.0, 0.9)).lerp(Vector((0.1, -3.6, 0.85)), k), hp + Vector((0, 0, 0.85)), 40, shake=0.002, t=T); key(hp + Vector((1.5, -4, 2.5)), hp, 600, (1.0, 0.35, 0.35)); snow(T)
def s26b(t, d, T):  # the next morning: one last present under the tree... TO: YOU
    mood(day=1, T=T); yb = W['youbox']['root']; yb.location = (2.5, 12.5, 0); yb.rotation_euler = (0, 0, 0.15); REXWRAP['root'].location = (10.5, 13.0, 0)
    bpy.context.view_layer.update(); tg = yb.matrix_world @ Vector((0.25, -0.75, 0.55)); k = eio(t / d)
    cam_set(cam, tg + Vector((0.4, -7.5, 2.4)).lerp(Vector((0.1, -1.9, 0.35)), k), tg + Vector((0, 0, 0.1 * (1 - k))), lerp(28, 46, k), fstop=lerp(8, 2.2, k), focus=tg, shake=0.001, t=T); snow(T, 0.45)
SH_ = [(0.0, c00), (0.5, s01a), (2.3, s01b), (L(2) - 0.1, s02), (L(3) - 0.1, s03a), (L(3) + 2.1, s03b), (L(4) - 0.1, s04), (L(5) - 0.1, s05), (L(6) - 0.1, s06a), (L(6) + 1.6, s06b),
       (L(7) - 0.1, s07), (L(8) - 0.1, s08), (L(9) - 0.1, s09), (L(10) - 0.1, s10), (L(11) - 0.1, s11), (L(12) - 0.1, s12), (L(13) - 0.1, s13a), (L(13) + 1.3, s13b), (L(14) - 0.1, s14),
       (L(15) - 0.1, s15), (L(16) - 0.15, s16), (L(17) - 0.1, s17), (L(18) - 0.1, s18), (L(19) - 0.1, s19), (L(20) - 0.1, s20a), (L(20) + 2.0, s20b), (L(21) - 0.1, s21a), (L(21) + 1.4, s21b),
       (L(22) - 0.1, s22), (L(23) - 0.1, s23), (L(24) - 0.1, s24), (L(25) - 0.1, s25), (L(26) - 0.1, s26a), (L(26) + 1.25, s26b)]
SHOTS = SH_; FB = [round(s * FPS) for s, _ in SHOTS] + [round(END * FPS)]
LAST = [-1]
def apply(f):
    i = max(j for j in range(len(SHOTS)) if FB[j] <= f); T = f / FPS; s0 = FB[i] / FPS; d = (FB[i + 1] - FB[i]) / FPS
    if LAST[0] != i: park(); LAST[0] = i
    SHOTS[i][1](T - s0, d, T)
if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'stills'
    if mode == 'stills':
        sel = [int(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else range(len(SHOTS))
        for i in sel:
            f = (FB[i] + FB[i + 1]) // 2; LAST[0] = -1; apply(f); bpy.context.view_layer.update(); cp_ = cam.matrix_world.translation
            for o in D.objects:
                if o.type == 'MESH' and o.visible_get() and o.name != 'snowfall':
                    bb = [o.matrix_world @ Vector(c) for c in o.bound_box]; lo = Vector([min(v[j] for v in bb) for j in range(3)]); hi = Vector([max(v[j] for v in bb) for j in range(3)])
                    if all(lo[j] < cp_[j] < hi[j] for j in range(3)): print('CAM INSIDE', i, o.name, flush=True)
            LAST[0] = -1; render_frames(apply, [f], f'/home/claude/p11/out/st/s{i:02d}')
    else:
        a, b = int(sys.argv[2]), int(sys.argv[3]); SC.frame_start = FB[a]; SC.frame_end = FB[b] - 1; studio.APPLY[0] = apply
        SC.render.use_overwrite = False; SC.render.use_placeholder = True; SC.render.filepath = '/home/claude/p11/out/fr/g_'; bpy.ops.render.render(animation=True)
    print('DONE', flush=True)
