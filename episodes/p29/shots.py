# MOM VS MONSTER (Noob W 2.0). Shots s0..s10, one bedroom, about 17 s, loops (Mom's face sits exactly where the monster's was).
#   python3 shots.py stills [i,j] | render a b | none       env: PCT=50 (size %), SPP=4, FR=.15,.5,.85 (where in the shot)
import sys, json, time, os; sys.path.insert(0, '/home/claude/p29'); sys.path.insert(0, '/home/claude/bl')
from cast import *; import soundfile as sf
P = '/home/claude/p29'; MODE = sys.argv[1] if len(sys.argv) > 1 else 'stills'; TL = json.load(open(P + '/build/timeline.json')); EV, CUT, LN = TL['events'], TL['cuts'], TL['lines']; END = TL['end']; INDOOR = True
def E(n, k=0): v = EV[n]; return v[k] if isinstance(v, list) else v
# ---------------------------------------------------------------- scene
t0 = time.time(); W_, H_ = 720, 1280; SC = reset_scene((W_, H_), int(os.environ.get('SPP', 4))); SC.render.resolution_percentage = int(os.environ.get('PCT', 100)); c_ = SC.cycles; c_.use_adaptive_sampling = False; c_.max_bounces = 4; c_.diffuse_bounces = 1; c_.glossy_bounces = 1; c_.transparent_max_bounces = 6; c_.denoising_prefilter = os.environ.get('PRE', 'ACCURATE')
SC.view_settings.view_transform = 'Khronos PBR Neutral'; SC.view_settings.exposure = 0.0
import bedroom; H = bedroom.build()
N = Kid('noob', TN.NOOB, 0.8); DA = make_dad(); MO = make_mom(); TM = Monster(1.55); BL = Blanket(); PL = make_plunger()
DARK = mat('#4b301c', 0.35, 0.5)
def big_foot(name, parent, soles=False):
    """pale three-toed foot standing in mud; toes to -y, ankle at the origin, sole at z=0"""
    r = empty(name, (0, 0, 0), parent); sk = mat('#b9b6a8', 0.55); rr = random.Random(5)
    loft(name + '_pad', [(0.02, 0.30, 0.44, -0.30), (0.12, 0.36, 0.52, -0.32), (0.28, 0.33, 0.45, -0.26), (0.44, 0.24, 0.30, -0.12), (0.56, 0.17, 0.19, -0.03), (0.62, 0.15, 0.16, 0.0)], sk, r, n=28, e=2.6, ink=0.022)
    for k, (x, y, s_) in enumerate(((-0.27, -0.84, 0.95), (0.0, -0.98, 1.15), (0.27, -0.84, 0.95))):
        o = obj(name + '_toe', sphere_mesh(0.19, 20), (x, y, 0.17), (0, 0, 0), r, sk, scale=(0.85 * s_, 1.5 * s_, 0.88 * s_)); add_ink(o, 0.02)
        if soles:
            obj(name + '_tmud', sphere_mesh(0.12, 14), (x + 0.02, y - 0.01, 0.03), (0, 0, 0), r, DARK, scale=(1.0 * s_, 1.3 * s_, 0.5)); continue
        m = obj(name + '_tmud', sphere_mesh(0.2, 18), (x, y - 0.025, 0.115), (0, 0, 0), r, DARK, scale=(0.98 * s_, 1.62 * s_, 0.86 * s_))
    if soles:
        for (x, y, q, e_) in ((0.02, -0.12, 0.20, 1.3), (-0.17, -0.45, 0.13, 1.0), (0.16, -0.40, 0.10, 1.4), (0.02, -0.62, 0.09, 1.0), (-0.05, 0.08, 0.10, 1.0)): obj(name + '_spl', sphere_mesh(q, 14), (x, y, 0.02), (0, 0, 0.4), r, DARK, scale=(1.0, e_, 0.35))
        return r
    V = []; n = 40; prof = ((-0.02, 0.92), (0.04, 1.02), (0.14, 1.03), (0.24, 0.99), (0.30, 0.95))
    for z, q in prof:
        for j in range(n): a_ = 2 * math.pi * j / n; w = 1 + 0.05 * math.sin(a_ * 5 + 1) + 0.04 * math.sin(a_ * 9); V.append((0.42 * q * w * math.sin(a_), -0.34 + 0.60 * q * w * math.cos(a_), z + (0.07 * max(0, math.sin(a_ * 6 + 0.5)) + 0.05 * max(0, math.sin(a_ * 11)) if z > 0.12 else 0)))
    grid_mesh(name + '_mud', V, n, len(prof), DARK, r, closed=True); return r
FT = [big_foot('foot_L', TM.o['foot.L']), big_foot('foot_R', TM.o['foot.R'])]
FB = [big_foot('bedfoot_L', None, True), big_foot('bedfoot_R', None, True)]
HANDS = []                                                                              # his long fingers over the blanket edge
for sd in 'LR':
    o = D.objects.new('tm_grip' + sd, TM.o['hand.' + sd].data); bpy.context.scene.collection.objects.link(o); o.rotation_mode = 'XYZ'; HANDS.append(o)
sub = TM.o['head'].modifiers.new('sm', 'SUBSURF'); sub.levels = 1; sub.render_levels = 1; TM.o['head'].modifiers.move(len(TM.o['head'].modifiers) - 1, 0)
for p_ in TM.o['head'].data.polygons: p_.use_smooth = True
RG = TN.Rig(); RG.only(list(N.root.children_recursive) + list(DA.root.children_recursive) + list(MO.root.children_recursive) + TM.all + [PL] + list(PL.children) + HANDS + [q for f in FT + FB for q in f.children_recursive])
cam = make_cam()
for m_ in D.materials:
    try: m_.cycles.emission_sampling = 'NONE'
    except Exception: pass
