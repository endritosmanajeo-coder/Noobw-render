# WHEN MOM SAYS YOUR FULL NAME (Noob W 2.0). Reuses the room, family, monster and helpers of p29. Shots s0..s10, 16 s, loops:
# the first picture is the monster's face hanging upside down over Noob, the last one is Mom's face in the same place.
#   python3 shots.py stills [i,j] | render a b | list | none        env as in p29
import sys
_src = open('/home/claude/p29/shots.py').read(); _m = "# ---------------------------------------------------------------- acting"
exec(compile(_src[:_src.index(_m)].replace("P = '/home/claude/p29';", "P = '/home/claude/p30';").replace('TM = Monster(1.55)', "Monster.FILE = os.environ.get('MONSTER', 'the_many_armed'); TM = Monster(1.55)"), 'p29_setup', 'exec'))
H2 = []
for o_ in HANDS:                                                                       # he has four arms: a second pair of hands
    q_ = D.objects.new(o_.name + 'b', o_.data); bpy.context.scene.collection.objects.link(q_); q_.rotation_mode = 'XYZ'; H2.append(q_)
CF = [big_foot('closet_foot_L', None), big_foot('closet_foot_R', None)]                 # his feet that stick out of the closet
RG.only(list(N.root.children_recursive) + list(MO.root.children_recursive) + TM.all + HANDS + H2 + [q for f in FT + CF for q in f.children_recursive])
_g = D.materials.new('gapglow'); _g.use_nodes = True; _g.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = (1.0, 0.72, 0.36, 1); _g.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 6.0
GAP = obj('door_gap', cyl_mesh(0.05, 3.2, 12), (0, -900, 0), (math.pi / 2, 0, 0), None, _g)
_fm = mat('#6f6485', 0.55)
for f_ in CF:
    for o_ in f_.children_recursive:
        if o_.type == 'MESH' and o_.material_slots[0].material is not DARK: o_.material_slots[0].material = _fm
_cl = mat('#f2e6c4', 0.35)
for f_ in CF:                                                                           # clear monster feet: no mud caps, three long toes with claws
    for o_ in list(f_.children_recursive):
        if 'mud' in o_.name: o_.hide_render = True
    for x_, y_, s_ in ((-0.27, -0.84, 0.95), (0.0, -0.98, 1.15), (0.27, -0.84, 0.95)):
        loft('claw', [(0.0, 0.085 * s_, 0.075 * s_, 0), (0.10, 0.075 * s_, 0.065 * s_, 0), (0.22, 0.045 * s_, 0.04 * s_, 0.02), (0.32, 0.006, 0.006, 0.05)], _cl, f_, loc=(x_, y_ - 0.20 * s_, 0.17), n=16, e=2.0, ink=0.014, rot=(math.radians(108), 0, 0))
GOBO = []
for i_ in range(16):                                                                # invisible slats high up in the light: soft stripes on their faces
    g_ = rbox(f'gobo{i_}', 3.0, 0.03, -0.055, 0.055, 0.02, mat('#101010', 0.9), None, loc=(-5.6, 1.0, 5.2 + i_ * 0.21), e=6, ink=0.0); g_.visible_camera = False; g_.hide_render = True; GOBO.append(g_)
CLS = {k: list(H[k].children_recursive) + [H[k]] for k in ('closetL', 'closetR')}; CL0 = {k: H[k].rotation_euler.z for k in CLS}
SPOT = D.objects.new('slat_light', D.lights.new('slat_light', 'SPOT')); bpy.context.scene.collection.objects.link(SPOT); SPOT.data.energy = 0; SPOT.data.spot_size = 1.2; SPOT.data.spot_blend = 0.3; SPOT.data.shadow_soft_size = 0.05; SPOT.data.color = (1.0, 0.80, 0.52)
LMP = [(o_, o_.data.energy) for o_ in D.objects if o_.type == 'LIGHT' and o_.name.startswith('bd_') and o_ is not H['hall']]
if MODE == 'none': print('LIGHTS', [(o_.name, o_.data.type, round(e_)) for o_, e_ in LMP], [(o_.name, round(o_.data.energy)) for o_ in D.objects if o_.type == 'LIGHT'])
def mood(k=1.0, moon=1.0):
    for o_, e_ in LMP: o_.data.energy = e_ * (moon if 'moon' in o_.name else k)
