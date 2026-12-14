# FUNLAND — "every ride is free" (Noob W, Blender studio). 2026-12-14
import sys, json, math, random, time; sys.path.insert(0, '/home/claude/bl')
from studio import *; import studio
from funland import *
from lipsync import letters_to_shapes
import soundfile as sf
TM = json.load(open('/home/claude/p10/build/timing.json')); LN = TM['lines']; END = TM['end']
def L(i): return LN[f'{i:02d}'][0]
a_, sr_ = sf.read('/home/claude/p10/build/voice.wav'); hop = sr_ / FPS; nF = int(len(a_) / hop) + 2
rms = np.array([np.sqrt(np.mean(a_[int(i * hop):int((i + 1) * hop)] ** 2)) if int(i * hop) < len(a_) else 0 for i in range(nF)])
EN = np.clip(rms / (np.percentile(rms[rms > 0], 90) + 1e-9), 0, 1.5); MOUTH = {}
for w, t0, t1, who in TM['words']:
    sq = letters_to_shapes(w); f0 = int(t0 * FPS); f1 = max(f0 + 1, int(t1 * FPS)); tr = MOUTH.setdefault(who, {})
    for f in range(f0, f1):
        sh = sq[min(len(sq) - 1, int((f - f0) / max(1, f1 - f0) * len(sq)))]
        if sh in 'DCE' and EN[min(f, nF - 1)] < 0.25: sh = 'B'
        tr[f] = sh
def WT(w, n=0): return [x[1] for x in TM['words'] if w in x[0].lower()][n]
def mouth(who, T): return MOUTH.get(who, {}).get(int(T * FPS))
def talk(ch, who, kind, T): ch.face(kind, mouth(who, T))
def idle(ch, T, seed=0.0, **kw):
    kw.setdefault('bob', 0.03 * math.sin(T * 2.2 + seed)); kw.setdefault('aL', 0.04 * math.sin(T * 1.7 + seed)); kw.setdefault('aR', -0.04 * math.sin(T * 1.7 + seed)); ch.pose(**kw)

# ---------------- build ----------------
t0 = time.time(); SC = reset_scene((540, 960), 4); _c = SC.cycles; _c.max_bounces = 3; _c.diffuse_bounces = 1; _c.glossy_bounces = 1; _c.transparent_max_bounces = 4; _c.use_light_tree = True; _c.use_adaptive_sampling = False; _c.denoising_prefilter = 'FAST'
WRLD, WBG = sky_world(0.55, 40, 230); SUN = sun(3.3, 40, 230); rng = random.Random(5); W = build_funland(rng)
RAMP = [n for n in WRLD.node_tree.nodes if n.type == 'VALTORGB'][0].color_ramp.elements
NIGHT = [light('POINT', (18, 40, 9), 0, (1.0, 0.75, 0.45), 3, name='n_car'), light('POINT', (0, 112, 18), 0, (1.0, 0.35, 0.75), 6, name='n_fw'),
         light('POINT', (0, 3, 12), 0, (1.0, 0.8, 0.5), 3, name='n_gate'), light('POINT', (15, 64, 7), 0, (1.0, 0.75, 0.5), 2, name='n_prize'),
         light('AREA', (0, 55, 30), 0, (0.45, 0.5, 1.0), 40, name='n_moon'), light('POINT', (0, 30, 9), 0, (1.0, 0.8, 0.5), 3, name='n_path')]
NIGHT_E = [9000, 30000, 6000, 4000, 9000, 6000]
def mood(k):
    """0 = sunny day, 0.5 = golden hour, 1 = neon night"""
    d = clamp(k * 2); n = clamp(k * 2 - 1)
    RAMP[0].color = (*lerp(lerp(lin('#d6ecff'), lin('#ffb36b'), d), lin('#3a1d5c'), n), 1); RAMP[1].color = (*lerp(lerp(lin('#3f8ee0'), lin('#6b5fb3'), d), lin('#0b0820'), n), 1)
    SUN.data.energy = lerp(lerp(3.3, 2.4, d), 0.15, n); SUN.data.color = lerp(lerp((1.0, 0.95, 0.86), (1.0, 0.62, 0.35), d), (0.6, 0.65, 1.0), n)
    SUN.rotation_euler = (math.radians(90 - lerp(40, 12, d)), 0, math.radians(230)); WBG.inputs['Strength'].default_value = lerp(lerp(0.55, 0.4, d), 0.06, n)
    for Lt, e in zip(NIGHT, NIGHT_E): Lt.data.energy = e * n
    set_bulbs(lerp(0.6, 1.6, k)); SC.view_settings.exposure = lerp(0.0, 0.35, n)
    hc = RAMP[0].color; ws = WBG.inputs['Strength'].default_value
    if 'fog' in globals(): fog(lerp(lerp(35, 30, d), 22, n), lerp(lerp(260, 220, d), 170, n), lerp(lerp(0.5, 0.55, d), 0.72, n), (hc[0] * ws * 1.1, hc[1] * ws * 1.1, hc[2] * ws * 1.1))
