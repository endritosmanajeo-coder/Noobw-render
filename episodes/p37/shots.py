# NEVER PULL THE ROPE (Noob W, p37), the long story: about 2 minutes, 42 shots, told by Noob W.
#   python3 shots.py stills s1:0.1,s1:0.6 out.jpg [W] | render a b | none
import sys, time, os, json, math; sys.path.insert(0, '/home/claude/bl')
from family import *
import cv2
from mathutils import Matrix, Vector
P = '/home/claude/p37'; MODE = sys.argv[1] if len(sys.argv) > 1 else 'none'; TL = json.load(open(P + '/build/timeline.json')); EV, CUT, LN, DUR = TL['events'], TL['cuts'], TL['lines'], TL['dur']; END = TL['end']; VL = json.load(open(P + '/build/voices.json'))['lines']; PI_ = math.pi; t0 = time.time()
W_ = 720 if MODE == 'render' else int(sys.argv[4]) if len(sys.argv) > 4 else 360; H_ = W_ * 16 // 9; _s = open('/home/claude/p29/shots.py').read(); SC = reset_scene((W_, H_), int(os.environ.get('SPP', 3))); exec(_s[_s.index("SC.render.resolution_percentage"):_s.index("import bedroom; H = ")]); SC.cycles.max_bounces = 4; SC.render.resolution_x, SC.render.resolution_y, SC.render.resolution_percentage = W_, H_, 100
import kitchen as KI, field37 as FD, story37 as ST, townsfolk as TF, nighttown as NT, air as AI, ropes as RO, longhair as LH, colossus as CO, nightsky as NS, face3d as F3
NT.STREET[1] = (-5.0, 4.6, 3.0, 'r', None, 0); H = NT.build(log=False); TOWN = [o for o in SC.objects]; WT = SC.world; SKY = NS.Sky(d=(.20, .90, .16), size=8.5); print('town', round(time.time() - t0, 1), flush=True)
KE = {o.name for o in SC.objects}; KT = KI.build((0, -400, 0)); KIT = [o for o in SC.objects if o.name not in KE]; FI = FD.build(H); FLD = FI['o']
N = Kid('noob', TN.NOOB, 0.8); DA = make_dad(); MO = make_mom(); BA = TF.people('baker'); BA = BA['baker'] if isinstance(BA, dict) else BA; LU = ST.Lulu(); [F3.upgrade(k_) for k_ in (N, DA, MO, BA)]; CAST = dict(N=N, DA=DA, MO=MO, BA=BA, LU=LU.c); KIDS = [o for c in CAST.values() for o in [c.root] + list(c.root.children_recursive)]; KOB = {k: list(c.root.children_recursive) for k, c in CAST.items()}; FTO = ST.Foot(CO.skin_mat('footskin', s=1.0), 4 if MODE == 'render' else 3); TRM = ST.Tram(); TRO = list(TRM.e.children_recursive)
RF = RO.RopeField(H['ropes']); HR = RO.HeroRope(1.6, 8.0, 2.1); FA = CO.Face(3, CO.skin_mat()); FALL = [FA.o] + FA.eyes + [q[0] for q in FA.teeth]; SCP = CO.scalp(9000); MA = LH.Mane(*SCP, part=float(os.environ.get('PART', .30))); MB = LH.Mane(*SCP, part=1.0); BO = CO.Body(2, CO.skin_mat('giantbodyskin')); BO.make(); HN = CO.Hand2(1, 4 if MODE == 'render' else 3); HN2 = CO.Hand2(-1, 3)
cam = make_cam(); cam.data.clip_end = 1e6; cam.data.clip_start = .05; AIR = AI.Air(); print('monster', round(time.time() - t0, 1), flush=True)
def seg(t, a, b): return clamp((t - a) / max(1e-6, b - a))
def eio(u): u = clamp(u); return u * u * (3 - 2 * u)
def eout(u): u = clamp(u); return 1 - (1 - u) ** 3
def ein(u): u = clamp(u); return u ** 3
B0 = dict(TN.BODY0); B0.update(TN.Face.D0); yaw_to = lambda dx, dy: math.atan2(dx, -dy); bump = lambda t, d=.35: math.exp(-t / d) if t >= 0 else 0.0
def kid(ch, T, v, ex=None): q = {**B0, **v}; q.update(ex or {}); ch.T = T; ch.pose(q, T); ch.fc.draw(q, T); return q
def look(p, t, lens, roll=0.0, sh=0.0, T=0.0):
    p, t = Vector(p), Vector(t)
    if sh: p = p + Vector((math.sin(T * 61), math.sin(T * 47 + 1), math.sin(T * 53 + 2))) * sh
    cam.location = p; cam.rotation_euler = (t - p).to_track_quat('-Z', 'Y').to_euler(); cam.rotation_euler.rotate_axis('Z', roll); cam.data.lens = lens