def closet(l=0.0, r=0.0, ghost=False):
    """door angles in degrees (0 = shut); ghost: the camera looks through the doors, but they still cast their striped shadow"""
    H['closetL'].rotation_euler.z = math.radians(-l); H['closetR'].rotation_euler.z = math.radians(r)
    for k in CLS:
        for o in CLS[k]:
            if o.type == 'MESH': o.visible_camera = not ghost
_park = park
def park():
    _park(); mood()
    for g_ in GOBO: g_.hide_render = True
    SPOT.data.energy = 0; GAP.location = (0, -900, 0); MO.root.rotation_mode = 'XYZ'
    for k in CLS:
        H[k].rotation_euler.z = CL0[k]
        for o in CLS[k]:
            if o.type == 'MESH': o.visible_camera = True
    for o_ in H2: o_.location = (0, -900, 0)
    for f in CF: f.location = (0, -900, 0); f.rotation_euler = (0, 0, 0); f.scale = (1.25,) * 3
def eyes_mid(): return TM.o['eyeball.L'].matrix_world.translation.lerp(TM.o['eyeball.R'].matrix_world.translation, 0.5)
def tm_face(target, v, T, flip=False, tilt=0.0):
    """put the point between his eyes on a target; flip: he hangs from above, face upside down"""
    b = dict(TM.B0, hs=1.35); b.update(v); b.update(x=0.0, y=0.0, z=0.0); TM.pose(b, T); TM.show(('head', 'jaw', 'eyeball', 'eyelid', 'neck'))
    for f in FT: f.location = (0, 0, -900)
    j = TM.root.location.copy(); TM.root.rotation_euler = (0, (math.pi if flip else 0) + tilt, b['ry']); bpy.context.view_layer.update(); TM.root.location = Vector(target) - (eyes_mid() - TM.root.matrix_world.translation) + (j - Vector((0, 0, 0))) * 0.0
def mom_face(target, v, T, tilt=0.0):
    """Mom's head upside down at a target"""
    hide_arms(MO); MO.pose(dict(v, x=0.0, y=0.0, z=0.0), T); MO.fc.draw(v, T); MO.root.rotation_euler = (0, math.pi + tilt, 0); bpy.context.view_layer.update(); MO.root.location = Vector(target) - (MO.head.matrix_world.translation - MO.root.matrix_world.translation)
def grip(xs, y=4.66, dz=0.0, T=0.0, sc=1.0):
    for o, x, r in zip(HANDS, xs, (0.16, -0.16)): o.scale = (sc,) * 3; o.location = (x, y, max(BL.edge_z(x - 0.2), BL.edge_z(x + 0.2)) + 0.36 + dz + 0.01 * math.sin(T * 50 + x)); o.rotation_euler = (math.radians(-66), 0, r)
    if len(xs) > 2:
        for o, x, r in zip(H2, xs[2:], (0.5, -0.5)): o.scale = (sc * 0.9,) * 3; o.location = (x, 3.2, BL.edge_z(x) * 0.0 + 3.25 + 0.02 * math.sin(T * 7 + x)); o.rotation_euler = (math.radians(-60), 0, r)

