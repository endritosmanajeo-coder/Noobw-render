# ---- the bedroom at night
PARK = []
[setattr(o_, 'visible_camera', False) for o_ in H['front']]; HALL_E = H['hall'].data.energy; LMP = [(k, H[k], H[k].data.energy) for k in ('lamp', 'moon', 'fill', 'glow')]
def mood(k=.35, **kw): [setattr(o_.data, 'energy', e_ * kw.get(n, k)) for n, o_, e_ in LMP]
def door(deg): H['door'].rotation_euler = (0, 0, math.radians(deg)); H['hall'].data.energy = HALL_E * clamp(deg / 25)
def lamp_to(L_, p, to, e, size=None): L_.location = p; L_.rotation_euler = (Vector(to) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); L_.data.energy = e; size and setattr(L_.data, 'size', size)
KL, RL, BL_ = [light('AREA', (0, -900, 0), 0, c_, s_, name=n_) for n_, c_, s_ in (('nine_key', (.66, .80, 1.0), 2.0), ('nine_rim', (.45, .62, 1.0), 3.0), ('nine_low', (1.0, .62, .34), 2.0))]; [setattr(q_, 'visible_camera', False) for q_ in (KL, RL, BL_)]
def show_front(on): [setattr(o, 'visible_camera', on) for o in H['front']]
def park():
    for ch in (N, MO): ch.root.matrix_parent_inverse = Matrix(); ch.root.location = (0, -900, 0); ch.free(); [setattr(q_.o, 'hide_render', False) for d_ in (ch.arm, ch.slv) for q_ in d_.values()]
    RG.off(); FACEL.data.color = (.62, .74, 1.0); mood(); door(0); BL.set([], T=0.0); [f_() for f_ in PARK]; TRK.clear(); FACEL.data.energy = WARM.data.energy = EYE.data.energy = KL.data.energy = RL.data.energy = BL_.data.energy = 0; show_front(False)
def nsleep(T, v=None, x=2.0, off=.72):
    """in his bed, only the head looks out"""
    br = .03 * math.sin(T * 2.2); BL.set([(x, 1.52 + br, .95)], edge=4.35, T=T); q = {**B0, **dict(aL=.9, aR=.9, eL=1.5, eR=1.5, tilt=.0, up=-.10 + .02 * math.sin(T * 2.2), yaw=.0, x=x, y=5.05), **(v or {})}; q['z'] = BL.edge_z(x) + off + br * .4 - N.s * (4 + .62 * N.spec.get('head', 1.14)); N.T = T; N.pose(q, T); N.fc.draw(q, T); [setattr(N.arm[s_].o, 'hide_render', True) for s_ in 'LR']; [setattr(N.slv[s_].o, 'hide_render', True) for s_ in 'LR' if s_ in N.slv]
def nsit(T, v, x=2.0, y=2.5, z=1.52):
    """he sits on his bed, legs in front of him"""
    [setattr(q_.o, 'hide_render', False) for d_ in (N.arm, N.slv) for q_ in d_.values()]; q = {**B0, **dict(lL=1.50, lR=1.50, kL=.12, kR=.12, aL=.75, aR=.75, eL=.9, eR=.9, x=x, y=y, z=z), **v}; N.T = T; N.pose(q, T); N.fc.draw(q, T); return q
# ---- the window without its bars, the cosy lights are out
_w = D.objects['bd_window']; _bm = bmesh.new(); _bm.from_mesh(_w.data); _isb = lambda f: (lambda c, e: .60 < c.y < 4.40 and 3.80 < c.z < 8.22 and c.x > 7.9 and (abs(c.y - 2.5) < .12 or abs(c.z - 5.2) < .10 or abs(c.z - 6.8) < .10) and e < 5)(_w.matrix_world @ f.calc_center_median(), max(e_.calc_length() for e_ in f.edges)); bmesh.ops.delete(_bm, geom=[f for f in _bm.faces if _isb(f)], context='FACES'); _bm.to_mesh(_w.data); _bm.free()
for n_, e_ in (('bulb', .10), ('glowstar', .10)):
    m_ = D.materials.get('bd_' + n_) or D.materials.get(n_)
    if m_: m_.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = e_
