# EYES CLOSED — "On Christmas Eve, keep your eyes closed" (Noob W, Blender studio). 2026-12-15
import sys, json, math, random, time; sys.path.insert(0, '/home/claude/bl')
from studio import *; import studio
from sleepover import *
from snowtown import _n, Snow
from lipsync import letters_to_shapes
import soundfile as sf
TM = json.load(open('/home/claude/p13/build/timing.json')); LN = TM['lines']; END = TM['end']
def L(i): return LN[f'{i:02d}'][0]
def LE(i): return LN[f'{i:02d}'][1]
a_, sr_ = sf.read('/home/claude/p13/build/voice.wav'); hop = sr_ / FPS; nF = int(len(a_) / hop) + 2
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
t0 = time.time(); SC = reset_scene((540, 960), 4); _c = SC.cycles; _c.max_bounces = 3; _c.diffuse_bounces = 1; _c.glossy_bounces = 1; _c.transparent_max_bounces = 4; _c.use_light_tree = True; _c.use_adaptive_sampling = False; _c.denoising_prefilter = 'FAST'
WRLD, WBG = sky_world(0.08, 25, 200); SUN = sun(0.3, 25, 200, (0.55, 0.65, 1.0)); RAMP = [n for n in WRLD.node_tree.nodes if n.type == 'VALTORGB'][0].color_ramp.elements
rng = random.Random(4); W = build_sleepover(rng); PK = Peeker()
FILL = light('AREA', (0, 0, 6.3), 0, (0.5, 0.6, 1.0), 8, name='fill'); KEY = light('AREA', (0, 0, -50), 0, (1.0, 0.85, 0.7), 2, name='key')
CAST = dict(noobw=dict(shirt='#0d69ac', pants='#4b974b', logo='W', phones=True, face='sleep'),
            ollie=dict(skin='#ffcc99', shirt='#27ae60', stripe='#f4f1e8', pants='#1e8449', arms='shirt', hair='glb:spiky', hairc='#d35400', face='freckles'))
C = {k: Char(k, v) for k, v in CAST.items()}; N, OL = C['noobw'], C['ollie']
OLHAT = elf_hat(OL.neck, (0, 0, 1.3), 0.6, (0.15, 0, 0), 'olhat'); OLEARS = [obj('olear', cone_mesh(0.18, 0.02, 0.8, 8), (x * 0.72, 0, 0.75), (0, x * 1.3, 0), OL.neck, mat('#ffcc99', 0.42)) for x in (-1, 1)]
OLLANT = obj('ollant', sphere_mesh(0.22, 12), (0, 0, -900), (0, 0, 0), None, mat('#ffcf7a', 0.3, emit=9.0)); OLL = light('POINT', (0, 0, -900), 0, (1.0, 0.72, 0.38), 0.3, name='olL')
KC = [('#ffcc99', 'glb:messy', '#5a3620'), ('#7c5c46', 'glb:afro', '#2b1d14'), ('#f5cd30', 'glb:pony', '#e8c27a'), ('#eab892', 'glb:bob', '#b5652a')]
ELVES = [Char(f'e{i}', dict(skin=s, shirt='#1e8449', pants='#c0392b', arms='shirt', hair=h, hairc=hc, face='stare')) for i, (s, h, hc) in enumerate(KC)]
EHATS = [elf_hat(e.neck, (0, 0, 1.3), 0.6, (0.15, 0, 0), f'ehat{i}') for i, e in enumerate(ELVES)]
cam = make_cam()
def elfmode(on):
    OLHAT.scale = (1, 1, 1) if on else (0, 0, 0)
    for e in OLEARS: e.scale = (1, 1, 1) if on else (0, 0, 0)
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
    if not m_.use_nodes: continue
    nt_ = m_.node_tree; out_ = next((n for n in nt_.nodes if n.type == 'OUTPUT_MATERIAL'), None)
    if out_ is None or not out_.inputs['Surface'].is_linked: continue
    b_ = nt_.nodes.get('Principled BSDF')
    if b_ is not None and not b_.inputs['Emission Strength'].is_linked and b_.inputs['Emission Strength'].default_value > 1.5: continue
    src_ = out_.inputs['Surface'].links[0].from_socket; gn_ = nt_.nodes.new('ShaderNodeGroup'); gn_.node_tree = D.node_groups['FOG']
    nt_.links.new(src_, gn_.inputs[0]); nt_.links.new(gn_.outputs[0], out_.inputs['Surface'])