# ---------------------------------------------------------------- acting
A0 = Act([(0.10, 'snap', dict(up=0.42, gy=-0.75)), (0.62, 'pop', dict(w=1.0, es=1.14, pu=0.75, by=1.0, sq=0.05)), (0.95, 'snap', dict(gx=-0.9, gy=-0.1, up=0.10)), (1.35, 'snap', dict(yaw=-0.30))], dict(BED, w=1.0, es=1.05, pu=0.95, mc=-0.5, wv=0.8, mw=0.7, by=0.7, bt=0.9, tr=0.9, sweat=1.0, gy=-0.6, up=0.30))
M0 = TMAct([(0.04, 'ease', dict(dz=-0.42), 0.26), (0.12, 'ease', dict(jaw=36.0), 0.30), (0.62, 'snap', dict(lid=-0.45, lidlow=-0.35, eye=1.35, dz=-0.30, tr=0.6)), (1.00, 'snap', dict(gx=-1.0)), (1.45, 'soft', dict(jaw=22.0), 0.2)], dict(dz=0.42, jaw=10.0, lid=0.22, lidlow=0.0, eye=1.0, gx=0.0, gy=0.5, ht=0.0, tr=0.0))
A1 = Act([(E('eyes_meet'), 'snap', dict(gx=0.0, gy=-0.85, yaw=0.0, up=0.28))], dict(SCARE, gx=-0.9, up=0.08, yaw=-0.25))
M1 = TMAct([(E('eyes_meet'), 'snap', dict(gx=0.0, gy=1.0)), (E('jaw_clack'), 'snap', dict(jaw=-3.0))], dict(dz=-0.30, jaw=20.0, lid=-0.45, lidlow=-0.35, eye=1.35, gx=-1.0, gy=0.2, tr=0.5))
A2 = Act([(3.25, 'snap', dict(up=0.32))], dict(SCARE, gx=0.0, gy=-0.85, up=0.28))
M2 = TMAct([(3.12, 'snap', dict(dz=-0.46, rt=0.16)), (4.30, 'snap', dict(rt=-0.05, lid=-0.55))], dict(dz=-0.30, jaw=2.0, lid=-0.25, lidlow=-0.2, eye=1.25, gx=0.0, gy=1.0, rt=0.0, tr=0.3))
A3 = Act([(4.90, 'snap', dict(gx=0.8, gy=0.1)), (5.30, 'snap', dict(gx=-0.7)), (5.65, 'pop', dict(gx=0.0, gy=0.0, mc=0.9, wv=0.0, mw=1.1, by=0.9, tilt=0.12, sq=0.05))], dict(SCARE, gx=0.0, gy=-0.7, up=0.12, es=1.08, pu=0.9, sweat=1.0, tr=0.4))
A6 = Act([(8.05, 'snap', dict(gx=-0.8)), (8.70, 'snap', dict(gx=0.0, sq=0.05)), (9.05, 'snap', dict(sq=0.0, gx=0.6))], dict(SCARE, tr=1.0, pu=0.9, gx=0.7, gy=0.0))
M6 = TMAct([(8.12, 'snap', dict(gx=-0.9)), (8.72, 'snap', dict(gx=0.0, jaw=-3)), (9.07, 'snap', dict(gx=0.8))], dict(jaw=4.0, lid=-0.5, lidlow=-0.4, eye=1.35, gx=-0.6, gy=-0.3, tr=0.9))
MS = Act([(9.36, 'ease', dict(x=-6.65, lL=0.45, lR=-0.35), 0.14), (9.50, 'ease', dict(lL=0.0, lR=0.0), 0.07), (9.68, 'ease', dict(y=4.35, lR=0.40, lL=-0.30), 0.17), (9.85, 'ease', dict(lL=0.0, lR=0.0), 0.08)], dict(x=-8.9, y=3.2, ry=yaw_to(0.35, 1.0), aL=-0.25, aR=-0.25, sL=0.8, sR=0.8, eL=1.8, eR=1.8), lag=0.0)
M8 = Act([(E('look_down'), 'soft', dict(gy=0.95, up=-0.22), 0.10), (LN['04'] - 0.02, 'snap', dict(gy=0.05, up=-0.04, lu=0.34)), (11.35, 'snap', dict(tilt=0.09, by=-0.5)), (12.02, 'snap', dict(mc=-0.9, lu=0.42))], dict(x=-5.1, y=2.9, ry=yaw_to(0.25, 1.0), w=0.85, es=1.0, pu=0.78, lu=0.22, lt=-0.8, by=-0.1, bt=-1.0, mc=-0.6, mw=0.85, aL=-0.25, aR=-0.25, sL=0.8, sR=0.8, eL=1.8, eR=1.8))
A10 = Act([(13.52, 'snap', dict(gx=0.8)), (14.10, 'soft', dict(tr=0.2, sweat=0.5), 0.2), (E('phew'), 'pop', dict(w=0.70, es=1.0, mc=0.9, wv=0.0, by=0.3, bt=0.3, sq=0.06, gx=0.5, tr=0.0)), (E('mom_drop') + 0.12, 'snap', dict(gx=0.0, gy=0.0, mc=0.2)), (E('head_snap') + 0.02, 'snap', dict(gy=-0.9, up=0.30, w=1.0, es=1.12, mc=-0.6, wv=0.8, tr=0.8)), (E('scream') - 0.02, 'snap', dict(o=1.4, mw=1.3, wv=0.0, mc=0.0, hs=0.2, tear=0.8, es=1.18, pu=0.7, gy=-0.6))], dict(SCARE, tr=1.0, pu=0.9, gx=-0.5))
MT10 = TMAct([(13.54, 'snap', dict(gx=0.8)), (E('phew') + 0.04, 'pop', dict(lid=0.35, lidlow=0.0, eye=1.0, jaw=6.0, gx=-0.8, tr=0.0)), (E('mom_drop') + 0.16, 'snap', dict(gx=-0.7, gy=0.6)), (E('head_snap') + 0.04, 'snap', dict(lid=-0.6, lidlow=-0.45, eye=1.4)), (E('scream') - 0.02, 'snap', dict(jaw=34.0, tr=1.0))], dict(jaw=-3.0, lid=-0.5, lidlow=-0.4, eye=1.35, gx=-0.6, gy=-0.3, tr=0.9))
MU = Act([(E('mom_drop'), 'ease', dict(dz=0.0), 0.34), (E('head_snap'), 'snap', dict(rt=0.17, gy=-0.55)), (E('head_snap') + 0.08, 'snap', dict(lu=0.42))], dict(dz=3.2, rt=0.0, w=0.88, es=1.06, pu=0.85, lu=0.16, lt=-0.8, by=-0.2, bt=-1.05, mc=-0.7, mw=0.85, gx=0.0, gy=0.0))