HALL_E, PR = H['hall'].data.energy, [o.location.copy() for o in H['prints']]
print('built', round(time.time() - t0, 1), 'objects', len(D.objects), flush=True)

# ---------------------------------------------------------------- helpers
ENV = {}
for k_ in LN:
    a_, sr_ = sf.read(f'{P}/v/final_{k_}.wav'); m_ = a_ if a_.ndim == 1 else a_.mean(1); n_ = sr_ // 24; e_ = np.array([np.sqrt((m_[i:i + n_] ** 2).mean()) for i in range(0, len(m_), n_)]); ENV[k_] = e_ / (np.percentile(e_, 96) + 1e-9)
def say(k, T, gain=1.0):
    """how loud a voice line is at time T, 0..1 (drives the mouths)"""
    i = (T - LN[k]) * 24; e = ENV[k]; return float(min(1.0, gain * e[int(i)])) if 0 <= i < len(e) else 0.0
def talk(k, T, mx=0.8, mw=1.0):
    a = say(k, T); return dict(o=0.12 + mx * a, mw=mw * (0.9 + 0.2 * math.sin(T * 31)), wv=0.0) if a > 0.10 else {}
def yaw_to(dx, dy): return math.atan2(dx, -dy)
FACING = []
def shoot(p, look, lens, sh=0.0, roll=0.0, T=0.0, f=None, on=None): cam_set(cam, Vector(p), Vector(look), lens, roll=roll, shake=sh, t=T, fstop=f, focus=on)
def bump(t, d=0.35): return math.exp(-t / d) if t >= 0 else 0.0                       # decaying hit, for camera shakes
def zr(ch, headz): return headz - ch.s * (4 + 0.62 * ch.spec.get('head', 1.14))        # root height that puts the middle of the head at headz
def hide_arms(ch, on=True):
    for s_ in 'LR':
        ch.arm[s_].o.hide_render = on
        if s_ in ch.slv: ch.slv[s_].o.hide_render = on
def park():
    for ch in (N, DA, MO): ch.root.location = (0, -900, 0); ch.free(); hide_arms(ch, False)
    TM.park(); PL.parent = None; PL.location = (0, -900, 0); RG.off(); BL.set([], T=0.0)
    for o in HANDS + FB: o.location = (0, -900, 0)
    for f in FT: f.location = (0, 0.02, -0.25); f.rotation_euler = (0, 0, 0); f.scale = (0.80,) * 3
    for n_ in ('foot.L', 'foot.R', 'cap_foot.L', 'cap_foot.R'):
        if n_ in TM.o: TM.o[n_].hide_render = True
    H['door'].rotation_euler = (0, 0, 0); H['hall'].data.energy = 0
    for o, l in zip(H['prints'], PR): o.location = l
def door(deg): H['door'].rotation_euler = (0, 0, math.radians(deg)); H['hall'].data.energy = HALL_E * clamp(deg / 25)
def key(n, ch, d): pass
XN, XD, XM, XL = 0.95, 2.42, 3.86, -0.62                                              # places in the bed; XL = where the threat leans in
def tm_beside(v, T, up=0.0, dx=0.0, tilt=12.0, **kw):
    """the monster next to the bed, his face beside Noob's"""
    b = dict(TM.B0, x=XL - 1.02 + dx, y=4.95, z=-6.42 + up, hs=1.35, ht=tilt, jaw=10, lid=0.22); b.update(v); b.update(kw); TM.pose(b, T); TM.show(('head', 'jaw', 'eyeball', 'eyelid', 'neck'))
    for f in FT: f.location = (0, 0, -900)
    o = HANDS[0]; o.scale = (1.3,) * 3; o.location = (XL - 0.55, 4.45, 3.05 + 0.02 * math.sin(T * 9)); o.rotation_euler = (math.radians(-68), 0, 0.25)      # long fingers creeping onto the bed
def in_bed(ch, A, T, x, off, y=5.05, dz=0.0, extra=None):
    v = A.at(T); v['x'] = x + v['x']; v['y'] = y + v['y']; v['z'] = zr(ch, BL.edge_z(x) + off) + v['z'] + dz; v.update(extra or {}); ch.T = T; ch.pose(v, T); ch.fc.draw(v, T); hide_arms(ch); return v
BED = dict(aL=0.9, aR=0.9, eL=1.5, eR=1.5)
SCARE = dict(w=1.0, es=1.04, pu=0.62, o=0.0, wv=0.8, mc=-0.5, mw=0.7, by=0.6, bt=0.9, sweat=1.0, tr=1.0, **BED)
C0 = ((0.40, -2.45, 4.75), (0.20, 5.0, 4.98), 37.0)                                     # the hook camera; s10 ends on it

