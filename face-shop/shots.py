# THE FACE SHOP — all shots, code-driven (Blender 5.3 + studio.py/sets.py). 2026-12-13
# usage: python3 shots.py stills            -> mid frame of every shot  (out/st/s_XX.jpg)
#        python3 shots.py render i j        -> shots i..j-1 full frames (out/fr/g_####.jpg, global frame numbers)
import sys, json, math, random, time; sys.path.insert(0, '/home/claude/bl')
from studio import *; import studio
from sets import *
from lipsync import letters_to_shapes
import soundfile as sf

TM = json.load(open('/home/claude/p7/build/timing.json')); LN = TM['lines']; END = TM['end']
def L(i): return LN[f'{i:02d}'][0]
a_, sr_ = sf.read('/home/claude/p7/build/voice.wav'); hop = sr_ / FPS; nF = int(len(a_) / hop) + 2
rms = np.array([np.sqrt(np.mean(a_[int(i * hop):int((i + 1) * hop)] ** 2)) if int(i * hop) < len(a_) else 0 for i in range(nF)])
EN = np.clip(rms / (np.percentile(rms[rms > 0], 90) + 1e-9), 0, 1.5); MOUTH = {}
for w, t0, t1, who in TM['words']:
    sq = letters_to_shapes(w); f0 = int(t0 * FPS); f1 = max(f0 + 1, int(t1 * FPS)); tr = MOUTH.setdefault(who, {})
    for f in range(f0, f1):
        sh = sq[min(len(sq) - 1, int((f - f0) / max(1, f1 - f0) * len(sq)))]
        if sh in 'DCE' and EN[min(f, nF - 1)] < 0.25: sh = 'B'
        tr[f] = sh
def mouth(who, T): return MOUTH.get(who, {}).get(int(T * FPS))
def talk(ch, who, kind, T): ch.face(kind, mouth(who, T))

# ---------------- build ----------------
t0 = time.time(); SC = reset_scene((400, 712), 4); _c = SC.cycles; _c.max_bounces = 2; _c.diffuse_bounces = 1; _c.glossy_bounces = 1; _c.transparent_max_bounces = 4; _c.use_light_tree = False; _c.use_adaptive_sampling = False; _c.denoising_prefilter = 'FAST'; WRLD, WBG = sky_world(0.55); SUN = sun(3.4)
rng = random.Random(1); TOWN = build_town(rng); KIT = build_kitchen(); SHOP = build_shop_interior(); BR = build_backroom()
C = {}
for k, v in dict(noobw=dict(shirt='#0d69ac', pants='#4b974b', logo='W', phones=True, face='smile'),
    lily=dict(shirt='#ff6fae', pants='#7d3c98', hair='pigtails', hairc='#6b3e26', face='lily'),
    dash=dict(skin='#eab892', shirt='#ff8c1a', pants='#2c3e50', hair='cap', capc='#d62828', face='cool', sleeves=True),
    grandpa=dict(shirt='#8a5a44', pants='#5d6d7e', arms='shirt', hair='bald_tufts', hairc='#e8e8e8', glasses=True, face='grandpa'),
    mayor=dict(shirt='#6c3483', pants='#4a235a', arms='shirt', hair='tophat', face='mayor', tie='#c0392b')).items(): C[k] = Char(k, v)
SK = ['#f5cd30', '#f5cd30', '#eab892', '#cc8e69', '#7c5c46', '#ffcc99']; SH = ['#e74c3c', '#27ae60', '#8e44ad', '#f39c12', '#16a085', '#2980b9', '#d35400', '#1abc9c', '#e84393', '#34495e']
PN = ['#2c3e50', '#34495e', '#7f8c8d', '#1f3a93', '#5d4037', '#212121']; HR = [('short', '#3e2723'), ('long', '#f1c40f'), ('cap', None), ('bun', '#5d4037'), ('spiky', '#212121'), ('short', '#d35400'), (None, None), ('long', '#6d4c41')]
FK = ['smile', 'grin', 'happy', 'kid1', 'kid2', 'kid3', 'smile', 'grin']
TP = []
for i in range(10):
    h, hc = HR[i % len(HR)]; TP.append(Char(f'tp{i}', dict(skin=SK[i % 6], shirt=SH[i % 10], pants=PN[i % 6], hair=h, hairc=hc or '#333333', capc=SH[(i + 3) % 10], face=FK[i % 8], sleeves=(i % 3 == 0))))