for m_ in D.materials: m_.cycles.emission_sampling = 'NONE'
print('built', round(time.time() - t0, 1), 'objects', len(D.objects), flush=True)
def mood(day=0.0, horror=0.0, T=0.0, hall=0.0):
    sky = lerp((0.05, 0.07, 0.16), (0.8, 0.87, 0.95), day); RAMP[0].color = (*sky, 1); RAMP[1].color = (*lerp((0.005, 0.008, 0.03), (0.35, 0.55, 0.85), day), 1)
    WBG.inputs['Strength'].default_value = lerp(0.08, 0.75, day); SUN.data.energy = lerp(0.3, 2.0, day)
    W['moonL'].data.energy = lerp(lerp(3200, 2400, horror), 4000, day); W['moonL'].data.color = lerp((0.55, 0.68, 1.0), (1.0, 0.92, 0.8), day)
    FILL.data.energy = lerp(lerp(110, 60, horror), 160, day); W['nightL'].data.energy = 400 * (1 - day) * (1 - 0.6 * horror); W['hallL'].data.energy = 450 * hall
    set_bulbs(lerp(lerp(1.0, 0.5, horror), 0.3, day)); SC.view_settings.exposure = lerp(lerp(0.0, -0.1, horror), -0.2, day)
    FMR.inputs['From Min'].default_value = 6; FMR.inputs['From Max'].default_value = 40; FMU.inputs[1].default_value = lerp(0.25, 0.1, day); FEM.inputs['Color'].default_value = (0.01, 0.015, 0.03, 1)
def key(pos, look, e=2500, col=(1.0, 0.85, 0.7)):
    KEY.location = pos; KEY.data.energy = e; KEY.data.color = col; d_ = Vector(look) - Vector(pos); KEY.rotation_euler = d_.to_track_quat('-Z', 'Y').to_euler()
def lie(ch, x, kind, T, who=None, seed=0, look=(0, 0), blink=False, sit=0.0):
    ch.place(x, lerp(-0.3, 2.5, sit), lerp(2.0, 0.7, sit), 0.0, 0.8); ch.root.rotation_euler = (-math.pi / 2 * (1 - sit), 0, 0); ch.pose(lL=1.5 * sit, lR=1.5 * sit, bob=-0.3 * sit); act(ch, kind, T, who, look, blink, seed)
def blankets(sitO=0.0):
    for b, k in ((W['bedN']['blanket'], 0), (W['bedO']['blanket'], sitO)): b.location.z = 1.0 + 0.0 * k; b.scale = (1, 1, 1)
def park():
    park_all(); PK.hide(); elfmode(False); OLLANT.location = (0, 0, -900); OLL.data.energy = 0; W['hat'].location = (0, 0, -900); W['door'].rotation_euler = (0, 0, 0)
    KEY.data.energy = 0; KEY.location = (0, 0, -50); blankets()
def pkcam(off, look=(0, 0, 0.3)):
    bpy.context.view_layer.update(); M = PK.head.matrix_world; return M @ Vector(off), M @ Vector(look)
def pk_over(x, T, lean=0.9, tilt=0.0, lamp=1.0, y=-0.2):
    PK.place(x, y, 0, 0.0, 0.5); PK.pose(lean=lean, tilt=tilt, hup=-0.2, armR=(1.4, 0.1, 0.9), armL=(0.5, 0.2, 0.6), lamp=lamp)
# ---------------- shots ----------------
def c00(t, d, T):   # FRAME 1: you open your eyes... and its face is right there
    mood(horror=1, T=T); pk_over(-3.3, T, lean=1.05, tilt=0.25 + 0.05 * math.sin(T * 3), lamp=0.3); k = eout(t / d)
    p, l = pkcam((0.15, -2.9 + 0.5 * k, 0.4)); cam_set(cam, p, l, 30, roll=0.1, shake=0.003, t=T); lp_, _ = pkcam((0.0, -1.4, -1.6)); key(lp_, l, 160, (1.0, 0.6, 0.3))