# ---------------------------------------------------------------- shots
CX = (0.95, 5.0)                                                                        # Noob's place in the bed
def hang(M, T, base=6.84, **kw):
    v = M.at(T); d = v.pop('dz', 0.0); rt = v.pop('rt', 0.0); v.update(kw); v['hs'] = 1.72; tm_face((CX[0] + 0.02 * math.sin(T * 1.7), 4.75, base + d), v, T, flip=True, tilt=rt)
def night(): mood(0.50, 1.3)
def s0(T, t, d):
    night(); BL.set([(XN, 1.50, 0.95)], T=T, shake=0.8); in_bed(N, A0, T, XN, 0.55); hang(M0, T); grip((-0.62, 2.52, -0.75, 2.65), T=T, sc=1.25)
    k = eio(t / d); b = bump(T - 0.62, 0.25) if T >= 0.62 else 0.0; p = (0.95, lerp(-3.3, -2.7, k) - 0.5 * b, 5.0); shoot(p, (0.95, 5.0, 5.75), lerp(39, 42, k) - 2.0 * b, 0.030 * b, T=T); RG.set((0.95, 4.8, 5.3), p, key=150, rim=620, fill=60, side=1, rc=(0.55, 0.72, 1.0))
def s1(T, t, d):
    night(); BL.set([(XN, 1.50, 0.95)], T=T, shake=1.0); in_bed(N, A1, T, XN, 0.55); hang(M1, T); grip((-0.62, 2.52, -0.75, 2.65), T=T, sc=1.25); k = eio(t / d); p = (0.95, lerp(-2.3, -1.7, k), 5.0); shoot(p, (0.95, 5.0, 5.45), lerp(42, 47, k), T=T); RG.set((0.95, 4.8, 5.3), p, key=150, rim=620, fill=60, side=1, rc=(0.55, 0.72, 1.0))
