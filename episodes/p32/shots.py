# BE HOME BEFORE 8 (Noob W 2.0). The big town: at eight the houses stand up and run away. About 58 s, 27 shots.
#   python3 shots.py stills [i,j] | render a b | list | none
import sys, time; sys.path.insert(0, '/home/claude/bl')
from family import *
P = '/home/claude/p32'; MODE = sys.argv[1] if len(sys.argv) > 1 else 'stills'; TL = json.load(open(P + '/build/timeline.json')); EV, CUT, LN = TL['events'], TL['cuts'], TL['lines']; VL_ = json.load(open(P + '/build/voices.json'))['lines']; END = TL['end']; INDOOR = False
_s = open('/home/claude/p29/shots.py').read(); W_, H_ = 720, 1280; t0 = time.time()
SC = reset_scene((W_, H_), int(os.environ.get('SPP', 4))); exec(_s[_s.index("SC.render.resolution_percentage"):_s.index("import bedroom; H = ")]); SC.cycles.max_bounces = 3
import bigtown as BT, walkers as WK, facehouse as FH; from walkers import Walker, Legs, Dust, ease
H = BT.build(); m = H['m']; HO = H['house']; NH, XH = H['noob'], H['extra']; KN, KX = NH.k, XH.k
try: import townprops as TP; TP.dress(H)
except Exception as e_: print('no props yet', repr(e_)[:200])
N = Kid('noob', TN.NOOB, 0.8); DA = make_dad(); MO = make_mom(); PL = make_plunger(); FO = {}
try: import townsfolk as TF; FO = TF.people(); CAT = TF.cat()
except Exception as e_: print('no folk yet', repr(e_)[:200]); CAT = None
KD = {0: ('navy', 'slipper', 'blue', 'white'), KN: ('green', 'sneaker', 'black', 'white'), 2: ('red', 'sock', 'white', 'red'), 3: ('orange', 'sneaker', 'red', 'white'), 4: ('black', 'boot', 'yellow', 'red'), 5: ('purple', 'slipper', 'pink', 'white'), 7: ('teal', 'boot', 'orange', 'white'), 8: ('grey', 'sneaker', 'mint', 'orange'), 9: ('navy', 'boot', 'red', 'yellow'), 10: ('red', 'sneaker', 'yellow', 'blue')}
WA = {k: Walker(H, k, Legs(f'h{k}', m, *KD.get(k, WK.KINDS[k % 8]))) for k in HO if k != KX}; DU = Dust(110)
SIT = sorted(WA, key=lambda k: HO[k]['M'].translation.y); YK = {k: HO[k]['M'].translation.y for k in HO}
RG = TN.Rig(); cam = make_cam(); cam.data.clip_end = 3000; CH = [N, DA, MO] + list(FO.values()); RG.only([o for c in CH for o in c.root.children_recursive] + [PL] + list(PL.children)); RG.key.data.size = 3.0
SUNL = H['sun']; CARS0 = [(c, c.matrix_world.copy()) for c in H['cars']]; HP = N.hp; HP0 = (HP.parent, HP.matrix_parent_inverse.copy(), HP.location.copy(), HP.rotation_euler.copy())
for m_ in D.materials:
    try: m_.cycles.emission_sampling = 'NONE'
    except Exception: pass
print('built', round(time.time() - t0, 1), 'objects', len(D.objects), flush=True)
exec(_s[_s.index("ENV = {}\n"):_s.index("def yaw_to")]); FACING = []; G = lambda x, y: float(BT.ground(np.array(float(x)), np.array(float(y)))) + .06
def shoot(p, look, lens, sh=0.0, roll=0.0, T=0.0, f=None, on=None): DU.near(p); cam_set(cam, Vector(p), Vector(look), lens, roll=roll, shake=sh, t=T, fstop=f, focus=on)
def sky(a='gold', b=None, k=0.0, lamps=0.0, win=0.12): BT.mood(H, a, b, k); BT.lamps(H, lamps); BT.windows(H, win)
def light_(tg, p, key=260, rim=500, fill=120, side=1, **k):
    """soft light on the people only a few metres away, on top of sun and sky"""
    tg, p = Vector(tg), Vector(p); RG.set(tuple(tg), tuple(tg + (p - tg).normalized() * min(8.0, (p - tg).length)), key=key, rim=rim, fill=fill, side=side, kc=k.get('kc', (1.0, .88, .72)), rc=k.get('rc', (1.0, .78, .5)), fc=k.get('fc', (.80, .86, 1.0)))
def gone(ks):
    for k in ks:
        if k == KX: XH.place(0, -900, 0, 0)
        else: WA[k].body(0, -900, 0, 0); WA[k].legs.show(False)
HID = []
def hide_(objs):
    for o in objs:
        if o and not o.hide_render: o.hide_render = True; HID.append(o)
FURN = [(o, o.location.copy()) for o in H['trees']] + [(o, Vector((-7.9 if i < 5 else 7.9, (-3, 24.3, 51.0, 78.2, 105, -17.9, 21.6, 48.4, 75.4, 102.6)[i], 0))) for i in range(10) for o in (H['poles'][i], H['lamps'][i][0])] + [(o, o.matrix_world.translation.copy()) for v in H.get('props', {}).values() for o in (v if isinstance(v, (list, tuple)) else [v])]
def clear(c, r, keep=0.0):
    """street furniture closer than r to point c leaves the picture (the camera flies through there)"""
    hide_([o for o, q in FURN if keep <= math.hypot(q.x - c[0], q.y - c[1]) < r])
XL = light('AREA', (0, 0, -90), 0, (1.0, .74, .45), 7.0, name='xl'); XL.visible_camera = False; XC = D.collections.new('xl_only'); [XC.objects.link(o) for o in list(XH.e.children_recursive) + [q for t in XH.legs for q in [t.o] + list(t.o.children)] + list(NH.e.children_recursive) + WA[KN].legs.all if o.name not in XC.objects]; XL.light_linking.receiver_collection = XC
def xl(p, tg, e, c=(.90, .66, 1.0)): XL.location = p; XL.rotation_euler = (Vector(tg) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); XL.data.energy = e; XL.data.color = c
NOC = set()
def nocars(a, b):
    for i, (c, M_) in enumerate(CARS0):
        if a <= M_.translation.y <= b: NOC.add(i); c.location = (0, -900, 0)
def park():
    while HID: HID.pop().hide_render = False
    XL.data.energy = 0; NOC.clear()
    for ch in CH: ch.root.matrix_parent_inverse = Matrix(); ch.root.location = (0, -900, 0); ch.free()
    for w in WA.values(): w.home()
    XH.home(); NH.look(pu=0); NH.door.rotation_euler = (0, 0, 0); NH.carpet.show(False); DU.off(); RG.off(); sky(); PL.parent = None; PL.location = (0, -900, 0)
    for c, M_ in CARS0: c.matrix_world = M_
    HP.parent, HP.location, HP.rotation_euler = HP0[0], HP0[2], HP0[3]; HP.matrix_parent_inverse = HP0[1]; bpy.context.view_layer.update()
def put(ch, A, T, extra=None, sm=False):
    v = A.at(T) if hasattr(A, 'at') else dict(A); v.update(extra or {}); ch.T = T; ch.pose(v, T); ch.fc.draw(v, T)
    if sm and hasattr(A, 'at'): a = A.at(T - 1 / 24); smear(ch.root, (v['x'], v['y'], v['z']), (a['x'], a['y'], a['z']), 2.0)
    return v
B0 = dict(TN.BODY0); B0.update(TN.Face.D0)
FEAR = dict(w=1.0, es=1.15, pu=0.85, by=0.9, bt=0.9, mc=-0.6, mw=1.0, sweat=1.0); JOY = dict(w=.8, es=1.0, pu=1.05, by=.4, bt=.2, mc=1.0, mw=1.1, blush=.6)
def runv(T, sp=1.0, arms=2.5, lean=.30, ph=0.0):
    a = T * 15.5 * sp + ph; s_ = math.sin(a); return dict(z=.30 * abs(math.cos(a)), lean=lean, lL=1.15 * s_, lR=-1.15 * s_, kL=.85 * max(0, -s_) + .15, kR=.85 * max(0, s_) + .15, aL=arms + .45 * math.sin(a + .6), aR=arms - .45 * math.sin(a + .6), sL=.35, sR=.35, eL=.5, eR=.5, side=.05 * s_)
def walkv(T, sp=1.0, ph=0.0): a = T * 8.0 * sp + ph; s_ = math.sin(a); return dict(z=.10 * abs(math.cos(a)), lL=.62 * s_, lR=-.62 * s_, kL=.35 * max(0, -s_), kR=.35 * max(0, s_), aL=-.45 * s_, aR=.45 * s_)
def person(name, **v):
    if name in FO: q = dict(B0); q.update(v); put(FO[name], q, v.get('T', 0.0))
def lane(x, y): return x + (3.5 * math.sin((y - 118) * .03) if y > 118 else 0.0)
def north(x0, y0): return lambda d: (lane(x0, y0 + d), y0 + d, yaw_to(3.5 * .03 * math.cos((y0 + d - 118) * .03) if y0 + d > 118 else 0, 1))
def hop(T, evs, k=1.0):
    """cars jump at every footfall"""
    for i, (c, M_) in enumerate(CARS0):
        if i in NOC: continue
        z = 0; r = 0
        for (t1, x, y, sz) in evs:
            u = T - t1; dist = abs(M_.translation.y - y) + abs(M_.translation.x - x)
            if 0 <= u < .5: a = min(2.6, 1.05 * k * sz * max(0, 1 - dist / 40)); z += a * max(0, math.sin(u / .5 * PI_)); r += .10 * a * math.sin(u * 14 + i)
        c.matrix_world = M_ @ Matrix.Translation((0, 0, z)) @ Matrix.Rotation(r * .5, 4, 'Y')
PI_ = math.pi
KICK = json.load(open(P + '/build/kick.json')) if os.path.exists(P + '/build/kick.json') else {}      # {shot: {thing: [time of the first touch, side, direction along the street]}} written by touch32.py kick
KOBJ = {f'car{i}': (c, M_) for i, (c, M_) in enumerate(CARS0)}
for nm_, v_ in H.get('props', {}).items():
    if nm_ not in ('puddle', 'manhole', 'hopscotch', 'pigeons', 'kite'):
        for n_, o_ in enumerate(v_ if isinstance(v_, (list, tuple)) else [v_]): KOBJ[f'{nm_}{n_}'] = (o_, o_.matrix_world.copy())
