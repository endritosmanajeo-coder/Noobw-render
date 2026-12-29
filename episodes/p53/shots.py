# WHEN MOM MEETS THE BIGGEST MONSTER (p53, 29 Dec 2026; the frame is p49's, 28 Dec 2026). The Tall Man roars, sees the new hair, gets a phone call. One bedroom, 15 shots, about 27 s, loops.
#   python3 shots.py stills [i,j] | render a b | list | none      env: PCT, SPP, FR=.15,.5,.85
import sys, time; sys.path[:0] = ['/home/claude/bl', '/home/claude/p29', '/home/claude/p53']
from family import *; import soundfile as sf
P = '/home/claude/p53'; MODE = sys.argv[1] if len(sys.argv) > 1 else 'stills'; TL = json.load(open(P + '/build/timeline.json')); CUT, LN = TL['cuts'], TL['lines']; END = TL['end']; INDOOR = True; VL = json.load(open(P + '/build/voices.json'))['lines']
_s = open('/home/claude/p29/shots.py').read(); W_, H_ = 720, 1280; t0 = time.time(); SC = reset_scene((W_, H_), int(os.environ.get('SPP', 4))); exec(_s[_s.index("SC.render.resolution_percentage"):_s.index("import bedroom; H = ")]); SC.cycles.max_bounces = 4
import bedroom, monstermom as MMO, gadgets as GA, newkid as NK, face3d as F3; H = bedroom.build(); ROOM0 = [o_ for o_ in bpy.data.objects if o_.type == 'MESH']; N = NK.make_kid(2, 'w'); MO = make_mom(); F3.upgrade(MO); TM = Monster(1.55); BL = Blanket(); GH = MMO.GiantHead(2.55); PHN = GA.Phone(.60)
exec(open('/home/claude/p53/props53.py').read())
exec(open('/home/claude/p53/cap53.py').read())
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
RG = TN.Rig(); RG.only(list(N.root.children_recursive) + list(MO.root.children_recursive) + TM.all + HANDS + [q for o in GH.all for q in [o] + list(o.children)] + list(PHN.e.children_recursive) + list(PLA.children) + list(UE.children)); cam = make_cam()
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
    park53(); NC_.park(); quake(0, 0); front(False); [setattr(o_, 'hide_render', False) for o_ in H['ceiling']]
    for ch in (N, MO): ch.root.matrix_parent_inverse = Matrix(); ch.root.location = (0, -900, 0); ch.free(); hide_arms(ch, False)
    TM.root.matrix_parent_inverse = Matrix(); TM.park(); GH.park(); RG.off(); mood(); door(0); PHN.park(); PHN.e.parent = None; sash(0); BL.set([], T=0.0); spikes()
    for o in HANDS + [PLA, UE]: o.location = (0, -900, 0)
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
MOBILE = [o_ for o_ in D.objects if 'mobile' in o_.name.lower() or 'planet' in o_.name.lower()]; CA = ((.42, -2.55, 4.75), (.36, 5.0, 5.12), 36.0); DY = -2.62; SHOTS_MOM = []
def back(u, s=1.8): u = clamp(u) - 1; return u * u * ((s + 1) * u + s) + 1
def ein(u): u = clamp(u); return u ** 3
def lin3(a, b, u): return tuple(lerp(x_, y_, u) for x_, y_ in zip(a, b))
CP = dict(loc=(.0, -.15, 2.72), s=.68, tilt=-.30)
def capTM(T=0.0, k=1.0, **kw): bpy.context.view_layer.update(); NC_.on(TM.o['head'].matrix_world @ Matrix.Translation(CP['loc']) @ Matrix.Rotation(CP['tilt'], 4, 'X') @ Matrix.Rotation(.06, 4, 'Y') @ Matrix.Scale(CP['s'] * k, 4), T, **kw)
def wrist(ch, s='R'): bpy.context.view_layer.update(); return ch.body.matrix_world @ Vector(ch.wr[s][1])
def mug(T, s='R', off=(0, -.18, -.12), steam=True, sc=.95): w = wrist(MO, s); MUG.location = w + Vector(off); MUG.scale = (sc,) * 3; MUG.rotation_euler = (0, 0, .5); [setattr(o, 'hide_render', not steam) for o in STM]; [setattr(o, 'rotation_euler', (0, 0, T * 1.3 + i)) for i, o in enumerate(STM)]
CARS = [(o, o.location.copy(), o.rotation_euler.copy()) for o in TWN['cars']]; TREES = [(o, o.rotation_euler.copy()) for o in TWN['trees']]
def quake(T, a=1.0, wind=0.0):
    """cars jump, trees bend, the lamps flicker"""
    for i, (o, l, r) in enumerate(CARS): h = abs(math.sin(T * 13 + i * 1.7)) * .75 * a; o.location = l + Vector((0, 0, h)); o.rotation_euler = (r.x + .07 * a * math.sin(T * 17 + i), r.y + .06 * a * math.cos(T * 19 + 2 * i), r.z + .05 * a * math.sin(T * 9 + i))
    for i, (o, r) in enumerate(TREES): o.rotation_euler = (r.x, r.y, r.z); o.rotation_euler.rotate_axis('X', 0); o.rotation_euler = (Matrix.Rotation(wind * (.30 + .06 * math.sin(T * 23 + i)), 3, 'X') @ r.to_matrix()).to_euler()
