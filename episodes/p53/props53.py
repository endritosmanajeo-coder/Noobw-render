# props53.py - the world of the BIGGEST MONSTER: the night town round the bedroom, his house with a roof that comes off, the giants and their light, stars, a moon that hangs crooked, birds, leaves, paper, Mom's coffee
import bigtown as BT, kevin as KV, machine as MC, townsfolk as TF; MC.OUT = P + '/build/'; from PIL import Image, ImageDraw, ImageFont
PI = math.pi; ROOM = [o_ for o_ in ROOM0 if o_ not in H['front']]; _old = set(D.objects); TWN = BT.build(cars=True); TWO = [o_ for o_ in D.objects if o_ not in _old and o_.type != 'EMPTY']
TW = empty('town', (0, 0, 0)); [setattr(o_, 'parent', TW) for o_ in list(D.objects) if o_ not in _old and o_ is not TW and o_.parent is None and o_.name not in ('bt_sun',) and 'sundisc' not in o_.name]; TOFF = Vector((-23.4, -9.2, -6.6)); TW.location = TOFF; tw = lambda x, y, z=0.0: Vector((x, y, z)) + TOFF
def _kids(e): return [e] + list(e.children_recursive)
_gk = [k for k, q in enumerate(BT.PLAN) if q[0] == 1 and q[1] < 20]; GONE = [q for k, h in TWN['house'].items() if h.get('e') and (k in _gk) for q in _kids(h['e'])]; TWV = [o_ for o_ in TWO if o_ not in GONE]; [setattr(o_, 'hide_render', True) for o_ in GONE]
def town(on=True): [setattr(o_, 'hide_render', not on) for o_ in TWV]
BT.mood(TWN, 'night'); BT.lamps(TWN, 1.0); BT.windows(TWN, .85); TWN['disc'].hide_render = True
# ---- the house: yellow outside round the real bedroom, a roof that can fly
def _house():
    m = TWN['m']; e = empty('hs', (0, 0, 0)); K_ = BT.Kit('hs'); A = BT.on_(K_, BT.T(0, 0, 0)); z0, z1 = -6.6, 10.95; hz = z1 - z0; zc = (z0 + z1) / 2
    for cx, cy, w, d in ((-13.75, -3, .5, 13.6), (8.75, -1, .5, 18.0), (-2.5, -9.75, 23.0, .5), (0, 7.75, 18.0, .5), (-11.2, 3.75, 5.4, .5)): A(BT.cbox(w, d, hz), m['sid_y'], cx, cy, zc)
    A(BT.cbox(23.4, 18.6, 1.0), m['stone'], -2.4, -1, z0 + .5)
    for x in (-4.5, 3.8): A(BT.rbox(4.0, .4, 4.9, .1, 1), m['trim'], x, -10.0, 5.2); A(BT.cbox(3.2, .1, 4.1), m['eyeglass'] if 'eyeglass' in m else m['cglass'], x, -10.22, 5.2); A(BT.cbox(.18, .16, 4.1), m['trim'], x, -10.26, 5.2); A(BT.cbox(3.2, .16, .18), m['trim'], x, -10.26, 5.2); A(BT.rbox(4.4, .8, .3, .06, 1), m['stone'], x, -10.3, 2.6)
    for x in (-8.6, .2): A(BT.rbox(3.2, .4, 3.6, .1, 1), m['trim'], x, -10.0, -1.9); A(BT.cbox(2.5, .1, 2.9), m['cglass'], x, -10.22, -1.9)
    A(BT.rbox(.5, 4.4, 7.3, .1, 1), m['trim'], -14.0, -3, -2.6); A(BT.rbox(.3, 3.4, 6.3, .06, 1), m['blue'], -14.2, -3, -3.0); A(BT.cbox(5.9, 13.9, .5), m['trim'], -11.1, -3, 11.1); K_.make(e)
    r = empty('hr', (0, -1, 10.95)); K_ = BT.Kit('hroof'); A = BT.on_(K_, BT.T(0, 0, 0)); g = 6.4; a = math.atan2(g, 9.2); L_ = math.hypot(g, 9.2) + 1.1
    for q in (-1, 1): A(BT.rbox(20.4, L_, .55, .1, 1), m['roof_noob'], 0, q * (4.6 + .45 * math.cos(a)), g / 2 - .45 * math.sin(a) + .3, rx=-q * a); [A(BT.rbox(.4, L_, .8, .08, 1), m['trim'], s_ * 10.2, q * (4.6 + .45 * math.cos(a)), g / 2 - .45 * math.sin(a) + .22, rx=-q * a) for s_ in (-1, 1)]
    A(BT.rbox(20.6, .7, .5, .15, 2), m['roof_noob'], 0, 0, g + .55); A(BT.cbox(18.2, 18.2, .3), m['wood'] if 'wood' in m else m['trim'], 0, 0, .05)
    for s_ in (-1, 1): A(BT.prism([(-8.9, 0), (8.9, 0), (0, g - .3)], .4, .02, 1, back=True), m['sid_y'], s_ * 9.0, 0, .15, rz=PI / 2)
    A(BT.rbox(2.0, 2.0, 5.0, .1, 1), m['brick_red'], 5.0, 4.2, 5.4); A(BT.rbox(2.4, 2.4, .5, .1, 1), m['stone'], 5.0, 4.2, 8.0); K_.make(r)
    for q in (-1, 1):                                                                     # his orange headphones, like on the house in town
        pass
    return e, r
