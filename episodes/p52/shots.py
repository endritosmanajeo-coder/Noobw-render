# A HUMAN UNDER HIS BED (p52, 29 Dec 2026; the frame is p49's, 28 Dec 2026). The Tall Man roars, sees the new hair, gets a phone call. One bedroom, 15 shots, about 27 s, loops.
#   python3 shots.py stills [i,j] | render a b | list | none      env: PCT, SPP, FR=.15,.5,.85
import sys, time; sys.path[:0] = ['/home/claude/bl', '/home/claude/p29', '/home/claude/p52']
from family import *; import soundfile as sf
P = '/home/claude/p52'; MODE = sys.argv[1] if len(sys.argv) > 1 else 'stills'; TL = json.load(open(P + '/build/timeline.json')); CUT, LN = TL['cuts'], TL['lines']; END = TL['end']; INDOOR = True; VL = json.load(open(P + '/build/voices.json'))['lines']
_s = open('/home/claude/p29/shots.py').read(); W_, H_ = 720, 1280; t0 = time.time(); SC = reset_scene((W_, H_), int(os.environ.get('SPP', 4))); exec(_s[_s.index("SC.render.resolution_percentage"):_s.index("import bedroom; H = ")]); SC.cycles.max_bounces = 4
import monsterroom as MR; import bedroom, monstermom as MMO, gadgets as GA, newkid as NK, face3d as F3; H = bedroom.build(); N = NK.make_kid(2, 'w'); MO = make_mom(); F3.upgrade(MO); TM = Monster(1.55); BL = Blanket(); GH = MMO.GiantHead(2.55); PHN = GA.Phone(.60)
exec(open('/home/claude/p52/props52.py').read())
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
    park52(); FLIP.matrix_world = Matrix()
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
FLIP = empty('tm_flip', (0, 0, 0)); TM.root.parent = FLIP; MOBILE = [o_ for o_ in D.objects if 'mobile' in o_.name.lower() or 'planet' in o_.name.lower()]; CA = ((.42, -2.55, 4.75), (.36, 5.0, 5.12), 36.0); PI = math.pi; DY = -2.62; ANC = [(-15.0, DY - 1.0, 6.5), (-11.6, DY - .2, 5.4)]; HG = [o_ for o_ in D.objects if o_.name in ('bd_glow',)]
def back(u, s=1.8): u = clamp(u) - 1; return u * u * ((s + 1) * u + s) + 1
CP = dict(loc=(.0, -.15, 2.72), s=.68, tilt=-.30)
def capTM(T=0.0, k=1.0, **kw): bpy.context.view_layer.update(); NC_.on(TM.o['head'].matrix_world @ Matrix.Translation(CP['loc']) @ Matrix.Rotation(CP['tilt'], 4, 'X') @ Matrix.Rotation(.06, 4, 'Y') @ Matrix.Scale(CP['s'] * k, 4), T, **kw)
def capKid(): return N.neck.matrix_world @ Matrix.Translation((.02, -.10, 1.24)) @ Matrix.Rotation(.10, 4, 'Y') @ Matrix.Scale(1.12, 4)
def tmb(T, up=0.0, dx=0.0, fear=1.0, grip=True, night_cap=True, lift=0.0, **kw):
    """the big monster in his small bed, the blanket up to his chin"""
    j = .8 * math.sin(T * 47) * fear; x = XN + dx; b = dict(TM.B0, x=x + .015 * j, y=5.15, z=-5.62 + up, hs=1.35, ht=.7 * math.sin(T * 39) * fear, jaw=8 + 3 * abs(j), lid=-.15, eye=1.30, lidlow=-.2, tr=.25 * fear); b.update(kw); TM.pose(b, T); TM.show(('head', 'jaw', 'eyeball', 'eyelid', 'neck'))
    for i, o in enumerate(HANDS):
        if grip: s_ = -1 if i == 0 else 1; o.scale = (1.25,) * 3; o.location = (x + s_ * 1.10, 4.15, BL.edge_z(x + s_ * 1.0) + .42 + .025 * j * s_ + lift); o.rotation_euler = (math.radians(-70), 0, -.22 * s_)
    if night_cap: capTM(T)
