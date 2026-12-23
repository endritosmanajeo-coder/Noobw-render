# SANTA PICKED THE WRONG HOUSE (Noob W 2.0, p33, for 25 December). The bad house of p32 has a new stovepipe. It is not a stovepipe, it is its nose. About 22 s, 12 shots, loops.
#   python3 shots.py stills [i,j] | render a b | list | none
import sys, time, os, json, math, random; sys.path.insert(0, '/home/claude/bl')
P32 = open('/home/claude/p32/shots.py').read(); _hd = P32[:P32.index('# ================================================================ shots')].replace("P = '/home/claude/p32'", "P = '/home/claude/p33'"); exec(compile(_hd, 'town', 'exec'))
import winter as WN
SA = WN.santa(); CH.append(SA); import face3d as F3; [F3.upgrade(k_) for k_ in (N, DA, MO, SA)]; RG.only([o for c in CH for o in c.root.children_recursive] + [PL] + list(PL.children)); WN.snow_on(1.0); SNOW = WN.Snow(430); GF = WN.gifts(34); SM, SMH = WN.snowman(); PIPE = WN.Pipe(); HAT2 = WN._hat(N.neck, next(m_ for m_ in D.materials if m_.name.startswith('santa_red')), next(m_ for m_ in D.materials if m_.name.startswith('santa_fur'))); HAT2.location = (0, .04, .10); HAT2.scale = (1.08, 1.08, 1.05)
HATF = WN._hat(None, next(m_ for m_ in D.materials if m_.name.startswith('santa_red')), next(m_ for m_ in D.materials if m_.name.startswith('santa_fur'))); show_ = lambda e, on: [setattr(o, 'hide_render', not on) for o in e.children_recursive]
SMO = [o for o in SM.children_recursive if o.type == 'MESH']; RG.only([o for c in CH for o in c.root.children_recursive] + [PL] + list(PL.children) + SMO + list(HATF.children_recursive))
LIT_ = lambda more: RG.only([o for c in CH for o in c.root.children_recursive] + [PL] + list(PL.children) + SMO + list(HATF.children_recursive) + more)
# ---- strings of bulbs: on the bad house, on Noob's house, and across the street instead of the flags
_x = XH; _w = 12.6; _z = 8.2; _g = _w / 2 * .86
for a_, b_ in (((-_w / 2 - .7, -13.75, _z - .45), (0, -13.75, _z + _g + .35)), ((0, -13.75, _z + _g + .35), (_w / 2 + .7, -13.75, _z - .45))): WN.bulbs('xl_gable', [a_, b_], .95, .20, XH.jaw)
for x_ in (-3.0, 3.0): WN.bulbs('xl_eye', [(x_ - 2.25, -12.95, 2.1), (x_ - 2.25, -12.95, 7.1), (x_ + 2.25, -12.95, 7.1), (x_ + 2.25, -12.95, 2.1)], .95, .16, XH.jaw)
WN.bulbs('xl_door', [(-2.9, -6.85, .5), (-2.9, -6.85, 7.7), (2.9, -6.85, 7.7), (2.9, -6.85, .5)], .95, .17, XH.e)
_n = 16.6; _q = 6.2 * .66
for a_, b_ in (((-6.9, -7.2, _n - .5), (0, -7.2, _n + _q + .35)), ((0, -7.2, _n + _q + .35), (6.9, -7.2, _n - .5))): WN.bulbs('nl_gable', [a_, b_], .95, .20, NH.e)
WN.bulbs('nl_mid', [(-6.3, -6.5, 8.3), (-2.1, -6.5, 7.7), (2.1, -6.5, 7.7), (6.3, -6.5, 8.3)], .95, .17, NH.e)
for i_, y_ in enumerate((-6, 9, 24, 37, 52, 66, 82)): WN.bulbs(f'street{i_}', [(-11.4, y_, 16.0 + .8 * (i_ % 2)), (0, y_ + .4, 12.6), (11.4, y_, 16.4 - .8 * (i_ % 2))], 1.15, .22, hang=.5)
STRB = [o for o in D.objects if o.name.startswith('bd_street')]
hide0 = [o for o in D.objects if o.name.startswith('bd_flags')]
for o in hide0: o.location = (0, 0, -300)
def pine(x, y, h=9.0):
    """a decorated tree for the street"""
    K = BT.Kit('pine'); lf = WN.mk('pineleaf', '#2f7d46', .9, .2); K.add(BT.lathe([(0, 0), (.5, 0), (.42, 1.4), (0, 1.4)], 12), m['bark']); r = random.Random(8)
    for i in range(5): z0 = 1.0 + i * h * .16; R = 3.0 * (1 - i / 5.6); K.add(BT.lathe([(0, z0), (R, z0 - .1), (R * .92, z0 + .25), (R * .30, z0 + h * .24), (0, z0 + h * .25)], 22), lf)
    bm_ = WN._bm(); ks = list(WN.BC)
    for i in range(46): u = i / 46; z = 1.1 + u * h * .80; R = 3.05 * (1 - u * .92); a = i * 1.15; K.add(BT.ball(10), bm_[ks[i % 5], i % 2], T_M(R * .93 * math.cos(a), R * .93 * math.sin(a), z, s=.17))
    K.add(BT.ball(16), WN.mk('bulb_star', '#ffd95a', .4, .3, emit=5.0), T_M(0, 0, h * 1.03 + .3, s=(.5, .5, .5))); o = K.make(); o.location = (x, y, 0); return o
T_M = BT.T; PINE = pine(0, 88)
for m_ in D.materials:                                                     # dust is snow here
    if 'dust' in m_.name and m_.use_nodes and m_.node_tree.nodes.get('Principled BSDF'):
        i_ = m_.node_tree.nodes['Principled BSDF'].inputs['Base Color']; [m_.node_tree.links.remove(l_) for l_ in list(i_.links)]; i_.default_value = (.90, .94, 1.0, 1)
for m_ in D.materials:
    try: m_.cycles.emission_sampling = 'NONE'
    except Exception: pass
VL = json.load(open(P + '/build/voices.json'))['lines'] if os.path.exists(P + '/build/voices.json') else {}
Y0 = 44.4; KY_ = 42.7; XX = -17.6; KX_ = 17.4; YB, YN = yaw_to(1, 0), yaw_to(-1, 0)
def J(*p): return XH.jaw.matrix_world @ Vector(p)
NOSE = [(0, -12.3, 3.9), (0, -14.1, 4.1), (0, -15.0, 5.9), (0, -15.05, 8.6), (0, -15.15, 10.9), (0, -15.3, 12.9)]
NOSE_DN = [(0, -12.3, 3.9), (0, -14.4, 4.4), (0, -15.7, 2.9), (0, -16.2, 0.0), (0, -16.4, -2.9), (0, -17.5, -4.7)]
def nose(T, bulge=None, amp=.75, wob=0.0, tip=(0, 0, 0), flare=0.0, dn=0.0):
    """tip = how far the end of the nose is moved (frame of the upper floor)"""
    bpy.context.view_layer.update(); n = len(NOSE) - 1; pts = [J(p[0] + tip[0] * (i / n) ** 1.6, p[1] + tip[1] * (i / n) ** 1.6, p[2] + tip[2] * (i / n) ** 1.6) for i, p in enumerate(tuple(lerp(a_, b_, dn) for a_, b_ in zip(P_, Q_)) for P_, Q_ in zip(NOSE, NOSE_DN))]; r0 = PIPE.r; PIPE.show(True); PIPE.set(pts, XH.jaw.matrix_world.to_3x3() @ Vector((1, 0, 0)), bulge, amp, wob, T)
    if flare > .01: co = np.empty(len(PIPE.me.vertices) * 3, np.float32); PIPE.me.vertices.foreach_get('co', co); co = co.reshape(-1, PIPE.n, 3); u = np.concatenate([np.linspace(0, 1, PIPE.R), np.ones(PIPE.I)]); f = 1 + flare * np.exp(-((u - 1) / .16) ** 2); c = np.concatenate([PIPE.C, np.repeat(PIPE.C[-1:], PIPE.I, 0)]); d_ = np.array(PIPE.dir); rel = co - c[:, None]; ax = (rel @ d_)[..., None] * d_; co = c[:, None] + ax + (rel - ax) * f[:, None, None]; PIPE.me.vertices.foreach_set('co', co.astype(np.float32).ravel()); PIPE.me.update()
    return PIPE.tip
