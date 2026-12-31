# ---- puppets, light, small helpers
import machine as MC
TC = MC.Torch(spot=True); PARK.append(lambda: ([q.show(False) for q in (GPA, GPB, GWA, GWB)], TC.park()))
SMILE = dict(mc=1.0, w=1.0, es=1.30, pu=.36, by=.75, bt=.0, bc=0, o=.26, mw=1.50, te=1.0); DOORP, WINP = (-8.55, -2.55, .42), (10.05, 2.5, 1.02); CL_ = Vector((0, 0, 0)); PATHD = [(-11.2, 26, 1.3), (-11.2, 15, 1.25), (-11.2, 7, 1.15), (-11.2, 2.0, 1.05), (-11.1, -.9, 1.1)]; PATHW = [(34, 30, -5.0), (26, 21, -5.2), (18.5, 13, -5.0), (14.6, 7.4, -3.6), (13.2, 4.6, -.6)]
A3 = lambda *q: np.array(q, float); B2 = lambda t, a, w: math.exp(-((t - a) / w) ** 2); tk = lambda k, T, mx=.8, mw=1.0: talk(k, T, mx, mw)
def W0_(k, i): w = VL.get(k, {}).get('words'); return LN[k] + (w[min(i, len(w) - 1)]['start'] if w else .3 * i)
def le_(k): return LN[k] + (VL[k]['len'] if k in VL else 1.4)
def pmouth(k, T, base=None):
    """the puppet speaks and never stops smiling"""
    a = say(k, T) if k else 0.0; return dict(o=.26 + .70 * a, mw=1.50 - .25 * a)
def pup(T, at=DOORP, ry=None, v=None, legs=False, skirt=True):
    """a Mom that is only a glove"""
    x, y, z = at; q = kid_pose(MO, T, {**dict(x=x, y=y, z=z + .03 * math.sin(T * 1.7), ry=yaw_to(1, .42) if ry is None else ry, aL=.16, aR=.16, eL=.35, eR=.35, sL=.12, sR=.12), **SMILE, **(v or {})}); mom_parts(skirt, legs); return q
def grip(pair, way, at=None, ry=None, h=1.30, T=0.0, wig=.02, half=1.60, gap=.74, back=0.0, tw=1.15, front=.30):
    """two giant fingertips hold the robe from behind, like a doll; at, ry = where the Mom stands"""
    at = DOORP if at is None else at; ry = yaw_to(1, .42) if ry is None else ry; f = np.array((math.sin(ry), -math.cos(ry), 0.0)); s_ = np.array((-f[1], f[0], 0.0)); p = np.array(at, float) + np.array((0, 0, h)); way = [np.array(q, float) for q in way]; n = len(way)
    d = np.gradient(np.array(way), axis=0); lat = np.stack([-d[:, 1], d[:, 0], 0 * d[:, 0]], 1); lat /= np.linalg.norm(lat, axis=1)[:, None] + 1e-9
    if lat[-1] @ s_ < 0: lat = -lat
    for F, sg in zip(pair, (-1, 1)): P = [way[i] + sg * gap * lerp(1.45, 1.0, i / max(1, n - 1)) * lat[i] + wig * np.array((math.sin(i * 1.9 + T * 3.1 + sg), 0, abs(math.sin(i * 1.3 + T * 2.3 + sg)))) for i in range(n)] + [p - f * (2.35 + back) + s_ * sg * 1.45 + np.array((0, 0, .35)), p - f * (.95 + back) + s_ * sg * (half + .16) + np.array((0, 0, .14 + .03 * math.sin(T * 5 + sg))), p + f * (front - back) + s_ * sg * half]; F.show(True); F.pose(P, twist=-sg * tw, swell=[((T * .35 + .4 * sg) % 1.3 - .1, .05, .10)])
def hall_on(k=1.0): door(105); H['hall'].data.energy = HALL_E * k
def warmdoor(k=1.0): lamp_to(WARM, (-11.6, -3.4, 7.4), (-6, -1.5, 2), 900 * k, 1.4)
def closet(l=0, r=0): H['closetL'].rotation_euler = (0, 0, math.radians(l)); H['closetR'].rotation_euler = (0, 0, math.radians(r))
PARK.append(lambda: closet(-6, 6)); CLO = [o for o in ROOM0 if o.name.startswith('bd_closet_clothes')]; BACK = [o for o in ROOM0 if o.name.startswith('bd_closet') and o not in CLO and not any(o.name.startswith(q) for q in ('bd_closetL', 'bd_closetR'))]
import inspect as _in; _cg = make_mom.__globals__; exec(compile(_in.getsource(make_mom).replace("Kid('mom',", "Kid('mom2',").replace('def make_mom(', 'def make_mom2('), 'mom2', 'exec'), _cg); MO2 = _cg['make_mom2'](); F3.upgrade(MO2); _k2 = list(MO2.root.children_recursive); MOLEG2 = [o for o in _k2 if o.name.startswith(('mom_sl', 'mom_pom'))] + [o for sd in 'LR' for o in _kids(MO2.shoe[sd]) if o.type == 'MESH'] + [MO2.leg[sd].o for sd in 'LR'] + [MO2.slv[sd].o for sd in 'LR']; [setattr(o, 'hide_render', True) for o in MOLEG2]          # the false ones have no sleeves and no feet
def _park2(): MO2.root.matrix_parent_inverse = Matrix(); MO2.root.location = (0, -900, 0); MO2.root.rotation_euler = (0, 0, 0); MO.root.rotation_euler = (0, 0, 0); MO2.root.scale = MO.root.scale = (1, 1, 1); MO2.free()
PARK.append(_park2); RS0 = tuple(MO.root.scale)
def doll(who, T, loc, rot=(0, 0, 0), v=None, k=1.0):
    """a Mom without legs anywhere in space"""
    q = kid_pose(who, T, {**dict(x=0, y=0, z=0, ry=0, aL=.10, aR=.10, eL=.25, eR=.25, sL=.25, sR=.25), **SMILE, **(v or {})}); r = who.root; r.location = loc; r.rotation_mode = 'XYZ'; r.rotation_euler = rot; r.scale = (r.scale[0] * k,) * 3 if k != 1.0 else r.scale
    if who is MO: mom_parts(True, False)
    return q
FEAR = dict(w=1.0, es=1.28, pu=.55, by=1.0, bt=.75, mc=-.45, o=.10, mw=.8, wv=.55, tr=.30)
def sit(T, v=None, tor=True, yaw=0.0):
    """he sits in bed, the torch in his hands, light from below"""
    q = nsit(T, {**dict(y=3.3, z=1.50, up=.03, aL=.6, aR=.6, eL=2.0, eR=2.0, yaw=yaw), **FEAR, **(v or {})}); BL.set([(2.0, 1.75, 1.5)], edge=2.75, T=T); bpy.context.view_layer.update()
    [N.reach(s_, (2.0 + sx * .26, 2.18, 3.72 + .015 * math.sin(T * 29 + sx)), None, pole=(sx, .3, -.5)) for s_, sx in (('L', -1), ('R', 1))]
    if tor: TC.aim((2.0, 2.08, 3.62), (2.0 + 1.2 * math.sin(yaw), 2.35, 5.6), 0.0, 0, 1.0); TC.le.inputs['Emission Strength'].default_value = 9; lamp_to(EYE, (2.0, 1.55, 3.55), (2.0, 2.6, 5.25), 230)
    return q