_fl = [o_ for o_ in TWO if 'flags' in o_.name]
def flags_(on): [setattr(o_, 'hide_render', not on) for o_ in _fl]
def near(bits, c, r=7.0): [setattr(o_, 'location', (0, -9000, 0)) for o_, *_ in bits.o if (o_.location - Vector(c)).length < r]
def front(on): [setattr(o_, 'visible_camera', on) for o_ in H['front']]
def outside(moon=True): town(True); flags_(False); room(False); house(True); STARS.hide_render = False; mood(0.0); BT.lamps(TWN, 1.0); BT.windows(TWN, .9)
FC = lambda M: M.r.location + Vector((0, -8, 16.4)) * M.kk                               # the middle of a giant's face
def s0(T, t, d):
    """ROOOAAAR. The mountain behind the town has a face"""
    outside(); slink(True); e = 1 - eio(seg(t, 1.62, 1.95)); g = eout(seg(t, 0, .10)); q = eio(seg(t, .05, d)); K.show(True); K.place(tw(0, 168, -20), 5.5); j = math.sin(T * 61); K.pose(T, op=(.80 + .20 * g + .05 * j) * e, wd=1.0, ba=1.0, br=.2, lid=.20, lidlow=.26, er=1.0 + .10 * math.sin(T * 47), k=1.9, pu=.17, gy=-.42, sm=-.2, shake=e, wind=.55 * e, breath=-1.5 * e, tilt=.012 * j * e, nod=.05 + .06 * e)
    GLK.set(K, key=1.15, fill=1.3, rim=1.3); quake(T, e, -.8 * e); [BT.windows(TWN, .95 if t > .12 + .09 * i else .0, k_) for i, k_ in enumerate(TWN['win'])]; BIRD.set(.15 + t, K.r.location + Vector((0, -10, 27)) * K.kk, 2.2, 1.0); LEAF.set(T, (tw(-9, 24, 1), tw(9, 52, 16)), (0, -34, -2), life=1.0, k=1.5)
    p = tuple(lin3(tw(-2.2, -9, 1.7), tw(.8, 17, 15.0), q)); f = FC(K); shoot(p, (lerp(f.x, f.x, q), f.y, lerp(f.z - 22, f.z - 6, q)), lerp(23, 27, q), .010 * e, roll=lerp(-.07, .03, q), T=T); near(LEAF, p, 9)
def s1(T, t, d):
    """What was THAT?!  -  That wasn't me!"""
    a, b_ = say('01', T), say('02', T); wk = eio(seg(t, .16, .26)); up = back(seg(t, 1.12, 1.34), 1.7); sh = math.exp(-t / .55); lo = eio(seg(t, 2.30, 2.50)); ltm = eio(seg(t, 1.22, 1.40)); mood(.78, lamp=.7, moon=1.0); bed(T, shake=.5 + 1.6 * sh); door(0)
    v = dict(w=lerp(-.6, .85, wk), lu=lerp(1.0, 0, wk), es=lerp(1, 1.12, wk), by=.6 * wk, bt=-.2 * wk, pu=.8, mc=-.2, yaw=lerp(0, .62, ltm) * (1 - lo), tilt=-.05, up=.10 * wk, gx=lerp(-.35 * math.sin(T * 7) * wk, .5, ltm) * (1 - lo), gy=.95 * lo, tr=.4 * sh); v.update(tk('01', T, .85, 1.05)) if t < 1.4 else None; nk(T, {**v, 'yaw': -v['yaw'], 'gx': -v['gx']}, off=.74 + .10 * wk + .06 * sh * math.sin(T * 41))
    tmh(T, up=lerp(-2.7, .86, up), tilt=6 + 3 * math.sin(T * 5) * (1 - lo), jaw=8 + 26 * b_, lid=-.35, eye=1.30, gx=lerp(.7, 0, lo), gy=.9 * lo, hy=lerp(-14, 0, lo) + 16 * math.sin((t - 1.4) * 15) * (1.40 < t < 2.2) * .5, hp=-10 * lo, grip=up > .5); capTM(T) if up > .1 else None
    k = eio(t / d); p = (lerp(.38, .24, k), lerp(-3.0, -2.5, k), 4.75); shoot(p, (lerp(.55, .12, eio(seg(t, 1.0, 1.4))), 5.0, lerp(5.0, 5.35, k)), lerp(35, 33, k), .016 * sh, roll=.03 * sh, T=T); RG.set((.2, 4.9, 5.0), p, key=235, rim=520, fill=80, side=1); LEAF.park()
def fingers(T, z, push, op=0.0):
    """his fingers come over the back wall and take the ceiling"""
    for h, x, s in ((HL, 6.35, 1), (HRt, -6.35, -1)): h.show(True); h.pose(HMx((x, 12.0 - 1.7 * push, z - .55), (0, -1, -.02), (0, .10, 1), 1.10), curl=((lerp(.05, .20, push), .10, .10),) * 3, spread=.12 + .03 * math.sin(T * 5 + s), thumb=.2)
def heads2(T, t, look, fear=1.0, scream=0.0, hair=0.0):
    """both in bed: Noob W and the monster beside him, very small under the sky"""
    j = math.sin(T * 43) * .03 * fear; nk(T, dict(w=lerp(1.0, .15, scream), lu=.75 * scream, es=1.14, pu=.62, by=.75, bt=-.35, mc=-.5 - .3 * scream, o=.85 * scream, mw=1 + .25 * scream, yaw=-.10 + j, gx=lerp(.0, -.55, look), gy=lerp(0, .9, look), tilt=.05 * math.sin(T * 31) * scream, up=.08), off=.80); tmh(T, up=.80, tilt=4 + 2 * math.sin(T * 37) * fear, jaw=7 + 34 * scream, lid=lerp(-.55, .7, scream * .6), eye=1.42, gx=lerp(0, .5, look), gy=lerp(0, .8, look), hy=-4); spikes(hair * math.sin(T * 39) * .5, hair * .5 * math.sin(T * 33), T)