# ---------------------------------------------------------------- acting, all times absolute
A0 = Act([(0.08, 'snap', dict(gx=-1.0)), (0.28, 'pop', dict(yaw=-0.34, w=1.0, pu=1.05, es=1.10, bt=0.8, gx=-0.85)), (0.44, 'snap', dict(sq=0.10, up=-0.14, by=0.9, mw=0.55, es=1.16, pu=1.0, sweat=1.0, gx=-0.72)), (0.54, 'snap', dict(o=1.35, mw=1.28, mc=0.0, wv=0, hs=0.20, up=0.24, sq=-0.06, yaw=-0.10, es=1.18, pu=0.85, lu=0.0, by=1.0, tear=0.8, gx=-0.22, gy=0.05))], dict(BED, w=0.72, es=1.0, pu=0.85, mc=-0.2, wv=0.5, mw=0.7, by=0.2, bt=0.5, tr=0.35))
M0_A = TMAct([(0.0, 'soft', dict(z=0.95, ht=11.0, x=0.16), 0.10), (0.33, 'snap', dict(gx=1.0, lid=0.02)), (0.46, 'pop', dict(jaw=24, ht=14, x=0.22)), (0.60, 'snap', dict(ht=9.0, x=0.14, hy=10))], dict(z=0.62, ht=8.5, x=0.10, gx=-0.1, gy=0.0, lid=0.42, jaw=8))
M0_B = TMAct([(0.08, 'snap', dict(ht=18.0, x=0.16, z=0.98)), (0.27, 'snap', dict(gx=1.0, lid=0.0, eye=1.12)), (0.38, 'ease', dict(jaw=27), 0.13), (0.40, 'pop', dict(ht=15, x=0.22)), (0.60, 'snap', dict(ht=9.0, x=0.14, hy=10))], dict(z=0.86, ht=1.0, x=0.72, gx=-0.05, gy=0.0, lid=0.30, jaw=3, eye=1.0))
M0 = M0_A if os.environ.get('HOOK') == 'A' else M0_B
D1 = Act([(1.26, 'ease', dict(x=3.55), 0.17), (1.26, 'ease', dict(z=0.75), 0.08), (1.35, 'ease', dict(z=0.0), 0.08), (1.425, 'snap', dict(sq=0.24, lean=0.18, kL=0.35, kR=0.35)),
          (1.50, 'ease', dict(aR=2.62, sR=0.18, eR=0.30), 0.17), (1.52, 'pop', dict(sq=0.0, lean=-0.10, kL=0.0, kR=0.0, aL=-0.30, sL=0.62, eL=1.45, lL=0.45, lR=-0.32, up=0.10, tilt=-0.07)), (2.22, 'pop', dict(up=0.05, tilt=0.09, lean=0.02)), (2.24, 'ease', dict(aR=2.72), 0.12)],
         dict(x=-10.3, y=-2.55, ry=math.pi / 2, lean=0.32, aR=1.5, eR=1.2, aL=0.8, eL=1.2, lL=0.6, lR=-0.5, kR=0.8, w=0.0, mc=1.0, by=0.45, bt=-0.75, bc=0.4, mw=1.1))
D2 = Act([(3.12, 'ease', dict(x=-4.95), 0.30), (3.12, 'ease', dict(lL=0.45, lR=-0.35, kR=0.3), 0.14), (3.27, 'ease', dict(lL=-0.30, lR=0.40, kR=0.0, kL=0.3), 0.14), (3.41, 'snap', dict(lL=0.12, lR=-0.12, kL=0.0, lean=-0.06, sq=0.06)), (3.50, 'pop', dict(up=0.62, sq=0.0, lean=-0.12, aR=0.55, eR=0.6)), (3.80, 'soft', dict(up=0.80, aR=0.20, eR=0.4), 0.12)],
         dict(x=-9.4, y=-2.7, ry=yaw_to(1.6, 5.4), lean=0.16, aR=1.5, sR=0.12, eR=1.0, aL=-0.3, sL=0.12, eL=0.9))
M2 = TMAct([(3.05, 'heavy', dict(hp=44.0)), (3.45, 'heavy', dict(hy=0.0, ht=0.0)), (3.62, 'snap', dict(lid=0.0, gx=0.0)), (3.66, 'soft', dict(jaw=26), 0.10), (3.2, 'soft', dict(fing=1.0), 0.25), (3.50, 'heavy', dict(bend=0.27, mid=0.42, hp=47.0))], dict(x=-3.2, y=2.7, ry=yaw_to(-1.7, -5.6), bend=0.20, mid=0.35, hp=18.0, hy=38.0, ht=-20.0, hs=1.3, lid=0.4, gx=0.6, jaw=8, spread=0.7))
D3 = Act([(E('eyes_up'), 'snap', dict(gy=-0.85, w=0.45, pu=0.9)), (4.34, 'pop', dict(up=0.26, w=1.0, pu=0.62, es=1.08, by=0.9, bt=0.55, o=0.12, mc=0.25)), (E('droop'), 'pop', dict(mc=-0.7, bt=1.0, o=0.0, wv=0.8, mw=0.6, sq=0.02, tilt=0.05, up=0.20)), (E('gulp'), 'snap', dict(up=0.13, sq=0.05, by=0.5)), (E('gulp') + 0.10, 'snap', dict(up=0.20, sq=0.0, by=0.9, sweat=1.0)), (LN['03'] + 0.02, 'snap', dict(gx=0.55, gy=0.1, yaw=0.18, up=0.02)), (5.1, 'snap', dict(yaw=0.55, lean=0.2, x=-4.6))],
         dict(x=-4.9, y=-2.9, ry=yaw_to(2.5, 3.6), up=0.02, w=0.0, mc=1.0, o=0.30, mw=1.1, by=0.4, bt=-0.7, aR=1.2, eR=1.9, sR=0.35, aL=0.2, eL=0.6))