def nightroom(k=.16, moon=1.1, hall=1.0): k *= .5; mood(k, lamp=0, moon=moon * .8, fill=k * .8, glow=0); hall_on(hall)
MOONS = light('SPOT', (0, -900, 0), 0, (.55, .72, 1.0), .35, name='moon_spot'); MOONS.data.spot_size = math.radians(26); MOONS.data.spot_blend = .4; HALLS = light('SPOT', (0, -900, 0), 0, (1.0, .70, .38), .30, name='hall_spot'); HALLS.data.spot_size = math.radians(40); HALLS.data.spot_blend = .3; [setattr(o, 'visible_camera', False) for o in (MOONS, HALLS)]; PARK.append(lambda: [setattr(o.data, 'energy', 0) for o in (MOONS, HALLS)])
def spot(o, p, to, e): o.location = p; o.rotation_euler = (Vector(to) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); o.data.energy = e
def windowmom(T, v=None): return pup(T, WINP, yaw_to(-1, .10), {**dict(aL=1.25, aR=1.25, eL=.75, eR=.75, sL=.30, sR=.30), **(v or {})})
def panlight(which):
    if which == 'L': nightroom(.10, .3, .5); warmdoor(.5); lamp_to(FACEL, (-4.6, -1.3, 2.6), (-8.4, -2.5, 5.1), 95, .8); FACEL.data.color = (1.0, .90, .74); lamp_to(KL, (-11.6, -.8, 8.2), (-8.6, -2.6, 5), 260, 1.0); KL.data.color = (1.0, .72, .42)
    else: nightroom(.10, .4, .0); door(0); lamp_to(FACEL, (6.2, 1.3, 3.9), (10, 2.5, 6.0), 100, .8); FACEL.data.color = (.80, .88, 1.0); lamp_to(KL, (15.0, 6.0, 11.0), (10, 2.5, 5.9), 900, 1.6); KL.data.color = (.55, .72, 1.0); town(True); BT.mood(TWN, 'dread')
PAN = {'s0': (('L', 360, 790), ('R', 360, 790), ('B', 720, 490)), 's3': (('L', 720, 640), ('R', 720, 640))}; PN = [None]
def _silh():
    """Mom's outline as a thin card: only its shadow is seen"""
    b = [[(-1.15, 1.2), (1.15, 1.2), (1.02, 3.4), (-1.02, 3.4)], [(-1.45, 2.6), (1.45, 2.6), (1.35, 4.32), (-1.35, 4.32)], [(-1.08, 4.3), (1.08, 4.3), (1.12, 6.1), (-1.12, 6.1)], [(-.55, 6.0), (.55, 6.0), (.55, 6.62), (-.55, 6.62)]] + [[(sx * 1.22 + .30 * math.cos(a * PI / 8), 5.72 + .30 * math.sin(a * PI / 8)) for a in range(16)] for sx in (-1, 1)]; O = []
    for k in range(2):
        d = D.meshes.new('silh'); V = [(0, x, z) for p in b for x, z in p]; F = []; n = 0
        for p in b: F.append(tuple(range(n, n + len(p)))); n += len(p)
        d.from_pydata(V, [], F); o = D.objects.new('silh', d); bpy.context.scene.collection.objects.link(o); o.visible_camera = False; o.visible_diffuse = False; o.visible_glossy = False; o.location = (0, -900, 0); O.append(o)
    c = D.collections.new('blockers'); [c.objects.link(o) for o in O]
    for l in (HALLS, MOONS): l.light_linking.blocker_collection = c
    return O
SIL = _silh(); PARK.append(lambda: [setattr(o, 'location', (0, -900, 0)) for o in SIL])
# ---- the shots
def s0(T, t, d):
    """two Moms. Which one is yours?"""
    p = PN[0] or 'L'; sw = .035 * math.sin(T * 1.3)
    if p == 'L': panlight('L'); pup(T, DOORP, yaw_to(1, .42), {**dict(tilt=.08 + sw, up=-.02, yaw=.05, eR=1.9, aR=.9, sR=.5), **pmouth('01', T)}); shoot(V3((-1.4, .65, 5.2), (-2.1, .32, 5.25), t / d), (-8.5, -2.50, 4.72), 40, sh=.0015, T=T, ap=5, on=(-8.0, -2.4, 5.2))
    elif p == 'R': panlight('R'); windowmom(T, {**dict(tilt=.08 + sw, up=-.02, yaw=-.05), **pmouth('02', T)}); shoot(V3((3.2, 1.85, 5.75), (3.9, 1.95, 5.78), t / d), (10.0, 2.5, 5.42), 40, sh=.0015, T=T, ap=5, on=(9.4, 2.5, 5.9))
    else: nightroom(.10, .9, .55); gx = -.95 if T < LN.get('02', 9) - .02 else .95; k = eio(seg(t, .0, .2)); sit(T, dict(gx=gx, yaw=.22 * gx * -1 * -1, mc=-.5), yaw=.18 * gx); RG.set((2, 2.6, 5.2), (2, -4, 5), 8, 190, 3, side=1, kc=(.66, .80, 1.0), rc=(1.0, .70, .40)); shoot((2.0, -2.1, 4.95), (2.0, 3.0, 4.95), 62, sh=.002, T=T, ap=5, on=(2, 2.5, 5))
def s1(T, t, d):
    """he sits between two shadows"""
    nightroom(.10, .05, .10); k = t / d; q = eio(seg(t, .10, .32)); r = eio(seg(t, d * .52, d * .52 + .25)); y = .75 * q - 1.55 * r; sit(T, {**dict(up=-.02), **tk('03', T, .35, .7), 'yaw': y, 'gx': .7 * (q - 2 * r)}, yaw=y); g = eio(seg(t, 0, d)); ti = .10 * math.sin(T * 1.3)
    SIL[0].location = (4.55 - .30 * g, 1.0, 1.7 + .4 * g); SIL[1].location = (-.55 + .30 * g, 1.0, 1.7 + .4 * g); [setattr(o, 'rotation_euler', (0, ti + .16 * r, PI / 2)) for o in SIL]; spot(HALLS, (2.0, -40, 3.4), (2.0, 7, 6.2), 34000); HALLS.data.color = (.80, .88, 1.0); HALLS.data.shadow_soft_size = .8; HALLS.data.spot_size = math.radians(17); shoot(V3((2.0, -5.0, 4.9), (2.0, -4.1, 5.0), k), (2.0, 5.0, 5.45), 28, sh=.002, T=T, ap=4, on=(2, 2.6, 5))
