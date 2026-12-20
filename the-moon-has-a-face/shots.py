# THE MOON HAS A FACE — "In this town, never let the moon see your face" (Noob W, Blender studio). 2026-12-20
import sys, json, math, random, time, os; sys.path.insert(0, '/home/claude/bl')
from studio import *; import studio
from moonhill import *
from lipsync import letters_to_shapes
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
def blinking(T, seed): per = 2.6 + (seed % 5) * 0.41; return ((T + seed * 0.77) % per) < 0.1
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
SKIPFOG = ('moon_m', 'moonface_m')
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
    W['stars'].hide_render = False; MOON.strength(moon_e); KEY.data.energy = 0
def day():
    RAMP[0].color = (0.78, 0.86, 0.97, 1); RAMP[1].color = (0.32, 0.55, 0.9, 1); WBG.inputs['Strength'].default_value = 0.9
    SUN.data.energy = 3.6; SUN.data.color = (1.0, 0.92, 0.8); FILL.data.energy = 0; set_windows(W, 0.0); SC.view_settings.exposure = 0.35
    FMR.inputs['From Min'].default_value = 40; FMR.inputs['From Max'].default_value = 400; FMU.inputs[1].default_value = 0.22; FEM.inputs['Color'].default_value = (0.75, 0.84, 0.95, 1)
    for l in W['lamps']: l.data.energy = 0
    W['stars'].hide_render = True; MOON.strength(0.9); KEY.data.energy = 0
def sun_from(vec, elev_deg=None):
    d = Vector(vec).normalized(); SUN.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
def key(pos, look, e=600, col=(0.75, 0.85, 1.0)):
    KEY.location = pos; KEY.data.energy = e; KEY.data.color = col; d_ = Vector(look) - Vector(pos); KEY.rotation_euler = d_.to_track_quat('-Z', 'Y').to_euler()
KS = 0.8; KM = 0.6
def yaw_to(dx, dy): return math.atan2(dx, -dy)
def head(ch): bpy.context.view_layer.update(); return ch.head.matrix_world.translation.copy()
def moon_at(loc, cam_pos=None):
    MOON.place(loc); sun_from(Vector(loc) - Vector((0, 0, 0)))
def shoot(pos, look, lens, **kw):
    cam_set(cam, pos, look, lens, **kw); bpy.context.view_layer.update(); MOON.aim(cam.matrix_world.translation)
def snap(t, at, dur=0.12): return eout(seg(t, at, at + dur))
def park():
    park_all(); KEY.data.energy = 0; KEY.location = (0, 0, -50)
    for n in W['houses']: shutters(W, n, 0.0)
def street_folk(T, rise=0.0, face='kid1', look=(0, 0), spin=0.0, tilt=0.0):
    POS = [(-2.6, 24), (2.4, 28), (-0.6, 33), (3.0, 37), (-3.2, 41), (0.8, 46)]
    for i, (ch, (x, y)) in enumerate(zip(TP, POS)):
        r_ = rise * (0.75 + 0.25 * ((i * 37) % 5) / 4)
        ch.place(x, y, r_ * 9.0, yaw_to(0.1 * (i - 2.5), 1) + spin * math.sin(T * 0.7 + i), KS)
        ch.pose(up=0.6 * min(1, rise * 3) + tilt, sL=0.5 * min(1, rise * 2), sR=0.5 * min(1, rise * 2), lL=0.2 * rise, lR=-0.15 * rise, bob=0.0)
        ch.face(face, None, False, look)

# ---------------- shots ----------------
def c00(t, d, T):   # HOOK: Noob faces us in the dark street; behind him the giant moon's eyes SNAP open
    night(); SC.view_settings.exposure = 0.7; MP = Vector((14, 250, 195)); moon_at(MP); o = snap(t, 0.35); MOON.set(o, o, (0, 0.6 * o), 0.0, glow=o)
    N.place(0, 8, 0, yaw_to(1.4, -3.0), KS); N.pose(up=-0.1 + 0.35 * eout(seg(t, 0.5, 0.9)), aL=0.15, aR=0.15, lean=-0.06)
    act(N, 'scared' if t > 0.45 else 'worried', T, None, blink=False, look=(0, -14) if t > 0.45 else (0, 0))
    hp = head(N); pk = 0.6 * snap(t, 0.35, 0.18) * (1 - seg(t, 0.6, 1.2)); k = eio(t / d)
    C_ = hp + Vector((1.6, -3.0 + 0.4 * k, -0.9)); dv = (MP - C_).normalized() * 0.5 + (hp - C_).normalized() * 0.5
    shoot(C_, C_ + dv * 10, 20 + 4 * pk, shake=0.003 + 0.01 * pk, t=T); key(hp + Vector((2.0, -3, 1.6)), hp, 700)
