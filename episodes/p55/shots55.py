# ---- the giant in its two places
G = NINE; CN = dict(spine=(.60, 1.20), cagev=(.80, 1.35), cager=(1.10, 1.62), neck=(2.05, 2.62), arms=[1.50, 1.78, 2.00, 2.17], warts=[2.10, 2.20, 2.30, 2.40, 2.50, 2.60, 2.68], crown=[3.10 + .045 * abs(i - 4) for i in range(9)], head=2.95, eyes=3.18); G.plan(CN); U0 = np.array((UX, 0.0, 0.0)); A3 = lambda *q: np.array(q, float)
def stac(T, f=7.0, k=.55):
    """time in jerks: it moves like something that was not made to move"""
    n = math.floor(T * f); u = T * f - n; return (n + eio(min(1, u / k))) / f
def und(T, hd, to, roll=0.0, slot=8, wr=None, F=(-.62, -.52, -.58), Nr=(-.25, .45, -.86), curl=(.42, .55, .62, .7, .55), kA=.80, warts=True, look_=None, left=True, **h):
    """under the bed: the face over its bones"""
    hd = U0 + A3(*hd); to = U0 + A3(*to); W = lookm(hd, to) @ R_('y', roll); h = {**dict(jaw=3 + .6 * math.sin(T * 2.2), teeth=.03 + .03 * math.sin(T * 6), crown=.35, wave=1.0), **h}; G.head(W, T=T, **h); lk = look_ if look_ is not None else h.get('eL')
    G.neck([U0 + A3(*q) for q in ((1, 6, 4.8), (.6, 2.5, 5.2), (.1 + .15 * math.sin(T), -1.5, 4.9))] + [(W @ np.array((0, .6, -.5, 1)))[:3]], T=T); [G.cage(c, T_(*(U0 + A3(0, 7 + 3 * c, 3.5))), 1.2, .5, T) for c in range(3)]; G.lumbar([U0 + A3(*q) for q in ((0, 20, 3), (0, 22, 3), (0, 24, 3))]); wr = row_place(slot, 0) + A3(1.75, 1.55, 1.55) if wr is None else np.asarray(wr, float); tips, _, _ = G.arm(0, U0 + A3(4.6, 1.0, 5.2), wr, (1, .3, .4), F, Nr, kA, curl, 1, T, 0, .12)
    if left: q = [.18 + .16 * max(0, math.sin(T * 7 - i * .7)) for i in range(4)] + [.2]; G.arm(1, U0 + A3(-4.6, 1.0, 5.2), U0 + A3(-2.9, -6.1, .62), (-1, .3, .4), (.10, -1, -.10), (0, .1, -1), .85, q, -1, T, 0, .16)
    else: G.arm(1, U0 + A3(-4.6, 1.0, 5.2), U0 + A3(-7.5, 3.0, .8), (-1, .3, .4), (.10, -1, -.10), (0, .1, -1), .85, .2, -1, T, 0, .16)
    for i in range(2, 8): sg = 1 if i % 2 else -1; G.arm(i, U0 + A3(4 * sg, 8, 4), U0 + A3(8.5 * sg, 2 + i * .8, .8), (sg, 0, 1), (0, -1, -.1), (0, 0, -1), 1.0, .2, sg, T)
    for i in range(14): sg = 1 if i % 2 else -1; q = i // 2; tt = stac(T + i * .13, 3.0); G.wart(i, U0 + A3(sg * (2.55 + .62 * (q % 4)) + .10 * math.sin(tt * 2 + i), -2.4 + 1.1 * q, 1.3 + 1.15 * (q * 3 % 4) + .10 * math.sin(tt * 1.7 + 2 * i)), lk, U0 + A3(sg * (1.2 + .5 * q), 2.2 + .9 * q, 4.2), jaw=.15 + .1 * math.sin(T * 9 + i))
    G.draw(); return W, tips
def ulight(k=1.0, kx=-8.6, rim=1.0, low=1.0): mood(0, lamp=0, moon=0, fill=0, glow=0); UB(True); D.objects['ub_tally'].hide_render = False; lamp_to(KL, U0 + A3(kx, -10.0, 3.2), U0 + A3(.6, -5, 2.6), 1150 * k, 2.0); lamp_to(RL, U0 + A3(7.5, .5, 5.6), U0 + A3(0, -4, 3.4), 1100 * rim, 3.0); lamp_to(BL_, U0 + A3(3.0, -10.5, .4), U0 + A3(0, -5, 2.4), 18 * low, 1.5)
AW = [((-3.9, 1.2, 10.15), (.2, -.75, .1), (0, 0, 1), (-1, -.2, -.4)), ((7.4, 1.2, 10.15), (-.2, -.75, .1), (0, 0, 1), (1, -.2, -.4)), ((-6.0, 3.6, 6.4), (-.1, -.6, .5), (-.2, .9, .1), (-.6, -.5, .9)), ((7.95, 3.0, 6.9), (0, -.6, .5), (1, 0, 0), (.4, -.7, .9)), ((-1.75, .6, 3.05), (.15, -.5, -.8), (1, 0, 0), (-1, -.2, .8)), ((5.75, .6, 3.05), (-.15, -.5, -.8), (-1, 0, 0), (1, -.2, .8)), ((-.2, -2.05, 2.7), (0, -.3, -1), (0, 1, 0), (-.9, -.6, .9)), ((4.2, -2.05, 2.7), (0, -.3, -1), (0, 1, 0), (.9, -.6, .9))]
def giant(T, hd=(2.0, 4.3, 7.45), to=(2.0, -13.0, 8.0), roll=0.0, warts_to=None, neck=None, skip=(), hands={}, eup=None, **h):
    """over the bed: body on the wall, hands on ceiling, walls and bed"""
    hd, to = A3(*hd), A3(*to); W = lookm(hd, to) @ R_('y', roll); h = {**dict(jaw=4, teeth=.02 + .02 * math.sin(T * 5), crown=.45, wave=1.0), **h}; G.head(W, T=T, eup=eup, **h); br = .05 * math.sin(T * 1.9)
    G.neck([A3(*q) for q in (neck or ((2, 6.3, 8.0), (2, 6.5, 9.3), (2, 5.9, 9.2 + br)))] + [(W @ np.array((0, .7, -.3, 1)))[:3]], T=T, k0=1.5, k1=1.2); G.cage(0, T_(2, 5.9, 8.2 + br) @ R_('x', -.12), 1.35, .75, T, .09); G.cage(1, T_(2, 6.2, 4.9), 1.15, .6, T); G.cage(2, T_(2, 60, -20), 1.0, .6, T); G.lumbar([(2, 60, -20), (2, 61, -20), (2, 62, -20)])
    for i, (wr, F, Nr, bd) in enumerate(AW):
        sg = 1 if i % 2 else -1; r = i // 2; q = hands.get(i, {}); c = [.20 + .10 * math.sin(T * 2.3 + i + f * .8) for f in range(5)]; G.arm(i, q.get('sh', (2 + sg * (2.0 + .1 * r), 5.6 - .2 * r, 9.0 - .75 * r + br)), q.get('wr', wr), q.get('bd', bd), q.get('F', F), q.get('N', Nr), q.get('k', .92), q.get('c', c), sg, T, q.get('wig', .05))
    for i in range(14): sg = 1 if i % 2 else -1; q = i // 2; tt = stac(T + i * .17, 3.0); G.wart(i, A3(2 + sg * (2.7 + .75 * (q % 3)) + .10 * math.sin(tt * 2 + i), 3.6 + .3 * (q % 2), 9.4 - .72 * q + .08 * math.sin(tt * 1.6 + 2 * i)), warts_to if warts_to is not None else h.get('eL') if h.get('eL') is not None else to, A3(2 + sg * 1.5, 6.0, 8.8 - .4 * q), jaw=.15 + .1 * math.sin(T * 8 + i))
    return W