def _face(T, v, yaw=0.0, cam0=((2.35, -.95, 4.95), (2.2, -.55, 5.0)), k=0.0, lens=52, warm=1.0): nightroom(.10, .9, .55); sit(T, v, yaw=yaw); RG.set((2, 2.6, 5.2), (2, -4, 5), 6, 210, 3, side=1, kc=(.66, .80, 1.0), rc=(1.0, .68, .36)); shoot(V3(cam0[0], cam0[1], k), (2.0, 2.6, 5.12), lens, sh=.0025, T=T, ap=8, on=(2, 2.35, 5.2))
def s2(T, t, d):
    """a question only Mom can answer"""
    e = seg(t, 0, .3); _face(T, {**dict(gx=-.7 + 1.4 * eio(seg(t, d * .45, d * .45 + .2)), gy=.05, up=-.02), **tk('04', T, .55, .8)}, yaw=-.16 + .32 * eio(seg(t, d * .42, d * .42 + .3)), k=t / d)
def s3(T, t, d):
    """my little potato: the same second, the same voice, the same movement"""
    p = PN[0] or 'L'; a = eio(seg(t, .10, .50)); ti = .10 + .34 * eio(seg(t, d * .52, d * .52 + .42)); v = {**dict(tilt=ti, up=-.02 + .04 * a, yaw=0.0), **pmouth('05', T)}; panlight(p); k = t / d
    if p == 'L': pup(T, DOORP, yaw_to(1, .42), v); shoot(V3((-3.6, -.40, 5.25), (-4.1, -.62, 5.26), k), (-8.5, -2.50, 5.20), 38, sh=.001, T=T, ap=6, on=(-8.0, -2.3, 5.2))
    else: windowmom(T, v); shoot(V3((5.0, 2.0, 5.85), (5.5, 2.05, 5.86), k), (10.0, 2.5, 5.85), 38, sh=.001, T=T, ap=6, on=(9.3, 2.5, 5.9))
def s4(T, t, d):
    """wait. my room is on the second floor"""
    q = eio(seg(t, W0_('06', 5) - LN['06'] + .0, W0_('06', 5) - LN['06'] + .35)) if '06' in VL else eio(seg(t, 1.2, 1.5)); _face(T, {**dict(gx=.15 + .8 * q, gy=0, up=0, es=1.2 + .15 * q, pu=.6 - .2 * q), **tk('06', T, .4, .7)}, yaw=.30 * q, cam0=((1.75, -.35, 5.0), (1.55, .15, 5.05)), k=t / d, lens=56)
def outwall():
    outside(); room(True); mood(.10, lamp=.12, moon=0, fill=.05, glow=0); BT.lamps(TWN, .10); BT.windows(TWN, .10); lamp_to(KL, (24, 14, 20), (10, 2.5, 5), 2600, 1.6); KL.data.color = (.50, .68, 1.0); lamp_to(BL_, (9.2, 1.2, 4.6), (10.4, 2.6, 5.6), 40, .8); BL_.data.color = (1.0, .75, .45); lamp_to(RL, (16.5, -6.5, -4.0), (10.6, 2.6, 3.0), 260, 1.2); RL.data.color = (.62, .74, 1.0)
def windowhand(T, u=0.0, hold=(10.90, 2.70, 7.52)):
    """a giant human hand comes out of the night sky and holds her by the hair, with two fingertips, like a doll; u = the fingers turn her head"""
    d = np.array((-.35, 0, -.94)); d /= np.linalg.norm(d); up_ = (.94, .05 * math.sin(T * 1.6), -.35); cu, th = [(40 - 5 * u, 30, 30 + 4 * u), (34, 40, 30), (30, 38, 30), (26, 34, 28)], (-20 + 7 * u, 5, 0); cu = [(a + 1.5 * math.sin(T * 2.7 + i), b, c + 2.0 * math.sin(T * 3.3 + 1.7 * i)) for i, (a, b, c) in enumerate(cu)]
    tp = GHL.pose(hmat(np.zeros(3), d, up_, 1.0), curl=cu, thumb=th); w = np.array(hold) - .5 * (np.array(tp[0][1]) + np.array(tp[1][1])); GHL.pose(hmat(w, d, up_, 1.0), curl=cu, thumb=th)
    GAR.pose([w - d * 60 + np.array((8, 6, 14)), w - d * 40 + np.array((3, 3, 5)), w - d * 24 + np.array((0, 1, 1)), w - d * 11, w - d * 3.6], swell=[(.5, 9.0, -.27)]); [setattr(o, 'hide_render', False) for o in GHL.all + GAR.all]
def s5(T, t, d):
    """nobody can stand there"""
    outwall(); u = eio(seg(t, d - .85, d - .28)); windowmom(T, dict(yaw=2.95 * u, tilt=.10 + .25 * u, up=.10 * u)); windowhand(T, u, (10.66, 2.66, 7.12 + .04 * math.sin(T * 1.9)))
    lamp_to(GMOON, (34, -22, 30), (15, 3, 9), 11000); lamp_to(GRIM, (20, 24, 26), (16, 3, 10), 7000); lamp_to(GT, (17, -16, -4), (13, 2.6, 7), 4800)
    k = eio(seg(t, .20, .92)); q = ein(seg(t, 1.05, d + .10)); p_, l_ = V3((13.3, -2.6, .6), (17.4, -9.5, -1.6), k), V3((9.95, 2.4, 1.35), (12.6, 2.4, 6.4), k); p_, l_ = V3(p_, (14.6, -4.9, 2.2), q), V3(l_, (11.6, 2.6, 6.55), q); shoot(p_, l_, lerp(33, 27, k), sh=.003, T=T, ap=2, on=(10, 2.4, 5))
def runner(T, x, y, ry, ph, v=None, amp=1.0, z=0.0):
    s_, c_ = math.sin(ph), math.cos(ph); return kid_pose(N, T, {**dict(x=x, y=y, z=z + .10 * abs(c_) * amp, ry=ry, lean=.20 * amp, lL=.95 * s_ * amp, lR=-.95 * s_ * amp, kL=max(0, -c_) * 1.25 * amp + .15, kR=max(0, c_) * 1.25 * amp + .15, aL=-.95 * s_ * amp + .1, aR=.95 * s_ * amp + .1, eL=1.35, eR=1.35, bob=.04 * abs(c_)), **FEAR, **(v or {})})
def s6(T, t, d):
    """MOM!"""
    nightroom(.14, .6, .5); BL.set([(3.2, .9, 1.2)], edge=2.2, T=T); k = t / d; x, y = lerp(-.6, -5.4, k), lerp(-1.4, -2.1, k); runner(T, x, y, yaw_to(-1, -.15), T * 15.0, {**dict(up=-.05, es=1.25, o=.55, mw=1.0), **tk('07', T, 1.0, 1.0)}); warmdoor(.35); lamp_to(FACEL, (-8.6, -2.4, 6.4), (x, y, 3.5), 100, 1.6); FACEL.data.color = (1.0, .74, .46); bpy.context.view_layer.update(); h = N.body.matrix_world @ Vector((.9, -.9, 1.1)); TC.aim(h, h + Vector((-4, -.3 + .8 * math.sin(T * 15), -.6 + .5 * math.sin(T * 11))), .8, 2600, 1.0); shoot((lerp(-5.0, -8.2, k), lerp(-1.75, -2.35, k), 2.5), (x, y, 3.35), 30, sh=.010, T=T, ap=5, on=(x, y, 3.6))
