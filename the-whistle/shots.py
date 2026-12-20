# THE WHISTLE — "In this town, you never whistle after dark" (Noob W, Blender studio). 2026-12-15
import sys, json, math, random, time, re; sys.path.insert(0, '/home/claude/bl')
from studio import *; import studio
from harbor import *
from mailtown import set_windows
from icelake import scarf
from snowtown import Snow
from lipsync import letters_to_shapes
import soundfile as sf
P = '/home/claude/p17'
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
rng = random.Random(3); W = build_harbor(rng); WH = Whistler()
FILL = light('AREA', (0, -40, 30), 0, (0.55, 0.65, 1.0), 30, name='fill'); KEY = light('AREA', (0, 0, -50), 0, (1.0, 0.85, 0.7), 3, name='key')
for l_ in (KEY, FILL):
    for a_v in ('visible_camera', 'visible_glossy', 'visible_transmission'):
        try: setattr(l_, a_v, False)
        except Exception: pass
CAST = dict(noobw=dict(shirt='#0d69ac', pants='#4b974b', logo='W', phones=True, face='smile'),
            benny=dict(shirt='#5dade2', pants='#2e4053', arms='shirt', hair='glb:messy', hairc='#7b4a2a', face='kid2'),
            gp=dict(shirt='#5d4037', pants='#2c3e50', arms='shirt', hair='glb:gpa', hairc='#dfe3e6', face='grandpa'))
