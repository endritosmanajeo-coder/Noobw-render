# THE FLOOR IS LAVA (Noob W, Blender studio). 2026-12-14
import sys, math, time
exec(open('/home/claude/p8/base.py').read().replace('/home/claude/p8/', '/home/claude/p9/'))
NB = Char('nb', dict(skin='#cc8e69', shirt='#2ecc71', pants='#1c2833', hair='spiky', hairc='#f39c12', face='smug', sleeves=True))
# lava
LAVA = D.materials.new('lava'); LAVA.use_nodes = True; nt = LAVA.node_tree; Nn = nt.nodes; b = Nn['Principled BSDF']
tc = Nn.new('ShaderNodeTexCoord'); nz = Nn.new('ShaderNodeTexNoise'); nz.noise_dimensions = '4D'; nz.inputs['Scale'].default_value = 0.08; nz.inputs['Detail'].default_value = 4
nt.links.new(tc.outputs['Object'], nz.inputs['Vector']); cr = Nn.new('ShaderNodeValToRGB'); E = cr.color_ramp.elements
E[0].position = 0.46; E[0].color = (0.12, 0.01, 0.0, 1); E[1].position = 0.62; E[1].color = (1.0, 0.42, 0.02, 1)
nt.links.new(nz.outputs['Fac'], cr.inputs['Fac']); nt.links.new(cr.outputs['Color'], b.inputs['Base Color']); nt.links.new(cr.outputs['Color'], b.inputs['Emission Color'])
b.inputs['Roughness'].default_value = 0.85; LAVA_E = b.inputs['Emission Strength']; LAVA_W = nz.inputs['W']
GROUNDS = [o for o in D.objects if o.type == 'MESH' and o.name.split('.')[0] in ('ground', 'road', 'slab', 'curb', 'dash') and len(o.material_slots)]
for o in GROUNDS: o['m0'] = o.material_slots[0].material.name

RAMP = [n for n in WRLD.node_tree.nodes if n.type == 'VALTORGB'][0].color_ramp.elements
def mood(k):
    RAMP[0].color = (*lerp(lin('#d6ecff'), lin('#ff7a2e'), k), 1); RAMP[1].color = (*lerp(lin('#3f8ee0'), lin('#2a0a22'), k), 1)
    SUN.data.energy = lerp(3.4, 1.4, k); SUN.data.color = lerp((1.0, 0.95, 0.86), (1.0, 0.55, 0.35), k); WBG.inputs['Strength'].default_value = lerp(0.55, 0.25, k)
def lava(k, T):
    mood(min(1.0, k * (0.45 + 0.55 * clamp((T - 26) / 8))))
    for o in GROUNDS: o.material_slots[0].material = LAVA if k > 0 else D.materials[o['m0']]
    LAVA_E.default_value = k * (1.3 + 0.7 * math.sin(T * 2.2)); LAVA_W.default_value = T * 0.15
# clock
def tex_clock(s_):
    s, c = surf(512, 256); c.set_source_rgb(0.08, 0.08, 0.1); rr(c, 4, 4, 508, 252, 30); c.fill(); txt(c, s_, 256, 178, 150, (1.0, 0.25, 0.15)); return bimg('clk' + s_, to_rgba(s))
CLK = empty('clock', (8, 120, 0)); part('cpost', (0.6, 0.6, 12), (0, 0, 6), mat('#3a3d44', 0.5), CLK)
CLKP, CLKT = img_plane('clockface', tex_clock('11:59'), 6, 3, (0, -0.4, 13), (0, 0, 0), CLK, 0.4, 1.5); C1259 = tex_clock('12:00'); C1159 = CLKT.image
# the eye in the street
EYE = empty('eye', (0, 0, -900)); WH = mat('#f4f1ea', 0.25, 0.4); obj('eyeball', sphere_mesh(5, 32), (0, 0, -1.2), (0, 0, 0), EYE, WH)
IRIS = empty('iris', (0, 0, 0), EYE); obj('irisd', cyl_mesh(2.3, 0.3, 40), (0, 0, 3.75), (0, 0, 0), IRIS, mat('#e67e22', 0.3, emit=0.6))
PUP = obj('pupil', cyl_mesh(1.1, 0.35, 32), (0, 0, 3.82), (0, 0, 0), IRIS, mat('#050505', 0.2))
LIDS = [part('lid', (11, 5.5, 1.0), (0, s * 2.75, 0.3), mat('#3a1a10', 0.7), EYE, bev=0.4) for s in (-1, 1)]
def eye_state(loc, open_k, look=(0, 0), dil=1.0):
    EYE.location = loc; IRIS.rotation_euler = (look[1], look[0], 0); PUP.scale = (dil, dil, 1)
    for i, s in enumerate((-1, 1)): LIDS[i].location = (0, s * (2.75 + 5.0 * open_k), 0.3)