def s7(T, t, d):
    """come here, my little potato"""
    nightroom(.16, .5, .6); warmdoor(.55); op = eio(seg(t, .05, .55)); pup(T, DOORP, yaw_to(1, .10), {**dict(aL=.35 + .95 * op, aR=.35 + .95 * op, sL=.2 + .55 * op, sR=.2 + .55 * op, eL=.5 - .15 * op, eR=.5 - .15 * op, lean=.10 * op, tilt=.10 + .06 * math.sin(T * 1.5), up=.10), **pmouth('08', T)}); runner(T, -4.7 - .35 * eout(t / .3), -3.75, yaw_to(-1, .28), 0.4, dict(up=.22), amp=.12); lamp_to(FACEL, (-4.6, .4, 5.6), (-8.4, -2.5, 5.0), 130, 1.4); FACEL.data.color = (1.0, .80, .56); shoot(V3((-1.9, -1.65, 5.35), (-2.5, -1.75, 5.3), t / d), (-8.3, -2.75, 4.75), 42, sh=.002, T=T, ap=6, on=(-8.1, -2.5, 5))
def s8(T, t, d):
    """his torch falls. Light on the floor. No feet"""
    nightroom(.12, .35, .45); pup(T, DOORP, yaw_to(1, .10), dict(aL=1.3, aR=1.3, sL=.7, sR=.7)); grip(PAIRS[0], PATHD, DOORP, yaw_to(1, .10), h=1.02, T=T, wig=.05, front=.62, half=1.66); runner(T, -4.6, -4.35, yaw_to(-1, .30), 0.4, dict(up=.2), amp=.05); lamp_to(KL, (-6.0, -4.6, 2.6), (-8.8, -2.5, .8), 60, .8); KL.data.color = (1.0, .90, .74); f = seg(t, 0, .24); b = .55 * abs(math.sin(PI * seg(t, .24, .46))) * (1 - f if f < 1 else 1); r = eout(seg(t, .24, 1.15)); z = lerp(3.2, .20, ein(f)) + .55 * math.sin(PI * seg(t, .24, .44)); p = Vector((lerp(-5.1, -5.75, r), lerp(-2.9, -2.35, r), z)); a = lerp(2.2, 0.0, r) + 1.6 * (1 - f); to = p + Vector((-math.cos(a), -math.sin(a) * .9, .055 + .4 * (1 - f))) * 5; TC.aim(p, to, 1.0, 2300, 1.0); lamp_to(RL, (-11.6, -.6, 4.2), (-9, -2.4, .6), 420, 1.0); shoot(V3((-3.55, -1.35, .95), (-4.35, -1.55, .72), eio(t / d)), V3((-6.6, -2.7, 1.1), (-8.6, -2.5, .95), eio(seg(t, .3, 1.0))), 27, sh=.003, T=T, ap=3, on=(-8.5, -2.5, 1))
def s9(T, t, d):
    """Mom... where are your feet?"""
    nightroom(.10, .7, .25); warmdoor(.10); u = eio(seg(t, .15, .85)); kid_pose(N, T, {**dict(x=-5.3, y=-2.1, z=0, ry=yaw_to(-1, -.16), up=-.34 + .62 * u, gy=.45 - .65 * u, aL=.5, aR=.5, eL=1.9, eR=1.9), **FEAR, **tk('09', T, .4, .7)}); lamp_to(FACEL, (-7.4, -1.2, .5), (-5.4, -2.1, 3.9), 60, 1.2); FACEL.data.color = (1.0, .92, .78); RG.set((-5.3, -2.1, 3.9), (-8.2, -2.5, 5), 40, 240, 12, side=-1, kc=(1.0, .72, .42)); shoot(V3((-7.75, -2.55, 5.5), (-7.35, -2.45, 5.2), t / d), (-5.35, -2.12, 3.75), 44, sh=.002, T=T, ap=7, on=(-5.6, -2.1, 3.9))
def s10(T, t, d):
    """she only smiles"""
    nightroom(.07, .5, .10 + .08 * (math.sin(T * 41) > .2)); u = eio(seg(t, .10, d - .1)); st = math.floor(u * 5) / 5 + eio((u * 5) % 1) / 5; pup(T, DOORP, yaw_to(1, .10), dict(tilt=.10 + 1.05 * st, up=.12, o=.34, pu=.30)); lamp_to(FACEL, (-5.9, -2.6, .7), (-8.3, -2.5, 5.0), 150, .8); FACEL.data.color = (1.0, .93, .80); RG.set((-8.4, -2.5, 5), (-5.5, -2.1, 4), 0, 260, 0, side=1, rc=(1.0, .60, .30)); bpy.context.view_layer.update(); h = headp(MO); shoot(V3((-5.0, -2.1, 3.95), (-5.7, -2.2, 4.15), t / d), h + Vector((0, 0, -.1)), 46, sh=.002, T=T, ap=7, on=(-8.0, -2.5, 5.1))
def s11(T, t, d):
    """it pulls her down the stairs, past the one who sleeps, and she smiles at us all the way"""
    room(False); mood(0.0); H['hall'].data.energy = 0; BT.mood(TWN, 'dread'); down(T, tv=.70, moon=.16, top=1.0); k = t * 3.95 / d
    lamp_to(FACEL, DV(8.2, -1.4, 3.6), DV(11.4, 2.5, 3.2), 130 * tvf(T), 1.0); FACEL.data.color = (.62, .80, 1.0); see = 1.42 < k < 2.42
    yf = float(np.interp(k, (0, .55, 1.0, 1.40, 1.62, 1.75, 2.45, 2.60, 2.70, 2.86, 2.96, 3.10, 3.20, 3.80), (8.8, 5.2, .8, -2.6, -3.35, -3.3, -3.3, -3.75, -3.35, -3.85, -3.4, -4.0, -5.0, -34))); sl = 1.0 if 4 < yf < 12 else 0.0; sl = eio(clamp((yf - 1.0) / 3.5)) * (1 - eio(clamp((yf - 12) / 2))); th = -math.radians(90 - 39.5 * sl); jer = math.sin(k * 40) * (1.7 < k < 3.1) * .02
    if see: mom_sleeps(T); doll(MO2, T, tuple(DV(.30, yf, step_z(yf) + 1.05)), (th, 0, 0), dict(up=.85, aL=2.6, aR=2.6, sL=1.0, sR=1.0, eL=.1, eR=.1))
    else:
        MO2.root.location = (0, -900, 0); arm = eio(clamp((k - 1.3) / .3)); bump_ = .22 * abs(math.sin(PI * yf / RUN)) * (sl > .3); doll(MO, T, tuple(DV(.30 + .12 * math.sin(k * 9) * (yf > 0), yf, step_z(yf) + 1.05 + .85 * sl + bump_)), (th + .10 * math.sin(k * 17) * sl, .10 * math.sin(k * 11) * sl, .06 * math.sin(k * 8)), dict(up=.80 - .30 * sl + .10 * math.sin(k * 26) * sl, tilt=.20 * math.sin(k * 13) * (1 - .6 * arm), yaw=.15 * math.sin(k * 10), aL=2.5 + .4 * math.sin(k * 15) * sl, aR=2.6 - .4 * math.sin(k * 14) * sl, sL=.5 + .75 * arm, sR=.5 + .75 * arm, eL=.15, eR=.15, o=.34))
    if k > 3.2: up__ = .55 * max(0, -6 - yf); MO.root.location = DV(.30, yf, 1.05 + up__); MO.root.rotation_euler = (-PI / 2 + min(1.2, .05 * up__), 0, .3 * math.sin(k * 9)); lamp_to(DLG, DV(6, -4, 9), DV(.3, -16, 4), 30000)
    drag(T, yf + .9, hand=False); e3 = _sy(1, min(16.0, yf + 5.5)); P3 = [dway(1, max(0, e3 - 30 + 30 * q)) + np.array(DO) + .05 * np.array((0, math.sin(q * 9 - T * 8), abs(math.sin(q * 10 - T * 9)))) for q in np.linspace(0, 1, 15)]; GWA.show(True); GWA.pose(P3, up=(.75, 0, .66))
    K = [(0, (.55, 17.3, 10.9)), (.45, (.70, 14.4, 9.9)), (.95, (.85, 9.4, 7.2)), (1.45, (.95, 4.6, 4.1)), (1.95, (.90, 2.8, 3.2)), (2.45, (.55, 4.0, 3.5)), (3.10, (.45, 3.4, 3.3)), (3.50, (.30, -2.0, 3.0)), (3.95, (.10, -6.2, 3.2))]; h = 5.6; yh = yf + h * math.cos(math.radians(39.5 * sl)); hd = Vector((.30, yh, step_z(yf) + .9 + h * math.sin(math.radians(39.5 * sl)))); hd = hd if k < 3.12 else Vector((.3, max(-16, yh), 1.6 + .55 * max(0, -6 - yh)))
    pn = eio(seg(k, 1.36, 1.68)) * (1 - eio(seg(k, 2.06, 2.40))); p = path(k, K); lk = hd.lerp(Vector((10.6, 1.4, 2.5)), pn); lamp_to(EYE, p + DO + Vector((-.6, .8, .9)), lk + DO + Vector((0, -1.0, -.8)), 520 * (1 - pn)); shoot(p + DO, lk + DO, lerp(22, 27, pn), sh=.004, roll=.10 * math.sin(k * 2.2), T=T, ap=2, on=lk + DO)