def s01b(t, d, T):  # "...and it looked right at me": extreme close-up, the pupils slide onto the camera
    night(); moon_at((0, 470, 175)); k = eio(seg(t, 0.1, 0.9 * d)); MOON.set(1, 1, (lerp(-1, 0, k), lerp(0.6, 0, k)), 0.0, glow=1)
    c_ = Vector((0, 470, 175)); shoot(Vector((lerp(6, 0, k), 140, lerp(120, 150, k))), c_ + Vector((0, 0, 14)), lerp(48, 62, k), shake=0.002, t=T)
def s02(t, d, T):   # the rule: the whole street slams its shutters, one house after another
    night(); moon_at((-30, 470, 150)); MOON.set(0.25 + 0.2 * math.sin(T * 1.3) ** 2, None, (0, 0.4), 0.0)
    for i, n in enumerate(W['houses']): shutters(W, n, eout(seg(t, 0.2 + 0.11 * (i % 9) + 0.05 * (i // 9), 0.42 + 0.11 * (i % 9) + 0.05 * (i // 9))))
    k = eio(t / d); shoot(Vector((lerp(7, 3, k), lerp(-6, 2, k), lerp(16, 12, k))), Vector((0, 70, 30)), 22, shake=0.0015, t=T)
def s03(t, d, T):   # MIA on the garden wall, pointing up: "Noob, look! The moon is smiling at us!" (moon huge behind her, grinning)
    night(); SC.view_settings.exposure = 0.6; MP = Vector((-9, 250, 200)); moon_at(MP); MOON.set(1, 1, (0.3, -0.2), 0.45 + 0.25 * eio(t / d), glow=0.5)
    MI.place(-0.6, -3.0, 1.3, yaw_to(-0.9, -1.0), KM); MI.pose(aL=2.7 + 0.12 * math.sin(T * 9), aR=0.3, up=0.25, bob=0.08 * abs(math.sin(T * 7))); act(MI, 'lily', T, 'mia', seed=2, look=(-10, -12))
    N.place(1.6, -5.2, 0, yaw_to(-0.3, 1), KS); N.pose(up=0.45); act(N, 'worried', T, seed=1, look=(0, -14))
    mp = head(MI); k = eio(t / d); C_ = mp + Vector((-1.5, -3.2 + 0.5 * k, -0.8)); dv = (MP - C_).normalized() * 0.5 + (mp - C_).normalized() * 0.5
    shoot(C_, C_ + dv * 10, 21, shake=0.002, t=T); key(mp + Vector((-1.5, -3, 1.0)), mp, 520, (1.0, 0.82, 0.62))
def s04a(t, d, T):  # "My little sister waved at it": from behind, tiny Mia waving up at the giant moon
    night(); moon_at((-15, 470, 165)); MOON.set(1, 1, (0, 0.55), 0.35)
    MI.place(-0.6, -3.0, 1.3, yaw_to(0, 1), KM); MI.pose(sR=2.4 + 0.5 * math.sin(T * 8), aL=0.1, up=0.5); act(MI, 'lily', T, seed=2)
    N.place(2.4, -4.4, 0, yaw_to(-0.2, 1), KS); N.pose(up=0.4); act(N, 'worried', T, seed=1)
    mp = head(MI); k = eio(t / d); shoot(mp + Vector((1.4, -6.5 + 1.0 * k, -1.2)), mp + Vector((-0.6, 6, 3.6)), 22, shake=0.0015, t=T)
def s04b(t, d, T):  # "...and the moon WINKED back": close-up, the grin spreads, one eye closes
    night(); moon_at((0, 470, 175)); tw = WT('winked', L(4)) - (L(4) - 0.1) + 0.1
    wk = math.sin(math.pi * seg(t, tw, tw + 0.35)); MOON.set(1, 1 - wk, (0, 0.5), eout(seg(t, 0.0, tw + 0.3)) * 0.8, glow=0.5)
    c_ = Vector((0, 470, 175)); k = eio(t / d); shoot(Vector((0, lerp(90, 120, k), 140)), c_ + Vector((0, 0, -4)), lerp(42, 48, k), shake=0.002 + 0.006 * wk, t=T)
def s05(t, d, T):   # "Then everyone who looked up started to float": townsfolk lift off the street toward the moon
    night(); moon_at((-10, 470, 175)); MOON.set(1, 1, (0, 0.8), 0.6, glow=1)
    rise = eio(seg(t, 0.15, d)); street_folk(T, rise, 'stare', (0, -18), spin=0.25)
    k = eio(t / d); shoot(Vector((0.8, 14, 1.2)), Vector((0, 34, lerp(6, 13, k))), 21, shake=0.002, t=T)
def s06(t, d, T):   # GRAN at her window, shutters half shut: "Don't look at it! It takes whoever it sees!"
    night(); moon_at((300, 380, 160)); MOON.set(1, 1, (0.6, 0.3), 0.6)
    shutters(W, 'nh', 0.55 - 0.1 * math.sin(T * 10) ** 2)
    GR.place(-2.75, -15.75, 0.55, yaw_to(0, 1), 0.86); GR.pose(up=0.1, aL=0.9, aR=0.9, lean=0.15); act(GR, 'gran', T, 'gran', seed=4, blink=False, look=dart(T, 2, 10))
    gp = head(GR); k = eio(t / d); shoot(gp + Vector((0.5, 3.6 - 0.7 * k, 0.1)), gp + Vector((0, 0, 0.1)), 30, fstop=3.2, focus=gp, shake=0.0035, t=T); key(gp + Vector((2.5, 3, 1.2)), gp, 260, (1.0, 0.75, 0.5))
def s07(t, d, T):   # Noob covers Mia's eyes and pulls her back to the door; she is already floating a little
    night(); moon_at((-10, 470, 175)); MOON.set(1, 1, (0.2, 0.9), 0.7, glow=1)
    k = eio(seg(t, 0.2, d)); y = lerp(-4.0, -13.5, k)
    MI.place(-0.2, y + 0.6, 0.9 * (1 - k) + 0.35, yaw_to(0, 1), KM); MI.pose(sL=0.6 * (1 - k), sR=0.6 * (1 - k), up=0.4 * (1 - k), lL=0.2, lR=-0.2); MI.face('lily_scared', None, False, (0, -10))
    N.place(0.0, y - 0.9, 0, yaw_to(0, 1), KS); N.pose(aL=1.45, aR=1.45, up=0.3, lean=-0.1, lL=0.3 * math.sin(T * 10), lR=-0.3 * math.sin(T * 10)); act(N, 'scared', T, None, blink=False, look=(0, -16))
    np_ = head(N); shoot(np_ + Vector((2.6, 6.5, -0.6)), np_ + Vector((-0.3, 0, -0.9)), 24, shake=0.004, t=T); key(np_ + Vector((2, 4, 1.5)), np_, 300)
def s08(t, d, T):   # MORNING: everyone is back on the street... and they all turn to us with the moon's grin
    day(); moon_at((-60, 520, 260)); MOON.set(0, 0, (0, 0), 0.8)
    turn = eout(seg(t, 0.55 * d, 0.55 * d + 0.25)); street_folk(T, 0.0, 'widegrin' if turn > 0.5 else 'kid1', (0, 0))
    for i, ch in enumerate(TP): ch.root.rotation_euler.z = lerp(yaw_to(0, 1), yaw_to(0.1 * (i - 2.5), -1) + math.pi * 0, turn) if turn > 0 else yaw_to(0, 1)
    k = eio(t / d); shoot(Vector((0.4, lerp(10, 15, k), 3.2)), Vector((0, 36, 3.0)), lerp(30, 38, k), shake=0.0015, t=T)
def s09(t, d, T):   # "And my sister keeps asking me to look up": Mia turns, the moon's grin on her face; tilt up to the moon -> loop
    day() if t < 0.5 * d else night(); MI.place(0.6, 6.0, 0, yaw_to(-0.2, -1), KM); tilt = eio(seg(t, 0.55 * d, d))
    MI.pose(aR=2.8 if t > 0.25 * d else 0.4, up=0.2); MI.face('miamoon' if t > 0.15 * d else 'lily', None, False, (0, -6))
    moon_at((-10, 470, 175) if t >= 0.5 * d else (-60, 520, 260)); o = snap(t, 0.85 * d, 0.12); MOON.set(o, o, (0, 0.6 * o), 0.0, glow=o)
    mp = head(MI); shoot(mp + Vector((0.3, -3.2, 0.1 - 0.6 * tilt)), Vector(lerp(mp, Vector((-10, 470, 175)), tilt * 0.06)) + Vector((0, 0, 30 * tilt)), 26 - 4 * tilt, shake=0.002, t=T)
    if t < 0.5 * d: key(mp + Vector((-2, -3, 1.5)), mp, 0)
NAMES = None
SH_ = [(0.0, c00), (WT('and', L(1) + 0.5) - 0.05, s01b), (L(2) - 0.1, s02), (L(3) - 0.1, s03), (L(4) - 0.1, s04a), (WT('and', L(4) + 0.3) - 0.05, s04b),
       (L(5) - 0.1, s05), (L(6) - 0.1, s06), (L(7) - 0.1, s07), (L(8) - 0.1, s08), (L(9) - 0.1, s09)]
SHOTS = SH_; FB = [round(s * FPS) for s, _ in SHOTS] + [round(END * FPS)]
LAST = [-1]
def apply(f):
    i = max(j for j in range(len(SHOTS)) if FB[j] <= f); T = f / FPS; s0 = FB[i] / FPS; d = (FB[i + 1] - FB[i]) / FPS
    if LAST[0] != i: park(); LAST[0] = i
    SHOTS[i][1](T - s0, d, T)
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