GPATCH = [o for o in D.objects if o.name.startswith('patch') and o.parent is not None and not o.parent.name.startswith('hand')]
for o in GPATCH: o.scale = (0, 0, 0)
GI.ftex.image = face_img('stare')

# THE SLEEPER: a mountain of volcanic rock with lava seams, one huge eye, glowing jaw
ROCK = noise_mat('#1e1b1e', '#3a3236', 0.06, 0.9, 'basalt')
SL = empty('sleeper', (0, 0, -2000)); _r = random.Random(11)
SLB = empty('sl_body', (0, 0, 0), SL)
for i in range(46):
    a = _r.uniform(-1.2, 1.2); y = _r.uniform(-60, 60); sz = (_r.uniform(40, 80), _r.uniform(40, 70), _r.uniform(30, 70))
    part('slrock', sz, (math.sin(a) * 120, y, math.cos(a) * 95 - 40), ROCK, SLB, rot=(_r.uniform(-.4, .4), _r.uniform(-.4, .4), _r.uniform(0, 3)), bev=6, seg=1)
    if i % 2 == 0: part('slseam', (sz[0] * 1.02, 2.2, sz[2] * 0.6), (math.sin(a) * 120, y + sz[1] / 2, math.cos(a) * 95 - 40), LAVA, SLB, rot=(0, 0, _r.uniform(0, 3)), bev=0)
SLH = empty('sl_head', (0, -70, 70), SL)
for i in range(22):
    sz = (_r.uniform(30, 55), _r.uniform(30, 50), _r.uniform(25, 50))
    part('slhead', sz, (_r.uniform(-40, 40), _r.uniform(-25, 25), _r.uniform(-20, 45)), ROCK, SLH, rot=(_r.uniform(-.5, .5), _r.uniform(-.5, .5), _r.uniform(0, 3)), bev=5, seg=1)
for sx in (-1, 1): obj('horn', cone_mesh(9, 0, 55, 6), (sx * 42, 0, 62), (0, sx * 0.5, 0), SLH, ROCK)
SLEYE = empty('sl_eye', (0, -46, 18), SLH, rot=(math.pi / 2, 0, 0)); obj('sleyeball', sphere_mesh(5, 32), (0, 0, 0), (0, 0, 0), SLEYE, WH, scale=(5.5, 5.5, 5.5))
obj('sliris', cyl_mesh(2.3, 0.3, 40), (0, 0, 4.98 * 5.5), (0, 0, 0), SLEYE, mat('#e67e22', 0.3, emit=1.5), scale=(5.5, 5.5, 5.5))
SLPUP = obj('slpupil', cyl_mesh(1.1, 0.35, 32), (0, 0, 5.05 * 5.5), (0, 0, 0), SLEYE, mat('#050505', 0.2), scale=(5.5, 5.5, 5.5))
SLJAW = empty('sl_jaw', (0, -30, -22), SLH)
part('jaw', (90, 45, 18), (0, -10, -10), ROCK, SLJAW, bev=4, seg=1); part('maw', (80, 30, 6), (0, -12, 1), LAVA, SLJAW, bev=0)
for i in range(9): obj('tooth', cone_mesh(3.5, 0, 14, 4), (-36 + i * 9, -30, 6), (math.pi, 0, 0), SLJAW, mat('#f4f1ea', 0.4, emit=0.3))
def sleeper(rise, turn=0.0, jaw=0.0, dil=1.0):
    SL.location = (40, 470, -380 + rise * 380); SL.rotation_euler = (0, 0, 0); SL.scale = (2.0,) * 3
    SLH.rotation_euler = (0.25 * rise, 0, math.pi * (1 - turn)); SLJAW.rotation_euler = (0.45 * jaw, 0, 0); SLPUP.scale = (5.5 * dil, 5.5 * dil, 5.5)
