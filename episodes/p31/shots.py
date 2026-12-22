# WHEN SUPERHEROES HEAR MOM COMING (Pajama Squad, Noob W 2.0). 21 s, living room, loops: first frame = the villain roars at Captain W, last = Mom roars at him.
#   python3 shots.py stills [i,j] | render a b | list | none
import sys, time; sys.path.insert(0, '/home/claude/bl')
from family import *
P = '/home/claude/p31'; MODE = sys.argv[1] if len(sys.argv) > 1 else 'stills'; TL = json.load(open(P + '/build/timeline.json')); EV, CUT, LN = TL['events'], TL['cuts'], TL['lines']; END = TL['end']; INDOOR = True
def E(n, k=0): v = EV[n]; return v[k] if isinstance(v, list) else v
_s = open('/home/claude/p29/shots.py').read(); W_, H_ = 720, 1280; t0 = time.time()
SC = reset_scene((W_, H_), int(os.environ.get('SPP', 4))); exec(_s[_s.index("SC.render.resolution_percentage"):_s.index("import bedroom; H = ")])
import living; H = living.build(); N = Kid('noob', TN.NOOB, 0.8); DA = make_dad(); MO = make_mom(); Monster.FILE = 'the_stitched_giant'; TM = Monster(1.0); PL = make_plunger()
# ---- costumes
CN = Cape('cape_n', N.body, cloth('#e23b3b', 'cape_n', folds=0.5), L=3.1); collar(N, cloth('#e23b3b', 'cape_n2', folds=0.3)); PAN = pan_hat(N); shorts_over(N, '#f04e45', '#ffffff')
CD = Cape('cape_d', DA.body, cloth('#ffd23c', 'cape_d', folds=0.5), L=3.2); collar(DA, cloth('#ffd23c', 'cape_d2', folds=0.3)); shorts_over(DA, '#ffd23c', '#e2553f', 0.74)
TM.pose(dict(TM.B0), 0.0); bpy.context.view_layer.update(); HB = [TM.o['head'].matrix_world @ Vector(c) for c in TM.o['head'].bound_box]; HX = [(min(c[i] for c in HB), max(c[i] for c in HB)) for i in range(3)]; hc = Vector(((HX[0][0] + HX[0][1]) / 2, (HX[1][0] + HX[1][1]) / 2, HX[2][1])); hw = (HX[0][1] - HX[0][0]) / 2
print('HEAD', [tuple(round(q, 2) for q in a) for a in HX])
CO = empty('colander', hc + Vector((0, 0.05, -0.30))); me_ = mat('#8f9bb0', 0.3, 0.6); hole = mat('#3a4150', 0.7); R0 = hw * 0.86
loft('col', [(-0.03, R0 * 1.0, R0 * 1.0, 0), (0.0, R0 * 1.13, R0 * 1.13, 0), (0.06, R0 * 1.13, R0 * 1.13, 0), (0.09, R0, R0, 0)] + [(0.09 + R0 * 0.86 * math.sin(a), R0 * math.cos(a), R0 * math.cos(a), 0) for a in (0.2, 0.45, 0.7, 0.95, 1.2, 1.4, 1.56)], me_, CO, n=56, e=2.0, ink=0.024)
for k, (el, n_) in enumerate(((0.28, 20), (0.58, 16), (0.88, 11), (1.18, 6))):
    for i in range(n_): a = 2 * math.pi * (i + 0.5 * (k % 2)) / n_; o_ = obj('hole', cyl_mesh(0.052, 0.05, 10), (R0 * math.cos(el) * math.sin(a) * 1.002, -R0 * math.cos(el) * math.cos(a) * 1.002, 0.09 + R0 * 0.86 * math.sin(el)), (0, 0, 0), CO, hole); o_.rotation_mode = 'QUATERNION'; o_.rotation_quaternion = Vector((math.cos(el) * math.sin(a), -math.cos(el) * math.cos(a), math.sin(el))).to_track_quat('Z', 'Y')
for sx in (-1, 1): h_ = loft('col_ear', [(0.0, 0.05, 0.22, 0), (0.04, 0.09, 0.27, 0), (0.09, 0.09, 0.27, 0), (0.13, 0.05, 0.22, 0)], me_, CO, loc=(sx * R0 * 1.22, 0, -0.02), e=2.2, ink=0.018)
SH = empty('shade', hc + Vector((0, 0, -0.95))); loft('shade_o', [(0.0, hw * 1.42, hw * 1.42, 0), (0.02, hw * 1.45, hw * 1.45, 0), (1.55, hw * 0.92, hw * 0.92, 0), (1.57, hw * 0.88, hw * 0.88, 0)], H['mats']['shade'], SH, n=56, e=2.0, ink=0.024)
CT = Cape('cape_t', None, H['mats']['cloth_p'], w=1.5, L=5.0, top=0.0, back=0.0, flare=1.25); CT.o.location = (0, hc.y + 0.95, HX[2][0] + 0.10)
for o_, b_ in ((CO, 'head'), (SH, 'head'), (CT.o, 'chest')): stick(o_, TM.o[b_])
# Dad's table top, Noob's flowers, pieces of the vase, feathers
TT = empty('tabletop', (0, 0.52, 1.0), DA.body, (-math.pi / 2, 0, 0)); tc = cloth('#fff4ea', 'tcloth', folds=0.5); loft('tablecloth', [(-0.36, 1.32, 1.22, 0), (-0.34, 1.35, 1.25, 0), (0.0, 1.20, 1.10, 0), (0.05, 1.16, 1.06, 0)], tc, TT, e=6, n=60, ink=0.02)
cw = mat('#ffffff', 0.2, 0.5); CUP = empty('cup', (0.1, 0.1, 0.06), TT); loft('saucer', [(0, 0.20, 0.20, 0), (0.05, 0.38, 0.38, 0), (0.07, 0.36, 0.36, 0)], cw, CUP, e=2, ink=0.014); loft('cup_', [(0.06, 0.13, 0.13, 0), (0.12, 0.21, 0.21, 0), (0.36, 0.27, 0.27, 0), (0.37, 0.24, 0.24, 0), (0.30, 0.22, 0.22, 0)], cw, CUP, e=2, ink=0.014); obj('tea', cyl_mesh(0.225, 0.02, 24), (0, 0, 0.31), (0, 0, 0), CUP, mat('#8a4a1e', 0.2))
FL = H['flowers']; SHD = Shards(living.VASE, H['mats']['vase']); fw = mat('#fffdf6', 0.9); FE = []; rr = random.Random(8)
for i in range(26): o_ = obj('feather', sphere_mesh(0.16, 10), (0, -900, 0), (0, 0, 0), None, fw, scale=(0.45, 1.25, 0.10)); o_.rotation_mode = 'XYZ'; FE.append((o_, [rr.uniform(-1, 1) for _ in range(6)]))
CUSH = H['cushions']; CU0 = [o.matrix_world.copy() for o in CUSH]
RG = TN.Rig(); RG.only(list(N.root.children_recursive) + list(DA.root.children_recursive) + list(MO.root.children_recursive) + TM.all + list(CO.children) + list(SH.children) + [CT.o, PL] + list(PL.children))
cam = make_cam()
for o_ in H['front']: o_.visible_camera = False                                      # the camera may stand behind the front wall
_rs = RG.set
def _rset(tg, p, key=300, rim=900, fill=150, **k): _rs(tg, tuple(Vector(tg) + (Vector(p) - Vector(tg)).normalized() * min(6.5, (Vector(p) - Vector(tg)).length)), key=key * 0.55, rim=rim * 0.8, fill=fill * 0.6, **k)
RG.set = _rset; SC.view_settings.exposure = -0.12
for m_ in D.materials:
    try: m_.cycles.emission_sampling = 'NONE'
    except Exception: pass