def bedm(T, dx=0.0, shake=.6, more=()): BL.set([(XN + dx, 1.45, 1.15)] + list(more), edge=4.35, T=T, shake=shake)
def fin(T, x, y, hz, **kw):
    """Noob W: only his hair sticks up, like the fin of a shark"""
    q = {**B0, **dict(x=x, y=y, ry=PI, w=.4)}; q.update(kw); q['z'] = zr(N, hz); N.T = T; N.pose(q, T); N.fc.draw(q, T); hide_arms(N, True)
def s0(T, t, d):
    """MOM!!! right into our face. Then the camera flies back: a small bed, a big monster, and something with spikes in front of it"""
    a = say('01', T); t1 = W0('01', 1); k = eio(t / d); out = eio(seg(t, t1 - .34, t1 + .10)); mood(.62, lamp=.55, moon=1.0); bedm(T); m = eio(seg(t, t1 - .1, t1 + .12)); lk = eio(seg(t, W0('01', 4), W0('01', 6))); cry = 1 - eio(seg(t, t1 - .50, t1 - .12))
    tmb(T, fear=lerp(1.0, .40, cry), up=lerp(.05 + .10 * a, -.20 + .05 * math.sin(T * 9), cry), jaw=max(9 + 30 * a, (40 + 7 * math.sin(T * 41)) * cry), hy=lerp(-9, 6, m), hp=lerp(-9, 4, m) + 8 * lk, gx=lerp(-.35, .1, m) - .3 * lk, gy=lerp(.15, .0, m) - .55 * lk, eye=lerp(1.46, 1.34, m), lid=lerp(-.55, -.35, m), lidlow=lerp(-.45, -.2, m))
    r = eout(seg(t, t1 + .16, t1 + .55)); g = lerp(-.75, 1.15, eio(seg(t, t1 + .55, d - .05))); fin(T, g, -2.35, .4 + 2.30 * r + .06 * math.sin(T * 6), ry=PI - .25, tilt=.05 * math.sin(T * 5)); q = eio(seg(t, t1, d)); A, B = (.80, -.45, 5.45), (lerp(.42, .56, q), lerp(-6.9, -6.2, q), lerp(4.75, 4.9, q)); LA, LB = (.95, 5.0, 5.42), (lerp(.72, .86, q), 5.0, lerp(4.45, 4.62, q)); mx = lambda u, v: tuple(lerp(x_, y_, out) for x_, y_ in zip(u, v)); p = mx(A, B); shoot(p, mx(LA, LB), lerp(lerp(38, 41, seg(t, 0, t1 - .3)), lerp(42, 46, q), out), .0020 * a * (1 - cry) + .0011 * cry, roll=lerp(lerp(.05, .03, k), lerp(-.02, .015, q), out), T=T); RG.set((.95, 4.8, 5.0), p, key=230, rim=640, fill=90, side=1)
def s1(T, t, d):
    """AGAIN? his mother, three in the morning"""
    a = say('02', T); o_ = eio(seg(t, .02, .17)); en = eout(seg(t, .12, .48)); hit = bump(t - .16, .16) * (t > .16); door(118 * o_ + 5 * hit * math.cos(t * 40)); big(T, (lerp(-12.4, -6.55, en), DY + .06 * math.sin(T * 2), 3.55 + .10 * hit), yaw_to(1, -.10), pitch=.08, roll=lerp(-.22, .06, eio(seg(t, .3, .9))), anc=ANC, lid=lerp(.62, .34, eio(seg(t, .5, .8))), lidlow=.22, gx=.2, gy=-.15, eye=1.10, jaw=5 + 22 * a)
    k = eio(t / d); p = (lerp(-1.9, -2.3, k), lerp(-4.9, -4.5, k), lerp(4.0, 4.4, k)); shoot(p, (-6.7, DY, lerp(5.2, 5.35, k)), lerp(29, 33, k), .010 * hit, roll=lerp(.05, .0, k), T=T); RG.set((-6.2, DY, 4.6), p, key=320, rim=1100, fill=150, side=1)