def bad(T, op=0.0, pitch=0.0, roll=0.0, sq=0.0, z=0.0, **lk):
    XH.place(XX, Y0, z, YB, pitch, roll, sq); XH.open(op); XH.look(**dict(dict(pu=.9, slit=.42, glow=1.0, lid=.04), **lk))
def cross(c):
    """squint: both pupils to the middle"""
    XH.eyes[0]['p'].location.x += c; XH.eyes[1]['p'].location.x -= c
def world(T, night=.55, lamp=1.0, win=.9, snow=True, c=None, cars_off=True, **sn):
    sky('dusk', 'night', night, lamps=lamp, win=win); WN.twinkle(T); WA[7].body(0, -900, 0, 0); WA[7].legs.show(False); WA[KN].body(KX_, KY_, 0, YN); WA[KN].legs.show(False); WA[9].body(17.8, 56.4, 0, YN); WA[9].legs.show(False)
    if cars_off: nocars(24, 62)
    if snow: SNOW.set(T, c or (0, Y0, 12), **sn)
def eyes(lid=.12, gx=-.1, gz=-.1, **k): NH.look(**dict(dict(lid=lid, gx=gx, gz=gz, pu=1.0, brow=-.3, glow=.9), **k))
_pk1 = park
def park():
    _pk1(); TL.data.energy = 0; SNOW.off(); PIPE.show(False); SA.goo(False); show_(SA.hat, True); show_(HAT2, False); show_(HATF, False); SM.location = (0, -900, 0); SMH.location = (0, 0, 3.05); SMH.rotation_euler = (0, 0, 0); SM.rotation_euler = (0, 0, 0); MOON.location = (0, -900, 0); TUN.location = (0, 0, 0); TUN.hide_render = True; [setattr(o, 'hide_render', True) for o in TUNX]
    for g in GF: g.location = (0, -900, 0); g.scale = (1, 1, 1)
    for g in GOO: g.location = (0, -900, 0)
    MND.location = (0, -900, 0)
    MOON.scale = (1, 1, 1); TIS.show(False); blush(0)
def fling(T, t0, src, n0, n1, vel, spread=(6, 6, 5), g=22.0, floor=.3, seed=3, size=1.0, tmax=9):
    """gifts shot out of a point; they bounce once and lie still"""
    r = random.Random(seed)
    for i in range(n0, n1):
        o = GF[i]; q = [r.uniform(-1, 1) for _ in range(9)]; u = T - t0 - .10 * abs(q[8])
        if u < 0 or u > tmax: o.location = (0, -900, 0); continue
        v = Vector((vel[0] + spread[0] * q[0], vel[1] + spread[1] * q[1], vel[2] + spread[2] * q[2])); s_ = Vector(src); tf = (v.z + math.sqrt(max(0, v.z ** 2 + 2 * g * (s_.z - floor)))) / g; w = min(u, tf); p = s_ + v * w; p.z = s_.z + v.z * w - .5 * g * w * w; rot = w
        if u > tf: b = min(1.0, (u - tf) / .45); p += Vector((v.x, v.y, 0)) * .12 * b; p.z = floor + 1.5 * abs(math.sin(PI_ * b)) * (b < 1)
        up = 1 - clamp((u - tf) / .3); o.location = p; o.rotation_euler = (q[3] * 9 * rot * up, q[4] * 9 * rot * up, q[5] * 6 * rot); k = size * (.62 + .30 * q[6]); o.scale = (k, k, k)
MND = WN.place('snowmound', (lambda K: (K.add(BT.ball(28), WN.mk('snowball', '#f4f8ff', .9, .1)), K.mesh())[1])(BT.Kit('snowmound'))); MND.location = (0, -900, 0)
_gm = WN.mk('slime3', '#6fdc2f', .10, .8, emit=.14); GOO = [WN.place(f'goofly{i}', WN._slime(_gm)) for i in range(26)]
for o in GOO: o.rotation_mode = 'QUATERNION'; o.location = (0, -900, 0)
def goo(T, t0, src, seed=8):
    r = random.Random(seed)
    for o in GOO:
        q = [r.uniform(-1, 1) for _ in range(8)]; u = T - t0 - .06 * abs(q[6])
        if u < 0: o.location = (0, -900, 0); continue
        v = Vector((30 + 12 * q[0], 1 + 12 * q[1], 6 + 9 * q[2])); p = Vector(src) + v * u + Vector((0, 0, -13 * u * u)); vz = Vector((v.x, v.y, v.z - 26 * u)); o.location = p if p.z > .1 else (0, -900, 0); o.rotation_quaternion = vz.to_track_quat('X', 'Z'); k = .30 + .22 * q[3]; o.scale = (k * 2.1, k * .75, k * .75)
def santa(v, T, extra=None): return put(SA, {**B0, **v}, T, extra)
# ---- the inside of the nose: a slide far away from the town
def _path(s): return Vector((3.6 * math.sin(s * .105), -700 - .60 * s, 200 + 2.0 * math.cos(s * .085) - .10 * s))
def _tunnel():
    n, R = 34, 150; V = []
    for i in range(R):
        s = i * .62; c = _path(s); t_ = (_path(s + .1) - c).normalized(); x = Vector((1, 0, 0)); x = (x - t_ * x.dot(t_)).normalized(); y = t_.cross(x); r = 2.55 * (1 + .10 * math.sin(s * 2.1) + .05 * math.sin(s * 5.3 + 1)); V.append([tuple(c + x * r * (1 + .05 * math.sin(3 * a + s)) * math.cos(a) + y * r * math.sin(a)) for a in np.linspace(0, 2 * PI_, n, endpoint=False)])
    P_ = [[V[i][j] for i in range(R)] for j in range(n)]; K = BT.Kit('tunnel'); K.add(BT.grid(P_, True), WN.mk('snowtunnel', '#e0708c', .18, .7, emit=.10)); o = K.make(); ex = []; r = random.Random(6); hr = WN.mk('snowhair', '#3a2030', .7, .2); sl = WN.mk('slime2', '#7be33a', .10, .8, emit=.10); K = BT.Kit('nosehair')
    for i in range(95):
        s = r.uniform(2, 90); a = r.uniform(0, 2 * PI_); c = _path(s); t_ = (_path(s + .1) - c).normalized(); x = Vector((1, 0, 0)); x = (x - t_ * x.dot(t_)).normalized(); y = t_.cross(x); w = x * math.cos(a) + y * math.sin(a); p0 = c + w * 2.6; p1 = c + w * 1.75 + t_ * .5; p2 = c + w * 1.35 + t_ * 1.3; K.add(BT.tube([tuple(p0), tuple(p0.lerp(p1, .5) - t_ * .1), tuple(p1), tuple(p2)], [.10, .085, .06, .015], 7), hr)
    ex.append(K.make()); K = BT.Kit('nosegoo')
    for i in range(46): s = r.uniform(2, 90); a = r.uniform(0, 2 * PI_); c = _path(s); t_ = (_path(s + .1) - c).normalized(); x = Vector((1, 0, 0)); x = (x - t_ * x.dot(t_)).normalized(); y = t_.cross(x); w = x * math.cos(a) + y * math.sin(a); q = c + w * 2.35; k = r.uniform(.25, .8); K.add(BT.ball(12), sl, T_M(q.x, q.y, q.z, s=(k, k * .8, k * .7)))
    ex.append(K.make()); return o, ex