def s2(T, t, d):
    """something takes the roof off, like the lid of a box"""
    room(True); STARS.hide_render = False; pu = eout(seg(t, .02, .22)); gap = eio(seg(t, .30, .52)); rip = ein(seg(t, 1.02, 1.46)); face = eio(seg(t, 1.10, 1.62)); inh = eio(seg(t, 1.62, d)); z = 10.5 + 4.3 * gap + 60 * rip; [setattr(o_, 'hide_render', rip > .9) for o_ in H['ceiling']]; CEIL.location = (0, 7.4 + 14 * rip, z); CEIL.rotation_euler = (-.10 * gap - .75 * rip, 0, .10 * rip); fingers(T, z, pu); mood(lerp(.70, .45, rip), lamp=lerp(.55, .2, rip), moon=1.0); bed(T, shake=.6)
    if rip > .98: [h.park() for h in (HL, HRt)]
    K.show(True); K.place((0, lerp(104, 66, face), lerp(-6.5, 9.0, face) + 1.2 * math.sin(T * 3) * (1 - face)), 3.0); K.pose(T, op=.10 * face + .30 * inh, ba=lerp(1., .7, face), br=.1, lid=lerp(.30, .10, face), lidlow=.2, er=.6, k=lerp(2.2, 1.3, face), pu=lerp(.15, .24, face), gy=-.35 - .2 * face, gx=.55 * math.sin((t - .45) * 7.5) * (1 - face), nod=-.03 * inh, breath=1.6 * inh, sm=-.1); GLK.set(K, key=lerp(.35, 1.05, face), fill=1.1, rim=1.2)
    lo = eio(seg(t, .75, 1.0)); heads2(T, t, lo); capTM(T, sw=.07 * math.sin(T * 29)); k = eio(t / d); p = (lerp(.30, .16, k), lerp(-7.3, -6.7, k), lerp(4.3, 3.7, k)); shoot(p, (lerp(.10, .05, k), 6.5, lerp(7.6, 11.0, eio(seg(t, .85, 1.5)))), lerp(25, 23.5, k), .010 * bump(t - .30, .25) + .014 * bump(t - 1.05, .3), roll=lerp(.02, -.01, k), T=T); RG.set((-.3, 4.9, 5.0), p, key=150, rim=520, fill=60, side=1, kc=(.72, .82, 1.0)); PAPR.set(T, ((-7, 0, 6), (7, 7, 9)), (0, 0, 6), life=1.6, k=.8) if rip > .3 else None; near(PAPR, p, 6)
def s3(T, t, d):
    """he roars into the room"""
    room(True); STARS.hide_render = False; CEIL.location = (0, 0, 900); g = eout(seg(t, 0, .12)); e = 1 - eio(seg(t, 1.36, 1.56)); j = math.sin(T * 59); mood(.5, lamp=.2 + .1 * j, moon=1.0); bed(T, shake=2.2 * e); K.show(True); K.place((0, lerp(43, 37, g), lerp(8.5, 5.5, g)), 1.95); K.pose(T, op=(.55 + .50 * g + .05 * j) * e, ba=1., br=.1, lid=.30, lidlow=.42, er=.9, k=1.6, pu=.16, shake=1.4 * e, wind=.7, nod=-.16, breath=-1.6, tilt=.012 * j); GLK.set(K, key=.95, fill=1.5, rim=1.2)
    heads2(T, t, .0, 1.6, scream=eio(seg(t, .02, .14)) * (.55 + .45 * e), hair=1.0 * e); u_ = t - .15
    if u_ < 0: capTM(T, up=.55 * seg(t, 0, .15), sw=.25 * math.sin(T * 41))
    elif u_ < .75: bpy.context.view_layer.update(); M_c = TM.o['head'].matrix_world @ Matrix.Translation(CP['loc']) @ Matrix.Rotation(CP['tilt'], 4, 'X') @ Matrix.Scale(CP['s'], 4); M_c.translation += Vector((2.6 * u_, -9 * u_ - 9 * u_ * u_, 5.2 * u_ - 3.0 * u_ * u_)); NC_.on(M_c @ Matrix.Rotation(7.5 * u_, 4, 'X') @ Matrix.Rotation(3.0 * u_, 4, 'Z'), T, up=.9)                                                   # the wind takes his cap
    PAPR.set(T, ((-7, 6, 3), (7, 9, 10)), (0, -22, 1.5), life=.75, k=.9); LEAF.set(T, ((-6, 7, 5), (6, 10, 12)), (0, -26, -2), life=.7)
    k = eio(t / d); p = (lerp(.05, .0, k), lerp(-5.2, -4.5, k), 3.7); shoot(p, (.0, 6.0, lerp(8.6, 8.9, k)), lerp(23, 24.5, k), .015 * e, roll=.02 * j * e, T=T); near(PAPR, p, 6.5); near(LEAF, p, 6.5); RG.set((-.3, 4.9, 5.0), p, key=170, rim=560, fill=70, side=1, kc=(.80, .86, 1.0))