# ---- lights: one set for the kids (only they see it), one for the giant
def coll(n, obs): c = D.collections.new(n); [c.objects.link(o) for o in obs if o.name not in c.objects]; return c
CK, CG = coll('kids_only', KIDS + [HR.S.o, HR.T.o] + HR.dr), coll('giant_only', FALL + [BO.o] + HN.all + HN2.all); LK = {n: light('AREA', (0, 0, 0), 0, size=s_, name='k_' + n) for n, s_ in (('key', 2.2), ('rim', 1.6), ('fill', 5.0))}; LG = {n: light('AREA', (0, 0, 0), 0, size=s_, name='g_' + n) for n, s_ in (('key', 40), ('low', 40), ('rim', 30))}
for n, l in LK.items(): l.light_linking.receiver_collection = CK
CB = coll('giant_block', FALL + [BO.o] + HN.all + HN2.all + [FTO.o])
for q in [FTO.o] + TRO: CG.objects.link(q)
for n, l in LG.items(): l.light_linking.receiver_collection = CG; l.light_linking.blocker_collection = CB
def aim(l, p, t, e, c): l.location = p; l.rotation_euler = (Vector(t) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); l.data.energy = e; l.data.color = c; l.hide_render = e <= 0
def klight(tg, p, key=60, rim=170, fill=22, side=1, kc=(1, .66, .36), rc=(.55, .74, 1), fc=(.45, .62, .9)):
    tg = Vector(tg); d = (Vector(p) - tg); d.z = 0; d.normalize(); s_ = Vector((-d.y, d.x, 0)) * side; aim(LK['key'], tg + d * 3.2 + s_ * 3.4 + Vector((0, 0, 1.6)), tg, key, kc); aim(LK['rim'], tg - d * 3.0 - s_ * 2.2 + Vector((0, 0, 3.6)), tg, rim, rc); aim(LK['fill'], tg + d * 5 - s_ * 3 + Vector((0, 0, 1)), tg, fill, fc)
def glight(tg, p, key=1.0, low=.3, rim=1.0, r=150, side=1, kc=(.62, .80, 1.0), lc=(1, .60, .32), rc=(.60, .78, 1)):
    tg = Vector(tg); d = (Vector(p) - tg).normalized(); s_ = d.cross(Vector((0, 0, 1))).normalized() * side; k = (r / 150) ** 2 * 1e6; aim(LG['key'], tg + d * r * .55 + s_ * r * .75 + Vector((0, 0, r * .55)), tg, 3.0 * k * key, kc); aim(LG['low'], tg + d * r * .6 - s_ * r * .2 - Vector((0, 0, r * .8)), tg, 1.2 * k * low, lc); aim(LG['rim'], tg - d * r * .7 - s_ * r * .5 + Vector((0, 0, r * .6)), tg, 4.5 * k * rim, rc); [setattr(l.data, 'size', r * .28) for l in LG.values()]
for e in FA.eyes: e.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .16
for m_ in D.materials:
    try: m_.cycles.emission_sampling = 'NONE'
    except Exception: pass
def _patches(k):
    q = [x for x in vars(k.fc).values() if isinstance(x, F3.Patch)] + list(getattr(k.fc, 'br', []))
    for e in getattr(k.fc, 'eyes', []): q += [x for x in vars(e).values() if isinstance(x, F3.Patch)]
    return q