def glight(k=1.0, low=1.0, li=0.0): mood(.13, lamp=.24, moon=.8 + 2.0 * li, fill=.08, glow=.45); lamp_to(KL, (-6.0, -2.5, 9.4), (2, 4, 6.9), 520 * k + 1700 * li, 1.2); lamp_to(RL, (7.4, 5.6, 9.6), (2, 4.5, 8), 900 * k, 1.6); lamp_to(BL_, (3.2, -2.2, .9), (2, 4.3, 7.4), 42 * low, 1.2)
FEAR = dict(w=1.0, es=1.28, pu=.55, by=1.0, bt=.75, mc=-.45, o=.10, mw=.8, wv=.55, tr=.35)
def kid(T, v=None, hands=True, hold=.0):
    """he sits in his bed and holds the blanket up to his chin"""
    q = nsit(T, {**dict(y=3.3, z=1.50, up=.05, aL=.5, aR=.5, eL=2.2, eR=2.2), **FEAR, **(v or {})}); BL.set([(2.0, 1.75, 1.5)], edge=2.75, T=T); bpy.context.view_layer.update(); tz = 3.62 + hold
    if hands: [N.reach(s_, (2.0 + sx * .62, 2.42, tz + .02 * math.sin(T * 31 + sx)), None, pole=(sx, .2, -.6)) for s_, sx in (('L', -1), ('R', 1))]
    return q
def bed(T, v=None, off=.62): nsleep(T, {**dict(lu=0.0, mc=-.35), **(v or {})}, off=off)
B2 = lambda t, a, w: math.exp(-((t - a) / w) ** 2)
# ---- the shots
[setattr(o, 'hide_render', True) for o in D.objects if o.name.startswith('bd_print')]      # muddy footprints of an older film
NOSE = D.objects.new('nose_dark', D.meshes.new('nose_dark')); _bm = bmesh.new(); bmesh.ops.create_uvsphere(_bm, u_segments=20, v_segments=12, radius=1.0); _bm.to_mesh(NOSE.data); _bm.free(); NOSE.data.materials.append(mat('#070403', 1.0)); bpy.context.scene.collection.objects.link(NOSE); NOSE.location = (0, -900, 0); NOSEL = T_(0, -.20, -.07) @ S_(.27, .07, .31)
THRO = D.objects.new('throat_dark', NOSE.data); bpy.context.scene.collection.objects.link(THRO); THRO.location = (0, -900, 0); THROL = T_(0, .10, -.60) @ S_(.40, .07, .46)
def _nosed(M): NOSE.matrix_world = Matrix((M[G.sk] @ NOSEL).tolist()); THRO.matrix_world = Matrix((M[G.sk] @ THROL).tolist())
_gd, _gp = G.draw, G.put
def _gdraw(*a, **k): r = _gd(*a, **k); _nosed(G.M); return r
def _gput(M, B, *a, **k): r = _gp(M, B, *a, **k); _nosed(M); return r
G.draw, G.put = _gdraw, _gput                                   # inside the nose it is dark, nobody looks through the head
def s0(T, t, d):
    """nine hundred ... ninety-nine. It puts the last bone into the row"""
    ck = W0_('01', 3) - CUT['s0']; ulight(); a = say('01', T); pb = eio(seg(t, .26, 1.12)); dn = eio(seg(t, ck - .20, ck)); op = eio(seg(t, ck + .10, ck + .30)); up = eio(seg(t, ck + .16, ck + .60)); sl = row_place(8, 0); m1 = eio(seg(t, 1.0, 1.25)); e0 = V3NP((.76, -8.6, 3.42), (.45, -12.0, 1.45), pb); wr = sl + A3(1.22 + .55 * up, 1.25 + .1 * up, 1.50 - .24 * dn + .62 * up); dr = seg(t, .80, 3.10) ** 1.25; cm = U0 + e0 + A3(.05, 1.25, .75) * dr; lkL = V3NP(cm + A3(.05 * math.sin(T * 23) * (1 - m1), 0, 0), sl, m1); lkR = V3NP(cm, sl, eio(seg(t, 1.5, 1.7)) * (1 - eio(seg(t, ck + .12, ck + .28)))); W, tips = und(T, (-.05, -5.0, 3.1 + .05 * math.sin(T * 1.7)), (.8, -13, 1.9), roll=(.06 + .05 * math.sin(stac(T, 3) * 1.1)) * pb, wr=wr, curl=(.52 - .22 * op, .60, .70, .78, .62 - .2 * op), eL=lkL, eR=lkR, jL=a, jR=0, look_=cm, wide=1.0 + .10 * (1 - pb))
    place_bone(8, tips, dn, T); lamp_to(FACEL, tuple(cm + A3(-1.3, -.3, 1.0)), tuple(U0 + A3(.66, -6.0, 3.4)), 13 * (1 - pb), 1.0); FACEL.data.color = (.80, .88, 1.0); hit = bump(t - ck, .06) * (t >= ck); shoot(tuple(cm), U0 + V3NP((.655, -5.9, 3.43), (.12, -5.0, 2.62), pb) + A3(.42, 0, -.36) * dr, lerp(46, 28, pb), sh=.0015 + .006 * hit, roll=.055 * dr, T=T, ap=5, on=U0 + V3NP((.655, -6.4, 3.43), (0, -6.0, 3.2), pb))
def W0_(k, i): w = VL[k]['words']; return LN[k] + w[min(i, len(w) - 1)]['start']
HELD = D.objects.new('held_bone', NINE.pt.mesh(ROWK[(3) % 11])); bpy.context.scene.collection.objects.link(HELD); HELD.location = (0, -900, 0)
def place_bone(c, tips, dn, T):
    k_ = ROWK[3]; V_ = NINE.pt.P[k_]['V']; mid = .5 * (V_.max(0) + V_.min(0)); L_ = V_[:, 2].max() - V_[:, 2].min(); p1 = row_place(c, 0); p0 = p1 + A3(.05, .05, .62); p = p0 + (p1 - p0) * dn; HELD.matrix_world = Matrix((T_(*p) @ R_('z', .12 * (1 - dn)) @ R_('x', PI / 2 - .5 * (1 - dn)) @ R_('z', .6) @ S_(min(1.45, .74 / L_)) @ T_(*(-mid))).tolist())
