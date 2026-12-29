# NEW YEAR'S EVE (p51, 29 Dec 2026). Monsters are only allowed out at midnight. He counts down... and the whole family counts with him.
#   python3 shots.py stills [i,j] | render a b | list | none      env: PCT, SPP, FR=.15,.5,.85
import sys, time; sys.path[:0] = ['/home/claude/bl', '/home/claude/p29', '/home/claude/p51']
from family import *; import soundfile as sf
P = '/home/claude/p51'; MODE = sys.argv[1] if len(sys.argv) > 1 else 'stills'; TL = json.load(open(P + '/build/timeline.json')); CUT, LN = TL['cuts'], TL['lines']; END = TL['end']; INDOOR = True; VL = json.load(open(P + '/build/voices.json'))['lines']
_s = open('/home/claude/p29/shots.py').read(); W_, H_ = 720, 1280; t0 = time.time(); SC = reset_scene((W_, H_), int(os.environ.get('SPP', 4))); exec(_s[_s.index("SC.render.resolution_percentage"):_s.index("import bedroom; H = ")]); SC.cycles.max_bounces = 4
import bedroom, monstermom as MMO, gadgets as GA, newkid as NK, face3d as F3; H = bedroom.build(); N = NK.make_kid(2, 'w'); MO = make_mom(); F3.upgrade(MO); TM = Monster(1.55); BL = Blanket(); GH = MMO.GiantHead(2.55); PHN = GA.Phone(.60)
DA = make_dad(); F3.upgrade(DA); exec(open('/home/claude/p51/props51.py').read())
def bestie_screen():
    from PIL import Image, ImageDraw, ImageFont
    W, Hh = 720, 1520; im = Image.new('RGB', (W, Hh)); d = ImageDraw.Draw(im); [d.rectangle((0, y, W, y + 1), fill=(120 - y // 24, 70 + y // 40, 180 - y // 40)) for y in range(Hh)]; F = lambda z: ImageFont.truetype('/root/.fonts/LuckiestGuy-Regular.ttf', z)
    d.ellipse((150, 230, 570, 650), fill='#d9c8ff'); d.ellipse((235, 262, 485, 640), fill='#d8d2c4'); d.ellipse((250, 330, 470, 620), fill='#9fdc93')
    for x in (285, 435): d.ellipse((x - 46, 385, x + 46, 477), fill='#17131f'); d.ellipse((x - 14, 410, x + 14, 446), fill='#fff6c8')
    d.rounded_rectangle((290, 520, 430, 590), 30, fill='#17131f'); [d.polygon([(300 + 20 * i, 520), (318 + 20 * i, 520), (309 + 20 * i, 556)], fill='#fffaf0') for i in range(6)]
    for x, y in ((250, 262), (360, 232), (470, 262)): d.rounded_rectangle((x - 58, y - 34, x + 58, y + 34), 30, fill='#35c6c0', outline='#17131f', width=6)
    d.text((W // 2, 770), 'BESTIE', font=F(150), fill='white', anchor='mm'); d.text((W // 2, 900), '3:07 AM', font=F(74), fill='#e9ddff', anchor='mm'); d.ellipse((130, 1140, 330, 1340), fill='#e5484d'); d.ellipse((390, 1140, 590, 1340), fill='#4cd37a'); return im
for o_ in PHN.e.children_recursive:
    for sl in o_.material_slots:
        if sl.material and sl.material.use_nodes:
            for nd in sl.material.node_tree.nodes:
                if nd.type == 'TEX_IMAGE': im_ = bestie_screen(); im_.save(P + '/build/screen.png'); nd.image = bpy.data.images.load(P + '/build/screen.png', check_existing=False); print('screen changed on', o_.name)
SPK = {k: D.objects[f'w_w{k}'] for k in (1, 2, 3)}                                       # the three spikes of the W
sub = TM.o['head'].modifiers.new('sm', 'SUBSURF'); sub.levels = 1; sub.render_levels = 1; TM.o['head'].modifiers.move(len(TM.o['head'].modifiers) - 1, 0); [setattr(p_, 'use_smooth', True) for p_ in TM.o['head'].data.polygons]
HANDS = []
for sd in 'LR': o = D.objects.new('tm_grip' + sd, TM.o['hand.' + sd].data); bpy.context.scene.collection.objects.link(o); o.rotation_mode = 'XYZ'; HANDS.append(o)
# ---- small things for the second look: a plaster on his head, a night cap for later, eyes under the bed, the sound waves of her voice
PLA = empty('plaster', (0, -900, 0)); pm = mat('#f2b48a', .6); [rbox('pl', .26, .035, -.075, .075, .03, pm, PLA, e=5, ink=.010, rot=(0, a_, 0)) for a_ in (.7, -.7)]
UE = empty('under_eyes', (0, -900, 0)); [obj('ue', sphere_mesh(.17, 20), (x_, 0, 0), (0, 0, 0), UE, mat('#fff6c8', .3)) for x_ in (-.27, .27)]; [obj('up', sphere_mesh(.075, 14), (x_, -.13, .02), (0, 0, 0), UE, mat('#15101c', .3)) for x_ in (-.25, .25)]
RG = TN.Rig(); RG.only(list(DA.root.children_recursive) + list(N.root.children_recursive) + list(MO.root.children_recursive) + TM.all + HANDS + [q for o in GH.all for q in [o] + list(o.children)] + list(PHN.e.children_recursive) + list(PLA.children) + list(UE.children)); cam = make_cam()
EYE = light('SPOT', (0, -900, 0), 0, (1.0, .93, .76), .5, name='eye_l'); EYE.data.spot_size = math.radians(40); EYE.visible_camera = False
FACEL = light('AREA', (0, -900, 0), 0, (.62, .74, 1.0), 3.0, name='face_l'); FACEL.visible_camera = False
for m_ in D.materials:
    try: m_.cycles.emission_sampling = 'NONE'
    except Exception: pass
[setattr(o_, 'visible_camera', False) for o_ in H['front']]; HALL_E = H['hall'].data.energy; LMP = [(H[k], H[k].data.energy) for k in ('lamp', 'moon', 'fill', 'glow')]; print('built', round(time.time() - t0, 1), 'objects', len(D.objects), flush=True)
exec(_s[_s.index("ENV = {}\n"):_s.index("def yaw_to")]); FACING = []; B0 = dict(TN.BODY0); B0.update(TN.Face.D0); yaw_to = lambda dx, dy: math.atan2(dx, -dy); bump = lambda t, d=.35: math.exp(-t / d) if t >= 0 else 0.0
def seg(t, a, b): return clamp((t - a) / max(1e-6, b - a))
def eio(u): u = clamp(u); return u * u * (3 - 2 * u)
def eout(u): u = clamp(u); return 1 - (1 - u) ** 3
SHK = float(os.environ.get('SHK', 1))
def shoot(p, look, lens, sh=0.0, roll=0.0, T=0.0, f=None, on=None): cam_set(cam, Vector(p), Vector(look), lens, roll=roll, shake=sh * SHK, t=T, fstop=f, focus=on)
def tk(k, T, mx=.8, mw=1.0): return talk(k, T, mx, mw)
def mood(k=1.0, lamp=None, moon=None): [setattr(o_.data, 'energy', e_ * (lamp if (lamp is not None and o_ is H['lamp']) else moon if (moon is not None and o_ is H['moon']) else k)) for o_, e_ in LMP]
def door(deg): H['door'].rotation_euler = (0, 0, math.radians(deg)); H['hall'].data.energy = HALL_E * clamp(deg / 25)
def park():
    park51(); [setattr(o_, 'hide_render', False) for o_ in [GH.no] + list(GH.pe)]
    for ch in (N, MO, DA): ch.root.matrix_parent_inverse = Matrix(); ch.root.location = (0, -900, 0); ch.free(); hide_arms(ch, False)
    TM.root.matrix_parent_inverse = Matrix(); TM.park(); GH.park(); RG.off(); mood(); door(0); PHN.park(); PHN.e.parent = None; sash(0); BL.set([], T=0.0); spikes()
    for o in HANDS + [PLA, UE]: o.location = (0, -900, 0); o.visible_shadow = True
    EYE.data.energy = 0; FACEL.data.energy = 0
    for o_ in MOBILE: o_.hide_render = False
def hide_arms(ch, on=True):
    for s_ in 'LR':
        ch.arm[s_].o.hide_render = on
        if s_ in ch.slv: ch.slv[s_].o.hide_render = on
def spikes(wind=0.0, mid=0.0, T=0.0):
    """wind + = blown to the right (+x), mid = the middle one wobbles"""
    for k, q in ((1, .8), (2, 1.0), (3, 1.1)): SPK[k].rotation_euler = (0, wind * q * .16 + (mid if k == 2 else 0), 0)
def zr(ch, headz): return headz - ch.s * (4 + .62 * ch.spec.get('head', 1.14))
XN, XL = .95, -.62
def bed(T, off=.72, shake=.5, xs=((XN, 1.52, .95),), edge=4.35): BL.set(list(xs), edge=edge, T=T, shake=shake)
def nk(T, v, off=.74, x=XN, y=5.05, arms=False):
    """Noob W in bed: only the head looks out of the blanket"""
    q = {**B0, **dict(aL=.9, aR=.9, eL=1.5, eR=1.5)}; q.update(v); q['x'] = x + v.get('x', 0); q['y'] = y + v.get('y', 0); q['z'] = zr(N, BL.edge_z(x) + off) + v.get('z', 0); N.T = T; N.pose(q, T); N.fc.draw(q, T); hide_arms(N, not arms); return q
def tmh(T, up=.86, dx=0.0, tilt=8.0, y=4.95, grip=True, **kw):
    """his head beside the bed, next to the kid"""
    b = dict(TM.B0, x=XL - 1.02 + dx, y=y, z=-6.42 + up, hs=1.35, ht=tilt, jaw=8, lid=.22); b.update(kw); TM.pose(b, T); TM.show(('head', 'jaw', 'eyeball', 'eyelid', 'neck'))
    if grip: o = HANDS[0]; o.scale = (1.3,) * 3; o.location = (XL - .55, 4.45, 3.05 + .02 * math.sin(T * 9)); o.rotation_euler = (math.radians(-68), 0, .25)
def tms(T, **kw):
    """he stands in the room"""
    b = dict(TM.B0, x=-3.2, y=2.7, ry=yaw_to(-1.4, -5.6), bend=.20, mid=.35, hp=30, hs=1.3, lid=.1, jaw=10, spread=.5); b.update(kw); TM.pose(b, T); return b
def mk(T, v): q = {**B0, **v}; MO.T = T; MO.pose(q, T); MO.fc.draw(q, T); return q
def W0(k, i): return LN[k] + VL[k]['words'][i]['start']
def eye_at(target, S, gx, gy, lid, ry, roll=0.0, pitch=0.0, side='L', jaw=4):
    """puts one of her eyes exactly at a point (she is so big that only the eye fits)"""
    GH.place((0, 0, 0), ry, pitch, roll, 0, S); GH.face(lid=lid, eye=1.15, gx=gx, gy=gy, jaw=jaw); bpy.context.view_layer.update(); e = GH.o['eyeball.' + side].matrix_world.translation; d = Vector(target) - e; GH.place(d, ry, pitch, roll, 0, S); bpy.context.view_layer.update(); (print('EYE', [round(c, 2) for c in GH.o['eyeball.' + side].matrix_world.translation], [round(c, 2) for c in d], GH.h.hide_render) if os.environ.get('DBG') else None); return d
def big(T, loc, ry, pitch=0, roll=0, sq=0, S=None, bend=.9, wob=0.0, say_=0.0, anc=None, **f): GH.place(loc, ry, pitch, roll, sq, S); GH.face(**{**dict(lid=.20, eye=1.15, jaw=4 + 26 * say_), **f}); GH.neck(anc or [(17, 1.5, -4), (13.5, 2.0, .8)], bend, T_=T, wob=wob)
WY, WZ = 2.5, 6.0                                                                       # the middle of the window (wall x = 8)

# ---- the window can be pushed up: the bars become an object of their own
import bmesh
_w = D.objects['bd_window']; _bm = bmesh.new(); _bm.from_mesh(_w.data); _bm2 = _bm.copy(); _isb = lambda f: (lambda c, e: .60 < c.y < 4.40 and 3.80 < c.z < 8.22 and c.x > 7.9 and (abs(c.y - 2.5) < .12 or abs(c.z - 5.2) < .10 or abs(c.z - 6.8) < .10) and e < 5)(_w.matrix_world @ f.calc_center_median(), max(e_.calc_length() for e_ in f.edges))
_nb = sum(_isb(f) for f in _bm.faces); bmesh.ops.delete(_bm, geom=[f for f in _bm.faces if _isb(f)], context='FACES'); bmesh.ops.delete(_bm2, geom=[f for f in _bm2.faces if not _isb(f)], context='FACES'); _m2 = _w.data.copy(); _bm2.to_mesh(_m2); _bm.to_mesh(_w.data); SASH = D.objects.new('sash', _m2); SASH.matrix_world = _w.matrix_world.copy(); bpy.context.scene.collection.objects.link(SASH); print('window bars', _nb, 'faces')
def sash(k): SASH.location.z = 4.45 * k; SASH.hide_render = k > .98

# ---------------------------------------------------------------- shots
CA = ((.42, -2.55, 4.75), (.36, 5.0, 5.12), 36.0); PI = math.pi
MPOSE = dict(x=-6.35, y=-2.55, z=.02, ry=yaw_to(3.0, -1.25), w=.80, es=.98, pu=.74, lu=.28, lt=-.75, by=-.15, bt=-.95, bc=.05, mc=-.45, mw=.85, aR=-.20, sR=.72, eR=1.45)
MOBILE = [o_ for o_ in D.objects if 'mobile' in o_.name.lower() or 'planet' in o_.name.lower()]
NUM = {n: LN['n%d' % n] for n in range(1, 11)}; ZERO = LN['07']
def sec(T): return '11:59:%02d' % (60 - max(n for n in range(1, 11) if n == 10 or T >= NUM[n]) if False else 60 - min([n for n in range(1, 11) if T >= NUM[n] - .02] or [10])) if T < ZERO - .02 else '12:00:0%d' % min(9, int(T - ZERO))
def beat(T): return max([bump(T - NUM[n], .14) for n in NUM] + [bump(T - ZERO, .2)])
def hat_kid(T, k=1.0): bpy.context.view_layer.update(); HT['w'].on(N.neck.matrix_world @ Matrix.Translation((0, -.12, 1.36)) @ Matrix.Rotation(.10, 4, 'Y') @ Matrix.Scale(max(.001, k) * .95, 4))
def hat_on(ch, h, x=0, z=1.36, r=0.0, k=1.0): bpy.context.view_layer.update(); HT[h].on(ch.neck.matrix_world @ Matrix.Translation((x, .02, z)) @ Matrix.Rotation(r, 4, 'Y') @ Matrix.Scale(k, 4))
def hat_tm(k=1.0, r=.22, kiss=False):
    bpy.context.view_layer.update(); M = TM.o['head'].matrix_world; HT['tm'].on(M @ Matrix.Translation((.10, .14, 2.90)) @ Matrix.Rotation(r, 4, 'Y') @ Matrix.Scale(k * .78, 4))
    if kiss:
        for K_, (x, z, rz, ry, sc) in zip(KS, ((-.18, 2.64, -.15, -.28, .38),)): K_.hide_render = False; K_.matrix_world = M @ Matrix.Translation((x, -1.2 if abs(rz) < .1 else -.95, z)) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Rotation(ry, 4, 'Y') @ Matrix.Scale(sc, 4)
def s0(T, t, d):
    """TEN. NINE. he holds the clock, his face is red in the dark"""
    a = say('n10', T) + say('n9', T); k = eio(t / d); b = beat(T); mood(.20, lamp=0, moon=.8); bed(T, shake=0); nk(T, dict(w=.0, lu=.92, mc=.4, tilt=.10, up=-.05)); tmh(T, up=.92 + .03 * b, dx=.10, tilt=10 + 4 * k, hy=16, hp=6, jaw=9 + 15 * a, lid=.30, eye=1.12, gx=.35, gy=-.35, lidlow=.1)
    c = Vector((-.30, 2.35, 3.85 + .05 * b)); clock(sec(T), c, (-.10, .05 + .03 * math.sin(T * 5), .10), .92); o = HANDS[0]; o.scale = (1.35,) * 3; o.location = c + Vector((-1.25, .35, -.10)); o.rotation_euler = (math.radians(-80), 0, -.35); CKR.location = (-.5, 2.0, 4.3); CKR.rotation_euler = (Vector((-1.5, 4.9, 5.6)) - CKR.location).to_track_quat('-Z', 'Y').to_euler(); CKR.data.energy = 90 * (1 + 1.2 * b)
    p = (lerp(-.35, .10, k), lerp(-1.6, -2.3, k), 4.6); shoot(p, (lerp(-.55, -.25, k), 5.0, lerp(5.0, 5.1, k)), lerp(36, 35, k), .012 * b, roll=.03, T=T); RG.set((-1.4, 4.9, 5.2), p, key=22, rim=420, fill=16, side=1, kc=(.55, .70, 1.0))
def s1(T, t, d):
    """EIGHT. SEVEN. his fingers walk over the blanket"""
    a = say('n8', T) + say('n7', T); k = eio(t / d); b = beat(T); mood(.24, lamp=0, moon=.9); bed(T, shake=.05); nk(T, dict(w=.0, lu=.94, mc=.45, tilt=.12, up=-.04, bob=.02 * math.sin(T * 2))); tmh(T, up=.96, dx=lerp(.05, .42, k), tilt=14, hy=30, hp=2, jaw=9 + 15 * a, lid=.28, eye=1.12, gx=.9, gy=-.1)
    for i, o in enumerate(HANDS): o.scale = (1.3,) * 3; w_ = abs(math.sin(T * 7 + i * 1.6)) * .16; o.location = ((XL - .30 + .30 * k, 3.75, 3.25 + w_) if i == 0 else (2.85 - .45 * k, 3.75, 3.35 + w_)); o.rotation_euler = (math.radians(-66), 0, .30 - .75 * i)
    clock(sec(T), (2.9, 5.3, 4.15), (0, 0, -.30), .62); CKR.location = (2.3, 3.6, 4.6); CKR.rotation_euler = (Vector((0, 5, 5.2)) - CKR.location).to_track_quat('-Z', 'Y').to_euler(); CKR.data.energy = 60 * (1 + b); p, l, L = CA; shoot((p[0] + .12, p[1] + .3 * k, p[2] + .25), (l[0] + .15, l[1], l[2] - .02), L - 1 + 1.5 * k, .010 * b, roll=-.02, T=T); RG.set((.2, 4.9, 4.7), p, key=34, rim=420, fill=26, side=1, kc=(.55, .70, 1.0))
def s2(T, t, d):
    """SIX! he is awake, he wears a hat, he counts too"""
    a = say('n6', T); k = eio(t / d); on = eout(seg(t, 0, .10)); q = back(seg(t, .02, .22)); hu = LN['04'] - CUT['s2']; bed(T, shake=.2); tmh(T, up=.94, dx=.02, tilt=6 - 10 * eio(seg(t, hu - .1, hu + .1)), hy=32, jaw=7 + 14 * say('04', T), lid=-.25, eye=1.24, gx=.95, gy=.15, y=4.75)
    nk(T, {**dict(w=.75, es=1.08, pu=.95, by=.95, bt=.2, mc=1.0, mw=1.25, blush=.6, yaw=-.12, gx=lerp(.0, -.8, eio(seg(t, hu, hu + .15))), up=.06 + .05 * on, hs=.05 * bump(t, .1)), **tk('n6', T, 1.0, 1.25)}); hat_kid(T, q); spikes(0, .2 * bump(t, .2), T); p = (lerp(1.05, .55, k), lerp(-.7, -1.5, k), lerp(4.9, 5.0, k)); shoot(p, (lerp(.62, .22, k), 5.0, lerp(5.35, 5.38, k)), lerp(41, 38, k), .01 * bump(t, .2), roll=.02, T=T); RG.set((.95, 4.9, 4.9), p, key=180, rim=560, fill=110, side=1); FACING.append(('w', N, p))
def party(ch, T, x, y, ry, i, **kw):
    j = abs(math.sin((T * 1.18 + i * .5) * PI)) ; q = {**B0, **dict(x=x, y=y, z=.02 + .42 * j, ry=ry, w=.5, es=1.05, by=.6, mc=1.0, mw=1.2, aL=2.75 + .25 * j, aR=2.75 + .25 * j, sL=.10, sR=.10, eL=.15, eR=.15, sq=.05 * (1 - j), tilt=.08 * math.sin(T * 6 + i))}; q.update(kw); ch.T = T; ch.pose(q, T); ch.fc.draw(q, T); return q
def s3(T, t, d):
    """FIVE! FOUR! the door flies open: Mom and Dad"""
    door(168 * TN._spring(t + .40, 2.6, .42)); k = eio(t / d); a = say('n5', T) + say('n4', T); party(MO, T, -5.15, -1.55, yaw_to(3.0, -3.2), 0, **tk('n5', T, .9, 1.2) if T < NUM[4] - .05 else tk('n4', T, .9, 1.2)); party(DA, T, -6.75, -4.1, yaw_to(3.4, -1.6), 1, o=.9 * clamp(a), mc=.9); hat_on(MO, 'mom', .10, 1.62, .12); hat_on(DA, 'dad', -.10, 1.30, -.15)
    p = (lerp(-.2, -.9, k), lerp(-8.0, -7.4, k), lerp(3.4, 3.9, k)); shoot(p, (-5.75, -2.6, lerp(4.7, 4.9, k)), lerp(24, 27, k), .02 * beat(T), roll=lerp(-.05, .02, k), T=T); RG.set((-6.0, -2.7, 4.4), p, key=260, rim=700, fill=130, side=-1, rc=(1.0, .78, .5)); FACING.append(('mom', MO, p))
def s4(T, t, d):
    """THREE! TWO! everybody counts, only he does not understand"""
    k = eio(t / d); a = say('n3', T) + say('n2', T); door(168); bed(T, shake=.6); lk = math.sin(seg(t, .1, d - .1) * 2 * PI); tms(T, x=1.25, y=-1.4, z=-.9, ry=yaw_to(-.05, -1), bend=.22, mid=.30, hp=20, hy=34 * lk, ht=5 * lk, jaw=9, lid=-.40, lidlow=-.3, eye=1.35, gx=.8 * lk, gy=0, tr=.35, hs=1.25)
    nk(T, dict(w=.6, by=.9, mc=1.0, mw=1.2, o=.9 * clamp(a), yaw=-.35, blush=.5, up=.06 * beat(T)), arms=False); hat_kid(T); party(MO, T, -2.35, .2, yaw_to(1.0, -3.2), 0, o=.9 * clamp(a)); party(DA, T, -4.75, -.9, yaw_to(1.4, -3.0), 1, o=.9 * clamp(a)); hat_on(MO, 'mom', .10, 1.62, .12); hat_on(DA, 'dad', -.10, 1.30, -.15)
    p = (lerp(-.9, -.6, k), lerp(-14.0, -13.2, k), 5.1); shoot(p, (lerp(-.3, -.1, k), 0, 5.3), lerp(25, 26.5, k), .015 * beat(T), roll=-.02, T=T); FACEL.location = (-1.5, -8.6, 8.4); FACEL.rotation_euler = (Vector((1.2, -1.0, 5.2)) - FACEL.location).to_track_quat('-Z', 'Y').to_euler(); FACEL.data.energy = 900; RG.set((1.4, -1.4, 5.4), p, key=420, rim=1000, fill=240, side=1)
def s5(T, t, d):
    """ONE! now it is his moment"""
    for o_ in MOBILE: o_.hide_render = True
    k = eio(t / d); g_ = eio(seg(t, .08, .35)); door(168); tms(T, x=.6, y=-1.5, z=-1.0 - .35 * g_, ry=yaw_to(-.12, -1), bend=.24 + .10 * g_, mid=.30, hp=26 - 6 * g_, hy=0, ht=6 * g_, jaw=lerp(8, 30, eio(seg(t, d - .28, d))), lid=lerp(-.2, .48, g_), lidlow=.15 * g_, eye=1.28, gx=0, gy=.05, tr=.3, hs=1.25)
    for i, o in enumerate(HANDS): o.visible_shadow = False; o.scale = (1.35,) * 3; bpy.context.view_layer.update(); h = TM.o['head'].matrix_world @ Vector((0, 0, 1.6)); o.location = h + Vector(((-1) ** (i + 1) * -1.75, -.6, -1.7 + .9 * g_)); o.rotation_euler = (math.radians(100), (.4 - .8 * i), 0)
    bpy.context.view_layer.update(); h = TM.o['head'].matrix_world @ Vector((0, 0, 1.95)); p = h + Vector((.35, -4.3 + .8 * k, -1.0)); shoot(p, h + Vector((0, 0, -.12)), lerp(30, 33, k), .015 * bump(t, .2), roll=.03 - .06 * k, T=T); RG.set(h, p, key=520, rim=760, fill=150, side=-1); CKR.location = h + Vector((.6, -2.2, -2.3)); CKR.rotation_euler = (h - CKR.location).to_track_quat('-Z', 'Y').to_euler(); CKR.data.energy = 160
def s6(T, t, d):
    """he jumps: RAAA... HAPPY NEW YEAR! and it is him who screams"""
    for o_ in MOBILE: o_.hide_render = True
    door(168); r = eout(seg(t, 0, .10)); sc = eio(seg(t, .30, .42)); a = max(say('20', T) * (1 - sc), say('08', T)); j = math.sin(T * 60); tms(T, x=.5, y=lerp(-2.7, -1.9, sc), z=-1.2 + .5 * r * (1 - sc), ry=yaw_to(-.05, -1), bend=.20 - .30 * sc, mid=.2, hp=lerp(8, 14, sc), hy=0, ht=3 * j * a, jaw=lerp(56, 42 + 8 * a, sc), lid=lerp(.35, -.60, sc), lidlow=lerp(.2, -.5, sc), eye=lerp(1.2, 1.62, sc), gx=0, gy=.0, tr=1.0 * sc, hs=1.3 + .1 * a)
    bpy.context.view_layer.update(); h = TM.o['head'].matrix_world @ Vector((0, 0, 1.95))
    for i, o in enumerate(HANDS): o.scale = (1.4,) * 3; s_ = -1 if i == 0 else 1; o.location = h + (Vector((s_ * 1.9, -1.0, .3 - .2 * r)) if sc < .5 else Vector((s_ * 1.18, -.75, -.35))); o.rotation_euler = (math.radians(95), -.5 * s_, 0)
    k = eio(t / d); p = h + Vector((lerp(.4, .2, k), lerp(-3.6, -4.3, eout(seg(t, .3, .6))), -.45)); shoot(p, h + Vector((0, 0, -.10)), lerp(28, 30, k), .05 * a, roll=.05 * math.sin(T * 9) * a, T=T); RG.set(h, p, key=420, rim=760, fill=260, side=1); confetti(T, ZERO + .20, [(p.x - 2.6, p.y + 3.2, p.z - 2.6, .45, .35, 1.3), (p.x + 2.6, p.y + 3.2, p.z - 2.6, -.45, .35, 1.3)], 9.5, .5)
FALL = (-4.5, 6.5, -1.5, 6.4, 10.5)
def s7(T, t, d):
    """There. Now you're cute."""
    k = eio(t / d); q = eout(seg(t, .02, .30)); tb_ = .42; hk = eio(seg(t, .20, tb_)); b = bump(t - tb_, .16); bed(T, shake=.1); tmh(T, up=.90 - .05 * b, dx=.18, tilt=6 - 8 * hk, hy=lerp(4, -4, hk), hp=4 * b, jaw=8, lid=lerp(-.4, .18, eio(seg(t, .6, .9))), eye=1.2, gx=lerp(.2, -.3, k), gy=lerp(.5, -.1, eio(seg(t, .6, .9))), lidlow=.2 * k)
    nk(T, dict(w=.2, es=1.03, by=.8, bt=.1, mc=1.0, mw=1.35, blush=.8, yaw=-.20, gx=-.8, o=.35 + .25 * abs(math.sin(T * 12)) * (t > .6), up=.05)); hat_kid(T); hat_tm(eio(seg(t, .10, .24)) * 1.0 + .001, .22); HT['tm'].r.location.z += 1.1 * (1 - hk); v = {**dict(MPOSE, x=lerp(-4.6, -3.55, q), y=4.05, z=.02, ry=yaw_to(.42, -1), side=.38, tilt=.06, gx=.75, gy=.0, up=-.04, aL=.1, sL=.1, eL=.4, aR=.1, w=.45, lu=.05, lt=.0, by=.4, bt=.1, mc=.9), **tk('09', T, .6, 1.0)}; mk(T, v); hide_arms(MO); hat_on(MO, 'mom', .10, 1.62, .12)
    p, l, L = CA; shoot((p[0] - .95, p[1] - .6 + .3 * k, p[2] + .15), (l[0] - 1.10, l[1], l[2] + .22), L - 3.0, roll=-.01, T=T); RG.set((-.2, 4.8, 4.9), p, key=190, rim=520, fill=120, side=1); confetti(T, 0, None, box=FALL); FACING.append(('mom', MO, p))
def s8(T, t, d):
    """WHERE IS MY BABY?"""
    a = say('10', T); k = eio(t / d); q = eout(seg(t, .10, .30)); hit = bump(t - .14, .2) * (t > .14); sash(eio(seg(t, .0, .14))); big(T, (lerp(11.4, 8.7, q), WY, lerp(5.45, 5.30, q)), yaw_to(-1, -.10), pitch=.05 - .10 * hit, roll=.05 * math.sin(T * 4), S=2.42, lid=.05, lidlow=.0, gx=.15 * math.sin(T * 5), gy=-.18, eye=1.22, jaw=6 + 26 * a); bpy.context.view_layer.update(); HT['gh'].on(GH.h.matrix_world @ GHAT)
    FACEL.location = (5.6, WY - 1.5, WZ + 1.6); FACEL.rotation_euler = (Vector((9.5, WY, WZ)) - FACEL.location).to_track_quat('-Z', 'Y').to_euler(); FACEL.data.energy = 330; p = (lerp(-.4, .3, k), lerp(1.6, 1.9, k), lerp(5.2, 5.5, k)); shoot(p, (8.4, WY, lerp(5.95, 5.85, k)), lerp(31, 35, k), .03 * a + .10 * hit, roll=lerp(-.04, .03, k), T=T); RG.set((8.8, WY, 6.2), p, key=300, rim=420, fill=150, side=1); confetti(T, 0, None, box=(1.5, 7.6, -1.5, 6.2, 10.5))
def s9(T, t, d):
    """the kiss comes nearer. And nearer"""
    k = t / d; f_ = k ** 2.2; sash(1); C = Vector((1.6, 1.9, 5.5)); big(T, (lerp(8.6, 3.2, f_), lerp(WY, 1.95, f_), lerp(5.3, 4.9, f_)), yaw_to(-1, -.02), pitch=-.10 * f_, roll=.10 * f_, S=2.42, lid=lerp(.1, .95, eio(seg(t, .15, .45))), gx=0, gy=0, eye=1.18, jaw=lerp(14, 3, f_), bend=.15, anc=[(17, 1.7, 5.2), (11.5, 1.95, 5.2)]); bpy.context.view_layer.update(); HT['gh'].on(GH.h.matrix_world @ GHAT)
    [setattr(o_, 'hide_render', True) for o_ in [GH.no] + list(GH.pe)]; FACEL.location = (2.2, WY - 2.5, WZ + 2.6); FACEL.rotation_euler = (Vector((7.5, WY, WZ)) - FACEL.location).to_track_quat('-Z', 'Y').to_euler(); FACEL.data.energy = 330; p = C + Vector((-1.6 - .4 * f_, 0, 0)); shoot(p, (8.4, WY, 5.5), lerp(33, 26, k), .02 + .03 * f_, roll=-.05 * f_, T=T); RG.set((6.5, WY, 6.0), p, key=300, rim=420, fill=190, side=1)
def s10(T, t, d):
    """MOM! Not in front of the human!"""
    a = say('13', T); k = eio(t / d); tk_ = LN['13'] - CUT['s10']; lk = eio(seg(t, tk_ + .45, tk_ + .65)); bed(T, shake=.15); j = math.sin(T * 34); tmh(T, up=.90, dx=.16, tilt=8 + 2.5 * j * a, hy=lerp(-14, 22, lk), hp=4, jaw=7 + 20 * a, lid=lerp(-.35, .12, lk), eye=1.24, gx=lerp(-.7, .9, lk), gy=.05, tr=.3 * a); hat_tm(1.0, .42, kiss=True)
    nk(T, dict(w=-.35, lt=.45, by=.9, bt=.1, mc=1.0, mw=1.45, o=.75 + .35 * abs(math.sin(T * 13)), blush=1.0, yaw=-.22, tilt=.10 * math.sin(T * 13), up=.10, tear=.5, sq=.03 * math.sin(T * 26))); hat_kid(T); spikes(0, .12 * math.sin(T * 13), T); p, l, L = CA; shoot((p[0] - .42, p[1] + .45 * k, p[2] + .15), (l[0] - .52, l[1], l[2] + .22), L - .5 + .5 * k, .008 * a, roll=.015, T=T); RG.set((.1, 4.9, 4.7), p, key=190, rim=560, fill=120, side=1); confetti(T, 0, None, box=FALL); FACING.append(('w', N, p))
def s11(T, t, d):
    """everybody smile"""
    k = eio(t / d); sash(1); bed(T, shake=0); s_ = eio(seg(t, .15, .5)); tmh(T, up=.92, dx=.30, tilt=10, hy=8, jaw=9 + 6 * s_, lid=.10, eye=1.18, gx=0, gy=0); hat_tm(1.0, .42, kiss=True); nk(T, dict(w=.35, es=1.04, by=.8, mc=1.0, mw=1.45, o=.6, yaw=-.02, blush=.6, up=.04)); hat_kid(T); v = {**dict(MPOSE, x=-3.45, y=4.35, z=.02, ry=yaw_to(.32, -1), side=.30, tilt=.08, gx=.35, gy=.0, up=0, aL=.1, sL=.1, eL=.4, aR=.1, w=.45, lu=0, lt=.0, by=.5, bt=.1, mc=1.0, mw=1.2), **tk('15', T, .8, 1.1)}; mk(T, v); hide_arms(MO); hat_on(MO, 'mom', .10, 1.62, .12)
    q = {**B0, **dict(x=-5.25, y=3.3, z=.02, ry=yaw_to(.45, -1), side=.10, w=.4, by=.6, mc=1.0, mw=1.3, o=.35, aL=2.7, sL=.1, eL=.2, aR=.2, tilt=.05)}; DA.T = T; DA.pose(q, T); DA.fc.draw(q, T); hat_on(DA, 'dad', -.10, 1.30, -.15); big(T, (5.45, 1.9, 6.35), yaw_to(-.42, -1), pitch=.06, roll=-.10, S=1.85, lid=.02, gx=0, gy=0, eye=1.2, jaw=16, bend=.55, anc=[(17, 1.5, 3), (11.5, 2.4, 6.4)]); bpy.context.view_layer.update(); HT['gh'].on(GH.h.matrix_world @ GHAT)
    shoot((lerp(.85, .95, k), lerp(-12.4, -12.0, k), 5.5), (.80, 5.0, 5.35), 24, roll=0, T=T); FACEL.location = (-1.5, -8.6, 8.4); FACEL.rotation_euler = (Vector((1.2, 3.0, 5.2)) - FACEL.location).to_track_quat('-Z', 'Y').to_euler(); FACEL.data.energy = 1100; RG.set((.1, 3.9, 4.7), (.4, -12, 5.5), key=420, rim=620, fill=260, side=1); confetti(T, 0, None, box=(-6.5, 7.5, -3, 6.4, 10.5))
def s12(T, t, d):
    """next year. The clock: 11:59:50 again"""
    a = say('14', T); k = eio(t / d); r = eio(seg(t, .05, .40)); fl = T > END - .28; mood(.20, lamp=0, moon=.8); bed(T, shake=0); nk(T, dict(w=.0, lu=.92, mc=.6, tilt=.10, up=-.05)); hat_kid(T); tmh(T, up=lerp(.30, .92, r), dx=.10, tilt=10, hy=lerp(-10, 16, r), hp=6, jaw=7 + 14 * a, lid=lerp(.35, .30, r), eye=1.12, gx=lerp(-.4, .35, r), gy=-.3); hat_tm(1.0, .5, kiss=True); c = Vector((-.30, 2.35, 3.85)); clock('11:59:50' if fl else '12:00:09', c, (-.10, .05, .10), .92); o = HANDS[0]; o.scale = (1.35,) * 3; o.location = c + Vector((-1.25, .35, -.10)); o.rotation_euler = (math.radians(-80), 0, -.35)
    CKR.location = (-.5, 2.0, 4.3); CKR.rotation_euler = (Vector((-1.5, 4.9, 5.6)) - CKR.location).to_track_quat('-Z', 'Y').to_euler(); CKR.data.energy = 90; p = (lerp(.10, -.35, k), lerp(-2.3, -1.6, k), 4.6); shoot(p, (lerp(-.25, -.55, k), 5.0, lerp(5.1, 5.0, k)), lerp(35, 36, k), roll=.03, T=T); RG.set((-1.4, 4.9, 5.2), p, key=22, rim=420, fill=16, side=1, kc=(.55, .70, 1.0))
GHAT = Matrix.Translation((-.34, -.62, 2.60)) @ Matrix.Rotation(-.30, 4, 'Y') @ Matrix.Rotation(.12, 4, 'X') @ Matrix.Scale(.62, 4)
def back(u, s=1.8): u = clamp(u) - 1; return u * u * ((s + 1) * u + s) + 1
_t = _s[_s.index("SHOTS = [(CUT[f.__name__], f) for f in ("):].replace("(s0, s1, s2, s3, s4, s5, s6, s7a, s7b, s7c, s8, s9, s10)", "(s0, s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11, s12)")
exec(compile(_t.replace("MODE != 'none'", "MODE not in ('none', 'events')"), 'runner', 'exec'))