FACEP = [p for k in (N, DA, MO, BA) for p in _patches(k)]                       # eyelids, teeth ...: parts the face itself has hidden must stay hidden when a person is switched on
SUN0 = H['sun'].rotation_euler.copy(), H['sun'].data.energy
def sun_(n, d, e, c, ang): l = D.lights.new(n, 'SUN'); l.energy = e; l.color = c; l.angle = ang; o = D.objects.new(n, l); SC.collection.objects.link(o); o.rotation_euler = (-Vector(d)).to_track_quat('-Z', 'Y').to_euler(); o.hide_render = True; return o
SKS = [sun_('sky_front', (-.75, -.50, .42), 3.4, (.62, .78, 1.0), .25), sun_('sky_low', (.45, -.62, -.60), .40, (1, .66, .42), .35)]      # above the clouds: soft light from the front makes the wet hair shine
def setup(place, kids='', ropes=False, hero=False, face=False, mane=False, open_=False, body=False, hand=False, hand2=False, foot=False, tram=False):
    """place: town | field | kitchen | sky (above the clouds). kids: names like 'N LU DA'"""
    for o in TOWN: o.hide_render = bool(o.get('off0', False)) if place == 'town' else True
    for c_ in (N, DA, MO, BA, LU.c): c_.free()
    for o in KIT: o.hide_render = place != "kitchen"
    FD.show(FI, place == 'field'); ks = kids.split()
    for k, obs in KOB.items(): [setattr(o, 'hide_render', k not in ks) for o in obs]
    for p_ in FACEP:
        if not p_.on: p_.o.hide_render = True
    LU.show('LU' in ks); RF.show(ropes); HR.show(hero); [setattr(o, 'hide_render', not face) for o in FALL]; MA.show(mane); MB.show(open_); BO.o.hide_render = not body; HN.show(hand); HN2.show(hand2); FTO.o.hide_render = not foot; [setattr(o, 'hide_render', not tram) for o in TRO]; sky = place == 'sky'; SKY.show(sky); SC.world = SKY.world if sky else FI['world'] if place == 'field' else KW if place == 'kitchen' else WT; H['sun'].hide_render = place in ('field', 'kitchen'); [setattr(o, 'hide_render', not sky) for o in SKS]; H['flash'].hide_render = True; LOCK.show(False); TAPE.hide_render = True; [setattr(o, 'hide_render', True) for o in LADDER]; CR.hide(); VI.show(False); TRM.e.scale = (1, 1, 1); [setattr(c, 'hide_render', 'BA' not in ks) for q in 'LR' for c in BA.shoe[q].children]; [setattr(o, 'hide_render', True) for o in SHOEP]
    H['sun'].rotation_euler = (-Vector((.35, .85, .42))).to_track_quat('-Z', 'Y').to_euler() if sky else SUN0[0]; H['sun'].data.energy = 8.0 if sky else SUN0[1]; [setattr(l, 'hide_render', True) for l in list(LK.values()) + list(LG.values())]
KW = D.worlds.new('kw'); KW.use_nodes = True; KW.node_tree.nodes['Background'].inputs[0].default_value = (.02, .025, .04, 1)
LOCK = LH.Strands('lululock', [12] * 110, LH.hair_mat('luluhair')); TAPE = obj('tape', D.meshes.new('tape')); TAPE.data.materials.append(mat('#ffd21f', .5, .3)); SHOES = []; SHOEP = []
for q_ in 'LR':
    e_ = D.objects.new('shoecopy', None); SC.collection.objects.link(e_); SHOES.append(e_)
    for c_ in BA.shoe[q_].children: k_ = c_.copy(); SC.collection.objects.link(k_); k_.parent = e_; k_.matrix_parent_inverse = c_.matrix_parent_inverse.copy(); k_.matrix_basis = c_.matrix_basis.copy(); SHOEP.append(k_); CK.objects.link(k_)