def s1(T, t, d):
    """the next place is empty"""
    ulight(.9); b = say('02', T); sl = row_place(9, 0); tp = max(B2(t, .18, .045), B2(t, .42, .045)); up = eio(seg(t, .62, .86)); pa = eio(seg(t, .56, .70)); wr = sl + A3(.55 + .5 * pa, 1.95, 1.32 + .30 * (1 - tp) + .35 * pa); lk = V3(sl, U0 + A3(.9, -13, 2.2), eio(seg(t, .78, .96))); W, tips = und(T, (-.05, -5.0, 3.1), (.8, -13, 1.9), roll=.06 - .10 * up, wr=wr, F=(-.12, -.72, -.62), Nr=(0, .55, -.80), curl=(.10, .78, .85, .9, .6), eL=V3(sl, U0 + A3(.9, -13, 2.2), eio(seg(t, 1.5, 1.7))), eR=lk, jL=0, jR=b, jaw=3)
    place_bone(8, None, 1.0, T); k = eio(seg(t, .58, 1.15)); shoot(U0 + V3NP((1.9, -12.3, 1.9), (1.0, -11.6, 1.75), k), U0 + V3NP((.85, -8.2, .62), (-.30, -5.2, 3.35), k), lerp(37, 36, k), sh=.002, T=T, ap=5, on=U0 + V3NP((1.1, -8.7, .3), (-.4, -6.0, 3.3), k))
def V3NP(a, b, k): return A3(*a) + (A3(*b) - A3(*a)) * k
def s2(T, t, d):
    """the two eyes look at each other. Then they see something in the light"""
    ulight(.85 + .45 * eio(seg(t, .60, 1.0)), rim=.8); a = say('03', T); inn = eout(seg(t, .06, .20)) * (1 - eout(seg(t, .54, .68))); ou = eout(seg(t, .54, .70)); f = U0 + A3(.3, -13, 3.2); lt = U0 + A3(-11, -6.5, 2.4); eL = V3NP(V3NP(f, U0 + A3(-3.4, -6.6, 3.5), inn), lt, ou); eR = V3NP(V3NP(f, U0 + A3(3.4, -6.6, 3.5), inn), lt, ou); W, tips = und(T, (0, -5.0, 3.1), (.2 - 1.6 * eio(seg(t, .85, 1.4)), -13, 2.6), roll=.02, wr=U0 + A3(4.4, -5, .9), eL=eL, eR=eR, jL=a, jR=.9 * a, wide=1.0 + .12 * ou, jaw=3 + 3 * a, look_=lt if ou > .3 else f); shoot(U0 + V3NP((.1, -11.6, 3.55), (.0, -10.9, 3.6), t / d), U0 + A3(0, -5.6, 3.35), 44, sh=.002, T=T, ap=5, on=U0 + A3(0, -6.0, 3.4))
def s3(T, t, d):
    """a naked foot in the moonlight"""
    ulight(.5, rim=.25, low=0); k = eio(seg(t, .15, d - .05)); j = stac(T, 6); wr = V3NP((-6.2, -2.0, .75), (-10.4, -2.35, 1.55), k) + A3(0, 0, .06 * math.sin(j * 3)); und(T, (3, -1, 4), (-10, -4, 2), slot=8, wr=U0 + wr, F=(-.86, -.48, .12), Nr=(.05, .25, -.95), curl=(.12 + .10 * math.sin(j * 5), .34, .46, .55, .38), kA=.72, eL=U0 + A3(-12, -4, 2), eR=U0 + A3(-12, -4, 2)); foot(tuple(U0 + A3(-12.9, -5.0, 2.45)), (.30, 0, 2.12), 2.3, T, .22); MOONW.hide_render = False; D.objects['ub_tally'].hide_render = True; lamp_to(FACEL, U0 + A3(-20, -7, 8), U0 + A3(-12.5, -4.3, 1.5), 1500, 3.0); lamp_to(WARM, U0 + A3(-7.0, -8.5, 2.7), U0 + A3(-12, -4.3, 1.8), 330, 1.5); WARM.data.color = (.80, .88, 1.0); shoot(U0 + V3NP((-1.4, -5.6, 1.55), (-2.3, -5.4, 1.5), t / d), U0 + A3(-12, -4.2, 2.05), 46, sh=.002, T=T, ap=5, on=U0 + A3(-12.4, -4.3, 1.8))
MOONW = D.objects.new('moonwall', D.meshes.new('moonwall')); MOONW.data.from_pydata([(-30, -30, -1), (-30, 24, -1), (-30, 24, 14), (-30, -30, 14)], [], [(0, 1, 2, 3)]); bpy.context.scene.collection.objects.link(MOONW); MOONW.parent = UB_; _mw = D.materials.new('moonwall'); _mw.use_nodes = True; _mb = _mw.node_tree.nodes['Principled BSDF']; _mb.inputs['Base Color'].default_value = (0, 0, 0, 1); _mb.inputs['Emission Color'].default_value = (.10, .22, .48, 1); _mb.inputs['Emission Strength'].default_value = 1.1; MOONW.data.materials.append(_mw); MOONW.hide_render = True
def s4(T, t, d):
    """tap."""
    mood(.22, lamp=.42, moon=1.0, glow=.55); tp = .24; h = bump(t - tp, .10) * (t >= tp); op = eout(seg(t, tp, tp + .07)); dn = eio(seg(t, tp + .20, tp + .42)); a = talk('05', T, .55, .75); G.show(False); bed(T, {**dict(lu=1 - op, w=1.15 * op, es=1.30, pu=.42, by=1.0 * op, bt=.8, bc=.5 * (1 - op), mc=-.5, o=.06, mw=.75, wv=.6, tr=.5 * (1 - op) + .2, gx=-.62 * dn, gy=.62 * dn, yaw=-.05 * dn, sq=-.10 * h), **a}); lamp_to(FACEL, (-1.6, .8, 6.6), (2, 4.6, 4.9), 34); FACEL.data.size = 1.4; k = eio(t / d); shoot(V3((2.0, -.9, 5.35), (2.0, -.1, 5.25), k), (2.0, 4.9, 4.86), 46, sh=.002 + .006 * h, T=T, ap=9, on=(2.0, 4.4, 5.0)); RG.set((2, 4.8, 5), (2, -.9, 5.3), 150, 240, 40, side=1, kc=(.80, .88, 1.0))