def s4(T, t, d):
    """EXCUSE me?! everything flies, she does not move"""
    room(True); STARS.hide_render = False; CEIL.location = (0, 0, 900); a = say('04', T); o_ = ein(seg(t, .02, .14)); hit = bump(t - .14, .16) * (t > .14); door(112 * o_ + 5 * hit * math.cos(t * 40)); mood(.55, lamp=.3, moon=1.0); st = eio(seg(t, .12, .36)); w = 1 - eio(seg(t, .30, .75)); v = dict(x=lerp(-11.4, -6.2, st), y=DY - .1, ry=yaw_to(1, -.55), yaw=-.06, tilt=.03, w=-.05, lt=.10, by=-.50, bt=-.60, bc=.1, mc=-.7, aL=.12, eL=.3, sR=.12, aR=.55, eR=1.5); v.update(tk('04', T, .85, 1.05)); v['z'] = 0; mk(T, v); MO.reach('R', (v['x'] + 1.15, v['y'] - .85, 2.75), MO.v); mug(T, off=(.05, -.30, -.10), steam=False, sc=.80)
    PAPR.set(T, ((-3, 6, 2), (3, 9, 9)), (-16 * w, -9 * w, .6), life=.8, k=.9) if w > .05 else None; LEAF.set(T, ((-2, 6, 3), (4, 9, 9)), (-18 * w, -9 * w, 0), life=.8) if w > .05 else None; k = eio(t / d); p = (lerp(-1.6, -2.4, k), lerp(-6.6, -5.9, k), lerp(3.4, 3.9, k)); shoot(p, (-6.4, DY, lerp(4.1, 4.4, k)), lerp(31, 38, k), .020 * hit, roll=lerp(-.06, .0, k), T=T); RG.set((-6.2, DY, 4.4), p, key=330, rim=900, fill=120, side=1); FACING.append(('mom', MO, p))
def s5(T, t, d):
    """Do you have ANY idea what TIME it is?!  From his eyes: the house is a doll's house and she is the smallest thing in it"""
    room(True); town(True); flags_(False); house(True, roof=False); front(True); STARS.hide_render = False; CEIL.location = (0, 0, 900); a = say('05', T); door(112); mood(.75, lamp=.6, moon=1.0); bed(T, shake=.3); nk(T, dict(w=.8, es=1.1, pu=.7, by=.7, mc=-.3, yaw=-.35, up=.0), off=.78); tmh(T, up=.80, tilt=6, jaw=9, lid=-.4, eye=1.3, hy=-8); pt = [bump(T - W0('05', i), .22) * (T > W0('05', i)) for i in (3, 4, 5, 7)]; hit = max(pt); x, y = -2.5, -3.4
    v = dict(x=x, y=y, z=0, ry=yaw_to(.22, 1), up=.34 + .05 * hit, tilt=.05 * math.sin(T * 6), w=.05, lt=.0, by=-.55, bt=-.65, bc=.1, mc=-.6, sq=.05 * hit, lean=.06, aL=.45, eL=1.2); v.update(tk('05', T, .95, 1.1)); mk(T, v); tp = (x - 1.45, y + 1.45 + .35 * hit, 5.45 + .55 * hit); MO.reach('R', tp, MO.v); MUG.location = (0, -9000, 0)
    MO.reach('L', (x + 1.45, y + .75, 3.0), MO.v); mug(T, 'L', (0, .30, -.05)); [h.show(True) for h in (HL, HRt)]; HL.pose(HMx((9.0, 14.6, 10.6), (-.12, -1, -.06), (0, .1, -1), 1.35), curl=((.30, .75, .5),) * 3, spread=.14, thumb=.25); HRt.pose(HMx((-7.5, 14.6, 10.6), (.12, -1, -.06), (0, .1, -1), 1.35), curl=((.30, .75, .5),) * 3, spread=.14, thumb=.25); AL.show(True); AR.show(True); bpy.context.view_layer.update(); [A_.set(h_.r.matrix_world @ Vector((0, .1, -1.0)) + Vector((sx_ * 22, 74, 24)), h_.r.matrix_world @ Vector((0, .1, -1.4)), 9.5, 2.25, (0, -.3, 1), .10, T, L=1.5) for A_, h_, sx_ in ((AL, HL, 1), (AR, HRt, -1))]; K.show(False); K.place((0, 66, 9), 3.0); GLK.set(K, key=1.0, fill=.7, rim=1.0)
    q = eio(seg(t, .10, 1.9)); A, B = (7.0, 28, 56), (-1.45, 5.6, 10.6); p = lin3(A, B, q); shoot(p, lin3((-6.0, -5.0, -1.0), (x + .10, y + .30, 4.9), q), lerp(33, 38, q) + 4 * eio(seg(t, 1.9, d)), .004 * hit, roll=lerp(.10, -.02, q), T=T); RG.set((x, y + .4, 5.0), (x, y + 6, 5), key=330, rim=560, fill=130, side=-1); FACING.append(('mom', MO, p))
def s6(T, t, d):
    """...three?"""
    room(False); STARS.hide_render = False; a = say('06', T); m = eio(seg(t, .12, .62)); w2 = W0('06', 1) - CUT['s6']; th = eio(seg(t, w2 - .06, w2 + .10)); K.show(True); K.place((0, 66, 6), 3.0); K.pose(T, op=.04 + .22 * a, wd=lerp(1.0, lerp(.42, .62, th), m), pk=lerp(0, .75, m) * (1 - .5 * th), sm=lerp(-.2, -.55, m), ba=lerp(1.0, -1.0, m), br=lerp(.0, .85, m), lt=.35 * m, lid=lerp(.22, .10, m), lidlow=lerp(.25, .0, m), er=lerp(1.0, -1.0, eio(seg(t, .22, .78))), erl=lerp(1.0, -.85, eio(seg(t, .34, .92))), pu=lerp(.15, .50, eio(seg(t, .15, .5))), k=lerp(1.6, .30, m), gx=.30 * math.sin(T * 2.2) * m - .1, gy=lerp(-.55, -.62, m) + .5 * th * (1 - eio(seg(t, w2 + .3, w2 + .5))), tilt=.05 * m, nod=-.02 - .03 * m, breath=.6 * math.sin(T * 3))
    GLK.set(K, key=1.0, fill=1.2, rim=1.3); k = eio(t / d); f = FC(K); p = (lerp(-9, -5, k), lerp(-74, -60, k), lerp(12, 16, k)); shoot(p, (0, f.y, f.z + 5), lerp(35, 40, k), .0, roll=lerp(-.03, .015, k), T=T); BIRD.set(1.2 + t * .3, K.r.location + Vector((0, 0, 26)) * K.kk, 1.0, .35)