def tape(a, b, w=.45, sag=0.0, up=(0, 0, 1)):
    """the yellow measuring tape from a to b"""
    a, b = Vector(a), Vector(b); d = (b - a).normalized(); s_ = d.cross(Vector(up)).normalized() * w / 2; n = 24; V = []; F = []
    for i in range(n + 1): u = i / n; p = a.lerp(b, u) - Vector((0, 0, sag * 4 * u * (1 - u))); V += [p - s_, p + s_]
    F = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)]; me = TAPE.data; me.clear_geometry(); me.from_pydata(V, [], F); me.update(); TAPE.hide_render = False
for o in TOWN: o['off0'] = bool(o.hide_render)
def ladder(c, w=.62, h=66):
    """a very tall ladder, c = where the feet stand"""
    o = D.objects.new('ladder', None); SC.collection.objects.link(o); mt = mat('#b98a4e', .55, .35); P_ = []
    P_ += [obj('ladder_rail', box_mesh(.13, .20, h), (x, 0, -h / 2), (0, 0, 0), o, mt) for x in (-w, w)] + [obj('ladder_back', box_mesh(.10, .14, h), (x, .9 + 3.2, -h / 2 - .2), (.10, 0, 0), o, mt) for x in (-w, w)]
    P_ += [obj('ladder_step', box_mesh(2 * w + .1, .26, .10), (0, 0, -.9 - .95 * i), (0, 0, 0), o, mt) for i in range(int(h / .95) - 1)] + [obj('ladder_top', box_mesh(2 * w + .7, 1.5, .16), (0, .1, -.09), (0, 0, 0), o, mt)]
    o.location = c; return P_
def head(M_, set_=None, eyes=(0, 0), pup=.03): FA.o.matrix_world = Matrix(M_.tolist()); FA.set(**(set_ or {})); FA.look(*eyes); FA.pupil(pup)
_m = {}
_snap = {}
def _keep(MA, shot, k):
    q = _snap.setdefault(shot, {}); q[k] = {n: (v.copy() if isinstance(v, np.ndarray) else v) for n, v in vars(MA).items() if n in MA._dyn}; [q.pop(j) for j in sorted(q)[:-3]]
def mane(shot, T, Mf, wind=(0, 0, 0), settle=2.2, M=None, col=None):
    """the hair needs every picture since the start of the shot; it is calculated once and kept (the last three pictures too, to go back one step)"""
    MA = M or globals()['MA']; k0 = round(CUT[shot] * 24); k = round(T * 24); st = _m.get(shot); cl = (lambda q: col(q) if col else ())
    if not hasattr(MA, '_dyn'): MA._dyn = ()
    if st is not None and k < st and k in _snap.get(shot, {}):
        for n, v in _snap[shot][k].items(): setattr(MA, n, v.copy() if isinstance(v, np.ndarray) else v)
        st = k
    if st is None or st > k:
        _snap.clear(); MA.start(Mf(k0 / 24), settle=settle, T=k0 / 24, colliders=cl(k0 / 24)); st = k0
        if not MA._dyn:                                                        # which arrays change from picture to picture? look once
            old = {n: (v.copy() if isinstance(v, np.ndarray) else v) for n, v in vars(MA).items() if n != '_dyn'}; MA.step((k0 + 1) / 24, Mf((k0 + 1) / 24), wind=wind, draw=False, colliders=cl((k0 + 1) / 24)); MA._dyn = tuple(n for n, v in vars(MA).items() if n != '_dyn' and (n not in old or (isinstance(v, np.ndarray) and not (isinstance(old[n], np.ndarray) and v.shape == old[n].shape and np.array_equal(v, old[n]))) or (isinstance(v, (int, float)) and v != old[n]))); print('hair keeps', MA._dyn, flush=True)
            MA.start(Mf(k0 / 24), settle=settle, T=k0 / 24, colliders=cl(k0 / 24))
    for q in range(st + 1, k + 1): MA.step(q / 24, Mf(q / 24), wind=wind, draw=False, colliders=cl(q / 24))
    _m.clear(); _m[shot] = k; _keep(MA, shot, k); MA.draw()