TUN, TUNX = _tunnel()
class Tissue:
    NU, NV = 41, 25
    def __init__(s):
        n, k = s.NU, s.NV; F = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(k - 1) for j in range(n - 1)]; me = D.meshes.new('tissue'); me.from_pydata([(j * .01, i * .01, 0) for i in range(k) for j in range(n)], [], F); me.materials.append(WN.mk('snowtissue', '#ffffff', .9, .1, emit=.06)); [setattr(q, 'use_smooth', True) for q in me.polygons]; s.me = me; s.o = D.objects.new('tissue', me); bpy.context.scene.collection.objects.link(s.o); md = s.o.modifiers.new('th', 'SOLIDIFY'); md.thickness = .05; s.show(False)
    def show(s, on): s.o.hide_render = not on
    def set(s, T, HL, HR, w=0.0, puff=0.0, flap=0.0, size=3.0, away=None):
        """HL, HR = the two hands (world); the end of the nose comes from PIPE"""
        s.show(True); u = np.linspace(-1, 1, s.NU)[None, :]; v = np.linspace(0, 1, s.NV)[:, None]; a, b = np.array(HL), np.array(HR); mid = (a + b) / 2; ax = (b - a) / 2; top = mid + u[..., None] * ax * 1.02; sag = -.22 * (1 - u ** 2) * (1 - v); rip = (.10 + .10 * flap) * np.sin(5 * u + 4 * v + T * 9) * (.25 + v) + .07 * np.sin(11 * u - T * 6) * v
        nrm = np.cross(ax / np.linalg.norm(ax), np.array([0, 0, 1.0])); nrm = nrm * (np.sign(nrm @ np.array(away)) if away is not None else 1); rip = np.abs(rip) + .28 * v if away is not None else rip; P0 = top + np.stack([0 * u * v, 0 * u * v, sag - size * v * (1 - .10 * np.abs(u))], -1) + nrm * (rip + flap * .9 * v ** 1.5)[..., None]
        d = np.array(PIPE.dir); tip = np.array(PIPE.tip); side = np.array([0, 1.0, 0]); side = side - d * side.dot(d); side /= np.linalg.norm(side); up = np.cross(d, side); ph = u * np.pi * .985; al = 1.25 - 3.1 * v; r = np.where(v < .30, 1.70 * np.sqrt(np.clip(v / .30, 0, 1)), 1.70 + .38 * np.clip((v - .30) / .70, 0, 1) ** 1.5); al = np.where(v < .30, .95 + .35 * (1 - (v / .30) ** 2), .95 - 2.7 * (v - .30) / .70)
        wr = 1 + (.045 + .06 * np.clip(v - .3, 0, 1)) * np.sin(9 * ph + 2 * np.sin(7 * v)) + .03 * np.sin(17 * ph + 11 * v); r = r * wr * (1 + .55 * puff * np.exp(-((v - .22) / .26) ** 2)); al = al + 1.25 * puff * np.exp(-(v / .30) ** 2) + .06 * np.sin(6 * ph + T * 14) * puff
        P1 = tip + (al[..., None] * d) + r[..., None] * (np.cos(ph)[..., None] * -up + np.sin(ph)[..., None] * side); e = eio(w); co = P0 * (1 - e) + P1 * e; s.me.vertices.foreach_set('co', co.reshape(-1, 3).astype(np.float32).ravel()); s.me.update()
TIS = Tissue(); BLU = [WN.place(f'blush{i}', _bl) for i, _bl in enumerate([(lambda K: (K.add(BT.ball(24), WN.mk('snowblush', '#ff7f9f', .9, .1, emit=.35)), K.mesh())[1])(BT.Kit('blush'))] * 2)]
for q_, o_ in zip((-1, 1), BLU): o_.parent = XH.jaw; o_.location = (q_ * 4.9, -13.12, .62); o_.scale = (0, 0, 0)
def blush(k):
    for o_ in BLU: o_.scale = (1.15 * k, .22 * k, .62 * k); o_.hide_render = k < .02
TL = light('POINT', (0, 0, -90), 0, (1.0, .74, .70), .5, name='tl'); TL.visible_camera = False
def _moon():
    K = BT.Kit('snowmoon'); mm = WN.mk('snowmoon', '#fff3cf', .9, .1, emit=1.15); mc = WN.mk('snowmoon2', '#ecd9a6', .9, .1, emit=.95); K.add(BT.lathe([(0, 0), (30, 0), (30, .4), (0, .4)], 72), mm); r = random.Random(2)
    for i in range(9): a = r.uniform(0, 6.28); d = r.uniform(4, 22); K.add(BT.lathe([(0, 0), (1, 0), (1, .1), (0, .1)], 26), mc, T_M(d * math.cos(a), d * math.sin(a), .42, s=(r.uniform(1.6, 4.6),) * 2 + (1,)))
    return K.make()
MOON = _moon()
# ================================================================ shots
def roofpos(u=0.0): bpy.context.view_layer.update(); return J(0, lerp(-10.7, -13.9, u), 14.30)
def climb(T, t):
    """Santa stands on the rim, laughs, hops up and drops in: he fits exactly as far as his belt"""
    tip = PIPE.tip; ho = sum(bump(abs(t - q), .10) for q in (.18, .46, .76)) * (t < 1.1); cr = eio(seg(t, 1.08, 1.26)) * (1 - eio(seg(t, 1.27, 1.36))); u = t - 1.30; z = 0.0; fly = 0.0
    if u > 0: z = max(-2.25, 17.3 * u - 39.2 * u * u); fly = eio(seg(u, 0, .12))
    im = t - 1.845; sp = math.exp(-im * 7) * math.cos(im * 30) if im > 0 else 0.0
    return dict(x=tip.x, y=Y0, z=tip.z + .02 + z - .30 * sp * (im > 0), ry=yaw_to(1, -.12), w=.8 + .3 * eio(seg(im, .02, .12)), mc=lerp(1.0, .1, eio(seg(im, .02, .14))), mw=1.1, blush=.6, by=.3 + .5 * eio(seg(im, .02, .12)), aL=lerp(lerp(.45 + .25 * ho, .5, cr), 2.75, fly), aR=lerp(lerp(2.35 + .30 * math.sin(T * 13), .5, cr), 2.75, fly), sL=lerp(1.15, .3, max(cr, fly)), sR=.35, hs=-.22 * cr - .05 * ho, sq=.06 * cr + .05 * ho + .10 * sp * (im > 0), lean=-.07 * ho + .16 * cr, kL=.5 * cr, kR=.5 * cr, tilt=.10 * math.sin(T * 6.5) * (t < 1.0), gx=0.0, gy=-.05)
def cam0(k): return (lerp(18.5, 14.5, k), lerp(40.0, 42.6, k), lerp(13.6, 17.5, k)), (-10.0, Y0, lerp(19.3, 20.2, k)), lerp(34.5, 38.0, k)
def s0(T, t, d):
    """HOOK: the house opens its eyes under his boots"""
    world(T, c=(0, Y0, 16)); op = eio(seg(t, .28, .36)); im = t - 1.845; gr = eio(seg(im, .05, .5)); hit = bump(im, .12) * (im > 0); bad(T, 1.5 + 7.0 * gr + 4 * hit, sq=.03 * hit, lid=lerp(.98, .04, op), gz=.95 * op, brow=.25 + .5 * gr, up=.35 * op + .4 * hit, pu=.9 - .25 * hit); eyes(lid=.95); nose(T, bulge=.90 if im > 0 else None, amp=.38 + .25 * hit, wob=.05 * hit, flare=.25 * hit); v = climb(T, t); santa(v, T, talk('01', T, .6, 1.2))
    WA[KN].body(0, -900, 0, 0); k = eio(t / d); p, q, le = cam0(k); shoot(p, q, le, .22 * bump(t - .32, .16) * (t > .32) + .20 * hit, T=T, roll=lerp(.04, -.02, k)); light_((v['x'], Y0, v['z'] + 2.4), p, 460, 1000, 190, rc=(.6, .75, 1.0)); xl((6, 40, 6), (-11, Y0, 14), 3000)