SPOTS = [(-21, 62, 16.4), (-21, 40, 16.4), (21, 18, 16.4), (21, -4, 16.4), (-10.5, 14, 3.4), (10.5, 36, 3.4), (-21, -4, 16.4), (21, 62, 16.4), (-10.5, 58, 3.4), (10.5, 14, 3.4)]
def perched(T, n=10, face='worried'):
    for i in range(n):
        c = TP[i]; x, y, z = SPOTS[i]; c.place(x + (0.0 if abs(x) > 15 else 0), y, z, (0.5 if x < 0 else -0.5) + math.pi * 0); c.face(face if i % 3 else 'scared'); idle(c, T, seed=i, up=0.1)
def reset3(): SL.location = (0, 0, -2000); lava(0, 0); CLKT.image = C1159; EYE.location = (0, 0, -900); GI.root.scale = (1, 1, 1)

def s01(t, d, T):   # hook: Noob W on a roof, sunny
    N.place(-21, 18, 16.4, 0.5); N.face('smile' if t < 1.2 else 'worried'); idle(N, T, up=-0.1); perched(T, 4)
    k = eout(t / d); cam_set(cam, lerp((-14.5, 10.5, 15.5), (-17.6, 14.6, 20.4), k), (-21, 18, 21.0), lerp(26, 40, k), shake=0.003, t=T, fstop=2.8)
def s02(t, d, T):   # nobody knows who made the rule
    perched(T, 10); N.place(-21, 18, 16.4, 0.5); N.face('worried'); k = eio(t / d)
    cam_set(cam, lerp((-34, -20, 40), (-26, -10, 34), k), (0, 50, 8), 26, shake=0.002, t=T)
def s03(t, d, T):   # 11:59 everyone climbs
    y = 30 - t * 2; LY.place(-10.5, 36, eout(seg(t, 0.2, 0.9)) * 3.4, 0.6); LY.run(T * 9) if t < 0.9 else idle(LY, T); LY.face('lily_scared')
    for i in range(4): c = TP[i]; c.place(-7 + i * 3.5, 26 + i, 0, math.pi); c.run(T * 10 + i); c.face('scared')
    cam_set(cam, (2, 18, 4.5), (-6, 32, 4), 26, shake=0.008, t=T)
def s04(t, d, T):   # mayor, the clock
    MY.place(-18, 127.7, 1.65, 0); talk(MY, 'mayor', 'mayor', T); MY.pose(aR=2.3 + 0.2 * math.sin(T * 6), aL=0.8, sR=0.3)
    k = eio(t / d); cam_set(cam, lerp((-8, 112, 5), (-9, 114.5, 6.5), k), (-12, 126, 8.5), 26, shake=0.003, t=T)
def s05(t, d, T):   # the new neighbor
    NB.place(-4.5, 27, 0, 0.3); NB.face('smug'); idle(NB, T); perched(T, 6); LY.place(-10.5, 36, 3.4, 0.5); LY.face('worried')
    k = eio(t / d); cam_set(cam, lerp((-0.5, 20, 4.5), (-1.5, 21.5, 4.6), k), (-4.5, 27, 4.5), 32, fstop=2.8)
def s06(t, d, T):   # "it's just a game, bro"
    NB.place(-4.5, 27, 0, 0.3); talk(NB, 'dash', 'smug', T); NB.pose(aR=-0.3, sR=0.6, aL=-0.3, sL=0.6, tilt=0.12, bob=0.05 * math.sin(T * 8))
    cam_set(cam, (-2.6, 23.4, 3.4), (-4.5, 27, 4.6), 30, shake=0.004, t=T, fstop=2.6)
