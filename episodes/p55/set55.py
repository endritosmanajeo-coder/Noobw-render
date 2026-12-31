# ---- the bedroom at night
[setattr(o_, 'visible_camera', False) for o_ in H['front']]; HALL_E = H['hall'].data.energy; LMP = [(k, H[k], H[k].data.energy) for k in ('lamp', 'moon', 'fill', 'glow')]
def mood(k=.35, **kw): [setattr(o_.data, 'energy', e_ * kw.get(n, k)) for n, o_, e_ in LMP]
def door(deg): H['door'].rotation_euler = (0, 0, math.radians(deg)); H['hall'].data.energy = HALL_E * clamp(deg / 25)
def lamp_to(L_, p, to, e, size=None): L_.location = p; L_.rotation_euler = (Vector(to) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); L_.data.energy = e; size and setattr(L_.data, 'size', size)
KL, RL, BL_ = [light('AREA', (0, -900, 0), 0, c_, s_, name=n_) for n_, c_, s_ in (('nine_key', (.66, .80, 1.0), 2.0), ('nine_rim', (.45, .62, 1.0), 3.0), ('nine_low', (1.0, .62, .34), 2.0))]; [setattr(q_, 'visible_camera', False) for q_ in (KL, RL, BL_)]
def show_front(on): [setattr(o, 'visible_camera', on) for o in H['front']]
def park():
    for ch in (N, MO): ch.root.matrix_parent_inverse = Matrix(); ch.root.location = (0, -900, 0); ch.free(); [setattr(q_.o, 'hide_render', False) for d_ in (ch.arm, ch.slv) for q_ in d_.values()]
    RG.off(); FACEL.data.color = (.62, .74, 1.0); mood(); door(0); BL.set([], T=0.0); TRK.clear(); FACEL.data.energy = WARM.data.energy = EYE.data.energy = KL.data.energy = RL.data.energy = BL_.data.energy = 0; show_front(False)
def nsleep(T, v=None, x=2.0, off=.72):
    """in his bed, only the head looks out"""
    br = .03 * math.sin(T * 2.2); BL.set([(x, 1.52 + br, .95)], edge=4.35, T=T); q = {**B0, **dict(aL=.9, aR=.9, eL=1.5, eR=1.5, tilt=.0, up=-.10 + .02 * math.sin(T * 2.2), yaw=.0, x=x, y=5.05), **(v or {})}; q['z'] = BL.edge_z(x) + off + br * .4 - N.s * (4 + .62 * N.spec.get('head', 1.14)); N.T = T; N.pose(q, T); N.fc.draw(q, T); [setattr(N.arm[s_].o, 'hide_render', True) for s_ in 'LR']; [setattr(N.slv[s_].o, 'hide_render', True) for s_ in 'LR' if s_ in N.slv]
def nsit(T, v, x=2.0, y=2.5, z=1.52):
    """he sits on his bed, legs in front of him"""
    [setattr(q_.o, 'hide_render', False) for d_ in (N.arm, N.slv) for q_ in d_.values()]; q = {**B0, **dict(lL=1.50, lR=1.50, kL=.12, kR=.12, aL=.75, aR=.75, eL=.9, eR=.9, x=x, y=y, z=z), **v}; N.T = T; N.pose(q, T); N.fc.draw(q, T); return q