FACE_Q = dict(smile=.45, joker=1.0, open=.42, grin=.7, wide=1.5); FACE_C = dict(smile=.10, joker=.15, open=0, grin=0, wide=.7)
def gface(a, b, k, **o): return {**{q: lerp(a.get(q, 0), b.get(q, 0), k) for q in {*a, *b}}, **o}
HT1, HD1, HT2, HD2 = np.array((-9.7, -21.5, 9.8)), np.array((20, -4.0, -9.0)), np.array((9.0, -21.5, 9.8)), np.array((-20, -4.0, -9.0)); _off = {}
DLG = light('SPOT', (0, -900, 0), 0, (1.0, .94, .84), .6, name='doll_l'); DLG.data.spot_size = math.radians(60); DLG.data.spot_blend = .8; DLG.visible_camera = False; _dc2 = D.collections.new('lit_dolls'); [_dc2.objects.link(o) for o in list(MO.root.children_recursive) + list(MO2.root.children_recursive) if o.name not in _dc2.objects]; DLG.light_linking.receiver_collection = _dc2; PARK.append(lambda: setattr(DLG.data, 'energy', 0))
def dolls(T, u1=1.0, u2=1.0, s1=0.0, s2=0.0, n1=0.0, n2=0.0, k=1.35):
    """both hands come from the sides, a Mom hangs from the fingertips of each: u = how far the hand has come up, s = shake, n = nod"""
    W_ = []
    for h_, T0, D0, u, sh_, nd, who, sg, ph in ((GHL, HT1, HD1, u1, s1, n1, MO, -1, 0.0), (GHR, HT2, HD2, u2, s2, n2, MO2, 1, 1.3)):
        cu, th = [(22, 40, 26), (30, 46, 32), (36, 50, 38), (42, 54, 42)], (36, 26, 18); up_ = (sg * .15, -.45, .88)
        if sg not in _off: tp = h_.pose(hmat(np.zeros(3), D0, up_, 1.42), curl=cu, thumb=th); _off[sg] = .5 * (np.array(tp[0][1]) + np.array(tp[1][1]))
        q = T0 + np.array((sg * 16.0, -4, -30.0)) * (1 - eio(u)) + np.array((0, 0, 2.0 * sh_)) + .25 * np.array((math.sin(T * 1.9 + ph), 0, math.sin(T * 2.3 + ph))); w = q - _off[sg]; h_.pose(hmat(w, D0, up_, 1.42), curl=cu, thumb=th); W_.append((w, D0 / np.linalg.norm(D0))); sw = .09 * math.sin(T * 2.6 + ph) + .20 * math.sin(T * 7.5 + ph) * abs(sh_) + .25 * sg * (1 - eio(u)); z = 6.55 * k
        doll(who, T, (q[0] + math.sin(sw) * z, q[1] - .3, q[2] - math.cos(sw) * z + .55), (0, sw, -sg * .22), dict(tilt=-sw * .8 + .30 * nd * sg, up=-.06 - .22 * nd, aL=.12, aR=.12, sL=.30 + .3 * abs(sh_), sR=.30 + .3 * abs(sh_), o=.34), k)
    return W_
def s12(T, t, d):
    """which one do you like?"""
    outside(); a = say('10', T); L0 = LN['10'] - CUT['s12']; w1, w2, w3 = L0 + .0, L0 + 1.80, L0 + 2.44; wk = eio(seg(t, .72, 1.12)); s1 = math.sin(PI * seg(t, w1, w1 + .55)) + .7 * math.sin(PI * seg(t, w1 + .55, w1 + 1.0)); s2 = math.sin(PI * seg(t, w2, w2 + .50)) + .7 * math.sin(PI * seg(t, w2 + .50, w2 + .95)); f = gface(FACE_Q, FACE_Q, 0, open=.42 + .75 * a, shutL=0 if wk > .98 else 1 - wk, shutR=0 if wk > .98 else 1 - wk, wide=1.5 * wk)
    P_ = [(0, (-5.0, -30, -4.6)), (.45, (-2.0, -46, -4.4)), (1.0, (2.4, -60, -3.0)), (2.6, (2.0, -57, -3.0)), (5.0, (.4, -53.5, -2.8))]; Q_ = [(0, (-8.4, -10, -3.6)), (.30, (-9.5, -12, 4.0)), (.75, (-4.0, -4, 19.0)), (1.05, (-.6, 0, 22.5)), (2.6, (-.6, 0, 22.8)), (5.0, (-.6, 0, 24.5))]; p, lk = path(t, P_), path(t, Q_); ln = eio(seg(t, 1.6, d)); hug(T, loc=(-1.0 + .4 * ln, 12.5 - 2.5 * ln, 37.5 - .3 * ln), rx=.26 + .10 * ln, ry=.10 - .24 * eio(seg(t, w1 - .1, w1 + .4)) + .40 * eio(seg(t, w2 - .25, w2 + .3)) - .20 * eio(seg(t, w3, w3 + .5)), rz=.02, face=f, look=tuple(p), wig=0, torch=(-4, -74, -4.6), L=(1, 1, .8, 1.3, 1.15 * eio(seg(t, .30, .92)))); [F.show(False) for q in PAIRS for F in q]
    (w1_, d1_), (w2_, d2_) = dolls(T, seg(t, .02, .98), seg(t, .16, 1.10), s1, s2, B2(t, w3 + .35, .35), B2(t, w3 + .35, .35)); GAL.pose([(-62, 26, 8), (-62, 8, 16), (-54, -10, 24), tuple(w1_ - d1_ * 15 + np.array((0, 1.5, 3.0))), tuple(w1_ - d1_ * 5.5 + np.array((0, .4, .6)))]); GAR.pose([(62, 28, 8), (62, 8, 16), (54, -10, 24), tuple(w2_ - d2_ * 15 + np.array((0, 1.5, 3.0))), tuple(w2_ - d2_ * 5.5 + np.array((0, .4, .6)))])
    lk1 = Vector((-11, -22, 12)); lk2 = Vector((11, -22, 12)); e1 = eio(seg(t, w1 - .15, w1 + .1)) * (1 - eio(seg(t, w1 + 1.1, w1 + 1.3))); e2 = eio(seg(t, w2 - .2, w2)) * (1 - eio(seg(t, w3 + .05, w3 + .3))); G.look(tuple(Vector(p).lerp(lk1, .8 * e1).lerp(lk2, .8 * e2))); lamp_to(DLG, (12, -58, 2), (0, -21, 12), 60000 * eio(seg(t, .45, .95))); trk('head', G.o.matrix_world @ Vector((0, 0, 1))); shoot(p, lk, 24, sh=.003, roll=.05 * math.sin(t * 1.4), T=T, ap=2, on=(0, 0, 20))