def s07(t, d, T):   # NOON
    CLKT.image = C1259 if t > 0.25 else C1159; k = eout(t / d); cam_set(cam, lerp((10, 102, 11), (9, 108, 12.6), k), (8, 119.6, 13), 34, shake=0.006 * (t > 0.25), t=T)
def s08(t, d, T):   # the street starts glowing
    lava(eio(seg(t, 0.1, 1.2)), T); perched(T, 10, 'scared'); NB.place(-4.5, 27, 0, 0.3); NB.face('smug'); idle(NB, T)
    k = eio(t / d); cam_set(cam, lerp((0, 0, 9), (0, 6, 12), k), (-4, 40, 1), 24, shake=0.004, t=T)
def s09(t, d, T):   # one shoe
    lava(1, T); NB.place(-4.5, 27, 0.3 * eio(seg(t, 0, 0.5)), 0.3); NB.face('smug' if t < 0.9 else 'shocked'); NB.pose(lR=0.5 * eio(seg(t, 0.3, 0.9)), lean=-0.05)
    cam_set(cam, (-2.8, 24.2, 1.2), (-4.5, 27, 1.0), 30, fstop=2.4)
def s10(t, d, T):   # gone
    lava(1, T); k = ein(seg(t, 0.15, 0.45)); NB.place(-4.5, 27, -6 * k, 0.3); NB.face('shocked'); NB.pose(sL=0.8, sR=0.8, aL=1.5, aR=1.5)
    LY.place(-10.5, 36, 3.4, 0.5); LY.face('lily_scared'); cam_set(cam, (0.5, 21, 6), (-4.5, 28, 2.5), 26, shake=0.003 + 0.02 * (0.3 < t < 0.6), t=T)
def s11(t, d, T):   # Lily: where did he go?!
    lava(1, T); LY.place(-10.5, 36, 3.4, -0.2); talk(LY, 'lily', 'lily_scared', T); LY.pose(aL=0.8, aR=0.8, sL=0.7, sR=0.7, up=-0.3)
    cam_set(cam, (-7.6, 31.6, 7.4), (-10.5, 36, 8.0), 34, shake=0.006, t=T, fstop=2.6)
def s12(t, d, T):   # the lava is breathing
    lava(1, T); perched(T, 10, 'scared'); N.place(-21, 18, 16.4, 0.5); N.face('worried'); k = eio(t / d)
    cam_set(cam, lerp((-2, 8, 1.2), (-2, 12, 1.4), k), (0, 60, 0.4), 22, shake=0.002, t=T)
def s13(t, d, T):   # in... and out
    lava(1, T); k = eio(t / d); cam_set(cam, lerp((0, 30, 30), (0, 38, 24), k), (0, 60, 0), 30)
def s14(t, d, T):   # the cracks open
    lava(1, T); eye_state((0, 60, 0), eout(seg(t, 0.3, d)) * 0.35); k = eio(t / d); cam_set(cam, lerp((8, 44, 9), (6, 48, 8), k), (0, 60, 0), 28, shake=0.008, t=T)
def s15(t, d, T):   # eyelids
    lava(1, T); o = eout(seg(t, 0.0, 1.2)); eye_state((0, 60, 0), 0.35 + 0.65 * o, look=(0.15 * math.sin(T * 2), -0.2)); perched(T, 10, 'scared')
    k = eio(t / d); cam_set(cam, lerp((-12, 40, 18), (-10, 44, 16), k), (0, 60, 1), 26, shake=0.006, t=T)
def s16(t, d, T):   # Grandpa shouts
    lava(1, T); eye_state((0, 60, 0), 1); GP.place(21, 40, 16.4, -0.9); talk(GP, 'grandpa', 'grandpa_worried', T); GP.pose(aR=1.6 + 0.2 * math.sin(T * 9), aL=0.4, lean=0.1)
    cam_set(cam, (17.2, 36.6, 21.2), (21, 40, 21.0), 34, shake=0.005, t=T, fstop=2.6)