HS, HR_ = _house(); HSO = [o_ for o_ in _kids(HS) if o_.type == 'MESH']; HRO = [o_ for o_ in _kids(HR_) if o_.type == 'MESH']
def house(on=True, roof=None): [setattr(o_, 'hide_render', not on) for o_ in HSO]; [setattr(o_, 'hide_render', not (on if roof is None else roof)) for o_ in HRO]
def room(on=True): [setattr(o_, 'hide_render', not on) for o_ in ROOM]
CEIL = empty('ceil', (0, 7.4, 10.5)); _cl = [o_ for o_ in H['ceiling'] if o_.parent is None]; bpy.context.view_layer.update()
for o_ in _cl: o_.parent = CEIL; o_.matrix_parent_inverse = CEIL.matrix_world.inverted()
# ---- the giants
K = KV.Mountain('kevin'); G = KV.Mountain('mom', hairs=38000, trees=520, seed=8); HL, HRt = KV.Hand('l'), KV.Hand('r'); HM_ = KV.Hand('l', 'mom'); HM_.o.name = 'kv_handmom'; AL, AR, AM = KV.Arm(), KV.Arm(), KV.Arm('mom')
def _wood_far():
    """cherry trees far away: a carpet of round pink tops"""
    m = D.materials.new('far_cherry'); m.use_nodes = True; nt = m.node_tree; N_, L = nt.nodes.new, nt.links.new; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .9; b.inputs['Specular IOR Level'].default_value = .1; tc = N_('ShaderNodeTexCoord'); v = N_('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 26; L(tc.outputs['Object'], v.inputs['Vector']); r_ = N_('ShaderNodeValToRGB'); e = r_.color_ramp.elements; e[0].position, e[1].position = 0, .62; e[0].color = (*lin('#ffb3d3'), 1); e[1].color = (*lin('#8f2f63'), 1); q = e.new(.34); q.color = (*lin('#e2699f'), 1); L(v.outputs['Distance'], r_.inputs[0]); L(r_.outputs[0], b.inputs['Base Color']); bp = N_('ShaderNodeBump'); bp.invert = True; bp.inputs['Strength'].default_value = .9; bp.inputs['Distance'].default_value = .06; L(v.outputs['Distance'], bp.inputs['Height']); L(bp.outputs[0], b.inputs['Normal']); return m
SKIRT = obj('kv_skirt', sphere_mesh(1., 48), (0, 4, -18), (0, 0, 0), G.g, _wood_far()); SKIRT.scale = (30, 20, 24); G.all.append(SKIRT)
class Glow:
    """three lights that only this giant can see; they grow with him"""
    def __init__(s, objs, nm):
        s.c = D.collections.new(nm); [s.c.objects.link(o_) for o_ in objs]; s.L = []
        for p, e, c, z in (((-38, -46, 48), 52000, (.74, .84, 1.0), 16), ((16, -44, 0), 15000, (1.0, .72, .42), 14), ((36, 26, 44), 60000, (.55, .75, 1.0), 12)):
            o = light('AREA', (0, 0, -9000), 0, c, z, name=nm); o.visible_camera = False; o.light_linking.receiver_collection = s.c; o.light_linking.blocker_collection = s.c; s.L.append((o, Vector(p), e, z))
    def set(s, M, key=1., fill=1., rim=1., side=1):
        k = M.kk; r = M.r.location; t = r + Vector((0, 0, 16)) * k
        for (o, p, e, z), q in zip(s.L, (key, fill, rim)): o.location = r + Vector((p.x * side, p.y, p.z)) * k; o.rotation_euler = (t - o.location).to_track_quat('-Z', 'Y').to_euler(); o.data.energy = e * k * k * q; o.data.size = z * k; o.hide_render = False
    def off(s): [(setattr(o.data, 'energy', 0), setattr(o, 'hide_render', True)) for o, *_ in s.L]
    def link(s, on): [setattr(o.light_linking, 'blocker_collection', s.c if on else None) for o, *_ in s.L]          # on = only the giant throws shadows in this light: prettier, but twice as slow
GLK = Glow([o_ for o_ in K.all if o_.type != 'EMPTY'] + HL.all + HRt.all + AL.all + AR.all, 'gk'); GLG = Glow([o_ for o_ in G.all if o_.type != 'EMPTY'] + HM_.all + AM.all, 'gg')
def HMx(w, f, p, k):
    """a hand: wrist at w, fingers point along f, the inside looks along p"""
    z = Vector(f).normalized(); y = -Vector(p); y = (y - y.dot(z) * z).normalized(); x = y.cross(z); return Matrix.Translation(Vector(w)) @ Matrix((x, y, z)).transposed().to_4x4() @ Matrix.Scale(k, 4)
# ---- sky things
def _dome(n=620):
    r = np.random.default_rng(12); V, F = [], []; k = 0
    while k < n:
        a = r.uniform(-PI, PI); e = r.uniform(.04, 1.50); R_ = 1500; c = Vector((R_ * math.sin(a) * math.cos(e), R_ * math.cos(a) * math.cos(e), R_ * math.sin(e))); s_ = r.choice([1.8, 2.5, 3.4, 5.2], p=[.45, .33, .17, .05]); d = -c.normalized(); x = d.cross(Vector((0, 0, 1))).normalized(); y = x.cross(d); i = len(V); V += [c + x * s_, c + y * s_, c - x * s_, c - y * s_]; F.append((i, i + 1, i + 2, i + 3)); k += 1
    me = D.meshes.new('stars'); me.from_pydata([tuple(v) for v in V], [], F); me.materials.append(MC.glow_mat('stm', Image.new('RGB', (8, 8), '#fff3d6'), 1.6)); o = D.objects.new('stars', me); bpy.context.scene.collection.objects.link(o); o.visible_shadow = o.visible_diffuse = False; return o
STARS = _dome()
MOON = empty('moon', (0, -9000, 0)); _n = 44; _ao = np.linspace(math.radians(58), math.radians(302), _n); _c0 = .60; _tp = np.array([math.cos(_ao[0]), math.sin(_ao[0])]); _ri = math.hypot(_tp[0] - _c0, _tp[1]); _a0 = math.atan2(_tp[1], _tp[0] - _c0); _ai = np.linspace(_a0, 2 * PI - _a0, _n)
_mm = MC.glow_mat('moonm', Image.new('RGB', (8, 8), '#ffe9a6'), 1.9); _V = [(math.cos(a), y_, math.sin(a)) for y_ in (-.09, .09) for a in _ao] + [(_c0 + _ri * math.cos(a), y_, _ri * math.sin(a)) for y_ in (-.09, .09) for a in _ai]; _F = []
for i_ in range(_n - 1): a_, b_, c_, d_ = i_, _n + i_, 2 * _n + i_, 3 * _n + i_; _F += [(a_, c_, c_ + 1, a_ + 1), (b_, b_ + 1, d_ + 1, d_), (a_, a_ + 1, b_ + 1, b_), (c_, d_, d_ + 1, c_ + 1)]
_me = D.meshes.new('moonp'); _me.from_pydata(_V, [], _F); _uv = _me.uv_layers.new(name='UVMap'); _me.materials.append(_mm); _pl = D.objects.new('moonp', _me); bpy.context.scene.collection.objects.link(_pl); _pl.parent = MOON; MOONL = light('POINT', (0, 0, 0), 0, (1.0, .92, .66), 6., name='moonl'); MOONL.visible_camera = False
class Bits:
    """many small flat things in the wind: leaves, paper, feathers. pos(T, i) comes from a start box, a speed and some wobble"""
    def __init__(s, name, n, cols, size, seed):
        r = np.random.default_rng(seed); s.o = []; ms = [mat(c, .7) for c in cols]
        for i in range(n):
            me = D.meshes.new(name); w, h = size; me.from_pydata([(-w, -h, 0), (w, -h, 0), (w * 1.05, 0, .25 * h), (w, h, 0), (-w, h, 0), (-w * 1.05, 0, .25 * h)], [], [(0, 1, 2, 5), (5, 2, 3, 4)]); me.materials.append(ms[i % len(ms)]); o = D.objects.new(name, me); bpy.context.scene.collection.objects.link(o); s.o.append((o, r.random(8), Vector(r.normal(0, 1, 3)).normalized()))
        s.park()
    def set(s, T, box, vel, life=1.2, spin=9., wob=.8, k=1.0):
        """box = ((x0, y0, z0), (x1, y1, z1)) where they start"""
        a, b_ = Vector(box[0]), Vector(box[1])
        for o, q, ax in s.o: u = (T / life + q[0]) % 1.; p = Vector([lerp(a[i], b_[i], q[1 + i]) for i in range(3)]) + Vector(vel) * u * life * (.7 + .6 * q[4]); p += Vector((math.sin(T * 7 + q[5] * 6), 0, math.cos(T * 6 + q[6] * 6))) * wob * k; o.location = p; o.rotation_euler = Matrix.Rotation(T * spin * (.5 + q[7]) + q[5] * 6, 3, ax).to_euler(); o.scale = (k,) * 3
    def park(s): [setattr(o, 'location', (0, -9000, 0)) for o, *_ in s.o]
LEAF = Bits('leaf', 70, ('#6fbf4a', '#3d8f4c', '#e08a2e', '#d8b13a'), (.16, .28), 3); PAPR = Bits('paper', 34, ('#fff6e0', '#ffe28a', '#bfe3ff', '#ffc4d8'), (.34, .46), 4)
class Birds:
    def __init__(s, n=46, seed=2):
        s.n = n; s.q = np.random.default_rng(seed).random((n, 6)); me = D.meshes.new('birds'); me.from_pydata([(0, 0, 0)] * (6 * n), [], [t for i in range(n) for t in ((6 * i, 6 * i + 1, 6 * i + 2), (6 * i, 6 * i + 3, 6 * i + 1), (6 * i + 4, 6 * i, 6 * i + 5))]); me.materials.append(mat('#ffffff', .6, emit=.8)); s.o = D.objects.new('birds', me); bpy.context.scene.collection.objects.link(s.o); s.o.location = (0, -9000, 0)
    def set(s, t, c, k=1.0, sp=1.0, size=.55):
        """t = seconds since they flew up from the point c"""
        V = []
        for q in s.q: a = q[0] * 2 * PI; r = (4 + 16 * q[1] + 26 * sp * t * (.6 + .8 * q[2])) * k; p = Vector((r * math.cos(a), r * math.sin(a) * .5, (6 * q[3] + (22 * t - 3 * t * t) * (.5 + .9 * q[4])) * k)); fl = .9 * math.sin(t * 26 + q[5] * 6); d = Vector((math.cos(a), .5 * math.sin(a), .35)).normalized(); sd = d.cross(Vector((0, 0, 1))).normalized(); w = 2.0 * k * size; up = Vector((0, 0, 1)); V += [p, p + d * 1.3 * w, p + sd * 1.5 * w + up * fl * w + d * .2 * w, p - sd * 1.5 * w + up * fl * w + d * .2 * w, p - d * 1.1 * w + sd * .35 * w, p - d * 1.1 * w - sd * .35 * w]
        s.o.location = c; s.o.data.vertices.foreach_set('co', np.array([v[:] for v in V], np.float32).ravel()); s.o.data.update()
    def park(s): s.o.location = (0, -9000, 0)
BIRD = Birds()
# ---- Mom's coffee
MUG = empty('mug', (0, -9000, 0)); _cm = mat('#fff3df', .35); loft('mg', [(0, .30, .30, 0), (.06, .34, .34, 0), (.62, .36, .36, 0), (.70, .37, .37, 0)], _cm, MUG, n=30, e=2.0, ink=.016, close=(True, False)); obj('mgc', cyl_mesh(.325, .02, 30, 0), (0, 0, .58), (0, 0, 0), MUG, mat('#4a2413', .15)); _tp = [(.34 + .24 * math.sin(a), 0, .36 - .20 * math.cos(a)) for a in np.linspace(.25, PI - .25, 12)]; TF.tube('mgh', _tp, .055, _cm, MUG, ink=.012)
_hp = [(.0, .16), (.10, .24), (.19, .20), (.21, .10), (.13, -.02), (0, -.15), (-.13, -.02), (-.21, .10), (-.19, .20), (-.10, .24)]; _ht = TF.plate('mgp', _hp, 0, mat('#e5383b', .5), MUG, ink=0, th=.02); _ht.location = (0, -.365, .33)
STM = [loft('steam', [(z_, .05 + .05 * math.sin(z_ * 3), .05 + .05 * math.sin(z_ * 3), .10 * math.sin(z_ * 7 + i)) for z_ in np.linspace(0, .9, 14)], mat('#ffffff', .9, alpha=.28), MUG, loc=(.12 * (i * 2 - 1), 0, .66), n=10, e=2, ink=0) for i in (0, 1)]
def slink(on): GLK.link(on); GLG.link(on)
def park53(): slink(False); K.park(); G.park(); [h.park() for h in (HL, HRt, HM_)]; [a.park() for a in (AL, AR, AM)]; GLK.off(); GLG.off(); LEAF.park(); PAPR.park(); BIRD.park(); MUG.location = (0, -9000, 0); MOON.location = (0, -9000, 0); MOONL.data.energy = 0; town(False); house(False); room(True); STARS.hide_render = True; CEIL.location = (0, 7.4, 10.5); CEIL.rotation_euler = (0, 0, 0); HR_.location = (0, -1, 10.95); HR_.rotation_euler = (0, 0, 0)