def geye(T, look, wd=1.5, shut=0.0, sway=0.0):
    """its eye fills his window"""
    giant(False); [setattr(o, 'hide_render', o in (G.hair, G.spit)) for o in G.all]; G.set(T, wide=wd, shutL=shut, shutR=shut, smile=.45, joker=1.0, pup=.018 + .004 * math.sin(T * 3)); G.o.matrix_world = Matrix.Translation((28.2 + .25 * math.sin(T * 1.1), 10.9 + sway, 6.3 + .2 * math.sin(T * .8))) @ Matrix.Rotation(-PI / 2, 4, 'Z') @ Matrix.Rotation(-.04, 4, 'Y') @ Matrix.Diagonal((3.6, 3.6, 3.6, 1)); bpy.context.view_layer.update(); G.look(look)
def s13(T, t, d):
    """n... none of them?"""
    nightroom(.10, .0, .35); k = t / d; hs = LN['11'] - CUT['s13']; geye(T, (1.2, -1.0, 3.8), shut=B2(t, .22, .07) * 1.0, sway=1.2 * (1 - eio(seg(t, 0, .35)))); kid_pose(N, T, {**dict(x=1.1 - .25 * eio(seg(t, .2, .6)), y=-1.35, z=0, ry=yaw_to(1, .30), up=-.16, aL=.8, aR=.8, eL=1.9, eR=1.9, lean=-.05), **FEAR, **tk('11', T, .4, .7)}); lamp_to(FACEL, (6.6, .4, 6.0), (1.2, -1.6, 3.9), 150, 1.4); FACEL.data.color = (.70, .82, 1.0); lamp_to(GT, (4.6, -1.2, 4.6), (13.5, 5.2, 6.2), 21000); GT.data.spot_size = math.radians(48); TC.aim((2.1, -2.3, 2.9), (10, 2.5, 6.0), .9, 2600, 1.0); shoot(V3((-3.5, -6.5, 5.4), (-2.7, -5.8, 5.3), k), V3((6.2, 1.2, 5.0), (6.4, 1.3, 5.2), k), 32, sh=.002 + .006 * B2(t, .1, .15), T=T, ap=3, on=(1.4, -1.6, 4))
def s14(T, t, d):
    """I can do better"""
    outside(); L0 = LN['12'] - CUT['s14']; a = say('12', T); q = eio(seg(t, .05, .60)); r = eio(seg(t, le_('12') - CUT['s14'] - .05, le_('12') - CUT['s14'] + .35)); f = gface(FACE_Q, FACE_C, q * (1 - r)); f['open'] = f['open'] + .85 * a; f['wide'] = lerp(1.5, .35, q * (1 - r)) + .5 * r; hug(T, loc=(-1.0, 12.5, 37.5), rx=.26, ry=.24 - .30 * q * (1 - r) + .10 * r, face=f, look=(8, -40, 6), wig=0, torch=(26, -52, 4)); k = t / d; [F.show(False) for q in PAIRS for F in q]; [setattr(o, 'hide_render', True) for o in GHL.all + GHR.all + GAL.all + GAR.all]; fl = max(0.0, t - .22)
    lamp_to(DLG, (12, -58, 2), (0, -14, 14), 42000); [setattr(w_.root, 'location', (0, -900, 0)) for w_ in (MO, MO2)]
    if t < .95: [doll(w_, T, (x_, -13, 13.5 - 34 * fl ** 2), (.9 * fl, 0, sg_ * 1.8 * fl), dict(aL=.2 + 2.4 * min(1, fl * 3), aR=.2 + 2.4 * min(1, fl * 3), sL=.8, sR=.8, up=-.2), 1.35) for w_, x_, sg_ in ((MO, -9.8, 1), (MO2, 10.6, -1))]
    shoot(V3((9, -40, 9), (7, -33, 14), k), V3((-1.6, 4, 33.5), (-1.6, 4, 34.5), k), lerp(28, 31, k), sh=.002, roll=-.04, T=T, ap=3, on=(-1, 0, 34))
ROL = D.objects.new('lost_roller', D.meshes.new('lost_roller')); _c = cyl_mesh(.165, .56, 28, .03); ROL.data = _c.copy(); bpy.context.scene.collection.objects.link(ROL); ROL.data.materials.clear(); ROL.data.materials.append(mat('#ff5fa2', .35)); ROL.location = (0, -900, 0); PARK.append(lambda: setattr(ROL, 'location', (0, -900, 0)))
def s15(T, t, d):
    """the glove goes back"""
    nightroom(.10, .7, .22); warmdoor(.10); li = eio(seg(t, .0, .30)); g = ein(seg(t, .55, .92)); x = DOORP[0] - 7.5 * g; pup(T, (x, DOORP[1] + 1.5 * g, DOORP[2] - .35 * g), yaw_to(1, .10), dict(up=.12 * (1 - li) - .85 * li + 1.2 * min(1, g * 4), tilt=1.15 * (1 - li) + .25 * li, aL=.02 + 1.7 * min(1, g * 3), aR=.02 + 1.7 * min(1, g * 3), eL=.05, eR=.05, lean=.25 * li - .5 * min(1, g * 3)))
    g2 = ein(seg(t, .90, 1.30)); grip(PAIRS[0], [tuple(Vector(q) + Vector((0, 6.0 * g + 14 * g2, 0)) * min(1, i / 3)) for i, q in enumerate(PATHD)], (max(x, -11.4), DOORP[1] + 1.5 * g + 15 * g2, DOORP[2] - .35 * g), yaw_to(1, .10) - 1.35 * g, T=T); g2 > .98 and [F.show(False) for F in PAIRS[0]]
    r = seg(t, .66, d); ROL.location = (lerp(-8.4, -6.5, eout(r)), -2.6 + .25 * r, .19 + .35 * abs(math.sin(PI * 2 * min(1, r * 2.2))) * (1 - min(1, r * 2.2))); ROL.rotation_euler = (PI / 2, 0, -14 * eout(r)) if False else (PI / 2, 14 * eout(r), .15); lamp_to(FACEL, (-5.0, -.6, 4.6), (-8.4, -2.5, 3.6), 130, 1.4); FACEL.data.color = (.8, .88, 1.0); shoot(V3((-3.0, -1.1, 3.1), (-4.0, -1.7, 2.3), eio(seg(t, .7, d))), V3((-8.5, -2.55, 3.7), (-6.8, -2.45, .55), eio(seg(t, .75, d))), 31, sh=.002 + .010 * B2(t, .80, .10), T=T, ap=3, on=(-8, -2.5, 3))