def loud(k, T): u = T - LN[k]; return 0.0 if u < 0 or u > VL[k]['len'] else max([.25 + .75 * abs(math.sin((u - w['start']) / max(.05, w['end'] - w['start']) * PI_)) for w in VL[k]['words'] if w['start'] - .02 <= u <= w['end']] + [0.0])
def talk_(k, T, mx=.9, mw=1.0): a = loud(k, T); return dict(o=a * mx, mw=mw * (1 - .18 * a)) if a > 0 else {}
def grab(ch, v, T, g, R=None, L=None, pR=(.1, -.9, -1), pL=(.1, .9, -1)):
    """hands go from hanging down to a place in the world, in a curve in front of the body (never through it). g = 0..1"""
    ch.free(); ch.pose({**B0, **v}, T); bpy.context.view_layer.update(); M = ch.c.body.matrix_world.copy(); Mi = M.inverted()
    if g < .015: return
    for side, W, pole in (('R', R, pR), ('L', L, pL)):
        if W is None: continue
        sx = -1 if side == 'L' else 1; a = Vector((sx * 1.56, -.14, -.36)); c = Mi @ Vector(W); m = Vector((lerp(sx * 1.45, c.x, .25), min(-1.55, c.y), lerp(.1, c.z, .35))); q = a * (1 - g) ** 2 + m * 2 * g * (1 - g) + c * g * g; ch.reach(side, tuple(M @ q), v, pole)
def what(p, d):
    """which thing does the camera see in this direction"""
    r = SC.ray_cast(bpy.context.evaluated_depsgraph_get(), Vector(p), Vector(d).normalized()); return (r[4].name if r[0] else None, tuple(round(q, 1) for q in r[1]))
# ---- tiles and dust where the fingers land; little houses in the hair
class Crash:
    def __init__(s, n=3, m=46):
        r = np.random.default_rng(9); s.at = [(-17.0, 47, 23.0), (-15.5, 26, 24), (15.5, 20, 25)]; mt = mat('#7d4a35', .55, .4); mt2 = mat('#4a4f57', .5, .4); s.o = []; s.v = []
        for k in range(n):
            for i in range(m): o = obj('tile', box_mesh(r.uniform(.5, .95), r.uniform(.6, 1.1), .12), (0, 0, -99), (0, 0, 0), None, mt if i % 3 else mt2); s.o.append(o); a = r.uniform(0, 6.28); sp = r.uniform(3, 15); s.v.append((k, np.array([math.cos(a) * sp * .8 - math.copysign(4, s.at[k][0]), math.sin(a) * sp * .9 - 3, r.uniform(4, 17)]), r.uniform(-9, 9, 3), r.uniform(.0, .10)))
        s.d = WK.Dust(60) if 'WK' in globals() else None
    def set(s, T_):
        for o, (k, v, w, t0) in zip(s.o, s.v):
            t = T_.get(k, -1) - t0; o.hide_render = t < 0
            if t < 0: continue
            p = np.array(s.at[k]) + v * t + np.array([0, 0, -15.0]) * t * t; p[2] = max(p[2], .1); o.location = p; o.rotation_euler = tuple(w * min(t, 1.6))
    def hide(s): [setattr(o, 'hide_render', True) for o in s.o]
CR = Crash()
class Village:
    """houses of the town that hang in the hair, windows on"""
    def __init__(s):
        r = random.Random(5); s.o = []; ks = [k for k in H['house']]; n0 = len(H['back']); s.seat = Vector((19.5, 19.0, 268)); pos = []
        for i, p_ in enumerate(json.load(open(P + '/build/village.json')) if os.path.exists(P + '/build/village.json') else []):
            x, y, z = p_; k = ks[(i * 5 + 2) % len(ks)]; e = H['house'][k]; sc = r.uniform(.40, .54); yaw = math.atan2(x, -(y - 62)); M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(r.uniform(-.38, .38), 4, 'Y') @ Matrix.Rotation(r.uniform(-.25, .2), 4, 'X') @ Matrix.Scale(sc, 4) @ Matrix.Translation((0, -e['D'] / 2, -8))
            for q in ('o', 'glass'): o = D.objects.new('hairhouse', e[q].data); SC.collection.objects.link(o); o.matrix_world = M; o['lit'] = 1.0; s.o.append(o)
            if i % 3 == 0: l = light('POINT', M @ Vector((0, -e['D'] * .75, 7)), 5200, (1, .55, .22), 1.2, name='hairlamp'); s.o.append(l)
        k = ks[4]; e = H['house'][k]; top = max(v[2] for v in e['o'].bound_box); M = Matrix.Translation(s.seat + Vector((0, 0, -.15))) @ Matrix.Rotation(-.35, 4, 'Z') @ Matrix.Scale(.5, 4) @ Matrix.Translation((0, 0, -top))
        for q in ('o', 'glass'): o = D.objects.new('hairhouse', e[q].data); SC.collection.objects.link(o); o.matrix_world = M; o['lit'] = 1.0; s.o.append(o)
        s.show(False)
    def show(s, on): [setattr(o, 'hide_render', not on) for o in s.o]