def s1(T, t, d):
    """he is stuck. This... is not a chimney"""
    world(T, c=(-4, Y0, 26)); le = LN['02'] + VL['02']['len'] - CUT['s1']; gu = [seg(t, le - .01, le + .08), seg(t, le + .17, le + .28)]; dn = .45 * eio(gu[0]) + 3.2 * eio(gu[1]); bad(T, 3 + 4 * bump(abs(t - le - .05), .1), lid=.04, gz=.95, brow=.6); eyes(lid=.3, gz=.4); wg = math.sin(T * 14) * (t < le); gp = bump(abs(t - le - .05), .07) + bump(abs(t - le - .23), .07); nose(T, bulge=.90 - .08 * eio(gu[1]), amp=.38 + .20 * gp, flare=.22 * gp, wob=.02 * (1 + math.sin(T * 20)), tip=(.25 * wg, 0, 0)); tip = PIPE.tip
    dq = dict(w=lerp(.8, 1.1, seg(t, .1, .4)), es=1.05, pu=.95, by=lerp(.2, .9, seg(t, .1, .5)), bt=.5 * seg(t, .1, .5), mc=lerp(.6, -.5, seg(t, .1, .5)), x=tip.x, y=Y0 + .25 * wg, z=tip.z - 2.25 - dn, ry=yaw_to(1, -.1), aL=2.7 + .2 * math.sin(T * 9), aR=2.7 - .2 * math.sin(T * 9), sL=.2, sR=.2, gy=.7 if .1 < t < 1.0 else -.2, tilt=.10 * wg, yaw=.12 * math.sin(T * 5)); santa(dq, T, dict(talk('02', T, .6, 1.0), **(dict(o=1.1, w=1.2, pp=.95 * seg(t, le, le + .10)) if t > le else {})))
    if gu[1] > .3:                                                         # his hat stays behind and spins
        show_(SA.hat, False); show_(HATF, True); u = t - le - .22; HATF.location = (tip.x + 1.5 * u, Y0 + 1.0 * u, tip.z + .3 + 7 * u - 8 * u * u); HATF.rotation_euler = (3 * u, 5 * u, 14 * u); HATF.scale = (1.15,) * 3
    if gu[1] >= 1: SA.root.location = (0, -900, 0)
    k = eio(t / d); p = (lerp(tip.x + 7.5, tip.x + 6.2, k), lerp(40.6, 42.4, k), lerp(tip.z + 3.4, tip.z + 2.6, k)); shoot(p, (tip.x, Y0, tip.z + lerp(.9, .5, k)), lerp(24, 27, k), .05 * (gu[0] > 0) * bump(max(0, t - le), .1), T=T, roll=lerp(-.06, .05, k)); light_((tip.x, Y0, tip.z + 2), p, 460, 900, 200, rc=(.6, .75, 1.0))
def s2(T, t, d):
    """a slide full of hair and goo: feet first, we ride in front of him"""
    sky('night', lamps=0, win=0); TUN.hide_render = False; [setattr(o, 'hide_render', False) for o in TUNX]; s_ = 8 + 36 * t; c = _path(s_); f = (_path(s_ + .5) - c).normalized(); show_(SA.hat, False); sw = math.sin(T * 17); bank = -.55 * math.sin(s_ * .105); side_ = Vector((0, 0, 1)).cross(f).normalized(); base = c + side_ * (1.1 * math.sin(bank)) + Vector((0, 0, -2.48 + .55 * (1 - math.cos(bank)) + .10 * abs(math.sin(T * 13))))
    santa(dict(w=1.2, es=1.18, pu=.8, by=1.0, bt=.9, x=base.x, y=base.y, z=base.z - 1.35, ry=yaw_to(f.x, f.y), lean=-.34, tilt=-.3 * bank, side=.8 * bank, aL=2.45 + .35 * sw, aR=2.45 - .35 * sw, sL=.45, sR=.45, lL=1.42 + .16 * math.sin(T * 23), lR=1.42 - .16 * math.sin(T * 23), mw=1.25), T, dict(talk('03', T, .9, 1.25), o=lerp(1.0, 1.25, .5 + .5 * math.sin(T * 31)), pp=.80 + .18 * math.sin(T * 19)))
    q = _path(s_ + 8.2); g = _path(s_ + 7.3); p = q + Vector((.25 * math.sin(T * 5), 0, .95)); shoot(tuple(p), tuple(base + Vector((0, 0, 2.0))), 17.0, .06, T=T, roll=.30 * math.sin(s_ * .105 + .6)); TL.location = g + Vector((0, 0, 1.5)); TL.data.energy = 620; light_(tuple(base + Vector((0, 0, 2.4))), tuple(p), 150, 120, 60)
def s3(T, t, d):
    """something is in its nose"""
    t, d = t * 1.67 / d, 1.67
    world(T, c=(-2, Y0, 14)); u = lerp(.93, .10, eio(seg(t, .0, .85))); sn = [bump(abs(t - q), .07) for q in (.98, 1.22)]; tw = max(sn); bad(T, 2.5 + 3 * tw + 6 * eio(seg(t, 1.35, d)), pitch=-.02 - .05 * eio(seg(t, 1.35, d)) - .02 * tw, lid=[lerp(.04, .42, eio(seg(t, .85, 1.0)))] * 2, gz=lerp(.85, -.05, eio(seg(t, .0, .85))), brow=-.8 * eio(seg(t, .7, 1.0)), up=.3); cross(.95 * eio(seg(t, .30, .85))); eyes(); nose(T, bulge=u, amp=.85 if t < .9 else .55 + .3 * tw, wob=.03 + .05 * tw, tip=(.5 * math.sin(T * 26) * tw, -.3 * tw, .4 * tw))
    k = eio(t / d); p = (lerp(8.0, 3.8, k), lerp(42.0, 43.8, k), lerp(17.0, 14.0, k)); shoot(p, (-11, Y0, lerp(16.0, 14.4, k)), lerp(20, 21.5, k), .06 * tw, T=T, roll=lerp(-.04, .03, k)); xl((5, 41, 7), (-11, Y0, 14), 3000)
def noob_yard(T, v, ex=None): return put(N, {**B0, **v}, T, ex)
def s4(T, t, d):
    """the hat lands on his head. That is not a chimney, that is its nose"""
    t, d = t * 1.66 / d, 1.66
    world(T, c=(8, Y0, 6)); bad(T, 5, lid=.3); nose(T); SM.location = (9.4, 48.6, .0); SM.rotation_euler = (0, 0, yaw_to(-1, -.3)); la = .30; f = seg(t, 0, la); sq = bump(t - la, .10) * (t > la); show_(HATF, t < la); show_(HAT2, t >= la)
    HATF.location = (7.6 - .4 * (1 - f), 43.0, 3.2 + 7.5 * (1 - f)); HATF.rotation_euler = (.3, .5 * (1 - f), 5 * f); HATF.scale = (.92,) * 3; lk = eio(seg(t, .38, .5)) * (1 - eio(seg(t, .62, .74)))
    noob_yard(T, dict(w=lerp(.85, 1.15, seg(t, .5, .7)), es=1.1, pu=.9, by=.95, bt=.8, mc=-.45, pp=.9 * bump(t - .74, .30) * (t > .74), x=7.6, y=43.0, z=.05, ry=yaw_to(-1, -.42), hs=-.16 * sq, sq=.08 * sq, gy=-.9 * lk, gx=.35 * (1 - lk), aL=.2, aR=lerp(.2, 1.5, eio(seg(t, .60, .74))), sR=.45, eR=.05, lean=.06 - .10 * bump(t - .72, .15) * (t > .72)), dict(talk('04', T, .6, 1.15))); eyes(lid=.05, gx=-.2, gz=-.1, pu=.9, brow=-.9 * seg(t, .7, .9), up=.4 * seg(t, .7, .9))
    k = eio(seg(t, .25, d)); p = (lerp(-1.0, 1.9, k), lerp(38.6, 40.2, k), lerp(2.2, 3.0, k)); shoot(p, (lerp(9.6, 8.5, k), lerp(44.4, 43.6, k), lerp(4.9, 4.2, k)), lerp(22, 28, k), T=T, roll=lerp(.03, -.03, k)); light_((7.6, 43, 3), p, 380, 700, 130, rc=(.6, .75, 1.0)); FACING.append(('noob', N, p))