def s01b(t, d, T):  # two kids, eyes shut, fairy lights
    mood(T=T); lie(N, -3.3, 'sleep', T); lie(OL, 3.0, 'sleep', T); k = eio(t / d); cam_set(cam, lerp((-5.6, -4.4, 6.0), (-5.2, -3.8, 5.8), k), (0.6, 2.6, 1.8), 20, shake=0.001, t=T)
def s02a(t, d, T):  # parents check every bed twice
    mood(T=T, hall=1); W['door'].rotation_euler = (0, 0, -0.9); lie(N, -3.3, 'sleep', T); k = eio(t / d)
    cam_set(cam, lerp((1.0, 4.4, 4.6), (0.8, 4.1, 4.4), k), (-0.3, -5.2, 2.6), 26, shake=0.001, t=T)
def s02b(t, d, T):  # even the dog sleeps blindfolded
    mood(T=T); k = eio(t / d); lie(N, -3.3, 'sleep', T); lie(OL, 3.0, 'sleep', T); cam_set(cam, lerp((0.7, -1.4, 2.8), (0.5, -0.6, 2.5), k), (-0.3, 3.0, 0.8), 30, fstop=2.8, focus=(-0.3, 2.8, 0.9), shake=0.001, t=T); key((1.5, 0, 4), (-0.3, 3, 1), 250)
def s03(t, d, T):   # OLLIE: "That's the dumbest rule ever..."
    mood(T=T); lie(OL, 3.0, 'grin' if t > 1.2 else 'smug', T, 'ollie', seed=3, blink=True, sit=1.0); OL.pose(lL=1.5, lR=1.5, bob=-0.3, aL=1.2, aR=1.2, sL=0.6, sR=0.6, tilt=0.1 * math.sin(T * 3))
    k = eio(t / d); cam_set(cam, lerp((1.6, -1.6, 4.5), (2.0, -0.8, 4.5), k), (3.0, 2.5, 4.3), 32, fstop=2.8, focus=(3.0, 2.2, 4.4), shake=0.002, t=T); key((0.8, -1.5, 5.6), (3, 2.5, 4.3), 260)
def s04(t, d, T):   # my cousin Ollie was sleeping over (Noob squeezes his eyes shut)
    mood(T=T); lie(N, -3.3, 'sleep', T); lie(OL, 3.0, 'smug', T, blink=True, sit=1.0)
    k = eio(t / d); cam_set(cam, lerp((-3.3, 2.0, 6.4), (-3.3, 2.6, 5.4), k), (-3.3, 3.5, 2.4), 38, shake=0.001, t=T); key((-3.3, 2, 6), (-3.3, 3.6, 2.4), 500, (0.7, 0.8, 1.0))
def s05(t, d, T):   # at midnight, the door creaked open
    mood(T=T, horror=0.6, hall=eio(seg(t, 0.2, d))); lie(N, -3.3, 'sleep', T); lie(OL, 3.0, 'sleep', T); W['door'].rotation_euler = (0, 0, -1.2 * eio(seg(t, 0.1, d))); k = eio(t / d)
    cam_set(cam, lerp((2.8, 0.8, 3.0), (2.4, 0.2, 3.0), k), (-0.2, -5.1, 2.4), 28, roll=0.05, shake=0.001, t=T)
def s06(t, d, T):   # something tall, holding a lantern, leaned over every bed
    mood(T=T, horror=1, hall=1); W['door'].rotation_euler = (0, 0, -1.2); x = lerp(0.0, -2.6, eio(seg(t, 0, d))); PK.place(x, lerp(-4.0, -0.6, eio(seg(t, 0, d * 0.7))), 0, 0.3, 0.5)
    PK.pose(lean=lerp(0.3, 0.8, seg(t, 0.5, d)), tilt=0.15 * math.sin(T * 1.3), hup=-0.1, armR=(1.4, 0.1, 0.9)); lie(N, -3.3, 'sleep', T); lie(OL, 3.0, 'sleep', T)
    cam_set(cam, (-5.3, 4.5, 5.6), (-0.8, -2.2, 3.6), 22, roll=-0.06, shake=0.002, t=T)
