# WHEN MOM TAKES OFF HER SLIPPER (Noob W 3.0, p36). A monster made of lost socks ate Mom's favourite sock. The slipper comes for them: through a wall, past a red light, through a steel door, to the Moon. About 27 s, 12 shots, loops.
#   python3 shots.py stills [i,j] | render a b | list | none
import sys, time; sys.path.insert(0, '/home/claude/bl')
from family import *
P = '/home/claude/p36'; MODE = sys.argv[1] if len(sys.argv) > 1 else 'stills'; TL = json.load(open(P + '/build/timeline.json')); EV, CUT, LN = TL['events'], TL['cuts'], TL['lines']; END = TL['end']; INDOOR = False; VL = json.load(open(P + '/build/voices.json'))['lines']
_s = open('/home/claude/p29/shots.py').read(); W_, H_ = 720, 1280; t0 = time.time(); PI_ = math.pi
SC = reset_scene((W_, H_), int(os.environ.get('SPP', 4))); exec(_s[_s.index("SC.render.resolution_percentage"):_s.index("import bedroom; H = ")]); SC.cycles.max_bounces = 4
import bigtown as BT, walkers as WK, face3d as F3, furry as FU, breaker as BR, socks as SO, kitchen as KI, moon as MN, gadgets as GA; from walkers import Dust
H = BT.build(); m = H['m']
import townprops as TP; TP.dress(H); TL2 = TP.traffic_light(H, -7.58, 23.0, math.pi); tpm = TP.mats(H)
import townsfolk as TF; GR = TF.people('granny'); GR = GR['granny'] if isinstance(GR, dict) else GR
N = Kid('noob', TN.NOOB, 0.8); MO = make_mom(); [F3.upgrade(k_) for k_ in (N, MO, GR)]; M = SO.Socko(1.0); SL = SO.Slipper(1.0, 11000); KH = KI.build((0, -400, 0)); MH = MN.build((0, 1400, 0)); WA = GA.Washer(); PH = GA.Phone(.92); DU = Dust(110); _d = DU.o[0].data.materials[0].node_tree.nodes['Principled BSDF']; _d.inputs['Alpha'].default_value = .50; _d.inputs['Base Color'].default_value = (.95, .92, .88, 1); _d.inputs['Emission Strength'].default_value = .22
KI.score(KH, 4, 0)
# ---- the wall at the end of the street: two holes in it, one has headphones
BW = BR.wall('bw', 22.4, 9.8, .55, seed=3); WY = 40.0; BW.place((0, WY, 0)); HOL = []
for i, c in enumerate(BW.c):
    x, z = c[0] - .2, c[2]; a = (abs(x) < .95 and z < 2.9) or (abs(x) < .78 and z < 4.35) or (abs(x) < 1.6 and 1.5 < z < 2.8) or (abs(abs(x) - .95) < .30 and 3.2 < z < 4.0); x = c[0] - 4.4; b = (abs(x) < 1.35 and 1.6 < z < 5.9) or (abs(x) < 1.75 and 5.6 < z < 8.0) or (.15 < abs(x) < 1.0 and z < 2.2)
    if a or b: HOL.append(i)