# ---- the town at night, the house with real holes for door and window
import bigtown as BT; ROOM = [o_ for o_ in ROOM0 if o_ not in H['front']]; _old = set(D.objects); TWN = BT.build(cars=True); TWO = [o_ for o_ in D.objects if o_ not in _old and o_.type != 'EMPTY']
TW = empty('town', (0, 0, 0)); [setattr(o_, 'parent', TW) for o_ in list(D.objects) if o_ not in _old and o_ is not TW and o_.parent is None and o_.name not in ('bt_sun',) and 'sundisc' not in o_.name]; TOFF = Vector((-23.4, -9.2, -6.6)); TW.location = TOFF
def _kids(e): return [e] + list(e.children_recursive)
_gk = [k for k, q in enumerate(BT.PLAN) if q[0] == 1 and q[1] < 20]; GONE = [q for k, h in TWN['house'].items() if h.get('e') and (k in _gk) for q in _kids(h['e'])]; TWV = [o_ for o_ in TWO if o_ not in GONE]; [setattr(o_, 'hide_render', True) for o_ in GONE]
def town(on=True): [setattr(o_, 'hide_render', not on) for o_ in TWV]
BT.mood(TWN, 'night'); BT.lamps(TWN, 1.0); BT.windows(TWN, .85); TWN['disc'].hide_render = True
def _house():
    m = TWN['m']; e = empty('hs', (0, 0, 0)); K_ = BT.Kit('hs'); A = BT.on_(K_, BT.T(0, 0, 0)); z0, z1 = -6.6, 10.95; hz = z1 - z0; zc = (z0 + z1) / 2; Y = m['sid_y']
    def wx(x0, x1, za, zb, y=-9.75): A(BT.cbox(x1 - x0, .5, zb - za), Y, (x0 + x1) / 2, y, (za + zb) / 2)          # a piece of the front wall
    def wy(y0, y1, za, zb, x=8.75): A(BT.cbox(.5, y1 - y0, zb - za), Y, x, (y0 + y1) / 2, (za + zb) / 2)            # a piece of the right wall
    wx(-14, -10.5, z0, z1); wx(-6.7, -1.25, z0, z1); wx(1.65, 9, z0, z1); wx(-10.5, -6.7, .2, z1); wx(-1.25, 1.65, z0, -3.4); wx(-1.25, 1.65, -.4, z1)          # holes: front door, living room window
    wy(-10, .5, z0, z1); wy(4.5, 8, z0, z1); wy(.5, 4.5, z0, 3.55); wy(.5, 4.5, 8.45, z1)                                                                          # hole: his window
    for cx, cy, w, d in ((-13.75, -3, .5, 13.6), (0, 7.75, 18.0, .5), (-11.2, 3.75, 5.4, .5)): A(BT.cbox(w, d, hz), Y, cx, cy, zc)
    A(BT.cbox(23.4, .5, .9), m['stone'], -2.4, -10.0, z0 + .45); A(BT.cbox(.5, 18, .9), m['stone'], 9.0, -1, z0 + .45)
    for x in (-4.5, 3.8): A(BT.rbox(4.0, .4, 4.9, .1, 1), m['trim'], x, -10.0, 5.2); A(BT.cbox(3.2, .1, 4.1), m['cglass'], x, -10.22, 5.2); A(BT.cbox(.18, .16, 4.1), m['trim'], x, -10.26, 5.2); A(BT.cbox(3.2, .16, .18), m['trim'], x, -10.26, 5.2); A(BT.rbox(4.4, .8, .3, .06, 1), m['stone'], x, -10.3, 2.6)
    for sx in (-1.25, 1.65): A(BT.rbox(.35, .6, 3.6, .06, 1), m['trim'], sx, -9.95, -1.9)
    for sz in (-3.5, -.3): A(BT.rbox(3.6, .6, .35, .06, 1), m['trim'], .2, -9.95, sz)
    A(BT.cbox(.14, .2, 3.0), m['trim'], .2, -9.9, -1.9)
    for sx in (-10.5, -6.7): A(BT.rbox(.4, .7, 6.9, .06, 1), m['trim'], sx, -9.95, -3.2)
    A(BT.rbox(4.4, .7, .45, .06, 1), m['trim'], -8.6, -9.95, .35); A(BT.rbox(4.6, 2.4, .35, .08, 1), m['stone'], -8.6, -11.2, z0 + .2)
    for sy in (.45, 4.55): A(BT.rbox(.6, .3, 5.2, .06, 1), m['trim'], 9.05, sy, 6.0)
    for sz in (3.45, 8.55): A(BT.rbox(.7, 4.6, .3, .06, 1), m['trim'], 9.05, 2.5, sz)
    [A(BT.rbox(.62, .62, hz, .06, 1), m['trim'], cx, cy, zc) for cx, cy in ((8.86, -9.86), (8.86, 7.86), (-13.86, -9.86))]
    A(BT.cbox(5.9, 13.9, .5), m['trim'], -11.1, -3, 11.1); K_.make(e); K2 = BT.Kit('hs_door'); B_ = BT.on_(K2, BT.T(0, 0, 0)); B_(BT.rbox(3.4, .28, 6.3, .06, 1), m['blue'], 1.7, 0, 3.15); d = empty('front_door', (-10.3, -9.7, -6.4)); K2.make(d); d.parent = e
    r = empty('hr', (0, -1, 10.95)); K_ = BT.Kit('hroof'); A = BT.on_(K_, BT.T(0, 0, 0)); g = 6.4; a = math.atan2(g, 9.2); L_ = math.hypot(g, 9.2) + 1.1
    for q in (-1, 1): A(BT.rbox(20.4, L_, .55, .1, 1), m['roof_noob'], 0, q * (4.6 + .45 * math.cos(a)), g / 2 - .45 * math.sin(a) + .3, rx=-q * a); [A(BT.rbox(.4, L_, .8, .08, 1), m['trim'], s_ * 10.2, q * (4.6 + .45 * math.cos(a)), g / 2 - .45 * math.sin(a) + .22, rx=-q * a) for s_ in (-1, 1)]
    A(BT.rbox(20.6, .7, .5, .15, 2), m['roof_noob'], 0, 0, g + .55); A(BT.cbox(18.2, 18.2, .3), m['trim'], 0, 0, .05)
    for s_ in (-1, 1): A(BT.prism([(-8.9, 0), (8.9, 0), (0, g - .3)], .4, .02, 1, back=True), m['sid_y'], s_ * 9.0, 0, .15, rz=PI / 2)
    A(BT.rbox(2.0, 2.0, 5.0, .1, 1), m['brick_red'], 5.0, 4.2, 5.4); A(BT.rbox(2.4, 2.4, .5, .1, 1), m['stone'], 5.0, 4.2, 8.0); K_.make(r); return e, r, d
HS_, HR_, HDOOR = _house(); HSO = [o_ for o_ in _kids(HS_) if o_.type == 'MESH']; HRO = [o_ for o_ in _kids(HR_) if o_.type == 'MESH']
def house(on=True, roof=None): [setattr(o_, 'hide_render', not on) for o_ in HSO]; [setattr(o_, 'hide_render', not (on if roof is None else roof)) for o_ in HRO]
def room(on=True): [setattr(o_, 'hide_render', not on) for o_ in ROOM]
PARK.append(lambda: (town(False), house(False), room(True)))