def s7(T, t, d):
    """And who's gonna clean up this MESS?!  Now SHE is the giant"""
    room(True); STARS.hide_render = False; CEIL.location = (0, 0, 900); a = say('07', T); mood(.7, lamp=.5, moon=1.0); x, y = -2.5, -2.9; w = eio(seg(T, W0('07', 5) - .16, W0('07', 6) + .05)); h0 = eio(seg(t, .02, .25)); v = dict(x=x, y=y, z=0, ry=yaw_to(.30, 1), up=lerp(.10, .02, w), yaw=.25 * math.sin(T * 2.6), tilt=.06 * math.sin(T * 4.4), w=.0, by=-.55, bt=-.65, bc=.1, mc=-.6, lean=-.03, sq=.05 * bump(T - W0('07', 6), .2)); v.update(tk('07', T, .95, 1.1)); mk(T, v)
    MO.reach('L', tuple(lin3((x + 1.5, y + .9, 4.6 * h0 + 2), (x + 3.0, y + .5, 3.4), w)), MO.v); MO.reach('R', tuple(lin3((x - 1.5, y + .9, 2.5), (x - 3.0, y + .4, 3.7), w)), MO.v); mug(T, 'R', (0, .30, -.05)); near_ = None; c = Vector((-1.15, 1.9, 1.25)); k = eio(t / d); p = (lerp(-2.95, -2.75, k), lerp(2.9, 2.2, k), lerp(.75, .60, k)); shoot(p, (x + .02, y, lerp(4.35, 4.55, k)), lerp(25, 26.5, k), .003, roll=lerp(.05, -.02, k), T=T); dr = Vector((-.36, -.72, .92)).normalized(); MOON.location = Vector(p) + dr * 700; MOON.scale = (52,) * 3; MOON.rotation_euler = (0, 0, 0); MOON.rotation_mode = 'QUATERNION'; q_ = (-dr).to_track_quat('-Y', 'Z'); MOON.rotation_quaternion = q_ @ Quaternion((0, 1, 0), .75)
    RG.set((x, y + .3, 4.8), p, key=300, rim=620, fill=130, side=-1); FACING.append(('mom', MO, p)); PAPR.set(T * .25, ((-8, -8, 1), (6, -3, 9)), (0, 0, -3), life=1.5, k=.8); near(PAPR, p, 3)
RIDGE = 10.95 + 6.4 + .80; MX, MYY = -3.6, -1.0
def shoulder(M, s): return M.world((s * 13.0, -1.5, 13.0))
def arm(A, h, M, s, r0=3.6, r1=1.75, bend=(0, 0, -1), sag=.16, T=0., L=None): A.show(True); bpy.context.view_layer.update(); w = h.r.matrix_world @ Vector((0, .1, -1.4)); A.set(shoulder(M, s), w, r0 * M.kk, r1 * h.r.matrix_world.to_scale().x, bend, sag, T, L=M.kk * .80 if L is None else L)
def hold(h, M, tgt, **kw):
    """put the hand so that thumb and first finger meet at a point"""
    h.pose(M, **kw); bpy.context.view_layer.update(); mid = (h.tip(0) + h.tip(3)) / 2; h.pose(Matrix.Translation(Vector(tgt) - mid) @ M, **kw)
def s8(T, t, d):
    """he puts the roof back. crooked. click."""
    outside(); slink(True); K.show(True); K.place((10, 78, 0), 4.0); dn = eio(seg(t, 0, .34)); fit = back(seg(t, .56, .66), 2.4); tap = bump(t - .56, .10) * (t > .56); z = 10.95 + 9.5 * (1 - dn) - .25 * tap; HR_.location = (.55 * (1 - fit), -1, z + .5 * (1 - fit) * dn); HR_.rotation_euler = (.05 * (1 - fit), -.07 * (1 - fit), .13 * (1 - fit)); K.pose(T, op=.02, sm=-.35 + .7 * fit, ba=-.35, br=.4, lid=.22, lidlow=.15, er=-.35 + .8 * fit, pu=.40, k=.35, gy=-.75, gx=-.35, tilt=.05, nod=-.03); GLK.set(K, key=1.05, fill=1.2, rim=1.2)
    go = ein(seg(t, .74, d)); HL.show(True); HRt.show(True); hz = z + 15.5 + 14 * go; HL.pose(HMx((13.4 + 2 * go, -2, hz), (-.16, 0, -1), (-1, 0, 0), 2.0), curl=(.12 - .1 * go,) * 3, spread=.16, thumb=.15); xk = lerp(-13.4, -12.2, seg(t, .40, .56)) if t < .56 else -11.4 - 2 * go; HRt.pose(HMx((xk, -2, hz - 1.0 * seg(t, .4, .56)), (.16, 0, -1), (1, 0, 0), 2.0), curl=(.12 - .1 * go,) * 3, spread=.16, thumb=.15); arm(AL, HL, K, 1, T=T, bend=(.6, -.2, .4)); arm(AR, HRt, K, -1, T=T, bend=(-.6, -.2, .4))
    k = eio(t / d); p = (lerp(-30, -28, k), lerp(-50, -46, k), lerp(5, 6, k)); shoot(p, (lerp(1.5, 1.0, k), 0, lerp(20, 19, k)), lerp(29, 31, k), .006 * tap, roll=lerp(-.03, .01, k), T=T)