# ---- the world under the bed (bigger inside than outside)
import bedroom as BD; UX = 100.0; UB_ = empty('ub', (UX, 0, 0)); MT = H['mats']; _k = BD.Kit('ub_floor'); _q = lambda x, y: (y / 17, x / 17); _k.add(BD.flat([(-17, -20, 0), (17, -20, 0), (17, 17, 0), (-17, 17, 0)], [_q(-17, -20), _q(17, -20), _q(17, 17), _q(-17, 17)]), MT['floor']); _o = _k.make(); _o.parent = UB_; UBA = [_o]
def ub_box(w, d, h, at, m, rot=(0, 0, 0), name='ub_box'): k = BD.Kit(name); k.add(BD.cbox(w, d, h), m); o = k.make(); o.parent = UB_; o.location = at; o.rotation_euler = rot; UBA.append(o); return o
_r = np.random.default_rng(4)
for i_ in range(11): ub_box(24, 1.55, .34, (0, -10.5 + 2.55 * i_, 6.55 + .05 * _r.normal()), MT['wood'], (0, .006 * _r.normal(), .008 * _r.normal()), 'ub_slat')
_mm = mat('#2b2f45', .95); ub_box(26, 40, .3, (0, 0, 7.15), _mm, name='ub_mattress')
for sx_ in (-1, 1): ub_box(.7, 34, 3.6, (11.6 * sx_, 0, 5.1), MT['oak'], name='ub_side')
ub_box(1.9, 1.9, 7, (-11.4, 9, 3.4), MT['oak'], name='ub_leg'); ub_box(1.9, 1.9, 7, (11.4, 9, 3.4), MT['oak'], name='ub_leg'); ub_box(26, .5, 9, (0, 16.5, 4), mat('#0b0d16', 1.0), name='ub_back')
_ts = D.objects['bd_floor_things'].copy(); bpy.context.scene.collection.objects.link(_ts); _ts.parent = UB_; _ts.matrix_parent_inverse = Matrix.Identity(4); _ts.scale = (2.1,) * 3; _ts.location = (-1.5, 11.5, 0); _ts.rotation_euler = (0, 0, .35); UBA.append(_ts)
# every night one more scratch in the wood: IIII crossed out, over and over
_tm = mat('#caa877', .8); _V, _F = [], []
def _scr(x, y, a, L, w=.055):
    d = np.array((math.cos(a), math.sin(a))); n = np.array((-d[1], d[0])); b = len(_V); [_V.append((*(np.array((x, y)) + d * L * u + n * w * v * (1 - .5 * abs(u)) + n * .05 * math.sin(u * 3 + x * 7)), .012)) for u in (-.5, -.2, .1, .5) for v in (-1, 1)]; _F.extend([(b + 2 * j, b + 2 * j + 1, b + 2 * j + 3, b + 2 * j + 2) for j in range(3)])
for gx_ in range(7):
    for gy_ in range(9):
        if gx_ == 6 and gy_ > 5: continue
        x0_, y0_ = -9.6 + 1.0 * gx_ * .92 + .1 * _r.normal(), -5.2 + 1.45 * gy_ + .1 * _r.normal(); [_scr(x0_ + .16 * j_, y0_, PI / 2 + .08 * _r.normal(), .95 + .1 * _r.normal()) for j_ in range(4)]; _scr(x0_ + .24, y0_, .75, .98)
_me = D.meshes.new('ub_tally'); _me.from_pydata([tuple(map(float, v)) for v in _V], [], _F); _me.materials.append(_tm); _o = D.objects.new('ub_tally', _me); bpy.context.scene.collection.objects.link(_o); _o.parent = UB_; UBA.append(_o)
# the rows: finger bones and small bones, all in line, one place is empty
ROWK = [k_ for q_ in BM.BN.PHAL for k_ in q_[:2]] + ['2mc', '4mc', '1mc', 'scaphoid', 'hamate', 'capitate', 'lunate']; ROWS = []; ROWM = []; NCOL, NROW = 15, 12
def row_place(c, r): return np.array((UX - 3.9 + .56 * c + .10 * (r % 2), -8.9 + .98 * r, .08))
for r_ in range(NROW):
    for c_ in range(NCOL):
        if r_ == 0 and c_ >= 8: continue                                                 # the front row is not finished
        k_ = ROWK[(r_ * 3 + (c_ * (r_ % 3 + 1))) % 11] if r_ % 4 else ROWK[(r_ + 3) % 11]; o_ = NINE.pt.mesh(k_); p_ = BM.BN.parts() if False else None; o_ = D.objects.new('row', o_); bpy.context.scene.collection.objects.link(o_); ROWS.append(o_); _V_ = NINE.pt.P[k_]['V']; ln_ = _V_[:, 2].max() - _V_[:, 2].min(); mid_ = .5 * (_V_.max(0) + _V_.min(0)); kk_ = min(1.45, .74 / ln_) if ln_ > .3 else 1.45; M_ = T_(*row_place(c_, r_)) @ R_('z', .05 * _r.normal()) @ R_('x', PI / 2) @ R_('z', _r.uniform(0, 6)) @ S_(kk_) @ T_(*(-mid_)); ROWM.append(M_); o_.matrix_world = Matrix(M_.tolist()); UBA.append(o_)