CLM = (-5.0, 7.75, 0.0)
def s16(T, t, d):
    """psst!"""
    nightroom(.10, .8, .10); L0 = LN['13'] - CUT['s16']; op = eio(seg(t, L0 - .22, L0 + .20)); closet(-8, 8 + 78 * op); [setattr(o, 'hide_render', True) for o in CLO]; w = math.sin(T * 13); bl = B2(t, L0 + .55, .05) + B2(t, L0 + 1.35, .05); pup(T, (CLM[0] + .75, CLM[1] + .9 - .75 * op, .42), yaw_to(.10, -1), {**dict(mc=-.2, w=.9, es=1.15, pu=.8, by=.9, bt=.7, tilt=.06 * math.sin(T * 5), lu=min(1, bl), aR=1.35, eR=1.2 + .35 * w * op, sR=.15, aL=.6, eL=1.6), **tk('13', T, .7, .9)}, legs=False); u = seg(t, d - .55, d); runner(T, lerp(-2.0, -3.6, ein(u)), lerp(.6, 5.4, ein(u)), yaw_to(-.45, 1), T * 15 * (u > 0) + .4, dict(up=-.05), amp=max(.08, min(1, u * 3))); lamp_to(FACEL, (-3.6, 2.6, 5.6), (-4.3, 7.4, 4.9), 330, 1.2); FACEL.data.color = (.74, .85, 1.0); RG.set((.2, 1.4, 4), (1, -4, 4), 24, 160, 8, side=1, kc=(.66, .80, 1.0)); shoot(V3((-4.3, -4.0, 4.9), (-4.5, -3.0, 4.85), t / d), V3((-3.6, 6.2, 4.3), (-4.6, 7.2, 4.6), eio(seg(t, L0 - .3, L0 + .3))), 36, sh=.002, T=T, ap=3, on=(-4.4, 7, 4.8))
HOLE = D.objects.new('floor_hole', D.meshes.new('floor_hole'))
def _hole():
    r = np.random.default_rng(2); n = 40; a = np.linspace(0, 2 * PI, n, endpoint=False); R = 1.0 * (1 + .16 * r.normal(0, 1, n)); V = [(0, 0, 0)] + [(R[i] * math.cos(a[i]), R[i] * math.sin(a[i]), 0) for i in range(n)]; HOLE.data.from_pydata(V, [], [(0, i + 1, (i + 1) % n + 1) for i in range(n)]); m = mat('#050304', 1.0); HOLE.data.materials.append(m); bpy.context.scene.collection.objects.link(HOLE); K = BKit('hole_boards'); O_ = BTm(0, 0, 0)
    for i in range(13): q = 2 * PI * i / 13 + r.normal(0, .1); K.add(brb(.16 + .1 * r.random(), .75, .06, .015, 1), bmt('oak'), BTm(1.05 * math.cos(q), 1.05 * math.sin(q), .16, rz=q - PI / 2 + r.normal(0, .3)) @ BTm(rx=-.55 + r.normal(0, .15)))
    b0 = set(D.objects); K.make(); b = [o for o in D.objects if o not in b0][0]; b.parent = HOLE; return [HOLE, b]
HOLES = _hole(); [setattr(o, 'hide_render', True) for o in HOLES]; PARK.append(lambda: ([setattr(o, 'hide_render', True) for o in HOLES], [setattr(o, 'hide_render', False) for o in CLO + BACK]))
def inclose(T, sweep=None, stripes=1.0, back=True):
    """in the wardrobe: light comes through the slats"""
    mood(.02, lamp=0, moon=0, fill=.02, glow=0); BT.mood(TWN, 'dread'); [setattr(o, 'hide_render', False) for o in CLF]; door(0); H['hall'].data.energy = 0; closet(-3, 3); [setattr(o, 'hide_render', True) for o in CLO]; [setattr(o, 'hide_render', True) for o in BACK if back]; lamp_to(KL, (-5.6, -.4, 6.2) if sweep is None else sweep, (-5.1, 8.0, 3.4), 2600 * stripes, .35); KL.data.color = (.62, .78, 1.0)
_k = BKit('closet_floor'); _k.add(bcb(26, 14, .2), bmt('floor'), BTm(-5, 17.05, -.105)); _k.add(bcb(26, .3, 14), bmt('dark'), BTm(-5, 24, 6)); _b0 = set(D.objects); _k.make(); CLF = [o for o in D.objects if o not in _b0]; [setattr(o, 'hide_render', True) for o in CLF]; PARK.append(lambda: [setattr(o, 'hide_render', True) for o in CLF])
def hugs(T, v=None, m=None, near=0.0):
    """Mom on the right, he on the left, seen from the back of the wardrobe; the arms on our side stay low"""
    x, y = CLM[0], CLM[1] + .55; q = pup(T, (x - .62, y, .42), yaw_to(1, .10), {**dict(mc=.55, w=.4, es=1.0, pu=.9, by=.5, bt=.4, o=0, mw=1.0, tilt=.06, up=-.30, yaw=.18, lean=.06, aL=1.10, eL=1.0, sL=-.1, aR=.10 + near, eR=.25, sR=.05), **(m or {})}); kid_pose(N, T, {**dict(x=x + 1.02, y=y - .05, z=0, ry=yaw_to(-1, .30), up=.02, tilt=.10, aR=1.0, eR=.8, sR=-.1, aL=.10, eL=.3, sL=.05, w=.2, es=1.0, pu=1.0, by=.8, bt=.7, mc=.10, o=0), **(v or {})}); bpy.context.view_layer.update(); return q
def s17(T, t, d):
    """it's gone. You're so warm"""
    inclose(T); k = t / d; q = eio(seg(t, W0_('15', 0) - CUT['s17'] - .3, W0_('15', 0) - CUT['s17'] + .1)); br = math.sin(T * 5) * (1 - k); hugs(T, {**dict(w=.9 * (1 - q), es=1.2 - .2 * q, lu=.92 * q, mc=-.3 + .8 * q, yaw=-.45, sq=.01 * br), **tk('15', T, .5, .8)}, {**dict(lu=.30), **tk('14', T, .5, .8)}); lamp_to(FACEL, (-3.4, 12.6, 6.0), (-4.8, 8.0, 4.3), 130, 2.0); FACEL.data.color = (.66, .78, 1.0); shoot(V3((-3.7, 14.4, 5.0), (-3.95, 13.2, 4.85), k), (-4.85, 8.2, 4.45), 40, sh=.0015, T=T, ap=6, on=(-4.4, 8.2, 4.4))