def ah(t):
    """the three breaths in: (mouth angle, how far the house leans back, wind)"""
    A_ = [(0.10, .80, 15, .05, .35), (1.00, 1.85, 28, .11, .70), (2.05, 3.05, 46, .24, 1.0)]; o = 4.0; pi = .02; w = 0.0
    for a, b, op, le, wi in A_:
        u = eio(seg(t, a, b)); rl = 1.0 if wi == 1.0 else 1 - eio(seg(t, b, b + .16)); o = max(o, op * u * rl); pi = max(pi, le * u * rl); w = max(w, wi * math.sin(PI_ * clamp((t - a) / (b - a) * .98)) ** .5 * (a <= t <= b) if wi < 1 else wi * eio(seg(t, a, a + .3)) * (t < b))
    return o, pi, w
def cam5(k): return (lerp(13.6, 12.8, k), lerp(46.6, 47.9, k), lerp(3.3, 4.1, k)), (-6.0, lerp(45.2, 46.6, k), lerp(7.4, 8.4, k)), lerp(18.0, 19.5, k)
def yard5(): clear((11.0, 46.4), 2.9); clear((-10.2, 45.6), 6.2)
POLE = Vector((7.9, 48.4, 3.9))
def s5(T, t, d):
    """ah... aah... aaaah: snow, presents and the snowman's head fly in; he runs against it, then hangs on the lamp like a flag"""
    t, d = t * 3.5 / d, 3.5
    o, pi, w = ah(t); hold = t > 3.08; world(T, c=(3, Y0, 9), suck=w if not hold else 0, mouth=(-9.5, Y0, 9.5), away=(1, .06, .02), fall=4.6 if not hold else 1.2); bad(T, o + 1.2 * math.sin(T * 40) * w, pitch=-pi, sq=-.10 * seg(t, 2.05, 3.0), lid=lerp(.30, .97, eio(seg(t, 1.7, 2.4))), brow=-.9, up=.5, gz=.5); cross(.9); nose(T, bulge=.10, amp=.6 + .5 * w, wob=.05 * w, tip=(0, 1.2 * w, .6 * w)); show_(HAT2, True); WA[KN].body(0, -900, 0, 0); yard5()
    fl = eio(seg(t, 1.98, 2.30)); fw = math.sin(T * 19); tn = eio(seg(t, .86, 1.02)); rn = T * 21
    if t < 1.98:
        x = lerp(7.0, 6.2, eio(seg(t, .15, .8))) - 1.3 * eio(seg(t, 1.0, 1.9)); y = lerp(45.0, 46.4, seg(t, .9, 1.98)); run = tn * (t > .9)
        noob_yard(T, dict(x=x, y=y, z=.05 + .10 * abs(math.sin(rn)) * run, ry=yaw_to(-1, -.1) + (yaw_to(1, .02) - yaw_to(-1, -.1)) * tn, w=1.2, es=1.12, pu=.85, by=.95, bt=.9, mc=-.7, o=.9 * tn, pp=.65 * tn, lean=lerp(-.22 * w, .42, tn), aL=lerp(.7 * w, .9 + 1.0 * math.sin(rn), tn), aR=lerp(.7 * w, .9 - 1.0 * math.sin(rn), tn), sL=.3, sR=.3, lL=1.05 * math.sin(rn) * run, lR=-1.05 * math.sin(rn) * run, kL=(.5 - .5 * math.cos(rn)) * run, kR=(.5 + .5 * math.cos(rn)) * run))
    else: hang(T, fl, fw)
    SM.location = (1.2, 42.2, 0); SM.rotation_euler = (0, 0, yaw_to(1, .3)); u = seg(t, 1.25, 1.85)
    if u > 0: q = Vector((1.2, 42.2, 3.05)).lerp(Vector((-9.0, Y0, 9.5)), u ** 1.8) + Vector((0, 0, 2.0 * math.sin(PI_ * u))); bpy.context.view_layer.update(); SMH.location = SM.matrix_world.inverted() @ q; SMH.rotation_euler = (0, 9 * u, 0)
    if u >= 1: SMH.location = (0, 0, -60)
    for i in range(9):                                                     # presents slide over the snow into the mouth
        r = random.Random(i + 40); a = Vector((r.uniform(1, 8), Y0 + r.uniform(-7, 5), .1)); t0 = 1.05 + .14 * i; v = clamp((t - t0) / .75); g_ = GF[i]; q = a.lerp(Vector((-9.4, Y0, 9.3)), v ** 2.0); g_.location = q if v < 1 else (0, -900, 0); g_.rotation_euler = (5 * v * r.uniform(-1, 1), 6 * v, 4 * v); s_ = .75 * (1 - .4 * v); g_.scale = (s_, s_, s_)
    k = eio(t / d); p, q, le = cam5(k); shoot(p, q, le, .05 * w, T=T, roll=lerp(-.03, .05, k)); light_((6.4, 47, 3.4), p, 260, 800, 150, rc=(.6, .75, 1.0)); xl((6, 38, 6), (-10, Y0, 12), 3600); FACING.append(('noob', N, p)) if t > 1.1 else None
def hang(T, fl, fw, away=-1.0):
    """he holds on to the lamp, the wind pulls him towards the mouth: we see his face"""
    co = POLE + Vector((away * (1.5 + 1.1 * fl), -1.35, .25 + .35 * math.sin(T * 9) * fl)); noob_yard(T, dict(x=co.x, y=co.y, z=lerp(.6, co.z - .9, fl), ry=yaw_to(1, .05), w=1.2, es=1.15, pu=.8, by=1.0, bt=1.0, mc=-.8, pp=.85, lean=1.32 * fl, up=.55, lL=-.2 + .5 * fw, lR=-.2 - .5 * fw, kL=.4, kR=.4, aL=2.9, aR=2.9, sL=-.1, sR=-.1, o=1.0)); [N.reach(q, POLE + Vector((sy, -.34, sz)), None) for q, sy, sz in (('L', .42, -.70), ('R', -.42, .30))]
def s6(T, t, d):
    """CHOO: the same camera, everything comes back"""
    ho = eio(seg(t, .02, .09)); u = max(0.0, t - .07); sh = bump(u, .16) * (u > 0); world(T, c=(5, Y0, 9), wind=(38 * (u > 0), 0)); WA[KN].body(0, -900, 0, 0); gone([9]); yard5(); bad(T, lerp(46, 9 + 20 * bump(u, .10), ho), pitch=lerp(-.24, .34 * math.exp(-u * 3.2) * math.cos(u * 9), ho), sq=lerp(-.10, .16 * math.exp(-u * 5) * math.cos(u * 16), ho), lid=.99 if t < .5 else .5, brow=-.6, up=.2); nose(T, bulge=1.05 * seg(u, 0, .10) if u < .12 else None, amp=1.2, wob=.10 * bump(u, .25), tip=(0, -5.5 * bump(max(0, u - .06), .25) * (u > .06), -2.5 * bump(max(0, u - .06), .25) * (u > .06)), flare=.5 * bump(u, .2)); tip = PIPE.tip
    fling(T, CUT['s6'] + .09, (-8.5, Y0, 10), 0, 22, (27, 1, 8), (13, 13, 8), seed=11, size=.95); fling(T, CUT['s6'] + .12, tuple(J(0, -15.3, 13.3)), 22, 30, (17, 0, 24), (7, 9, 5), seed=5); show_(SA.hat, False); SA.goo(True); show_(HAT2, True); SM.location = (1.2, 42.2, 0); SM.rotation_euler = (0, 0, yaw_to(1, .3)); SMH.location = (0, 0, -60); goo(T, CUT['s6'] + .09, (-8.5, Y0, 10))
    if t < .09: hang(T, 1.0, math.sin(T * 19))
    elif u < .5: w = u / .30; a = POLE + Vector((-1.5, -2.05, -.4)); q = a.lerp(Vector((13.2, 45.2, 4.9)), min(1.6, w)); noob_yard(T, dict(x=q.x, y=q.y, z=q.z - .6, ry=yaw_to(1, -.4) + 5 * w, w=1.2, es=1.15, pu=.8, by=1, bt=1, o=1.1, pp=.95, lean=.9 + 4 * w, aL=2.4, aR=2.0, sL=.7, sR=.7, lL=.7, lR=-.6, up=.5, mc=-.8))
    if u > .06: w = u - .06; q = J(0, -15.3, 14.2) + Vector((10 * w, 2 * w, 44 * w - 9 * w * w)); santa(dict(x=q.x, y=q.y, z=q.z - 2, ry=yaw_to(1, 0), lean=.5, aL=2.9, aR=2.9, up=.5, o=1.2, w=1.2, es=1.15, pu=.8, by=1, bt=1, pp=.95, twist=6 * w), T)
    p, q, le = cam5(1.0); kb = eio(seg(u, 0, .12)); up_ = eio(seg(t, .22, .80)); p = (p[0] + 1.6 * kb, p[1], p[2] + .5 * kb); shoot(p, (lerp(q[0], -7.0, up_), lerp(q[1], 45.2, up_), lerp(q[2], 27.0, up_)), lerp(le, 17.0, kb), .55 * sh, T=T, roll=.05 + .09 * sh * math.sin(T * 40)); xl((6, 38, 6), (-11, Y0, 13), 3800); light_((p[0] - 5, 47, 4), p, 260, 800, 150, rc=(.6, .75, 1.0))