VI = Village()
LADDER = ladder((20, -46, 63)); [CK.objects.link(o) for o in LADDER]; exec(open(P + '/scenes.py').read()); exec(open(P + '/scenes2.py').read())
SHOTS = [(k, globals()[k]) for k in CUT]; print('ready', round(time.time() - t0, 1), flush=True)
def pose_(T):
    """sets the scene for the time T -> (shot, settings of the air)"""
    n, f = [q for q in SHOTS if CUT[q[0]] <= T + 1e-6][-1]; A = f(T, T - CUT[n], DUR[n]) or {}; mode = A.get('mode', 'night')
    if mode == 'sky': SKY.at(cam.location, A.pop('moond', (.20, .90, .16)))
    bpy.context.view_layer.update(); return n, A
def finish_(T, A, rgb, dist, C_):
    A = dict(A); mode = A.pop('mode', 'night'); A.pop('moond', None); post = A.pop('post', {}); L_ = A.pop('lamps', None); k = A.pop('gain', 1.0)
    if mode in ('night', 'sky'): im = AIR.render(rgb, dist, C_, T, lamps=(NT.lampdata(H) if mode == 'night' else ()) if L_ is None else L_, **({**A, 'moon': tuple(SKY.d), 'moonc': (.85, 1.05, 1.4)} if mode == 'sky' else A))
    elif mode == 'field': im = FD.haze(rgb, dist, C_, **{'T': T, **A}) * 1.62
    elif mode == 'kitchen': im = rgb
    return AI.grade(np.ascontiguousarray(im * k, np.float32), **post)
def frame(T, out=None, w=None):
    t1 = time.time(); n, A = pose_(T); t2 = time.time(); rgb, dist = AI.grab(SC); t3 = time.time(); im = finish_(T, A, rgb, dist, AI.camera(cam, SC))
    if out: cv2.imwrite(out, im, [cv2.IMWRITE_JPEG_QUALITY, 95])
    print(f'{n} {T:.3f} set {t2 - t1:.1f} render {t3 - t2:.1f} air {time.time() - t3:.1f} mean {im.mean():.0f}', flush=True); return im
if MODE == 'stills':
    ims = [frame(round((CUT[q.split(':')[0]] + float(q.split(':')[1])) * 24) / 24) for q in sys.argv[2].split(',')]; c = min(len(ims), int(os.environ.get('COLS', 5))); ims += [np.zeros_like(ims[0])] * (-len(ims) % c); cv2.imwrite(sys.argv[3], np.vstack([np.hstack(ims[i:i + c]) for i in range(0, len(ims), c)]), [cv2.IMWRITE_JPEG_QUALITY, 88])