N4 = Act([(5.27, 'pop', dict(z=0.0)), (5.62, 'snap', dict(gx=0.9, yaw=0.16)), (6.28, 'snap', dict(gx=-1.0)), (6.36, 'pop', dict(yaw=-0.24)), (6.50, 'ease', dict(yaw=0.22), 0.12), (6.63, 'ease', dict(yaw=-0.20), 0.12), (6.75, 'ease', dict(yaw=0.05), 0.1)], dict(SCARE, z=-0.9))
D4 = Act([(5.30, 'pop', dict(z=0.0)), (5.60, 'snap', dict(gx=-0.9, yaw=-0.20, up=-0.02)), (6.32, 'snap', dict(w=1.1, es=1.12, gx=-1.0)), (6.55, 'pop', dict(z=-0.22))], dict(SCARE, z=-1.0))
M4 = TMAct([(5.55, 'heavy', dict(ht=17.0, x=0.18)), (6.1, 'snap', dict(gx=1.0)), (6.25, 'soft', dict(jaw=24), 0.12)], dict(gx=0.1, lid=0.18, jaw=12, x=0.0, z=0.95, ht=9.0))
N5 = Act([(6.80, 'snap', dict(sq=0.10, up=-0.15)), (6.87, 'snap', dict(o=1.42, mw=1.35, te=1.2, sq=-0.10, hs=0.24, up=0.34, sz=1.0, by=-0.5, bt=0.8, tear=1.0, wv=0.0)), (7.55, 'soft', dict(o=1.1, hs=0.18), 0.1)], dict(BED, w=1.0, es=1.05, pu=0.6, o=0.1, mc=0.0, tr=0.7, by=0.4, bt=0.8))
MF = Act([(8.02, 'ease', dict(y=-2.55), 0.20), (8.20, 'ease', dict(x=-8.6), 0.15), (8.20, 'ease', dict(lL=0.42, lR=-0.30), 0.12), (8.33, 'ease', dict(x=-7.75), 0.15), (8.35, 'ease', dict(lL=0.10, lR=-0.10), 0.10), (8.56, 'ease', dict(lR=0.42, lL=-0.30), 0.13), (8.69, 'ease', dict(x=-7.0), 0.17), (8.73, 'ease', dict(lR=0.06, lL=-0.02), 0.12)], dict(x=-9.75, y=-7.4, ry=yaw_to(3.0, -1.6), aL=0.1, aR=0.1), lag=0.0)
M7 = Act([(9.72, 'soft', dict(gy=1.0, up=-0.42), 0.09), (E('look_up'), 'snap', dict(gy=-0.15, lu=0.30)), (E('look_up') + 0.12, 'heavy', dict(up=-0.10)), (10.62, 'pop', dict(tilt=0.10, by=-0.4))], dict(x=-6.55, y=-2.5, ry=yaw_to(3.0, -1.2), w=0.8, es=0.98, pu=0.72, lu=0.24, lt=-0.7, by=-0.1, bt=-0.95, bc=0.1, mc=-0.5, mw=0.8, aL=-0.25, aR=-0.25, sL=0.80, sR=0.80, eL=1.8, eR=1.8))
M7C = Act([(11.86, 'soft', dict(lu=0.46, up=-0.10, pu=0.6), 0.3), (12.35, 'snap', dict(tilt=-0.10, by=-0.6)), (12.80, 'snap', dict(mc=-0.9, mw=0.7, lu=0.40))], dict(x=-6.55, y=-2.5, ry=yaw_to(3.0, -1.2), w=0.85, es=1.0, pu=0.7, lu=0.28, lt=-0.8, by=-0.2, bt=-1.05, bc=0.05, mc=-0.6, mw=0.85, up=-0.04, tilt=0.06, aL=-0.25, aR=-0.25, sL=0.8, sR=0.8, eL=1.8, eR=1.8))
M8 = TMAct([(E('look_feet'), 'snap', dict(hp=40, gy=-1.0, lid=0.10)), (E('eyes_wide'), 'snap', dict(hp=22, gy=0.0, lid=-0.55, lidlow=-0.4, eye=1.45)), (E('jaw_clack'), 'snap', dict(jaw=-3.0, tr=0.9)), (E('gulp2'), 'soft', dict(z=-0.42, hp=27), 0.05), (E('gulp2') + 0.12, 'pop', dict(z=-0.22, ht=8))],
            dict(x=-3.2, y=2.7, ry=yaw_to(-1.4, -5.6), bend=0.20, mid=0.35, hp=30, hs=1.3, lid=0.1, jaw=26, gx=0.0))