KMOVED = set()
def kicks(shot, T):
    """cars, benches and crates that a giant shoe hits are thrown away in a high arc; what stands under a shoe when the shot begins is not there at all"""
    for nm in KMOVED:
        if not nm.startswith('car'): KOBJ[nm][0].matrix_world = KOBJ[nm][1]
    KMOVED.clear()
    for nm, (t1, hx, hy) in KICK.get(shot, {}).items():                   # hx, hy = how fast the shoe was when it hit
        o, M0 = KOBJ[nm]; i = int(nm[3:]) if nm.startswith('car') else None
        if i is not None and i in NOC: continue
        u = T - t1
        if t1 <= CUT[shot] + .05: o.matrix_world = Matrix.Translation((0, -900, 0)); KMOVED.add(nm); continue
        if u <= 0: continue
        r = random.Random(nm + shot); c = M0.translation + Vector((0, 0, 1.6)); k_ = 1.0 / max(1.0, math.hypot(hx, hy)); sp = max(16.0, 1.3 * math.hypot(hx, hy)); v = Vector((hx * k_ * sp + (1 if c.x > 0 else -1) * r.uniform(5, 11), hy * k_ * sp, r.uniform(14, 21))); p = c + v * u - Vector((0, 0, 20 * u * u)); ax = Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-.6, .6))).normalized(); o.matrix_world = Matrix.Translation(p if p.z > -4 else (0, -900, 0)) @ Matrix.Rotation(u * r.uniform(6, 11), 4, ax) @ Matrix.Translation(-c) @ M0; KMOVED.add(nm)
def quake(T, evs, y, k=.05): return sum(k * sz * bump(T - t1, .14) * max(0, 1 - abs(yy - y) / 60) for t1, x, yy, sz in evs if T >= t1)
def orb(c, r, a, z): return (c[0] + r * math.cos(math.radians(a)), c[1] + r * math.sin(math.radians(a)), z)
def spline(pts, u):
    """smooth camera path through points, u 0..1"""
    n = len(pts) - 1; x = clamp(u) * n; i = min(n - 1, int(x)); f = x - i; g = lambda j: Vector(pts[max(0, min(n, j))]); a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2); return .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3)

# ================================================================ shots
def s0(T, t, d):
    """HOOK: he runs for his life right under a walking house"""
    sky('sunset', lamps=0.0, win=.5); v_ = 16.5; y = 38 + v_ * t; put(N, dict(B0, **FEAR, **runv(T, ph=1.25), x=.25 * math.sin(T * 5), y=y, ry=yaw_to(.10 * math.sin(T * 5), 1)), T, dict(o=.95 + .3 * math.sin(T * 20), mw=1.15)); gone(HO); nocars(50, 54)
    ev = []
    for k, x, dy, ph in ((2, 0.0, -2.2, 5.0), (3, -7.6, -27, 1.0), (5, 7.4, -36, 9.0), (4, -7.2, -56, 3.0), (7, 7.2, -66, 11.0), (10, 0, -92, 0)): pa = north(x, 38 + dy - ph); WA[k].walk(ph + v_ * t, pa, .55, T); ev += [e for e in WA[k].steps(pa, v_, 0, d, ph) if e[0] > -1]
    ev = [(CUT['s0'] + a, b, c, e) for a, b, c, e in ev]; DU.set(ev, T); hop(T, ev); q = quake(T, ev, y, .07); k = eio(t / d); p = (lerp(-2.2, 1.9, k), y + lerp(8.3, 6.9, k), lerp(1.1, 1.6, k)); shoot(p, (.2, y - .5, lerp(5.3, 4.7, k)), lerp(15.2, 16.2, k), q, T=T, roll=lerp(.07, -.05, k)); light_((0, y, 3), p, 330, 500, 200)