if __name__ == '__main__' and MODE == 'render':                              # python3 shots.py render A B : pictures A..B. Slow moments: every second picture is made from its neighbours, but only where that is safe
    import between as BT
    os.makedirs(P + '/out/fr', exist_ok=True); SC.cycles.samples = int(os.environ.get('SPP', 2)); FB_ = [round(CUT[q] * 24) for q in CUT] + [round(END * 24)]; name = lambda i: f'{P}/out/fr/g_{i:04d}.jpg'; A_, B_ = int(sys.argv[2]), int(sys.argv[3]); LIM = float(os.environ.get('LIM', .165)); cost = {}
    def real(i):
        t1 = time.time(); n, A = pose_(i / 24); C_ = AI.camera(cam, SC); rgb, dist = AI.grab(SC); return i, n, A, rgb, dist, C_, time.time() - t1
    def save(i, im): cv2.imwrite(name(i) + '.tmp.jpg', im, [cv2.IMWRITE_JPEG_QUALITY, 92]); os.replace(name(i) + '.tmp.jpg', name(i))
    for a, b in zip(FB_[:-1], FB_[1:]):
        a, b = max(a, A_), min(b, B_); prev = None; i = a; bad = 0
        while i < b:
            if os.path.exists(name(i)) and prev is None and all(os.path.exists(name(j)) for j in range(i, min(b, i + 3))): i += 1; continue
            t1 = time.time(); how = 'real'
            if prev is None: r = real(i); save(i, finish_(i / 24, r[2], r[3], r[4], r[5])); prev = r; print(f'{r[1]} {i} real {time.time() - t1:.1f}', flush=True); i += 1; continue
            if i + 1 < b and bad < 3:                                             # try: picture i+1 for real, picture i between i-1 and i+1
                n, A = pose_(i / 24); C_ = AI.camera(cam, SC); A = dict(A); r = real(i + 1); m, d = BT.mid((prev[3], prev[4]), (r[3], r[4]))
                if BT.mid.score <= LIM: pose_(i / 24) if False else None; im = finish_(i / 24, A, m, d, C_); how = f'made {BT.mid.score:.3f}'; bad = 0
                else: q = real(i); im = finish_(i / 24, q[2], q[3], q[4], q[5]); how = f'REAL {BT.mid.score:.3f}'; bad += 1
                save(i, im); save(i + 1, finish_((i + 1) / 24, r[2], r[3], r[4], r[5])); prev = r; print(f'{r[1]} {i} {i + 1} {how} {time.time() - t1:.1f}', flush=True); i += 2; continue
            r = real(i); save(i, finish_(i / 24, r[2], r[3], r[4], r[5])); prev = r; bad = bad + 1 if bad < 14 else 0; print(f'{r[1]} {i} real {time.time() - t1:.1f}', flush=True); i += 1
    print('PART DONE', flush=True)
if MODE == 'what_': frame(.05); [print(q, what(cam.location, cam.matrix_world.to_3x3() @ Vector((0, y_, -1)))) for q, y_ in (('low', -.80), ('lower', -.74), ('mid', -.5))]
if MODE == 'foot':
    FTO.pose(FT0(0, 0, 0, 0)); bpy.context.view_layer.update(); c = np.array([FTO.o.matrix_world @ v.co for v in FTO.o.data.vertices]); print('foot box', c.min(0).round(1), c.max(0).round(1), 'DP', DP, 'low part', c[c[:, 2] < c[:, 2].min() + 6].min(0).round(1), c[c[:, 2] < c[:, 2].min() + 6].max(0).round(1))
if MODE == 'near':
    bpy.context.view_layer.update()
    for o in TOWN:
        if o.type != 'MESH' or not o.data or not len(o.data.vertices): continue
        c = [o.matrix_world @ Vector(q) for q in o.bound_box]; lo = [min(q[k] for q in c) for k in range(3)]; hi = [max(q[k] for q in c) for k in range(3)]
        if lo[0] < -4.2 and hi[0] > -6.2 and lo[1] < 5.5 and hi[1] > 2.2 and lo[2] < 6 and max(hi[k] - lo[k] for k in range(3)) < 60: print(o.name, [round(q, 1) for q in lo], [round(q, 1) for q in hi])
    for i, r in enumerate(H['ropes'][:44]): print(i, [round(float(q), 1) for q in r], end=' ')
    print(); [print(k, e['o'].name, round(e['W'], 1), round(max(v[2] for v in e['o'].bound_box), 1), [round(q, 1) for q in e['o'].matrix_world.translation]) for k, e in list(H['house'].items())[:22]]