def s2(T, t, d):
    """under the bed: she looks for the human. He says: psst"""
    X, Y = UBX, UBY; ek = eio(seg(t, .06, .34)); lk = eio(seg(t, .46, .72)); rk = eio(seg(t, .80, 1.02)); UB(True); big(T, (X + lerp(6.4, 2.25, ek), Y + 5.0, 1.62 + .05 * math.sin(T * 9)), 0.0, pitch=.0, roll=-1.46, S=2.0, anc=[(X + 13, Y + 8, 7), (X + 9, Y + 6.4, 3)], bend=.4, lid=lerp(.30, .02, ek), lidlow=-.1, gx=lerp(-.75, .75, lk), gy=lerp(.5, -.5, lk), eye=1.25, jaw=6)
    psh = eio(seg(t, .30, .48)); shh = eio(seg(t, SH2 - .10, SH2)) * (1 - eio(seg(t, SH2 + .48, SH2 + .60))); q = {**B0, **dict(x=X - .84, y=Y + .4, ry=.12, yaw=lerp(-.45, .06, psh), tilt=.06, w=.55, es=1.06, pu=.85, by=.5, mc=lerp(lerp(-.35, .9, psh), 0, shh), o=.13 * shh, mw=lerp(lerp(.6, 1.1, psh), .34, shh), sq=.05 * bump(t - .4, .12), gx=lerp(-.8, 0, psh), aL=.4, sL=.2, eL=.5)}; q['z'] = zr(N, 1.06); N.T = T; N.pose(q, T); N.fc.draw(q, T); hide_arms(N, True)
    LGT.location = (X + 1.2, Y + 7.0, 2.6); LGT.rotation_euler = (Vector((X - .6, Y - 1.0, .4)) - LGT.location).to_track_quat('-Z', 'Y').to_euler(); LGT.data.energy = 3400; k = eio(t / d); p = (X + lerp(-.1, .05, k), Y - 4.4 + .3 * k, 1.05); shoot(p, (X + .05, Y + 3.0, lerp(1.45, 1.42, k)), lerp(29, 31, k), .003, roll=lerp(-.02, .02, k), T=T); RG.set((X - .9, Y + .3, 1.2), p, key=520, rim=420, fill=380, side=-1)