def s2(T, t, d):
    night(); BL.set([(XN, 1.50, 0.95)], T=T, shake=1.0); in_bed(N, A2, T, XN, 0.55); hang(M2, T, jaw=M2.at(T)['jaw'] + 20 * say('02', T)); grip((-0.62, 2.52, -0.75, 2.65), T=T, sc=1.25); k = eio(t / d); p = (lerp(-0.7, -1.1, k), lerp(-1.4, -0.9, k), 5.1); shoot(p, (0.95, 4.95, 5.55), lerp(41, 45, k), T=T, roll=-0.03); RG.set((0.95, 4.8, 5.5), p, key=150, rim=620, fill=60, side=1, rc=(0.55, 0.72, 1.0))
def s3(T, t, d):
    night(); BL.set([(XN, 1.52, 0.95)], T=T, shake=0.4); v = A3.at(T); in_bed(N, A3, T, XN, 0.62, extra=talk('03', T, 0.30, 0.65)); k = eio(t / d); p = (0.85, lerp(0.0, 0.7, k), 4.35); shoot(p, (XN, 5.05, 4.55), lerp(40, 44, k), T=T); RG.set((0.95, 4.9, 4.2), p, key=170, rim=520, fill=80, side=1, rc=(0.55, 0.72, 1.0)); FACING.append(('noob', N, p))
def s4(T, t, d):
    night(); b = sum(bump(T - q, 0.10) for q in EV['flaps'] if T >= q); door(0.0); H['door'].rotation_euler.z = math.radians(1.3 * b * math.sin(T * 70)); GAP.location = (-7.86, -2.55, 0.05); k = eio(t / d); p = (lerp(-1.6, -2.7, k), lerp(-3.6, -3.2, k), lerp(1.4, 1.7, k)); shoot(p, (-7.9, -2.55, lerp(3.7, 3.3, k)), lerp(25, 30, k), 0.035 * b, roll=0.03, T=T)
def s5(T, t, d):
    mood(1.6, 1.8); li = eout(seg(T, 6.96, 7.22)) * (1 - 0.65 * eio(seg(T, 7.30, 7.8))); BL.set([], T=T, lift=li); q = clamp(TN._spring(T - 7.38, 3.0, 0.42), 0, 1.3) if T > 7.38 else 0.0; closet(lerp(70, 7, clamp(q)) + 5 * bump(T - 7.50, 0.10) * (T > 7.5), lerp(55, 7, clamp(q)) + 5 * bump(T - 7.50, 0.10) * (T > 7.5))
    if T > 7.44: feet(T)
    k = eio(seg(T, 7.12, 7.42)); b = bump(T - 7.50, 0.14) if T >= 7.50 else 0.0; p = (lerp(-0.6, -2.2, k), lerp(-3.4, -2.6, k), 4.6); shoot(p, (lerp(1.6, -5.1, k), lerp(5.0, 7.3, k), lerp(4.2, 4.2, k)), lerp(24, 27, k) + 2 * eout(seg(T, 7.5, 7.8)), 0.035 * b, T=T)
def feet(T, pull=(0.0, 0.0), curl=0.0):
    for f, x, q, s_ in zip(CF, (-5.95, -4.25), pull, (-1, 1)): f.scale = (1.55,) * 3; f.location = (x + 0.02 * s_ * curl, 7.02 + 2.5 * q, 0.02); f.rotation_euler = (0.10 * curl * math.sin(T * 9 + x), 0, 0.16 * s_)
def inside(T, A, M, tz=0.0):
    """the two of them between the clothes, light falls in stripes through the slats"""
    mood(0.30, 0.4); closet(100.0, 100.0, ghost=True)
    for g_ in GOBO: g_.hide_render = False
    v = A.at(T); v.update(x=-5.80, y=7.62, z=zr(N, 3.60) + v['z']); N.T = T; hide_arms(N); N.pose(v, T); N.fc.draw(v, T)
    m = M.at(T); m['hs'] = 1.22; tm_face((-4.02, 7.55, 5.10 + tz), m, T, tilt=-0.16); SPOT.location = (-6.6, -1.5, 8.6); SPOT.rotation_euler = (Vector((-5.0, 8.0, 4.0)) - Vector(SPOT.location)).to_track_quat('-Z', 'Y').to_euler(); SPOT.data.energy = 7000
