# THE FACE SHOP — all shots, code-driven (Blender 5.3 + studio.py/sets.py). 2026-12-13
# usage: python3 shots.py stills            -> mid frame of every shot  (out/st/s_XX.jpg)
#        python3 shots.py render i j        -> shots i..j-1 full frames (out/fr/g_####.jpg, global frame numbers)
import sys, json, math, random, time; sys.path.insert(0, '/home/claude/bl')
from studio import *; import studio
from sets import *
from lipsync import letters_to_shapes
import soundfile as sf

TM = json.load(open('/home/claude/p8/build/timing.json')); LN = TM['lines']; END = TM['end']
def L(i): return LN[f'{i:02d}'][0]
a_, sr_ = sf.read('/home/claude/p8/build/voice.wav'); hop = sr_ / FPS; nF = int(len(a_) / hop) + 2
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


def queue(T, n=4):
    for i in range(n): c = TP[i]; c.place(598 + (i % 2) * 3.4, -6 - i * 3.6, 0, 0); idle(c, T, seed=i, up=0.35); c.face(FK[i % 8])

def crowd(T, wave=True):
    pts = [(-26, 116), (-23, 115), (-6, 116), (-3, 115.5), (-28, 119.5), (-7, 119.5), (-24.5, 121), (-2, 118)]
    for i, (x, y) in enumerate(pts):
        c = TP[i]; c.place(x, y, 0, math.pi + 0.15 * math.sin(i)); c.face(['happy', 'grin', 'smile', 'kid2'][i % 4])
        if wave: idle(c, T, seed=i, aR=2.7 + 0.35 * math.sin(T * 8 + i), sR=0.25, bob=abs(math.sin(T * 6 + i)) * 0.25)

def alley_noob(T, face='scared', up=0.6):
    N.place(17.4, 51.2, 0, math.pi / 2 - 0.3); N.pose(lL=1.3, lR=1.3, bob=-1.25 + 0.06 * math.sin(T * 10), lean=0.25, up=up); N.face(face)

def gi_peek(T, rise):
    GI.place(52, 51, -rise, -math.pi / 2); GI.pose(lean=0.7, up=-0.55, tilt=0.25, aL=-0.75, aR=-0.75, curl=0.5); GI.open_eyes(1); GI.glow(0.2)