N9 = Act([(14.02, 'pop', dict(z=0.0)), (14.5, 'snap', dict(gx=1.0, yaw=0.20)), (15.45, 'snap', dict(gx=0.0, yaw=0.0)), (E('eyes_slide'), 'snap', dict(gx=-1.0, w=1.05, es=1.1)), (15.9, 'pop', dict(yaw=-0.2))], dict(SCARE, z=-0.9))
D9 = Act([(14.04, 'pop', dict(z=0.0)), (14.52, 'snap', dict(gx=1.0, yaw=0.18)), (15.47, 'snap', dict(gx=0.0, yaw=0.0)), (E('eyes_slide') + 0.03, 'snap', dict(gx=-1.0, es=1.12)), (15.92, 'pop', dict(yaw=-0.2)), (E('dive'), 'snap', dict(z=-2.2))], dict(SCARE, z=-1.0))
M9 = TMAct([(14.06, 'pop', dict(z=0.0)), (14.46, 'pop', dict(ht=-8.0)), (E('eyes_slide') + 0.06, 'snap', dict(gx=-1.0)), (15.95, 'pop', dict(z=-0.35)), (E('dive') + 0.03, 'snap', dict(z=-4.6))], dict(z=-1.6, lid=-0.5, lidlow=-0.4, eye=1.42, jaw=-3.0, hs=1.22, tr=0.8, gx=0.0, ht=2.0))
N10 = Act([(16.05, 'snap', dict(gx=-1.0, yaw=-0.25)), (16.42, 'pop', dict(gx=0.0, yaw=0.0, mc=1.0, wv=0.0, mw=1.05, o=0.0, bt=0.6)), (16.72, 'snap', dict(w=0.72, es=1.0, pu=0.85, mc=-0.2, wv=0.5, mw=0.7, by=0.2, bt=0.5, tr=0.35, sweat=0.0))], dict(SCARE, gx=-1.0, yaw=-0.2))
M10 = Act([(16.0, 'pop', dict(x=0.0, side=0.36, tilt=-0.24)), (16.42, 'snap', dict(tilt=0.10, side=0.46, gx=0.9, gy=0.1)), (16.50, 'snap', dict(lu=0.44))], dict(x=-2.4, side=0.0, w=0.85, es=1.04, pu=0.8, lu=0.20, lt=-0.8, by=-0.2, bt=-1.05, mc=-0.6, mw=0.8, gx=0.0, gy=0.0, aL=0.1, aR=0.1))   # same move as the monster in s0: she stares at YOU, then her head snaps to Noob

# ---------------------------------------------------------------- shots
def hook_set(T, edge=0.0):
    BL.set([(XN, 1.52 + edge, 0.95)], edge=4.35, T=T, shake=0.5)
def s0(T, t, d):
    e = 0.22 * bump(T - 0.56, 0.18) if T > 0.54 else 0.0; hook_set(T, e); in_bed(N, A0, T, XN, 0.72 - e)
    v = M0.at(T); tm_beside(dict(gx=v['gx'], gy=v['gy'], lid=v['lid'], jaw=v['jaw'], hy=v['hy'], eye=v['eye']), T, up=v['z'], dx=v['x'], tilt=v['ht'])
    k = eio(t / d); b = bump(T - 0.56, 0.25) if T >= 0.56 else 0.0; p, l, L_ = C0; q = eout(seg(T, 0.60, 1.0)); shoot((p[0], p[1] + 0.55 * k - 0.5 * b, p[2]), (l[0] + 0.03 * q, l[1], l[2] - 0.10 * q), L_ + 1.5 * k - 3.0 * b + 6.8 * q, 0.03 * b + 0.012 * q, T=T)
    RG.set((0.4, 4.9, 4.4), p, key=170, rim=480, fill=90, side=1); FACING.append(('noob', N, p))
def s1(T, t, d):
    door(168 * TN._spring(T - 1.25, 2.6, 0.42)); v = D1.at(T); v['x'] = D1.base['x'] + (v['x'] - D1.base['x']); v['x'] = lerp(-10.3, -6.75, clamp((v['x'] + 10.3) / 13.85)); v.update(talk('02', T, 0.75, 1.1)); DA.pose(v, T); DA.fc.draw(v, T); moustache(DA, 0.35 + 0.5 * say('02', T)); hold(DA, 'R', PL, rx=math.pi - 0.25)
    if T < 1.32: DA.root.location = (0, -900, 0)                                         # behind the shut door: nothing may poke through the wall
    k = eio(t / d); b = bump(t, 0.16) + 0.7 * bump(T - 1.43, 0.14); p = (lerp(0.4, -1.2, k), lerp(-3.7, -3.4, k), lerp(1.7, 2.3, k)); k3 = eio(seg(T, 1.75, 2.45)); shoot(p, (-6.95, -2.55 + 0.40 * k3, lerp(3.7, 4.35, k) + 0.34 * k3), lerp(23, 25, k) + 4.6 * k3, 0.022 * b, roll=lerp(0.07, 0.02, k), T=T); RG.set((-6.8, -2.55, 4.4), p, key=210, rim=650, fill=70, side=-1, rc=(1.0, 0.78, 0.5)); FACING.append(('dad', DA, p))
def s2(T, t, d):
    door(168); v = D2.at(T); DA.pose(v, T); DA.fc.draw(dict(w=0.6), T); hold(DA, 'R', PL, rx=math.pi - 0.25); m = M2.at(T); TM.pose(m, T)
    k = eio(seg(T, E('tilt_up'), 3.66)); k2 = eio(seg(T, 3.50, 4.10)); p = (-2.7, lerp(-1.6, -7.6, k), lerp(0.85, 4.8, k)); l = (lerp(-3.25, -4.35, k) - 1.35 * k2, lerp(2.3, 2.2, k), lerp(0.42, 5.9, k) + 0.30 * k2); shoot(p, l, lerp(33, 28, k) + 2.0 * k2, 0.004, roll=lerp(0.0, 0.03, k), T=T); RG.set((-3.5, 0.4, lerp(1.2, 7.6, k)), p, key=lerp(170, 420, k), rim=1000, fill=150, side=1)