HALL_E = H['hall'].data.energy; LMP = [(H[k], H[k].data.energy) for k in ('lamp', 'moon', 'fill', 'floorlamp')]; print('built', round(time.time() - t0, 1), 'objects', len(D.objects), flush=True)
exec(_s[_s.index("ENV = {}\n"):_s.index("def yaw_to")]); FACING = []
def shoot(p, look, lens, sh=0.0, roll=0.0, T=0.0, f=None, on=None): cam_set(cam, Vector(p), Vector(look), lens, roll=roll, shake=sh, t=T, fstop=f, focus=on)
def mood(k=1.0, lamp=1.0):
    for o_, e_ in LMP: o_.data.energy = e_ * (lamp if o_ is H['floorlamp'] else k)
def vase(tilt=0.0, ang=0.0, on=True):
    e = H['vase']; e.rotation_mode = 'QUATERNION'; e.location = Vector(H['stand_top']) if on else (0, -900, 0); ax = Vector((math.cos(ang), math.sin(ang), 0)); e.rotation_quaternion = Quaternion(ax, tilt)
    if on and tilt: d = Vector((math.sin(ang), -math.cos(ang), 0)); e.location = Vector(H['stand_top']) + d * 0.27 * (1 - math.cos(tilt)) + Vector((0, 0, 0.27 * abs(math.sin(tilt))))      # rocks on its rim
def park():
    for o_ in H['front']: o_.visible_camera = False
    for ch in (N, DA, MO): ch.root.matrix_parent_inverse = Matrix(); ch.root.location = (0, -900, 0); ch.free()
    TM.root.matrix_parent_inverse = Matrix(); TM.park(); PL.parent = None; PL.location = (0, -900, 0); RG.off(); mood(); H['door'].rotation_euler = (0, 0, 0); H['hall'].data.energy = 0; SHD.set(None, (0, 0, 0)); vase()
    for o_, _ in FE: o_.location = (0, -900, 0)
    for o_, M_ in zip(CUSH, CU0): o_.matrix_world = M_
    for o_ in SH.children: o_.hide_render = True
    for o_ in CO.children: o_.hide_render = False
    for o_ in list(TT.children_recursive): o_.hide_render = True
    for o_ in PAN.children: o_.hide_render = False
    FL.parent = H['vase']; FL.matrix_parent_inverse = Matrix(); FL.location = (0, 0, 0); FL.scale = (1, 1, 1); H['vase_mesh'].hide_render = False
def door(deg): H['door'].rotation_euler = (0, 0, math.radians(deg)); H['hall'].data.energy = HALL_E * clamp(deg / 25)
def kid(ch, A, T, cape=None, wind=0.3, sm=True, extra=None, h=2.0, side=0.0):
    v = A.at(T); v.update(extra or {}); ch.T = T; ch.pose(v, T); ch.fc.draw(v, T)
    if cape: cape.set(wind, T, ph=len(ch.name), side=side)
    if sm: a = A.at(T - 1 / 24); smear(ch.root, (v['x'], v['y'], v['z']), (a['x'], a['y'], a['z']), h)
    return v
def mon(A, T, wind=0.25, sm=True, extra=None):
    v = A.at(T); v.update(extra or {}); TM.pose(v, T); CT.set(wind, T, 1.0)
    if v.get('upL') or v.get('upR'):
        for sd in 'LR': TM.o['upperarm.' + sd].rotation_quaternion = TM.r['upperarm.' + sd] @ Quaternion((1, 0, 0), math.radians(-v.get('up' + sd, 0.0))) @ Quaternion((0, 1, 0), math.radians((-1 if sd == 'L' else 1) * v.get('out' + sd, 0.0)))
    if sm: a = A.at(T - 1 / 24); smear(TM.root, (v['x'], v['y'], v['z']), (a['x'], a['y'], a['z']), 3.0)
    return v
def feathers(t, c, n=26):
    for i, (o_, q) in enumerate(FE):
        if t < 0 or i >= n: o_.location = (0, -900, 0); continue
        b = 1 - math.exp(-t * 3.2); o_.location = (c[0] + q[0] * 2.6 * b + 0.25 * math.sin(t * 2 + q[3] * 6), c[1] + q[1] * 1.5 * b, max(0.05, c[2] + q[2] * 1.6 * b + 0.5 * b - 0.75 * t + 0.1 * math.sin(t * 4 + q[4] * 5))); o_.rotation_euler = (q[3] * 3 + t * 1.6 * q[4], q[4] * 3 + t * q[5], q[5] * 3)