def s17(t, d, T):   # I looked
    lava(1, T); N.place(-21, 18, 16.4, -2.4); N.face('scared'); idle(N, T, up=-0.55); eye_state((0, 60, 0), 1, look=(0, -0.1), dil=lerp(1, 2.2, eio(seg(t, 0.4, d))))
    k = eio(t / d); cam_set(cam, lerp((-6, 52, 12), (-4, 55, 9), k), (0, 60, 3), 30, shake=0.003, t=T)
def giant_far(T, rise, face='stare', yaw=0.0):
    GI.root.scale = (15, 15, 15); GI.place(30, 620, -430 + rise * 230, math.pi); GI.pose(lean=0.2, up=0.1, aL=0.1, aR=0.1, yaw=yaw); GI.ftex.image = face_img(face)
def s18(t, d, T):   # the town isn't built on the ground
    lava(1, T); eye_state((0, 60, 0), 1); perched(T, 10); k = eio(t / d); sleeper(0.35)
    cam_set(cam, lerp((0, -40, 30), (0, -120, 110), k), (0, 80, 0), 28, shake=0.002, t=T)
def s19(t, d, T):   # it's built on his back
    lava(1, T); eye_state((0, 60, 0), 1); sleeper(0.35 + 0.65 * eout(seg(t, 0, d)), eio(seg(t, 0.4, d)))
    cam_set(cam, (0, -60, 40), (40, 330, 150), 26, shake=0.003, t=T)
def s20(t, d, T):   # wakes up hungry
    lava(1, T); eye_state((0, 60, 0), 1); sleeper(1, 1, eio(seg(t, 0.3, 1.0)), lerp(1, 0.5, eio(seg(t, 0, 1)))); k = eio(t / d)
    cam_set(cam, lerp((-21, 14, 21), (-21, 12, 22), k), (40, 330, 150), 24, shake=0.004, t=T); N.place(-21, 18, 16.4, math.pi); N.face('scared'); idle(N, T, up=0.4)
def s21(t, d, T):   # he woke up twice
    lava(1, T); o = eout(seg(t, 0.6, d)); eye_state((0, 60, 0), 1); N.place(-21, 18, 16.4, 0.3); N.face('shocked'); idle(N, T, up=-0.3)
    if t < 0.6: cam_set(cam, (-17.4, 14.6, 21.0), (-21, 18, 21.0), 44, fstop=2.6)
    else:
        EYE2 = EYE  # second eye opens right under his house
        eye_state((-12, 18, 0), 0.25 + 0.75 * o, look=(-0.3, 0.2)); cam_set(cam, (-4, 6, 10), (-12, 18, 1), 30, shake=0.01, t=T)

SHOTS = [(0.0, s01)] + [(L(i) - 0.1, f) for i, f in ((2, s02), (3, s03), (4, s04), (5, s05), (6, s06), (7, s07), (8, s08), (9, s09), (10, s10), (11, s11), (12, s12), (13, s13),
          (14, s14), (15, s15), (16, s16), (17, s17), (18, s18), (19, s19), (20, s20), (21, s21))]
FB = [round(s * FPS) for s, _ in SHOTS] + [round(END * FPS)]
LAST = [-1]
def apply(f):
    i = max(j for j in range(len(SHOTS)) if FB[j] <= f); T = f / FPS; s0 = FB[i] / FPS; d = (FB[i + 1] - FB[i]) / FPS
    if LAST[0] != i: park_all(); park_extra(); reset3(); LAST[0] = i
    SHOTS[i][1](T - s0, d, T)
if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'stills'
    if mode == 'stills':
        sel = [int(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else range(len(SHOTS))
        for i in sel:
            f = (FB[i] + FB[i + 1]) // 2; LAST[0] = -1; render_frames(apply, [f], f'/home/claude/p9/out/st/s{i:02d}')
    else:
        a, b = int(sys.argv[2]), int(sys.argv[3]); SC.frame_start = FB[a]; SC.frame_end = FB[b] - 1; studio.APPLY[0] = apply
        SC.render.use_overwrite = False; SC.render.use_placeholder = True; SC.render.filepath = '/home/claude/p9/out/fr/g_'; bpy.ops.render.render(animation=True)
    print('DONE', flush=True)