def s7(T, t, d):
    """ho ho hoooo, across the moon"""
    sky('night', lamps=1.0, win=1.0); WN.twinkle(T); u = t / d; MOON.location = (2.0 * 13, 88 + 240, 60 + 100); MOON.rotation_euler = (PI_ / 2 + .36, 0, 0); MOON.scale = (2.1, 2.1, 2.1); f = lambda w: Vector((lerp(-9.6, 11.6, w), 106 + 2 * w, 60.6 + 10.4 * w - 3.2 * (2 * w - 1) ** 2 + 2.2)); q = f(u); show_(SA.hat, False); SA.goo(True); rt = T * 5.0
    santa(dict(x=q.x, y=q.y, z=q.z - 2.4, ry=yaw_to(.75, -1), lean=.35 * math.sin(rt * .5), side=.8 * math.sin(rt * .7), aL=2.4 + .5 * math.sin(T * 11), aR=2.4 - .5 * math.sin(T * 11), sL=.6, sR=.6, lL=.5 * math.sin(T * 9), lR=-.5 * math.sin(T * 9), w=1.15, es=1.1, pu=.85, by=.8, mc=.6, mw=1.3), T, dict(talk('05', T, .8, 1.3)))
    r = random.Random(9)
    for i in range(16): g_ = GF[i]; w = u - .10 - .045 * i; a = f(w) + Vector((r.uniform(-1.6, 1.6), r.uniform(-2, 4), r.uniform(-1.8, 1.2) - 26 * max(0, u - .25 - .03 * i) ** 2)); g_.location = a; g_.rotation_euler = (T * r.uniform(-6, 6), T * r.uniform(-6, 6), 0); g_.scale = (.55,) * 3
    SNOW.set(T, (0, 104, 66), fall=7); p = (lerp(-1.0, 1.0, u), 88, 60); shoot(p, (lerp(-1.4, 2.6, u), 106, lerp(66.4, 68.6, u)), 24, .02, T=T, roll=lerp(.10, -.10, u)); light_(tuple(q + Vector((0, 0, 1))), p, 700, 1200, 260, rc=(1.0, .92, .7))
def s8(T, t, d):
    """presents for everybody"""
    t, d = t * 1.58 / d, 1.58
    world(T, cars_off=False, night=.58, win=.25 + .75 * eio(seg(t, .5, 1.3)), c=(0, 40, 18), fall=6); bad(T, 3, lid=.45, brow=-.5, gz=.3); nose(T); eyes(lid=.04, gz=.6, brow=-.4); show_(HAT2, True); r = random.Random(21)
    for i, g_ in enumerate(GF):
        x, y = r.uniform(-14, 14), r.uniform(16, 84); top = 0.0
        for k_, h_ in HO.items():
            c = h_['M'].translation
            if abs(c.x - x) < 6 and abs(c.y - y) < 6 and k_ != 7: top = h_['top'] - 1.2 if 'top' in h_ else 18
        t0 = r.uniform(-.35, .75); u = t - t0; z = max(top + .2, 46 - 34 * u - 3 * u * u); g_.location = (x, y, z) if u > -.2 else (0, -900, 0); k = 1 - clamp((46 - z) / 46); g_.rotation_euler = (3 * u * (z > top + .3), 4 * u * (z > top + .3), r.uniform(0, 6)); g_.scale = (1.05,) * 3
    for k_, w in WA.items():
        if k_ not in (KN, 7) and YK[k_] < 96: j = bump(max(0, t - .35 - .012 * YK[k_]), .25) * (t > .35 + .012 * YK[k_]); w.rise(.02 * j, jig=.7 * j, T_=T + k_); w.legs.show(False)
    K = eio(t / d); p = (lerp(2.5, -1.5, K), lerp(3, 12, K), lerp(33, 27, K)); shoot(p, (0, lerp(50, 58, K), lerp(5, 7, K)), lerp(20, 22, K), T=T, roll=lerp(.06, -.03, K))
def s9(T, t, d):
    """a flying Santa lands. Merry... Christmas"""
    t *= 1.10; d *= 1.10
    c = CUT['s9']; clear((7.7, 39.0), 1.4); world(T, c=(6, 42, 5)); bad(T, 3, lid=.35, brow=-.9, up=.2, gz=-.6, gx=.2); nose(T, wob=.015); show_(SA.hat, False); SA.goo(True); show_(HAT2, True); la = .16; f = seg(t, 0, la); po = eio(seg(t, .62, .86)); X_, Y_ = 5.0, 41.0; wr = math.sin(T * 24) * (t < .62)
    if t < .74: SA.root.rotation_mode = 'XYZ'; santa(dict(x=X_ + 3.0 * (1 - f), y=Y_, z=lerp(16, 2.75, f), ry=yaw_to(-.35, -1), lL=.25 * wr, lR=-.25 * wr, sL=.2, sR=.2, aL=2.4, aR=2.4, o=.2), T); SA.root.rotation_euler = (PI_ + .10 * wr, 0, yaw_to(-.35, -1))
    else: w = seg(t, .74, 1.0); santa(dict(x=X_, y=Y_, z=lerp(-1.0, .02, eio(w)) + .9 * math.sin(PI_ * w), ry=yaw_to(-.35, -1), w=.62, es=1.0, pu=.8, lu=.42, by=-.1, bt=.2, mc=-.35, mw=.9, aL=.12, aR=.12, sL=.12, sR=.12, tilt=-.05 + .05 * math.sin(T * 2), lean=.03, bob=.02 * math.sin(T * 3)), T, talk('06', T, .5, .9))
    MND.location = (X_, Y_, .0) if la <= t < .80 else (0, -900, 0); MND.scale = (2.1, 1.7, .42 * (1 - eio(seg(t, .74, .80)))); DU.set([(c + la / 1.1, X_, Y_, 2.0), (c + .72 / 1.1, X_, Y_, 1.5)], T); mo = seg(t, .1, .5); noob_yard(T, dict(x=9.0, y=43.4, z=.05, ry=yaw_to(-1, -.65), w=lerp(1.15, .9, seg(t, 1.0, 1.4)), es=1.1, pu=.9, by=.6, bt=.6 * (1 - seg(t, 1.6, 2.0)), mc=lerp(-.4, .7, seg(t, 1.7, 2.1)), gx=-.45, aL=.35 + .8 * bump(t - la, .2) * (t > la), aR=.35 + .8 * bump(t - la, .2) * (t > la), lean=-.14 * bump(t - la, .3) * (t > la), o=.7 * (la < t < .7)), None)
    eyes(lid=.1, gx=-.5, gz=-.8, brow=-.3); k = eio(t / d); p = (lerp(1.6, 2.4, k), lerp(31.2, 33.6, k), lerp(2.0, 2.9, k)); shoot(p, (lerp(6.8, 6.3, k), 42.6, lerp(3.6, 3.2, k)), lerp(22, 26, k), .18 * bump(t - la, .14) * (t > la), T=T, roll=lerp(-.03, .02, k)); light_((6, 41, 3), p, 420, 800, 150, rc=(.6, .75, 1.0))