def s8b(T, t, d):
    """he parks a car with two fingertips"""
    outside(); slink(True); o, l, r_ = CARS[0]; c = tw(-5.0, 27, 0); dn = eio(seg(t, .02, .36)); b1 = bump(t - .36, .12) * (t > .36); go = eio(seg(t, .62, d)); z = 8.5 * (1 - dn); o.location = l + Vector((0, 0, z + .25 * abs(math.sin((t - .36) * 26)) * b1)); o.rotation_euler = (r_.x + .10 * (1 - dn), r_.y + .16 * math.sin(T * 9) * (1 - dn), r_.z + .30 * (1 - dn)); K.show(True); K.place(tw(2, 128, -34), 3.4); K.pose(T, op=.10, wd=.55, sm=.2, ba=-.2, br=.35, lid=.30, lidlow=.35, er=.1, pu=.36, k=.35, gy=-.65, gx=-.30, tilt=-.07, nod=-.02); GLK.set(K, key=1.05, fill=1.2, rim=1.2)
    up = 13 * go + z; HL.show(True); op_ = eio(seg(t, .42, .56)); hold(HL, HMx((0, 0, 0), (-.18, -.02, -1), (-.15, -1, 0), 1.20) @ Matrix.Rotation(1.35, 4, 'Z'), c + Vector((0, .3, 4.2 + up)), curl=(.42 - .25 * op_, .55 - .2 * op_, .60), spread=.10, thumb=.62 - .35 * op_); arm(AL, HL, K, 1, r0=2.6, r1=1.9, T=T, bend=(.5, 0, .5), sag=.12, L=1.7)
    k = eio(t / d); p = tw(lerp(5.0, 4.2, k), lerp(6.5, 8.0, k), lerp(2.6, 2.4, k)); shoot(p, tw(-2.6, 30, lerp(8.8, 8.2, k)), lerp(26, 28, k), .010 * b1, roll=lerp(.03, -.02, k), T=T)
def s8c(T, t, d):
    """even the moon hangs crooked. He fixes it"""
    town(True); slink(True); flags_(False); room(False); house(True); mood(0.0); BT.lamps(TWN, 1.0); STARS.hide_render = False; ps = eio(seg(t, .26, .56)); ok = eio(seg(t, .56, .70)); K.show(True); K.place((-34, 210, -34), 6.0); K.pose(T, op=.0 + .22 * ok, sm=.1 + .9 * ok, ba=-.3, br=.35 + .3 * ok, lid=.18, lidlow=.12 + .30 * ok, er=lerp(-.1, 1.0, ok), pu=.42, k=.35, gx=.75, gy=.45 - .1 * ok, yaw=.16, tilt=-.05 + .05 * ok); GLK.set(K, key=1.1, fill=1.1, rim=1.2)
    mc = Vector((66, 150, 118)); wb = .10 * math.sin((t - .56) * 30) * bump(t - .56, .12) * (t > .56); MOON.location = mc; MOON.scale = (23,) * 3; MOON.rotation_mode = 'XYZ'; MOON.rotation_euler = (0, lerp(-1.05, .30, ps) + wb, 0); MOONL.location = mc + Vector((-10, -30, 0)); MOONL.data.energy = 90000
    a = lerp(-1.05, .30, ps); tipv = Matrix.Rotation(a, 3, 'Y') @ Vector((.62, 0, -.79)); go = eio(seg(t, .72, d)); w = mc + tipv * 23 + Vector((8 + 26 * go, -3, -33 - 20 * go)); HL.show(True); HL.pose(HMx(w, (-.22, 0, 1), (-1, 0, -.15), 4.6), curl=(1.0, .05, 1.0), spread=.05, thumb=.9); arm(AL, HL, K, 1, r0=3.0, T=T, bend=(.7, 0, -.7), sag=.2)
    k = eio(t / d); p = (lerp(-14, -10, k), lerp(-60, -52, k), 30); shoot(p, (lerp(12, 14, k), 150, lerp(92, 96, k)), lerp(28, 29.5, k), 0, roll=lerp(.02, -.02, k), T=T)
def momroof(T, v, x=MX, y=MYY): q = dict(x=x, y=y, z=RIDGE, w=.05, by=-.1, bt=0, mc=.4); q.update(v); return mk(T, q)
def s9(T, t, d):
    """You missed a spot."""
    outside(); slink(True); a = say('09', T); s_ = eio(seg(t, .02, .22)) * (1 - eio(seg(t, .26, .38))); pt = eio(seg(t, .46, .62)); sad = eio(seg(t, .95, 1.25)); v = dict(ry=yaw_to(-.10, -1), yaw=lerp(-.05, .30, pt), tilt=-.05, w=-.12, lt=.10, by=.1, bt=-.15, mc=.15, lu=.35 * s_, gx=.7 * pt, up=.10 * s_); v.update(tk('09', T, .7, 1.0)); momroof(T, v); MO.reach('L', (MX - .55, MYY - 1.15, RIDGE + 3.0 + .85 * s_), MO.v); mug(T, 'L', (.05, -.30, -.05), sc=.8); MO.reach('R', (MX + 2.3, MYY - .7 - .5 * pt, RIDGE + 3.3 - .3 * pt), MO.v) if pt > .02 else None
    K.show(True); K.place((30, 92, -26), 3.6); K.pose(T, op=.16 * (1 - sad) * (.6 + .4 * math.sin(T * 9)), sm=lerp(.35, -.8, sad), ba=lerp(-.3, -1., sad), br=lerp(.2, .8, sad), lid=lerp(.42, .14, sad), lidlow=lerp(.35, .0, sad), lt=.3, er=lerp(.2, -1., sad), pu=lerp(.36, .48, sad), k=.35, gx=-.65, gy=-.35, tilt=.06, breath=1.2 * math.sin(T * 9) * (1 - sad), yaw=-.10); GLK.set(K, key=1.05, fill=1.2, rim=1.2)
    k = eio(t / d); p = (lerp(-9.5, -8.6, k), lerp(-14.5, -13.2, k), lerp(RIDGE + 3.4, RIDGE + 3.7, k)); shoot(p, (lerp(-1.4, -1.2, k), 0, lerp(RIDGE + 4.9, RIDGE + 4.8, k)), lerp(29, 31, k), 0, roll=lerp(.02, -.01, k), T=T); RG.set((MX, MYY, RIDGE + 4.4), p, key=300, rim=640, fill=110, side=1); FACING.append(('mom', MO, p))