C = {k: Char(k, v) for k, v in CAST.items()}; N, BEN, GP = C['noobw'], C['benny'], C['gp']
from icelake import beard
beard(GP); D.objects['gp_beard'].location.z = -0.42; D.objects['gp_beard'].scale = (0.8, 1, 0.55); D.objects['gp_mst'].location.z = 0.44
cam = make_cam(); SNOW = Snow(900, 0.05, (44, 52, 30))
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
def mood(T=0.0, haze=1.0, benny=1.0, lamp=1.0):
    RAMP[0].color = (0.06, 0.08, 0.11, 1); RAMP[1].color = (0.008, 0.01, 0.02, 1); WBG.inputs['Strength'].default_value = 0.12
    SUN.data.energy = 0.12; SUN.data.color = (0.6, 0.7, 1.0); FILL.data.energy = 220; set_windows(W, 2.6); SC.view_settings.exposure = 0.0
    FMR.inputs['From Min'].default_value = 6; FMR.inputs['From Max'].default_value = 120; FMU.inputs[1].default_value = 0.68 * haze; FEM.inputs['Color'].default_value = (0.055, 0.07, 0.09, 1)
    W['lanL'].data.energy = 220 * lamp; W['lanb'].scale = (1, 1, 1) if lamp > 0 else (0, 0, 0); W['lhL'].data.energy = 3000; W['beam'].rotation_euler = (0, 0, T * 0.55)
    W['bglow_m'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 2.2 * benny; W['bennyL'].data.energy = 120 * benny
    for i, b in enumerate(W['boats']): b.location.z = 0.15 * math.sin(T * 1.1 + i * 1.7); b.rotation_euler.y = 0.04 * math.sin(T * 0.9 + i)
    KEY.data.energy = 0
def key(pos, look, e=2500, col=(1.0, 0.85, 0.7)):
    KEY.location = pos; KEY.data.energy = e; KEY.data.color = col; d_ = Vector(look) - Vector(pos); KEY.rotation_euler = d_.to_track_quat('-Z', 'Y').to_euler()
KS = 0.8; DZ = 4.0
def yaw_to(dx, dy): return math.atan2(dx, -dy)
def head(ch): bpy.context.view_layer.update(); return ch.head.matrix_world.translation.copy()
def whead(): bpy.context.view_layer.update(); return WH.head.matrix_world.translation.copy()
def snow(T, dens=0.5): SNOW.update(cam, T, wind=(0.6, 0.2), fall=1.5, dens=dens, glow=0.3)
def whist(T, t0, t1): return 1.0 if t0 <= T <= t1 else 0.0
def park():
    park_all(); WH.hide(); KEY.data.energy = 0; KEY.location = (0, 0, -50); W['bmouth'].scale = (1, 1, 1)
# ---------------- shots ----------------
def c00(t, d, T):   # HOOK: Noob's terrified face; behind him in the fog, a giant pale face with a round whistling mouth
    mood(T); snow(T); N.place(2.4, 6.0, DZ, yaw_to(1, -0.25), KS); N.pose(up=0.15, aL=0.25, aR=0.25, lean=-0.05); act(N, 'scared', T, None, blink=False, look=dart(T, 0, 16))
    WH.place(-17, -1.5, -9, yaw_to(1, 0.1), 1.0); WH.pose(lean=0.15, pucker=0.5 + 0.5 * math.sin(T * 6))
    hp = head(N); k = eio(t / d); cam_set(cam, hp + Vector((lerp(5.2, 4.2, k), -1.2, 0.3)), hp + Vector((-2.2, -0.6, 2.2)), 24, shake=0.003, t=T); key(hp + Vector((3, 1.5, 1.5)), hp, 240, (1.0, 0.72, 0.42))
def s01b(t, d, T):  # "...and someone inside whistled back": Benny's glowing window, a small silhouette with a round mouth
    mood(T); snow(T); W['bmouth'].scale = (1 + 0.4 * math.sin(T * 7), 1, 1 + 0.4 * math.sin(T * 7)); k = eio(t / d)
    cam_set(cam, Vector((1.5 - 0.6 * k, lerp(-14, -4, k), lerp(9.0, 11.2, k))), Vector((0, 13.8, 11.8)), 32, shake=0.002, t=T)
def s02(t, d, T):   # the rule: wide harbor in the fog, the lighthouse beam sweeping
    mood(T); snow(T, 0.3); k = eio(t / d); cam_set(cam, Vector((lerp(30, 22, k), -44, lerp(16, 12, k))), Vector((-2, 6, 6)), 24, shake=0.001, t=T)
def s03(t, d, T):   # BENNY: "Noob, teach me! Just once!"
    mood(T); snow(T); BEN.place(0.6, 6.0, DZ, yaw_to(0.7, -0.8), 0.62); BEN.pose(aL=1.6 + 0.4 * math.sin(T * 8), aR=1.6 + 0.4 * math.sin(T * 8 + 1), up=0.4, bob=0.1 * abs(math.sin(T * 6)))
    act(BEN, 'kid2', T, 'benny', seed=3); N.place(3.2, 5.2, DZ, yaw_to(-0.8, 0.4), KS); N.pose(up=-0.2); act(N, 'worried', T, seed=1)
    bp = head(BEN); k = eio(t / d); cam_set(cam, bp + Vector((1.2, -2.8 + 0.4 * k, 0.2)), bp, 30, fstop=3.0, focus=bp, shake=0.002, t=T); key(Vector((2.4, 4.0, 7.8)), bp, 200, (1.0, 0.72, 0.42))
def s04(t, d, T):   # Noob whistles three notes over the water... and far out in the fog, something whistles them back
    mood(T); snow(T); N.place(0.4, 4.9, DZ, yaw_to(0, -1), KS); wt = whist(T, L(4) + 0.35, L(4) + 1.7)
    N.pose(up=0.1, aL=0.2, aR=0.2); N.face('smile' if wt else 'worried', 'F' if wt else None, False, (0, 0)) if True else None
    WH.place(-6, -72, -4, yaw_to(0.1, 1), 1.0); WH.pose(pucker=whist(T, L(4) + 2.0, L(4) + 3.4))
    hp = head(N); k = eio(t / d); cam_set(cam, hp + Vector((0.9, 3.2 - 0.6 * k, 0.6)), Vector((-4, -60, 12)), 28, shake=0.002, t=T)
def s05(t, d, T):   # every night the song got longer... and the fog got closer (past the boats, through the beam)
    mood(T, 1.1); snow(T, 0.4); k = eio(t / d); WH.place(lerp(-14, -6, k), lerp(-52, -36, k), -6, yaw_to(0.25, 1), 1.0); WH.pose(lean=0.08, pucker=0.5 + 0.5 * math.sin(T * 5))
    cam_set(cam, Vector((lerp(10, 7, k), 2.0, 6.2)), whead() + Vector((0, 0, -10)), 26, shake=0.002, t=T)
def s06(t, d, T):   # GRANDPA by the lantern: "When the song is finished... it comes inside."
    mood(T); GP.place(1.6, 5.6, DZ, yaw_to(-0.3, -1), KS); GP.pose(up=-0.1, aR=0.8, sR=0.2); act(GP, 'grandpa', T, 'gp', seed=4, blink=False)
    hp = head(GP); k = eio(t / d); cam_set(cam, hp + Vector((-1.2, -2.4 + 0.5 * k, 0.1)), hp, 32, fstop=2.8, focus=hp, shake=0.0015, t=T); key(Vector((2.4, 4.0, 7.6)), hp, 260, (1.0, 0.72, 0.42))
def s07(t, d, T):   # tonight: the face is right at the deck, whistling the whole song (except the last note)
    mood(T, 0.9); snow(T); k = eio(t / d); WH.place(-1.0, lerp(-14, -10, k), -21, yaw_to(0, 1), 1.0); WH.pose(lean=0.25, pucker=0.5 + 0.5 * math.sin(T * 6))
    N.place(-5.2, 6.4, DZ, yaw_to(0.3, -1), KS); N.pose(lean=-0.25, up=0.45, aL=1.0, aR=1.0); act(N, 'scared', T, blink=False, look=(14, 18))
    cam_set(cam, Vector((2.2, 8.8, 5.4)), whead() + Vector((0, 0, -1.0)), 22, roll=0.08, shake=0.004, t=T); key(whead() + Vector((4, 8, 2)), whead(), 900, (1.0, 0.72, 0.42))
def s08(t, d, T):   # "from Benny's room... someone finished it": the silhouette's mouth; the giant face turns to the window
    mood(T, 0.9); snow(T); m_ = 1 + 0.6 * whist(T, L(8) + 1.0, L(8) + 2.3); W['bmouth'].scale = (m_, 1, m_)
    WH.place(-12, 2.0, -15, yaw_to(0.9, 0.5), 1.0); WH.pose(lean=0.2, hyaw=-0.5 * eio(t / d), pucker=0.0)
    k = eio(t / d); cam_set(cam, Vector((lerp(-6, -3, k), lerp(-2, 4, k), 11.0)), Vector((0, 13.8, 11.8)), 30, shake=0.002, t=T)
def s09(t, d, T):   # "Would you have whistled?" — the same frame as the start (loop)
    mood(T); snow(T); N.place(2.4, 6.0, DZ, yaw_to(1, -0.25), KS); N.pose(up=0.15, aL=0.25, aR=0.25, lean=-0.05); act(N, 'scared', T, 'noob', blink=False, look=dart(T, 0, 16))
    WH.place(-17, -1.5, -9, yaw_to(1, 0.1), 1.0); WH.pose(lean=0.15, pucker=0.0)
    hp = head(N); k = eio(t / d); cam_set(cam, hp + Vector((lerp(4.2, 5.2, k), -1.2, 0.3)), hp + Vector((-2.2, -0.6, 2.2)), 24, shake=0.003, t=T); key(hp + Vector((3, 1.5, 1.5)), hp, 240, (1.0, 0.72, 0.42))
SH_ = [(0.0, c00), (2.3, s01b), (L(2) - 0.1, s02), (L(3) - 0.1, s03), (L(4) - 0.1, s04), (L(5) - 0.1, s05), (L(6) - 0.1, s06), (L(7) - 0.1, s07), (L(8) - 0.1, s08), (L(9) - 0.1, s09)]
SHOTS = SH_; FB = [round(s * FPS) for s, _ in SHOTS] + [round(END * FPS)]
LAST = [-1]
def apply(f):
    i = max(j for j in range(len(SHOTS)) if FB[j] <= f); T = f / FPS; s0 = FB[i] / FPS; d = (FB[i + 1] - FB[i]) / FPS
    if LAST[0] != i: park(); LAST[0] = i
    SHOTS[i][1](T - s0, d, T)
if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'stills'
    json.dump({'names': [s[1].__name__ for s in SHOTS], 'fb': FB, 'end': END}, open(P + '/build/cuts.json', 'w'))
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