N, LY, DS, GP, MY = C['noobw'], C['lily'], C['dash'], C['grandpa'], C['mayor']
GI = Giant(); HAND = Hand(GI.pm); cam = make_cam()
def loose(name, kind):
    im = patch_img(kind); m = D.materials.new('lp_' + name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; nt.links.new(t.outputs['Color'], b.inputs['Base Color']); nt.links.new(t.outputs['Alpha'], b.inputs['Alpha'])
    nt.links.new(t.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 0.0; b.inputs['Roughness'].default_value = 0.45
    o = obj(name, quad_mesh(1, 1), (0, 0, -900), (0, 0, 0), None, m); return o, t, b
P_OLD, P_OLD_T, P_OLD_B = loose('p_old', 'lily'); P_NEW, _, _ = loose('p_new', 'sparkle'); P_FRK, P_FRK_T, P_FRK_B = loose('p_frk', 'freckles')
DEB = [part('debris', (rng.uniform(1.5, 3.5), rng.uniform(1, 2.5), rng.uniform(1.5, 3.5)), (0, 0, -900), mat(['#5b2c6f', '#f4d03f', '#2c1a3a'][i % 3], 0.6), bev=0.15) for i in range(14)]
DUST = mat('#cfc6b8', 0.9)
SHOPB = TOWN['shop']; print('built', round(time.time() - t0, 1), 'objects', len(D.objects), flush=True)

# ---------------- helpers ----------------
def idle(ch, T, seed=0.0, **kw):
    kw.setdefault('bob', 0.03 * math.sin(T * 2.2 + seed)); kw.setdefault('aL', 0.04 * math.sin(T * 1.7 + seed)); kw.setdefault('aR', -0.04 * math.sin(T * 1.7 + seed)); ch.pose(**kw)
def blink(T, seed=0.0): return (T * 0.37 + seed) % 1.0 < 0.035
def park_extra():
    GI.place(0, 0, -950); GI.root.scale = (1, 1, 1); HAND.place((0, 0, -950)); HAND.root.scale = (1, 1, 1); GI.open_eyes(0); GI.glow(0.0)
    for o in (P_OLD, P_NEW, P_FRK) + tuple(DEB): o.location = (0, 0, -900)
    for k in ('front', 'back', 'left', 'right', 'roof', 'sign'):
        p = SHOPB[k]; p.rotation_euler = (0, 0, 0)
    SHOPB['roof'].location = (0, 0, 30); SHOPB['sign'].location = (0, -11, 38)
    SHOP['hatch'].rotation_euler = (0, 0, 0); SHOP['door'].rotation_euler = (0, 0, 0); SHOP['hatch_light'].data.energy = 0
    KIT['photo'].rotation_euler = (0, 0, 0); P_OLD_B.inputs['Emission Strength'].default_value = 0; P_FRK_B.inputs['Emission Strength'].default_value = 0
    SC.view_settings.exposure = 0.0
def walkers(T, n=4, y0=-20, spread=120, side=(-8.5, 8.5)):
    """townspeople strolling on the sidewalks"""
    for i in range(n):
        c = TP[i]; d = 1 if i % 2 else -1; x = side[i % 2]; y = y0 + ((i * 37 + T * 2.6 * d) % spread)
        c.place(x + 0.6 * (i % 3), y, 0, 0 if d < 0 else math.pi); c.walk(T * 7 + i, 0.5); c.face(FK[i % 8])
def shop_state(T):
    k = seg(T, 49.25, 50.35)
    if k <= 0: return
    b = back(k, 0.6); SHOPB['front'].rotation_euler = (1.57 * b, 0, 0); SHOPB['back'].rotation_euler = (-1.5 * ease(k), 0, 0)
    SHOPB['left'].rotation_euler = (0, -1.56 * b, 0); SHOPB['right'].rotation_euler = (0, 1.56 * eout(k), 0)
    r = seg(T, 49.2, 51.6); SHOPB['roof'].location = (r * 9, -r * 6, 30 + 34 * eout(r) - 30 * r * r); SHOPB['roof'].rotation_euler = (r * 1.6, r * 0.9, r * 0.4)
    s = seg(T, 49.3, 50.6); SHOPB['sign'].location = (s * -6, -11 - s * 12, 38 - 30 * s * s); SHOPB['sign'].rotation_euler = (s * 2.4, 0, s * 0.7)
    tt = T - 49.3
    if 0 < tt < 3:
        for i, o in enumerate(DEB):
            ang = i * 2.39; v = Vector((math.cos(ang) * (6 + i % 4 * 2), -abs(math.sin(ang)) * 9 - 3, 14 + (i % 5) * 3)); p = Vector((math.cos(ang) * 12, 165 - 10, 18 + i % 4 * 3)) + v * tt + Vector((0, 0, -16)) * tt * tt
            p.z = max(p.z, 1.0); o.location = p; o.rotation_euler = (tt * (2 + i % 3), tt * (1 + i % 2), tt * 0.7 * i)
FACEPOS = (18.0, 51.0, 3.35); FACEFRONT = (18.58, 50.82, 3.35)
GI_SIT = dict(lL=1.5, lR=1.45, lean=0.62, drop=13.2, aL=0.95, aR=0.85, up=-0.5, curl=0.7)
def gi_mix(A, B, k): return {key: lerp(A.get(key, 0.0), B.get(key, 0.0), k) for key in set(A) | set(B)}
def giant_town(T):
    """global choreography of the giant in town after he breaks out"""
    if T < 49.2: GI.place(0, 173, 0, 0); GI.pose(**GI_SIT); return
    k = eio(seg(T, 49.25, 50.9)); stand = dict(aL=0.15, aR=0.25, curl=0.35, up=0.1)
    if T < 50.9: GI.place(0, 173, 0, 0); GI.pose(**gi_mix(GI_SIT, stand, k)); GI.glow(0.2 * k); GI.open_eyes(1); return
    tw = T - 50.9; ph = tw * 2.4; y = 173 - tw * 6.5; GI.place(0, y, 0, 0.05 * math.sin(ph))
    w = math.sin(ph); GI.pose(aL=-w * 0.3 + 0.15, aR=w * 0.3 + 0.2, lL=w * 0.38, lR=-w * 0.38, lean=0.08, drop=abs(math.cos(ph)) * 0.6, up=-0.15, yaw=0.15 * math.sin(tw * 0.9), curl=0.35); GI.open_eyes(1); GI.glow(0.2)
def hand_reach(shoulder, tip_target, curl=0.3, spread=0.12, sc=1.0):
    """place the giant hand so its fingertips end near tip_target, arm coming from 'shoulder' direction"""
    sh = Vector(shoulder); d = (Vector(tip_target) - sh).normalized(); reach = (3.5 * GS + 4.4) * sc; HAND.root.scale = (sc,) * 3
    HAND.place(tuple(Vector(tip_target) - d * reach), d.to_track_quat('-Z', 'Y').to_euler()); HAND.curl(curl, spread)
def stick_to_tip(o, tip, toward, size=1.0, off=0.55):
    bpy.context.view_layer.update(); tp = HAND.tip(1); dirv = (Vector(toward) - tp).normalized(); o.location = tp + dirv * off; o.rotation_euler = (-dirv).to_track_quat('Y', 'Z').to_euler(); o.scale = (size,) * 3

# ---------------- shots ----------------
def s01a(t, d, T):   # HOOK: CU Noob W, faces flicker
    N.place(1.2, 30, 0, 0.08); seq = [(0.42, 'smile'), (0.62, 'cool'), (0.82, 'sparkle'), (1.02, 'grin'), (1.22, 'smug'), (9, 'smile')]
    f = next(k for tt, k in seq if t < tt); N.face(f); bump = 0.06 * math.exp(-((t * 5) % 1) * 4) if 0.42 < t < 1.3 else 0
    idle(N, T, up=0.05 + bump, tilt=0.06 * math.sin(T * 3)); walkers(T, 4, 40, 90)
    k = eout(t / d); cam_set(cam, lerp((2.6, 20.5, 4.4), (1.7, 26.2, 4.75), k), (1.2, 30, 4.62), lerp(32, 42, k), shake=0.004, t=T, fstop=2.4, focus=(1.2, 29.4, 4.6))
def s01b(t, d, T):   # HOOK: town establishing, shop smiley far away
    walkers(T, 8, -10, 130); N.place(-8.2, 40 + t * 2.2, 0, math.pi); N.walk(T * 7, 0.5); LY.place(-8.8, 70, 0, 0.2); idle(LY, T)
    k = eio(t / d); cam_set(cam, lerp((-26, 8, 44), (-15, 40, 26), k), lerp((0, 120, 6), (0, 150, 14), k), 24, shake=0.002, t=T)
def s02(t, d, T):    # slot tease
    k = eio(t / d); P_OLD.location = (609.3, 9, 6.0); P_OLD.rotation_euler = (0, 0, -math.pi / 2); P_OLD.scale = (0.85,) * 3
    P_OLD_T.image = patch_img('sleep' if 1.55 < t < 1.75 else 'stare'); P_OLD_B.inputs['Emission Strength'].default_value = 0.35
    cam_set(cam, lerp((605.2, 6.2, 5.6), (607.2, 8.0, 5.9), k), (609.25, 9, 6.0), 40, fstop=2.4, focus=(609.3, 9, 6.0))
def s03(t, d, T):    # calendar
    N.place(504.4, 6.2, 0, math.pi - 0.15); N.face('worried'); idle(N, T, up=0.35, yaw=0.1)
    k = eout(t / d); cam_set(cam, lerp((502.0, 2.2, 6.8), (502.9, 3.7, 7.5), k), (504.5, 10.6, 8.5), 40, fstop=2.8, focus=(504.5, 10.6, 8.5))
def s04a(t, d, T):   # grandpa warns
    GP.place(494.5, 3.0, 0, 0.84); talk(GP, 'grandpa', 'grandpa_worried', T); idle(GP, T, aR=0.9 + 0.15 * math.sin(T * 5), up=-0.05)
    N.place(499.5, -1.5, 0, -2.3); N.face('worried'); idle(N, T, yaw=0.15)
    k = eio(t / d); cam_set(cam, lerp((499.2, -6.6, 5.4), (498.2, -4.9, 5.2), k), (494.6, 3.0, 4.5), 38, fstop=2.2, focus=(494.6, 3.0, 4.6))
def s04b(t, d, T):   # photo spins to face the wall
    GP.place(496.0, 7.7, 0, -2.25); GP.face('grandpa_worried'); reach = eio(seg(t, 0.7, 1.25)); GP.pose(aR=reach * 1.55, aL=reach * 1.4, up=-0.2)
    spin = eio(seg(t, 1.25, 2.0)); KIT['photo'].rotation_euler = (0, 0, spin * math.pi)
    k = eout(t / d); cam_set(cam, lerp((494.3, 5.0, 6.3), (494.2, 6.0, 6.1), k), (494.0, 9.9, 5.9), 50, fstop=2.0, focus=(494.0, 9.9, 5.9))
def s05a(t, d, T):   # Lily skipping toward camera
    y = 22 - t * 3.0; LY.place(-8.3, y, 0, 0.1 * math.sin(T * 3)); LY.run(T * 9, 0.6, lean=0.05, bob=0.45); LY.face('happy' if blink(T) else 'lily')
    LY.sh['L'].rotation_euler = (-2.6 - 0.3 * math.sin(T * 9), 0.2, 0); LY.sh['R'].rotation_euler = (-2.5 + 0.3 * math.sin(T * 9), -0.2, 0)
    N.place(-7.6, y + 4.2, 0, 0); N.walk(T * 7, 0.55); N.face('smile'); walkers(T, 4, -40, 140)
    cam_set(cam, (-6.8, y - 7.6, 2.4), (-8.0, y + 1.5, 4.0), 30, shake=0.006, t=T, fstop=3.5, focus=(-8.3, y, 4))
def s05b(t, d, T):   # side tracking walk toward the shop
    y = 30 + t * 3.0; LY.place(-8.6, y + 1.2, 0, math.pi); LY.run(T * 8, 0.45, lean=0.02, bob=0.35); LY.face('lily')
    N.place(-7.6, y - 1.4, 0, math.pi); N.walk(T * 7, 0.55, yaw=-0.5 * eio(seg(t, 0.5, 0.9))); N.face('smile')
    cam_set(cam, (-0.5, y + 0.2, 4.4), (-8.1, y + 0.1, 3.9), 28, shake=0.003, t=T)
def s06(t, d, T):    # Lily: I want the sparkly one!
    LY.place(-8.4, 40, 0, 0.25); talk(LY, 'lily', 'lily', T); hop_ = abs(math.sin(t * 7)) * 0.35 * (t > 0.2)
    LY.pose(aL=2.4 + 0.3 * math.sin(T * 8), aR=2.3 - 0.3 * math.sin(T * 8), sL=0.3, sR=0.3, bob=hop_, up=0.08); N.place(-6.0, 43, 0, -0.6); N.face('smile'); idle(N, T)
    k = eout(t / d); cam_set(cam, lerp((-5.8, 33.8, 4.4), (-6.6, 35.6, 4.7), k), (-8.4, 40, 4.6), 38, shake=0.008, t=T, fstop=2.2)
def s07a(t, d, T):   # Dash slides in
    k = eout(seg(t, 0.0, 0.55)); x = lerp(4.0, -4.6, k); DS.place(x, 41.0, 0, -0.9 + 0.4 * k); hp = eio(seg(t, 0.6, 0.9)); DS.pose(lean=-0.35 * (1 - seg(t, 0.4, 0.8)), lL=0.5 * (1 - k), lR=-0.3 * (1 - k), aR=-0.25 * hp, sR=lerp(0.15, 0.6, hp), aL=-0.25 * hp, sL=lerp(0.15, 0.6, hp), tilt=0.15 * hp)
    talk(DS, 'dash', 'cool', T); LY.place(-8.4, 41.5, 0, -0.8); LY.face('lily'); idle(LY, T, yaw=-0.4); N.place(-7.0, 44.5, 0, -0.9); N.face('smug'); idle(N, T, yaw=-0.3)
    pan = eio(seg(t, 0.0, 0.45)); cam_set(cam, (-1.8, 32.5, 4.2), lerp((-7.8, 42, 4.0), (-4.8, 41, 4.4), pan), 30, shake=0.005, t=T)
def s07b(t, d, T):   # Dash hero low angle
    DS.place(-4.6, 41.0, 0, -0.25); talk(DS, 'dash', 'cool', T); DS.pose(aR=-0.25, sR=0.6, aL=-0.25, sL=0.6, up=0.12, tilt=0.15 + 0.03 * math.sin(T * 4))
    LY.place(-8.4, 41.5, 0, -0.8); LY.face('lily'); N.place(-7.0, 44.5, 0, -0.9); N.face('smug')
    a = -0.45 + t * 0.25; cam_set(cam, (-4.6 + math.sin(a) * 5.2, 41.0 - math.cos(a) * 5.2, 1.6), (-4.6, 41.0, 4.3), 26, fstop=2.8, focus=(-4.6, 41, 4.4))
def s08(t, d, T):    # shop exterior crane up to the smiley sign
    for i in range(6):
        c = TP[i]; c.place(-1.5 + (i % 2) * 3.0, 146 - i * 3.2, 0, math.pi); idle(c, T, seed=i, up=0.1); c.face(FK[i % 8])
    k = eio(t / d); cam_set(cam, lerp((3.5, 118, 2.4), (2.0, 120, 22), k), lerp((0, 150, 6), (0, 154, 38), k), 26, shake=0.002, t=T)
def queue(T, n=4):
    for i in range(n): c = TP[i]; c.place(598 + (i % 2) * 3.4, -6 - i * 3.6, 0, 0); idle(c, T, seed=i, up=0.35); c.face(FK[i % 8])
def s09(t, d, T):    # hatch opens, fingers appear
    queue(T); LY.place(600, 4, 0, 0); LY.face('lily'); idle(LY, T, up=0.55)
    SHOP['hatch'].rotation_euler = (0, 1.62 * back(seg(t, 0.25, 0.85), 1.2), 0); SHOP['hatch_light'].data.energy = 600
    tipz = lerp(23, 13.2, eout(seg(t, 0.9, d))); hand_reach((600, 4.4, 60), (600, 4.4, tipz), 0.25, 0.15)
    cam_set(cam, (601.5, -6.5, 1.2), (600, 4, 14.5), 22, shake=0.003, t=T)
def s10a(t, d, T):   # wide: the arm comes down over Lily
    queue(T); LY.place(600, 4, 0, 0); LY.face('lily_scared'); idle(LY, T, up=0.6); SHOP['hatch'].rotation_euler = (0, 1.62, 0); SHOP['hatch_light'].data.energy = 600
    N.place(606.6, -2.0, 0, 0.9); N.face('worried'); idle(N, T, up=0.3, yaw=-0.3); DS.place(596, -2, 0, -0.4); DS.face('cool'); idle(DS, T, up=0.3)
    tipz = lerp(12.5, 7.4, eio(t / d)); hand_reach((600, 3.6, 60), (600, 3.6, tipz), 0.3, 0.15)
    k = eio(t / d); cam_set(cam, lerp((607.5, -13, 3.8), (606.5, -10.5, 4.3), k), (600, 4, 7.5), 26)
def s10b(t, d, T):   # the peel
    LY.place(600, 4, 0, 0); SHOP['hatch'].rotation_euler = (0, 1.62, 0); SHOP['hatch_light'].data.energy = 600
    face_pt = Vector((600, 3.3, 4.65)); k1 = eio(seg(t, 0.0, 0.42)); k2 = eio(seg(t, 0.5, d))
    tip = lerp((600, 3.0, 7.3), tuple(face_pt + Vector((0, -0.35, 0.3))), k1); tip = lerp(tip, (600, 2.6, 8.6), k2)
    hand_reach((600, 3.0, 60), tip, 0.35, 0.1)
    if t < 0.5: LY.face('lily_scared'); idle(LY, T, up=0.25)
    else:
        LY.face('blank'); LY.pose(up=0.25 + 0.25 * k2, lean=-0.06 * k2); P_OLD_T.image = patch_img('lily_scared')
        P_OLD.location = lerp(tuple(face_pt + Vector((0, -0.05, 0))), (600, 2.8, 7.9), k2); P_OLD.rotation_euler = (0.9 * k2, 0, 0.25 * k2); P_OLD.scale = (0.95,) * 3
    cam_set(cam, (601.9, -4.6, 5.9), (600, 3.4, 5.6), 50, shake=0.004 + 0.01 * (0.5 < t < 0.7), t=T, fstop=2.8, focus=(600, 3.35, 4.65))
def s11(t, d, T):    # new face, "I love it!"
    LY.place(600, 4, 0, 0); SHOP['hatch'].rotation_euler = (0, 1.62, 0); SHOP['hatch_light'].data.energy = 600
    kin = eout(seg(t, 0.0, 0.3)); kout = eio(seg(t, 0.4, 1.0)); tip = lerp((600, 2.8, 8.0), (600, 2.95, 5.0), kin); tip = lerp(tip, (600, 2.6, 13), kout)
    hand_reach((600, 3.0, 60), tip, 0.35, 0.1)
    if t < 0.32: LY.face('blank'); P_NEW.location = (600, 3.32, 4.65 + (1 - kin) * 2.2); P_NEW.rotation_euler = (0, 0, 0); P_NEW.scale = (0.95,) * 3; LY.pose(up=0.4)
    else:
        talk(LY, 'lily', 'sparkle', T); j = abs(math.sin((t - 0.32) * 8)) * 0.45; LY.pose(aL=2.6, aR=2.6, sL=0.35, sR=0.35, bob=j, up=0.05)
    queue(T); cam_set(cam, (602.0, -4.4, 5.4), (600, 3.6, 5.3), 44, shake=0.004 + 0.015 * (0.3 < t < 0.45), t=T, fstop=2.8, focus=(600, 3.35, 4.65))
def s12(t, d, T):    # the old face is flicked into the wall slot
    LY.place(600, 4, 0, 0.3); LY.face('sparkle'); idle(LY, T, aL=0.4); queue(T); SHOP['hatch'].rotation_euler = (0, 1.62, 0); SHOP['hatch_light'].data.energy = 600
    kf = seg(t, 0.25, 1.15); hand_reach((600, 3.0, 60), lerp((600, 3.0, 9.0), (601.5, 3.6, 9.5), ease(seg(t, 0, 0.3))), 0.35 - 0.3 * (t > 0.25), 0.1)
    P_OLD_B.inputs['Emission Strength'].default_value = 0.3; p0 = Vector((601.5, 3.2, 9.0)); p1 = Vector((609.25, 9.0, 6.0)); p = p0.lerp(p1, eout(kf)); p.z += math.sin(kf * math.pi) * 2.6
    P_OLD_T.image = patch_img('lily_scared'); P_OLD.location = p if kf < 1 else (609.3, 9.0, 6.0); P_OLD.rotation_euler = (kf * 7, kf * 3, -math.pi / 2 * eout(kf)); P_OLD.scale = (0.9,) * 3
    look = Vector((601.5, 3.6, 8.5)).lerp(Vector((609.2, 9.0, 6.1)), eio(seg(t, 0.2, 1.1)))
    cam_set(cam, lerp((598.5, -6, 6.5), (603.5, 2.0, 6.4), eio(seg(t, 0.2, 1.2))), tuple(look), 28, shake=0.004, t=T)
def s13(t, d, T):    # whisper from the slot
    P_OLD.location = (609.3, 9.0, 6.0); P_OLD.rotation_euler = (0, 0, -math.pi / 2); P_OLD.scale = (0.82,) * 3; P_OLD_B.inputs['Emission Strength'].default_value = 0.45
    m = mouth('whisper', T); P_OLD_T.image = patch_img('lily_scared', mouth=m) if m else patch_img('lily_scared')
    k = eio(t / d); cam_set(cam, lerp((606.0, 8.4, 6.0), (607.0, 8.75, 6.05), k), (609.3, 9.0, 6.0), 48, fstop=2.4, focus=(609.3, 9.0, 6.0))
def s14(t, d, T):    # Noob W turns toward the slot
    N.place(604.8, -0.5, 0, math.pi / 2 - 0.4); N.face('worried' if t < 0.85 else 'scared'); idle(N, T, yaw=lerp(-0.5, 1.2, eio(seg(t, 0.15, 1.0))), up=0.05)
    LY.place(600, 4, 0, 0.4); LY.face('sparkle'); idle(LY, T); queue(T)
    cam_set(cam, (607.6, 4.2, 4.9), (604.8, -0.5, 4.6), 40, shake=0.003, t=T, fstop=2.4)
def s15(t, d, T):    # DO NOT OPEN
    y = lerp(8.5, 14.5, t / d); N.place(598.6, y, 0, math.pi); N.walk(T * 6, 0.4); N.face('worried')
    k = eio(t / d); cam_set(cam, lerp((601.8, 2.0, 7.0), (601.2, 9.5, 7.2), k), (600.2, 21.6, 6.2), 30, shake=0.002, t=T)
def s16(t, d, T):    # "So... obviously."
    N.place(600.6, 19.2, 0, math.pi); N.face('smug')
    gl = eio(seg(t, 0.1, 0.35)) * (1 - eio(seg(t, 0.95, 1.2))); N.pose(yaw=-1.3 * gl + math.pi * 0, aR=eio(seg(t, 1.0, 1.3)) * 1.5, up=0.05)
    SHOP['door'].rotation_euler = (0, 0, -1.5 * eout(seg(t, 1.25, 2.0)))
    cam_set(cam, (604.2, 16.6, 4.9), (600.8, 19.6, 4.7), 34, shake=0.002, t=T, fstop=2.4, focus=(600.6, 19.2, 4.7))
def br_giant(T, open_=0.0, glow=0.05):
    GI.place(700, -15, 0, math.pi); GI.root.scale = (1.6,) * 3; GI.pose(**GI_SIT); GI.open_eyes(open_); GI.glow(glow)
def s17(t, d, T):    # the room is huge
    br_giant(T); N.place(700.3, -54.2, 0, math.pi); N.face('scared'); idle(N, T, up=0.3)
    k = eio(t / d); cam_set(cam, lerp((702.4, -58.6, 6.6), (701.8, -57.4, 6.2), k), (700, -15, 22), 22, shake=0.002, t=T)
def s18a(t, d, T):   # sleeping faces pan
    br_giant(T, 0.0, 0.12); k = eio(t / d); x = lerp(694, 705, k)
    cam_set(cam, (x, -31, 16 + 2 * k), (x + 1.5, -20, 19), 32, fstop=2.8, focus=(x + 1.5, -21.5, 18))
def s18b(t, d, T):   # tiny Noob W, huge back
    br_giant(T, 0.0, 0.1); N.place(700.3, -41, 0, math.pi); N.face('scared'); idle(N, T, up=0.5)
    k = eio(t / d); cam_set(cam, lerp((703.6, -57.6, 0.9), (703.3, -56.4, 1.0), k), (700, -18, 24), 18)
def s19a(t, d, T):   # all the faces open their eyes
    op = eio(seg(t, 0.15, 1.05)); br_giant(T, op, 0.08 + 0.55 * op)
    k = eio(t / d); cam_set(cam, lerp((706, -34, 15), (704.5, -31, 16), k), (700, -20, 19), 28, shake=0.003 * op, t=T)
def s19b(t, d, T):   # the head turns all the way around
    br_giant(T, 1.0, 0.6); steps = [0, 0.15, 0.15, 0.55, 0.55, 1.0]; k = seg(t, 0.1, 0.9); turn = steps[min(5, int(k * 6))] if k < 1 else 1.0
    GI.neck.rotation_euler = (0.35, 0, math.pi * eio(turn)); N.place(700.3, -50, 0, math.pi); N.face('shocked')
    cam_set(cam, (701.4, -52.6, 4.2), (700, -8, 30), 24, shake=0.004, t=T)
def s20(t, d, T):    # RUN!
    br_giant(T, 1.0, 0.6); GI.neck.rotation_euler = (0.35, 0, math.pi)
    turn = eio(seg(t, 0.45, 0.7)); N.place(700.3, -50 - max(0, t - 0.6) * 9, 0, math.pi * (1 - turn))
    if t < 0.55: talk(N, 'noob', 'shocked', T); N.pose(sL=0.4, sR=0.4, aL=0.5, aR=0.5)
    else: N.face('scared'); N.run(T * 11)
    cam_set(cam, (701.5, -46.6, 4.7), (700.3, -50 - max(0, t - 0.6) * 9, 4.4), 34, shake=0.012, t=T)
def s21a(t, d, T):   # bursting out of the shop
    shop_state(T); giant_town(T); y = 151 - t * 9; N.place(0.4, y, 0, 0); N.run(T * 11); N.face('scared')
    for i in range(4): c = TP[i]; c.place(-6 + (i % 2) * 12, 140 - i * 4, 0, math.pi * 0.9); c.face('happy'); idle(c, T, aR=2.5 + 0.4 * math.sin(T * 9 + i), sR=0.3)
    cam_set(cam, (2.8, y - 9 + t * 1.5, 2.2), (0.4, y, 5.2), 26, shake=0.006 + 0.01 * seg(T, 49.2, 49.6), t=T)
def s21b(t, d, T):   # the shell breaks, he stands up
    shop_state(T); giant_town(T); N.place(0.5, 138 - (T - 48.36) * 9, 0, 0); N.run(T * 11); N.face('scared')
    cam_set(cam, (-9, 127, 2.0), (0, 170, 24), 18, shake=0.012, t=T)
def crowd(T, wave=True):
    pts = [(-26, 116), (-23, 115), (-6, 116), (-3, 115.5), (-28, 119.5), (-7, 119.5), (-24.5, 121), (-2, 118)]
    for i, (x, y) in enumerate(pts):
        c = TP[i]; c.place(x, y, 0, math.pi + 0.15 * math.sin(i)); c.face(['happy', 'grin', 'smile', 'kid2'][i % 4])
        if wave: idle(c, T, seed=i, aR=2.7 + 0.35 * math.sin(T * 8 + i), sR=0.25, bob=abs(math.sin(T * 6 + i)) * 0.25)
def s22(t, d, T):    # mayor: Happy face day!
    shop_state(T); giant_town(T); crowd(T); MY.place(-18, 127.7, 1.65, 0); talk(MY, 'mayor', 'mayor', T)
    MY.pose(aR=2.5 + 0.25 * math.sin(T * 7), sR=0.5 + 0.3 * math.sin(T * 7), aL=0.6, up=0.05, tilt=0.06 * math.sin(T * 3))
    k = eio(t / d); cam_set(cam, lerp((-10.5, 108.5, 6.2), (-11.8, 111.5, 6.6), k), lerp((-17.5, 128, 6.6), (-15.5, 130, 9.0), k), 28, shake=0.003, t=T)
def s23a(t, d, T):   # running through the smiling crowd
    shop_state(T); giant_town(T); y = 112 - t * 9; N.place(0.3, y, 0, 0); N.run(T * 11); N.face('scared')
    for i in range(8):
        c = TP[i]; sx = -1 if i % 2 else 1; c.place(sx * (3.5 + (i % 3)), 104 - (i // 2) * 7, 0, sx * -1.2); c.face(['happy', 'grin', 'smile', 'kid1'][i % 4]); idle(c, T, seed=i, aR=2.6 + 0.4 * math.sin(T * 8 + i), sR=0.3)
    cam_set(cam, (0.8, y - 7.5, 3.0), (0.3, y + 2, 5.5), 26, shake=0.01, t=T)
def s23b(t, d, T):   # the stomp
    N.place(-1.0 + t * 2.5, 101 - t * 8, 0, 0.3); N.run(T * 11); N.face('scared')
    k = eout(seg(t, 0.0, 0.38)); GI.place(1.5, 113, lerp(9, 0, k), 0); GI.pose(lL=lerp(0.75, 0.38, k), lR=-0.3, aL=-0.2, aR=0.3, lean=0.1, up=-0.3); GI.open_eyes(1); GI.glow(0.2)
    for i in range(3): c = TP[i + 4]; c.place(-9 + i * 3.5, 96 + i * 2, 0, -0.6); c.face('happy'); idle(c, T, seed=i, aR=2.6 + 0.4 * math.sin(T * 8 + i), sR=0.3)
    cam_set(cam, (-7.5, 91.5, 1.0), (-1.5, 104, 6), 22, shake=0.004 + 0.03 * math.exp(-max(0, t - 0.38) * 6) * (t > 0.38), t=T)
def s24a(t, d, T):   # hiding in the alley
    k = eout(seg(t, 0, 0.7)); x = lerp(10.5, 17.4, k); N.place(x, 51.2, 0, math.pi / 2 - 0.3 * eio(seg(t, 0.7, 0.85)))
    if t < 0.7: N.run(T * 11); N.face('scared')
    else: c = eio(seg(t, 0.7, 1.0)); N.pose(lL=1.3 * c, lR=1.3 * c, bob=-1.25 * c + 0.1 * math.sin(T * 12), lean=0.25 * c, up=0.2 * c); N.face('scared')
    cam_set(cam, (24.0, 51.6, 3.4), (16, 51.3, 3.0), 28, shake=0.004, t=T)
def alley_noob(T, face='scared', up=0.6):
    N.place(17.4, 51.2, 0, math.pi / 2 - 0.3); N.pose(lL=1.3, lR=1.3, bob=-1.25 + 0.06 * math.sin(T * 10), lean=0.25, up=up); N.face(face)
def gi_peek(T, rise):
    GI.place(52, 51, -rise, -math.pi / 2); GI.pose(lean=0.7, up=-0.55, tilt=0.25, aL=-0.75, aR=-0.75, curl=0.5); GI.open_eyes(1); GI.glow(0.2)
def s24b(t, d, T):   # the head over the roof
    alley_noob(T, 'scared', 0.9); gi_peek(T, lerp(14, 0, eout(seg(t, 0.1, d))))
    cam_set(cam, (16.2, 51.05, 4.2), (40, 51, 27), 24, shake=0.003, t=T)
def s25(t, d, T):    # the hand comes down
    gi_peek(T, 0); alley_noob(T, 'sleep' if t > 0.75 else 'scared', 0.5)
    if t > 0.75: N.sh['L'].rotation_euler = (-2.0, 0.6, 0); N.sh['R'].rotation_euler = (-2.0, -0.6, 0)
    tip = lerp((30, 51.2, 22), (19.5, 51.4, 3.9), eio(seg(t, 0, d))); hand_reach((46, 51, 48), tip, 0.2, 0.25, 0.5)
    cam_set(cam, (22.5, 49.2, 3.2), (18.5, 51.2, 3.8), 28, shake=0.004, t=T)
def s26(t, d, T):    # he gives one back
    gi_peek(T, 0); alley_noob(T, 'worried' if t > 0.3 else 'sleep', 0.15); hand_reach((46, 51, 48), (19.7, 51.4, 3.9), 0.45, 0.1, 0.5)
    stick_to_tip(P_FRK, None, (18.6, 48.3, 3.7), 0.9, 0.6); P_FRK_T.image = patch_img('freckles')
    cam_set(cam, (18.9, 48.65, 3.9), (18.8, 51.3, 3.55), 28, fstop=3.2, focus=(18.8, 51.2, 3.6))
def s27a(t, d, T):   # flash: Grandpa's photo
    k = eio(t / d); cam_set(cam, lerp((494.0, 6.6, 5.95), (494.0, 7.9, 5.95), k), (494.0, 9.9, 5.9), 50, fstop=2.0, focus=(494, 9.9, 5.9))
def s27b(t, d, T):   # realisation; the face in his hand blinks
    gi_peek(T, 0); alley_noob(T, 'shocked', 0.1); hand_reach((46, 51, 48), (19.7, 51.4, 3.9), 0.45, 0.1, 0.5)
    stick_to_tip(P_FRK, None, FACEPOS, 0.9, 0.6); P_FRK_T.image = patch_img('sleep' if 0.75 < t < 0.9 else 'freckles')
    cam_set(cam, (20.6, 49.9, 3.75), FACEPOS, 46, fstop=2.4, focus=FACEFRONT)
def s28(t, d, T):    # looking at his own hands
    gi_peek(T, 0); alley_noob(T, 'worried', -0.45); N.sh['L'].rotation_euler = (-1.25, 0.15, 0); N.sh['R'].rotation_euler = (-1.25, -0.15, 0)
    hand_reach((46, 51, 48), (20.6, 52.0, 6.2), 0.45, 0.1, 0.5); stick_to_tip(P_FRK, None, FACEPOS, 0.9, 0.6)
    a = -0.55 + t * 0.2; cam_set(cam, (17.4 + math.cos(a) * 3.4, 51.2 + math.sin(a) * 3.4, 4.2), (17.8, 51.1, 2.6), 34, fstop=2.8, focus=(17.4, 55.2, 3.8))
def s29(t, d, T):    # pull back: alone in the alley
    gi_peek(T, 0); alley_noob(T, 'scared', 0.7); hand_reach((46, 51, 48), (20.6, 52.0, 6.2), 0.45, 0.1, 0.5); stick_to_tip(P_FRK, None, FACEPOS, 0.9, 0.6)
    k = eio(t / d); cam_set(cam, lerp((19.5, 50.0, 9), (19.5, 50.0, 40), k), (18.5, 51.2, 0), lerp(30, 22, k), shake=0.002, t=T)
def s30(t, d, T):    # whose face am I wearing?
    gi_peek(T, 0); alley_noob(T, 'scared', 0.05); hand_reach((46, 51, 48), (22.5, 52.5, 9.5), 0.45, 0.1, 0.5); stick_to_tip(P_FRK, None, FACEPOS, 0.9, 0.6)
    if 1.75 < t < 1.9: N.face('blank')
    elif t >= 1.9: N.face('smile')
    k = t / d; cam_set(cam, lerp((21.4, 50.0, 3.55), (20.3, 50.5, 3.45), eio(k)), FACEPOS, lerp(46, 62, k), shake=0.002, t=T, fstop=2.4, focus=FACEFRONT)

SHOTS = [(0.0, s01a), (1.75, s01b), (L(2) - 0.1, s02), (L(3) - 0.1, s03), (L(4) - 0.1, s04a), (L(4) + 2.3, s04b), (L(5) - 0.1, s05a), (L(5) + 1.6, s05b),
 (L(6) - 0.1, s06), (L(7) - 0.1, s07a), (L(7) + 2.0, s07b), (L(8) - 0.1, s08), (L(9) - 0.15, s09), (L(10) - 0.1, s10a), (L(10) + 1.25, s10b), (L(11) - 0.15, s11),
 (L(12) - 0.1, s12), (L(13) - 0.3, s13), (L(14) - 0.1, s14), (L(15) - 0.1, s15), (L(16) - 0.1, s16), (L(17) - 0.1, s17), (L(18) - 0.1, s18a), (L(18) + 1.6, s18b),
 (L(19) - 0.1, s19a), (L(19) + 1.3, s19b), (L(20) - 0.1, s20), (L(21) - 0.1, s21a), (L(21) + 1.3, s21b), (L(22) - 0.1, s22), (L(23) - 0.1, s23a), (L(23) + 1.2, s23b),
 (L(24) - 0.1, s24a), (L(24) + 1.4, s24b), (L(25) - 0.1, s25), (L(26) - 0.1, s26), (L(27) - 0.1, s27a), (L(27) + 1.5, s27b), (L(28) - 0.1, s28), (L(29) - 0.1, s29), (L(30) - 0.1, s30)]
FB = [round(s * FPS) for s, _ in SHOTS] + [round(END * FPS)]
LAST = [-1]
def apply(f):
    i = max(j for j in range(len(SHOTS)) if FB[j] <= f); T = f / FPS; s0 = FB[i] / FPS; d = (FB[i + 1] - FB[i]) / FPS
    if LAST[0] != i: park_all(); park_extra(); LAST[0] = i
    SHOTS[i][1](T - s0, d, T)

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'stills'
    if mode == 'stills':
        sel = [int(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else range(len(SHOTS))
        for i in sel:
            f = (FB[i] + FB[i + 1]) // 2; LAST[0] = -1; render_frames(apply, [f], f'/home/claude/p7/out/st/s{i:02d}')
    else:
        a, b = int(sys.argv[2]), int(sys.argv[3]); SC.frame_start = FB[a]; SC.frame_end = FB[b] - 1; studio.APPLY[0] = apply
        SC.render.use_overwrite = False; SC.render.use_placeholder = True
        SC.render.filepath = '/home/claude/p7/out/fr/g_'; bpy.ops.render.render(animation=True)
    print('DONE', round(time.time() - t0, 1), flush=True)