# ---------------------------------------------------------------- acting
HER = dict(w=0.75, es=1.02, pu=1.0, by=-0.5, bt=-0.7, mc=0.9, mw=1.05, lt=-0.3)
FEAR = dict(w=1.0, es=1.12, pu=0.85, by=0.9, bt=0.9, mc=-0.7, wv=0.8, mw=0.8, sweat=1.0)
A0 = Act([(0.04, 'snap', dict(sz=1.0, lean=-0.22, up=0.10, aL=1.25, aR=1.05, eL=0.9, eR=0.9)), (0.95, 'snap', dict(lean=-0.10, sz=0.0, aL=0.25, aR=0.25, w=0.8, by=-0.2, bt=-0.6, mc=-0.3, wv=0.0)), (1.22, 'pop', dict(sq=0.06, up=0.05, mc=0.7, bt=-0.9))], dict(FEAR, x=-1.35, y=-0.6, ry=yaw_to(1.0, -0.62), aL=0.5, aR=0.5, tr=0.0))
M0 = TMAct([(0.0, 'soft', dict(jaw=46.0, x=1.75), 0.12), (0.05, 'soft', dict(hp=-15.0, bend=0.40), 0.25), (0.98, 'ease', dict(jaw=5.0), 0.16), (1.22, 'snap', dict(hy=8.0, lid=0.5))], dict(x=2.45, y=1.7, ry=yaw_to(-0.62, -1.0), bend=0.30, mid=0.25, hp=-12.0, ht=7.0, jaw=38.0, lid=-0.15, eye=1.08, spread=1.6, reach=0.95, hs=1.12, gx=-0.4, gy=0.5))
A1 = Act([(1.52, 'pop', dict(z=0.0, sq=0.0, aR=2.85, eR=0.05, sR=0.25, aL=0.35, sL=0.9, eL=1.7, up=0.10)), (2.62, 'pop', dict(tilt=0.10, up=0.16))], dict(HER, x=-0.4, y=0.4, z=0.0, sq=0.16, ry=0.12, lL=0.0, lR=0.0, aR=1.4, eR=0.4))
A2 = Act([(3.42, 'set', dict(sq=0.0)), (3.42, 'snap', dict(lean=0.42, lL=1.15, kL=1.5, lR=0.1, kR=1.35, z=-0.62, sq=0.10, aL=1.0, aR=-0.6, up=0.15, eL=0.1)), (3.60, 'pop', dict(lean=-0.06, lL=0.0, kL=0.0, lR=0.0, kR=0.0, z=0.0, sq=0.0, aR=2.75, eR=0.12, sR=0.2, aL=0.3, sL=0.9, eL=1.7, up=0.12)), (4.18, 'pop', dict(tilt=-0.10))], dict(HER, x=0.6, y=-0.2, z=0.0, ry=-0.12, lL=0.7, kL=1.0, lR=-0.3, kR=0.9, aL=2.4, aR=2.4, sq=-0.10))
def fall2(T): q = clamp((3.42 - T) / 0.36); return 7.0 * q * q
SL = lambda T: 4.4 + (T - 4.4) * 1.0 if T < 4.62 else (4.62 + (T - 4.62) * 0.30 if T < 5.40 else 4.854 + (T - 5.40) * 1.9)              # slow motion between 4.62 and 5.40
A3 = Act([(4.40, 'soft', dict(x=0.3, z=2.3), 0.22), (4.95, 'soft', dict(x=1.05, z=2.0), 0.08), (5.02, 'soft', dict(x=-1.6, z=0.0, lean=0.0, lL=0.2, lR=-0.1), 0.12)], dict(w=0.8, by=-0.6, bt=-1.0, o=0.9, mw=1.2, x=-4.6, y=0.5, z=0.8, ry=yaw_to(1.0, -0.35), lean=-0.95, lL=1.55, kL=0.0, lR=0.25, kR=1.5, aL=-0.7, aR=2.3, eL=0.2, eR=0.2, up=-0.55))
D3 = Act([(4.40, 'soft', dict(aL=2.95, lL=0.9, lR=-0.5), 0.25), (4.90, 'snap', dict(aL=1.95, tilt=0.22, x=4.35, z=3.0, lL=1.3, lR=0.9, o=1.0)), (5.10, 'soft', dict(aL=2.7), 0.12)], dict(w=0.9, by=-0.3, bt=-0.9, o=0.75, mw=1.1, x=3.9, y=-1.0, z=2.8, ry=yaw_to(-0.75, -1.0), aL=2.45, eL=0.15, sL=0.15, aR=1.5, eR=0.6, sR=0.1, lL=-0.4, lR=0.7, lean=0.10))
M3 = TMAct([(4.42, 'soft', dict(upR=96.0, hy=-6.0), 0.30), (4.96, 'snap', dict(bend=0.0, x=2.70, hp=-12.0, ht=-9.0, jaw=32.0, lid=-0.4)), (4.98, 'snap', dict(upR=40.0, upL=110.0))], dict(x=2.55, y=1.1, ry=yaw_to(-1.0, -0.5), bend=0.20, jaw=22.0, lid=0.05, upR=165.0, upL=30.0, outR=14.0, outL=20.0))
LOOKV = lambda x, y: yaw_to(-3.75 - x, 3.1 - y)
def trio_look(T): return None
N4 = Act([(6.42, 'pop', dict(o=0.8, aL=2.3, aR=2.3)), (7.9, 'soft', dict(o=0.0, mc=-0.2, aL=1.2, aR=1.2), 0.2), (E('phew'), 'pop', dict(w=0.7, es=1.0, by=0.3, bt=0.3, mc=0.9, wv=0.0, aL=0.2, aR=0.2, sq=0.08))], dict(FEAR, x=0.0, y=1.0, ry=LOOKV(0.0, 1.0), aL=0.6, aR=0.6, eL=0.7, eR=0.7))
D4 = Act([(6.46, 'pop', dict(o=0.85, aL=2.5, aR=2.5)), (7.9, 'soft', dict(o=0.0, aL=1.0, aR=1.0), 0.2), (E('phew') + 0.05, 'pop', dict(w=0.7, es=1.0, by=0.3, bt=0.3, mc=0.8, wv=0.0, aL=0.2, aR=0.2, sq=0.08))], dict(FEAR, x=0.5, y=-2.2, ry=LOOKV(0.5, -2.2), aL=0.6, aR=0.6, eL=0.7, eR=0.7))
M4 = TMAct([(6.44, 'snap', dict(jaw=28.0)), (6.48, 'soft', dict(upL=140.0, upR=140.0), 0.12), (7.9, 'soft', dict(jaw=10.0, upL=70.0, upR=70.0), 0.2), (E('phew') + 0.08, 'snap', dict(lid=0.4, jaw=8.0, upL=5.0, upR=5.0, eye=1.0))], dict(x=3.5, y=-2.4, ry=LOOKV(3.5, -2.4), lid=-0.4, eye=1.12, jaw=8.0, upL=20.0, upR=20.0))
N6 = Act([(8.86, 'snap', dict(ry=yaw_to(1.0, -0.6))), (9.0, 'snap', dict(sq=0.22)), (9.10, 'snap', dict(sq=-0.12, z=1.25, aR=2.75, aL=0.8)), (9.30, 'heavy', dict(z=0.0, sq=0.0, aR=0.5)), (9.72, 'snap', dict(w=1.0, es=1.15, pu=0.8, mc=0.0, o=0.12, by=0.9, bt=0.8, aL=0.2, aR=0.2)), (9.85, 'snap', dict(yaw=-0.35))], dict(HER, w=0.7, bt=0.2, by=0.3, mc=1.0, o=0.0, x=0.05, y=-0.6, ry=LOOKV(0.05, -0.6), aL=0.3, aR=0.3))
D6 = Act([(8.86, 'snap', dict(ry=yaw_to(-1.0, -0.6))), (9.0, 'snap', dict(sq=0.2)), (9.10, 'snap', dict(sq=-0.10, z=0.35, aL=2.55, aR=0.7)), (9.30, 'heavy', dict(z=0.0, sq=0.0, aL=0.4)), (9.76, 'snap', dict(w=1.0, es=1.15, pu=0.8, mc=0.0, o=0.12, by=0.9, bt=0.8)), (9.88, 'snap', dict(yaw=-0.35))], dict(HER, w=0.7, bt=0.2, by=0.3, mc=1.0, x=2.9, y=-0.6, ry=LOOKV(2.9, -0.6), aL=0.3, aR=0.3))
M6 = TMAct([(8.90, 'soft', dict(ry=yaw_to(-0.5, -1.0)), 0.12), (9.10, 'snap', dict(z=0.6, upL=150.0, upR=150.0, jaw=18.0)), (9.30, 'heavy', dict(z=0.0, upL=10.0, upR=10.0)), (9.74, 'snap', dict(lid=-0.5, eye=1.15, jaw=4.0, hy=-14.0))], dict(x=4.1, y=2.4, ry=LOOKV(4.1, 2.4), lid=0.4, jaw=9.0, upL=10.0, upR=10.0))
fz = dict(FEAR, mc=0.0, wv=0.0, o=0.10, mw=0.6)
N7 = Act([(E('eyes_door'), 'snap', dict(gx=-0.9)), (11.05, 'snap', dict(yaw=-0.45))], dict(fz, x=-1.70, y=-0.6, ry=0.0, gx=0.0, gy=0.6)); D7 = Act([(E('eyes_door') + 0.05, 'snap', dict(gx=-0.9)), (11.09, 'snap', dict(yaw=-0.45))], dict(fz, x=1.75, y=0.0, ry=0.0, gx=0.0, gy=0.7)); M7 = TMAct([(E('eyes_door') + 0.08, 'snap', dict(gx=-1.0)), (11.1, 'snap', dict(hy=-22.0))], dict(x=0.0, y=2.7, ry=0.0, lid=-0.5, eye=1.15, jaw=5.0, gy=0.2, hp=4.0))
def run(T, ph, r, z=0.0, spd=1.25):
    a = ph + (T - 11.3) * 2 * math.pi * spd; x, y = 0.6 + r * 1.35 * math.cos(a), 0.3 + r * math.sin(a); return x, y, yaw_to(-math.sin(a) * 1.35, math.cos(a)), a