def s3(T, t, d):
    door(168); v = D3.at(T); v.update(talk('03', T, 0.35, 0.55)); DA.pose(v, T); DA.fc.draw(v, T); dr = TN._spring(T - E('droop'), 2.4, 0.4); moustache(DA, lerp(0.7, -1.0, clamp(dr, 0, 1.15))); hold(DA, 'R', PL, rx=math.pi - 0.2 + 1.5 * clamp(dr, 0, 1.2))
    k = eio(t / d); p = (lerp(-2.35, -2.75, k), lerp(0.75, 0.15, k), 5.2); shoot(p, (-4.85, -2.85, 4.62), lerp(36, 41, k), T=T, f=0.55, on=Vector((-4.5, -2.35, 4.7))); RG.set((-4.85, -2.85, 4.8), p, key=190, rim=650, fill=80, side=1, rc=(1.0, 0.78, 0.5)); FACING.append(('dad', DA, p))
def bed_cam(xc, k=0.0, back=0.0): return (xc + 0.05, -4.25 - back + 0.35 * k, 4.75), (xc, 5.0, 4.72), 36.5
def s4(T, t, d):
    li = 1.0 - eout(seg(t, 0.0, 0.20)); a, b_ = clamp(TN._spring(T - 5.27, 2.6, .5), 0, 1.2), clamp(TN._spring(T - 5.30, 2.6, .5), 0, 1.2); BL.set([(XN, 1.72 * a, 0.88), (XD, 1.80 * b_, 0.98)], T=T, shake=1.0, lift=li)
    in_bed(N, N4, T, XN, 0.40); v = in_bed(DA, D4, T, XD, 0.50, extra=talk('04', T, 0.22, 0.6)); moustache(DA, -0.8 + 0.4 * say('04', T)); PL.location = (3.72, 4.9, BL.edge_z(3.72) - 0.9); PL.rotation_euler = (0.0, 0.12 + 0.03 * math.sin(T * 60), 0)
    m = M4.at(T); tm_beside(dict(gx=m['gx'], lid=m['lid'], jaw=m['jaw']), T, up=m['z'], dx=m['x'] - 0.12, tilt=m['ht']); k = eio(t / d); p, l, L_ = bed_cam(0.98, k); shoot(p, l, L_ + 1.5 * k, 0.012 * bump(t, 0.12), T=T); RG.set((1.0, 4.9, 4.2), p, key=200, rim=520, fill=110, side=1); FACING.append(('noob', N, p)); FACING.append(('dad', DA, p))
def s5(T, t, d):
    e = 0.12 * bump(T - 6.88, 0.3) if T > 6.86 else 0; hook_set(T, e - 0.1); in_bed(N, N5, T, XN, 0.66 - e); b = bump(T - 6.87, 0.6) if T >= 6.87 else 0.0; k = eout(seg(T, 6.86, 7.2)); p = (0.80, lerp(0.2, 0.9, k), 4.35); shoot(p, (XN, 5.05, 4.72 + 0.1 * k), lerp(40, 38, k), 0.034 * b + 0.006, roll=0.05 * math.sin(T * 40) * b, T=T); RG.set((XN, 5.0, 4.5), p, key=170, rim=500, fill=90, side=1); FACING.append(('noob', N, p))
def s6(T, t, d):
    door(lerp(4, 168, eio(seg(T, 7.92, 8.52)))); v = MF.at(T); tap = max([math.exp(-((T - E('slipper_taps', q) + 0.05) / 0.035) ** 2) for q in range(3)] + [0]); w = clamp(seg(T, 9.02, 9.12)); up_ = 0.5 * w * (0.5 + 0.5 * math.cos((T - E('slipper_taps')) * 2 * math.pi / 0.16)) if T > 9.04 else 0.0
    v['fR'] = -up_ + (0.25 * math.sin(clamp((T - 8.56) / 0.26) * math.pi)); v['fL'] = 0.25 * math.sin(clamp((T - 8.18) / 0.26) * math.pi); MO.pose(v, T); MO.fc.draw(dict(w=0.8, lu=0.3, lt=-0.8, bt=-1.0, mc=-0.6), T)
    H['prints'][3].location = (-5.75, -3.15, PR[3].z); H['prints'][4].location = (-4.6, -2.2, PR[4].z); k = eio(t / d); p = (lerp(-3.7, -4.05, k), lerp(-5.4, -5.0, k), lerp(0.85, 0.72, k)); shoot(p, (lerp(-7.7, -6.80, k), lerp(-2.6, -2.85, k), lerp(1.0, 0.50, k)), lerp(33, 40, k), 0.003, T=T); RG.set((-6.6, -2.9, 0.5), p, key=300, rim=520, fill=170, kc=(1.0, 0.92, 0.82), side=1, rc=(1.0, 0.78, 0.5))
def s7a(T, t, d):
    door(168); H['prints'][3].location = (-4.55, -3.35, PR[3].z); v = M7.at(T); v.update(talk('06', T, 0.5, 0.85)); MO.pose(v, T); MO.fc.draw(v, T); k = eio(t / d); p = (lerp(-3.2, -3.75, k), lerp(-3.8, -3.55, k), lerp(1.7, 2.3, k)); shoot(p, (-6.55, -2.5, 4.45), lerp(29, 36, k), T=T, f=0.55, on=Vector((-5.95, -2.72, 4.6)))
    RG.set((-6.55, -2.5, 4.7), p, key=lerp(110, 190, k), rim=820, fill=50, side=1, up=-0.5, rc=(1.0, 0.74, 0.45), kc=(1.0, 0.72, 0.62)); FACING.append(('mom', MO, p))