def s10(T, t, d):
    """Your mom is scary. - I know."""
    a, b_ = say('10', T), say('11', T); mood(.70, lamp=.6, moon=1.0); bed(T, shake=.15); door(0); lk = eio(seg(t, .0, .12)); w3 = LN['11'] - CUT['s10']; bl = 1.0 if .05 < t - (w3 + .52) < .17 else 0.0; nk(T, {**dict(w=-.05, by=-.05, bt=.0, mc=-.15, yaw=0, gx=0, lt=.25, lu=bl, tilt=.03 * math.sin(T * 1.6), up=-.05 * bump(t - w3 - .1, .3) * (t > w3)), **(tk('11', T, .6, .9) if t > w3 - .05 else {})}, off=.72)
    tmh(T, up=.84 + .02 * math.sin(T * 2), tilt=lerp(6, 11, eio(seg(t, .1, .4))), jaw=7 + 24 * a, lid=.05, eye=1.24, gx=lerp(.0, .55, eio(seg(t, .15, .4))) * (1 - eio(seg(t, w3 + .1, w3 + .3))), hy=-10 * eio(seg(t, .1, .4)) + 10 * eio(seg(t, w3 + .1, w3 + .35))); capTM(T); k = eio(t / d); p = (lerp(.16, .10, k), lerp(-3.6, -2.9, k), 4.75); shoot(p, (lerp(.02, .05, k), 5.0, lerp(5.10, 5.2, k)), lerp(33, 35, k), 0, roll=lerp(.015, -.015, k), T=T); RG.set((.1, 4.9, 5.0), p, key=230, rim=520, fill=80, side=1)
def giants(T, t, rise=1.0, near_=0.0, **kw): G.show(True); G.place((lerp(26, 10, near_), 640, lerp(-640, 218, rise)), 20.8); G.pose(T, **kw); GLG.set(G, key=1.0, fill=1.15, rim=1.4)
def s11(T, t, d):
    """the whole horizon gets up. KEVIN!!!"""
    outside(); a = say('12', T); b_ = say('13', T); r = eio(seg(t, .12, .92)); tk_ = LN['12'] - CUT['s11']; uh = LN['13'] - CUT['s11']; ea = eio(seg(t, .16, .30)); quake(T, .9 * (1 - eio(seg(t, .9, 1.4))), 0.0); fr_ = eio(seg(t, tk_ + .02, tk_ + .16)); giants(T, t, r, 0, op=clamp(1.15 * a - .06) * .92 if t > tk_ - .05 else 0., ba=1.0, br=.0, lid=.30, lidlow=.26, er=.7, erl=.8, pu=.20, k=.9, gy=-.55, gx=-.15, sm=-.3, wind=.3 * a)
    K.show(True); K.place((-22, 210, 32), 3.7); K.pose(T, op=.02 + .30 * b_, wd=lerp(1., .5, fr_), sm=lerp(.7, -.7, fr_), ba=lerp(-.2, -1., fr_), br=lerp(.4, 1.0, fr_), lid=lerp(.14, -.05, fr_), lidlow=lerp(.3, 0, fr_), er=lerp(.7, -1., fr_), pu=lerp(.40, .20, fr_), k=.45, gx=lerp(0, .5, ea), gy=lerp(-.2, .75, eio(seg(t, uh - .1, uh + .1))), tilt=.05 * math.sin(T * 31) * fr_ * .6, nod=.05 * fr_, breath=-1.5 * fr_); GLK.set(K, key=.95, fill=1.2, rim=1.3); BIRD.set(t * .9, K.r.location + Vector((0, 0, 30)) * K.kk, 1.6, .8) if t > .1 else None
    momroof(T, dict(ry=yaw_to(.25, 1), up=.35 * eio(seg(t, .5, .9)), aL=.3, eL=1.2)); MO.reach('R', (MX - 1.0, MYY + 1.0, RIDGE + 2.8), MO.v); mug(T, 'R', (0, .3, 0), sc=.8); k = eio(t / d); p = (lerp(-10, -9, k), lerp(-26, -22, k), lerp(RIDGE + 1.6, RIDGE + 2.6, k)); shoot(p, (lerp(-5, -3, k), 120, lerp(72, 106, eio(seg(t, .15, 1.0)))), lerp(25, 23, eio(seg(t, .15, 1.0))), .010 * (1 - seg(t, 1.0, 1.6)) + .008 * a, roll=lerp(-.03, .02, k), T=T); RG.set((MX, MYY, RIDGE + 4.4), p, key=120, rim=560, fill=60, side=1)
