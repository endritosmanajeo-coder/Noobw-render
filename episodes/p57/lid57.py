# ---- THE LIDLESS in its places. Every place is one still body: it only moves when he blinks
LV_ = int(os.environ.get('LV', 2)); LM = LL.lid_mat(); LG = LL.gown_mat(); LB = LL.Body(LV_, LM); LC = LL.Body(1, LM) if LV_ != 1 else LB; LH = LL.Head(max(2, LV_), LM); INM = [LH.t, LH.gums, LH.tg[0], LH.spit]; hb_ = LH.hm.node_tree.nodes['Principled BSDF']; hb_.inputs['Roughness'].default_value = .50; hb_.inputs['Coat Weight'].default_value = .10; hb_.inputs['Specular IOR Level'].default_value = .30; LEM = LH.em.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; sym = LL.sym; RM = LL.rotm; LP = {}; HK = 1.12; NM_ = CO.nail_mat(); LC_ = D.collections.new('lit_thing'); [LC_.objects.link(q_) for q_ in LH.all]
for n_ in ('rim', 'end'): LS_[n_].light_linking.receiver_collection = LC_                       # these lights only touch its skin, the room stays dark
STD = {**sym(upperarm01=(0, 25, 0), lowerarm01=(14, 6, 0), wrist=(0, -10, 0)), 'neck01': (10, 0, 0), 'spine01': (8, 0, 0), 'spine02': (6, 0, 0)}
def feet(P, xy, rz, z=0.0):
    """stands on the floor"""
    X_ = LC.points(P, None, np.eye(4)); lo = X_[LC.r0[:, 2] < -7.2][:, 2].min(); W = LC.frame((0, 0, 0), RM(0, 0, rz)); W[:3, 3] = (xy[0], xy[1], z - lo * LL.WK); return W
def cache(name, f):
    p = f'{P}/build/pose_{name}.npz'
    if os.path.exists(p) and not os.environ.get('NEW', '').count(name): z = np.load(p, allow_pickle=True); return z['P'].item(), z['W']
    P_, W = f(); np.savez(p, P=np.array(P_, dtype=object), W=W); return P_, W
def place(name, f, keys=None, **kw):
    """body + gown of one place, made once and kept"""
    P_, W = cache(name, f); g = f'{P}/build/gown_{name}.npz'
    if os.environ.get('NOGOWN'): o = LB.make(P_, None, W, name='lid_' + name); LP[name] = dict(o=o, all=[o, LL.neck(LB.J, LB.headM, LM, 'neck_' + name), *LL.nails(LB, W, NM_, name='nail_' + name)], headM=LB.headM.copy(), J=LB.J, W=W); [(setattr(q, 'hide_render', True), LC_.objects.link(q)) for q in LP[name]['all']]; print('gown none', name, {k_: np.round(LB.J[k_][0], 1).tolist() for k_ in ('spine05', 'neck01', 'head', 'wrist.L', 'wrist.R', 'foot.L')}, 'lowest', round(float(LB.X[:, 2].min()), 2), flush=True); o.hide_render = True; return
    if not os.path.exists(g) or os.environ.get('NEW', '').count(name): t1 = time.time(); LL.gown(LC, keys(P_, W), save=g, **kw); print('gown', name, round(time.time() - t1), 's', flush=True)
    z = np.load(g); o = LB.make(P_, None, W, name='lid_' + name); c = LL.cover(z['P'], int(z['nu']), int(z['nv']), LG, 'gown_' + name); nk = LL.neck(LB.J, LB.headM, LM, 'neck_' + name); nl = LL.nails(LB, W, NM_, name='nail_' + name); LP[name] = dict(o=o, all=[o, c, nk, *nl], headM=LB.headM.copy(), J=LB.J, W=W); [(setattr(q, 'hide_render', True), LC_.objects.link(q)) for q in LP[name]['all']]
RZH = math.degrees(HA) - 90.0                                                              # it looks back along the hallway, to him
def p_hall():
    Q = {**sym(upperarm01=(0, 24, 0), lowerarm01=(14, 6, 0), wrist=(0, -10, 0)), 'spine01': (7, 0, 0), 'spine02': (5, 0, 0), 'neck01': (12, 0, 0), 'neck02': (4, 24, 0), 'neck03': (0, 28, 0), 'head': (-24, 34, 0)}; Q.update(LB.grip('L', (14, 18, 12), 5)); Q.update(LB.grip('R', (10, 22, 14), 6)); return Q, feet(Q, hpos(24.0, -.1).xy, RZH)