def s07(t, d, T):   # "Asleep... asleep..." — over Noob's face
    mood(T=T, horror=1, hall=1); W['door'].rotation_euler = (0, 0, -1.2); pk_over(-3.3, T, lean=1.0, tilt=0.3 * math.sin(T * 1.2)); lie(N, -3.3, 'sleep', T)
    k = eio(t / d); bpy.context.view_layer.update(); nh = N.head.matrix_world.translation; ph = PK.head.matrix_world.translation
    p_, _ = pkcam((0.7, 1.7 - 0.3 * k, 1.1)); cam_set(cam, p_, nh, 26, shake=0.002, t=T); key(nh + Vector((1.2, -0.8, 1.6)), nh, 140, (1.0, 0.6, 0.3))
def s08(t, d, T):   # it stopped at Ollie's bed — Ollie's eyes are open
    mood(T=T, horror=1, hall=1); W['door'].rotation_euler = (0, 0, -1.2); pk_over(3.0, T, lean=lerp(0.4, 1.0, eio(seg(t, 0, d))), tilt=-0.2); lie(OL, 3.0, 'scared', T, look=dart(T, 3), blink=False)
    k = eio(t / d); cam_set(cam, lerp((3.0, 2.6, 6.2), (3.0, 3.0, 5.4), k), (3.0, 3.6, 2.4), 36, shake=0.002, t=T)
def s09(t, d, T):   # "Awake."
    mood(T=T, horror=1, hall=1); W['door'].rotation_euler = (0, 0, -1.2); lamp = 0.3 if t < d * 0.7 else 0.0; pk_over(3.0, T, lean=1.15, tilt=0.45 * eio(seg(t, 0, 0.8)), lamp=lamp)
    lie(OL, 3.0, 'shocked', T, blink=False); p, l = pkcam((0.9, -2.8, 0.3)); lp_, _ = pkcam((0.0, -1.4, -1.6)); key(lp_, l, 140 * lamp, (1.0, 0.6, 0.3))
    cam_set(cam, p, l, 30, roll=0.12, shake=0.004 + 0.02 * (t > d * 0.65), t=T)
def s10(t, d, T):   # morning: Ollie's bed is empty. A tiny green hat on the pillow.
    mood(day=1, T=T); W['hat'].location = (3.0, 3.75, 2.1); lie(N, -3.3, 'sleep', T, sit=1.0); N.face('worried'); k = eio(t / d)
    cam_set(cam, lerp((1.2, -2.0, 4.6), (2.2, 1.4, 3.8), k), (3.0, 3.75, 2.2), 32, fstop=3.0, focus=(3.0, 3.75, 2.2), shake=0.001, t=T)
def s11(t, d, T):   # Santa's elves aren't elves
    mood(day=1, T=T); lie(N, -3.3, 'worried', T, 'noob' if False else None, seed=1, blink=True, sit=1.0); N.pose(lL=1.5, lR=1.5, bob=-0.3, aL=1.0, aR=1.0, up=-0.1)
    bpy.context.view_layer.update(); hp = N.root.matrix_world.translation; W['hat'].location = (-3.3, 0.9, 2.5); W['hat'].rotation_euler = (0.3, 0, 0.5)
    k = eio(t / d); cam_set(cam, lerp((-2.4, -2.2, 4.9), (-2.8, -1.4, 4.8), k), (-3.3, 2.4, 4.4), 30, fstop=2.8, focus=(-3.3, 2.0, 4.3), shake=0.001, t=T)
def s12(t, d, T):   # they're the kids who opened their eyes (elves in the dark hallway)
    mood(T=T, horror=1, hall=0.8); W['door'].rotation_euler = (0, 0, -1.65)
    for i, e in enumerate(ELVES): e.place(-1.5 + i * 1.0, -8.0 - (i % 2) * 1.0, 0, math.pi + 0.15 * (i - 1.5), 0.5); e.face('stare'); e.pose(up=0.1 * math.sin(T * 2 + i))
    k = eio(t / d); cam_set(cam, lerp((-0.2, -1.2, 3.1), (-0.1, -2.6, 3.0), k), (0, -8.0, 2.8), 26, shake=0.001, t=T); key((0, -5.8, 0.6), (0, -8.8, 3.6), 900, (1.0, 0.5, 0.2))