def s3(T, t, d):
    """Sweetie. Humans are not real."""
    a = say('03', T); k = eio(t / d); mood(.70, lamp=.7, moon=1.0); door(118); bedm(T, dx=.55, shake=.2); w1 = LN['03'] - CUT['s3']; nod = math.sin(seg(t, w1 + 1.4, w1 + 2.6) * PI * 2) * .5; tmb(T, dx=.55, up=-.02, fear=.35, jaw=7, hy=-24, hp=-2, gx=-.85, gy=.25, lid=lerp(-.30, .05, eio(seg(t, 1.3, 2.4))), eye=1.26)
    big(T, (lerp(-2.6, -1.80, eio(seg(t, 0, .5))), 3.35, 3.55 + .05 * math.sin(T * 3)), yaw_to(.70, -1.0), pitch=.10 - .06 * nod, roll=.13 + .03 * math.sin(T * 2), anc=[(-13.0, DY - .4, 5.2), (-9.4, DY, 4.6), (-6.2, -1.2, 3.0), (-4.2, .8, 1.8)], bend=.55, S=2.05, lid=.26, lidlow=.24, gx=.75, gy=.05, eye=1.10, jaw=5 + 22 * a)
    w2 = W0('03', 1) - CUT['s3']; up = back(seg(t, w2 - .10, w2 + .16), 1.6) - ein(seg(t, d - .34, d - .06)); ann = eio(seg(t, w2 + .28, w2 + .46)); lk = eio(seg(t, w2 + .72, w2 + .90)) * (1 - eio(seg(t, w2 + 1.20, w2 + 1.36)))
    q = {**B0, **dict(x=.16, y=-2.45, ry=.02, yaw=lerp(.02, .30, lk), tilt=lerp(0, -.07, ann), w=lerp(.45, .02, ann), es=1.06, pu=.9, by=lerp(.7, -.35, ann), bt=.10 * ann, mc=lerp(.2, -.75, ann), mw=.8, gx=lerp(0, .9, lk), gy=lerp(0, .55, lk), lt=.30 * ann, lb=.10 * ann)}; q['z'] = zr(N, lerp(1.0, 3.60, up)); N.T = T; N.pose(q, T); N.fc.draw(q, T); hide_arms(N, False)
    if up > .02: LGT.location = (-1.1, -6.0, 6.0); LGT.rotation_euler = (Vector((.16, -2.6, 3.8)) - LGT.location).to_track_quat('-Z', 'Y').to_euler(); LGT.data.energy = 58
    p = (lerp(-.25, -.15, k), lerp(-8.7, -8.3, k), 5.0); shoot(p, (lerp(-.22, -.14, k), 5.0, lerp(4.10, 4.16, k)), lerp(43.5, 45.5, k), roll=.012, T=T); RG.set((-.4, 4.3, 5.0), p, key=250, rim=700, fill=110, side=1)
def s4(T, t, d):
    """dark. Humans aren't real, humans aren't real. And the fin comes back"""
    a = say('04', T); k = eio(t / d); mood(.30, lamp=.10, moon=1.15); bedm(T, dx=.45, shake=.35); lk = eio(seg(t, d - .55, d - .25)); tmb(T, dx=.45, fear=.8, up=-.06, jaw=7 + 12 * a, lid=lerp(.86, -.35, lk), lidlow=lerp(.3, -.3, lk), hy=lerp(4, -14, lk), hp=5, gx=lerp(0, -.7, lk), gy=lerp(0, -.5, lk), eye=lerp(1.16, 1.36, lk))
    u = eio(seg(t, .05, d - .5)); dn = eio(seg(t, d - .55, d - .15)); fin(T, lerp(2.9, -1.05, u), -2.35, 2.72 - 1.9 * dn + .07 * math.sin(T * 5), ry=PI + .9, tilt=.10 * math.sin(T * 4.0)); p = (lerp(.62, .50, k), lerp(-6.6, -6.0, k), 4.85); shoot(p, (lerp(.85, .75, k), 5.0, 4.45), lerp(38, 41, k), .0, roll=lerp(.015, -.02, k), T=T); RG.set((1.3, 4.8, 5.0), p, key=70, rim=640, fill=46, side=1, kc=(.50, .66, 1.0))
def torch(T, on=1.0, dz=0.0, beam=1.0):
    c = Vector((XK + .02, 3.98, BL.edge_z(XK) + .16 + dz)); TOR.aim(c, c + Vector((-.02, .34, 1.0)), .30 * on * beam, e=420 * on, scale=.92); TOR.b.hide_render = True; TOR.le.inputs['Emission Strength'].default_value = 9 * on; LGT.location = c + Vector((0, -.12, .42)); LGT.rotation_euler = (Vector((-.66, 4.6, 5.0)) - LGT.location).to_track_quat('-Z', 'Y').to_euler(); LGT.data.energy = 24 * on