def p_door():
    Q = {'spine05': (18, 0, 0), 'spine04': (18, 0, 0), 'spine03': (18, 0, 0), 'spine02': (18, 0, 0), 'spine01': (14, 0, 0), 'neck01': (-14, 0, 0), 'neck02': (-20, 8, 0), 'neck03': (-22, 16, 0), 'head': (-34, 30, 0), **sym(upperleg01=(-52, 0, 0), lowerleg01=(98, 0, 0), foot=(-46, 0, 0))}; W = feet(Q, hpos(2.3, .1).xy, RZH)
    Q = LB.reach(Q, W, (-5.05, .05, 1.62), (-4.15, .60, .55), (-6.1, -.45, 4.3), 'L', x0=(-40, 10, 0, 10, 0, 0, 0, 0)); Q = LB.facing(Q, W, tuple(POV), roll=float(os.environ.get('RO', 36)), side=float(os.environ.get('SI', -12))); Q = LB.reach(Q, W, (-7.42, -3.02, 4.75), (-7.34, -4.2, 5.0), (-9.9, -3.7, 5.0), 'R', x0=(28, 390, 80, 189, 12, -217, 35, -241), palm=(-1, 0, 0)); Q.update(LB.grip('L', (6, 24, 18), 10)); Q.update(LB.grip('R', (12, 30, 26), 13)); return Q, W
def p_bed():
    Q = {'spine05': (14, 0, 0), 'spine04': (14, 0, 0), 'spine03': (13, 0, 0), 'spine02': (13, 0, 0), 'spine01': (10, 0, 0), 'neck01': (-6, 0, 0), 'neck02': (-14, 4, 0), 'neck03': (-16, 8, 0), 'head': (-34, 14, 0), **sym(upperleg01=(-88, 0, -52), lowerleg01=(150, 0, 0), foot=(20, 0, 0))}; W = LC.frame((2.1, -5.2, 1.55), RM(0, 0, 180.0))
    Q = LB.reach(Q, W, (.98, -2.35, 3.62), (1.22, -1.0, 2.95), (-1.0, -3.6, 5.8), 'L', x0=(-40, 10, 0, 40, 0, 0, 0, 0)); Q = LB.reach(Q, W, (3.02, -2.55, 3.62), (2.74, -1.2, 2.95), (5.0, -3.6, 5.8), 'R', x0=(-40, 10, 0, 40, 0, 0, 0, 0)); Q.update(LB.grip('L', (12, 30, 18), 9, th=(60, 0, 0, 8))); Q.update(LB.grip('R', (10, 26, 20), 11, th=(60, 0, 0, -40))); return Q, W
def p_ceil():
    """its back lies against the ceiling, it came over the wall behind his bed; the head hangs down to him, upside down"""
    Q = {'spine03': (6, 0, 0), 'spine02': (8, 0, 0), 'spine01': (10, 0, 0), 'neck01': (26, 0, 0), 'neck02': (24, 6, 0), 'neck03': (6, 8, 0), 'head': (-76, 12, 0), **sym(upperleg01=(-20, 0, -30), lowerleg01=(70, 0, 0))}; W = LC.frame((1.75, 6.15, 9.75), RM(90, 0, 0))
    Q = LB.reach(Q, W, (4.55, .9, 10.05), (5.6, .1, 10.42), (4.6, 2.6, 7.9), 'L', x0=(-90, 40, 0, 40, 0, 0, 0, 0)); Q = LB.reach(Q, W, (-1.35, .5, 10.05), (-2.3, -.4, 10.42), (-1.3, 2.4, 7.9), 'R', x0=(-90, 40, 0, 40, 0, 0, 0, 0)); Q.update(LB.grip('L', (4, 14, 10), 12)); Q.update(LB.grip('R', (2, 16, 12), 12)); return Q, W
