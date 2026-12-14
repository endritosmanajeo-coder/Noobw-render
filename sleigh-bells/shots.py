# SLEIGH BELLS — "If you hear sleigh bells tonight... don't look" (Noob W, Blender studio). 2026-12-14
import sys, json, math, random, time; sys.path.insert(0, '/home/claude/bl')
from studio import *; import studio
from bellstreet import *
from snowtown import _n
from lipsync import letters_to_shapes
import soundfile as sf
TM = json.load(open('/home/claude/p12/build/timing.json')); LN = TM['lines']; END = TM['end']
def L(i): return LN[f'{i:02d}'][0]
def LE(i): return LN[f'{i:02d}'][1]
a_, sr_ = sf.read('/home/claude/p12/build/voice.wav'); hop = sr_ / FPS; nF = int(len(a_) / hop) + 2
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
def jump(t, t0, dur=0.5, h=1.2):
    a = t - t0
    if a < -0.16 or a > dur + 0.22: return 0.0, 1.0
    if a < 0: return 0.0, 1 - 0.2 * math.sin(math.pi / 2 * (a + 0.16) / 0.16)
    if a <= dur: u = a / dur; return h * 4 * u * (1 - u), 1 + 0.12 * math.sin(math.pi * u)
    v = (a - dur) / 0.22; return 0.0, 1 - 0.22 * math.sin(math.pi * v)