CAST = dict(noobw=dict(shirt='#0d69ac', pants='#4b974b', logo='W', phones=True, face='smile'),
            zip=dict(shirt='#2ecc71', pants='#2c3e50', hair='v2_propeller', capc='#e74c3c', face='happy', sleeves=True),
            max=dict(skin='#eab892', shirt='#8e44ad', pants='#1c1c1c', arms='shirt', hair='glb:slick', hairc='#f1c40f', face='cool'),
            ivy=dict(shirt='#f5b7b1', pants='#5d6d7e', hair='glb:long', hairc='#4a2c1a', hairvar=dict(length=1.25), face='worried'))
C = {k: Char(k, v) for k, v in CAST.items()}; N, ZIP, MAX, IVY = C['noobw'], C['zip'], C['max'], C['ivy']
obj('max_chain', torus_mesh(0.62, 0.07), (0, -0.52, 1.55), (1.35, 0, 0), MAX.body, mat('#d4ac0d', 0.25, 0.6, metal=0.9))
HK = ['messy', 'pony', 'afro', 'bob', 'spiky', 'pig', 'long', 'slick', 'messy', 'bob', 'pony', 'afro']; HCOL = ['#5a3620', '#e8c27a', '#2b1d14', '#b5652a', '#f2c94c', '#ff8fc0', '#1e1e24', '#c0392b', '#7a4a2a', '#2a7fd4', '#4a2c1a', '#3b2314']
SK = ['#f5cd30', '#eab892', '#cc8e69', '#7c5c46', '#ffcc99', '#f5cd30']; SH = ['#e74c3c', '#3498db', '#f39c12', '#16a085', '#9b59b6', '#e84393', '#2ecc71', '#34495e']
TP = [Char(f'v{i}', dict(skin=SK[i % 6], shirt=SH[i % 8], pants=['#2c3e50', '#7f8c8d', '#1f3a93', '#5d4037'][i % 4], hair='glb:' + HK[i], hairc=HCOL[i], face=['smile', 'grin', 'happy', 'kid1', 'kid2', 'kid3'][i % 6])) for i in range(12)]
BANDS = {}; BOBJ = {}
def band(ch):
    m = D.materials.new('band_' + ch.name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = 0.35
    BOBJ[ch.name] = part(ch.name + '_band', (1.14, 1.14, 0.34), (0, 0, -1.35), m, ch.sh['L'], bev=0.07); BANDS[ch.name] = b
    part(ch.name + '_buckle', (0.5, 0.16, 0.42), (0, -0.6, -1.35), mat('#f4f1e8', 0.3, 0.5), ch.sh['L'], bev=0.05)
for ch in [N, ZIP, MAX, IVY] + TP: band(ch)
def bands(red, glow=0.0, who=None):
    col = lerp((0.05, 0.8, 0.2), (0.95, 0.02, 0.02), clamp(red))
    for nm, b in BANDS.items():
        if who is None or nm in who: b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = max(glow, 0.35)
GR = Grins(); TED = Teddy(); cam = make_cam()
CAP = empty('zipcap', (0, 0, -900)); obj('capdome', sphere_mesh(0.72, 20), (0, 0, 0), (0, 0, 0), CAP, mat('#e74c3c', 0.4), scale=(1, 1, 0.6))
CAPP = empty('capprop', (0, 0, 0.6), CAP)
for k in range(3): part('cblade', (0.9, 0.16, 0.04), (0.42 * math.cos(k * 2.09), 0.42 * math.sin(k * 2.09), 0), mat(['#f1c40f', '#3498db', '#2ecc71'][k], 0.4), CAPP, rot=(0, 0, k * 2.09), bev=0.02)
CAB6 = [o for o in W['cabins'][6].children[0].children if o.name.startswith('cabin') or o.name.startswith('cabroof')]
CAB6.sort(key=lambda o: o.name.startswith('cabroof'))
for o in CAB6: o['z0'] = o.location.z

def make_fog():
    g = D.node_groups.new('FOG', 'ShaderNodeTree')
    g.interface.new_socket('Shader', in_out='INPUT', socket_type='NodeSocketShader'); g.interface.new_socket('Shader', in_out='OUTPUT', socket_type='NodeSocketShader')
    N_ = g.nodes; gi = N_.new('NodeGroupInput'); go = N_.new('NodeGroupOutput'); cd = N_.new('ShaderNodeCameraData'); mr = N_.new('ShaderNodeMapRange'); mr.clamp = True
    pw = N_.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 0.85; mu = N_.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'
    em = N_.new('ShaderNodeEmission'); ms = N_.new('ShaderNodeMixShader'); Lk = g.links.new
    Lk(cd.outputs['View Distance'], mr.inputs['Value']); Lk(mr.outputs['Result'], pw.inputs[0]); Lk(pw.outputs[0], mu.inputs[0]); Lk(mu.outputs[0], ms.inputs['Fac'])
    Lk(gi.outputs[0], ms.inputs[1]); Lk(em.outputs[0], ms.inputs[2]); Lk(ms.outputs[0], go.inputs[0])
    return mr, mu, em
FMR, FMU, FEM = make_fog(); NFOG = 0
for m_ in list(D.materials):
    if not m_.use_nodes or m_.name.startswith(('throat', 'horse_eye')): continue
    nt_ = m_.node_tree; out_ = next((n for n in nt_.nodes if n.type == 'OUTPUT_MATERIAL'), None)
    if out_ is None or not out_.inputs['Surface'].is_linked: continue
    b_ = nt_.nodes.get('Principled BSDF')
    if b_ is not None and not b_.inputs['Emission Strength'].is_linked and b_.inputs['Emission Strength'].default_value > 1.5: continue
    src_ = out_.inputs['Surface'].links[0].from_socket; gn_ = nt_.nodes.new('ShaderNodeGroup'); gn_.node_tree = D.node_groups['FOG']
    nt_.links.new(src_, gn_.inputs[0]); nt_.links.new(gn_.outputs[0], out_.inputs['Surface']); NFOG += 1
def fog(start, end, dens, col):
    FMR.inputs['From Min'].default_value = start; FMR.inputs['From Max'].default_value = end; FMU.inputs[1].default_value = dens
    FEM.inputs['Color'].default_value = (*col, 1); FEM.inputs['Strength'].default_value = 1.0
for m_ in D.materials: m_.cycles.emission_sampling = 'NONE'          # glow only: nothing emissive is a light source (big speed-up, less noise)
print('fog on', NFOG, 'materials', flush=True)
print('built', round(time.time() - t0, 1), 'objects', len(D.objects), flush=True)

# ---------------- world motion (global time) ----------------
def rides(T, speed=1.0, mouth_k=0.0, turn=None, eyes_k=0.0, heye=0.0):
    ang = (T * 0.12 * speed) if turn is None else turn
    W['wheel'].rotation_euler = (0, ang, 0)
    for i, cp in enumerate(W['cabins']): cp.rotation_euler = (0, -ang + 0.06 * math.sin(T * 1.3 + i) * speed, 0)
    for t in W['teeth']: t.scale = (mouth_k,) * 3
    on = (1, 1, 1) if mouth_k > 0.01 else (0, 0, 0); W['throat'].scale = on; W['gums'].scale = on
    W['throatm'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 2.4 * mouth_k * (0.85 + 0.15 * math.sin(T * 9))
    for k, ep in enumerate(W['eyes']): ep.scale = (eyes_k * 1.3,) * 3; ep.rotation_euler = (0, 0.08 * math.sin(T * 1.7 + k * 2) * eyes_k, 0)
    W['heye'].inputs['Emission Strength'].default_value = heye
    W['cspin'].rotation_euler = (0, 0, T * 0.5)
    for i, (hz, hp) in enumerate(W['horses']): hz.location = (0, 0, 3.6 + 0.6 * math.sin(T * 2.2 + i * 0.8)); hz.rotation_euler = (0, 0, 0)
    CAPP.rotation_euler = (0, 0, T * 14)
def coaster(u):
    P = W['coaster_pts']; u = clamp(u, 0, 0.9999) * (len(P) - 1); i = int(u); f = u - i; p = P[i].lerp(P[i + 1], f); d = P[i + 1] - P[i]
    W['car'].location = p + Vector((0, 0, 0.3)); W['car'].rotation_euler = (math.atan2(d.z, d.y), 0, 0); return p
def crowd(T, area='plaza', wave=False, face=None, look=None, turn=0.0):
    spots = [(-10, 30), (-6, 34), (7, 28), (11, 33), (-12, 48), (-4, 52), (5, 50), (12, 47), (-9, 62), (3, 66), (-14, 70), (9, 74)]
    for i, c in enumerate(TP):
        x, y = spots[i]; yaw = math.pi + 0.4 * math.sin(i)
        if look is not None: tg = math.atan2(-(look[0] - x), (look[1] - y)) % (2 * math.pi); yaw = yaw + (tg - yaw) * clamp(turn + 0.06 * math.sin(i * 1.7) * (0 < turn < 1))
        c.place(x, y, 0, yaw); c.face(face or c.spec.get('face', 'smile'))
        if wave: idle(c, T, seed=i, aR=2.6 + 0.35 * math.sin(T * 7 + i), sR=0.3)
        else: idle(c, T, seed=i, yaw=0.3 * math.sin(T * 0.7 + i))
def wrist(ch):
    bpy.context.view_layer.update(); return BOBJ[ch.name].matrix_world.translation.copy()
def park():
    park_all(); GR.place(0, 0, z=-900); TED.place(0, 0, -900); W['car'].location = (0, 0, -900); CAP.location = (0, 0, -900)
    W['gate'].location = (0, 0, 0); W['wall'].location = (0, 0, -900)
    for o in CAB6: o.scale = (1, 1, 1); o.location.z = o['z0']

# ---------------- shots ----------------
def s01(t, d, T):   # hook: Noob W hops for joy on "free"
    mood(0); rides(T); bands(0.0, 0.2); crowd(T); u = seg(t, WT('free') - 0.12, WT('free') + 0.36); hop = math.sin(math.pi * u) if 0 < u < 1 else 0.0
    N.place(0.8, 4, 1.0 * hop, 0.1); N.face('smile' if t < 1.0 else 'grin')
    idle(N, T, aL=1.6 * eio(seg(t, 0.4, 1.0)) * (1 - hop), sL=0.2 + 2.2 * hop, sR=2.2 * hop, lL=0.6 * hop, lR=-0.3 * hop, up=0.05 + 0.15 * hop)
    k = eout(t / d); cam_set(cam, lerp((2.4, -4.5, 4.6), (1.6, -0.8, 4.9), k), (0.8, 4, 4.7 + 0.55 * hop), lerp(30, 40, k), shake=0.003, t=T, fstop=2.6)
def s02(t, d, T):   # Mr. Grins waves at the gate, full body
    mood(0); rides(T); bands(0.0, 0.2); GR.place(-5, 8, 0.25); GR.pose(wave=eio(seg(t, 0.05, 0.4)), tilt=0.15 * math.sin(T * 1.5)); crowd(T)
    k = eio(t / d); cam_set(cam, lerp((-1.5, -7.5, 4.0), (-2.5, -5.5, 4.6), k), (-5, 8, 6.8), 30, shake=0.003, t=T)
def s03a(t, d, T):  # drone over the park
    mood(0); rides(T); crowd(T); coaster((T * 0.05) % 1); k = eio(t / d)
    cam_set(cam, lerp((-42, -30, 42), (-28, -6, 34), k), lerp((0, 70, 12), (0, 90, 16), k), 26, shake=0.002, t=T)
def s03b(t, d, T):  # carousel spinning
    mood(0); rides(T); k = eio(t / d); cam_set(cam, lerp((7.5, 29.5, 4.6), (8.8, 30.8, 5.8), k), (18, 40, 5), 26, shake=0.002, t=T)
def s04(t, d, T):   # Zip runs in screaming
    mood(0); rides(T); bands(0.05, 0.2); crowd(T); y = 2 + t * 4.2; ZIP.place(0.5, y, abs(math.sin(t * 6)) * 0.9, math.pi); ZIP.run(T * 12, lean=0.1); talk(ZIP, 'zip', 'happy', T)
    ZIP.sh['L'].rotation_euler = (-2.8, 0.3, 0); ZIP.sh['R'].rotation_euler = (-2.8, -0.3, 0)
    cam_set(cam, (1.5, y + 7.5, 3.4), (0.5, y, 4.4), 30, shake=0.008, t=T, fstop=3)
def s05(t, d, T):   # Max walks in
    mood(0); rides(T); bands(0.05, 0.2); crowd(T); y = 3 + t * 1.4; MAX.place(-1, y, 0, math.pi); MAX.walk(T * 5, 0.4); talk(MAX, 'max', 'cool', T)
    MAX.sh['R'].rotation_euler = (-2.3 * eio(seg(t, 0.4, 0.9)) * (1 - eio(seg(t, 2.6, 3.1))), -0.25, 0)
    a = 0.6 + t * 0.12; cam_set(cam, (-1 + math.sin(a) * 6.5, y - math.cos(a) * 6.5 * -1, 2.2), (-1, y, 4.6), 30, shake=0.002, t=T, fstop=2.8)
def s06a(t, d, T):  # Ivy: why is the mascot staring?
    mood(0); rides(T); bands(0.1, 0.2); IVY.place(3, 18, 0, 0.25); talk(IVY, 'ivy', 'worried', T); idle(IVY, T, yaw=-0.35 * eio(seg(t, 0.3, 0.9)), up=0.05)
    k = eio(t / d); cam_set(cam, lerp((3.9, 14.2, 4.9), (3.7, 14.9, 4.85), k), (3, 18, 4.75), 40, fstop=2.4)
def s06b(t, d, T):  # his head follows
    mood(0); rides(T); GR.place(-6, 30, 0.5); GR.pose(yaw=lerp(-0.4, 0.35, eio(seg(t, 0.1, d))), tilt=0.12); crowd(T)
    cam_set(cam, (2.5, 17.5, 4.6), (-6, 30, 9.5), 34, fstop=3)
def s07(t, d, T):   # he waves at everyone
    mood(0); rides(T); GR.place(0, 46, math.pi * 0); GR.pose(wave=1, tilt=0.1 * math.sin(T * 2)); crowd(T, wave=True)
    k = eio(t / d); cam_set(cam, lerp((-8, 24, 6), (-6, 28, 7), k), (0, 46, 8), 26, shake=0.002, t=T)
def s08a(t, d, T):  # the wristband creeps toward red
    mood(0.1); rides(T); crowd(T); bands(0.06 + 0.3 * eio(seg(t, 0.4, d)), 0.4); N.place(0, 20, 0, 0); N.face('happy'); N.pose(aL=1.45, sL=0.05, up=-0.1)
    p = wrist(N); sg = 1 if p.x > N.root.location.x else -1; k = eio(t / d)
    cam_set(cam, p + Vector((sg * 2.9, -2.1, 0.75)).lerp(Vector((sg * 2.3, -1.6, 0.6)), k), p + Vector((-sg * 0.55, 0.4, 0.35)), 40, fstop=2.2, focus=p)
def s08b(t, d, T):  # kids laughing on the carousel
    mood(0.12); rides(T); bands(0.35 + 0.2 * eio(t / d), 0.4)
    for i in range(4):
        c = TP[i]; a = T * 0.5 + i / 4 * 6.283 + i * 0.4; c.place(18 + math.sin(a) * 6.5, 40 + math.cos(a) * 6.5, 3.0, -a + math.pi / 2); c.face('happy'); c.pose(lL=1.3, lR=1.3, bob=-1.0, aL=2.4, sL=0.3)
    cam_set(cam, (8.5, 28, 5.5), (18, 40, 5), 28, shake=0.002, t=T)
def s09a(t, d, T):  # the loudspeaker
    mood(0.25); rides(T); k = eio(t / d); sp = W['speakers'][0].location; cam_set(cam, lerp((-5.6, 21.5, 10.0), (-6.3, 22.7, 10.8), k), (sp.x, sp.y - 0.6, 11.6), 40, fstop=2.8)
def s09b(t, d, T):  # golden hour, the wheel
    mood(0.35); rides(T); crowd(T); bands(0.5, 0.3); k = eio(t / d); cam_set(cam, lerp((-6, 34, 10), (-4, 46, 12), k), (0, 125, 26), 26, shake=0.002, t=T)
def s09c(t, d, T):  # "Forever."
    mood(0.4); rides(T); GR.place(0, 46, 0); GR.pose(tilt=0.35 * eio(seg(t, 0.4, d)), up=-0.05); k = eio(t / d)
    cam_set(cam, lerp((0.5, 37, 8.6), (0.3, 39.5, 9.2), k), (0, 46, 9.6), 40, fstop=2.6)
def s10a(t, d, T):  # Zip on the rollercoaster, eleven times
    mood(0.5); rides(T); u = lerp(0.18, 0.42, t / d); p = coaster(u); ZIP.place(p.x, p.y, p.z + 1.2, math.pi); ZIP.face('happy'); ZIP.pose(aL=2.9, aR=2.9, sL=0.3, sR=0.3, lL=1.4, lR=1.4, bob=-1.4)
    cam_set(cam, (p.x + 7, p.y - 4, p.z + 2.5), (p.x, p.y, p.z + 3), 30, shake=0.006, t=T)
def s10b(t, d, T):  # the drop
    mood(0.55); rides(T); u = lerp(0.52, 0.8, ein(t / d)); p = coaster(u); ZIP.place(p.x, p.y, p.z + 1.2, math.pi); ZIP.face('shocked'); ZIP.pose(aL=2.9, aR=2.9, sL=0.4, sR=0.4, lL=1.4, lR=1.4, bob=-1.4)
    cam_set(cam, (-24, 78, 1.5), (p.x, p.y, p.z + 2), 22, roll=-0.18 * eio(t / d), shake=0.012, t=T)
def s11(t, d, T):   # the car comes back empty
    mood(0.6); rides(T); u = lerp(0.05, 0.02, eout(t / d)); p = coaster(u); CAP.location = (p.x, p.y + 0.6, p.z + 2.6); CAP.rotation_euler = (0.2, 0, 0)
    k = eio(t / d); cam_set(cam, lerp((-27, 8, 5), (-28.5, 10, 4.6), k), (p.x, p.y, p.z + 2.2), 36, shake=0.002, t=T, fstop=2.8)
def s12(t, d, T):   # Ivy: where's Zip?!
    mood(0.62); rides(T); IVY.place(-24, 14, 0, 1.3); talk(IVY, 'ivy', 'lily_scared', T); IVY.pose(aL=0.9, aR=0.9, sL=0.6, sR=0.6, up=0.1)
    cam_set(cam, (-20.8, 12.6, 4.8), (-24, 14, 4.7), 36, shake=0.008, t=T, fstop=2.4)
def s13(t, d, T):   # Max won the giant teddy
    mood(0.65); rides(T); MAX.place(12.5, 63, 0, 0.2); MAX.face('smug'); MAX.pose(aR=-0.3, sR=0.6, aL=0.3, up=0.1); TED.place(16.5, 63.5, 0, 0.3, 1.15); TED.gear(False)
    k = eio(t / d); cam_set(cam, lerp((13, 54, 4.5), (13.5, 55.5, 4.8), k), (14.5, 63, 4.6), 30, fstop=2.8)
def s14(t, d, T):   # the teddy won Max
    mood(0.7); rides(T); TED.place(14.5, 63.5, 0, 0.0, 1.15); TED.gear(True); TED.head.rotation_euler = (0, 0, 0.3 * eio(seg(t, 1.2, d)))
    k = eio(t / d); cam_set(cam, lerp((14.5, 54, 5.0), (14.5, 57, 5.2), k), (14.5, 63.5, 5.1), 40, fstop=2.6)
def s15(t, d, T):   # the music changed: night falls, horses turn their heads
    k = eio(seg(t, 0.0, d)); mood(lerp(0.72, 1.0, k)); rides(T); set_bulbs(1.6 * (0.3 + 0.7 * (math.sin(T * 37) > -0.2)))
    W['heye'].inputs['Emission Strength'].default_value = 6 * eio(seg(t, 0.5, d))
    for hz, hp in W['horses']: hz.rotation_euler = (0, 0, 1.2 * eio(seg(t, 0.3, d)))
    cam_set(cam, (8.5, 30, 4.4), (18, 40, 5), 30, roll=-0.12 * eio(t / d), shake=0.003, t=T)
def s16a(t, d, T):  # announcer at night
    mood(1); rides(T); sp = W['speakers'][1].location; k = eio(t / d); cam_set(cam, lerp((sp.x - 3, sp.y - 6, 9.5), (sp.x - 2.4, sp.y - 4.8, 10.4), k), (sp.x, sp.y - 0.6, 11.6), 36, fstop=2.8)
def s16b(t, d, T):  # over their shoulders: the whole crowd snaps round to stare at them
    mood(1); rides(T); crowd(T, face='stare', look=(0.2, 22.5), turn=eout(seg(t, 0.5, 0.78))); [c.pose() for c in TP]
    N.place(1.8, 24.6, 0, math.pi - 0.1); N.face('scared'); idle(N, T, yaw=0.3 * math.sin(T * 1.2)); IVY.place(-1.8, 24.9, 0, math.pi + 0.1); IVY.face('lily_scared'); idle(IVY, T)
    k = eio(t / d); cam_set(cam, lerp((0.15, 16.6, 7.0), (0.15, 17.6, 6.8), k), (0, 45, 3.4), 32, roll=0.05 * eio(seg(t, 0.5, d)), shake=0.002 + 0.01 * (0.5 < t < 0.72), t=T, fstop=4.0, focus=(0, 36, 4))
def s16c(t, d, T):  # Mr. Grins at the end of the path, backlit
    mood(1); rides(T); GR.place(0, 100, 0, 1.0); GR.pose(tilt=0.25 * eio(seg(t, 0.4, d))); k = eio(t / d); cam_set(cam, lerp((1, 60, 3), (1, 66, 3.4), k), (0, 100, 9), 34, roll=0.06, shake=0.002, t=T)
def s17a(t, d, T):  # run for the gate
    mood(1); rides(T); y = 22 - t * 9; N.place(1, y, 0, 0); N.run(T * 12); N.face('scared'); IVY.place(-1.4, y + 1.6, 0, 0); IVY.run(T * 12 + 1); IVY.face('lily_scared')
    cam_set(cam, (0, y - 7, 3.2), (0, y + 1, 4.4), 26, shake=0.012, t=T)
def s17b(t, d, T):  # there was no gate: they slam into the tent wall and Noob W falls
    mood(1); rides(T); W['gate'].location = (0, 0, -900); W['wall'].location = (0, 0, 0)
    k = eout(seg(t, 0, 0.32)); f = eio(seg(t, 0.3, 0.6)); y = lerp(9, 1.9, k) + 0.9 * f
    N.place(1, y, 0, 0.0); N.face('shocked' if t < 0.3 else 'scared'); N.pose(lean=0.25 * (1 - f) - 0.2 * f, bob=-1.25 * f, lL=1.45 * f, lR=1.25 * f, aL=-0.7 * f, aR=-0.5 * f, sL=0.35, sR=0.35, up=0.4 * f)
    IVY.place(-1.7, lerp(10.5, 3.4, k), 0, 0.0); IVY.face('lily_scared'); IVY.pose(lean=-0.2 * f, aL=0.8, aR=0.8, sL=0.5, sR=0.5, up=0.3)
    cam_set(cam, (4.5, 13, 3.4), (0, 1, 5.5), 26, roll=0.05, shake=0.005 + 0.035 * (0.28 < t < 0.42), t=T)
def s18(t, d, T):   # Mr. Grins, taller than before
    mood(1); rides(T); W['gate'].location = (0, 0, -900); W['wall'].location = (0, 0, 0); GR.place(0, 3, math.pi, 1.7); GR.pose(tilt=0.15 * math.sin(T), up=-0.1)
    k = eio(t / d); cam_set(cam, lerp((1.5, 16, 1.0), (1.5, 15, 1.2), k), lerp((0, 3, 8), (0, 3, 16), k), 24, roll=0.09, shake=0.003, t=T)
def s19(t, d, T):   # every ride made him bigger
    mood(1); rides(T * 1.5); W['gate'].location = (0, 0, -900); W['wall'].location = (0, 0, 0); g = lerp(1.7, 2.6, eio(t / d)) * (1 + 0.035 * math.sin(T * 22)); GR.place(0, 3, math.pi, g); GR.pose(up=-0.15)
    set_bulbs(1.6 * (0.5 + 0.5 * (math.sin(T * 22) > 0))); N.place(1, 13, 0, math.pi); N.face('scared'); IVY.place(-1.4, 14, 0, math.pi); IVY.face('lily_scared')
    k = eio(t / d); cam_set(cam, lerp((2, 22, 3), (3, 30, 4), k), (0, 3, 14), 26, shake=0.006, t=T)
def s20a(t, d, T):  # Ivy: your wristband
    mood(1); rides(T); IVY.place(-1.4, 14, 0, 0.1); talk(IVY, 'ivy', 'lily_scared', T); IVY.pose(up=-0.08, yaw=0.35, aR=0.6); bands(0.85, 1.0)
    cam_set(cam, (-2.0, 10.4, 4.6), (-1.4, 14, 4.6), 40, fstop=2.4)
def s20b(t, d, T):  # he looks down
    mood(1); rides(T); N.place(1, 13, 0, 0.3); N.face('worried'); N.pose(up=-0.5 * eio(seg(t, 0.2, 0.8)), aL=1.1 * eio(seg(t, 0.4, 1.0))); bands(0.9, 1.2)
    cam_set(cam, (2.8, 9.4, 5.2), (1, 13, 4.2), 36, fstop=2.8)
def s21(t, d, T):   # completely red
    mood(1); rides(T); N.place(1, 13, 0, 0.0); N.face('shocked'); N.pose(aL=1.45, sL=0.05, up=-0.2); bands(1.0, 3.0 + 1.5 * math.sin(T * 6))
    p = wrist(N); sg = 1 if p.x > N.root.location.x else -1; k = eio(t / d)
    cam_set(cam, p + Vector((sg * 2.6, -1.8, 0.7)).lerp(Vector((sg * 2.1, -1.4, 0.55)), k), p + Vector((-sg * 0.55, 0.4, 0.35)), 40, fstop=2.2, focus=p, shake=0.003, t=T)
def s22a(t, d, T):  # the Ferris wheel at night
    mood(1); rides(T); k = eio(t / d); cam_set(cam, lerp((0, 50, 3), (0, 62, 5), k), (0, 125, 27), 24, shake=0.002, t=T)
def s22b(t, d, T):  # wasn't a wheel
    mood(1); rides(T); k = eio(t / d); cam_set(cam, lerp((0, 88, 20), (0, 95, 24), k), (0, 125, 27), 32, shake=0.002, t=T)
def s23(t, d, T):   # it was a mouth
    mood(1); rides(T, mouth_k=back(seg(t, 0.05, 0.7), 1.4)); k = eio(t / d); cam_set(cam, lerp((0, 96, 24), (0, 88, 25), k), (0, 125, 27), 30, shake=0.004 + 0.02 * (0.15 < t < 0.6), t=T)
def s24(t, d, T):   # and it started to turn — and the button eyes open: the whole park is Mr. Grins
    mood(1); sp = 1 + 8 * ein(t / d); rides(T, speed=sp, mouth_k=1, turn=T * 0.12 + 1.6 * ein(t / d), eyes_k=back(seg(t, 0.0, 0.45), 1.6)); bk = eio(seg(t, 0.15, 0.9)); N.place(1, 80 - 1.1 * bk, 0, math.pi + 0.2); N.face('scared'); N.pose(up=0.6, lean=-0.15 * bk, sL=0.7 * bk, sR=0.7 * bk, aL=0.5 * bk, aR=0.5 * bk); IVY.place(-1.5, 81 - 1.3 * bk, 0, math.pi - 0.2); IVY.face('lily_scared'); IVY.pose(up=0.6, lean=-0.2 * bk, aL=0.9 * bk, aR=0.9 * bk)
    cam_set(cam, (3.5, 74, 2.0), (0, 125, 34), 24, roll=-0.07, shake=0.006 + 0.01 * t + 0.02 * (t < 0.4), t=T)
def s25a(t, d, T):  # next morning: new kids run in, Mr. Grins waves at the gate
    mood(0); rides(T); bands(0.0, 0.2); GR.place(-2.5, 10, 0.1, 1.25); GR.pose(wave=1, tilt=0.12 * math.sin(T * 2))
    for i in range(5): c = TP[i]; y = -8 + t * 4.2 + (i % 2) * 1.4; c.place(-3.2 + i * 1.6, y, 0, math.pi); c.run(T * 11 + i); c.face('happy')
    k = eio(t / d); cam_set(cam, lerp((2.5, -17, 6.0), (2.0, -14, 6.4), k), (-1, 9, 7.5), 28, shake=0.003, t=T)
def s25b(t, d, T):  # the four of them, smiling in a cabin forever
    mood(0); ang = math.pi + 0.02 * math.sin(T); rides(T, turn=ang)
    cp = W['cabins'][6]; CAB6[0].scale = (1, 1, 0.3); CAB6[0].location.z = -3.6; CAB6[1].location.z = -0.5; bpy.context.view_layer.update(); P = cp.matrix_world.translation.copy()
    for i, c in enumerate((N, IVY, ZIP, MAX)):
        fx, fy, fz = [(-0.75, -0.6, 0), (0.75, -0.6, 0), (-0.8, 0.6, 0.45), (0.8, 0.6, 0.45)][i]
        c.place(P.x + fx, P.y + fy, P.z - 3.75 + fz, 0, 0.36); c.face('smile'); c.pose(lL=1.3, lR=1.3, bob=-0.5, aR=2.5 + 0.2 * math.sin(T * 2 + i * 0.1), sR=0.25)
    bands(1.0, 1.5)
    k = eio(t / d); cam_set(cam, P + Vector((0.6, -7.4, -1.9)).lerp(Vector((0.3, -6.6, -2.0)), k), P + Vector((0, 0, -2.45)), 52, shake=0.002, t=T, fstop=3.2)
SH_ = [(0.0, s01), (L(2) - 0.1, s02), (L(3) - 0.1, s03a), (L(3) + 1.65, s03b), (L(4) - 0.1, s04), (L(5) - 0.1, s05), (L(6) - 0.1, s06a), (L(6) + 1.75, s06b), (L(7) - 0.1, s07),
       (L(8) - 0.1, s08a), (L(8) + 1.85, s08b), (L(9) - 0.1, s09a), (L(9) + 2.0, s09b), (L(9) + 4.0, s09c), (L(10) - 0.1, s10a), (L(10) + 1.5, s10b), (L(11) - 0.1, s11), (L(12) - 0.1, s12),
       (L(13) - 0.1, s13), (L(14) - 0.1, s14), (L(15) - 0.1, s15), (L(16) - 0.1, s16a), (L(16) + 1.9, s16b), (L(16) + 3.9, s16c), (L(17) - 0.1, s17a), (L(17) + 1.3, s17b), (L(18) - 0.1, s18),
       (L(19) - 0.1, s19), (L(20) - 0.1, s20a), (L(20) + 1.85, s20b), (L(21) - 0.1, s21), (L(22) - 0.1, s22a), (L(22) + 1.85, s22b), (L(23) - 0.1, s23), (L(24) - 0.1, s24), (L(25) - 0.1, s25a), (L(25) + 2.7, s25b)]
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
                if o.type == 'MESH' and o.visible_get():
                    bb = [o.matrix_world @ Vector(c) for c in o.bound_box]; lo = Vector([min(v[j] for v in bb) for j in range(3)]); hi = Vector([max(v[j] for v in bb) for j in range(3)])
                    if all(lo[j] < cp_[j] < hi[j] for j in range(3)): print('CAM INSIDE', i, o.name, flush=True)
            LAST[0] = -1; render_frames(apply, [f], f'/home/claude/p10/out/st/s{i:02d}')
    else:
        a, b = int(sys.argv[2]), int(sys.argv[3]); SC.frame_start = FB[a]; SC.frame_end = FB[b] - 1; studio.APPLY[0] = apply
        SC.render.use_overwrite = False; SC.render.use_placeholder = True; SC.render.filepath = '/home/claude/p10/out/fr/g_'; bpy.ops.render.render(animation=True)
    print('DONE', flush=True)