def runner(T, ph, r):
    x, y, ry, a = run(T, ph, r); s_ = math.sin(T * 30 + ph); return dict(fz, o=0.7, mw=1.1, x=x, y=y, z=0.28 * abs(math.cos(T * 30 + ph)), ry=ry, lean=0.32, lL=1.0 * s_, lR=-1.0 * s_, kL=0.7 * max(0, -s_) + 0.2, kR=0.7 * max(0, s_) + 0.2, aL=2.6 + 0.3 * math.sin(T * 41), aR=2.6 + 0.3 * math.sin(T * 37 + 1), eL=0.3, eR=0.3, sL=0.4, sR=0.4)
MW = Act([(13.02, 'ease', dict(x=-6.6, lL=0.42, lR=-0.32), 0.13), (13.15, 'ease', dict(lL=0, lR=0), 0.08), (13.42, 'ease', dict(x=-5.2, lR=0.42, lL=-0.32), 0.13), (13.55, 'ease', dict(lL=0, lR=0), 0.08), (13.82, 'ease', dict(x=-3.9, lL=0.42, lR=-0.32), 0.13), (13.95, 'ease', dict(lL=0, lR=0), 0.08), (14.1, 'soft', dict(yaw=0.4), 0.12)], dict(x=-9.6, y=-2.55, ry=yaw_to(1.0, -0.12), aL=0.1, aR=0.1, w=0.85, lu=0.22, by=-0.2, bt=-1.0, mc=-0.6), lag=0.0)
STIFF = dict(w=1.0, es=1.08, pu=0.85, mc=0.0, mw=0.55, by=0.8, bt=0.4, sweat=1.0)
NV = Act([(16.0, 'snap', dict(gx=0.8)), (16.25, 'snap', dict(gx=0.0, mc=0.9, mw=1.2))], dict(STIFF, x=-3.75, y=3.1, z=2.84, ry=0.25, aL=0.0, aR=0.0, sL=-0.02, sR=-0.02, eL=0.0, eR=0.0, gx=-0.7))
DT = Act([(15.42, 'snap', dict(sq=0.03, by=1.0)), (15.55, 'snap', dict(gx=0.6))], dict(STIFF, x=0.9, y=1.2, z=0.0, ry=0.42, lean=1.52, lL=1.52, lR=1.52, aL=1.52, aR=1.52, eL=0.0, eR=0.0, sL=0.0, sR=0.0, up=1.25, gx=-0.5))
ML = TMAct([(E('lamp_click') + 0.02, 'snap', dict(lid=-0.5, eye=1.15)), (14.92, 'snap', dict(gx=0.7))], dict(x=3.7, y=3.0, ry=-0.12, lid=0.05, jaw=-2.0, gx=-0.7, gy=0.2, upL=2.0, upR=2.0))
M11 = Act([(16.66, 'snap', dict(gx=0.0, gy=0.05, lu=0.36)), (17.55, 'snap', dict(tilt=0.09, by=-0.5)), (17.95, 'snap', dict(mc=-0.95, lu=0.44))], dict(x=-0.4, y=0.2, ry=0.08, w=0.85, es=1.02, pu=0.8, lu=0.22, lt=-0.8, by=-0.1, bt=-1.0, mc=-0.6, mw=0.85, gx=0.8, gy=0.3, aL=-0.25, aR=-0.25, sL=0.8, sR=0.8, eL=1.8, eR=1.8))
pt = E('point'); BL_ = dict(w=0.95, es=1.08, pu=0.9, by=0.4, bt=-0.3, sweat=1.0, mw=1.0)
sw = pt + 0.62
N12 = Act([(pt, 'pop', dict(aR=0.12, sR=1.62, eR=0.0, tilt=-0.10, gx=0.9)), (sw + 0.04, 'snap', dict(gx=0.35, gy=-0.9, w=1.0, es=1.15, bt=0.9, by=0.9, mc=-0.5)), (sw + 0.30, 'soft', dict(sR=0.55, gx=0.0, gy=0.0, wv=0.9, mc=-0.9), 0.14)], dict(BL_, x=-2.15, y=-0.7, ry=0.08, gx=0.5, aR=0.2, aL=0.2))
D12 = Act([(pt + 0.08, 'pop', dict(aL=0.12, sL=1.42, eL=0.0, tilt=0.10, gx=-0.9)), (sw + 0.02, 'pop', dict(aR=1.0, sR=-0.55, eR=0.1))], dict(BL_, x=2.45, y=0.0, ry=-0.10, gx=-0.5, aR=0.2, aL=0.2))
def M12(T): a = clamp((T - pt - 0.14) / 0.09); c = clamp((T - sw) / 0.09); return a * (1 - c), c
A13 = Act([(19.62, 'snap', dict(gx=0.7, gy=-0.4, w=1.0)), (E('mom_roar'), 'snap', dict(sz=1.0, lean=-0.24, up=0.10, aL=1.25, aR=1.05, eL=0.9, eR=0.9))], dict(FEAR, x=-1.35, y=-0.6, ry=yaw_to(1.0, -0.62), aL=0.4, aR=0.4))
M13 = Act([(19.62, 'soft', dict(lean=-0.12, up=0.16, sq=-0.07, by=-0.2), 0.12), (E('mom_roar'), 'snap', dict(lean=0.50, up=0.28, sq=0.02, o=1.5, mw=1.5, hs=0.10, bt=-1.2, by=-0.4, w=0.95, lu=0.05))], dict(x=2.0, y=1.2, ry=yaw_to(-0.75, -1.0), s=1.32, w=0.85, es=1.05, pu=0.75, lu=0.2, lt=-0.8, by=0.1, bt=-1.0, mc=-0.7, mw=0.9, aL=-0.3, aR=-0.3, sL=0.8, sR=0.8, eL=1.8, eR=1.8))