def s1(T, t, d):
    """the whole town comes running at us; the camera climbs until we see all of them"""
    sky('sunset', 'gold', .55, win=.8); gone(HO); v_ = 17.0; y0 = 92.0; ks = [KN] + [k for k in SIT if k != KN]; ev = []; nocars(84, 200); nocars(50, 54); clear((-4, 122), 30)
    for i, k in enumerate(ks[:14]):
        ph = 4.7 * i; pa = north((-8.8, 8.8)[i % 2], y0 - 9.5 - 21 * (i // 2) - (10 if i % 2 else 0) - ph); WA[k].walk(ph + v_ * t, pa, .5, T, G); ev += WA[k].steps(pa, v_, 0, d, ph)[:6] if i < 6 else []
    NH.look(lid=.04, gx=.1 * math.sin(T * 5), gz=-.55, pu=.95, brow=-.8, up=.3, glow=1.0); y = y0 + 15.5 * t; x = .45 * math.sin(T * 4); put(N, dict(B0, **FEAR, **runv(T, ph=1.25), x=x, y=y, ry=yaw_to(.06 * math.cos(T * 4), 1)), T, dict(o=.95 + .25 * math.sin(T * 20), mw=1.15)); ev = [(CUT['s1'] + a, b, c, e * 1.15) for a, b, c, e in ev]; DU.set(ev, T); hop(T, ev, .8)
    u = t / d; k = eio(clamp(u * 1.04)); q = spline([(2.0, 10.5, 1.9), (-3.0, 18, 4.4), (-19.0, 27, 18.0), (-38.0, 20, 34.0)], k); py = y + q.y; p = (q.x, py, q.z + max(0.0, G(q.x, py))); l = Vector((0, y - 3.0, 6.4)).lerp(Vector((3.0, y - 34, 9.0)), k); shoot(p, tuple(l), lerp(17, 21, k), quake(T, ev, y, .05), T=T, roll=lerp(.05, -.04, k)); light_((x, y, 3), p, 330, 480, 190)
def s2(T, t, d):
    """good night, house. The camera walks around him, the house looks down at him"""
    hide_([H['props'][k][0] for k in ('letterbox', 'meter') if k in H['props']] + [c for k in ('letterbox', 'meter') if k in H['props'] for c in H['props'][k][0].children_recursive])
    hide_(H['props'].get('puddle', [])); sky('gold', lamps=0, win=.25); c = CUT['s2']; pt = c + 1.0; tap = .10 * abs(math.sin(clamp((T - pt) / .9) * PI_ * 3)) if T > pt else 0
    v = put(N, dict(B0, **JOY, x=8.9, y=-2.6, z=.40, ry=yaw_to(-.55, -.85), up=.30, aL=.12, gx=.35, gy=-.55), T, dict(talk('04', T, .55, 1.0), tilt=.12 * eio(seg(T, c + .8, c + 1.3)))); N.reach('R', (11.0 - tap, -3.1, 3.05), v)
    sl = eio(seg(T, c + .55, c + .95)); hp_ = eio(seg(T, LN['04'] + .55, LN['04'] + 1.0)); NH.look(lid=lerp(lerp(.98, .12, sl), .46, hp_), gx=lerp(0, -.55, sl), gz=lerp(0, -.75, sl), pu=1.05, brow=-.25 * sl, up=.25 * hp_, glow=.9)
    k = eio(t / d); p = orb((9.5, -1.0), lerp(16.5, 11.2, k), lerp(236, 198, k), lerp(2.2, 3.2, k)); shoot(p, (lerp(10.0, 10.6, k), lerp(-1.6, -.9, k), lerp(5.4, 6.0, k)), lerp(20, 19.5, k), T=T, roll=lerp(.04, -.02, k)); light_((9, -2, 3), p, 260, 300, 110); FACING.append(('noob', N, p))
def s3(T, t, d):
    """the other children laugh. Far behind them one window blinks"""
    sky('gold', win=.2); c = CUT['s3']; fa = yaw_to(.62, -.78)
    for i, (n_, x, y) in enumerate((('zig', -.9, 12.4), ('pim', 1.5, 14.6), ('otto', -4.3, 13.6))): l_ = .5 + .5 * math.sin(T * 17 + i * 2); q = dict(B0, w=.9, sz=1.0 if i else 0.0, mc=1.0, o=.55 + .35 * l_, mw=1.25, x=x, y=y, z=.05 * l_, ry=fa + .2 * (i - 1), lean=-.12 + .10 * l_, bob=-.05 * l_, up=.12, aL=.6 if i != 2 else 1.1, aR=.5, eL=1.6, eR=1.5); q.update(dict(aR=1.45, eR=.05, sR=.12, lean=.08) if n_ == 'zig' else {}); q.update(talk('05', T, .75, 1.1) if n_ == 'zig' else {}); person(n_, **q, T=T)
    bl = bump(abs(T - c - 1.15) * 1.0, .05) if abs(T - c - 1.15) < .16 else 0; XH.look(lid=clamp(bl * 1.4), pu=.85, slit=.4, gx=.3, gz=-.3, glow=.35); k = eio(t / d); p = (lerp(5.4, 3.9, k), lerp(4.6, 6.0, k), lerp(1.9, 2.4, k)); shoot(p, (-2.6, 17, 4.6), lerp(21, 22.5, k), T=T, roll=.03); light_((-.6, 13, 3), p, 280, 420, 120)
def s4(T, t, d):
    """he dances with his headphones on; behind him the whole town stands up"""
    hide_([H['props']['icecream_cart'][1]] + list(H['props']['icecream_cart'][1].children_recursive))
    c = CUT['s4']; k = t / d; sky('gold', 'sunset', .35, win=.4); nocars(44, 100); clear((0, 58), 16); clear((9, 89), 3); y = 63 - 2.6 * t; a = T * 10.5; st = c + 2.75; stop = eio(seg(T, st - .10, st + .16)); s_ = math.sin(a)
    dn = dict(x=.9 * math.sin(a * .5) * (1 - stop), y=y if T < st else 63 - 2.6 * (st - c), z=.28 * abs(math.sin(a)) * (1 - stop), ry=.35 * math.sin(a * .5) * (1 - stop), side=.13 * s_ * (1 - stop), tilt=-.22 * s_ * (1 - stop), aL=lerp(1.5 + 1.2 * math.sin(a * .5), .1, stop), aR=lerp(1.5 - 1.2 * math.sin(a * .5), .1, stop), eL=1.1 * (1 - stop), eR=1.1 * (1 - stop), lL=.45 * max(0, s_) * (1 - stop), lR=.45 * max(0, -s_) * (1 - stop), kL=.7 * max(0, s_) * (1 - stop), kR=.7 * max(0, -s_) * (1 - stop), sz=1.0 if T < st else 0, mc=lerp(1.0, -.2, stop), mw=1.1, o=.25 * (1 - stop), w=lerp(.8, 1.05, stop), by=.8 * stop, bt=.6 * stop, gx=.95 * eio(seg(T, st + .2, st + .32)), yaw=.42 * eio(seg(T, st + .35, st + .6)))
    put(N, dict(B0, **dn), T); ev = []
    for k_ in SIT:
        yk = YK[k_]
        if yk < 52: gone([k_]) if yk < 40 else None; continue
        tr = c + .35 + (99 - yk) / 44 * 1.55; u = (T - tr) / .45; j = clamp((T - tr + .55) / .55) * (u < 0)
        if u < -1.3: continue
        r_ = 0 if u < 0 else (1 + .22 * math.exp(-(u) * 1.6) * math.sin((u - .55) * 5.2)) * eout(min(1, u)); go = ease(clamp((T - tr - .55) / .75)) if yk > 66 else 0; M_ = HO[k_]['M']; sd_ = 1 if M_.translation.x > 0 else -1; WA[k_].rise(r_ + .02 * j - .05 * go * abs(math.sin(T * 13)), x=lerp(M_.translation.x, sd_ * 7.4, go), y=yk + 5 * go, yaw=lerp(M_.to_euler().z, yaw_to(0, 1) if sd_ > 0 else -yaw_to(0, 1) - 0.0001, go) if go else None, jig=j + .5 * bump(max(0, T - tr), .35) * (T > tr) + .3 * go * (1 - go) * 4, T_=T); ev.append((tr, (-11.0 if YK[k_] and HO[k_]['M'].translation.x < 0 else 11.0), yk, 2.6))
        if k_ == 9 and T > st - .35: q = seg(T, st - .35, st); x = lerp(17.8, 9.0, ease(q)); WA[k_].body(x, lerp(55.4, 60.5, ease(q)), WA[k_].hL * (.96 + .03 * math.sin(q * 3)), lerp(-PI_ / 2, yaw_to(-.2, -1), ease(q)), 0, -.05); WA[k_].legs.show(True); fy = yaw_to(-.1, -1); WA[k_].legs.set(WA[k_].hips(), [(Vector((lerp(14, 5.0, ease(q)), lerp(56, 59.2, ease(q)), 1.7 + 6.5 * math.sin(PI_ * q) * (q < 1))), .3 * (1 - q), fy), (Vector((13.5, 60, 1.7)), 0, fy)], yaw_to(-.2, -1))
    ev.append((st, 5.0, 58.2, 2.3)); DU.set(ev, T); hop(T, ev, .8)
    for i, (n_, x0, x1, yy, t_, sp_) in enumerate((('clerk', 3.6, 4.3, 71, .05, 13), ('baker', 5.0, 4.9, 77, .25, 13), ('granny', -3.4, -4.4, 76, .10, 10.5), ('guard', -4.6, -4.1, 85, .40, 14.5))):          # they run for their lives, past the one who hears nothing
        q = max(0.0, T - c - t_); y_ = yy - sp_ * q; person(n_, **dict(B0, **FEAR, **runv(T, 1.0 if n_ != 'granny' else .8, ph=i), x=lerp(x0, x1, clamp(q / 1.6)), y=y_, ry=yaw_to((x1 - x0) * .2, -1), o=.9), T=T) if y_ > 44 else FO[n_].root.__setattr__('location', (0, -900, 0)) if n_ in FO else None
    q = quake(T, ev, y, .035); K = eio(k); yy = dn['y']; p = (lerp(-2.6, 1.2, K), yy - lerp(10.4, 8.2, K), lerp(1.5, 1.9, K)); shoot(p, (lerp(1.6, .5, K), yy + 2, lerp(7.2, 6.0, K)), lerp(15.5, 17.5, K), q, T=T, roll=.05 * math.sin(T * 1.6)); light_((0, yy, 3), p, 330, 600, 160); FACING.append(('noob', N, p))
def s5(T, t, d):
    """one take: the camera flies down the street while the houses get up left and right"""
    hide_([H['props']['icecream_cart'][1]] + list(H['props']['icecream_cart'][1].children_recursive))
    nocars(-50, 200); hide_(H['trees'])
    c = CUT['s5']; sky('sunset', 'gold', .45, win=.7); u = t / d; cp = [(0, -33, 2.6), (2.6, -12, 2.8), (-2.8, 12, 4.6), (2.4, 34, 2.4), (0, 58, 3.6), (1.5, 78, 13), (0, 97, 29)]; us = np.linspace(0, 1, 90); ys = [spline(cp, q).y for q in us]; when = lambda yy: float(np.interp(yy, ys, us)); p = spline(cp, u); l = spline(cp, min(1, u + .16)) + Vector((0, 8, 1.0)); ev = []; yc = p.y
    for k_ in SIT:
        yk = YK[k_]; ta = c + d * when(yk - 52) - .10 + (.16 if yk < 8 else 0) - (.25 if k_ == 8 else 0); w = (T - ta) / .42; j = clamp((T - ta + .5) / .5) * (w < 0)
        if w > -1.2: r_ = 0 if w < 0 else (1 + .25 * math.exp(-w * 1.5) * math.sin((w - .55) * 5)) * eout(min(1, w)); go = ease(clamp((T - ta - .30) / .55)) if k_ == 8 else 0; gy = ease(clamp((T - ta - .52) / .42)); M_ = HO[k_]['M']; WA[k_].rise(r_ + .02 * j, x=lerp(M_.translation.x, 0, go), y=yk + 3 * go, yaw=lerp(M_.to_euler().z, yaw_to(0, 1), gy) if go else None, jig=j + .6 * bump(max(0, T - ta), .3) * (T > ta), T_=T + k_); ev.append((ta, 11 * (1 if HO[k_]['M'].translation.x > 0 else -1), yk, 2.8))
        if k_ == KN: q = eio(seg(T, ta + .05, ta + .3)); NH.look(lid=1 - q, pu=1.0, gx=-.4, gz=-.4, brow=-.6, glow=1.0)
    if u > .60:                                                            # the houses behind the camera are used again: they already run over the hills in front of it
        for i, k_ in enumerate([q for q in SIT if YK[q] < p.y - 30 and q != KN][:7]): pa = north((-6.8, 6.8)[i % 2], 126 + 19 * (i // 2) + 8 * (i % 2)); WA[k_].walk(4.3 * i + 17.0 * (t - .6 * d), pa, .45, T, G)
    bl = 1.0 if .86 < T - c < 1.02 else .0; XH.look(lid=max(.10, bl), pu=.9, slit=.36, gx=.65, gz=-.35, glow=.8); DU.set(ev, T); hop(T, ev, .7); a = spline(cp, min(1, u + .05)) - p; b = spline(cp, min(1, u + .10)) - spline(cp, min(1, u + .05)); ro = clamp((b.x - a.x) * -.10, -.28, .28); shoot(p, l, lerp(16.5, 18, u), quake(T, ev, yc, .02), T=T, roll=ro)
def s6(T, t, d):
    """WAIT! His own house walks backwards and looks at him with big sad eyes"""
    sky('sunset', 'gold', .3, win=.8); gone(HO); v_ = 15.0; y = 40 + v_ * t; c = CUT['s6']; put(N, dict(B0, **FEAR, **runv(T, arms=1.7), x=-.4, y=y, ry=yaw_to(.05, 1)), T, talk('07', T, 1.0, 1.2)); ev = home_run(T, t, y + 17.5, v_, c)
    k = eio(t / d); p = (lerp(-4.6, 3.8, k), y - lerp(8.2, 7.0, k), lerp(1.6, 2.6, k)); shoot(p, (0, y + 12, lerp(8.6, 9.6, k)), lerp(18, 19.5, k), quake(T, ev, y, .05), T=T, roll=lerp(-.06, .06, k)); light_((0, y, 3), p, 240, 420, 120)
def home_run(T, t, y, v_, c, up=0.0, mouth=1.0, tongue=.75, back=True, others=True):
    """Noob's house running away backwards at y, with Mom in the open door, and the other houses further ahead"""
    f = (lambda dd: (0.0, y - v_ * t + dd - 2.0, yaw_to(0, -1))); WA[KN].walk(v_ * t + 2.0, f, .42, T); NH.look(lid=.06, gx=.05 * math.sin(T * 3), gz=-.8, pu=1.15, brow=-1.0, up=.35, glow=1.0); NH.door.rotation_euler = (0, 0, -1.9 * mouth); NH.mat_(tongue, WA[KN].hL - 4.0, T); ev = [(c + a, b, q, e) for a, b, q, e in WA[KN].steps(f, v_, 0, 3, 2.0)]
    if others:
        for i, (k, x, dy) in enumerate(((9, -7.2, 26), (5, 7.4, 33), (3, -7, 50), (10, 7, 58), (4, 0, 80))): pa = north(x, y - v_ * t + dy); WA[k].walk(4 * i + v_ * t, pa, .42, T, G); ev += [(c + a, b, q, e) for a, b, q, e in WA[k].steps(pa, v_, 0, 3, 4 * i)] if i < 3 else []
    DU.set(ev, T); return ev
def indoor(ch, lx, ly, v, T, extra=None):
    """a person standing in the doorway of the walking house (place given in the frame of the house)"""
    M_ = WA[KN].Mx @ Matrix.Translation((lx, NH.F + ly, .75)); w = dict(v); w.update(extra or {}); e = M_.to_euler('XYZ'); w.update(x=M_.translation.x, y=M_.translation.y, z=M_.translation.z, ry=e.z + v.get('ry', 0)); ch.T = T; ch.pose(w, T); ch.c.root.rotation_euler = (e.x, e.y, e.z + v.get('ry', 0)); ch.fc.draw(w, T); return w
def s7(T, t, d):
    """Mom in the door of the running house"""
    sky('sunset', 'gold', .3, win=.8); gone(HO); v_ = 15.0; y = 66 + v_ * t; c = CUT['s7']; ev = home_run(T, t, y, v_, c, tongue=.8); indoor(MO, .1, -.9, dict(B0, w=1.0, es=1.1, pu=.9, by=.6, bt=.6, mw=1.1, lean=.42, aR=1.9 + .3 * math.sin(T * 13), aL=1.3, sL=.9, eL=.4, lL=-.3, gy=.4), T, talk('08', T, .95, 1.25))
    k = eio(t / d); p = (lerp(-6.5, -3.2, k), y - lerp(17.5, 14.5, k), lerp(11.5, 13.2, k)); shoot(p, (.2, y - 5, lerp(17.8, 18.0, k)), lerp(23, 26, k), quake(T, ev, y, .05), T=T, roll=lerp(.05, -.04, k)); light_((0, y - 7, 17), p, 420, 500, 160); FACING.append(('mom', MO, p))
def flag_pose(T, u): return dict(lean=lerp(.2, 1.25, u) + .10 * math.sin(T * 9), aL=2.95, aR=2.95, sL=-.12, sR=-.12, eL=.05, eR=.05, lL=-.25 + .4 * math.sin(T * 13), lR=-.25 - .4 * math.sin(T * 13), kL=.4, kR=.4, up=.5)
def s8(T, t, d):
    """he jumps, catches the doormat and flies behind the house like a flag. Small problem: no hands"""
    nocars(40, 120); clear((0, 104), 34)
    c = CUT['s8']; sky('sunset', 'gold', .3, win=.8); gone(HO); v_ = 13.0; y = 96 + v_ * t; ev = home_run(T, t, y, v_, c, tongue=0, others=True); u = eio(seg(t, .0, .42)); sl = eio(seg(t, 1.75, 2.35)); gr = Vector((.35 * math.sin(T * 6), y - 6.4 - 12.4, 8.6 + .9 * math.sin(T * 7)))
    off = eio(seg(t, 1.66, 1.98)); bpy.context.view_layer.update(); gl = NH.carpet.o.matrix_world.inverted() @ gr; y0, z0 = NH.F - 1.0, .66; y1, z1 = lerp(gl.y - .30, y0 - 5.5, off), gl.z - .80 - .5 * eio(seg(t, 1.62, 1.86))          # he lies on its end like on a kickboard: chin on the mat, both arms stretched over it, the waves run out before they get there; then it is pulled out from under him
    pts = lambda q: (lerp(y0, y1, min(1, q / .9)), lerp(z0, z1, ease(min(1, q / .9))) + (1.1 * math.sin(q * 9 - T * 15) + .3 * math.sin(q * 16 - T * 11)) * q * (1 - q * .55) * (1 - ease(seg(q, .34, .80))) * lerp(1, .5, off)); NH.carpet.set(pts, 1.0, 0, T)
    he = Vector((lerp(-.2, gr.x, u), lerp(y - 22, gr.y - 2.1, u), lerp(.2, gr.z - 1.97, eout(seg(t, 0, .27))) + .75 * math.sin(math.pi * seg(t, .10, .47)))) + Vector((0, -7 * sl * sl, -5.0 * seg(t, 2.12, d) ** 2)); N.free() if t >= 1.80 else None; kl = eio(seg(t, 1.80, 2.0)); fl = eio(seg(t, 2.12, 2.3)); fp = dict(flag_pose(T, u), lean=lerp(.2, 1.45, u) + .035 * math.sin(T * 9)); fp.update(up=lerp(.5, 1.30, kl), tilt=1.12 * kl, aL=lerp(2.95, 1.5, kl) + fl * 1.1 * math.sin(T * 26), aR=lerp(2.95, 1.5, kl) - fl * 1.1 * math.sin(T * 26)); fc = dict(FEAR, o=.7 * (1 - eio(seg(t, 1.05, 1.3)))) if t < 1.25 else dict(w=.95, es=1.1, pu=1.0, by=.5, bt=.1, mc=-.1, mw=.7, o=.05, gy=-.7 if t < 1.75 else .0, sweat=1.0); fc.update(dict(o=1.15, w=1.08, bt=1.0, mw=1.1) if t > 2.16 else {}); put(N, dict(B0, **fc, **fp, x=he.x, y=he.y, z=he.z, ry=yaw_to(0, 1)), T, talk('09', T, .6, 1.0))
    if t < 1.80: [N.reach(q, gr + Vector((sx * .80, .85, -.27)), None) for q, sx in (('L', 1), ('R', -1))]
    DU.set(ev, T); a = lerp(-28, -196, eio(t / d)); co = he + Vector((0, 1.0, 1.6)); r = lerp(12.5, 7.6, eio(seg(t, .1, 1.3))); p = orb(co, r, a, max(1.1 + 1.2 * eio(seg(t, 0, .3)), co.z + lerp(-2.4, 1.8, eio(t / d)))); shoot(p, co + Vector((0, 2.2 * (1 - seg(t, .8, 1.5)), 1.6 * (1 - seg(t, .8, 1.5)))), lerp(19, 24, eio(t / d)), quake(T, ev, y, .03), T=T, roll=.10 * math.sin(T * 3)); light_(co, p, 420, 500, 170)
def s9(T, t, d):
    """he lands on his back, the camera spins up over him, the last shoes step over him, then the road is empty"""
    c = CUT['s9']; sky('sunset', win=.8); gone(HO); nocars(70, 150); u = eout(min(1, t / .55)); y = 104 + 5.0 * u; ro = -2 * PI_ * 1.0 * (1 - u); put(N, dict(B0, w=1.0, es=1.1, pu=.8, by=.8, bt=.9, mc=-.5, mw=.9, wv=.6, x=0, y=y, z=lerp(1.2, -1.15, u) + 1.4 * math.sin(PI_ * min(1, t / .5)) * (t < .5), ry=yaw_to(0, 1), lean=-1.50 + ro, lL=.35, lR=.15, aL=1.4, aR=1.5, sL=1.0, sR=1.0, up=.25, o=.3 * bump(t - .3, .3), gx=.5 * math.sin(T * 5) * (t > .6)), T); ev = []; v_ = 15.0
    for k, x, y0, ph in ((KN, 0, 134, 2.0), (8, .4, 103.5, 3.4), (7, -14.0, 156, 5), (5, 0.0, 86.5, 9.0)):
        pa = north(x, y0 - ph); WA[k].walk(ph + v_ * t, (lambda f_: (lambda dd: (f_(dd)[0], f_(dd)[1], yaw_to(0, -1))))(pa) if k == KN else pa, .4, T, G); ev += [(c + a, b, q, e) for a, b, q, e in WA[k].steps(pa, v_, 0, d, ph)]
    NH.look(lid=.1, gz=-.6, pu=1.1, brow=-1, up=.3, glow=1.0); DU.set(ev + [(c + .05, 0, 104, 1.6), (c + .45, 0, 108, 1.4)], T); up_ = eio(seg(t, .22, .85)); dn_ = eio(seg(t, 1.0, d)); clear((0, 106), 11); p = Vector((.7, y - 5.6, 2.3)).lerp(Vector((0, y - .9, 9.4)), up_).lerp(Vector((.2, y - 7.6, 6.0)), dn_); l = Vector((0, y + .4, 1.3)).lerp(Vector((0, y - .1, 0)), up_).lerp(Vector((0, y + 5.0, 3.4)), dn_); shoot(tuple(p), tuple(l), lerp(lerp(18, 17, up_), 18.5, dn_), quake(T, ev, y, .05), T=T, roll=-2 * PI_ * eio(seg(t, .18, 1.45))); light_((0, y, 1.5), p, 300, 300, 160)
def s10(T, t, d):
    """they are gone. Lamps go on one by one"""
    c = CUT['s10']; k = t / d; sky('sunset', 'dusk', eio(k * .9), win=1.0); gone(HO); v_ = 10.0
    for i, kk in enumerate([KN] + [q for q in SIT if q != KN][:11]): x0, y0 = ((0, 168) if kk == KN else ((-8.0, 8.0)[i % 2], 190 + 22 * (i // 2) + 9 * (i % 2))); WA[kk].walk(5 * i + v_ * t, north(x0, y0), .1, T + i, G)
    for j, (o, L_) in enumerate(H['lamps']): yl = L_.location.y; on = clamp((T - c - .5 - (112 - yl) / 70) / .08); o['lit'] = float(on); o.update_tag(); L_.data.energy = 900 * on
    put(N, dict(B0, w=1.0, es=1.05, pu=.9, by=.7, bt=.9, mc=-.7, x=0, y=109, z=-1.32, ry=yaw_to(0, 1), lL=1.45, lR=1.35, aL=-.1, aR=.1, sL=.3, sR=.3, lean=-.06 - .05 * math.sin(T * 2), up=-.1), T); K = eio(k); p = (lerp(-2.4, -.6, K), lerp(97.5, 89, K), lerp(2.0, 4.8, K)); shoot(p, (1.2, 150, lerp(13, 15, K)), lerp(19, 18, K), .004, T=T, roll=.0); light_((0, 109, 2), p, 60, 700, 40, rc=(1.0, .62, .38))
def xpose(T, y, x=0.0, yaw=None, door=0.0, carpet=0.0, z=0.0, **lk):
    XH.place(x, y, z, yaw_to(0, 1) if yaw is None else yaw); [setattr(q, 'rotation_euler', (0, 0, s_ * 1.9 * door)) for q, s_ in zip(XH.doors, (-1, 1))]; XH.look(**dict(dict(pu=0, glow=1.0, lid=.02), **lk))
    if carpet > .02: XH.tongue.set(lambda q: ((XH.F - .6 - 24 * q), .52 - .47 * ease(q * 8) + .05), carpet, .0, T)
def s11(T, t, d):
    """one house stayed"""
    c = CUT['s11']; sky('dusk', lamps=1.0, win=1.0); gone(HO); nocars(44, 80); o = eio(seg(T, LN['11'] + 1.75, LN['11'] + 2.3)); xpose(T, 58, door=o, carpet=eio(seg(T, LN['11'] + 1.95, c + d + .2)))
    tn = eio(seg(t, .15, .65)); put(N, dict(B0, w=1.0, es=1.05, by=.6, bt=.3, x=0, y=103, z=-1.32 * (1 - eio(seg(t, .0, .5))), ry=lerp(yaw_to(0, 1), yaw_to(0, 1) - PI_, tn), lL=1.45 * (1 - eio(seg(t, 0, .5))), lR=1.35 * (1 - eio(seg(t, 0, .5))), aL=.1, aR=.1), T); K = eio(t / d); p = (lerp(4.6, 1.9, K), lerp(118, 112.5, K), lerp(3.0, 4.6, K)); shoot(p, (lerp(-.5, 0, K), 58, lerp(8.6, 8.0, K)), lerp(21, 27, K), .003, T=T, roll=0); light_((0, 103, 3), p, 120, 900, 60, rc=(1.0, .75, .4), side=-1)
def s12(T, t, d):
    """relief... and doubt"""
    c = CUT['s12']; sky('dusk', lamps=1.0, win=1.0); gone(HO); nocars(44, 80); xpose(T, 60, door=1.0, carpet=1.0); q = eio(seg(T, LN['12'] + .45, LN['12'] + .85)); y = 97 - 3.0 * t * (1 - q * .7); put(N, dict(B0, **walkv(T, 1 - q * .7), w=lerp(.85, 1.0, q), es=1.05, pu=lerp(1.05, .8, q), by=lerp(.4, .8, q), bt=lerp(.1, .6, q), mc=lerp(.9, -.25, q), mw=lerp(1.1, .8, q), blush=.6 * (1 - q), x=0, y=y, ry=yaw_to(0, -1)), T); K = eio(t / d); p = (lerp(-2.6, -1.4, K), y - lerp(9.0, 6.6, K), 3.0); shoot(p, (.1, y, lerp(3.3, 3.4, K)), lerp(26, 27, K), .003, T=T); light_((0, y, 3.2), p, 420, 700, 120, kc=(1.0, .82, .55), rc=(.55, .7, 1.0)); FACING.append(('noob', N, p))
def s13(T, t, d):
    """...was never on our street. The windows blink"""
    c = CUT['s13']; sky('dusk', 'night', .35, lamps=1.0, win=1.0); gone(HO); nocars(44, 80); b = c + d - .62; bl = 1.0 if 0 <= T - b < .13 else 0; e = eio(seg(T, b + .10, b + .16)); xpose(T, 70, door=1.0, carpet=1.0, lid=max(.02, bl), pu=.92 * e, slit=.34, gx=0, gz=-.55, brow=.25 * e, glow=1.0); put(N, dict(B0, x=-.1, y=91.5, ry=yaw_to(0, -1), aL=.05, aR=.05), T); K = t / d; p = (lerp(.6, .1, K), lerp(97.5, 92.6, K), lerp(5.2, 6.4, K)); shoot(p, (0, 70, lerp(9.2, 10.4, K)), lerp(24, 33, K), .002, T=T, roll=lerp(0, .03, K)); light_((0, 91, 3), p, 30, 700, 20, rc=(1.0, .75, .4))
FT = [(-10.5, 8.5), (-13.0, 0.0), (-10.5, -8.5), (10.5, 8.5), (13.0, 0.0), (10.5, -8.5)]
def spider(T, x, y, z, yaw, out=1.0, run=0.0, d=0.0, pitch=0.0, roll=0.0, sq=0.0, gz=0.0):
    """six legs around the fake house; run = gallop: legs swing in two groups of three, d = way travelled"""
    XH.place(x, y, z, yaw, pitch, roll, sq); f = Vector((math.sin(yaw), -math.cos(yaw), 0)); r = Vector((math.cos(yaw), math.sin(yaw), 0)); S = 11.0; fe = []
    for i, (lx, ly) in enumerate(FT):
        ph = 0 if i in (0, 4, 2) else 1; o = 0.0; h = 0.0
        if run > 0: c = d / S - ph; n = math.floor(c / 2); q = c / 2 - n; st = .5; D0 = (2 * n + ph + st) * S; q2 = clamp((q - st) / (1 - st)); o = (D0 + 2 * S * ease(q2) - d - S * .5) * run; h = 5.0 * math.sin(PI_ * q2) * run
        w = Vector((x, y, 0)) + r * lx + f * (ly + o); fe.append((w.x, w.y, .5 + h + gz))
    XH.crawl(fe, out)
def s14(T, t, d):
    """it opens"""
    c = CUT['s14']; sky('dusk', 'night', .5, lamps=1.0, win=1.0); gone(HO); nocars(44, 80); y = 70; u = eio(seg(t, .10, .55)); up = eio(seg(t, .45, 1.0)); rr = seg(t, 1.0, 1.15); roar = rr * (1 + .1 * math.sin(T * 50)); [setattr(q, 'rotation_euler', (0, 0, s_ * 1.9)) for q, s_ in zip(XH.doors, (-1, 1))]
    spider(T, 0, y, 6.6 * up + .25 * math.sin(T * 40) * (u < 1) * u, yaw_to(0, 1), out=eio(seg(t, .25, .80)), pitch=lerp(0, .12, up) + .10 * roar, sq=-.06 * roar); XH.open(lerp(0, 16, u) + 34 * eout(rr) + 3 * math.sin(T * 44) * rr); XH.look(lid=lerp(.30, .04, rr), pu=.95, slit=.30, gx=0, gz=-.6, brow=.2 + .8 * u, glow=1.0); XH.lick(.10 + .32 * eout(seg(t, 1.05, 1.5)), 6.6 * up, T, 1.0)
    put(N, dict(B0, **FEAR, x=0, y=90.5, z=.0, ry=yaw_to(0, -1), lean=-.10 - .18 * rr, aL=.4 + .9 * rr, aR=.4 + .9 * rr, sL=.4, sR=.4, tr=.6), T); DU.set([(c + .5 + .06 * i, FT[i % 6][0], y - FT[i % 6][1], 1.5) for i in range(6)], T); K = eio(t / d); p = (lerp(-1.8, 1.2, K), lerp(97.5, 100.5, K), lerp(1.5, 1.3, K)); shoot(p, (0, lerp(74, 70, K), lerp(9.5, 13.0, K)), lerp(24, 17, K), .05 * roar, T=T, roll=lerp(.03, -.06, K)); light_((0, 90, 3), p, 160, 900, 80, rc=(1.0, .75, .4)); xl((-4, y + 21, 5.0), (0, y + 4, 15), lerp(500, 2600, eio(seg(t, .15, 1.0))))
def s15(T, t, d):
    """from inside the mouth"""
    c = CUT['s15']; sky('dusk', 'night', .4, lamps=1.0, win=1.0); gone(HO); nocars(44, 80); y = 72; op = lerp(52, 27, eio(seg(t, .55, d))); [setattr(q, 'rotation_euler', (0, 0, s_ * 1.9)) for q, s_ in zip(XH.doors, (-1, 1))]; spider(T, 0, y, 6.6, yaw_to(0, 1)); XH.open(op); XH.look(lid=.05, pu=.95, slit=.3, brow=1, glow=1.0); XH.tongue.show(False); put(N, dict(B0, **FEAR, **{k: v for k, v in runv(T, 1.0).items() if k in ('lL', 'lR', 'kL', 'kR', 'z')}, x=.2, y=99 + 5 * t, ry=yaw_to(0, -1), lean=-.25, aL=2.5, aR=2.4, sL=.4, sR=.4, tr=1.0), T, dict(o=1.2, mw=1.2)); K = eio(t / d); xl((0, y + 14, 24), (0, y + 2, 15), 2400); p = (lerp(1.2, .3, K), y + lerp(3.0, 2.2, K), lerp(20.2, 19.6, K)); shoot(p, (0, 104, lerp(5.5, 7.0, K)), lerp(17.0, 19, K), .02, T=T, roll=.07 * math.sin(T * 4)); light_((0, 100, 3), (0, 90, 9), 700, 700, 200)
def s16(T, t, d):
    """THAT is why they run"""
    c = CUT['s16']; sky('dusk', 'night', .4, lamps=1.0, win=1.0); gone(HO); nocars(56, 64); v_ = 19.0; y = 78 - v_ * .82 * t; yx = 108 - v_ * 1.06 * t; [setattr(q, 'rotation_euler', (0, 0, s_ * 1.9)) for q, s_ in zip(XH.doors, (-1, 1))]; dd = v_ * 1.06 * t + 3; spider(T, 1.2 * math.sin(T * 6), yx, 6.0 + .9 * math.sin(T * 13), yaw_to(0, -1), run=1.0, d=dd, pitch=.20 + .06 * math.sin(T * 13), roll=.06 * math.sin(T * 6.5)); XH.open(34 + 14 * math.sin(T * 13)); XH.look(lid=.05, pu=.95, slit=.3, gz=-.7, brow=1.0, glow=1.0); XH.lick(.42 + .1 * math.sin(T * 7), 6.0, T, 2.0)
    put(N, dict(B0, **FEAR, **runv(T, 1.15), x=-.9 + .5 * math.sin(T * 4), y=y, ry=yaw_to(.08 * math.sin(T * 4), -1)), T, dict(o=1.0 + .2 * math.sin(T * 22), mw=1.2)); ev = [(c + (n * 11 - 3) / (v_ * 1.06), (12, -12)[n % 2], 108 - (n * 11 - 3) + 0, 1.5) for n in range(1, 6)]; DU.set(ev, T); hop(T, ev, 1.5); K = eio(t / d); p = (lerp(4.4, -3.4, K), y - lerp(9.5, 8.0, K), lerp(1.3, 2.0, K)); shoot(p, (0, y + 6, lerp(6.4, 7.6, K)), lerp(16.5, 18, K), .03 + quake(T, ev, yx, .05), T=T, roll=lerp(-.10, .08, K)); light_((0, y, 3), p, 420, 700, 160, rc=(1.0, .8, .4)); xl((4, yx - 22, 6), (0, yx, 14), 2700); FACING.append(('noob', N, p))
def s17(T, t, d):
    """the carpet catches his foot"""
    c = CUT['s17']; sky('dusk', 'night', .4, lamps=1.0, win=1.0); gone(HO); nocars(44, 80); gr = eio(seg(t, .10, .32)); pull = eio(seg(t, .55, d)); yx = 66.0; y0 = 38; y = lerp(y0, yx - 9.6, pull); [setattr(q, 'rotation_euler', (0, 0, s_ * 1.9)) for q, s_ in zip(XH.doors, (-1, 1))]; spider(T, 0, yx, 5.4, yaw_to(0, -1), pitch=.22); XH.open(44); XH.look(lid=.05, pu=.95, slit=.3, gz=-.8, brow=1.0, glow=1.0)
    L = 24.0; reach_ = yx - 6.3 - y; XH.tongue.set(lambda q: (XH.D * .10 - lerp(0, yx + XH.D * .1 - y, q), lerp(XH.zs - .05, -4.75 + .1, ease(q * 2.2)) if q < .46 else -4.75 + .35 * math.sin(q * 20 - T * 14) * (1 - q)), lerp(.55, .985, gr), 0, T)
    ex = dict(lL=.2 + .5 * math.sin(T * 25), lR=-.2 - .5 * math.sin(T * 25)) if gr > .9 else {}; put(N, dict(B0, **FEAR, **(runv(T, 1.15) if gr < .6 else dict(z=-1.05 + .12 * abs(math.sin(T * 17)), lean=1.42, aL=2.9, aR=2.9, sL=.5, sR=.5, eL=.3 + .3 * math.sin(T * 20), eR=.3 - .3 * math.sin(T * 20), up=.75)), x=0, y=y, ry=yaw_to(0, -1)), T, dict(o=1.15, mw=1.2, **ex)); K = eio(t / d); nocars(20, 70); clear((0, 34), 12); xl((3, y - 9, 6), (0, yx, 13), 2700); p = (lerp(-1.8, -.6, K), lerp(y0 - 6.8, y - 10.5, K), lerp(.9, 1.5, K)); shoot(p, (0, y + 5, lerp(4.6, 7.6, K)), lerp(17, 16, K), .03, T=T, roll=-.05); light_((0, y, 1.5), p, 420, 600, 160); DU.set([(c + .4 + .13 * i, 0, lerp(y0, yx - 10, eio(seg(.4 + .13 * i, .55, d))) - 1.5, .7) for i in range(9)], T)
def s18(T, t, d):
    """good night, house"""
    c = CUT['s18']; sky('night', 'dusk', .35, lamps=1.0, win=1.0); gone(HO); nocars(40, 72); yx = 66.0; y = yx - 9.0; [setattr(q, 'rotation_euler', (0, 0, s_ * 1.9)) for q, s_ in zip(XH.doors, (-1, 1))]; spider(T, 0, yx, 2.2 + .12 * math.sin(T * 2), yaw_to(0, -1), pitch=.16); XH.open(46 + 1.5 * math.sin(T * 2)); XH.look(lid=.12, pu=.95, slit=.3, gz=-.95, brow=.9, glow=1.0); XH.tongue.show(False); cl = eio(seg(t, .30, .55)); put(N, dict(B0, w=1.0, es=1.05, pu=.85, sz=1.0 if cl > .5 else 0, by=.8, bt=.9, mc=-.35, mw=.8, wv=.5, tear=clamp((t - .4) / .8), x=0, y=y, z=-1.32, ry=yaw_to(.10, -1), lL=1.45, lR=1.40, aL=.75, aR=.75, eL=1.3, eR=1.3, sL=-.3, sR=-.3, lean=.10, up=-.10, tr=.35), T, talk('15', T, .30, .8)); K = eio(t / d); p = orb((0, y), lerp(8.4, 6.6, K), lerp(-118, -76, K), lerp(1.7, 2.1, K)); shoot(p, (0, y + 1.2, lerp(3.5, 2.7, K)), lerp(21, 24, K), .002, T=T); light_((0, y, 2.2), p, 460, 800, 110, kc=(.80, .88, 1.0), rc=(.85, 1.0, .35)); FACING.append(('noob', N, p))
def s19(T, t, d):
    """boom. boom."""
    c = CUT['s19']; sky('night', 'dusk', .35, lamps=1.0, win=1.0); gone(HO); nocars(44, 80); yx = 66.0; bo = [c + .22, c + .80]; q = sum(bump(T - b, .16) for b in bo if T >= b); gx = lerp(0, -.95, eio(seg(t, .34, .50))); [setattr(q_, 'rotation_euler', (0, 0, s_ * 1.9)) for q_, s_ in zip(XH.doors, (-1, 1))]; spider(T, 0, yx, 2.2 + .5 * q, yaw_to(0, -1), pitch=.10); XH.open(lerp(46, 20, eio(seg(t, .3, .6))) + 5 * q); XH.look(lid=.02, pu=lerp(.95, .7, eio(seg(t, .3, .5))), slit=.42, gx=gx, gz=-.2, brow=lerp(.9, -.7, eio(seg(t, .3, .55))), up=.3 * seg(t, .3, .5), glow=1.0); hop(T, [(b, 0, 60, 1.6) for b in bo]); K = eio(t / d); p = (lerp(-6, -4.6, K), yx - lerp(23, 20.5, K), 9.0); xl((0, yx - 26, 3), (0, yx, 14), 4200); shoot(p, (0, yx - 4, 14.2), lerp(25, 28, K), .10 * q, T=T, roll=.02)
def hero(T, x, y, yaw, dd, run=1.0, z=None, pitch=None, brow=1.0, lid=.12, **k): NH.look(lid=lid, gx=k.get('gx', 0), gz=k.get('gz', -.35), pu=1.0, brow=brow, glow=1.0); NH.door.rotation_euler = (0, 0, -1.9); NH.carpet.show(False)
def s20(T, t, d):
    """no house ever came back for anyone"""
    c = CUT['s20']; sky('sunset', 'dusk', .35, lamps=1.0, win=1.0); gone(HO); st = c + 1.35; w = WA[KN]; x, y = 1.5, 148; g = G(x, y); hero(T, 0, 0, 0, 0, lid=lerp(.55, .16, eio(seg(t, .75, 1.0)))); w.body(x, y, g + w.hL * (.97 + .012 * math.sin(T * 5)) - .9 * eio(seg(t, 1.6, 2.1)), yaw_to(0, -1), .03 + .10 * eio(seg(t, 1.6, 2.1)), .02 * math.sin(T * 2)); w.legs.show(True); lf = eio(seg(t, 1.05, 1.2)) * (1 - eio(seg(t, 1.26, 1.36))); f = yaw_to(0, -1); w.legs.set(w.hips(), [(Vector((x - 4.2, y + .5, g + 1.7)), 0, f - .12), (Vector((x + 4.2, y - 1.5 - 4 * eio(seg(t, 1.05, 1.36)), g + 1.7 + 4.2 * lf)), .35 * lf, f + .12)], f)
    indoor(MO, .0, -.7, dict(B0, w=.8, bt=-1.1, by=-.5, mc=-.7, mw=.9, lt=-.7, lean=.12, aR=2.6 + .1 * math.sin(T * 9), aL=.3), T); roof(DA, dict(B0, w=.95, bt=-.9, by=-.3, o=.6, mw=1.0, aR=2.7, sR=.2, aL=.4), T); hold(DA, 'R', PL, rx=math.pi - 0.2); DU.set([(c + 1.36, x + 4, y - 5.5, 2.4)], T); K = eio(t / d); p = (lerp(-2.5, -1.0, K), lerp(96, 107, K), lerp(1.6, 2.2, K)); shoot(p, (1.2, y, lerp(17.5, 19.5, K)), lerp(24, 28, K), .06 * bump(T - c - 1.36, .2) * (T > c + 1.36), T=T); light_((1.5, y - 8, 16), p, 0, 0, 0)
def roof(ch, v, T, lx=-2.8, lz=None):
    M_ = WA[KN].Mx @ Matrix.Translation((lx, -1.0, 18.8)); e = M_.to_euler('XYZ'); w = dict(v); w.update(x=M_.translation.x, y=M_.translation.y, z=M_.translation.z, ry=e.z); ch.T = T; ch.pose(w, T); ch.c.root.rotation_euler = (e.x, e.y, e.z); ch.fc.draw(w, T); return w
def s21(T, t, d):
    """it runs"""
    c = CUT['s21']; sky('sunset', 'dusk', .4, lamps=1.0, win=1.0); gone(HO); nocars(50, 78); v_ = 40.0; w = WA[KN]; pa = lambda dd: (0.6, 128 - dd, yaw_to(0, -1)); w.S = 15.0; w.walk(v_ * t + 4, pa, 1.0, T, amp=1.2); hero(T, 0, 0, 0, 0); indoor(MO, .0, -.9, dict(B0, w=.8, bt=-1.2, by=-.5, o=1.0, mw=1.2, lean=.35, aR=2.9 + .4 * math.sin(T * 17), aL=1.0), T); roof(DA, dict(B0, w=1.0, bt=-.8, o=1.0, mw=1.2, aR=2.4, aL=2.4, lean=.2), T); hold(DA, 'R', PL, rx=math.pi - 0.2); ev = [(c + a, b, q, e) for a, b, q, e in w.steps(pa, v_, 0, d, 4, 2.2)]; DU.set(ev, T); hop(T, ev, 1.6); w.S = 13.0; u = t / d; p = (lerp(5.5, 3.4, u), lerp(72, 62, u), 1.2); xl((2.5, 63, 1.2), (0, 72, 13), 2600, (1.0, .80, .58)); shoot(p, (0, 128 - v_ * t - 4, lerp(11, 15.5, u)), lerp(21, 14.5, eio(u)), quake(T, ev, 70, .11), T=T, roll=lerp(-.08, .10, u)); light_((0, 90, 14), p, 0, 0, 0)
def s22(T, t, d):
    """the kick. Time stands still, the camera flies once around it"""
    c = CUT['s22']; sky('sunset', 'dusk', .35, lamps=1.0, win=1.0); gone(HO); A_, B_ = .28, 1.85; q = t if t < A_ else (A_ + (t - A_) * .10 if t < B_ else A_ + (B_ - A_) * .10 + (t - B_) * 1.2); hit = .38; w = WA[KN]; yx = 66.0; u = clamp(q / hit); yh = lerp(108, 88.5, u) - 6.0 * max(0, q - hit); zh = lerp(8, 17.5, eout(u)) - 5.0 * max(0, q - hit); f = yaw_to(0, -1); hero(T, 0, 0, 0, 0, lid=.10); w.body(0.5, yh, zh, f, lerp(.05, -.42, u), .06); w.legs.show(True); ft = Vector((1.2, lerp(yh - 8, yx + 13.0, ease(u)), lerp(6, 15.5, u))) + Vector((0, -9.0 * max(0, q - hit), .5 * max(0, q - hit))); w.legs.set(w.hips(), [(Vector((-4.5, yh + 7, zh - 5.5)), .8, f), (ft, -1.25, f)], f); w.legs.L = 7.4
    indoor(MO, .0, -.8, dict(B0, w=.8, bt=-1.2, by=-.5, o=1.1, mw=1.2, lean=.3, aR=2.8, aL=1.2), T); roof(DA, dict(B0, w=1.0, bt=-.6, o=1.1, mw=1.2, aR=2.6, aL=2.8, lean=-.2, lL=.5, lR=-.4), T); hold(DA, 'R', PL, rx=math.pi - 0.2); h = max(0, q - hit); k_ = eout(min(1, h / .10)); [setattr(q_, 'rotation_euler', (0, 0, s_ * 1.9)) for q_, s_ in zip(XH.doors, (-1, 1))]; spider(T, 0, yx - 16 * h, 5.0 + 9 * h, yaw_to(0, 1), out=.62, pitch=-.30 * k_ - 1.2 * h, roll=.10 * k_, sq=.16 * k_ * math.exp(-h * 9), gz=9 * h); XH.open(lerp(26, 52, k_)); XH.look(lid=.02, pu=.75, slit=.5, gz=.2, gx=.2, brow=-1.0, up=.4, glow=1.0); XH.tongue.show(False)
    put(N, dict(B0, w=1.0, es=1.15, by=.9, bt=.5, x=-4.2, y=yx - 9.5, z=-1.32, ry=yaw_to(.5, 1), lL=1.45, lR=1.4, aL=1.2, aR=1.0, sL=.6, sR=.6, up=.45), T, dict(o=.9, mc=.5)); teeth(q - hit, (1.0, yx + 7.0, 15.0)); DU.set([(c + .30, 0, yx + 9, 2.4)], T, life=2.4); clear((0, 72), 40); nocars(40, 100); ua = eio(clamp(t / 2.05)); a = lerp(-26, 208, ua); r = lerp(30, 29, ua); ce = (0.5, yx + 9.0 - 13.0 * eio(seg(t, 1.75, d))); p = orb(ce, r, a, lerp(3.5, 41.0, math.sin(PI_ * clamp(ua * 1.02)) ** 1.5)); xl(tuple(Vector(p) + Vector((0, 0, 6))), (ce[0], ce[1], 14), 5000, (1.0, .82, .62)); shoot(p, (ce[0], ce[1], 14.5), 16.0, .16 * bump(t - B_, .18) * (t > B_), T=T, roll=.12 * math.sin(PI_ * clamp(t / 2.05))); light_((0, yx, 14), p, 0, 0, 0)
TE = []
def teeth(h, c):
    """the teeth of the fake house fly"""
    if not TE:
        r = random.Random(2); K = BT.Kit('flytooth'); K.add(BT.lathe([(0, -.3), (.62, -.3), (.60, 0), (.36, 1.1), (0, 2.0)], 14), m['tooth']); me = K.mesh(); TE.extend([(BT.place('flytooth', me), [r.uniform(-1, 1) for _ in range(6)]) for _ in range(16)])
    for o, q in TE:
        if h <= 0: o.location = (0, -900, 0); continue
        o.location = (c[0] + q[0] * (2 + 16 * h), c[1] - 2 + q[1] * (2 + 9 * h) - 12 * h, max(.5, c[2] + q[2] * (2 + 13 * h) + 7 * h - 11 * h * h)); o.rotation_euler = (q[3] * 9 * h * 3 + q[0] * 3, q[4] * 26 * h, q[5] * 3)
_pk0 = park
def park():
    _pk0(); teeth(-1, (0, 0, 0)); WA[KN].S = 13.0
    if STAR: STAR[0].hide_render = True
    if CAT: CAT['root'].location = (0, -900, 0)
STAR = []; FLAGS = [o for o in D.objects if o.name.startswith('bd_flags')]
def star_(q, k, p, T):
    """a little four-pointed star far away in the sky"""
    if not STAR:
        K = BT.Kit('tingstar'); V_ = [(0, 0, 1.0), (.13, 0, .13), (1.0, 0, 0), (.13, 0, -.13), (0, 0, -1.0), (-.13, 0, -.13), (-1.0, 0, 0), (-.13, 0, .13)]; me = D.meshes.new('tingstar'); me.from_pydata(V_, [], [tuple(range(8))]); mt = D.materials.new('tingstar'); mt.use_nodes = True; nt = mt.node_tree; nt.nodes.clear(); e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (1.0, .95, .75, 1); e.inputs[1].default_value = 9.0; o_ = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o_.inputs[0]); me.materials.append(mt); o = D.objects.new('tingstar', me); SC.collection.objects.link(o); STAR.append(o)
    o = STAR[0]; o.hide_render = k <= .01
    if k > .01: o.location = q; f = (Vector(p) - Vector(q)); o.rotation_euler = (f.to_track_quat('-Y', 'Z') @ Euler((0, .5 * math.sin(T * 9), 0)).to_quaternion()).to_euler(); o.scale = (k, k, k)
def s23(T, t, d):
    """over the hills and far away: ting"""
    c = CUT['s23']; sky('sunset', 'dusk', .4, lamps=1.0, win=1.0); gone(HO); fl = .76; u = clamp(t / fl); A_ = Vector((1.0, 46, 25)); B_ = Vector((-20, -95, 92)); q = A_.lerp(B_, u ** .80); s_ = lerp(1.0, .10, u ** .7)
    if u < 1: XH.place(q.x, q.y, q.z, yaw_to(0, 1) + 9 * t, -1.2 - 6 * t); XH.e.matrix_world = XH.Mx @ Matrix.Scale(s_, 4); XH.legshow(False); XH.open(40); XH.look(lid=.02, pu=.7, brow=-1, glow=1.0)
    w = WA[KN]; f = yaw_to(-.12, -1); dn = eio(seg(t, .15, .55)); w.body(12.4, 60, w.hL * .95 + .12 * math.sin(T * 9), f, lerp(-.10, .04, dn)); w.legs.show(True); w.legs.set(w.hips(), [(Vector((8.8, 60, 1.7)), 0, f), (Vector((15.8, lerp(48, 58.5, dn), lerp(9.5, 1.7, dn))), -.9 * (1 - dn), f)], f); hero(T, 0, 0, 0, 0, brow=.5, lid=.2)
    ju = abs(math.sin(T * 9)); put(N, dict(B0, w=.8, mc=1.0, o=.7, x=-3.0, y=71, z=.45 * ju, ry=yaw_to(.10, -1), aL=2.7 + .3 * math.sin(T * 18), aR=2.7 - .3 * math.sin(T * 18), sL=.25, sR=.25, up=.25), T); DU.set([(c + .56, 15.8, 57, 1.6)], T); nocars(30, 110); hide_(FLAGS); clear((0, 72), 26)
    for i in range(16):                                                    # smoke along its way
        ui = i / 16 * 1.0; age = u - ui
        if age > 0 and i < len(DU.o): z_ = A_.lerp(B_, ui ** .80); o = DU.o[-1 - i]; o.location = (z_.x + .8 * math.sin(i * 2.1), z_.y, z_.z + .6 * math.cos(i * 1.7)); g = (2.4 + 1.2 * ui) * min(1, age * 14) * max(0, 1 - max(0, t - fl * ui - .25) * 1.5); o.scale = (max(.01, g),) * 3
    p = (-3.4, lerp(91, 89, u), 3.0); star_(B_, 11 * max(0, math.sin(PI_ * clamp((t - fl + .02) / .30))), p, T); shoot(p, (.6, 40, lerp(18.0, 24.0, eio(u))), lerp(19.5, 20.5, u), .05 * bump(t, .2), T=T, roll=.03); light_((-3, 71, 3), p, 160, 500, 60)
def hug24(T, lic, hu):
    """arms: they flap at his sides while he is licked (never through the mat), then close under it"""
    q = .22 * math.sin(T * 24) * lic * (1 - hu); return dict(aL=lerp(.10 - .25 * lic, 1.46, hu), aR=lerp(.10 - .25 * lic, 1.46, hu), sL=lerp(.35 + .45 * lic, -.28, hu) + q, sR=lerp(.35 + .45 * lic, -.28, hu) - q)
def s24(T, t, d):
    """it came back for him. First its face, then the camera whips round to his"""
    c = CUT['s24']; sky('dusk', 'sunset', .5, lamps=1.0, win=1.0); gone(HO); w = WA[KN]; dn = eio(seg(t, .05, .55)); z = lerp(w.hL * .95, 3.4, dn) + .16 * math.sin(T * 7); y = 74; f = yaw_to(0, -1); w.body(0, y, z, f, .10 * dn, .02 * math.sin(T * 3), .05 * math.sin(T * 7)); w.legs.show(True); w.legs.set(w.hips(), [(Vector((-7.4, y - 1, 1.7)), 0, f - .4), (Vector((7.4, y - 1, 1.7)), 0, f + .4)], f, knee=Vector((0, -1, .8))); hp = eio(seg(t, .55, .85)); lk = eio(seg(t, .82, 1.02)); NH.look(lid=lerp(.12, .55, hp), gx=0, gz=-.9, pu=1.25, brow=-.5, up=.3, glow=1.0); NH.door.rotation_euler = (0, 0, -1.9)
    yn = 60.5; hu = eio(seg(t, 1.78, 2.15)); ny = yn; sw = math.sin(T * 13); bpy.context.view_layer.update(); gl = NH.carpet.o.matrix_world.inverted() @ Vector((0, yn + lerp(.62, .99, hu), lerp(3.72 + .42 * sw, 3.24, hu))); y0, z0 = NH.F - 1.0, .66; NH.carpet.set(lambda q: (lerp(y0, gl.y, min(1, q / .9)), lerp(z0, gl.z + 1.1 * (1 - lk), ease(min(1, q / .9))) + lerp(.9, .5, hu) * math.sin(PI_ * min(1, q / .9))), clamp(lk * 1.05), 0, T); lic = lk * clamp((t - .98) * 8) * (1 - hu)
    put(N, dict(B0, w=lerp(1.0, .75, hp), es=1.1, pu=1.1, by=.6 * (1 - hp), bt=.5 * (1 - hp), mc=lerp(-.3, 1.0, hp), mw=1.2, blush=.9 * hp, sz=1.0 if lic > .5 or hu > .6 else 0, tear=.7 * (1 - .5 * hp), x=0, y=ny, ry=yaw_to(.40, 1) if t > .8 else yaw_to(0, 1), up=.30 * (1 - lic) + .1 - .15 * hu, tilt=.22 * sw * lic + (.16 + .05 * math.sin(T * 5)) * hu, **hug24(T, lic, hu), eL=.7 * hu, eR=.7 * hu, lean=-.16 * lic + .14 * hu, side=.06 * sw * lic, o=.75 * lic + .25 * hu, hs=.10 * abs(sw) * lic), T)
    if t < .80: K = t / .80; p = orb((0, y - 9), lerp(21, 18, eio(K)), lerp(-142, -126, eio(K)), lerp(2.0, 2.6, K)); l = Vector((0, y - 6, lerp(9.8, 9.0, K))); le = 20
    else:
        g = eio(seg(t, .80, 1.10)); K = seg(t, 1.05, d); C_ = Vector((0, 60.5, 0)); pa = Vector(orb((0, y - 9), 18, -126, 2.6)) - C_; ra = math.hypot(pa.x, pa.y); aa = math.degrees(math.atan2(pa.y, pa.x)); yb = 0.0; ab = lerp(56, 44, K); r = lerp(ra, lerp(7.4, 6.7, K), g); a = lerp(aa, ab, g); p = tuple(C_ + Vector((r * math.cos(math.radians(a)), r * math.sin(math.radians(a)) + yb * .55, lerp(2.6, 5.3, g)))); l = Vector((0, y - 6, 9.0)).lerp(Vector((.1, ny + .2, 2.75)), g); le = lerp(20, 21.5, g)
    shoot(p, tuple(l), le, .004, T=T, roll=.05 * math.sin(PI_ * eio(seg(t, .80, 1.10)))); light_((0, ny, 3), p, 380, 560, 150); clear((2, 57), 14); nocars(40, 72)
def s25(T, t, d):
    """8:04"""
    c = CUT['s25']; sky('dusk', 'sunset', .5, lamps=1.0, win=1.0); gone(HO); w = WA[KN]; y = 74; f = yaw_to(0, -1); w.body(0, y, 3.4, f, .02); w.legs.show(False); NH.look(lid=.3, gz=-.8, gx=.4 * math.sin(T * 6), pu=1.0, brow=-.6, glow=1.0); NH.door.rotation_euler = (0, 0, -1.9); tp = abs(math.sin(T * 9)); indoor(MO, 0, -.9, dict(B0, w=.85, bt=-1.1, by=-.2, mc=-.7, mw=1.0, lt=-.6, lu=.15, aL=.5, sL=1.0, eL=1.8, aR=1.5 + .5 * tp, eR=.8, lean=.08, tilt=.08), T, talk('18', T, .85, 1.15)); put(N, dict(B0, w=1.0, x=-2.6, y=y - 11.5, ry=yaw_to(.35, 1), up=.35, aL=.05, aR=.05), T); K = eio(t / d); p = (lerp(-4.5, -2.4, K), y - lerp(19, 15.5, K), lerp(3.4, 5.2, K)); shoot(p, (.1, y - 7, lerp(7.4, 7.8, K)), lerp(25, 28, K), .004, T=T, roll=.02); light_((0, y - 7, 7), p, 460, 500, 170); FACING.append(('mom', MO, p))
CROWD = (('zig', -4.6, -2.2, .8), ('pim', -2.7, 2.8, .75), ('granny', -6.0, 4.8, .7), ('clerk', -1.3, 9.5, .7), ('otto', 6.9, 2.8, .8), ('baker', 2.7, 6.4, .8), ('guard', 4.9, 10.5, .75))
def s26(T, t, d):
    """the next evening the whole street says good night, and the houses wiggle. Count them"""
    c = CUT['s26']; wd = VL_['20']['words']; g0 = LN['20'] + wd[0]['start']; h0 = LN['20'] + wd[2]['start']; ha = seg(T, h0 + .05, h0 + .30) * (1 - seg(T, h0 + .85, h0 + 1.30)); sky('gold', 'sunset', .3, win=.45 + .55 * ha); hide_(H['props'].get('puddle', []))
    NH.look(lid=lerp(.12, .97, eio(seg(T, h0 + .15, h0 + .5))), gx=-.7, gz=-.7, pu=1.05, brow=-.3, up=.25 * ha, glow=.8); say = talk('20', T, .5, 1.0); wave = lambda ph: 2.35 + .35 * math.sin(T * 11 + ph)
    if ha > 0:
        for k_, w in WA.items():
            if k_ != KN and YK[k_] < 100: w.rise(.010 + .014 * abs(math.sin(T * 13 + k_)) * ha, jig=.55 * ha, T_=T + k_ * .7); w.legs.show(False)
    put(N, {**B0, **JOY, **dict(x=3.3, y=-2.8, z=.0, ry=yaw_to(lerp(.75, .45, eio(seg(t, 1.0, 1.5))), -.75), up=.18, tilt=.08 * math.sin(T * 3), aR=wave(0) if T > g0 - .25 else lerp(.1, wave(0), eio(seg(t, .15, .5))), sR=.25, aL=.15), **say}, T)
    for i, (n_, x, y, o_) in enumerate(CROWD): sd = -1 if x < 0 else 1; person(n_, **{**B0, **JOY, **dict(x=x, y=y, z=.10 * abs(math.sin(T * 6 + i)) * (T > g0), ry=yaw_to(sd * .55, -.83), up=.12, sR=.25, sL=.25, aR=wave(i) if x > 0 else .15, aL=.15 if x > 0 else wave(i), tilt=.08 * math.sin(T * 5 + i)), **say}, T=T)
    if CAT: CAT['root'].location = (.45, -2.4, .02); CAT['root'].rotation_euler = (0, 0, yaw_to(.1, -1)); TF.cat_pose(CAT, 'sit', T)
    u1 = eio(seg(t, .95, 1.75)); u2 = eio(clamp((T - (h0 + .75)) / (c + d - .45 - h0 - .75))); p = Vector((-2.4, -10.2, 2.3)).lerp(Vector((-.1, -14.6, 5.0)), u1).lerp(Vector((0, -15.4, 5.4)), seg(t, 1.75, 3.2)).lerp(Vector((1.5, 6, 33)), u2); l = Vector((6.6, -.2, 5.6)).lerp(Vector((0, 6, 3.7)), u1).lerp(Vector((-10, 44.4, 10)), u2)
    b_ = c + d - .42; bl = 1.0 if 0 <= T - b_ < .15 else 0; XH.look(lid=max(.02, bl), pu=.95 * eio(seg(T, b_ - .35, b_ - .2)), slit=.36, gx=.5, gz=-.35, glow=.9); shoot(tuple(p), tuple(l), lerp(lerp(21, 20.5, u1), 30, u2), .003, T=T, roll=lerp(.04, 0, u1)); light_((3.5, -2, 3), p, 260 * (1 - u2), 300 * (1 - u2), 100 * (1 - u2)); FACING.append(('noob', N, p))
_t = _s[_s.index("SHOTS = [(CUT[f.__name__], f) for f in ("):].replace("(s0, s1, s2, s3, s4, s5, s6, s7a, s7b, s7c, s8, s9, s10)", "(" + ", ".join(f"s{i}" for i in range(27)) + ")")
_t = _t.replace("SHOTS[i][1](T, T - FB_[i] / FPS, (FB_[i + 1] - FB_[i]) / FPS)", "SHOTS[i][1](T, T - FB_[i] / FPS, (FB_[i + 1] - FB_[i]) / FPS); kicks(SHOTS[i][1].__name__, T)"); assert '; kicks(' in _t
exec(compile(_t.replace("MODE != 'none'", "MODE not in ('none', 'events')"), 'runner', 'exec'))
if MODE == 'events':                                                       # every footfall with its distance and side as the camera hears it -> build/steps.json (used by the sound mix)
    _set = DU.set; _box = []
    def _spy(ev, T, *a, **k): _box[:] = list(ev); return _set(ev, T, *a, **k)
    DU.set = _spy; OUT_ = {}
    for name, f in [(f_.__name__, f_) for _, f_ in SHOTS]:
        c = CUT[name]; d = TL['dur'][name]; park(); _box.clear(); f(c + d * .5, d * .5, d); evs = sorted(set((round(float(e[0]), 3), round(float(e[1]), 2), round(float(e[2]), 2), round(float(e[3]), 2)) for e in _box if c - .06 <= e[0] < c + d - .02)); rows = []
        for t, x, y, sz in evs:
            park(); T = min(max(t, c + .001), c + d - .01); f(T, T - c, d); bpy.context.view_layer.update(); M_ = cam.matrix_world; q = M_.inverted() @ Vector((x, y, .5)); D_ = q.length; rows.append(dict(t=round(max(t, c), 3), dist=round(D_, 1), pan=round(max(-1, min(1, q.x / max(6.0, abs(q.z) * .8 + 4))), 2), front=bool(q.z < 0), size=sz))
        kk = []
        for nm, (t, hx, hy) in KICK.get(name, {}).items():
            if t <= c + .05 or (nm.startswith('car') and int(nm[3:]) in NOC): continue
            park(); f(t, t - c, d); bpy.context.view_layer.update(); q = cam.matrix_world.inverted() @ (KOBJ[nm][1].translation + Vector((0, 0, 1.5))); kk.append(dict(t=round(t + .04, 3), what=nm, dist=round(q.length, 1), pan=round(max(-1, min(1, q.x / max(6.0, abs(q.z) * .8 + 4))), 2), front=bool(q.z < 0)))
        OUT_['kick_' + name] = kk
        OUT_[name] = rows; print(name, len(rows), [(r['t'], r['dist'], r['pan'], r['size']) for r in rows][:12])
    json.dump(OUT_, open(P + '/build/steps.json', 'w'), indent=0)