def s6(T, t, d):
    inside(T, A6, M6); b = sum(bump(T - q, 0.10) for q in EV['slippers'] if T >= q); k = eio(t / d); p = (-5.0, lerp(1.2, 1.9, k), 4.3); shoot(p, (-4.92, 8.0, 4.45), lerp(35, 37.5, k), 0.012 * b, T=T); RG.set((-5.0, 7.9, 4.3), p, key=95, rim=420, fill=70, side=1, rc=(0.45, 0.62, 1.0)); FACING.append(('noob', N, p))
def s7(T, t, d):
    door(168); closet(9.0, 9.0); feet(T, curl=0.6); v = MS.at(T); hide_arms(MO); MO.pose(v, T); MO.fc.draw(dict(w=0.8), T); k = eio(t / d); p = (lerp(-3.9, -4.2, k), lerp(-0.4, 0.3, k), 1.0); shoot(p, (lerp(-5.5, -5.35, k), 7.0, lerp(1.7, 1.45, k)), lerp(27, 31, k), 0.003, T=T); RG.set((-5.6, 4.0, 0.8), p, key=230, rim=420, fill=120, kc=(1.0, 0.92, 0.82), side=1)
def s8(T, t, d):
    door(168); v = M8.at(T); v.update(talk('04', T, 0.5, 0.85)); MO.pose(v, T); MO.fc.draw(v, T); k = eio(t / d); p = (lerp(-4.6, -4.7, k), lerp(6.35, 6.0, k), lerp(4.0, 4.3, k)); shoot(p, (-5.1, 2.9, 4.66), lerp(38, 47, k), 0.003, T=T); RG.set((-5.1, 2.9, 4.7), p, key=190, rim=800, fill=60, side=1, up=-0.4, rc=(1.0, 0.74, 0.45), kc=(1.0, 0.78, 0.66)); FACING.append(('mom', MO, p))
def s9(T, t, d):
    door(168); closet(lerp(9, 3, seg(T, 13.0, 13.2)), lerp(9, 3, seg(T, 13.0, 13.2))); a, b = [eio(seg(T, q, q + 0.24)) for q in EV['feet_pull']]; feet(T, (a, b), curl=1.6 if T < 12.5 else 0.5); k = eio(t / d); p = (lerp(-4.7, -4.9, k), lerp(-0.6, 0.0, k), 1.7); shoot(p, (-5.1, 7.0, 1.55), lerp(32, 35, k), T=T); RG.set((-5.1, 6.4, 0.5), p, key=230, rim=420, fill=140, side=-1)
def s10(T, t, d):
    inside(T, A10, MT10); v = MU.at(T); dz = v.pop('dz'); rt = v.pop('rt'); mom_face((-5.80, 7.35, 5.75 + dz), v, T, tilt=rt); b = bump(T - E('scream'), 0.3) if T >= E('scream') else 0.0; k = eio(seg(T, 14.75, 15.3)); k0 = eio(seg(T, 13.35, 14.7)); p = (lerp(-5.0, -5.35, k), lerp(1.6, 2.0, k0) - 0.5 * b, lerp(4.3, 4.45, k)); shoot(p, (lerp(-4.92, -5.40, k), 8.0, lerp(4.45, 4.80, k)), lerp(35, 37, k0), 0.03 * b, T=T); RG.set((-5.2, 7.8, 4.6), p, key=lerp(95, 130, k), rim=420, fill=70, side=1, rc=(0.45, 0.62, 1.0)); FACING.append(('noob', N, p))
_t = _src[_src.index("SHOTS = [(CUT[f.__name__], f) for f in ("):].replace("(s0, s1, s2, s3, s4, s5, s6, s7a, s7b, s7c, s8, s9, s10)", "(s0, s1, s2, s3, s4, s5, s6, s7, s8, s9, s10)")
exec(compile(_t, 'p29_runner', 'exec'))