def ceil_keys(P_, W): A = LC.frame((1.75, 6.15, 9.75), RM(0, 0, 0)); B = LC.frame((1.75, 6.15, 9.75), RM(45, 0, 0)); return [(STD, A), (LL.mixp(STD, P_, .5), B), (P_, W)]
def stand_keys(xy, rz): return lambda P_, W: [(STD, feet(STD, xy, rz)), (LL.mixp(STD, P_, .5), LL.LERP(feet(STD, xy, rz), W, .5)), (P_, W)]
LL.LERP = lambda A, B, u: A * (1 - u) + B * u
def noarms(P_): q = {k: v for k, v in P_.items() if not any(w in k for w in ('upperarm', 'lowerarm', 'wrist', 'finger'))}; q.update(sym(upperarm01=(0, -38, 0))); return q      # so the cloth does not catch on the hands
def free_keys(xy, rz): k = stand_keys(xy, rz); return lambda P_, W: k(noarms(P_), W)
want = os.environ.get('LID', 'hall,door,bed,ceil').split(',')
if 'hall' in want: place('hall', p_hall, lambda P_, W: [(P_, W)], train=.25, hold=60)
if 'door' in want: place('door', p_door, stand_keys(hpos(2.9, .15).xy, RZH), train=.3)
if 'bed' in want: place('bed', p_bed, free_keys((2.1, -5.2), 180.0), train=.2)
if 'ceil' in want: place('ceil', p_ceil, ceil_keys, lo=-60, length=6.2, hold=46)
STILL = [0]
def thing(name=None, T=0.0, look=None, k=None, off=(0, 0, 0), **kw):
    """show it in one place, or nowhere. It stands still: nothing is built again as long as nothing changes"""
    name = name if name in LP else None; key = (name, None if look is None else tuple(round(float(v), 4) for v in look), k, tuple(round(float(v), 4) for v in off), tuple(sorted((a_, round(float(b_), 3)) for a_, b_ in kw.items())))
    if STILL[0] == key: return
    STILL[0] = key
    for n, q in LP.items(): [setattr(z_, 'hide_render', n != name) for z_ in q['all']]
    LH.show(name is not None); shut = not (kw.get('open', 0) > .04 or kw.get('part', 0) > .04)
    if shut: [setattr(z_, 'hide_render', True) for z_ in INM]
    if name: M_ = LP[name]['headM'].copy(); M_[:3, 3] += off; [setattr(z_, 'location', off) for z_ in LP[name]['all'][:3]]; bpy.context.view_layer.update(); b = type('B', (), dict(headM=M_)); LH.sit(b, T, look, k or HK, **kw)
# its long hand, that comes from above
LHND = LL.LongHand(-1, LL.lid_mat('lidhand'), max(2, LV_), 'longhand', puff=-.010, nail=NM_); FC_ = D.collections.new('lit_hand'); [(FC_.objects.link(o_), LC_.objects.link(o_)) for o_ in LHND.all]; HON = [None]; import tears as TE; TRS = TE.Tears(N)
CU_ = dict(near=np.array([(9.96, 16.9, 13.0), (11.75, 19.5, 14.8), (8, 12, 10), (13, 16, 12)]), touch=np.array([(11.85, 19.6, 14.9), (13.72, 22.2, 16.7), (10, 16, 12), (16, 22, 16)])); SPR = dict(near=np.array((10.54, -4.56, -9.56, -15.56)), touch=np.array((9.08, -8.9, -13.9, -19.9)))
def hpath(t):
    """how far from his eyes (dist), how high (z), how much the fingers are bent (0 near, 1 touching)"""
    a, b, c = eio(seg(t, .08, .62)), eio(seg(t, .62, 1.22)), eio(seg(t, 1.42, 2.50)); return lerp(lerp(lerp(.94, .90, a), .60, b), .47, c), lerp(lerp(lerp(.92, .22, a), .135, b), -.21, c), b
def hand(on, T=0.0, t=0.0):
    (LHND.show(on) if HON[0] != on else None); HON[0] = on
    if on:
        d_, z_, b = hpath(t); tr = .004 * math.sin(T * 31) * (1 - .5 * b); dn = (-math.sin(math.radians(14)), 0, -math.cos(math.radians(14))); LHND.aim(tuple(POV + Vector((tr, -d_, z_))), k=.062, down=dn, curl=[tuple(q) for q in CU_['near'] * (1 - b) + CU_['touch'] * b], spread=tuple(SPR['near'] * (1 - b) + SPR['touch'] * b), thumb=(8, 10, 8))
        for q in LHND.nail: q.matrix_world = q.matrix_world @ Matrix.Diagonal((.68, .92, .68, 1))
PARK.append(lambda: (thing(None), hand(False), TRS.set(0))); print('thing', list(LP), round(time.time() - t0, 1), flush=True)