def s12(T, t, d):
    """Do you know what TIME it is?!  (that sounds familiar)"""
    outside(); a = say('14', T); wt = W0('14', 4) - CUT['s12']; hit = bump(t - wt, .25) * (t > wt); giants(T, t, 1.0, 1.0, op=clamp(1.12 * a - .05) * .80, ba=1.0, br=.15 + .3 * hit, lid=.30, lidlow=.26, er=.8 + .2 * hit, erl=.7, pu=.20, k=.9, gy=-.62, gx=-.12, sm=-.1 - .2 * a, tilt=.05 * math.sin(T * 4.2), nod=-.05 - .03 * hit, wind=.35 * a); K.show(True); K.place((-16, 200, 24), 3.5); K.pose(T, op=.0, wd=.7, sm=-.9, ba=-1., br=.9, lid=.16, lidlow=.0, lt=.4, er=-1., pu=.50, k=.35, gx=.35, gy=-.5 + .9 * (math.sin(t * 5) > .3), tilt=.04, nod=-.05, breath=-1.); GLK.set(K, key=.95, fill=1.2, rim=1.3)
    k = eio(t / d); p = (lerp(-4, 0, k), lerp(-24, -16, k), lerp(RIDGE + 5, RIDGE + 9, k)); shoot(p, (lerp(0, 2, k), 200, lerp(170, 178, k)), lerp(26, 28.5, k), .006 * a, roll=lerp(.03, -.02, k), T=T); BIRD.set(2.0 + t * .3, Vector((0, 260, 60)), 1.4, .4)
def s13(T, t, d):
    """THANK you!"""
    outside(); a = say('15', T); u = back(seg(t, .04, .22), 2.); v = dict(ry=yaw_to(-.30, 1), up=.18 + .05 * a, w=.35, es=1.05, by=.6, bt=.25, mc=.9, sq=.05 * bump(t - .1, .15), lean=-.05 * u); v.update(tk('15', T, .95, 1.25)); momroof(T, v); MO.reach('R', tuple(lin3((MX - 1.2, MYY + .9, RIDGE + 2.8), (MX - 2.3, MYY + .7, RIDGE + 6.3), u)), MO.v); MO.reach('L', tuple(lin3((MX + 1.2, MYY + .9, RIDGE + 2.6), (MX + 2.3, MYY + .7, RIDGE + 6.0), u)), MO.v); mug(T, 'R', (0, .3, .05), sc=.8); k = eio(t / d); p = (lerp(MX - 1.6, MX - 1.2, k), lerp(9.6, 8.4, k), RIDGE + 5.4); shoot(p, (MX + .02, MYY, RIDGE + 4.2), lerp(29, 32, k), 0, roll=lerp(.06, .0, k), T=T); RG.set((MX, MYY, RIDGE + 4.4), p, key=330, rim=640, fill=140, side=-1); FACING.append(('mom', MO, p))
def s14(T, t, d):
    """she takes him home by the ear.  LOVE THE HAIR, SWEETIE!"""
    outside(); a = say('16', T); w17 = LN['17'] - CUT['s14']; sm = eio(seg(t, w17 + .35, w17 + .75)); pull = eio(seg(t, .10, .9)); yk = .5 * abs(math.sin(t * 9)) * (1 - eio(seg(t, 1.2, 1.7))); giants(T, t, 1.0, .6, op=.02 + .20 * sm, ba=lerp(.8, -.4, sm), br=lerp(.1, 1.25, sm), lid=lerp(.26, .06, sm), lidlow=lerp(.2, .20, sm), er=.8, pu=lerp(.22, .46, sm), k=lerp(.8, .4, sm), gy=-.42, gx=lerp(.35, -.15, sm), sm=lerp(-.4, 1.0, sm), tilt=.06 * sm)
    K.show(True); K.place((lerp(-30, 14, pull) + 2 * yk, 215, lerp(34, 62, pull) + 5 * yk), 3.6); K.pose(T, op=.06 + .34 * a, sm=-.7, ba=-1., br=.8, lid=.52, lidlow=.35, lt=.4, er=-.9, erl=1.35 + .12 * yk, pu=.30, k=.35, tilt=lerp(.0, .28, pull) + .04 * yk, nod=.0); GLK.set(K, key=.95, fill=1.2, rim=1.3); ea = K.ears[1][0]; bpy.context.view_layer.update(); e = ea.matrix_world @ Vector((.1, .2, 7.6)); HM_.show(True); hold(HM_, HMx((0, 0, 0), (-.30, .04, -1), (-.6, -.8, 0), 9.0), e, curl=(.42, .60, .75), spread=.08, thumb=.60); AM.show(True); w_ = HM_.r.matrix_world @ Vector((0, .1, -1.3)); AM.set(w_ + Vector((250, 300, 40)), w_, 36, 16, (.2, 0, -1), .16, T, L=13)
    wv = eio(seg(t, w17 - .10, w17 + .12)); momroof(T, {**dict(ry=lerp(yaw_to(.20, 1), yaw_to(.75, .35), wv), up=.30, mc=.9, w=.3, by=.5), **tk('17', T, .85, 1.1)}); MO.reach('L', (MX + 1.9 + .55 * math.sin(T * 13) * wv, MYY + .5, RIDGE + lerp(2.8, 6.4, wv)), MO.v); MO.reach('R', (MX - 1.1, MYY + .9, RIDGE + 2.8), MO.v); mug(T, 'R', (0, .3, 0), sc=.8)
    k = eio(t / d); p = (lerp(-8.4, -7.8, k), lerp(-20, -15, k), lerp(RIDGE + 1.0, RIDGE + 2.0, k)); shoot(p, (lerp(4, 3, k), 130, lerp(110, 107, k)), lerp(23, 24, k), .004 * a, roll=lerp(.02, -.02, k), T=T); RG.set((MX, MYY, RIDGE + 4.4), p, key=210, rim=640, fill=90, side=1)

_t = _s[_s.index("SHOTS = [(CUT[f.__name__], f) for f in ("):].replace("(s0, s1, s2, s3, s4, s5, s6, s7a, s7b, s7c, s8, s9, s10)", "tuple(globals()[n_] for n_ in CUT if n_ in globals())")
exec(compile(_t.replace("MODE != 'none'", "MODE not in ('none', 'events')"), 'runner', 'exec'))