def _hem():
    """for one shot only: the edge of the blanket seen from the floor, and more floor"""
    ny, nz = 150, 40; Y = np.linspace(-20, 16, ny); Z = np.linspace(0, 1, nz); P5 = []; UVq = []
    for a in Z:
        for y in Y: fold = .42 * math.sin(y * 1.25) + .20 * math.sin(y * 2.9 + 1) + .10 * math.sin(y * 6.1); lo = 4.55 + .30 * math.sin(y * .8 + .6) + .12 * math.sin(y * 2.3); z = lo + (15 - lo) * a; P5.append((-14.7 - fold * (1 - .75 * a) + .9 * a ** 2, y, z)); UVq.append((y / 15.5 + .5, z / 15.5))
    F = [(q * ny + k, q * ny + k + 1, (q + 1) * ny + k + 1, (q + 1) * ny + k) for q in range(nz - 1) for k in range(ny - 1)]; me = D.meshes.new('ub_hem'); me.from_pydata(P5, [], F); uv = me.uv_layers.new(name='UVMap')
    for pl in me.polygons:
        pl.use_smooth = True
        for l_ in pl.loop_indices: uv.data[l_].uv = UVq[me.loops[l_].vertex_index]
    me.materials.append(D.materials['quilt']); o = D.objects.new('ub_hem', me); bpy.context.scene.collection.objects.link(o); o.parent = UB_; k = BD.Kit('ub_floor2'); q_ = lambda x, y: (y / 17, x / 17); k.add(BD.flat([(-50, -30, -.01), (-16.9, -30, -.01), (-16.9, 17, -.01), (-50, 17, -.01)], [q_(-50, -30), q_(-16.9, -30), q_(-16.9, 17), q_(-50, 17)]), MT['floor']); f = k.make(); f.parent = UB_; k = BD.Kit('ub_dark'); k.add(BD.cbox(.4, 60, 9), mat('#0a0c15', 1.0)); w = k.make(); w.parent = UB_; w.location = (13.2, 0, 4.4); return [o, f, w]
HEM = _hem(); _park1 = park
def park(): _park1(); [setattr(o_, 'hide_render', True) for o_ in HEM]; NOSE.location = (0, -900, 0); THRO.location = (0, -900, 0)
park()
def s5(T, t, d):
    """zip. The foot is gone, and something under the bed closes its hand on nothing"""
    ulight(.10, rim=.10, low=0); [setattr(o_, 'hide_render', False) for o_ in HEM]; MOONW.hide_render = True; D.objects['ub_tally'].hide_render = True
    zp = seg(t, .035, .185) ** 1.7; lu_ = eio(seg(t, .165, .25)); sn = eout(seg(t, .185, .25)); op = eio(seg(t, .52, .66)); h_ = bump(t - .24, .10) * (t >= .24); wr = V3NP((-10.05, -2.70, 1.42), (-11.9, -4.3, 1.75), lu_) + A3(0, 0, .07 * math.sin(T * 55) * h_ + .10 * op); c = .12 + .50 * sn - .28 * op; cm = U0 + V3NP((-23.5, -9.5, 1.55), (-22.6, -9.2, 1.60), eio(seg(t, .05, .5)))
    und(T, (-5.2, -2.6, 2.75), (-22, -9, 1.9), roll=.10 + .10 * eio(seg(t, .3, .6)), slot=8, wr=U0 + wr, F=(-.80, -.58, .10), Nr=(.05, .25, -.95), curl=(c, c * 1.04, c * 1.06, c * 1.08, .30 + .25 * sn - .2 * op), kA=.95, eL=cm, eR=V3NP(U0 + A3(-12.5, -5, 2), cm, eio(seg(t, .34, .46))), jL=.15, jR=.15, jaw=6, crown=.3)
    foot(tuple(U0 + A3(-12.9, -5.0, 2.30 + 7.5 * zp)), (.30 - .5 * zp, 0, 2.12), 2.3, T, .22 + .3 * seg(t, 0, .1))
    lamp_to(FACEL, U0 + A3(-26, -16, 9), U0 + A3(-13, -5, 3), 2600, 3.0); lamp_to(WARM, U0 + A3(-13.5, -9.5, .5), U0 + A3(-6, -3, 2.6), 420, 1.0); WARM.data.color = (.72, .84, 1.0); shoot(cm, U0 + A3(-8.0, -4.35, 2.98), 57, sh=.002 + .020 * h_, T=T, ap=5, on=U0 + A3(-10.5, -4.0, 1.8))
def s6(T, t, d):
    """the bones come out from under the bed and build something"""
    t = t / .9; d = d / .9
    li = bump(t - 3.0, .10) * (t > 3.0) + .8 * bump(t - 3.28, .14) * (t > 3.28); sl = sum(bump(t - x, .07) * (t >= x) for x in CN['arms'] + [CN['head']]); glight(.75 + .25 * seg(t, 1, 3), .6 + .4 * seg(t, 2, 3.2), li); lk = eio(seg(t, 3.35, 3.7)); kid(T, dict(gx=.7 * math.sin(T * 7) * seg(t, .5, .8) * (1 - seg(t, 2.6, 2.9)), gy=-.42 * seg(t, 2.7, 2.95), up=.05 + .24 * eio(seg(t, 3.05, 3.5)), w=1.0 + .3 * seg(t, 1.4, 1.6), o=.08 + .22 * seg(t, 2.9, 3.1))); cp = A3(2.0, -13.4, 5.2); up = eio(seg(t, 2.75, 3.3))
    giant(T, hd=(2.0, 4.3, 7.80), to=(2.0, -13, 8.2), eL=V3NP(cp, (2, 2.8, 4.6), lk), eR=V3NP(cp, (2, 2.8, 4.6), lk), jaw=4 + 22 * B2(t, 3.75, .28), teeth=.05 + .35 * B2(t, 3.75, .28), crown=.05 + .42 * eout(seg(t, 3.10, 3.5)), roll=.10 * math.sin(stac(T, 5) * 2.1) * seg(t, 3.4, 3.6)); O = G.built(t); G.put(O, G.Bt); k = eio(seg(t, .45, 2.6)); shoot(V3((2.0, -6.4, 4.75), (2.0, -13.4, 5.2), k), V3((2.0, 3.2, 4.55), (2.0, 4.2, 5.55), k), lerp(44, 44, k), sh=.002 + .012 * min(1.4, sl), T=T * 1.5, ap=4, on=(2.0, 3.4, 5.0))