# ---------------------------------------------------------------- shots
C0 = ((0.10, -9.6, 3.6), (0.08, 0.8, 4.05), 31.0)
def s0(T, t, d):
    k = clamp(1 - (T - 0.85) / 0.25); kid(N, A0, T, CN, 0.25 + 1.20 * k, sm=False, side=0.5 * k); mon(M0, T, 0.35, sm=False); p, l, L = C0; shoot((p[0], p[1] + 0.5 * t, p[2]), l, L, 0.028 * k, roll=-0.03, T=T); RG.set((0.2, 0.6, 4.2), p, key=330, rim=900, fill=150, side=1); FACING.append(('noob', N, (1.7, 0.9, 5)))
def s1(T, t, d):
    k = eio(t / d); v = kid(N, A1, T, CN, 0.62, extra=talk('01', T, 0.55, 1.1), side=-2.3); p = (lerp(-1.5, -0.9, k), lerp(-6.2, -5.4, k), 1.0); shoot(p, (-0.35, 0.4, lerp(3.0, 3.1, k)), lerp(27, 30, k), T=T, roll=lerp(-0.06, 0.02, k)); RG.set((-0.4, 0.4, 3.0), p, key=330, rim=1300, fill=130, side=1, rc=(1.0, 0.80, 0.5)); FACING.append(('noob', N, p))