def lady(T, v, ex=None): return put(MO, {**B0, **v}, T, ex)
def hands(L, R): MO.reach('L', L, None); MO.reach('R', R, None)
MF = yaw_to(-.10, -1); HIP = dict(sR=.95, eR=1.75, aR=.45)
def camM(k): return (lerp(4.4, 3.6, k), lerp(32.6, 33.6, k), lerp(2.5, 3.0, k)), (lerp(-5.3, -5.7, k), 43.6, lerp(6.9, 7.3, k)), lerp(22.3, 23.4, k)
def yardM(): clear((-8.8, 36.0), 4.2); clear((-9.5, 41.0), 1.6)
def ma(T, t, d):
    """Mom. A giant tissue. Bless you. Now... blow. One hand on her hip."""
    bw = LN['09'] + VL['09']['words'][1]['start'] - CUT['ma']; dn = eio(seg(t, .20, .85)); wp = seg(t, bw - .34, bw - .10); yardM(); world(T, c=(-2, 42, 9)); bad(T, 1.5, lid=.12, gz=-.85, gx=-.30, brow=lerp(.2, .9, dn), up=.25, pu=1.0); nose(T, dn=lerp(.35, 1.0, dn), wob=.012); blush(.6); tip = PIPE.tip; st = seg(t, 0, .60); x = lerp(1.7, tip.x + 3.9, eio(st)); y = lerp(48.0, Y0 - .6, eio(st)); w_ = walkv(T, 1.5) if st < 1 else {}; lk = eio(seg(t, .66, .84)); e = eio(wp)
    v = dict(x=x, y=y, z=.05, ry=lerp(yaw_to(-1, -1.1), MF, eio(seg(t, .35, .72))), w=.76, es=1.0, by=-.25, bt=-.35, mc=-.10, mw=1.0, gy=lerp(0, .25, lk), gx=lerp(0, -.45, lk), yaw=lerp(.10, -.42, lk), lean=.04 + .08 * bump(abs(t - bw + .15), .12), aL=1.35, aR=1.35, sL=.20, sR=.20)
    v.update({q: a for q, a in w_.items() if q in ('lL', 'lR', 'kL', 'kR')}); sp = {**talk('13', T, .7, 1.1), **talk('09', T, .75, 1.1)}; lady(T, v, sp); f = Vector((math.sin(v['ry']), -math.cos(v['ry']), 0)); rt = Vector((f.y, -f.x, 0)); c0 = Vector((x, y, lerp(3.55, 3.75, st))) + f * 1.62
    R0, L0 = c0 + rt * 1.25, c0 - rt * 1.25; R1 = Vector((tip.x + 1.62, Y0 - .75, tip.z - .10)); R = R0.lerp(R1, e); far_ = Vector((tip.x - 1.2, Y0 + .9, tip.z)); L = L0.lerp(Vector((x, y, 3.2)) + f * .8 - rt * 1.1, e)
    if e < .5: hands(R, L)
    else: v.update(HIP); v['gy'] = .25; lady(T, v, sp); MO.reach('L', R, None)
    TIS.set(T, L0.lerp(far_, e), R, wp, flap=1 - st * .8, size=2.5, away=f)
    o = GOO[0]; g = 1 - eio(seg(t, bw - .30, bw - .20)); o.location = tip + Vector((.1, 0, -.55 - .15 * math.sin(T * 9))); o.rotation_quaternion = Vector((0, 0, -1)).to_track_quat('X', 'Z'); o.scale = (.95 * g, .30 * g, .30 * g)
    k = eio(seg(t, .45, 1.20)); q0, q1, q2 = camM(0); p = tuple(Vector((-.4, 34.0, 3.4)).lerp(Vector(q0), k)); shoot(p, tuple(Vector((-1.4, 43.4, 3.9)).lerp(Vector(q1), k)), lerp(25, q2, k), T=T, roll=lerp(-.03, .02, k)); light_((-3.0, 43.6, 3.4), p, 460, 800, 170, rc=(.6, .75, 1.0)); xl((4, 36, 6), (-11, Y0, 12), 3400); FACING.append(('mom', MO, p))
def mb(T, t, d):
    """HOOONK"""
    b1 = seg(t, .05, .60); b2 = seg(t, .76, 1.14); pw = max(math.sin(PI_ * b1) ** .5 if 0 < b1 < 1 else 0, .85 * math.sin(PI_ * b2) ** .5 if 0 < b2 < 1 else 0); bl = b1 if t < .70 else b2; tr = math.sin(T * 52) * pw; yardM(); world(T, c=(3, 44, 9), wind=(22 * (pw > .1), 0)); bad(T, 1 + 2 * pw, pitch=.05 * pw, roll=.012 * tr, sq=-.07 * pw + .012 * tr, lid=lerp(.25, .99, eio(clamp(pw * 1.6))), gz=-.8, gx=-.3, brow=-1.0 * pw + .5 * (1 - pw), up=.2); nose(T, dn=1.0, bulge=lerp(.05, 1.0, bl) if 0 < bl < 1 else None, amp=.55 * pw + .15, wob=.05 * pw, tip=(.10 * tr, 0, .10 * tr)); blush(.6 + .5 * pw); tip = PIPE.tip
    sl = .50 * (.6 * b1 + .4 * b2); x = tip.x + 3.9 + sl; lady(T, dict(x=x, y=Y0 - .6, z=.05, ry=MF, w=lerp(.76, .5, pw), es=1.0, by=-.2, bt=-.4 - .4 * pw, mc=-.2, gx=-.4, yaw=lerp(-.42, .25, pw), tilt=.14 * pw, side=-.16 * pw + .02 * tr, lL=.22 * pw, lR=-.22 * pw, **HIP, aL=1.4)); R = Vector((tip.x + 1.62 + .50 * pw, Y0 - .75, tip.z - .10)); MO.reach('L', R, None); TIS.set(T, Vector((tip.x - 1.2, Y0 + .9, tip.z)), R, 1.0, puff=pw * (1 + .10 * math.sin(T * 47)))
    for k_, w in WA.items():
        if k_ not in (KN, 7) and YK[k_] < 96: w.rise(.02 * pw, jig=.8 * pw, T_=T + k_); w.legs.show(False)
    DU.set([(CUT['mb'] + .10, tip.x + .3, Y0 - 1.6, 1.5), (CUT['mb'] + .16, tip.x + .3, Y0 + 1.6, 1.5), (CUT['mb'] + .82, tip.x + .3, Y0 - 1.6, 1.2)], T); k = eio(t / d); p, q, le = camM(0); p = (p[0] - .5 * k, p[1] + .8 * k, p[2] - .5); shoot(p, q, le, .13 * pw, T=T, roll=.02 + .015 * tr); light_((-3.0, 43.6, 3.4), p, 440, 900, 170, rc=(.6, .75, 1.0)); xl((4, 36, 6), (-11, Y0, 12), 3400); FACING.append(('mom', MO, p))