SH2 = .60; SH9 = LN['08'] + VL['08']['len'] + .14 - CUT['s9']; XK = -.72; HSD = (('L', -1), ('R', 1))
def kidb(T, v, hz=.74, hold=False, **kw):
    BLz = BL.edge_z(XK); q = {**B0, **dict(aL=.9, aR=.9, eL=1.5, eR=1.5)}; q.update(v); q['x'] = XK; q['y'] = 4.95; q['z'] = zr(N, BLz + hz); N.T = T; N.pose(q, T); N.fc.draw(q, T); hide_arms(N, not hold)
    if hold: [N.reach(sd, (XK + .02 + sx * .20, 3.90, BLz - .02), q) for sd, sx in HSD]
    return q
def s5(T, t, d):
    """BOO!"""
    k = eio(t / d); up = back(seg(t, .16, .36), 2.2); on = 1.0 if t > .40 else 0.0; fl = on * (.75 + .25 * math.sin(T * 60)); mood(.26, lamp=.05, moon=1.1); bedm(T, dx=.78, shake=.2, more=[(XK, 1.0 + .5 * up, .9)]); tmb(T, dx=.78, fear=.2 + .8 * on, up=-.05, jaw=7 + 4 * on, lid=lerp(.55, -.45, on), hy=lerp(-6, -26, eio(seg(t, .30, .46))), hp=2, gx=lerp(-.3, -.95, eio(seg(t, .28, .42))), gy=-.05, eye=lerp(1.2, 1.45, on), lidlow=-.3)
    kidb(T, {**dict(w=.35, es=1.05, by=.75, bt=-.15, bc=.2, mc=1.0, mw=1.35, yaw=.10, tilt=-.08, gx=.35, up=.05), **tk('05', T, .8, 1.0)}, hz=lerp(-1.6, .74, up), hold=up > .75); spikes(0, .25 * bump(t - .30, .15) * (t > .3), T); torch(T, fl) if on else None
    p = (lerp(.20, .10, k), lerp(-3.4, -2.9, k), 4.85); shoot(p, (lerp(.30, .22, k), 5.0, 5.0), lerp(33, 36, k), .008 * on * bump(t - .4, .2), roll=-.03, T=T); RG.set((.3, 4.8, 4.8), p, key=60, rim=520, fill=40, side=1, kc=(.55, .70, 1.0))
def s6(T, t, d):
    """AAAAAH! straight up to the ceiling. His cap comes down alone"""
    a = say('09', T); z0 = .72; fly = ein(seg(t, z0, z0 + .16)); hit = bump(t - z0 - .17, .16) * (t > z0 + .17); mood(.36, lamp=.2, moon=1.1); gone = t > z0 + .2; bedm(T, dx=.78, shake=.6 if not gone else .1, more=[(XK, 1.5, .9)]); j = math.sin(T * 55)
    if not gone: tmb(T, dx=.78, fear=1.0, up=-.05 + .22 * eout(seg(t, 0, .12)) - .35 * eio(seg(t, z0 - .16, z0)) + 9.5 * fly, jaw=16 + 40 * a, lid=-.60, lidlow=-.5, hy=-8 + 2 * j, hp=-8, ht=1.8 * j, gx=-.2, gy=.0, eye=1.60, lift=9.5 * fly, night_cap=False)
    else: TM.park(); [setattr(o_, 'location', (0, -900, 0)) for o_ in HANDS]
    lg = eio(seg(t, .15, .4)); kidb(T, dict(w=lerp(.35, .1, lg), es=1.05, by=.75, mc=1.0, mw=1.45, o=.55 + .30 * abs(math.sin(T * 13)), blush=.7, yaw=lerp(.10, .16, lg), tilt=-.06 + .06 * math.sin(T * 13), gx=.5, gy=1.0 * eio(seg(t, z0, z0 + .15)), up=.24 * eio(seg(t, z0, z0 + .15)) - .20 * hit), hold=True); torch(T, 1.0, beam=1 - eio(seg(t, z0, z0 + .2)))
    f0, f1 = z0 + .30, z0 + .74; bpy.context.view_layer.update()
    if not gone: capTM(T, up=.55 * fly, sw=.10 * j)
    elif t >= f0: u = seg(t, f0, f1); H1 = capKid(); M = H1.copy(); M.translation = H1.translation + Vector((.9 * (1 - u) * math.cos(u * 5), 0, 5.0 * (1 - u))); NC_.on(M @ Matrix.Rotation(.9 * (1 - u) * math.sin(T * 9), 4, 'Y'), T, up=.95 * (1 - u) ** .5, sw=.5 * bump(t - f1, .16) * (t > f1))
    spikes(0, .2 * bump(t - f1, .12) * (t > f1), T); p = (lerp(.10, .02, t / d), lerp(-2.9, -3.3, eio(t / d)), 4.85); shoot(p, (lerp(.22, .05, eio(t / d)), 5.0, lerp(5.0, 5.2, eio(t / d))), lerp(36, 33, eio(t / d)), .008 * a * (1 - fly) + .030 * hit, roll=-.02 + .02 * j * hit, T=T); RG.set((.3, 4.8, 4.8), p, key=130, rim=560, fill=70, side=1); dust(t - z0 - .17, (1.7, 4.9, 10.2))