def s2(T, t, d):
    ex = talk('02', T, 0.55, 1.1); ex['z'] = fall2(T) if T < 3.42 else A2.at(T)['z']; A_ = A2; v = kid(DA, A2, T, CD, 1.0 if T < 3.42 else 0.60, sm=False, extra=ex, side=0.0 if T < 3.42 else -2.2); smear(DA.root, (0.6, -0.2, ex['z']), (0.6, -0.2, fall2(T - 1 / 24) if T < 3.42 + 1 / 24 else ex['z']), 2.6, 0.8); moustache(DA, 0.9); hold(DA, 'R', PL, rx=math.pi - 0.15)
    kid(N, Act([], dict(HER, x=2.95, y=1.9, ry=-0.35, aR=0.3, sL=0.9, sR=0.9, eL=1.7, eR=1.7, gx=-0.6)), T, CN, 0.45, sm=False); b = bump(T - 3.42, 0.16) if T >= 3.42 else 0; k = eio(t / d); p = (lerp(-0.2, 0.2, k), lerp(-8.6, -7.6, k), 1.2); shoot(p, (lerp(-0.1, 0.62, k), -0.1, lerp(3.4, 3.85, k)), lerp(27, 29.5, k), 0.05 * b, T=T, roll=0.04); RG.set((0.4, 0, 3.4), p, key=360, rim=1300, fill=150, side=-1, rc=(1.0, 0.80, 0.5)); FACING.append(('dad', DA, p))
def s3(T, t, d):
    q = SL(T); kid(N, A3, q, CN, 1.05, sm=T > 5.4); kid(DA, D3, q, CD, 0.6, sm=False); hold(DA, 'L', PL, rx=math.pi - 0.2); moustache(DA, 0.4); mon(M3, q, 0.5, sm=False); bpy.context.view_layer.update(); hd = TM.o['hand.R'].matrix_world.translation; c = CUSH[0]; tt = E('pillow_throw')
    if T < tt: c.matrix_world = Matrix.Translation(hd + Vector((-0.2, -0.3, -0.4))) @ Euler((0.3, 0.5, 0.2)).to_matrix().to_4x4()
    else: u = clamp((T - tt) / (E('vase_hit') - tt)); a = Vector((1.4, 0.3, 5.0)); z = Vector((-3.4, 2.7, 4.2)); c.matrix_world = Matrix.Translation(a.lerp(z, u) + Vector((0, 0, 1.6 * u * (1 - u) * 4 * 0.5))) @ Euler((T * 9, T * 7, 0)).to_matrix().to_4x4()
    CUSH[1].location = (0, -900, 0); feathers((T - 4.5) * (0.35 if T < 5.4 else 0.6), (1.2, 0.0, 4.4)); o_ = eio(seg(T, 4.45, 5.45)); w = eio(seg(T, 5.72, 6.15)); b = bump(T - E('kick'), 0.15) if T >= E('kick') else 0
    p = Vector((lerp(-4.0, -0.2, o_), lerp(-9.4, -10.0, o_), lerp(1.9, 2.8, o_))); l = Vector((1.5, 0.8, 4.7)).lerp(c.matrix_world.translation if T > tt else Vector((1.5, 0.8, 4.7)), w); shoot(p, l, lerp(28, 40, w), 0.05 * b, T=T, roll=lerp(-0.08, 0.06, o_)); RG.set((0.8, 0.6, 4.0), p, key=400, rim=1100, fill=210, side=-1, rc=(1.0, 0.80, 0.5))
WOB = lambda T: 0.60 * math.exp(-(T - 6.40) * 1.05) * math.cos((T - 6.40) * (5.0 + (T - 6.4) * 3.2)) * (1 if T < 8.25 else math.exp(-(T - 8.25) * 9)) if T >= 6.40 else 0.0
def trio4(T):
    for o_ in H['front']: o_.visible_camera = True
    kid(N, N4, T, CN, 0.15, sm=False); kid(DA, D4, T, CD, 0.15, sm=False); moustache(DA, -0.6); mon(M4, T, 0.15, sm=False); hold(DA, 'R', PL, rx=math.pi - 0.2)
def s4(T, t, d):
    trio4(T); vase(WOB(T), 0.5 + 0.4 * math.sin(T * 2)); u = T - E('vase_hit'); c = CUSH[0]; c.matrix_world = Matrix.Translation((-3.4 + 1.6 * max(0, u), 2.7 - 1.0 * max(0, u), max(0.3, 4.2 - 6 * max(0, u) ** 2))) @ Euler((T * 5, 0.4, 0)).to_matrix().to_4x4(); k = eio(t / d); p = (lerp(-4.75, -4.7, k), 5.45, 5.15); shoot(p, (lerp(0.0, -0.2, k), -1.1, 3.75), lerp(22, 23.5, k), 0.03 * bump(u, 0.15), T=T); RG.set((1.0, -1.0, 3.8), p, key=420, rim=700, fill=170, side=1); feathers(t + 0.6, (-2.8, 2.2, 4.0), 12)
def s5(T, t, d):
    trio4(T); vase(WOB(T), 0.5 + 0.4 * math.sin(T * 2)); CUSH[0].matrix_world = Matrix.Translation((-1.9, 1.7, 0.3)); k = eio(t / d); p = (lerp(-4.7, -4.72, k), 5.45, 5.15); shoot(p, (lerp(-0.9, -0.3, k), -1.1, 3.75), lerp(25.5, 23, k), T=T); RG.set((1.0, -1.0, 3.8), p, key=420, rim=700, fill=170, side=1)