BW.bake(hit=(-2.7, 6.3), dirn=(0, -1, .10), power=19, hole=2.5, secs=2.6, spread=.62); [setattr(BW.o[i], 'hide_render', True) for i in HOL]
# ---- the bunker with the MOM-PROOF door
B_ = (0, -700, 0); BU = empty('bunker', B_); con = noise_mat('#77808f', '#99a2b0', 1.3, .85, 'concrete'); con2 = noise_mat('#5d6472', '#7b8392', 1.1, .85, 'concrete2')
for nm, s_, l_, c_ in (('bk_f', (16, 18, .4), (0, -2, -.2), con2), ('bk_c', (16, 18, .4), (0, -2, 11.2), con2), ('bk_l', (.6, 18, 12), (-7.2, -2, 5.6), con), ('bk_r', (.6, 18, 12), (7.2, -2, 5.6), con), ('bk_b1', (5.2, .9, 12), (-5.15, 5.2, 5.6), con), ('bk_b2', (5.2, .9, 12), (5.15, 5.2, 5.6), con), ('bk_b3', (5.2, .9, 3.2), (0, 5.2, 10.05), con)): obj(nm, box_mesh(*s_), l_, (0, 0, 0), BU, c_)
for sx in (-1, 1): add_ink(rbox('bk_fr', .26, .62, 0, 8.7, .05, mat('#3c4450', .45, .5, 0, .5), BU, loc=(sx * 2.66, 5.0, 0), e=8, ink=0), .02)
add_ink(rbox('bk_fr', 2.95, .62, 8.45, 8.95, .05, mat('#3c4450', .45, .5, 0, .5), BU, loc=(0, 5.0, 0), e=8, ink=0), .02); [obj('bk_p', cyl_mesh(.22, 17, 18, .02), (sx * 6.5, -2, z), (PI_ / 2, 0, 0), BU, mat(c, .4, .6, 0, .6)) for sx, z, c in ((-1, 9.4, '#b0593c'), (-1, 8.6, '#7f8aa0'), (1, 9.2, '#7f8aa0'))]
VA = GA.vault(5.1, 8.5); VA.place((0, B_[1] + 5.0, 0)); VA.bake(hit=(0, 3.6), dirn=(0, -1, .34), power=17, hole=3.3, secs=2.4, spread=.75, loose=1.6)
bk_out = obj('bk_out', box_mesh(20, .2, 20), (0, 17, 5), (0, 0, 0), BU, mat('#ffd9a8', .9, 0, 4.0)); obj('bk_of', box_mesh(20, 14, .4), (0, 12, -.2), (0, 0, 0), BU, con2); LB = [light('AREA', (0, B_[1] - 3, 10.2), 0, size=3.0, name='bk_lamp'), light('AREA', (0, B_[1] + 9, 6.0), 0, size=4.0, name='bk_ray'), light('AREA', (0, B_[1] - 9, 8.0), 0, size=5.0, name='bk_fill')]; LB[0].rotation_euler = (0, 0, 0); LB[1].rotation_euler = (Vector((0, B_[1] - 2, 1.5)) - LB[1].location).to_track_quat('-Z', 'Y').to_euler(); LB[2].rotation_euler = (math.radians(62), 0, 0); LB[0].data.color = (1, .92, .78); LB[1].data.color = (1, .72, .45); LB[2].data.color = (.75, .85, 1)
RAY = []
for i in range(7): a_ = (i - 3) * .17; me_ = D.meshes.new('ray'); me_.from_pydata([(-.5, 0, 0), (.5, 0, 0), (1.5, -13, 1.8), (-1.5, -13, 1.8)], [], [(0, 1, 2, 3)]); me_.materials.append(mat('#ffd9a0', .9, 0, 1.6, 0, .07)); o_ = obj('ray', me_, (0, 5.5, 3.6), (0, a_ * 2.6, a_), BU); RAY.append((o_, a_))
# ---- helmets, crumbs, a drop of slime, trail behind the slipper, smoke behind the rocket
HN = MN.helmet(N.neck, 1.22, (0, 0, .62)); HM = MN.helmet(M.head, 2.55, (0, .10, .55)); CRB = []; _r = random.Random(6)
for i in range(11): a = _r.uniform(-.55, .55); z = .30 + _r.uniform(-.10, .16); CRB.append(obj('crumb', sphere_mesh(_r.uniform(.020, .045), 8), (.655 * math.sin(a), -.655 * math.cos(a), z), (0, 0, 0), N.neck, mat('#a9672f', .85)))
ck = obj('cookie', cyl_mesh(.25, .07, 28, .02), (.40, -.60, .40), (PI_ / 2 - .3, .2, .55), N.neck, mat('#c98d4a', .85)); CRB.append(ck); [CRB.append(obj('choc', sphere_mesh(.035, 8), (.40 + .13 * math.cos(q), -.64 - .05 * math.sin(q), .40 + .13 * math.sin(q)), (0, 0, 0), N.neck, mat('#4a2412', .6))) for q in (0.5, 1.9, 3.3, 5.0)]
TR = empty('trail', (0, -900, 0)); [obj('tr', cyl_mesh(r_, L_, 14, 0), (x_, .9 + L_ / 2, z_), (PI_ / 2, 0, 0), TR, mat(c_, .9, 0, 1.0, 0, al)) for x_, z_, r_, L_, c_, al in ((-.38, .16, .07, 5.5, '#ffd1e6', .30), (.36, .20, .06, 4.2, '#ffffff', .30), (0, .50, .09, 7.0, '#ff9cc8', .26), (.12, .05, .05, 3.0, '#ffffff', .32))]
SMK = [obj('smk', sphere_mesh(1, 18), (0, -900, 0), (0, 0, 0), None, mat('#f2ece6', .95, .05, .16)) for _ in range(120)]; SMR = [[_r.uniform(-1, 1) for _ in range(4)] for _ in SMK]
GL = empty('glint', (0, -900, 0)); [obj('gl', D.meshes.new('gl') if False else sphere_mesh(1, 12), (0, 0, 0), (0, 0, r_), GL, mat('#ffffff', .4, 0, 7.0), scale=(k_, .02, w_)) for r_, k_, w_ in ((0, .95, .045), (0, .045, .95), (0, .16, .16))]
# ---- Mom's feet in the kitchen: a sock with hearts on one, nothing on the other, and two soft slippers
SLF = {q: SO.Slipper(.80, 7000) for q in 'LR'}; OLDS = [o for o in D.objects if o.name.startswith(('mom_sl', 'mom_pom'))]; FT = {}
for q in 'LR':
    e = empty('mfoot' + q, (0, -900, 0)); FT[q] = e; Z = [[(w * math.cos(a), y, .22 + h * math.sin(a)) for a in np.linspace(0, 2 * PI_, 26, endpoint=False)] for y, w, h in ((.44, .10, .10), (.40, .24, .19), (.22, .33, .26), (-.1, .36, .25), (-.45, .37, .21), (-.72, .32, .17), (-.86, .20, .11), (-.90, .05, .03))]
    if q == 'L': SO.rings('mf_sock', Z, M.preym, e, ink=.018); SO.rings('mf_leg', [[(.30 * math.cos(a), .16 + .30 * math.sin(a), z) for a in np.linspace(0, 2 * PI_, 26, endpoint=False)] for z in (.2, .9, 1.3)], M.preym, e, ink=.018)
    else: sk_ = mat('#f3c3a1', .55, .35); SO.rings('mf_bare', Z[:-1], sk_, e, ink=.018, cap=True); [add_ink(obj('mf_toe', sphere_mesh(r_, 16), (x_, y_, .17), (0, 0, 0), e, sk_), .012) for x_, y_, r_ in ((-.24, -.86, .135), (-.05, -.93, .105), (.09, -.91, .095), (.20, -.86, .088), (.29, -.78, .080))]
RG = TN.Rig(); cam = make_cam(); cam.data.clip_end = 3000; RG.only([o for c in (N, MO, GR) for o in c.root.children_recursive] + M.all + list(SL.root.children_recursive) + [q for s_ in SLF.values() for q in s_.root.children_recursive] + [q for e in FT.values() for q in e.children] + list(PH.e.children_recursive) + list(WA.e.children_recursive)); RG.key.data.size = 3.0
CARS0 = [(c, c.matrix_world.copy()) for c in H['cars']]; HP = N.hp
for m_ in D.materials:
    try: m_.cycles.emission_sampling = 'NONE'
    except Exception: pass
print('built', round(time.time() - t0, 1), 'objects', len(D.objects), flush=True)
exec(_s[_s.index("ENV = {}\n"):_s.index("def yaw_to")]); FACING = []; B0 = dict(TN.BODY0); B0.update(TN.Face.D0); yaw_to = lambda dx, dy: math.atan2(dx, -dy); bump = lambda t, d=.35: math.exp(-t / d) if t >= 0 else 0.0
def seg(t, a, b): return clamp((t - a) / max(1e-6, b - a))
def eio(u): u = clamp(u); return u * u * (3 - 2 * u)
def eout(u): u = clamp(u); return 1 - (1 - u) ** 3
def shoot(p, look, lens, sh=0.0, roll=0.0, T=0.0): DU.near(p, 3.4); cam_set(cam, Vector(p), Vector(look), lens, roll=roll, shake=sh, t=T)
def light_(tg, p, key=260, rim=500, fill=120, side=1, **k):
    tg, p = Vector(tg), Vector(p); RG.set(tuple(tg), tuple(tg + (p - tg).normalized() * min(8.0, (p - tg).length)), key=key, rim=rim, fill=fill, side=side, **k)
def kid(ch, T, v, ex=None): q = {**B0, **v}; q.update(ex or {}); ch.T = T; ch.pose(q, T); ch.fc.draw(q, T); return q
def tk(k, T, mx=.9, mw=1.05): return talk(k, T, mx, mw)
def loud(k, T): return say(k, T)
def blinks(T, *ts): return max([math.exp(-((T - q) / .045) ** 2) for q in ts] + [0])
def wd(k, i): return LN[k] + VL[k]['words'][i]['start']
def outside(on, mood='day'):
    BT.mood(H, mood); H['sky'][1].inputs['Strength'].default_value *= 1.0 if on else 0.0
    if not on: H['sun'].data.energy = 0