PV = (2.0, 3.0, 4.75)
def pov(T, z=5.55, y=-1.9, x=2.0, roll=0.0, tip=0.0, **h):
    """what he sees: the face hangs down in front of him"""
    show_front(True); NK_ = ((2, 5, 10.2), (2.0, 1.0, 10.6), (2.0 + .2 * math.sin(T), -3.6, 9.6)); hp = A3(x, y, z); return giant(T, hd=tuple(hp), to=(PV[0], PV[1], PV[2] + tip), roll=roll, neck=NK_, eup=(0, 0, 1), hands={i: dict(wr=(2 + sg * w_, yy, zz), F=(-sg * .25, .9, -.25), N=(0, 0, -1), sh=(2 + sg * 4.2, -5.5, 9.0 - r), bd=(sg, -.3, .6), k=.92) for i, sg, r, w_, yy, zz in ((4, -1, 0, 2.35, .4, 3.35), (5, 1, 0, 2.35, .4, 3.35), (6, -1, 1, 4.6, -3.0, 6.0), (7, 1, 1, 4.6, -3.0, 6.0))}, **h)
def plight(k=1.0, low=1.0): mood(.07, lamp=.10, moon=.7, fill=.03, glow=.2); lamp_to(KL, (-4.6, 2.0, 8.6), (2, -1.8, 5.6), 330 * k, 1.4); lamp_to(RL, (7.5, -5.0, 8.8), (2, -1.9, 6), 620 * k, 2.2); lamp_to(BL_, (2.4, 2.2, 2.6), (2, -1.9, 5.4), 20 * low, 1.0)
def s7(T, t, d):
    """upside down. It turns, and only its eyes stay as they are"""
    plight(); a = 0; dn = eout(seg(t, .0, .48)); st = [0, .30, .62, 1.0]; tt = [.60, .84, 1.08]; r = sum((st[i + 1] - st[i]) * eout(seg(t, x, x + .10)) for i, x in enumerate(tt)); jk = sum(bump(t - x, .05) * (t >= x) for x in tt); pov(T, z=lerp(10.8, 5.75, dn) - .20 * r + .04 * math.sin(T * 2), roll=PI * (1 - r) + .03 * math.sin(T * 1.3), eL=PV, eR=PV, jL=a, jR=0, jaw=4 + 10 * jk, teeth=.04, crown=.40); G.draw(); shoot(PV, (2.0, -1.9, 5.42), 25, sh=.003 + .010 * jk, T=T, ap=4, on=(2, -2.6, 5.6))
def s8(T, t, d):
    """it counts: tap, tap, tap"""
    mood(.16, lamp=.35, moon=1.0, glow=.5); n = 7; per = .115; i = min(n, int(max(0, t - .06) / per)); u = max(0, t - .06) / per - i; hit = B2(u, .5, .16) if i < n else 0; Pt = [(2.0, 2.52, 5.02), (1.62, 2.55, 4.72), (2.38, 2.55, 4.70), (2.0, 2.52, 5.45), (1.45, 2.5, 5.1), (2.55, 2.5, 5.1), (2.0, 2.52, 5.02)]; p0, p1 = A3(*Pt[max(0, i - 1)]), A3(*Pt[min(n - 1, i)]); tip = p0 + (p1 - p0) * eio(min(1, u * 2.2)) + A3(0, -.55 * (1 - hit), .10 * (1 - hit)); kid(T, dict(gx=(tip[0] - 2) * 1.2, gy=-(tip[2] - 4.95) * 1.1, sq=-.05 * hit, up=.02 + .02 * hit, w=1.15, lu=.0)); wr = tip + A3(1.02, -.86, .86); giant(T, hd=(2, -9, 7), to=(2, 3, 4.6), neck=((2, 5, 10.2), (2, 1, 11.5), (2, -6, 10.5)), eL=PV, eR=PV, hands={5: dict(wr=wr, F=(-1.36, 1.12, -.92), N=(-.35, .25, -.9), sh=(8.0, -4.5, 9.5), bd=(1, 0, .6), c=(.05, .74, .78, .80, .6), k=.44, wig=0), 4: dict(wr=(-6, -9, 5))}); G.draw(); shoot((3.2, -3.4, 5.45), (1.98, 2.7, 4.92), 50, sh=.003 + .004 * hit, T=T, ap=7, on=(2, 2.5, 5)); RG.set((2, 3.0, 5), (3.2, -3.4, 5.4), 170, 260, 50, side=-1, kc=(.80, .88, 1.0))
def s9(T, t, d):
    """we only need ... one. The teeth are fingers"""
    o0 = LN['07'] - CUT['s9'] + ln_('07') + .02; op = eio(seg(t, o0, o0 + .85)); plight(1.0 + .4 * op, 1 + 1.5 * op); b = say('07', T); a = say('06', T); tl = LN['07'] - CUT['s9']; cr = eio(seg(t, .0, o0)); ti = .15 * eout(seg(t, .02, .12)) - .33 * eout(seg(t, tl - .06, tl + .05)) + .20 * eout(seg(t, o0 - .1, o0 + .1)); fk = .75 + .25 * math.sin(T * 31) * (B2(t, tl, .10) + B2(t, .05, .08)); KL.data.energy *= max(.3, 1 - .7 * (B2(t, tl - .02, .05) + B2(t, tl + .10, .03))); pov(T, z=5.50 + .15 * op, y=-2.55 + .95 * cr + .50 * op, roll=ti, eL=PV, eR=PV, jL=a + .25 * op, jR=b + .25 * op, jaw=4 + 36 * op, teeth=.04 + 1.0 * op, reach=1.0 + .9 * op, crown=.40 + .3 * op, wide=1 + .1 * op, tip=2.3 * op); G.draw(); k2 = seg(t, o0 + .42, o0 + .88) ** 2; shoot(PV, V3(V3((2.0, -1.9, 5.42), (2.0, -1.4, 5.05), op), (2.0, -1.4, 4.42), k2), lerp(25, 43, k2), sh=.003 + .010 * op, T=T, ap=4, on=(2, -2.4, 5.4))
def ln_(k): return VL[k]['len'] if k in VL else dict(tl_est())[k]
def tl_est(): return {'07': 1.4, '10': 1.1, '18': 1.1, '13': 2.2}
def s10(T, t, d):
    """can it be a small one?"""
    mood(.16, lamp=.35, moon=1.0, glow=.5); a = talk('08', T, .5, .62); kid(T, {**dict(up=.10, tilt=.05, gy=-.30, w=1.05, by=1.2, bt=1.0, es=1.36, pu=1.15, mc=-.25, mw=.55, tr=.35, wv=.4), **a}, hold=.12); giant(T, hd=(2, -9, 7), to=(2, 3, 4.6), neck=((2, 5, 10.2), (2, 1, 11.5), (2, -6, 10.5)), eL=PV, eR=PV, hands={4: dict(wr=(-.35, 1.0, 4.0), F=(.30, .60, .72), N=(.8, .3, 0), sh=(-3, -6, 6), bd=(-1, 0, .3), c=[.35 + .06 * math.sin(T * 5 + f) for f in range(5)], k=.62), 5: dict(wr=(4.35, 1.0, 4.0), F=(-.30, .60, .72), N=(-.8, .3, 0), sh=(7, -6, 6), bd=(1, 0, .3), c=[.35 + .06 * math.sin(T * 5.5 + f) for f in range(5)], k=.62)}); G.draw(); shoot(V3((2.0, -3.6, 5.6), (2.0, -3.1, 5.5), t / d), (2.0, 3.0, 4.82), 46, sh=.002, T=T, ap=8, on=(2, 2.5, 5)); RG.set((2, 3.0, 5), (2, -3.6, 5.4), 150, 240, 50, side=1, kc=(.80, .88, 1.0))