def s6(T, t, d):
    kid(N, N6, T, CN, 0.35, sm=False); kid(DA, D6, T, CD, 0.35, sm=False); moustache(DA, 0.8 if T < 9.74 else -0.8); mon(M6, T, 0.3, sm=False); CUSH[0].matrix_world = Matrix.Translation((-2.4, 1.7, 0.3)); tc_ = E('crash'); f0 = E('clap') + 0.06
    if T < f0: vase()
    elif T < tc_: u = (T - f0) / (tc_ - f0); vase(0.2 + 1.5 * u * u, 0.4); H['vase'].location = Vector(H['stand_top']) + Vector((0.5 * u, -0.9 * u, 0.1 - 2.75 * u * u))
    else: vase(on=False)
    SHD.set(T - tc_ if T >= tc_ else None, (-3.2, 2.2, 0.0)); b = bump(T - E('clap'), 0.12) * (T >= E('clap')) + 0.7 * bump(T - tc_, 0.16) * (T >= tc_); w = eio(seg(T, 9.30, 9.60)); p = (lerp(0.6, 0.0, w), -11.2, 3.6); shoot(p, (lerp(0.75, -1.75, w), 0.6, lerp(4.1, 3.0, w)), lerp(27, 30, w), 0.05 * b, T=T); RG.set((0.2, -0.2, 3.8), p, key=360, rim=1100, fill=170, side=-1, rc=(1.0, 0.80, 0.5))
def s7(T, t, d):
    kid(N, N7, T, CN, 0.05, sm=False); kid(DA, D7, T, CD, 0.05, sm=False); moustache(DA, -0.9); mon(M7, T, 0.05, sm=False); vase(on=False); SHD.set(5.0, (-3.2, 2.2, 0.0)); k = eio(t / d); p = (0.1, lerp(-10.2, -9.2, k), 6.0); shoot(p, (-0.05, 0.3, 4.25), lerp(30, 32, k), 0.02 * bump(T - LN['03'], 0.3) * (T >= LN['03']), T=T); RG.set((0.2, 0.2, 4.0), p, key=330, rim=800, fill=150, side=1); FACING.extend([('noob', N, p), ('dad', DA, p)])
def s8(T, t, d):
    vase(on=False); SHD.set(5.0, (-3.2, 2.2, 0.0)); b = sum(bump(T - q, 0.10) for q in EV['flaps'] if T >= q); hit = E('bonk'); u = T - hit; g = clamp((T - hit + 0.22) / 0.22) ** 2; late = T >= EV['flaps'][3] + 0.03
    sq_ = 0.34 * math.exp(-max(0, u) * 7) * math.cos(max(0, u) * 34) if u >= 0 else 0.0; ad = lambda a, b_: (b_ - a + math.pi) % (2 * math.pi) - math.pi
    for ch, cp, ph, r_, (tx, ty, tr_) in ((N, CN, 4.4, 1.55, (0.50, -1.0, 0.0)), (DA, CD, 0.22, 1.9, (2.45, -0.5, yaw_to(-1.0, -0.75)))):
        v = runner(T, ph, r_); a = run(T - 1 / 24, ph, r_); g_ = clamp((T - 1 / 24 - hit + 0.22) / 0.22) ** 2; pv = (lerp(a[0], tx, g_), lerp(a[1], ty, g_)); v['ry'] += g * ad(v['ry'], tr_); v['x'], v['y'] = lerp(v['x'], tx, g), lerp(v['y'], ty, g)
        if u >= 0:
            v = dict(fz, x=tx, y=ty, ry=tr_, z=0.0, sq=-0.10 - 0.8 * sq_ if ch is N else 0.35 * sq_, lean=0.0 if ch is N else 0.24, aL=0.6 if ch is N else 1.5, aR=0.6 if ch is N else 1.3, sL=0.05, sR=0.05, o=0.25, mw=0.8, sz=0.0 if late else 1.0, gx=-1.0 if late else 0.0, yaw=(-0.45 if ch is N else 0.35) if late else 0.0, lL=0.25, lR=-0.2)
        ch.pose(v, T); ch.fc.draw(v, T); cp.set(0.95 if u < 0 else 0.35, T, ph, side=0.0 if u < 0 else 1.2)
        if u < 0: smear(ch.root, (v['x'], v['y'], v['z']), (pv[0], pv[1], v['z']), 2.0)
        else: ch.root.matrix_parent_inverse = Matrix()
    x, y, ry, a = run(T, 2.3, 2.1); tx, ty, tr_ = -2.15, 0.95, yaw_to(1.0, -0.95); ry += g * ad(ry, tr_); x, y = lerp(x, tx, g), lerp(y, ty, g); s_ = math.sin(T * 26) if u < 0 else 0.35
    TM.pose(dict(TM.B0, x=x, y=y, z=0.3 * abs(math.cos(T * 26)) if u < 0 else 0.0, ry=ry, lid=1.0 if 0 <= u and not late else -0.5, eye=1.15, jaw=26.0 if u < 0 else 12.0, bend=0.12 if u < 0 else 0.30, hy=-20.0 if late else 0.0, ht=10.0 * sq_ * 3), T); CT.set(0.8 if u < 0 else 0.25, T, 1.0)
    for sd, f in (('L', 0.0), ('R', 2.0)): TM.o['upperarm.' + sd].rotation_quaternion = TM.r['upperarm.' + sd] @ Quaternion((1, 0, 0), math.radians(-150 - 20 * math.sin(T * 33 + f) if u < 0 else -55))
    TM.rot('thigh.L', ((1, 0, 0), -40 * s_)); TM.rot('thigh.R', ((1, 0, 0), 40 * s_)); moustache(DA, -0.8); z_ = eio(seg(T, hit - 0.12, hit + 0.10)); p = (0.6, lerp(-12.6, -10.8, z_), lerp(5.2, 4.0, z_)); shoot(p, (lerp(0.6, 0.35, z_), lerp(0.4, -0.6, z_), lerp(3.2, 3.6, z_)), lerp(28, 30, z_), 0.045 * b + 0.07 * bump(u, 0.14) * (u >= 0), T=T, roll=0.02 * math.sin(T * 9)); RG.set((0.5, 0.2, 3.5), p, key=360, rim=900, fill=200, side=1); FACING.append(('noob', N, p))
def furniture(T, lampon=False):
    kid(N, NV, T, CN, 0.0, sm=False); CN.o.hide_render = True; kid(DA, DT, T, CD, 0.0, sm=False); CD.o.hide_render = True; mon(ML, T, 0.0, sm=False); CT.o.hide_render = True; moustache(DA, -0.5); vase(on=False)
    for o_ in SH.children: o_.hide_render = False
    for o_ in CO.children: o_.hide_render = True
    for o_ in TT.children_recursive: o_.hide_render = False
    for o_ in PAN.children: o_.hide_render = True
    FL.parent = N.neck; FL.matrix_parent_inverse = Matrix(); FL.location = (0, 0, -0.30); FL.scale = (1.35, 1.35, 1.0)