def s13(t, d, T):   # tonight, the door creaked again
    mood(T=T, horror=1, hall=eio(seg(t, 0.3, d))); W['door'].rotation_euler = (0, 0, -1.2 * eio(seg(t, 0.2, d))); lie(N, -3.3, 'sleep', T)
    k = eio(t / d); cam_set(cam, lerp((-3.3, 1.6, 6.2), (-3.3, 2.4, 5.6), k), (-3.3, 3.5, 2.4), 34, shake=0.001, t=T); key((-1, -2, 4), (-3.3, 3.5, 2.4), 300, (1.0, 0.6, 0.3))
def s14(t, d, T):   # OLLIE (an elf now): "Noob... are you asleep?"
    mood(T=T, horror=1, hall=1); W['door'].rotation_euler = (0, 0, -1.2); elfmode(True); OL.place(-1.2, 3.2, 0, -1.2, 0.8); act(OL, 'stare', T, 'ollie_w', blink=False)
    OL.pose(lean=0.5, tilt=0.35, aR=1.4, up=-0.2); lie(N, -3.3, 'sleep', T); bpy.context.view_layer.update(); hp = OL.head.matrix_world.translation
    OLLANT.location = hp + Vector((0.6, -0.6, -1.6)); OLL.location = OLLANT.location; OLL.data.energy = 420; key((-2.6, 2.0, 2.4), hp, 160, (1.0, 0.6, 0.3))
    k = eio(t / d); cam_set(cam, hp + Vector((-2.4 + 0.5 * k, -0.9 + 0.2 * k, -0.5)), hp, 32, fstop=2.4, focus=hp, roll=0.08, shake=0.002, t=T)
def s15(t, d, T):   # "Keep your eyes closed."
    mood(T=T, horror=1, hall=1); lie(N, -3.3, 'sleep', T); W['door'].rotation_euler = (0, 0, -1.2); k = eio(t / d)
    cam_set(cam, lerp((-3.3, 3.2, 4.6), (-3.3, 3.5, 3.9), k), (-3.3, 3.6, 2.5), 40, shake=0.002, t=T); key((-2.4, 3.2, 4), (-3.3, 3.6, 2.5), 400, (1.0, 0.6, 0.3))
SH_ = [(0.0, c00), (1.6, s01b), (L(2) - 0.1, s02a), (L(2) + 1.7, s02b), (L(3) - 0.1, s03), (L(4) - 0.1, s04), (L(5) - 0.1, s05), (L(6) - 0.1, s06), (L(7) - 0.1, s07), (L(8) - 0.1, s08),
       (L(9) - 0.1, s09), (L(10) - 0.1, s10), (L(11) - 0.1, s11), (L(12) - 0.1, s12), (L(13) - 0.1, s13), (L(14) - 0.1, s14), (L(15) - 0.1, s15)]
SHOTS = SH_; FB = [round(s * FPS) for s, _ in SHOTS] + [round(END * FPS)]
LAST = [-1]
def apply(f):
    i = max(j for j in range(len(SHOTS)) if FB[j] <= f); T = f / FPS; s0 = FB[i] / FPS; d = (FB[i + 1] - FB[i]) / FPS
    if LAST[0] != i: park(); LAST[0] = i
    SHOTS[i][1](T - s0, d, T)
if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'stills'
    if mode == 'stills':
        import os
        if os.environ.get('FAST'): SC.render.resolution_percentage = 50
        sel = [int(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else range(len(SHOTS))
        for i in sel:
            f = (FB[i] + FB[i + 1]) // 2; LAST[0] = -1; render_frames(apply, [f], f'/home/claude/p13/out/st/s{i:02d}')
    else:
        a, b = int(sys.argv[2]), int(sys.argv[3]); SC.frame_start = FB[a]; SC.frame_end = FB[b] - 1; studio.APPLY[0] = apply
        SC.render.use_overwrite = False; SC.render.use_placeholder = True; SC.render.filepath = '/home/claude/p13/out/fr/g_'; bpy.ops.render.render(animation=True)
    print('DONE', flush=True)