def s11(T, t, d):
    """the eyes look at each other. No."""
    plight(1.15); a = say('09', T); inn = eout(seg(t, .08, .22)) * (1 - eout(seg(t, .64, .76))); W0 = lookm(A3(2.0, -1.9, 5.55), A3(*PV)); r_ = (W0 @ np.array((-3.4, -1.4, .6, 1)))[:3]; l_ = (W0 @ np.array((3.4, -1.4, .6, 1)))[:3]; pov(T, z=5.55, roll=.02, eL=V3NP(PV, r_, inn), eR=V3NP(PV, l_, inn), jL=a, jR=a, jaw=4, teeth=.05, crown=.4); G.draw(); shoot((2.0, 3.6, 5.85), (2.0, -1.9, 5.90), 40, sh=.002, T=T, ap=4, on=(2, -2.6, 5.9))
def s12(T, t, d):
    """boom, boom, boom. All heads turn at the same time"""
    B_ = [.04, .36, .68]; hit = sum(bump(t - x, .08) * (t >= x) for x in B_); tn = eout(seg(t, .10, .18)); dr = A3(-7.6, -2.5, 4.6); f = A3(2, -13, 5.2); glight(.9, .7); hd_ = eout(seg(t, d - .62, d - .48)); a = say('11', T); kid(T, dict(yaw=-.55 * tn, gx=-.6 * tn, w=1.2, o=.12, up=.0)); e1 = V3NP(f, dr, tn); giant(T, hd=(2.0, 4.0, 7.72), to=tuple(V3NP(f + A3(0, 0, 3), dr + A3(2, 0, 2.6), .55 * tn)), eL=e1, eR=V3NP(e1, f, eout(seg(t, d - .60, d - .45))), jL=0, jR=a, crown=.45 + .25 * hit, warts_to=e1, wide=1 + .18 * tn, roll=.05 * hit * math.sin(T * 40), jaw=5 + 10 * hd_); G.draw(); lamp_to(WARM, (-8.6, -2.4, .5), (-4, -2.0, .2), 40 + 30 * hit, 1.0); shoot(V3((2.0, -10.6, 5.6), (2.0, -9.8, 5.7), t / d), (2.0, 4.2, 6.15), 44, sh=.002 + .012 * hit, T=T * 1.5, ap=4, on=(2, 3.6, 6.5))
CO_ = np.load(P + '/build/fall.npz') if os.path.exists(P + '/build/fall.npz') else None
def fallen(f):
    """the bones as they lie after f pictures of falling"""
    if CO_ is None: return False
    f = max(0.0, min(len(CO_['p']) - 1.001, f)); i = int(f); u = f - i; p = CO_['p'][i] * (1 - u) + CO_['p'][i + 1] * u; q = slerp(CO_['q'][i].astype(float), CO_['q'][i + 1].astype(float), np.full(G.n, u)); M = unquat(p.astype(float), q, CO_['s'].astype(float)); G.M = M; G.B = M[G.bs] @ CO_['b']; G.put(M, G.B); return True
def fallpose(T): glight(.9, .7); giant(T, hd=(2.0, 4.0, 7.35), to=(-1.5, -9.0, 7.6), eL=(-7.6, -2.5, 4.6), eR=(2, -13, 5.2), warts_to=(-7.6, -2.5, 4.6), crown=.45)
def s13(T, t, d):
    """it falls apart and pretends to be nothing"""
    glight(.9, .7); hit = bump(t - .62, .22) * (t > .62); kid(T, dict(yaw=-.3, gx=.4 * math.sin(T * 9) * (t > .3), gy=-.6 + 1.2 * seg(t, .3, .7), w=1.3, o=.25, up=.05, tr=.5))
    if not fallen(max(0, (t - .06) * 24)): fallpose(T); G.draw()
    shoot(V3((2.0, -9.8, 5.7), (2.0, -10.6, 5.0), eio(t / d)), V3((2.0, 4.2, 6.15), (2.0, 3.0, 4.0), eio(seg(t, .15, 1.0))), 42, sh=.002 + .020 * hit, T=T * 1.5, ap=4, on=(2, 2.6, 5))