def unhide():
    for c in (CN, CD, CT): c.o.hide_render = False
_park0 = park
def park(): _park0(); unhide()
def s9(T, t, d):
    furniture(T); door(lerp(0, 168, eio(seg(T, 12.68, 13.05)))); v = kid(MO, MW, T, None, sm=False); k = eio(t / d); b = sum(bump(T - q, 0.08) for q in EV['mom_steps'] if T >= q); p = (0.9, -13.2, 4.6); shoot(p, (lerp(0.2, -0.85, k), 2.0, 3.6), lerp(25, 24.4, k), 0.010 * b, T=T); RG.set((-0.5, 0.5, 4.0), p, key=330, rim=700, fill=220, side=1)
def s10a(T, t, d):
    on = T >= E('lamp_click'); mood(1.0, 1.0); furniture(T); H['floorlamp'].data.energy *= 0.5; k = eio(t / d); p = (lerp(3.2, 3.4, k), -5.6, 5.2); shoot(p, (3.7, 3.0, 5.7), lerp(34, 38, k), T=T); RG.set((3.7, 2.7, 5.4), p, key=230 if not on else 420, rim=600, fill=120, kc=(1.0, 0.85, 0.6) if on else (1, 1, 1), side=-1)
def s10b(T, t, d):
    furniture(T); u = clamp((E('cup') - T) / 0.22); CUP.location = (0.1, 0.1, 0.06 + 2.2 * u); k = eio(t / d); p = (lerp(3.3, 3.1, k), lerp(-7.0, -6.6, k), 5.4); shoot(p, (0.40, 0.3, 2.75), lerp(31.5, 34, k), 0.012 * bump(T - E('cup'), 0.1) * (T > E('cup')), T=T); RG.set((0.6, -0.4, 2.2), p, key=300, rim=700, fill=170, side=1)
def s10c(T, t, d):
    furniture(T); k = eio(t / d); p = (lerp(-3.0, -3.15, k), -4.6, 5.2); shoot(p, (-3.72, 3.0, lerp(5.6, 5.9, k)), lerp(36, 42, k), T=T); RG.set((-3.75, 3.0, 6.0), p, key=260, rim=600, fill=130, side=1); FACING.append(('noob', N, p))
def s11(T, t, d):
    kid(MO, M11, T, None, sm=False, extra=talk('04', T, 0.5, 0.85)); vase(on=False); k = eio(t / d); p = (lerp(-0.2, -0.3, k), lerp(-4.3, -3.6, k), 4.1); shoot(p, (-0.4, 0.1, 4.62), lerp(38, 46, k), 0.003, T=T); RG.set((-0.4, 0.1, 4.7), p, key=260, rim=900, fill=90, side=1, up=-0.4, rc=(1.0, 0.74, 0.45)); FACING.append(('mom', MO, p))
def s12(T, t, d):
    kid(N, N12, T, CN, 0.05, sm=False, extra=talk('05', T, 0.9, 1.1)); kid(DA, D12, T, CD, 0.05, sm=False, extra=talk('06', T, 0.9, 1.1)); q, c = M12(T); 
    v = dict(TM.B0, x=-0.12, y=2.7, z=0.0, ry=0.0, lid=-0.3, eye=1.1, jaw=5 + 26 * say('07', T), bend=0.16 + 0.05 * (q + c), hp=4.0 + 5.0 * (q + c), hy=9.0 * q - 14.0 * c, gx=0.8 * q - 0.8 * c, gy=-0.6, ht=9.0 * q - 11.0 * c, reach=0.25); TM.pose(v, T); CT.set(0.05, T, 1.0)
    moustache(DA, -0.3); vase(on=False); SHD.set(5.0, (-3.2, 2.2, 0.0)); k = eio(t / d); z_ = eio(seg(T, sw + 0.15, sw + 0.75)); p = (lerp(0.1, -0.7, z_), lerp(-10.0, -9.4, k), 7.5); shoot(p, (lerp(0.16, -0.65, z_), 0.4, lerp(3.95, 3.75, z_)), lerp(25.6, 28.6, z_), T=T); RG.set((0.2, 0, 3.9), p, key=360, rim=900, fill=180, side=1); FACING.append(('noob', N, p))
def s13(T, t, d):
    r_ = E('mom_roar'); k = clamp((T - r_) / 0.08); kid(N, A13, T, CN, 0.10 + 1.35 * k, sm=False, side=0.5 * k); kid(MO, M13, T, None, sm=False); vase(on=False); p, l, L = C0; shoot(p, l, L, 0.034 * k, roll=-0.03, T=T); RG.set((0.2, 0.6, 4.2), p, key=330, rim=900, fill=150, side=1)
_t = _s[_s.index("SHOTS = [(CUT[f.__name__], f) for f in ("):].replace("(s0, s1, s2, s3, s4, s5, s6, s7a, s7b, s7c, s8, s9, s10)", "(s0, s1, s2, s3, s4, s5, s6, s7, s8, s9, s10a, s10b, s10c, s11, s12, s13)")
_t = _t.replace("FB_ = [round(a * FPS) for a, _ in SHOTS] + [round(END * FPS)]", "RL = json.load(open(P + '/build/real.json')); FB_ = [round(RL['cuts'][f.__name__] * FPS) for _, f in SHOTS] + [round(RL['end'] * FPS)]; SHF = [RL['cuts'][f.__name__] - a for a, f in SHOTS]").replace("'end': END}", "'end': RL['end']}").replace("SHOTS[i][1](T, T - FB_[i] / FPS,", "SHOTS[i][1](max(T - SHF[i], SHOTS[i][0]), T - FB_[i] / FPS,")
exec(compile(_t, 'runner', 'exec'))