def UB(on): [setattr(o_, 'hide_render', not on) for o_ in UBA]
UB(False)
# ---- his foot (bare, five toes) and the bone in Mom's hair
def mk(T, v): q = {**B0, **v}; MO.T = T; MO.pose(q, T); MO.fc.draw(q, T); return q
SKN = N.arm['L'].o.data.materials[0] if len(N.arm['L'].o.data.materials) else mat('#f2b98e', .55); FOOT = empty('foot', (0, -900, 0)); _fs = mat('#f3b88f', .55); _py = mat('#e9a51f', .7); _pw = mat('#fff1c9', .7)
rbox('ft_cuff', .52, .52, .55, 1.9, .16, _py, FOOT, e=5, ink=.018); rbox('ft_ankle', .34, .34, -.10, .62, .14, _fs, FOOT, e=5, ink=.014); rbox('ft_sole', .43, .78, -.48, .10, .22, _fs, FOOT, loc=(0, -.36, 0), e=5, ink=.018)
TOES = []
for i_, (x_, r_, y_) in enumerate(((-.31, .185, -1.12), (-.12, .15, -1.17), (.05, .135, -1.15), (.20, .12, -1.09), (.33, .105, -1.00))):
    e_ = empty('toe', (x_, y_ + .16, -.20), FOOT); o_ = obj('ft_toe', sphere_mesh(1, 24), (0, -.14, 0), (0, 0, 0), e_, _fs, scale=(r_, r_ * 1.25, r_)); add_ink(o_, .012); obj('ft_nail', sphere_mesh(1, 14), (0, -.14 - r_ * .75, r_ * .62), (.7, 0, 0), e_, mat('#ffd9c2', .3), scale=(r_ * .55, r_ * .55, r_ * .16)); TOES.append(e_)
for a_, z_ in ((.4, 1.2), (2.2, 1.45), (4.0, 1.1), (5.3, 1.5)): obj('ft_star', sphere_mesh(1, 10), (.53 * math.sin(a_), -.53 * math.cos(a_), z_), (0, 0, 0), FOOT, _pw, scale=(.09, .09, .09))
def foot(at, rot=(0, 0, 0), k=1.0, T=0.0, wig=.15): FOOT.location = at; FOOT.rotation_euler = rot; FOOT.scale = (k,) * 3; [setattr(e, 'rotation_euler', (wig * math.sin(T * 5 - i * .7), 0, 0)) for i, e in enumerate(TOES)]
ROL = [D.objects[f'mom_rp{x_}'] for x_ in ('.001', '.003', '.004')]; HB = []
for i_, rl_ in enumerate(ROL[:2]):                                                         # the pink sticks in two of her curlers can become bones
    bb_ = [Vector(c) for c in rl_.bound_box]; c_ = sum(bb_, Vector()) / 8; dm_ = [max(b[j] for b in bb_) - min(b[j] for b in bb_) for j in range(3)]; ax_ = int(np.argmax(dm_)); k_ = '3mc' if i_ == 0 else '2mc'; V_ = NINE.pt.P[k_]['V']; L_ = V_[:, 2].max() - V_[:, 2].min(); o_ = D.objects.new(f'hair_bone{i_}', NINE.pt.mesh(k_)); bpy.context.scene.collection.objects.link(o_); o_.parent = rl_; o_.matrix_parent_inverse = Matrix.Identity(4); rot_ = (R_('y', PI / 2), R_('x', PI / 2), np.eye(4))[ax_]; kk_ = dm_[ax_] * 1.42 / L_; o_.matrix_basis = Matrix((T_(*c_) @ rot_ @ S_(kk_ * 1.25, kk_ * 1.25, kk_) @ T_(*(-.5 * (V_.max(0) + V_.min(0))))).tolist()); HB.append((rl_, o_)); print('curler', i_, dm_, ax_)
def hairbones(a, b):
    """is there a bone in curler one / two?"""
    for on, (rl, o) in zip((a, b), HB): o.hide_render = not on; [setattr(rl, 'display_type', 'TEXTURED')]; rl.data.materials[0] = HBM[1] if on else HBM[0]
HBM = [ROL[0].data.materials[0], None]; _hid = D.materials.new('hidden'); _hid.use_nodes = True; _hid.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = 0; HBM[1] = _hid
PICKB = D.objects.new('pick_bone', NINE.pt.mesh('2mc')); bpy.context.scene.collection.objects.link(PICKB); PICKB.location = (0, -900, 0)
_park0 = park
def park(): _park0(); FOOT.location = (0, -900, 0); UB(False); NINE.show(True); hairbones(True, False); PICKB.location = (0, -900, 0); D.objects['ub_tally'].hide_render = True; WARM.data.color = (1.0, .72, .40); FACEL.data.size = 3.0