def s7b(T, t, d):
    m = dict(TM.B0, x=-3.2, y=2.7, ry=yaw_to(-1.4, -5.6), bend=0.2, mid=0.3, hp=40, hs=1.3); TM.pose(m, T); k = eio(seg(T, 11.08, 11.40)); lift = math.sin(k * math.pi)
    TM.rot('thigh.L', ((1, 0, 0), 20 * k), ((0, 1, 0), -21 * k)); TM.rot('shin.L', ((1, 0, 0), 10 * k + 26 * lift)); FT[0].rotation_euler = (math.radians(-26 * k - 10 * lift), math.radians(20 * k), -0.45 * k); TM.rot('thigh.R', ((1, 0, 0), 0)); tw = 0.10 * math.sin(clamp((T - 11.45) / 0.3) * math.pi * 3); FT[1].rotation_euler = (0, 0, tw)
    R2 = Matrix.Rotation(m['ry'], 3, 'Z'); q = Vector((m['x'], m['y'], 0)) + R2 @ Vector((-0.50 * 1.55, -0.45, 0)); H['prints'][4].location = (q.x, q.y, PR[4].z) if k > 0.12 else (0, -900, 0)
    p = (lerp(-4.6, -4.35, t / d), lerp(-2.0, -1.75, t / d), 1.0); shoot(p, (-3.3, 2.4, 0.62), 40, T=T); RG.set((-3.3, 1.4, 0.5), p, key=330, rim=520, fill=170, side=-1, kc=(1.0, 0.92, 0.82))
def s7c(T, t, d):
    door(168); v = M7C.at(T); v.update(talk('06', T, 0.55, 0.9)); MO.pose(v, T); MO.fc.draw(v, T); k = eio(t / d); p = (lerp(-3.85, -4.25, k), lerp(-3.5, -3.35, k), lerp(4.1, 4.3, k)); shoot(p, (-6.55, -2.5, 4.72), lerp(38, 50, k), 0.004, roll=lerp(0.0, 0.05, k), T=T, f=0.7, on=Vector((-5.95, -2.72, 4.6))); RG.set((-6.55, -2.5, 4.7), p, key=170, rim=820, fill=50, side=1, up=-0.5, rc=(1.0, 0.74, 0.45), kc=(1.0, 0.70, 0.60)); FACING.append(('mom', MO, p))
HC = [None]
def s8(T, t, d):
    if HC[0] is None:
        TM.pose(M8.at(13.45), 13.45); bpy.context.view_layer.update(); HC[0] = TM.o['eyeball.L'].matrix_world.translation.lerp(TM.o['eyeball.R'].matrix_world.translation, 0.5)
    m = M8.at(T); TM.pose(m, T); h0 = HC[0]; k = eout(seg(t, 0, 0.20)); p = h0 + Vector((-1.7, -5.6, -1.9)); h1 = TM.o['eyeball.L'].matrix_world.translation.lerp(TM.o['eyeball.R'].matrix_world.translation, 0.5) if not bpy.context.view_layer.update() else h0; shoot(p, h0 + (h1 - h0) * 0.45 + Vector((0.05, 0, lerp(-1.6, -0.75, k))), lerp(20, 45, k), 0.02 * bump(t, 0.12) + 0.02 * bump(T - E('jaw_clack'), 0.1), T=T); RG.set(h0 + Vector((0, -0.3, -0.7)), p, key=240, rim=760, fill=130, side=1)
def bed3(T, sh=1.0, li=0.0, dive=0.0):
    g = [clamp(TN._spring(T - a, 2.6, .5), 0, 1.2) for a in (14.02, 14.04, 14.06)]; BL.set([(XN, 1.72 * g[0], 0.86), (XD, 1.80 * g[1] * (1 - 0.45 * dive), 0.90), (XM, 1.86 * g[2] * (1 - 0.40 * dive), 1.0)], T=T, shake=sh, lift=li)
def s9(T, t, d):
    bed3(T, li=1.0 - eout(seg(t, 0, 0.20))); in_bed(N, N9, T, XN, 0.40); in_bed(DA, D9, T, XD, 0.50); moustache(DA, -0.9); three(T); k = eio(seg(T, 14.18, 14.62)); p1, l1, L1 = bed_cam(2.40, 0.0, back=0.10); p0 = (2.6, -8.3, 4.5); shoot([lerp(a, b, k) for a, b in zip(p0, p1)], [lerp(a, b, k) for a, b in zip((2.5, 3.0, 3.6), l1)], lerp(31, L1, k), 0.012 * bump(t, 0.12), T=T); RG.set((2.40, 4.9, 4.2), p1, key=220, rim=560, fill=120, side=1); FACING.append(('noob', N, p1)); FACING.append(('dad', DA, p1))
def three(T):
    m = M9.at(T); ez = BL.edge_z(XM); a = say('07', T); m.update(x=XM, y=5.25, z=ez - 1.55 * 4.0 - 2.62 + 0.62 + m['z'], jaw=m['jaw'] + 17 * a); TM.pose(m, T); TM.show(('head', 'jaw', 'eyeball', 'eyelid', 'neck'))
    for f in FT: f.location = (0, 0, -900)
    dz = min(0.0, m['z'] - (ez - 1.55 * 4.0 - 2.62 + 0.62))
    for o, x, r, ox in zip(HANDS, (XM - 0.52, XM + 0.60), (0.12, -0.12), (1.55, -1.55)):
        sc = 0.95; o.scale = (sc,) * 3; zt_ = max(BL.edge_z(x - 0.3), BL.edge_z(x), BL.edge_z(x + 0.3)); o.location = (x, 4.72, zt_ + 0.34 + 0.6 * dz + 0.012 * math.sin(T * 70 + x)); o.rotation_euler = (math.radians(-66), 0, r)
    for f, x in zip(FB, (3.05, 4.25)): f.scale = (1.35,) * 3; pull = eio(seg(T, 14.34, 14.52)); f.location = (x, -1.55 + 3.2 * pull, 2.80 - 0.9 * pull) if pull < 0.6 else (0, -900, 0); f.rotation_euler = (math.radians(-82), 0, 0.10 * (1 if x > 4 else -1) + 0.03 * math.sin(T * 55 + x))
    PL.location = (3.25, 5.45, BL.edge_z(3.3) - 0.9); PL.rotation_euler = (0.1, 0.05 + 0.02 * math.sin(T * 60), 0)