DR = {}
def dress(M, n=46, seed=5):
    """more bones on the blanket: they are taken from the floor and laid flat on the cloth"""
    if not DR:
        BL.set([(2.0, 1.75, 1.5)], edge=2.75, T=34.0); V = np.empty(len(BL.me.vertices) * 3); BL.me.vertices.foreach_get('co', V); V = V.reshape(-1, 3); c = np.array([G.ctr[k] for k in G.nm]); w = np.einsum('nij,nj->ni', M, np.c_[c, np.ones(len(c))])[:, :3]; sc = CO_['s'].astype(float); r = np.random.default_rng(seed)
        P_ = NINE.pt.P; ex = np.array([float(np.ptp(P_[k]['V'], axis=0).max()) * sc[i].max() for i, k in enumerate(G.nm)]); skull = {i for i, k in enumerate(G.nm) if 'skull' in k.lower() or 'jaw' in k.lower()}; free = [i for i in range(len(G.nm)) if w[i, 2] < 1.0 and abs(w[i, 1]) < 40 and .42 < ex[i] < 2.3 and i not in skull]; r.shuffle(free); big_ = [i for i in free if ex[i] > 1.15][:15]; mid = [i for i in free if .70 < ex[i] <= 1.15][:19]; sm = [i for i in free if ex[i] <= .70][:n - 34]; pick = big_ + mid + sm; at_ = []
        while len(at_) < len(pick):
            q = np.array((r.uniform(-1.25, 5.25), r.uniform(-3.5, 1.7)))
            if abs(q[0] - 2) < 1.0 and q[1] > .7: continue
            if all(np.hypot(*(q - a)) > .62 - .008 * len(at_) for a in at_): at_.append(q)
        for i, q in zip(pick, at_):
            nb = V[np.argsort(np.hypot(V[:, 0] - q[0], V[:, 1] - q[1]))[:26]]; A = np.c_[nb[:, 0] - q[0], nb[:, 1] - q[1], np.ones(len(nb))]; k_ = np.linalg.lstsq(A, nb[:, 2], rcond=None)[0]; nr = np.array((-k_[0], -k_[1], 1.0)); nr /= np.linalg.norm(nr); z = max(k_[2], float(np.sort(nb[:, 2])[-6]))
            B = P_[G.nm[i]]['V'] - c[i]; U = np.linalg.svd(B[::max(1, len(B) // 400)], full_matrices=False)[2]; U = U if np.linalg.det(U) > 0 else U * np.array((1, 1, -1))[:, None]; th = np.abs((B * sc[i]) @ U[2]).max(); a = r.uniform(0, 2 * PI); u = np.array((math.cos(a), math.sin(a), 0)); u -= nr * (u @ nr); u /= np.linalg.norm(u); R = np.stack([u, np.cross(nr, u), nr], 1) @ U; m = np.eye(4); m[:3, :3] = R * sc[i].max(); m[:3, 3] = np.array((q[0], q[1], z)) + nr * th * .92 - m[:3, :3] @ c[i]; DR[i] = m
        print('dressed', len(DR), flush=True)
    M = M.copy()
    for i, m in DR.items(): M[i] = m
    return M
def pile(T, peek=0.0, cam=None, r=2.4, cone=.13):
    """the heap. cam: bones that would stand right in front of the lens are taken away"""
    if not fallen(999): fallpose(T); G.draw(); return
    G.M = dress(G.M); G.put(G.M, G.B)
    if cam is not None:
        M = G.M.copy(); c = np.array([G.ctr[k] for k in G.nm]); w = np.einsum('nij,nj->ni', M, np.c_[c, np.ones(len(c))])[:, :3]; bad = np.zeros(len(c), bool)
        for a_, b_ in (cam if isinstance(cam, list) else [cam]): cp, lk = A3(*a_), A3(*b_); d = lk - cp; L = np.linalg.norm(d); d /= L; q = w - cp; a = q @ d; off = np.linalg.norm(q - a[:, None] * d, axis=1); bad |= (np.linalg.norm(q, axis=1) < r) | ((a > 0) & (a < L * .72) & (off < .10 + cone * a))
        M[bad] = T_(0, -900, 0); G.M = M; G.B = M[G.bs] @ CO_['b']; G.put(M, G.B)
G.ctr = {k: .5 * (NINE.pt.P[k]['V'].max(0) + NINE.pt.P[k]['V'].min(0)) for k in set(G.nm)}
def s14(T, t, d):
    """the door"""
    o_ = ein(seg(t, .10, .26)); hit = bump(t - .26, .16) * (t > .26); door(105 * o_ + 4 * hit * math.cos(t * 40)); mood(.14, lamp=.25, moon=.9, glow=.5); pile(T, cam=((3.3, -4.6, 2.9), (-6.9, -2.35, 4.0)), r=1.8); kid(T, dict(yaw=-.7)); st = eio(seg(t, .30, .62)); mk(T, dict(x=lerp(-11.6, -7.0, st), y=-2.55, z=.08 * abs(math.sin(t * 9)) * (1 - st), ry=yaw_to(1, .38), up=.02 - .12 * seg(t, .8, 1.1), by=-.5, bt=-.6, bc=.1, mc=-.55, w=.0, aL=.95, aR=-.95 if False else .95, eL=1.6, eR=1.6)); lamp_to(WARM, (-9.8, -2.5, 6.5), (-3, 0, 1), 420 * o_, 1.6); shoot((3.3, -4.6, 2.9), (-6.9, -2.35, 4.0), 34, sh=.002 + .012 * hit, T=T, ap=5, on=(-7, -2.5, 4.6)); RG.set((-7, -2.5, 4.6), (3.3, -4.6, 2.9), 200, 320, 90, side=1, kc=(1.0, .90, .78))
def lie(W, k=.82, eL=None, eR=None, jL=0.0, jR=0.0, dead=0.0, T=0.0, **kw):
    """the big skull lies somewhere in the heap and only its eyes live"""
    save, sb = G.M.copy(), G.B.copy(); G.head(W @ S_(k), jaw=2, teeth=.0, eL=eL, eR=eR, jL=jL, jR=jR, T=T, crown=.0, eup=(0, 0, 1), dead=dead, **kw); keep = [G.sk, G.jw] + [i for q in G.ey for i in q]; save[keep] = G.M[keep]; G.M = save; G.put(save, np.concatenate([G.B[:4], sb[4:]]))
def s15(T, t, d):
    """bones, bones, bones, and a boy who smiles a bit too much"""
    door(105); mood(.30, lamp=.55, moon=.9, glow=.6); lamp_to(WARM, (-8.4, -2.5, 6.8), (2, 3, 3), 900, 2.0); pk = eio(seg(t, .50, .60)) * (1 - eout(seg(t, 1.0, 1.06))); cm = V3((-5.6, -5.0, 6.3), (-5.0, -4.5, 6.15), t / d); pile(T, 0, cam=[((-5.6, -5.0, 6.3), (2.4, 2.6, 4.4)), ((-5.0, -4.5, 6.15), (2.4, 2.6, 4.4))], r=2.4, cone=.18); lie(lookm(A3(4.35, 4.0, 4.55), A3(-4.0, -7.5, 5.2)) @ R_('y', -.30), eL=A3(*cm), eR=A3(*cm), dead=1 - pk, T=T); kid(T, dict(yaw=-.42, w=.75, es=1.2, pu=.8, by=.9, bt=.5, mc=.95, o=.05, mw=1.25, wv=.0, tr=.12, up=.02, gx=-.35 + .7 * pk * 0, gy=.05, eL=1.75, eR=1.75), hands=False); shoot(cm, (2.75, 2.8, 3.75), 36, sh=.002, T=T, ap=4, on=(2, 2.8, 4.4))
def momface(T, v, x=-3.6, y=-2.0): return mk(T, {**dict(x=x, y=y, z=0, ry=yaw_to(1, .55), by=-.55, bt=-.7, bc=.15, mc=-.6, aL=1.05, aR=1.05, eL=1.75, eR=1.75), **v})
def s16(T, t, d):
    door(105); mood(.30, lamp=.55, moon=.9, glow=.6); a = talk('12a', T, .8, 1.05); pile(T, cam=((1.0, .45, 4.9), (-3.5, -1.95, 4.9))); momface(T, {**dict(up=.02 + .03 * math.sin(T * 7), yaw=.12 * math.sin(T * 2.6), tilt=.05 * math.sin(T * 3.7), w=.15), **a}); lamp_to(WARM, (-8.4, -2.5, 6.8), (-3.6, -2, 4), 260, 2.0); shoot(V3((1.2, .55, 4.9), (.6, .25, 4.95), t / d), (-3.55, -1.95, 4.95), 47, sh=.002, T=T, ap=8, on=(-3.2, -1.8, 5)); RG.set((-3.6, -2, 5), (1.2, .5, 4.9), 180, 300, 90, side=1, kc=(1.0, .90, .78))
def s17(T, t, d):
    """NO EATING IN BED"""
    door(105); mood(.30, lamp=.55, moon=.9, glow=.6); a = say('12b', T); q = 1 - math.exp(-t * 18); pile(T, cam=((-.8, -.5, 4.6), (-3.5, -1.95, 4.9))); s_ = math.sin(T * 60); momface(T, {**dict(up=.05, yaw=.05 * s_ * a, tilt=.03 * s_, w=1.1 * q, es=1.22, by=-1.0, bt=-1.0, mc=-.9, o=.25 + 1.1 * a, mw=1.25, wv=0, lean=.14 * q, sq=-.05 * a)}); lamp_to(WARM, (-8.4, -2.5, 6.8), (-3.6, -2, 4), 260, 2.0); shoot(V3((-.6, -.45, 4.55), (-1.15, -.75, 4.62), eout(seg(t, 0, .25))), (-3.5, -1.95, 4.92), 40, sh=.004 + .014 * a, T=T * 1.6, ap=8, on=(-3.2, -1.8, 5)); RG.set((-3.6, -2, 5), (-.6, -.4, 4.6), 210, 340, 110, side=1, kc=(1.0, .88, .74))
def s18(T, t, d):
    """ooh. pretty."""
    door(105); mood(.32, lamp=.6, moon=.9, glow=.6); a = talk('17', T, .5, .7); up = eio(seg(t, .22, .58)); tu = eio(seg(t, 1.25, 1.68)); stk = seg(t, 1.68, 1.74); pile(T, cam=((.2, .1, 5.0), (-3.5, -1.95, 4.9)), r=3); gl = eio(seg(t, .40, .62)); momface(T, {**dict(up=-.18 * (1 - up) + .02, gx=.55 * gl * (1 - tu), gy=-.1, yaw=.10 + .12 * gl - .67 * tu, tilt=-.10 * gl + .14 * tu, w=.7 * gl, es=1 + .2 * gl, by=.2 + .7 * gl, bt=.3, bc=0, mc=-.3 + 1.1 * gl, o=.05, aL=.7, aR=.7, blush=.4 * gl), **a}); bpy.context.view_layer.update(); h = MO.neck.matrix_world; p0 = h @ Vector((1.2, -1.2, -2.0)); p1 = h @ Vector((.74, -1.30, -.42)); p2 = HB[1][1].matrix_world.translation + Vector((.1, -.05, .05)); p = V3(V3(p0, p1, up), p2, tu) + Vector((0, 0, .35 * math.sin(PI * tu))); hairbones(True, stk > 0)
    MO.reach('R', tuple(p + Vector((0, 0, -.12))), None); bpy.context.view_layer.update(); p = MO.body.matrix_world @ Vector(MO.wr['R'][1]); PICKB.matrix_world = Matrix.Translation(p) @ Matrix.Rotation(.5 + 1.1 * tu + .5 * math.sin(T * 3) * (1 - tu), 4, 'Y') @ Matrix.Rotation(.3, 4, 'X') @ Matrix.Diagonal((lerp(2.5, 1.7, tu),) * 3 + (1,)); PICKB.location = (0, -900, 0) if stk > 0 else V3(p + Vector((.10, -.42, .95)), p2, eio(seg(tu, .55, 1))); k = eio(seg(t, 1.40, 1.90)); shoot(V3((.4, .3, 4.95), (-.9, -.7, 5.75), k), V3((-3.5, -1.80, 4.85), (-3.55, -1.95, 5.45), k), lerp(36, 46, k), sh=.002, T=T, ap=8, on=(-3.2, -1.8, 5)); lamp_to(WARM, (-8.4, -2.5, 6.8), (-3.6, -2, 4), 260, 2.0); RG.set((-3.6, -2, 5), (.4, .3, 4.9), 190, 320, 90, side=1, kc=(1.0, .90, .78))
def s19(T, t, d):
    """good night, sweetie. And the light goes away"""
    a = talk('18', T, .7, 1.0); e_ = LN['18'] - CUT['s19'] + ln_('18'); c = ein(seg(t, e_ - .10, e_ + .22)); door(105 * (1 - c)); hit = bump(t - e_ - .22, .10) * (t > e_ + .22); hairbones(True, True); pile(T, cam=((.9, .9, 3.9), (-7.6, -2.3, 4.35)), r=2.6); kid(T, dict(yaw=-.7, mc=.3)); mood(lerp(.30, .10, c), lamp=lerp(.5, .16, c), moon=.8, glow=.45); mk(T, {**dict(x=-9.2 - 2.6 * c, y=-2.45, z=0, ry=yaw_to(1, .30), yaw=.05, tilt=.12, up=.0, mc=.8, w=.2, by=.4, aL=.5, aR=.5), **a}); lamp_to(WARM, (-10.6, -2.5, 7.0), (-3, 0, 1), 420 * (1 - c), 1.6); shoot((.9, .9, 3.9), (-7.6, -2.3, 4.35), 40, sh=.002 + .012 * hit, T=T, ap=5, on=(-8, -2.5, 4.6)); RG.set((-9, -2.5, 4.6), (.9, .9, 3.9), 170 * (1 - c), 300 * (1 - c), 90 * (1 - c), side=1, kc=(1.0, .90, .78))
def s20(T, t, d):
    """just ask her"""
    a, b, c, e = say('13', T), talk('14', T, .5, .8), say('15', T), talk('16', T, .5, .8); s_ = lambda k: LN[k] - CUT['s20']; dn = ein(seg(t, d - .42, d - .04)); mood(.13, lamp=.30, moon=1.0, glow=.6); hairbones(True, True); lookk = eio(seg(t, s_('14') - .15, s_('14') + .05)); back = eio(seg(t, s_('16') - .12, s_('16') + .02)); pile(T); kid(T, {**dict(yaw=.55 * lookk * (1 - back), gx=.55 * lookk * (1 - back) - .15 * (1 - lookk), gy=.05, w=.55, es=1.18, pu=.95, by=.55, bt=.4, mc=-.25, o=.06, tr=.0, wv=.0, up=.02), **b, **e}, hold=.10 + .5 * dn); hd = A3(4.35, 3.55, 4.55 - 2.6 * dn); W = lookm(hd, A3(3.2, -9, 5.4)) @ R_('y', -.16); r = eio(seg(t, s_('15') - .30, s_('15') - .15)); kd = A3(2.0, 2.6, 5.0); f = A3(2.6, -9, 5.2); drr = A3(-8, -2.5, 4.6); e0 = V3NP(drr, kd, r); lie(W, eL=V3NP(e0, f, .35 * (1 - r)), eR=e0, jL=a, jR=c, T=T); lamp_to(FACEL, (-2.6, -2.0, 7.4), (3.2, 3, 4.8), 120, 1.6); shoot(V3(V3((3.15, -6.2, 5.05), (3.1, -5.6, 5.0), t / d), (3.1, -5.2, 1.0), dn), V3((3.1, 3.2, 4.62), (3.1, 3.2, .9), dn), 40, sh=.002, T=T, ap=6, on=(3, 2.8, 4.8)); RG.set((3, 3.0, 4.8), (3.1, -6, 5), 120, 220, 40, side=1, kc=(.80, .88, 1.0))