def s7(T, t, d):
    """she flies in, angry. Then she sees who it is"""
    a = say('06', T); en = eout(seg(t, .0, .22)); sw = eio(seg(t, .20, .42)); mood(.70, lamp=.7, moon=1.0); door(118); bedm(T, dx=.78, shake=.05, more=[(XK, 1.5, .9)]); big(T, (lerp(-8.2, -5.7, en), DY + .4 * en, 3.65 + .04 * math.sin(T * 5)), yaw_to(1, .75), pitch=lerp(.0, .10, sw), roll=lerp(-.10, .20, sw) + .03 * math.sin(T * 6) * sw, anc=ANC, lid=lerp(-.25, .20, sw), lidlow=lerp(-.1, .34, sw), gx=.15, gy=-.10, eye=lerp(1.35, 1.14, sw), jaw=lerp(26 * (1 - sw), 6, sw) + 24 * a)
    kidb(T, dict(w=.3, mc=1.0, yaw=-1.15, up=.05)); bpy.context.view_layer.update(); NC_.on(capKid(), T); k = eio(t / d); p = (lerp(-.9, -1.3, k), lerp(2.2, 1.7, k), lerp(4.9, 5.0, k)); shoot(p, (-6.0, DY + .4, lerp(5.1, 5.25, k)), lerp(29, 33, k), .010 * bump(t - .1, .2), roll=lerp(-.05, .01, k), T=T); RG.set((-5.6, DY + .4, 4.8), p, key=330, rim=1000, fill=170, side=-1)
def s8(T, t, d):
    """you can SEE him?! He hangs from the ceiling like a bat"""
    a = say('07', T); k = eio(t / d); dn = eout(seg(t, .0, .22)); mood(.62, lamp=.6, moon=1.0); door(118); bedm(T, dx=.9, shake=.05, more=[(XK, 1.5, .9)]); Z_ = 11.05 + 3.6 * (1 - dn); Q = Matrix.Translation((0, 0, Z_)) @ Matrix.Rotation(PI, 4, 'Y'); FLIP.matrix_world = Q; j = math.sin(T * 41); b = dict(TM.B0, x=-.95, y=4.2, z=-6.0, hs=1.35, ht=4 * math.sin(T * 5) + 1.2 * j, jaw=8 + 24 * a, lid=-.55, eye=1.45, lidlow=-.4, gx=lerp(.2, -.75, eio(seg(t, .45, .65))), gy=.0, hy=6, hp=0, tr=.3); TM.pose(b, T); TM.show(('head', 'jaw', 'eyeball', 'eyelid', 'neck'))
    kidb(T, dict(w=.35, es=1.05, by=.9, mc=1.0, mw=1.3, o=.25 + .2 * abs(math.sin(T * 9)), blush=.6, yaw=.14, gx=.6, gy=.7, up=.16, tilt=-.05), hold=True); bpy.context.view_layer.update(); NC_.on(capKid(), T); torch(T, .8, beam=0.0)
    p = (.12, lerp(-4.6, -4.1, k), 5.0); shoot(p, (.10, 5.0, lerp(5.5, 5.4, k)), lerp(32, 34, k), .006 * a, roll=.015, T=T); RG.set((.4, 4.3, 5.4), p, key=260, rim=640, fill=120, side=1)