def squash(ch, sq, base=1.0): k = 1 / math.sqrt(max(0.3, sq)); ch.root.scale = (base * k, base * k, base * sq)
# ---------------- build ----------------
t0 = time.time(); SC = reset_scene((540, 960), 4); _c = SC.cycles; _c.max_bounces = 3; _c.diffuse_bounces = 1; _c.glossy_bounces = 1; _c.transparent_max_bounces = 6; _c.use_light_tree = True; _c.use_adaptive_sampling = False; _c.denoising_prefilter = 'FAST'
WRLD, WBG = sky_world(0.08, 25, 200); SUN = sun(0.3, 25, 200, (0.55, 0.65, 1.0)); RAMP = [n for n in WRLD.node_tree.nodes if n.type == 'VALTORGB'][0].color_ramp.elements
nt = WRLD.node_tree; cr_ = [n for n in nt.nodes if n.type == 'VALTORGB'][0]; b2 = cr_.outputs['Color'].links[0].to_node
tc_ = _n(nt, 'ShaderNodeTexCoord'); vo = _n(nt, 'ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 260; sr2 = _n(nt, 'ShaderNodeValToRGB'); E_ = sr2.color_ramp.elements
E_[0].position = 0.0; E_[0].color = (1, 1, 1, 1); E_[1].position = 0.045; E_[1].color = (0, 0, 0, 1); nt.links.new(tc_.outputs['Generated'], vo.inputs['Vector']); nt.links.new(vo.outputs['Distance'], sr2.inputs['Fac'])
STARK = _n(nt, 'ShaderNodeMath'); STARK.operation = 'MULTIPLY'; STARK.inputs[1].default_value = 1.0; ad = _n(nt, 'ShaderNodeMix'); ad.data_type = 'RGBA'; ad.blend_type = 'ADD'; ad.inputs['Factor'].default_value = 1.0
nt.links.new(sr2.outputs['Color'], STARK.inputs[0]); nt.links.new(cr_.outputs['Color'], ad.inputs['A']); nt.links.new(STARK.outputs[0], ad.inputs['B']); nt.links.new(ad.outputs['Result'], b2.inputs['Color'])
rng = random.Random(4); W = build_bellstreet(rng); BM = Bellman(); SNOW = W['snowfall']
MOON = light('AREA', (20, 60, 60), 0, (0.55, 0.65, 1.0), 60, name='moon'); KEY = light('AREA', (0, 0, -50), 0, (1.0, 0.85, 0.7), 3, name='key')
CAST = dict(noobw=dict(shirt='#0d69ac', pants='#4b974b', logo='W', phones=True, face='smile'),
            leo=dict(skin='#ffcc99', shirt='#c0392b', stripe='#f4f1e8', pants='#f4f1e8', arms='shirt', hair='glb:messy', hairc='#6b3e1e', face='happy'))
C = {k: Char(k, v) for k, v in CAST.items()}; N, LEO = C['noobw'], C['leo']; cam = make_cam()
for nm in ('smy0', 'smy1', 'smy2', 'smy3'): D.objects[nm].rotation_euler = (0, 0, 0)          # yard snowmen face OUR wall
W['final'].rotation_euler = (0, 0, 0)
for nm in ('wingS', 'wingL'): D.objects[nm].location.z = -900          # clean window: no muntins across the face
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
    if not m_.use_nodes or m_.name.startswith(('flake', 'frostglass', 'flame')): continue
    nt_ = m_.node_tree; out_ = next((n for n in nt_.nodes if n.type == 'OUTPUT_MATERIAL'), None)
    if out_ is None or not out_.inputs['Surface'].is_linked: continue
    b_ = nt_.nodes.get('Principled BSDF')
    if b_ is not None and not b_.inputs['Emission Strength'].is_linked and b_.inputs['Emission Strength'].default_value > 1.5: continue
    src_ = out_.inputs['Surface'].links[0].from_socket; gn_ = nt_.nodes.new('ShaderNodeGroup'); gn_.node_tree = D.node_groups['FOG']
    nt_.links.new(src_, gn_.inputs[0]); nt_.links.new(gn_.outputs[0], out_.inputs['Surface']); NFOG += 1
for m_ in D.materials: m_.cycles.emission_sampling = 'NONE'
def fog(start, end, dens, col): FMR.inputs['From Min'].default_value = start; FMR.inputs['From Max'].default_value = end; FMU.inputs[1].default_value = dens; FEM.inputs['Color'].default_value = (*col, 1)
print('built', round(time.time() - t0, 1), 'objects', len(D.objects), 'fog', NFOG, flush=True)
NIGHT_SKY = ((0.05, 0.07, 0.16), (0.005, 0.008, 0.03)); HOR_SKY = ((0.06, 0.03, 0.07), (0.006, 0.0, 0.012)); DAY_SKY = ((0.8, 0.87, 0.95), (0.35, 0.55, 0.85))
def mood(day=0.0, horror=0.0, T=0.0, flick=0.0, inside=True):
    sky = [lerp(lerp(NIGHT_SKY[j], HOR_SKY[j], horror), DAY_SKY[j], day) for j in range(2)]; RAMP[0].color = (*sky[0], 1); RAMP[1].color = (*sky[1], 1)
    WBG.inputs['Strength'].default_value = lerp(0.08, 0.75, day); STARK.inputs[1].default_value = (1 - day)
    SUN.data.energy = lerp(0.3, 2.4, day); SUN.data.color = lerp((0.55, 0.65, 1.0), (1.0, 0.93, 0.85), day); MOON.data.energy = lerp(lerp(20000, 12000, horror), 0, day)
    fl = 1.0 if flick <= 0 else (0.2 + 0.8 * (math.sin(T * 37) > -0.3) * (math.sin(T * 11) > -0.7))
    fire = 0.75 + 0.25 * math.sin(T * 13) * math.sin(T * 7.3 + 1)
    W['fireL'].data.energy = 1500 * fire * lerp(lerp(1, 0.55, horror), 0.25, day)
    for i, f in enumerate(W['flames']): f.scale = (1, 1, 0.75 + 0.35 * abs(math.sin(T * (9 + i * 2.3) + i)))
    W['roomL'].data.energy = lerp(lerp(260, 80, horror), 200, day) * fl; W['moonin'].data.energy = lerp(lerp(2600, 3200, horror), 0, day)
    W['porchL'].data.energy = 400 * (1 - day) * fl
    for Lp in W['lamps']: Lp.data.energy = 600 * (1 - day) * fl * lerp(1, 0.6, horror)
    set_bulbs(lerp(lerp(1.0, 0.4, horror), 0.5, day) * fl); SC.view_settings.exposure = lerp(lerp(0.35, 0.2, horror), 0.0, day)
    hc = RAMP[0].color; ws = WBG.inputs['Strength'].default_value
    fog(lerp(lerp(20, 14, horror), 30, day), lerp(lerp(140, 100, horror), 220, day), lerp(lerp(0.55, 0.72, horror), 0.42, day), (hc[0] * ws * 1.1, hc[1] * ws * 1.1, hc[2] * ws * 1.1))
def snow(T, dens=1.0): SNOW.update(cam, T, dens=dens)
def key(pos, look, e=2500, col=(1.0, 0.85, 0.7)):
    KEY.location = pos; KEY.data.energy = e; KEY.data.color = col; d_ = Vector(look) - Vector(pos); KEY.rotation_euler = d_.to_track_quat('-Z', 'Y').to_euler()
def curtains(open_=0.0, stitches=1.0):
    W['curL'].location.x = -0.85 - 1.75 * open_; W['curR'].location.x = 0.85 + 1.75 * open_
    for i, st in enumerate(W['stitches']): st.scale = (1, 1, 1) if stitches * 9 > i else (0, 0, 0)
def park():
    park_all(); BM.hide(); curtains(0, 1); W['final'].location = (0, 0, -900); W['finalhead'].rotation_euler = (0, 0, 0); W['door'].location = (4.5, 6.15, 1.8); W['door'].rotation_euler = (0, 0, 0)
    KEY.data.energy = 0; KEY.location = (0, 0, -50)
def bm_window(T, t, k=1.0, target=(0.3, 7.0, 3.75)):
    BM.place(0.25, 7.6, 0, 0.0, 0.6); BM.pose(hz=4.8, lean=0.7, tilt=0.25 * math.sin(T * 0.9), hup=0.55, arms=((1.9, 0.15, 0.5), (1.7, 0.25, 0.6)), legs=((0.6, 1.0), (0.6, 1.0))); BM.ring(T, k)
    bpy.context.view_layer.update(); hp = BM.head.matrix_world.translation; dv = Vector(target) - hp; BM.root.location = BM.root.location + dv
def c00(t, d, T):   # FRAME 1: a face made of bells pressed to the frosted window, Leo's hand on the glass
    mood(T=T); curtains(1, 0); bm_window(T, t, 0.6); LEO.place(-1.15, 4.75, 0, math.pi - 0.5, 0.8); act(LEO, 'scared', T, seed=2); LEO.pose(aR=1.85, sR=0.35, up=0.2)
    k = eio(t / d); cam_set(cam, lerp((0.3, 2.6, 3.8), (0.3, 3.3, 3.8), k), (0.3, 6.6, 3.75), 40, shake=0.002, t=T, fstop=5.0, focus=(0.3, 6.9, 3.75)); snow(T)
def s01b(t, d, T):  # the street at night: every curtain shut
    mood(T=T, inside=False); k = eio(t / d); cam_set(cam, lerp((-18, 12, 9), (-8, 14, 7), k), (6, 38, 4), 26, shake=0.001, t=T); snow(T)
def s02a(t, d, T):  # the curtains are sewn shut
    mood(T=T); curtains(0, 1); k = eio(t / d); cam_set(cam, lerp((0.9, 3.2, 3.9), (0.5, 4.2, 3.6), k), (0, 5.62, 3.4), 40, shake=0.001, t=T, fstop=2.6, focus=(0, 5.62, 3.4)); key((2, 3, 5), (0, 5.6, 3.4), 300); snow(T)
def s02b(t, d, T):  # ...and every snowman faces the wall
    mood(T=T, inside=False); a = lerp(-0.5, 0.6, eio(t / d)); c = Vector((-16 + 3.5, 33.2, 2.6)); x0 = D.objects['sm2'].location
    cam_set(cam, (x0.x + math.sin(a) * 7, x0.y - math.cos(a) * 7, 3.4), (x0.x, x0.y + 1.5, 3.0), 30, shake=0.001, t=T); snow(T)
def s03(t, d, T):   # LEO: "Noob! Sleigh bells! It's Santa!"
    mood(T=T); z, sq = jump(t, 0.45, 0.45, 1.0); LEO.place(1.0, 2.6, z, 0.25, 0.8); squash(LEO, sq, 0.8); act(LEO, 'happy' if t < 0.4 else 'sparkle', T, 'leo', seed=2)
    LEO.pose(sL=2.6 * (z > 0.05) + 0.3, sR=2.6 * (z > 0.05) + 0.3, up=0.15); N.place(3.6, -2.4, 0.3, 0.6); act(N, 'smile', T, seed=1); idle(N, T, yaw=-0.4, bob=-0.6, lL=1.3, lR=1.3)
    k = eio(t / d); cam_set(cam, lerp((0.2, -3.4, 3.4), (0.4, -2.4, 3.5), k), (1.0, 2.6, 3.6 + 0.5 * z), 32, shake=0.004, t=T, fstop=3.2, focus=(1.0, 2.6, 3.8)); snow(T)
def s04(t, d, T):   # he pulled the curtain — the stitches pop
    mood(T=T); o = eout(seg(t, 0.35, 0.8)); curtains(o, 1 - seg(t, 0.2, 0.5)); LEO.place(-0.9, 4.9, 0, math.pi - 0.4, 0.8); act(LEO, 'determined', T, seed=2); LEO.pose(aL=1.9 - 0.4 * o, sL=0.3 + 1.0 * o, aR=1.7, up=0.3)
    cam_set(cam, (3.4, 1.8, 4.0), (-0.3, 5.7, 3.7), 28, shake=0.003 + 0.01 * (0.35 < t < 0.6), t=T); key((2, 3, 5), (0, 5.6, 3.4), 400); snow(T)
def s05a(t, d, T):  # ...something with a face made of bells looked back
    mood(T=T, horror=0.5); curtains(1, 0); bm_window(T, t, 1.0 - 0.8 * seg(t, 0.2, 0.6)); k = eout(seg(t, 0, d))
    cam_set(cam, lerp((0.3, 2.4, 3.75), (0.3, 3.6, 3.75), k), (0.3, 6.6, 3.75), 36, shake=0.003, t=T, fstop=5.0, focus=(0.3, 6.9, 3.75)); snow(T)
def s05b(t, d, T):  # Leo's face, frozen
    mood(T=T, horror=0.5); curtains(1, 0); LEO.place(0.5, 4.6, 0, 0.0, 0.8); act(LEO, 'shocked', T, blink=False); LEO.pose(up=0.15, sL=0.3, sR=0.3)
    cam_set(cam, (0.75, 2.9, 3.35), (0.5, 4.6, 3.55), 44, fstop=2.2, focus=(0.5, 4.1, 3.6), shake=0.002, t=T); key((0.4, 7, 4), (0.5, 4.6, 3.5), 1500, (0.55, 0.65, 1.0)); snow(T)
def s06(t, d, T):   # every time it rings, it comes closer — at the end of the street
    mood(T=T, horror=0.7, inside=False); BM.place(40, 24, 0, math.pi / 2 + 0.2, 1.0); BM.pose(tilt=0.3 * math.sin(T * 2)); BM.ring(T, 0.9)
    k = eio(t / d); cam_set(cam, lerp((-4, 14, 3.0), (-1, 15.5, 3.4), k), (40, 24, 7), 30, shake=0.002, t=T); snow(T)
def s07(t, d, T):   # "Ring." the end of our street
    mood(T=T, horror=0.85, inside=False, flick=1); BM.place(16, 23, 0, math.pi / 2 + 0.5, 1.0); BM.pose(tilt=-0.35, hup=-0.1); BM.ring(T, 1.0 if t < 0.6 else 0.2)
    cam_set(cam, (6, 13, 1.2), (16, 23, 9), 24, roll=0.06, shake=0.004 + 0.02 * (t < 0.3), t=T); snow(T)
def s08(t, d, T):   # "Ring." our front door
    mood(T=T, horror=1, inside=False, flick=1); BM.place(4.6, 9.2, 0, 0.0, 0.62); BM.pose(lean=0.15, arms=((1.5, 0.1, 0.3), (0.2, 0.2, 0.3)), hup=0.1); BM.ring(T, 1.0 if t < 0.6 else 0.2)
    cam_set(cam, (9.5, 15, 2.5), (4.6, 8.2, 3.6), 30, roll=-0.05, shake=0.004 + 0.02 * (t < 0.3), t=T); snow(T)
def s09(t, d, T):   # LEO: "Noob... it's inside."
    mood(T=T, horror=1, flick=0.5); W['door'].location = (3.5, 6.0, 1.8); W['door'].rotation_euler = (0, 0, 1.3); curtains(1, 0)
    LEO.place(-1.0, -1.0, 0, -0.45, 0.8); act(LEO, 'scared', T, 'leo', look=dart(T, 2), seed=2); LEO.pose(up=0.05, aL=0.6, aR=0.6)
    cam_set(cam, (-2.3, -3.4, 3.4), (-1.0, -1.0, 3.6), 42, fstop=2.2, focus=(-1.0, -1.4, 3.6), shake=0.002, t=T); key((-3, -3, 5), (-1, -1, 3.5), 900, (1.0, 0.55, 0.3)); snow(T)
def s10(t, d, T):   # I pushed Leo against the wall. Just like the snowmen.
    mood(T=T, horror=1, flick=0.5); u = eout(seg(t, 0, 0.7)); LEO.place(lerp(-1.0, -0.6, u), lerp(-1.0, -4.5, u), 0, 0.0, 0.8); act(LEO, 'scared', T, seed=2)
    LEO.pose(aL=0.3, aR=0.3) if u < 1 else LEO.pose(up=-0.1); N.place(lerp(0.6, 1.2, u), lerp(-0.2, -4.3, u), 0, 0.0); act(N, 'determined', T, seed=1); N.pose(aL=1.2 * (1 - u) + 0.3, up=-0.05)
    (N.run(T * 11) if u < 0.9 else None); k = eio(t / d); cam_set(cam, lerp((0.4, 0.6, 4.4), (0.4, -0.6, 4.6), k), (0.3, -5.5, 3.4), 30, shake=0.005, t=T); key((0, 2, 6), (0.3, -5, 3), 700, (1.0, 0.55, 0.3)); snow(T)
def s11(t, d, T):   # "Don't look at it. Look at me."  (seen from the wall: their faces)
    mood(T=T, horror=1); LEO.place(-0.6, -4.5, 0, 0.35, 0.8); act(LEO, 'scared', T, look=(14, 0), seed=2); LEO.pose(up=0.05)
    N.place(1.2, -4.3, 0, -0.55); act(N, 'worried', T, 'noob', look=(-14, 0), seed=1); N.pose(yaw=-0.25, aL=1.2, sL=0.4, tilt=0.1)
    k = eio(t / d); cam_set(cam, lerp((-5.4, -5.6, 4.5), (-4.6, -5.6, 4.4), k), (0.3, -4.4, 4.0), 30, fstop=3.0, focus=(0.3, -4.4, 4.2), shake=0.002, t=T); key((0.5, -5.6, 6.5), (0.4, -4.3, 4), 600, (1.0, 0.6, 0.4)); snow(T)
def s12(t, d, T):   # the bells stopped. Right behind us.
    mood(T=T, horror=1); LEO.place(-0.6, -4.5, 0, 0.0, 0.8); act(LEO, 'scared', T, seed=2); LEO.pose(); N.place(1.2, -4.3, 0, 0.0); act(N, 'scared', T, seed=1); N.pose()
    BM.place(0.3, -1.2, 0, 0.0, 0.55); BM.pose(lean=0.45, tilt=0.4 * eio(seg(t, 0, d)), hup=-0.3, arms=((0.4, 0.1, 0.5), (0.4, 0.1, 0.5))); BM.ring(T, 0.0)
    k = eio(t / d); cam_set(cam, lerp((-4.6, 1.8, 1.2), (-4.2, 1.2, 1.2), k), (0.4, -3.2, 4.4), 24, roll=0.07, shake=0.002, t=T); key((4, 2, 6), (0.5, -3, 4), 500, (0.55, 0.65, 1.0)); snow(T)
def s13(t, d, T):   # it reached for Leo... so I turned around
    mood(T=T, horror=1); LEO.place(-0.6, -4.5, 0, 0.0, 0.8); act(LEO, 'scared', T, seed=2); LEO.pose()
    tr = eio(seg(t, 0.9, 1.5)); N.place(1.2, -4.3, 0, math.pi * tr); act(N, 'scared' if tr < 0.5 else 'determined', T, seed=1); N.pose(sR=0.6 * tr, aR=0.4 * tr)
    BM.place(0.3, -1.6, 0, 0.0, 0.55); BM.pose(lean=0.6, tilt=0.3, hup=-0.45, arms=((lerp(0.4, 1.4, eio(seg(t, 0, 0.9))), 0.15, 0.3), (0.4, 0.1, 0.5))); BM.ring(T, 0.0)
    cam_set(cam, (2.6, -7.0 + 0.6, 3.9) if False else (3.6, -2.6, 4.3), (0.9, -3.9, 4.3), 32, shake=0.003 + 0.02 * (t > 1.4), t=T); key((3, -2, 6), (1, -4.6, 4), 800, (1.0, 0.4, 0.35)); snow(T)
def s14(t, d, T):   # morning: the snowmen face the wall. They're the kids who looked.
    mood(day=1, T=T, inside=False); k = eio(t / d); cam_set(cam, lerp((-40, 27.5, 3.2), (-12, 27.5, 3.4), k), lerp((-36, 34, 3.2), (-8, 34, 3.4), k), 30, shake=0.001, t=T); snow(T, 0.4)
def s15a(t, d, T):  # a new one in our yard. Wearing my headphones.
    mood(day=1, T=T, inside=False); W['final'].location = (1.6, 9.8, 0); k = eio(t / d)
    cam_set(cam, lerp((4.6, 15.2, 4.4), (3.6, 13.6, 4.6), k), (1.6, 9.8, 4.4), 32, fstop=3.5, focus=(1.6, 9.8, 4.6), shake=0.001, t=T); snow(T, 0.4)
def s15b(t, d, T):  # Leo at the window, looking at it
    mood(day=1, T=T); curtains(1, 0); W['final'].location = (1.6, 9.8, 0); LEO.place(0.1, 4.9, 0, math.pi - 0.2, 0.8); act(LEO, 'sad', T, seed=2); LEO.pose(aR=1.7, sR=0.1, up=-0.05)
    k = eio(t / d); cam_set(cam, lerp((3.0, 0.6, 4.4), (2.6, 1.3, 4.3), k), (0.9, 9.5, 3.4), 28, fstop=5.0, focus=(0.4, 4.9, 3.5), shake=0.001, t=T); snow(T, 0.4)
def s16a(t, d, T):  # LEO: "If you hear the bells tonight... don't look."
    mood(day=1, T=T); curtains(1, 0); LEO.place(0.4, 4.9, 0, 0.15, 0.8); act(LEO, 'sad', T, 'leo', seed=2); LEO.pose(up=0.05)
    k = eio(t / d); cam_set(cam, lerp((0.6, 2.4, 3.55), (0.55, 2.9, 3.5), k), (0.4, 4.9, 3.5), 44, fstop=2.2, focus=(0.4, 4.45, 3.55), shake=0.001, t=T); key((2, 2, 5), (0.4, 4.9, 3.5), 500, (1.0, 0.95, 0.9)); snow(T, 0.4)
def s16b(t, d, T):  # the snowman's head turns... to look at YOU
    mood(day=1, T=T, inside=False); W['final'].location = (1.6, 9.8, 0); W['finalhead'].rotation_euler = (0, 0, math.pi * 0.95 * eio(seg(t, 0.6, 1.6)))
    k = eio(t / d); cam_set(cam, lerp((1.7, 15.0, 4.7), (1.65, 13.6, 4.8), k), (1.6, 9.8, 4.75), 40, fstop=3.0, focus=(1.6, 9.8, 4.8), shake=0.001, t=T); snow(T, 0.4)
SH_ = [(0.0, c00), (1.6, s01b), (L(2) - 0.1, s02a), (L(2) + 1.5, s02b), (L(3) - 0.1, s03), (L(4) - 0.1, s04), (L(5) - 0.1, s05a), (L(5) + 1.4, s05b), (L(6) - 0.1, s06), (L(7) - 0.1, s07),
       (L(8) - 0.1, s08), (L(9) - 0.1, s09), (L(10) - 0.1, s10), (L(11) - 0.1, s11), (L(12) - 0.1, s12), (L(13) - 0.1, s13), (L(14) - 0.1, s14), (L(15) - 0.1, s15a), (L(15) + 1.9, s15b),
       (L(16) - 0.1, s16a), (LE(16) + 0.15, s16b)]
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
                    if all(lo[j] < cp_[j] < hi[j] for j in range(3)) and o.name not in ('ground',): print('CAM INSIDE', i, o.name, flush=True)
            LAST[0] = -1; render_frames(apply, [f], f'/home/claude/p12/out/st/s{i:02d}')
    else:
        a, b = int(sys.argv[2]), int(sys.argv[3]); SC.frame_start = FB[a]; SC.frame_end = FB[b] - 1; studio.APPLY[0] = apply
        SC.render.use_overwrite = False; SC.render.use_placeholder = True; SC.render.filepath = '/home/claude/p12/out/fr/g_'; bpy.ops.render.render(animation=True)
    print('DONE', flush=True)