SLIT = [obj('slit', me_, (0, -900, 0), (0, 0, 0), None, mat('#07060a', 1.0)) for me_ in (sphere_mesh(.01, 6),)] if False else []
def s18(T, t, d):
    """somebody looks for him. She has feet"""
    nightroom(.06, .5, 1.0); op = eio(seg(t, .0, .35)); door(168 * op); H['hall'].data.energy = HALL_E * op; closet(-10, 25); warmdoor(1.4 * op); a = tk('16', T, .7, 1.0); mom_parts(True, True); w = eio(seg(t, .15, .9)); kid_pose(MO, T, {**dict(x=lerp(-10.2, -8.1, w), y=-2.5, z=0, ry=yaw_to(1, .55), lL=.25 * math.sin(t * 9) * (1 - w), lR=-.25 * math.sin(t * 9) * (1 - w), aL=.10, aR=1.0, eR=1.8, yaw=.35 * math.sin(t * 2.4) + .2, lu=.42 - .25 * w, by=.3, bt=.6, mc=-.15, w=0, es=.95), **a}); lamp_to(FACEL, (-5.2, .5, 5.6), (-8.2, -2.5, 4.6), 120 * op, 1.8); FACEL.data.color = (1.0, .84, .64); k2 = eio(seg(t, d - 1.05, d - .30)); shoot(V3((-4.33, 8.40, 4.1), (-4.36, 8.25, 4.0), t / d), V3((-8.0, -2.5, 3.0), (-7.98, -2.45, .95), k2), lerp(47, 78, k2), sh=.002, T=T, ap=7, on=(-8.1, -2.5, 3))
def s19(T, t, d):
    """then who is holding me?"""
    inclose(T); k = eio(seg(t, d * .48, d - .05)); hugs(T, dict(w=1.0, es=1.35, pu=.45, lu=0, mc=-.5, o=.08, wv=.5, tr=.3, yaw=-1.0, up=.05 - .42 * k, gy=.75 * k, gx=-.2), dict(lu=.3)); lamp_to(FACEL, (-3.6, 11.2, 5.6), (-4.2, 8.2, 4.2), 60, 1.2); FACEL.data.color = (.70, .82, 1.0); bpy.context.view_layer.update(); h = headp(N); shoot(h + Vector((-.4, 4.6, .10)), h + Vector((-.15, 0, -.05)), 48, sh=.003, T=T, ap=8, on=h)
def s20(T, t, d):
    """no feet: down to the floor, a hole, and the fingers again"""
    x, y = CLM[0] - .62, CLM[1] + .55; hx, hy = CLM[0] - .62 - 1.30, CLM[1] + .72
    inclose(T, sweep=(-5.6, -.4, lerp(6.0, 1.2, eio(seg(t, 0, .7))))); hugs(T, dict(yaw=-.6, up=-.4), dict(lean=0)); [setattr(o, 'hide_render', False) for o in HOLES]; HOLE.location = (hx, hy, .03); HOLE.scale = (1.15, 1.35, 1.0)
    cl = eio(seg(t, .80, 1.05)); grip(PAIRS[0], [(hx + .02, hy - .02, -24), (hx + .02, hy - .02, -14), (hx + .02, hy - .02, -7), (hx + .02, hy - .02, -2.6), (hx - .08, hy - .06, -.4)], (x, y, .42), yaw_to(1, .10), h=1.40 + .10 * cl, T=T, front=.10 + .22 * cl, half=1.56, back=-.45)
    lamp_to(FACEL, (-2.9, 11.6, 2.0), (-5.9, 8.4, .9), 62, .8); FACEL.data.color = (1.0, .84, .66); fl = .75 + .25 * math.sin(T * 31) * math.sin(T * 13); lamp_to(RL, (hx, hy, .12), (hx + .3, hy + .2, 3.0), 64 * fl * eio(seg(t, .15, .55)), .55); RL.data.color = (.62, .80, 1.0); RL.visible_camera = False
    k = eio(seg(t, .06, .72)); q = eio(seg(t, .72, d)); p_ = V3(V3((-3.7, 13.2, 3.0), (-4.35, 13.1, .95), k), (-4.55, 12.75, .72), q); l_ = V3(V3((-5.1, 8.2, 3.3), (-5.75, 8.3, 1.10), k), (-5.85, 8.3, 1.00), q); shoot(p_, l_, 30, sh=.002, T=T, ap=4, on=(-5.7, 8.4, 1))
def s21(T, t, d):
    """shhh"""
    inclose(T, stripes=1.0 - .97 * eio(seg(t, d - .35, d - .05))); u = eio(seg(t, .15, .9)); c1, c2 = B2(t, .50, .07), B2(t, .78, .07); hugs(T, None, dict(mc=.5 + .5 * u, w=.3 + .7 * u, es=1.0 + .30 * u, pu=.9 - .55 * u, by=.4 + .3 * u, bt=0, o=.30 * u, mw=1.0 + .5 * u, up=-.22, yaw=1.05, tilt=.10 + .30 * u, lu=min(1, c1 + c2))); lamp_to(FACEL, (-3.6, 11.6, 2.4), (-5.4, 8.3, 5.0), 70 * (1 - eio(seg(t, d - .4, d - .05))), .8); FACEL.data.color = (1.0, .88, .74); bpy.context.view_layer.update(); h = headp(MO); shoot(V3(h + Vector((1.9, 3.9, -1.1)), h + Vector((1.5, 3.0, -.85)), t / d), h + Vector((0, 0, .02)), 44, sh=.002, T=T, ap=8, on=h + Vector((.6, .2, 0)))
def s22(T, t, d):
    """and something bigger opens its eye"""
    room(False); mood(0.0); H['hall'].data.energy = 0; town(False); BT.mood(TWN, 'dread'); giant(False); [setattr(o, 'hide_render', o in (G.spit, G.hair)) for o in G.all]; op = eio(seg(t, .30, .52)); G.set(T, wide=1.7 * op, shutL=1 - op, shutR=1 - op, smile=.45, joker=1.0, pup=.034 - .018 * eio(seg(t, .55, .75))); G.o.matrix_world = Matrix.Translation((0, 300, 0)) @ Matrix.Diagonal((3.6, 3.6, 3.6, 1)); bpy.context.view_layer.update(); e = G.o.matrix_world @ G.eyes[1].location; c = e + Vector((-1.2, -11.5, -1.6)); j = .5 * B2(t, .48, .05); G.look(c + Vector((3 * math.sin(T * 23) * (1 - eio(seg(t, .56, .62))), 0, 0))); lamp_to(GT, c + Vector((3.4, .5, -3.0)), e, 9500 * eio(seg(t, .16, .40))); GT.data.spot_size = math.radians(42); shoot(V3(c, c + Vector((.1, 1.6, .2)), t / d), e + Vector((0, 0, .1 + j)), 38, sh=.004, T=T, ap=2, on=e)