def lamps36(red):
    """the street light for the slipper"""
    for k, on in (('p_lr', red), ('p_la', 0), ('p_lg', 1 - red)): tpm[k].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .02 + 2.6 * on; tpm[k].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*[c_ * (1.0 if on else .10) for c_ in lin({'p_lr': '#ff2a20', 'p_la': '#ffb22e', 'p_lg': '#2cf06a'}[k])], 1)
EM0 = {k: tpm[k].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value for k in ('p_lr', 'p_la', 'p_lg')}
def park():
    for ch in (N, MO, GR): ch.root.parent = None; ch.root.matrix_parent_inverse = Matrix(); ch.root.location = (0, -900, 0); ch.free()
    M.root.parent = None; M.root.matrix_parent_inverse = Matrix(); M.park(); M.s = 1.0; SL.park(); WA.park(); PH.park(); [s_.park() for s_ in SLF.values()]; [setattr(e, 'location', (0, -900, 0)) for e in FT.values()]; DU.off(); RG.off(); TR.location = GL.location = (0, -900, 0); BW.set(-1); VA.set(-1); N.fc.mdy = 0.0
    for o in HN + HM + CRB: o.hide_render = True
    for o in SMK: o.location = (0, -900, 0)
    for o in OLDS: o.hide_render = False
    for c, M_ in CARS0: c.matrix_world = M_
    outside(True); KI.lights(KH, 0); MN.lights(MH, 0); [setattr(l_.data, 'energy', 0) for l_ in LB]; [setattr(o, 'hide_render', True) for o, _ in RAY]; [setattr(tpm[k].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'], 'default_value', q) for k, q in EM0.items()]; bpy.context.view_layer.update()
def nocars(): [setattr(c, 'location', (0, -900, 0)) for c, _ in CARS0]
def slip(p, d=(0, -1, 0), T=0.0, sc=1.35, roll=0.0, pitch=0.0, trail=0.0, wind=None, flap=1.0):
    """the slipper flies towards d, toe first"""
    d = Vector(d).normalized(); rz = math.atan2(d.x, -d.y); rx = -math.asin(clamp(d.z, -1, 1)) + pitch + .10 * flap * math.sin(T * 23); SL.pose(p, (rx, roll + .12 * flap * math.sin(T * 17), rz), T, tuple(-d * (2.2 * flap)) if wind is None else wind, sc)
    if trail > .02: TR.location = p; TR.rotation_euler = (rx, roll, rz); TR.scale = (sc, sc * trail, sc)
def nrun(T, sp=1.0, arms=2.5, lean=.30, ph=0.0):
    a = T * 15.5 * sp + ph; s_ = math.sin(a); return dict(z=.30 * abs(math.cos(a)), lean=lean, lL=1.15 * s_, lR=-1.15 * s_, kL=.85 * max(0, -s_) + .15, kR=.85 * max(0, s_) + .15, aL=arms + .45 * math.sin(a + .6), aR=arms - .45 * math.sin(a + .6), sL=.35, sR=.35, eL=.5, eR=.5, side=.05 * s_)
def srun(T, sp=1.0, ph=0.0, lean=.26):
    """he runs like wet laundry"""
    a = T * 12.4 * sp + ph; s_, c_ = math.sin(a), math.cos(a); return dict(hop=.42 * abs(c_), lean=lean, side=.07 * s_, lL=1.05 * s_, lR=-1.05 * s_, kL=1.25 * max(0, -s_ * .6 + .5 * c_) + .1, kR=1.25 * max(0, s_ * .6 - .5 * c_) + .1, aL=1.9 + .7 * s_, aR=1.9 - .7 * s_, sL=.95, sR=.95, eL=.6, eR=.6, hr=.10 * s_, hp=.06 * abs(c_), tw=.55 * s_, tb=.55)
def smoke(P_, T, life=1.3, gr=1.5, r0=.55):
    """P_(t) = where the fire was; one puff every 1/90 s"""
    n = len(SMK); k0 = int(T * 90)
    for i, o in enumerate(SMK):
        k = k0 - i; t1 = k / 90; u = (T - t1) / life; p = P_(t1) if u < 1 else None
        if p is None: o.location = (0, -900, 0); continue
        a, b, c, d = SMR[k % n]; R = r0 + gr * (1 - (1 - u) ** 2); o.location = Vector(p) + Vector((a, b, c * .6)) * (.45 + 1.7 * u); o.scale = (max(.02, R * (1 - u ** 3) * (.62 + .38 * d)),) * 3
FEAR = dict(w=1.0, es=1.15, pu=.75, by=1.0, bt=.8, mc=-.5, mw=1.15, sweat=1.0)
steps = lambda T, y, x, k=9: [(T - (i + .5) * .20 + (T % .20), x + (.6 if i % 2 else -.6), y(T - (i + .5) * .20 + (T % .20)), .55) for i in range(k)] if False else []
def dusty(T, y, xs, t_from):
    """little clouds where the feet were"""
    ev = []; k1 = int(T / .19)
    for k in range(max(0, k1 - 3), k1 + 1):
        t1 = k * .19
        if t1 >= t_from: ev += [(t1, x + (.5 if k % 2 else -.5), y(t1) + 1.0, 1.15) for x in xs]
    DU.set(ev, T, .46, 6)
# ================================================================ the shots
def s0(T, t, d):
    """HOOK: they run at us, the wall behind them explodes: the slipper"""
    outside(True); nocars(); hit = .30; y = lambda q: 26.5 - 7.2 * (q - CUT['s0']); yn = y(T); u = t - hit; BW.set(u); s_ = loud('01', T); hb = bump(u, .30)
    if u < 0: BW.bulge(.0)
    kid(N, T, {**dict(x=-1.30, y=yn, ry=yaw_to(.06, -1)), **nrun(T), **FEAR, **dict(o=.95 + .25 * math.sin(T * 40), mw=1.35, pp=.35 + .65 * hb, gx=.15, up=.06)}); M.pose({**M.B0, **dict(x=1.30, y=yn + 2.6, ry=yaw_to(-.06, -1)), **srun(T), **dict(o=.72 + .14 * math.sin(T * 38), hp=.10, lid=0, pu=.7, pp=.25 + .75 * hb, gy=.0, tg=0, pr=1.0)}, T)
    py = WY + 1.2 - (u + .06) * 15.6; slip((-2.7 + .8 * eio(u / 1.4) + .3 * math.sin(T * 6), py, 6.3 - .5 * eio(u / 1.4) + .2 * math.sin(T * 9)), (.05, -1, -.12), T, 1.9, trail=eout(u / .3) if u > 0 else 0); dusty(T, y, (-1.30, 1.30), CUT['s0'])
    k = t / d; p = (lerp(.35, -.25, k), yn - lerp(7.3, 6.5, k), lerp(5.0, 5.6, k)); shoot(p, (lerp(-.10, -.05, k), yn + 2.0, lerp(4.45, 4.35, k)), lerp(22, 23, k), .07 + .34 * hb, roll=lerp(-.05, .05, k), T=T); light_((0, yn, 3.6), p, key=300, rim=700, fill=170, side=1); FACING.append(('noob', N, p))
def s1(T, t, d):
    """What did you DO?! - I ate... her favorite sock."""
    outside(True); nocars(); BW.set(9); y = lambda q: 24.0 - 6.0 * (q - CUT['s1']); yn = y(T); a, b = loud('02', T), loud('03', T); e3 = LN['03'] - CUT['s1']; lk = eio(seg(t, .0, .10)) * (1 - eio(seg(t, e3 + .9, e3 + 1.2))); sh = eio(seg(t, e3 + .5, e3 + .75))
    kid(N, T, {**dict(x=1.0, y=yn - .6, ry=yaw_to(.10, -1)), **nrun(T, arms=1.5, lean=.22), **FEAR, **dict(yaw=.62 * lk, gx=.45 * lk, up=.16 * lk, by=lerp(-.4, 1.0, sh), bt=lerp(-.9, .8, sh), pp=.0 + .9 * bump(t - e3 - 1.18, .35) * (t > e3 + 1.18), o=.25 + .6 * sh, mw=1.1)}, tk('02', T, 1.0, 1.25)); g_ = eio(seg(t, e3 - .1, e3 + .1))
    M.pose({**M.B0, **dict(x=-2.75, y=yn + .9, ry=yaw_to(.12, -1)), **srun(T, lean=.20), **dict(aL=.70 + .55 * math.sin(T * 12.4), aR=.50 - .45 * math.sin(T * 12.4), eL=.55, eR=.50, sL=.60, sR=.24, o=.22 + .80 * b, lid=lerp(.0, .28, g_), low=.15 * g_, gx=lerp(.2, .75, g_), gy=lerp(0, .45, g_), hy=.42 * g_, hp=.10 * g_, pu=lerp(.7, 1.05, g_), tg=0, pr=1.0)}, T)
    dy = lerp(14, 6.5, eio(t / d)); slip((-1.0 + .8 * math.sin(T * 2.6), yn + dy, 5.3 + .8 * math.sin(T * 3.7)), (-math.cos(T * 2.6) * .35, -1, .15 * math.cos(T * 3.7)), T, 1.9, roll=.5 * math.cos(T * 2.6), trail=.9); dusty(T, y, (1.0, -2.75), CUT['s1'])
    k = eio(t / d); p = (lerp(4.9, 3.6, k), yn - lerp(6.6, 6.9, k), lerp(2.5, 3.0, k)); shoot(p, (lerp(-1.45, -1.65, k), yn + 1.4, lerp(4.2, 4.35, k)), lerp(23.5, 25, k), .06, roll=lerp(.03, -.03, k) + .012 * math.sin(T * 12), T=T); light_((-.6, yn, 3.8), p, key=280, rim=650, fill=170, side=-1); FACING.append(('noob', N, p))
def s2(T, t, d):
    """a red light. The slipper waits. Granny crosses the street"""
    outside(True); nocars(); BW.set(9); g = 1.28; lamps36(1 if t < g else 0); go = seg(t, g + .10, d); brk = 1 - eout(seg(t, 0, .28)); sqz = eio(seg(t, g, g + .12)) * (1 - seg(t, g + .12, g + .16)); y = 27.0 + 7.5 * brk ** 2 + .9 * sqz - 46 * go ** 2; tap = abs(math.sin(t * 9.5)) * (.35 < t < g)
    slip((-2.35, y, 2.15 + .06 * math.sin(T * 5)), (0, -1, 0), T, 1.55, pitch=-.55 * brk + .20 * tap - .25 * sqz, trail=1.4 * go, flap=.35 + go, wind=(0, 2.4 * brk + 3 * go, 0))
    w = seg(t, g + .22, g + .62); gx = lerp(-1.7, 2.3, seg(t, -.1, 1.9)); a = T * 7.5; q = dict(x=gx, y=18.8, ry=lerp(yaw_to(1, .25), yaw_to(1, .25) + 2 * PI_, eio(w)) if w > 0 else yaw_to(1, .25), lean=.22, z=.06 * abs(math.cos(a)), lL=.42 * math.sin(a), lR=-.42 * math.sin(a), aL=.35 - .3 * math.sin(a), aR=.75, eR=.9, w=.8, es=1.0, mc=.9, mw=.9, by=.3, yaw=.55 * eio(seg(t, .45, .65)) * (1 - w), lu=.18); kid(GR, T, q, dict(aL=2.4, aR=2.4, o=.8, w=1.1, pu=.7) if .1 < w < 1 else None)
    k = eio(t / d); p = (lerp(-.2, -.6, k), lerp(35.6, 34.4, k), lerp(3.9, 3.7, k)); shoot(p, (lerp(-1.5, -1.45, k), 20, lerp(4.9, 4.6, k)), lerp(25.5, 27, k), .20 * bump(t - g - .10, .2) * (t > g + .1), roll=lerp(.015, -.02, k), T=T); light_((-1.4, 24, 3), p, key=160, rim=500, fill=130, side=1)
def bunker(k, ray=0.0): outside(False); LB[0].data.energy = 620 * k; LB[1].data.energy = 9000 * ray; LB[2].data.energy = 260 * k; [setattr(o, 'hide_render', ray < .02) for o, _ in RAY]; bk_out.hide_render = False
def s3(T, t, d):
    """It can't get in here. ... knock knock ... BOOM"""
    y0 = B_[1]; e4 = LN['04'] - CUT['s3']; kn = 2.02; bm = 2.62; u = t - bm; s_ = loud('04', T); kk = max(math.exp(-((t - kn) / .035) ** 2), math.exp(-((t - kn - .17) / .035) ** 2)); bunker(1.0 - .4 * (u > 0), ray=1.0 if u > 0 else 0); hb = bump(u, .32)
    if u > 0: VA.set(u)
    else: VA.bulge(.05 * kk + 1.0 * eio(seg(t, bm - .20, bm)) ** 2)
    pf = 1 - eio(seg(t, .30, .55)); pr = eio(seg(t, e4 - .05, e4 + .15)) * (1 - eio(seg(t, kn, kn + .10))); fz = eio(seg(t, kn + .02, kn + .14)); j = eout(seg(u, 0, .22)) if u > 0 else 0; br = .10 * math.sin(T * 13) * (1 - .8 * fz)
    kid(N, T, {**dict(x=lerp(-2.15, -2.95, j), y=y0 - .6, z=1.35 * math.sin(PI_ * clamp(u / .55)) if u > 0 else 0, ry=yaw_to(.10, -1), lean=lerp(.24 * pf, -.10, pr) + br * .3 - .25 * j, sq=.03 * br, w=lerp(.80, 1.1, max(fz, j)), es=1.12, by=lerp(.4, 1.0, fz), bt=lerp(.5 * pf, .9, fz), mc=lerp(.75, -.6, fz), mw=1.0, pu=lerp(1.0, .6, fz), lt=.35 * pr, gx=.85 * fz * (1 - j), o=.22 * pf + .10 * abs(br) * 5 * pf, aL=lerp(.35, 2.7, j), aR=lerp(lerp(.35, 2.2, pr), 2.7, j), sL=.25 + .3 * j, sR=.20 + .3 * j, eR=.9 * pr, eL=.4, sweat=.8, tr=.6 * fz, pp=.95 * j)}, tk('04', T, .85, 1.1) if not j else dict(o=1.1, mw=1.3))
    M.pose({**M.B0, **dict(x=lerp(2.15, 2.40, j), y=y0 + .9, ry=yaw_to(-.10, -1), hop=.9 * math.sin(PI_ * clamp(u / .6)) if u > 0 else 0, lean=.10 * pf, sq=.05 * br, o=.12 + .20 * pf * (.5 + .5 * math.sin(T * 13)) + .95 * j, lid=lerp(.30, .0, fz), low=.2 * (1 - fz), gx=-.85 * fz * (1 - j) + .0, gy=.2 * pr, hp=.10 * math.sin(t * 9) * pr, aL=lerp(.3, 2.4, j), aR=lerp(.3, 2.4, j), sL=lerp(.28, .95, j), sR=lerp(.28, .95, j), pp=.95 * j, pu=lerp(1, .65, fz), tg=0, pr=1.0, tr=.7 * fz, tb=.35 * j)}, T)
    if u > -.02: slip((0, y0 + lerp(6.2, 3.6, eout(u / .5)), 3.9 + .12 * math.sin(T * 8)), (0, -1, 0), T, 1.75, pitch=.10, trail=.0, wind=(0, 2.5 * hb, 0))
    k = eio(t / d); p = (lerp(-.3, .25, k), y0 - lerp(9.9, 8.6, k) - 1.5 * j, lerp(2.9, 2.7, k)); shoot(p, (lerp(.10, .0, k), y0 + 1.2, lerp(4.3, 4.45, k)), lerp(24, 25.5, k), .03 * kk + .36 * hb * (u > 0), roll=lerp(.02, -.02, k) + .05 * j, T=T); light_((0, y0, 3.8), p, key=300, rim=500 + 900 * (u > 0), fill=130, side=-1); FACING.append(('noob', N, p))
def rocket(t): z = 5 + 13 * t + 26 * t * t; return Vector((.6 + 1.0 * math.sin(t * 5), 12.0, z))
def s4(T, t, d):
    """a washing machine flies to the Moon"""
    outside(True); nocars(); BW.set(9); q = rocket(t); WA.set(q, (.08 * math.sin(t * 9), .10 * math.sin(t * 6), .10), 1.0, T, spin=t * 7.5); WA.lamp.data.energy = 160; c0 = CUT['s4']; smoke(lambda q1: rocket(q1 - c0) + Vector((0, 0, -3.6)) if q1 >= c0 - .5 else None, T)
    N.root.parent = WA.drum; M.root.parent = WA.drum; kid(N, T, dict(x=-.62, y=.15, z=-1.35, s=.52, w=1.1, es=1.12, pu=.6, by=1.0, bt=.8, o=.9, mw=1.2, mc=-.4, aL=2.3, aR=2.3)); M.s = .30; M.pose({**M.B0, **dict(x=.62, y=.35, z=-1.95, o=.8, lid=0, pu=.65, tg=0, pr=.6, tw=.8 * math.sin(T * 11))}, T)
    a = t * 9.0; sp = rocket(max(0, t - .30)) + Vector((3.4 * math.cos(a), 3.4 * math.sin(a), -4.2)); dv = rocket(t) - rocket(max(0, t - .04)); slip(sp, (-math.sin(a) * .6, math.cos(a) * .6, 1), T, 1.9, trail=1.2)
    k = t / d; p = (lerp(5.2, 4.2, k), lerp(-3.2, -4.6, k), lerp(2.6, 3.4, k)); shoot(p, tuple(q + Vector((.1, 0, lerp(1.2, -1.0, k)))), lerp(24, 33, k), .16 * (1 - .5 * k), roll=lerp(-.06, .05, k), T=T); light_(tuple(q + Vector((0, -2, 3))), p, key=420, rim=500, fill=200, side=-1)
MX = lambda x, y, z=0: (x, 1400 + y, z)
def moonset(k=1.0): outside(False); MN.lights(MH, k); [setattr(o, 'hide_render', False) for o in HN + HM]; WA.set(MX(5.4, 9.5, .3), (.30, -.42, -.5), 0, 0, spin=.4)
def s5(T, t, d):
    """the Moon. Silence. Nobody can find us here"""
    moonset(); s_ = loud('05', T); e5 = LN['05'] - CUT['s5']; la = 2.50; br = .5 + .5 * math.sin(T * 3.0); dn = eio(seg(t, la + .10, la + .30)); fl = .10 * math.sin(T * 1.7)
    kid(N, T, dict(x=-1.75, y=1400 - .1, z=.05 + .06 * br, ry=yaw_to(.08, -1), w=lerp(.72, 1.05, dn), es=1.06, by=lerp(.35, 1.0, dn), bt=lerp(.3, .6, dn), mc=lerp(.8, -.3, dn), mw=.95, gx=lerp(.12 * math.sin(T * 1.1), .35, dn), gy=lerp(.15, -.95, dn), up=lerp(.06, -.20, dn), yaw=lerp(-.10, .18, dn), aL=.25 + fl, aR=.25 - fl, sL=.40, sR=.14, eL=.4, eR=.3, pu=lerp(1.0, .7, dn)), tk('05', T, .7, 1.0))
    M.pose({**M.B0, **dict(x=1.75, y=1400 + .9, z=.02, hop=.08 * br, ry=yaw_to(-.08, -1), o=lerp(.12, .30, dn), lid=lerp(.32, .0, dn), low=lerp(.25, 0, dn), gx=lerp(-.15, -.35, dn), gy=lerp(.1, .85, dn), hp=lerp(.05 * math.sin(T * 5.5) * (t > e5 + .8), .26, dn), aL=.25 + fl, aR=.35 - fl, sL=.10, sR=.42, tg=0, pr=.9, tw=.20 * math.sin(T * 1.6), pu=lerp(1, .75, dn))}, T)
    u = seg(t, 1.15, la - .28); v = eio(seg(t, la - .28, la)); A, B = Vector(MX(-9.5, 86, 30)), Vector(MX(-.1, -1.9, 3.3)); q = A.lerp(B, u ** 1.15) + Vector((2.4 * math.sin(u * 9) * (1 - u), 0, 2.0 * math.sin(u * 7) * (1 - u))); q = q.lerp(Vector(MX(-.05, -2.6, .06)), v)
    if t > 1.15: slip(q, (.0, -1, 0) if u >= 1 else tuple(B - A), T, 1.15 * (1 + 2.6 * (1 - u)), roll=(1 - u) * 6 * math.sin(u * 4), pitch=-.35 * math.sin(PI_ * v), trail=(1 - v) * 2.2, flap=1 - v, wind=None if v < .9 else (0, 0, 0))
    DU.set([], T); k = eio(t / d); p = MX(lerp(.5, .0, k), -lerp(10.4, 9.0, k), lerp(2.3, 2.6, k)); shoot(p, MX(lerp(-.1, .0, k), 1.0, lerp(4.7, 4.3, k)), lerp(24, 25.5, k), 0, roll=lerp(-.03, .015, k), T=T); light_(MX(0, 0, 3.8), p, key=170, rim=500, fill=60, side=-1); FACING.append(('noob', N, p))
def s6(T, t, d):
    """the slipper rings. Dinner is ready. - Yes, Mom."""
    moonset(); a, b = loud('06', T), loud('07', T); e6, e7 = LN['06'] - CUT['s6'], LN['07'] - CUT['s6']; rg = (t < e6 - .06) and (.04 < t < .28 or .34 < t < .56); sd = eio(seg(t, e6 + .9, e6 + 1.3)); hg = eio(seg(t, e7 + .5, e7 + .95)); st = eio(seg(t, e6, e6 + .12)) * (1 - sd)
    SL.pose(MX(.0, -3.1, .03), (0, 0, PI_ + .12), T, (0, 0, 0), 1.25); PH.set(MX(.03 + (.03 * math.sin(T * 90) if rg else 0), -3.50, .36), (-.12, .06 * math.sin(T * 70) if rg else 0, .10)); lt_ = lambda x: dict(gx=x, gy=-.75)
    kid(N, T, {**dict(x=-1.75, y=1400 - .1, z=.05, ry=yaw_to(.12, -1), w=lerp(1.05, .62, sd), es=1.08, pu=lerp(.62, 1.0, sd), by=lerp(1.0, .3, sd), bt=lerp(.7, 1.0, sd), mc=lerp(-.2, -.75, sd), mw=.95, up=-.16 - .22 * hg, lean=.10 + .16 * hg, yaw=.12, aL=.15, aR=.15, sL=.15, sR=.15, tr=.8 * st, sweat=.9 * (1 - sd), lu=.25 * sd, o=.05), **lt_(.35)}, tk('07', T, .6, .85))
    M.pose({**M.B0, **dict(x=1.75, y=1400 + .9, z=.02, ry=yaw_to(-.14, -1), o=.12 + .55 * b, lid=lerp(.0, .45, sd), low=.25 * sd, gx=-.35, gy=.85, hp=.20 + .18 * hg, hr=.08 * sd, lean=.06 + .12 * hg, aL=.15, aR=.15, sL=.12, sR=.12, tg=0, pr=.9, tr=.8 * st, pu=lerp(.7, 1.0, sd), tw=.1 * math.sin(T * 1.6))}, T)
    c2 = e6 + VL['06']['words'][1]['start'] - .04
    if t >= c2:                                                              # their faces when they understand
        k = eio((t - c2) / (d - c2)); p = MX(lerp(-.35, .10, k), -lerp(7.4, 6.3, k), lerp(3.6, 3.5, k)); shoot(p, MX(lerp(-.22, -.18, k), .3, lerp(4.75, 4.45, k)), lerp(23.5, 24.5, k), 0, roll=lerp(-.03, .02, k), T=T); light_(MX(0, -.3, 4.2), p, key=170, rim=500, fill=70, side=1); FACING.append(('noob', N, p)); return
    k = eio(t / c2); p = MX(lerp(1.15, .55, k), -lerp(8.0, 7.2, k), lerp(1.30, 1.45, k)); shoot(p, MX(lerp(.15, .0, k), -.4, lerp(3.15, 3.35, k)), lerp(22.5, 23.5, k), .012 if rg else 0, roll=lerp(.025, -.01, k), T=T); light_(MX(0, -.5, 3.4), p, key=170, rim=500, fill=70, side=-1); FACING.append(('noob', N, p))
KX = lambda x, y, z=0: (x, -400 + y, z)
def kitchen(k=1.0): outside(False); KI.lights(KH, k); [setattr(o, 'hide_render', True) for o in OLDS]
def feet(T, which='LR', off=None):
    """slippers, sock and bare foot follow Mom's feet"""
    bpy.context.view_layer.update()
    for q in 'LR':
        Mw = MO.shoe[q].matrix_world; yw = Mw.to_euler('ZXY').z; p = Mw.translation; e = FT[q]; e.location = (p.x, p.y, p.z - .24); e.rotation_euler = (0, 0, yw); e.scale = (.80,) * 3
        if q in which: SLF[q].pose((p.x, p.y - .02, p.z - .30), (0, 0, yw), T, (0, 0, 0), .92)
def s7(T, t, d):
    """home. The slipper lands on Mom's foot"""
    kitchen(); l_ = .46; kid(MO, T, dict(x=1.0, y=-400 - 3.2, z=.02, ry=yaw_to(-.10, -1), w=.6, lR=-.10 * bump(t - l_, .12) * (t > l_))); feet(T, 'L'); Mw = MO.shoe['R'].matrix_world; q1 = Vector((Mw.translation.x, Mw.translation.y - .02, Mw.translation.z - .30)); u = eout(seg(t, .0, l_)); A = Vector(KX(-5.4, -7.0, 4.4)); C_ = Vector(KX(q1.x - .3, -8.2, .5)); q = A * (1 - u) ** 2 + C_ * 2 * u * (1 - u) + q1 * u ** 2; hop_ = .10 * abs(math.sin((t - l_) * 16)) * bump(t - l_, .12) if t > l_ else 0
    if t < l_: SL.pose(tuple(q), (lerp(-.7, -.15, u), .9 * (1 - u), lerp(yaw_to(1, -.2) + PI_, yaw_to(-.10, -1), u)), T, (-2 * (1 - u), 0, 0), .92); FT['R'].location.z += .16 * math.sin(PI_ * u)
    else: SL.pose((q1.x, q1.y, q1.z + hop_), (0, 0, yaw_to(-.10, -1)), T, (0, 0, 0), .92)
    k = eio(t / d); p = KX(lerp(-.9, -.4, k), -lerp(9.2, 8.7, k), lerp(.70, .75, k)); shoot(p, KX(lerp(.75, .95, k), -3.4, lerp(.95, .85, k)), lerp(37, 42, k), .10 * bump(t - l_, .1) * (t > l_), roll=lerp(.03, -.01, k), T=T); light_(KX(1, -3.6, .9), p, key=130, rim=300, fill=80, side=-1)
def table(T, chew=0.0, **k): pass
def nk(T, v, ex=None): return kid(N, T, {**dict(x=-2.25, y=-400 + 2.75, z=.75, ry=yaw_to(.10, -1), aL=.7, aR=.7, eL=.9, eR=.9, sL=.1, sR=.1, w=.8, es=1.05), **v}, ex)
def sk(T, v): M.pose({**M.B0, **dict(x=.70, y=-400 + 2.65, z=-1.10, ry=yaw_to(.10, -1), aL=.05, aR=.05, eL=.15, eR=.15, sL=.12, sR=.10, tg=0), **v}, T)
def mom(T, v, ex=None): q = kid(MO, T, {**dict(x=4.55, y=-400 + 1.2, z=.02, ry=yaw_to(-.75, -.75), w=.62, es=1.05), **v}, ex); feet(T); return q
PREY = TN.Tube('so_prey2', None, M.preym, lambda u: (.36 + .05 * u, .17 + .05 * u), n=20, rings=34, e=2.2, end='round', ink=.02, cap=.30, cut=.48, cmax=.9); DR = [obj('drop', sphere_mesh(1, 14), (0, -900, 0), (0, 0, 0), None, mat('#a8f0b8', .06, .9, .10, 0, .55)) for _ in range(5)]
def prey(T, p, sw=0.0, on=True):
    """the wet sock in his hand"""
    PREY.o.hide_render = not on
    if not on: [setattr(o, 'location', (0, -900, 0)) for o in DR]; return
    x, y, z = p; PREY.follow([(x, y, z + .45), (x, y, z), (x + .2 * sw, y - .02, z - .95), (x + .45 * sw, y - .04, z - 1.75), (x + .5 * sw, y - .85, z - 1.95)], (1, 0, 0), (1, 0, 0))
    for i, o in enumerate(DR): u = (T * 1.5 + i * .37) % 1; o.location = (x + .45 * sw + (i - 2) * .09, y - .1 - .12 * i, z - 1.95 - .10 * u - 2.4 * u * u); o.scale = (.07 * min(1, 3 * u), .07 * min(1, 3 * u), .11 * min(1, 3 * u))
def s8(T, t, d):
    """Sorry... Mom."""
    kitchen(); b = loud('08', T); gv = eio(seg(t, .05, .40)); hn = KX(lerp(2.0, 2.70, gv), lerp(1.2, .80, gv), lerp(4.0, 5.05, gv)); sk(T, dict(o=.10 + .55 * b, lid=.38 + .5 * blinks(T, CUT['s8'] + 1.0), low=.25, gx=.75, gy=lerp(.9, .15, eio(seg(t, .8, 1.1))), hy=.45, hp=.08, hr=-.06, lean=.02)); M.reach('R', hn, (.3, .5, -1)); hr_ = M.root.matrix_world @ Vector(M.h['R']); prey(T, (hr_.x, hr_.y - .15, hr_.z - .1), .4 * math.sin(T * 5) * bump(t - .3, .6))
    nk(T, dict(x=-2.15, aR=.35, w=.7, mc=.6, gx=.6, yaw=.45, by=.3, o=.0), dict(o=.12 + .16 * abs(math.sin(T * 9)), mw=.8)); mom(T, dict(x=4.45, yaw=-.10, bt=-.6, by=-.2, mc=lerp(-.4, .5, eio(seg(t, 1.35, 1.8))), aL=.15, aR=.35, sL=.12, sR=.75, eL=.3, eR=1.6, gx=-.35, gy=.25))
    for o in CRB: o.hide_render = False
    k = eio(t / d); p = KX(lerp(.6, .9, k), -lerp(8.2, 7.8, k), lerp(5.1, 5.0, k)); shoot(p, KX(lerp(1.35, 1.45, k), 2.0, lerp(4.75, 4.8, k)), lerp(23.5, 24.2, k), 0, roll=lerp(-.015, .015, k), T=T); light_(KX(1.4, 1.5, 4.4), p, key=190, rim=420, fill=110, side=1); FACING.append(('noob', N, p))
def s9(T, t, d):
    """Good boy! And who... ate my cookies?"""
    kitchen(); a = loud('09', T); w = VL['09']['words']; e9 = LN['09'] - CUT['s9']; c1 = e9 + w[2]['start'] - .14; c2 = e9 + w[5]['start'] - .06
    for o in CRB: o.hide_render = False
    if t < c1:
        pt = .5 + .5 * math.sin(t * 13); sk(T, dict(o=.14, lid=.55, low=.35, gx=.55, hy=.42, hp=.06 + .05 * pt, sq=.03 * pt, aL=.2, aR=.12, sL=.12, sR=.06, eL=.4, eR=.3, tw=.2 * math.sin(T * 7))); nk(T, dict(gx=.6, yaw=.4), dict(o=.12 + .16 * abs(math.sin(T * 9)), mw=.8)); mom(T, dict(x=4.45, y=-400 + 1.4, yaw=-.05, w=.55, lt=.6, by=.4, bt=.3, mc=1.0, mw=1.05, gx=-.4, aR=.4, sR=.6, eR=1.4), tk('09', T, .85, 1.05)); hn = KX(3.0, .75, 5.05 + .16 * pt); MO.reach('L', hn, None); prey(T, (hn[0], hn[1] - .22, hn[2] - .1), .5 * math.sin(T * 13))
        k = eio(t / c1); p = KX(lerp(1.2, 1.4, k), -lerp(6.6, 6.1, k), lerp(4.9, 5.0, k)); shoot(p, KX(lerp(2.55, 2.65, k), 1.6, lerp(4.8, 4.85, k)), lerp(26, 28, k), 0, roll=.01, T=T); light_(KX(3.0, 1.5, 5), p, key=190, rim=420, fill=110, side=-1); return
    MO.free(); M.free(); prey(T, (0, 0, 0), on=False); chew = abs(math.sin(T * 8.5)) * (1 - eio(seg(t, c2 + .35, c2 + .55)))
    if t < c2:
        u = t - c1; tn = eio(seg(u, .0, .38)); mom(T, dict(ry=lerp(yaw_to(-.75, -.75), yaw_to(-.62, -1), tn), yaw=lerp(.0, -.12, tn), up=.02, w=lerp(.6, .50, tn), lt=lerp(.4, -.5, tn), lu=.30 * tn, bt=lerp(.3, -1.1, tn), by=lerp(.4, -.45, tn), mc=lerp(.7, -.4, tn), mw=.95, gx=lerp(-.5, -.55, tn), lean=.10 * tn, tilt=.06 * tn, aL=.35, aR=.35, sL=.8, sR=.8, eL=1.65, eR=1.65), tk('09', T, .8, 1.0)); nk(T, {}); sk(T, dict(lid=.1, gx=.4))
        k = eio(u / (c2 - c1)); p = KX(lerp(2.6, 2.85, k), -lerp(4.6, 3.6, k), lerp(4.9, 5.0, k)); shoot(p, KX(lerp(4.35, 4.4, k), 1.2, lerp(5.2, 5.3, k)), lerp(33, 40, k), 0, roll=lerp(.0, -.05, k), T=T); light_(KX(4.4, 1.0, 5.2), p, key=170, rim=420, fill=80, side=-1); FACING.append(('mom', MO, p)); return
    u = t - c2; look_ = eio(seg(u, .34, .52)); nk(T, dict(ry=yaw_to(.05, -1), w=lerp(.72, 1.05, look_), pu=lerp(1.0, .72, look_), gx=lerp(.0, .75, look_), gy=.1 * look_, by=lerp(.2, .9, look_), bt=.6 * look_, mc=.3, hs=.02 * chew, up=.02, sq=.02 * chew), dict(o=.06 + .22 * chew, mw=.75, mc=lerp(.6, -.2, look_))); mom(T, dict(x=7.0, y=-400 - 2, yaw=0)); po = eio(seg(u, .28, .55)); sk(T, dict(x=1.35, gx=-.5, hy=-.45, lid=.1, o=.22)); M.reach('L', KX(lerp(.9, -.16, po), lerp(1.6, 1.75, po), lerp(3.45, 3.95, po)), (.2, .4, -1))
    k = eio(u / (d - c2)); p = KX(lerp(-1.75, -1.9, k), -lerp(5.4, 4.7, k), lerp(4.3, 4.25, k)); shoot(p, KX(lerp(-1.65, -1.75, k), 2.7, lerp(3.98, 4.0, k)), lerp(34, 37, k), 0, roll=lerp(.02, .0, k), T=T); light_(KX(-1.8, 2.0, 4.0), p, key=180, rim=420, fill=100, side=1); FACING.append(('noob', N, p))
def s10(T, t, d):
    """Uh oh."""
    kitchen(1.0 - .45 * eio(seg(t, .15, .6))); prey(T, (0, 0, 0), on=False); sh = eio(seg(t, .10, .45))
    for o in CRB: o.hide_render = False
    nk(T, dict(ry=yaw_to(.05, -1), w=1.05 + .12 * sh, es=1.12, pu=lerp(.72, .5, sh), gx=lerp(.75, .55, sh), gy=.30 * sh, by=1.0, bt=.9, mc=-.7, mw=.85, sweat=1.0, tr=.5 * sh, up=.10 * sh, o=.05, lean=-.10 * sh), tk('10', T, .5, .7)); sk(T, dict(x=1.35, gx=.4 * sh - .5 * (1 - sh), gy=-.25 * sh, hy=lerp(-.45, .1, sh), lid=0, o=.25 + .15 * sh, tr=.5 * sh, pu=.75)); M.reach('L', KX(-.16, 1.75, 3.95), (.2, .4, -1)); mom(T, dict(x=7.0, y=-402, yaw=0))
    k = eio(t / d); p = KX(lerp(-1.7, -1.35, k), -lerp(4.7, 4.1, k), lerp(4.35, 4.7, k)); shoot(p, KX(lerp(-1.6, -1.6, k), 2.7, lerp(4.0, 4.05, k)), lerp(36, 42, k), 0, roll=lerp(.0, -.04, k), T=T); light_(KX(-1.4, 2.0, 4.0), p, key=170, rim=380, fill=60, side=-1); FACING.append(('noob', N, p))
def s11(T, t, d):
    """she has two"""
    kitchen(.8); prey(T, (0, 0, 0), on=False); up_ = eio(seg(t, .22, .62)); fl = eio(seg(t, d - .24, d)); tl = eio(seg(t, .42, .84)); kid(MO, T, dict(x=1.0, y=-400 - 3.2, z=.02, ry=yaw_to(-.10, -1), w=.52, lt=-.55, lu=.22, bt=-1.15, by=-.55, mc=lerp(-.3, .85, eio(seg(t, .75, 1.0))), mw=1.0, up=-.10, gx=-.08, gy=.05, aR=lerp(.3, 1.55, up_), sR=.55, eR=1.0, aL=.35, sL=.8, eL=1.65, lL=.22 * up_, lean=.06 * tl)); feet(T, 'R'); Mw = MO.shoe['L'].matrix_world; q0 = Vector((Mw.translation.x, Mw.translation.y - .02, Mw.translation.z - .30)); k = eio(t / d); cp = Vector(KX(lerp(-.55, -.35, tl), -lerp(9.0, 8.8, tl), lerp(.8, 3.7, tl)))
    q = q0.lerp(Vector(KX(-.75, -4.7, 5.05)), up_) + Vector((-.5 * math.sin(PI_ * up_), -.5 * math.sin(PI_ * up_), 0)); q = q.lerp(cp + Vector((.12, .55, -.25)), fl ** 2); SL.pose(tuple(q), (lerp(lerp(0, -1.15, up_), -.2, fl), lerp(0, .25, up_) + .06 * math.sin(T * 6), lerp(yaw_to(-.10, -1), -.35, up_)), T, (0, 3 * fl, -2.0 * up_ * (1 - up_)), lerp(.92, 1.15, up_)); g = bump(t - .74, .16) * (t > .74) * (1 - fl)
    if g > .03: GL.location = tuple(q + Vector((.45, -.55, .62))); GL.rotation_euler = (0, .6 + 2.2 * (t - .74), 0); GL.scale = (1.15 * g,) * 3
    shoot(tuple(cp), KX(lerp(.75, .22, tl), -3.4, lerp(.85, 4.75, tl)), lerp(38, 29.5, tl), .10 * fl, roll=lerp(.03, -.04, tl), T=T); light_(KX(.9, -3.4, lerp(1.0, 4.6, tl)), tuple(cp), key=150, rim=520, fill=60, side=-1); FACING.append(('mom', MO, tuple(cp)))
_pk = park
def park(): _pk(); prey(0, (0, 0, 0), on=False)
_t = _s[_s.index("SHOTS = [(CUT[f.__name__], f) for f in ("):].replace("(s0, s1, s2, s3, s4, s5, s6, s7a, s7b, s7c, s8, s9, s10)", "(s0, s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11)")
exec(compile(_t.replace("MODE != 'none'", "MODE not in ('none', 'events')"), 'runner', 'exec'))