def s10(T, t, d):
    dv = eout(seg(T, E('dive'), E('dive') + 0.16)); bed3(T, dive=dv, sh=1.0 - 0.5 * dv); q = seg(T, 16.45, 16.8); off = lerp(0.40, 0.72, eio(q)); z_ = lerp(1.72, 1.52, eio(q))
    BL.set([(XN, z_, lerp(0.86, 0.95, q)), (XD, 1.80 * (1 - 0.5 * dv) * (1 - 0.9 * q), 0.90), (XM, 1.86 * (1 - 0.45 * dv) * (1 - 0.9 * q), 1.0)], T=T, shake=1.0 - 0.5 * q); in_bed(N, N10, T, XN, off); in_bed(DA, D9, T, XD, 0.50); moustache(DA, -0.9); three(T)
    v = M10.at(T); v.update(x=XL - 0.92 + v['x'], y=4.75, z=0.0, ry=0.12); hide_arms(MO); MO.pose(v, T); MO.fc.draw(v, T); k = eio(seg(t, 0.12, 0.44)); p1, l1, L1 = bed_cam(2.40, 0.0, back=0.10); p, l, L_ = C0; shoot([lerp(a, b, k) for a, b in zip(p1, p)], [lerp(a, b, k) for a, b in zip(l1, l)], lerp(L1, L_, k), T=T); RG.set((0.4, 4.9, 4.4), p, key=180, rim=520, fill=90, side=1); FACING.append(('noob', N, p)); FACING.append(('mom', MO, p))

SHOTS = [(CUT[f.__name__], f) for f in (s0, s1, s2, s3, s4, s5, s6, s7a, s7b, s7c, s8, s9, s10)]; FB_ = [round(a * FPS) for a, _ in SHOTS] + [round(END * FPS)]
json.dump({'names': [f.__name__ for _, f in SHOTS], 'fb': FB_, 'end': END}, open(P + '/build/cuts.json', 'w')); LAST = [-1]
def apply(f):
    i = max(j for j in range(len(SHOTS)) if FB_[j] <= f); T = f / FPS
    if LAST[0] != i: park(); LAST[0] = i
    FACING.clear(); SHOTS[i][1](T, T - FB_[i] / FPS, (FB_[i + 1] - FB_[i]) / FPS)
if __name__ == '__main__' and MODE != 'none':
    os.makedirs(P + '/out/st', exist_ok=True)
    if MODE == 'stills':
        sel = [int(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else range(len(SHOTS))
        for i in sel:
            for fr in [float(x) for x in os.environ.get('FR', '0.1,0.5,0.9').split(',')]:
                f = min(FB_[i + 1] - 1, int(FB_[i] + fr * (FB_[i + 1] - FB_[i]))); LAST[0] = -1; t1 = time.time(); fn = f'{P}/out/st/{SHOTS[i][1].__name__}_{f:04d}.jpg'
                if os.path.exists(fn): os.remove(fn)
                render_frames(apply, [f], f'{P}/out/st/{SHOTS[i][1].__name__}')
                for who, ch, tg in FACING:
                    a = ch.neck.matrix_world.to_3x3() @ Vector((0, -1, 0)); dv = Vector(tg) - ch.head.matrix_world.translation; dv.z = 0; a.z = 0; c = a.normalized().dot(dv.normalized()); print(f'FACING {SHOTS[i][1].__name__} f{f} {who} {c:+.2f}' + ('' if c > 0.5 else '  <-- away'), flush=True)
                print('SEC', SHOTS[i][1].__name__, f, round(time.time() - t1, 1), flush=True)
    elif MODE == 'list':                                                                # LIST=12,13,40 OUT=dir: only these frames
        od = os.environ.get('OUT', 'fr'); os.makedirs(f'{P}/out/{od}', exist_ok=True)
        for f in [int(x) for x in os.environ['LIST'].split(',')]:
            if os.path.exists(f'{P}/out/{od}/g_{f:04d}.jpg'): os.remove(f'{P}/out/{od}/g_{f:04d}.jpg')
            render_frames(apply, [f], f'{P}/out/{od}/g')
    else:
        a, b = int(sys.argv[2]), int(sys.argv[3]); SC.frame_start = FB_[a]; SC.frame_end = FB_[b] - 1; studio.APPLY[0] = apply; os.makedirs(P + '/out/fr', exist_ok=True)
        SC.render.use_overwrite = False; SC.render.use_placeholder = True; SC.frame_step = int(os.environ.get('STEP', 1)); rg = os.environ.get('RANGE'); SC.frame_start, SC.frame_end = [int(x) for x in rg.split(',')] if rg else (SC.frame_start, SC.frame_end); od = os.environ.get('OUT', 'fr'); os.makedirs(f'{P}/out/{od}', exist_ok=True); SC.render.filepath = f'{P}/out/{od}/g_'; bpy.ops.render.render(animation=True)
    print('DONE', flush=True)