def mc(T, t, d):
    """what do we say? ... thank you, Mom"""
    k = eio(t / d); b9 = LN['11'] - CUT['mc']; mw_ = b9 + VL['11']['words'][2]['start']; up_ = eio(seg(t, b9 - .25, b9 + .1)); sh_ = math.sin(T * 3.2); yardM(); world(T, c=(0, 44, 9)); tk = talk('11', T, .9, 1.0); bad(T, 1.2 + 11 * tk.get('o', 0), lid=lerp(.34, .22, up_), gz=lerp(-.85, -.75, up_), gx=lerp(-.30 + .35 * math.sin(t * 2.6), -.30, up_), brow=lerp(.95, .7, up_), up=.3, pu=1.12, roll=.025 * sh_); nose(T, dn=lerp(1.0, .84, eio(seg(t, .0, .4))), tip=(.35 * sh_, 0, .2 * math.sin(T * 2.1)), wob=.01); blush(1.0 + .1 * math.sin(T * 6)); tip = PIPE.tip; ht = eio(seg(t, mw_ + .10, mw_ + .30)); x = -1.95
    lady(T, dict(x=x, y=Y0 - .6, z=.05, ry=MF, w=lerp(.8, 1.02, bump(abs(t - mw_ - .22), .14)), es=1.0, by=lerp(-.15, .55, ht), bt=lerp(-.30, .25, ht), mc=lerp(-.1, .95, ht), mw=1.0, gx=lerp(-.45, 0, ht), gy=.25 * (1 - ht), yaw=lerp(-.42, .16, ht), blush=.8 * ht, tilt=lerp(.04, -.12, ht), lean=.04, **HIP, aL=.45, sL=.95, eL=1.75), T and talk('10', T, .75, 1.1))
    p, q, le = camM(1.0); p = tuple(Vector(p).lerp(Vector((3.0, 34.2, 3.3)), k)); shoot(p, tuple(Vector(q).lerp(Vector((-5.6, 43.7, 7.3)), k)), lerp(le, 24.2, k), T=T, roll=lerp(.02, -.02, k)); light_((-3.0, 43.6, 3.4), p, 440, 800, 170, rc=(.6, .75, 1.0)); xl((4, 36, 6), (-11, Y0, 12), 3600); FACING.append(('mom', MO, p))
def md(T, t, d):
    """MOM?!"""
    world(T, c=(6, 43, 5)); bad(T, 3); nose(T); show_(HAT2, True); show_(SA.hat, False); SA.goo(True); j_ = eio(seg(t, .10, .20)); tw = eio(seg(t, .02, .12)); clear((7.7, 39.0), 1.4)
    noob_yard(T, dict(x=5.6, y=43.4, z=.05, ry=yaw_to(-1, -.55), w=lerp(.8, 1.25, j_), es=1.15, pu=.75, by=.8, bt=.4, mc=-.2, lean=lerp(.05, -.10, j_), aL=lerp(.2, .8, j_), aR=lerp(.2, .8, j_), sL=.25, sR=.25, hs=.10 * bump(abs(t - .22), .1)), T and talk('12', T, .85, 1.2)); santa(dict(x=9.2, y=42.5, z=.05, ry=yaw_to(-1, -.75), w=1.05, es=1.05, pu=.7, by=.7, bt=.2, mc=-.3, mw=.9, aL=.15, aR=.15, gx=-.3, yaw=-.25 * tw), T); eyes(lid=.04, gx=-.5, gz=-.1, brow=-.9, up=.5, pu=.85)
    k = eio(t / d); p = (lerp(.2, 1.4, k), lerp(35.6, 36.8, k), lerp(3.0, 3.4, k)); shoot(p, (7.0, 43.2, lerp(4.0, 3.9, k)), lerp(23, 27, k), T=T, roll=lerp(.03, -.02, k)); light_((6.8, 43, 3.4), p, 420, 800, 150, rc=(.6, .75, 1.0)); FACING.append(('noob', N, p))
def s10(T, t, d):
    """next house! ... he points at the same one. Noob: no no no"""
    yard5(); WA[KN].body(0, -900, 0, 0); world(T, c=(3, 44, 6)); WA[KN].body(0, -900, 0, 0); e1 = eio(seg(t, .46, .54)); gr = eio(seg(t, .5, .9)); bad(T, 1.0 + 7 * gr, lid=[lerp(.98, .15, e1), .98], gz=-.25, gx=.1, brow=.3, up=.2); nose(T, wob=.02 * gr); show_(SA.hat, True); SA.goo(False); show_(HAT2, True); po = eio(seg(t, .10, .24)); no = eio(seg(t, .46, .60))
    santa(dict(x=6.6, y=41.4, z=.02 + .22 * abs(math.sin(T * 8)) * po, ry=yaw_to(1, .16), yaw=-.10 * po, w=.85, mc=1.0, mw=1.2, blush=.6, by=.5, aR=lerp(.3, 2.95, po), sR=lerp(.2, .55, po), aL=.35, sL=.25, lean=-.05), T, talk('07', T, .6, 1.2))
    noob_yard(T, dict(x=7.0, y=46.15, z=.05, ry=yaw_to(1, -.25), w=1.15, es=1.1, pu=.88, by=.9, bt=.9, mc=-.6, gx=-.35 * (1 - no), aL=lerp(.3, 1.25, no) + .35 * math.sin(T * 21) * no, aR=lerp(.3, 1.25, no) - .35 * math.sin(T * 21) * no, sL=.35, sR=.35, yaw=.50 * math.sin(T * 19) * no, o=.40 * no))
    k = eio(t / d); p = (lerp(15.4, 15.0, k), 44.1, lerp(3.2, 3.5, k)); shoot(p, (-6.0, 44.3, lerp(7.9, 8.5, k)), lerp(17.8, 18.2, k), T=T, roll=.02); light_((6.8, 44.2, 3), p, 460, 800, 170, rc=(.6, .75, 1.0)); xl((6, 38, 6), (-11, Y0, 13), 3400)
def s11(T, t, d):
    """...the same house. It keeps its eyes shut. Nearly. (runs into the first picture)"""
    t, d = t / d, 1.0
    world(T, c=(0, Y0, 16)); pk = eio(seg(t, .25, .35)) * (1 - eio(seg(t, .78, .86))); bad(T, 1.5, lid=lerp(.98, .72, pk), gx=.55 * math.sin((t - .3) * 8), gz=-.45, brow=.25, up=0); eyes(lid=.95); nose(T); w = 1 - eio(seg(t, .0, .55)); hp = seg(t, .55, .95); v = climb(T, 0.0); tx, tz = v['x'], v['z']; rz = J(0, -13.2, 14.55).z; e = eio(hp); v.update(x=lerp(-11.6 - 5.0 * w, tx, e), z=lerp(rz, tz, e) + 1.5 * math.sin(PI_ * hp) + .10 * abs(math.sin(T * 9)) * (w > .02)); v.update(aL=lerp(.5, v['aL'], e), aR=lerp(.5, v['aR'], e)); v.update({k_: q for k_, q in walkv(T).items() if k_ in ('lL', 'lR', 'kL', 'kR') and w > .02}); santa(v, T); STRB[3].hide_render = True; HID.append(STRB[3])
    WA[KN].body(0, -900, 0, 0); k = eio(t / d); p, q, le = cam0(0); p = (lerp(22.5, p[0], k), lerp(37.0, p[1], k), lerp(10.0, p[2], k)); shoot(p, (q[0], q[1], lerp(20.0, q[2], k)), lerp(33, le, k), T=T, roll=.04); light_((v['x'], Y0, v['z'] + 2), p, 420, 900, 170, rc=(.6, .75, 1.0)); xl((6, 40, 6), (-11, Y0, 14), 3000)
_sh0 = shoot
def shoot(p, *a, **k): _sh0(p, *a, **k); SNOW.clear(p)
_t = _s[_s.index("SHOTS = [(CUT[f.__name__], f) for f in ("):].replace("(s0, s1, s2, s3, s4, s5, s6, s7a, s7b, s7c, s8, s9, s10)", "(" + ", ".join(['s0', 's1', 's2', 's3', 's4', 's5', 's6', 's7', 's8', 's9', 'ma', 'mb', 'mc', 'md', 's10', 's11']) + ")")
exec(compile(_t.replace("MODE != 'none'", "MODE not in ('none', 'events')"), 'runner', 'exec'))