def s9(T, t, d):
    """dark again. Next to him the blanket has two bumps and a W. On the other side: Mom"""
    a = say('08', T); k = eio(t / d); mood(.40, lamp=.22, moon=1.15); XT = -.16; KX = 2.02 + .02 * math.sin(T * 31); bedm(T, dx=XT, shake=.35, more=[(2.02, 1.25, .75)]); r = eio(seg(t, .16, .62)); se = eio(seg(t, .70, .95)); go = eio(seg(t, d - .42, d - .10)); tmb(T, dx=XT, fear=.5 + .5 * se, up=-.06, jaw=7 + 26 * go, lid=lerp(.45, -.50, se), lidlow=lerp(.2, -.4, se), hy=lerp(6, -22, se) + 14 * go, hp=2 - 6 * go, gx=lerp(.5, -.95, se) + 1.7 * eio(seg(t, SH9 + .04, SH9 + .16)) * (1 - go), gy=.0, eye=lerp(1.2, 1.46, se))
    q = {**B0, **dict(x=KX, y=4.75, ry=0, w=.2, lu=.0, yaw=.42 * math.sin(T * 25) * eio(seg(t, SH9 - .12, SH9)) * (1 - eio(seg(t, SH9 + .5, SH9 + .62))))}; q['z'] = zr(N, BL.edge_z(2.02) - .06 + .05 * math.sin(T * 7)); N.T = T; N.pose(q, T); N.fc.draw(q, T); hide_arms(N, True)
    v = {**B0, **dict(x=-1.90, y=3.6, ry=yaw_to(.5, -1), yaw=lerp(-.1, .45, eio(seg(t, 1.35, 1.6))), tilt=.08, w=.35, es=1.02, by=.35, bt=.1, mc=.75, lt=.1, gx=lerp(.2, .75, eio(seg(t, 1.35, 1.6))), blush=.3), **tk('08', T, .8, 1.05)}; v['z'] = zr(MO, lerp(.6, 3.75, r)); MO.T = T; MO.pose(v, T); MO.fc.draw(v, T); hide_arms(MO, True)
    p = (lerp(-.12, -.06, k), lerp(-4.9, -4.4, k), 4.9); shoot(p, (lerp(-.10, -.04, k), 5.0, 4.85), lerp(29, 30.5, k), .0, roll=lerp(-.02, .015, k), T=T); RG.set((-.2, 4.4, 4.9), p, key=120, rim=620, fill=80, side=1, kc=(.62, .74, 1.0)); LGT.location = (-.75, .6, 6.1); LGT.rotation_euler = (Vector((-1.9, 3.3, 4.4)) - LGT.location).to_track_quat('-Z', 'Y').to_euler(); LGT.data.energy = 120 * eio(seg(t, .3, .7)); FACING.append(('mom', MO, p))
_t = _s[_s.index("SHOTS = [(CUT[f.__name__], f) for f in ("):].replace("(s0, s1, s2, s3, s4, s5, s6, s7a, s7b, s7c, s8, s9, s10)", "(s0, s1, s2, s3, s4, s5, s6, s7, s8, s9)")
exec(compile(_t.replace("MODE != 'none'", "MODE not in ('none', 'events')"), 'runner', 'exec'))
