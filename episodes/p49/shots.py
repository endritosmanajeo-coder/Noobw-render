# WHEN MOM CALLS THE MONSTER'S MOM (p49, 28 Dec 2026). The Tall Man roars, sees the new hair, gets a phone call. One bedroom, 15 shots, about 27 s, loops.
#   python3 shots.py stills [i,j] | render a b | list | none      env: PCT, SPP, FR=.15,.5,.85
import sys, time; sys.path[:0] = ['/home/claude/bl', '/home/claude/p29', '/home/claude/p49']
from family import *; import soundfile as sf
P = '/home/claude/p49'; MODE = sys.argv[1] if len(sys.argv) > 1 else 'stills'; TL = json.load(open(P + '/build/timeline.json')); CUT, LN = TL['cuts'], TL['lines']; END = TL['end']; INDOOR = True; VL = json.load(open(P + '/build/voices.json'))['lines']
_s = open('/home/claude/p29/shots.py').read(); W_, H_ = 720, 1280; t0 = time.time(); SC = reset_scene((W_, H_), int(os.environ.get('SPP', 4))); exec(_s[_s.index("SC.render.resolution_percentage"):_s.index("import bedroom; H = ")]); SC.cycles.max_bounces = 4
import bedroom, monstermom as MMO, gadgets as GA, newkid as NK, face3d as F3; H = bedroom.build(); N = NK.make_kid(2, 'w'); MO = make_mom(); F3.upgrade(MO); TM = Monster(1.55); BL = Blanket(); GH = MMO.GiantHead(2.55); PHN = GA.Phone(.60)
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
CA = ((.42, -2.55, 4.75), (.36, 5.0, 5.12), 36.0)
def s0(T, t, d):
    """ROAR: his mouth wide open next to the kid"""
    r = max(say('20', T), .9 * (t < .12)); k = eio(t / d); st = eio(seg(t, d - .28, d - .10)); b = bump(t - .02, .22); bed(T, shake=1.0 - .6 * st); j = math.sin(T * 60)
    tmh(T, up=.98 - .10 * st, dx=.30 - .10 * st, tilt=16 - 6 * st + 1.2 * j * r, hy=22, hp=-9 * (1 - st), jaw=lerp(60, 12, st) + 2 * j * r, lid=lerp(.42, .0, st), gx=.9, gy=.1 + .5 * st, eye=1.05 + .2 * st, tr=.5 * r)
    nk(T, dict(w=1.05, es=1.16, pu=.62, by=.95, bt=.9, o=1.4 * (1 - st) + .25, mw=1.3 - .5 * st, mc=-.2, hs=.16 * (1 - st), yaw=-.20, tilt=.12 * (1 - st), gx=-.75, tr=.9, sweat=.8, tear=.4, up=.05)); spikes(1.6 * r + .25 * j * r, 0, T)
    p, l, L = CA; shoot((p[0] + .10 * k, p[1] + .5 * k, p[2] + .05), (l[0], l[1], l[2] + .06), L + 1.5 * k, .06 * r + .10 * b, roll=.035 - .03 * k, T=T); RG.set((.2, 4.9, 4.6), p, key=190, rim=560, fill=100, side=1); FACING.append(('w', N, p))
def s1(T, t, d):
    """Wait. Did you get... hair? He pokes the middle spike"""
    k = eio(t / d); hw = W0('01', 4) - CUT['s1']; pk = eio(seg(t, hw - .42, hw - .06)) * (1 - eio(seg(t, hw + .28, hw + .55))); bo = math.sin((t - hw) * 34) * math.exp(-(t - hw) * 4.2) * (t > hw); bed(T, shake=.25); s_ = say('01', T); up = eio(seg(t, .35, .75))
    tmh(T, up=.90 + .06 * up, dx=-.10 + 1.08 * up, tilt=10 - 14 * up, hy=26, hp=-4 * up, jaw=6 + 13 * s_, lid=-.25 * up + .1, eye=1.12 + .12 * up, gx=.95, gy=.15 + .75 * up, lidlow=-.2); o = HANDS[1]; o.scale = (1.25,) * 3; o.location = (lerp(-2.6, XN - 1.92, pk), 4.32, lerp(4.4, 6.12, pk)); o.rotation_euler = (math.radians(100), .55 - .1 * pk, -1.35)
    nk(T, dict(w=.85, es=1.08, pu=.72, by=.8, bt=.6, mc=-.35, mw=.7, o=.10, yaw=-.20, gx=-.75 + .3 * up, gy=.55 * up, tr=.35 * (1 - up), sweat=.5)); spikes(0, .42 * bo, T)
    p = (lerp(.16, .22, k), lerp(-1.9, -1.35, k), lerp(5.0, 5.2, k)); shoot(p, (lerp(.14, .20, k), 5.0, lerp(5.30, 5.42, k)), lerp(37, 39, k), roll=-.02, T=T); RG.set((.1, 4.9, 4.9), p, key=180, rim=520, fill=110, side=1); FACING.append(('w', N, p))
def s2(T, t, d):
    """Yeah... you like it?"""
    k = eio(t / d); bed(T, shake=.1); s_ = say('02', T); h = eio(seg(t, .30, .75)); tmh(T, up=.92, dx=.0, tilt=6, hy=30, jaw=8, lid=0, eye=1.12, gx=.95, gy=.5, y=4.75)
    nk(T, {**dict(w=.55, es=1.05, pu=.95, by=.6 + .25 * h, bt=.45, mc=.45 + .45 * h, mw=1.05, yaw=-.26 + .06 * h, tilt=-.10 * h, gx=-.85, gy=.12, blush=.7 * h, up=.04 * h), **tk('02', T, .55, .95)}); spikes(0, .05 * math.sin(T * 5), T)
    p = (lerp(1.5, 1.35, k), lerp(-.2, .35, k), lerp(4.9, 5.0, k)); shoot(p, (.88, 5.0, lerp(5.22, 5.30, k)), lerp(41, 45, k), roll=.02, T=T); RG.set((.95, 4.9, 4.9), p, key=180, rim=560, fill=110, side=1); FACING.append(('w', N, p))
def s3(T, t, d):
    """It's really nice. Oh, thanks! ... two people who do not know what to say now"""
    k = eio(t / d); bed(T, shake=.0); a = say('03', T); th = LN['04'] - CUT['s3']; nod = math.sin(seg(t, .15, 1.2) * PI * 4) * .5; aw = eio(seg(t, th + .75, th + 1.0)); tmh(T, up=.90 + .03 * nod, dx=.05 + .52 * aw, tilt=8 - 8 * aw, hy=lerp(26, 0, aw), hp=4 * nod, jaw=6 + 13 * a + 4 * aw * 0, lid=.12, eye=1.08, gx=lerp(.9, -.35, aw), gy=lerp(.45, .1, aw), lidlow=.25 * (1 - aw))
    nk(T, {**dict(w=.30, es=1.03, pu=1.0, by=.55, bt=.3, mc=.95 - .45 * aw, mw=1.15 - .3 * aw, yaw=lerp(-.22, .06, aw), gx=lerp(-.8, .55, aw), gy=.1, blush=.8, tilt=.05, up=.05 * abs(math.sin(t * 9)) * (th < t < th + .5)), **tk('04', T, .75, 1.15)}); spikes(0, .04 * math.sin(T * 4), T)
    p, l, L = CA; shoot((p[0] + .05, p[1] + .25 * k, p[2] + .15), (l[0] + .02, l[1], l[2] + .10), L + 1.2 * k, roll=0, T=T); RG.set((.2, 4.9, 4.7), p, key=190, rim=520, fill=120, side=1); FACING.append(('w', N, p))
PI = math.pi
def s4(T, t, d):
    """Anyway... RAAAH"""
    tr_ = LN['22'] - CUT['s4']; r = say('22', T) * (t > tr_ - .02); on = eio(seg(t, tr_ - .16, tr_ + .06)); a = say('05', T); k = eio(t / d); j = math.sin(T * 60); lk = math.sin(seg(t, .1, .75) * 2 * PI); bed(T, shake=on)
    tmh(T, up=.90 + .24 * on, dx=lerp(.55, .16, on), tilt=2 + 14 * on + 1.5 * j * r, hy=lerp(12 * lk, 4, on), hp=lerp(0, -6, on), jaw=6 + 12 * a + 40 * on + 2 * j * r, lid=lerp(.20, .45, on), eye=1.05 + .1 * on, gx=lerp(-.7 * lk, .2, on), gy=.0, tr=.5 * r)
    nk(T, dict(x=.16 * on, w=lerp(.45, 1.1, on), es=1.05 + .12 * on, pu=lerp(.95, .6, on), by=lerp(.5, .95, on), bt=lerp(.2, .9, on), mc=lerp(.35, -.2, on), mw=lerp(.9, 1.3, on), o=1.35 * on, yaw=-.18, gx=-.75, hs=.14 * on, tilt=.10 * on, tr=.8 * on, blush=.5 * (1 - on), sweat=on)); spikes(1.7 * max(r, .85) * on + .3 * j * r, 0, T)
    p, l, L = CA; z_ = eout(seg(t, tr_ - .05, tr_ + .25)); shoot((p[0] - .12 * z_, p[1] + .3 + .75 * z_, p[2] + .05), (l[0] - .12 * z_, l[1], l[2] + .06), L + .6, .08 * r, roll=-.03 * z_, T=T); RG.set((.1, 4.9, 4.7), p, key=190, rim=560, fill=100, side=1); FACING.append(('w', N, p))
MPOSE = dict(x=-6.35, y=-2.55, z=.02, ry=yaw_to(3.0, -1.25), w=.80, es=.98, pu=.74, lu=.28, lt=-.75, by=-.15, bt=-.95, bc=.05, mc=-.45, mw=.85, aR=-.20, sR=.72, eR=1.45)
def phone_at_ear(T, v, lift=1.0):
    """her right hand holds the phone to the ear"""
    MO.reach('L', Vector((v['x'], v['y'], 0)) + Matrix.Rotation(v['ry'], 3, 'Z') @ Vector((-1.12, -.42, 4.02)), v, pole=(-1.0, -.15, -.45)); q = mk(T, v); bpy.context.view_layer.update(); M = MO.neck.matrix_world; PHN.e.matrix_world = M @ Matrix.Translation((-.80, -.12, -.10)) @ Matrix.Rotation(-1.45, 4, 'Z') @ Matrix.Rotation(.22, 4, 'Y') @ Matrix.Scale(.62, 4); return q
def s5(T, t, d):
    """Mm-hm. Yeah. He's doing it again"""
    door(168 * TN._spring(t + .46, 2.6, .42)); k = eio(t / d); hw = LN['06'] - CUT['s5']; ys = LN['06'] + VL['06']['words'][1]['start'] - CUT['s5']; nd = .10 * bump(t - hw, .16) * (t > hw) + .10 * bump(t - ys, .16) * (t > ys); lk = eio(seg(t, ys + .35, ys + .6)); phone_at_ear(T, {**dict(MPOSE, up=-.03 - nd, tilt=.07 - .03 * k, gx=lerp(-.55, .35, lk), gy=lerp(.25, .05, lk), yaw=.10 * lk), **tk('06', T, .55, .9)})
    p = (lerp(-1.7, -2.3, k), lerp(-5.9, -5.3, k), lerp(4.5, 4.75, k)); shoot(p, (-6.25, -2.5, lerp(4.3, 4.5, k)), lerp(30, 35, k), roll=lerp(-.03, .02, k), T=T); RG.set((-6.3, -2.55, 4.4), p, key=230, rim=700, fill=100, side=-1, rc=(1.0, .78, .5)); FACING.append(('mom', MO, p))
def s6(T, t, d):
    """It's for you"""
    door(168); k = eout(seg(t, .02, .34)); q = eio(t / d); v = {**dict(MPOSE, up=-.03, tilt=-.05, gx=.25, gy=.12, lu=.34, mc=-.55), **tk('07', T, .5, .85)}; fw = Matrix.Rotation(v['ry'], 3, 'Z') @ Vector((0, -1, 0)); hnd = Vector((v['x'], v['y'], 0)) + fw * lerp(.9, 2.55, k) + Vector((0, 0, lerp(4.2, 3.95, k))) + Matrix.Rotation(v['ry'], 3, 'Z') @ Vector((-.30, 0, 0)); MO.reach('L', hnd, v, pole=(-1.0, .1, -.6)); mk(T, v)
    p = (lerp(-1.55, -1.75, q), lerp(-4.75, -4.6, q), 4.55); to = (Vector(p) - hnd).normalized(); R = to.to_track_quat('-Y', 'Z').to_matrix().to_4x4(); PHN.e.matrix_world = Matrix.Translation(hnd + fw * .40 + Vector((0, 0, -.12))) @ R @ Matrix.Rotation(-.10 + .03 * math.sin(T * 40), 4, 'Y') @ Matrix.Scale(.80, 4)
    shoot(p, (-5.45, -2.62, 4.42), lerp(31.5, 33, q), roll=.02, T=T, f=1.4, on=Vector((-5.2, -2.9, 4.4))); RG.set((-6.2, -2.55, 4.4), p, key=240, rim=700, fill=120, side=-1, rc=(1.0, .78, .5)); FACING.append(('mom', MO, p))
def tm_phone(T, k=1.0, sc=.58):
    """the phone is tiny next to his head: he holds it with two fingers at the side of the skull"""
    bpy.context.view_layer.update(); M = TM.o['head'].matrix_world; S = M.to_scale()[0]; PHN.e.matrix_world = M @ Matrix.Translation((.50, -.05, 1.86)) @ Matrix.Rotation(.62, 4, 'Z') @ Matrix.Rotation(-.16, 4, 'Y') @ Matrix.Scale(sc / S, 4); q = M @ Vector((.62, -.02, 1.78)); o = HANDS[1]; o.scale = (1.15,) * 3; o.location = q + Vector((.10, .12, -.55)); o.rotation_euler = (math.radians(180), .25, math.radians(200))
def s7(T, t, d):
    """...Hello?"""
    k = eio(t / d); a = say('08', T); s_ = eio(seg(t, .10, .40)); tms(T, x=1.2, y=-2.9, z=-.6, ry=yaw_to(-.55, -1), hp=30 - 8 * s_, ht=-6 * s_, hy=-6, bend=.24 + .03 * s_, jaw=6 + 13 * a, lid=-.35, lidlow=-.25, eye=1.28, gx=.55 * s_, gy=.1, tr=.35, reach=.2); tm_phone(T); door(168)
    bpy.context.view_layer.update(); h = TM.o['head'].matrix_world @ Vector((0, 0, 1.95)); p = h + Vector((lerp(-2.4, -2.1, k), lerp(-3.5, -3.1, k), -.35)); shoot(p, h + Vector((.10, 0, .02)), lerp(31, 34, k), roll=.03, T=T); RG.set(h, p, key=900, rim=640, fill=420, side=-1)
def s8(T, t, d):
    """Turn. (through the phone) ... Around. (from outside). The moon in the window is not the moon"""
    ta = W0('09', 1) - CUT['s8']; k = eio(t / d); a1 = eio(seg(t, .55, .9)); on = eio(seg(t, ta - .10, ta + .16)); cl = eio(seg(t, ta - .75, ta - .60)) * (1 - eio(seg(t, ta - .50, ta - .36))); door(168); sh = eio(seg(t, ta + .30, ta + .55)); H['moon'].data.energy *= .5
    tms(T, x=6.35, y=-2.0, z=-.75, ry=yaw_to(-1, -.40), bend=.22, mid=.36, hp=24, hy=10 * a1 - 34 * sh, ht=4 * a1, jaw=lerp(7, 20, sh), lid=-.35 - .15 * on, lidlow=-.3, eye=1.26 + .22 * on, gx=lerp(.1, -.95, eio(seg(t, ta + .10, ta + .30))), gy=.05, tr=.25 + .7 * on); tm_phone(T)
    zz = eio(seg(t, ta - .14, ta + .40)); C = Vector((lerp(-5.6, -5.0, k), lerp(-6.6, -6.2, k), 5.35)); eye_at((12.6, 5.45, 6.30), 9.5, gx=lerp(.25, -.05, sh), gy=.02, lid=lerp(1.0, .10, on), ry=yaw_to(-1, -.62), roll=.05, side='L', jaw=3); EYE.location = (9.1, 1.2, 8.6); EYE.rotation_euler = (Vector((12.6, 5.45, 6.2)) - EYE.location).to_track_quat('-Z', 'Y').to_euler(); EYE.data.spot_size = math.radians(110); EYE.data.energy = 90 + 1500 * on
    bpy.context.view_layer.update(); h = TM.o['head'].matrix_world @ Vector((0, 0, 1.95)); w_ = Vector((8.0, WY, WZ)); l0 = w_.lerp(h, .60) + Vector((0, 0, -.35)); l1 = w_.lerp(h, .16); shoot(C, l0.lerp(l1, zz), lerp(35, 37, k) + 19 * zz, .025 * on, roll=lerp(-.03, .03, k), T=T); RG.set(h, C, key=420, rim=640, fill=240, side=-1)
MOBILE = [o_ for o_ in D.objects if 'mobile' in o_.name.lower() or 'planet' in o_.name.lower()]; print('mobile', [o_.name for o_ in MOBILE])
def s9(T, t, d):
    """MOM?!"""
    for o_ in MOBILE: o_.hide_render = True
    k = eio(t / d); a = say('10', T); on = eout(seg(t, 0, .10)); door(168); tms(T, x=.4, y=-4.3, z=-1.3, ry=yaw_to(1, -.16), bend=.24, mid=.22, hp=22 - 12 * a, jaw=10 + 34 * a, lid=-.55, lidlow=-.45, eye=1.52, gx=0, gy=.0, tr=1.0, hs=1.3 + .10 * a); bed(T, shake=1.0); nk(T, dict(w=1.2, es=1.18, pu=.55, by=1.0, bt=.9, mc=-.3, o=.5, yaw=.55, gx=.9, tr=1, sweat=1)); spikes(0, 0, T)
    bpy.context.view_layer.update(); h = TM.o['head'].matrix_world @ Vector((0, 0, 1.95)); PHN.e.matrix_world = Matrix.Translation(h + Vector((.75, .55, -1.1 - 5.0 * t * t))) @ Matrix.Rotation(t * 9, 4, 'X') @ Matrix.Scale(.58, 4); p = h + Vector((lerp(4.1, 3.4, k), -.70, lerp(-.5, -.3, k))); shoot(p, h + Vector((0, .38, -.12)), lerp(31, 33, k), .07 * a, roll=.05 * math.sin(T * 8), T=T); RG.set(h, p, key=330, rim=700, fill=190, side=1)
def s10(T, t, d):
    """Home. NOW!"""
    a = say('11', T); tn = W0('11', 1) - CUT['s10']; hit = bump(t - tn, .22) * (t > tn); k = eio(t / d); q = eout(seg(t, tn - .06, tn + .14)); sash(eio(seg(t, tn - .17, tn - .04))); big(T, (lerp(10.2, 8.9, q), WY, lerp(5.45, 5.40, q)), yaw_to(-1, -.10), pitch=.08 - .10 * hit, roll=.03 - .05 * q, S=2.42 + .06 * q, lid=.42 - .2 * hit, lidlow=.12, gx=-.05, gy=-.18, eye=1.12 + .12 * hit, jaw=5 + 28 * a)
    FACEL.location = (5.6, WY - 1.5, WZ + 1.6); FACEL.rotation_euler = (Vector((9.5, WY, WZ)) - FACEL.location).to_track_quat('-Z', 'Y').to_euler(); FACEL.data.energy = 330
    p = (lerp(.2, .8, k), lerp(1.7, 1.9, k), lerp(5.3, 5.5, k)); shoot(p, (8.4, WY, lerp(5.65, 5.60, k)), lerp(34, 39, k), .03 * a + .13 * hit, roll=lerp(-.03, .03, k), T=T); RG.set((8.8, WY, 6.2), p, key=300, rim=420, fill=150, side=1)
def s11(T, t, d):
    """she carries him away like a cat carries her kitten"""
    sash(1); up = eio(seg(t, .0, .34)); fly = seg(t, d - .46, d - .10); f_ = fly * fly; sw = math.sin(T * 9) * .10 * (1 - f_); bed(T, shake=.4); nk(T, dict(w=1.0, es=1.12, pu=.65, by=.9, bt=.4, mc=-.1, o=.35, yaw=.10, gx=lerp(-.35, .95, f_), gy=.35, tr=.3)); x = lerp(1.3, 7.2, f_); y = lerp(-4.1, WY, f_); z = lerp(-3.0, -1.7, up) + 3.2 * f_ * (1 - .3 * f_)
    TM.pose(dict(TM.B0, x=x, y=y, z=z, ry=yaw_to(-.55, -1), bend=-.05, mid=.55, hp=40, hy=8 * math.sin(T * 7), ht=14 + 6 * sw, lid=.05, eye=1.2, gx=.2, gy=-.3, jaw=12 + 14 * say('12', T), spread=-.2, reach=.10 + .15 * math.sin(T * 13), hs=1.25), T); TM.root.rotation_euler = (0, .10 * math.sin(T * 6) + .9 * f_, yaw_to(-.55, -1)); bpy.context.view_layer.update(); nb = TM.o['neck'].matrix_world.translation.copy()
    big(T, nb + Vector((1.62, .40, 1.75)), yaw_to(-1, -.22), pitch=.34, roll=-.10 + .10 * sw, S=2.0, lid=.40, gx=-.3, gy=-.4, jaw=15, bend=.7, anc=[(17, 1.5, 3), (11.5, 2.4, 6.4)])
    FACEL.location = (-3.2, -8.3, 8.0); FACEL.rotation_euler = (Vector((1.6, -3.4, 5.6)) - FACEL.location).to_track_quat('-Z', 'Y').to_euler(); FACEL.data.energy = 900;  k = eio(t / d); p = (lerp(-1.6, -1.2, k), lerp(-14.2, -13.6, k), 5.4); shoot(p, (lerp(1.5, 2.4, f_), 0, 5.45), lerp(28, 29.5, k), .02, roll=.02, T=T); RG.set((x, y, 5.4), p, key=420, rim=1100, fill=240, side=1)
def s12(T, t, d):
    """Love the hair, sweetie!"""
    a = say('13', T); k = eio(t / d); sash(1); i_ = eout(seg(t, .0, .22)); wk = eio(seg(t, d - .55, d - .42)) * (1 - eio(seg(t, d - .22, d - .10))); big(T, (lerp(11.5, 8.6, i_), WY + .05 * math.sin(T * 3), 5.42 + .06 * math.sin(T * 6) * a), yaw_to(-1, -.12), pitch=.04, roll=lerp(-.04, .10, eio(seg(t, .3, .8))), S=2.42, gx=-.25, gy=-.30, eye=1.18, jaw=6 + 22 * a, lids=(.05 + .95 * wk, .05))
    bed(T, shake=0, xs=((XN, 1.52, .95),)); nk(T, dict(w=.9, yaw=.95, gx=.9)); spikes(0, .05 * math.sin(T * 6), T); EYE.location = (-3.5, 3.2, 8.6); EYE.rotation_euler = (Vector((.95, 5.0, 5.3)) - EYE.location).to_track_quat('-Z', 'Y').to_euler(); EYE.data.spot_size = math.radians(40); EYE.data.energy = 520; FACEL.location = (5.4, WY - 1.8, WZ + 1.9); FACEL.rotation_euler = (Vector((9.0, WY, WZ)) - FACEL.location).to_track_quat('-Z', 'Y').to_euler(); FACEL.data.energy = 360
    p = (lerp(-3.9, -3.5, k), lerp(4.95, 4.90, k), lerp(6.15, 6.10, k)); shoot(p, (8.2, lerp(2.95, 2.85, k), lerp(5.35, 5.45, k)), lerp(40, 43, k), roll=lerp(.03, -.02, k), T=T); RG.set((8.6, WY, 6.2), p, key=300, rim=420, fill=150, side=1)
def s13(T, t, d):
    """he is so proud. Mom: go to sleep"""
    k = eio(t / d); off = t > d - .13; bed(T, shake=0); nk(T, dict(w=.12, es=1.04, by=.75, bt=.2, mc=1.0, mw=1.35, blush=1.0, yaw=.05, gx=.25, up=.05, tilt=.04, o=.25)); spikes(0, .10 * math.sin(T * 7), T); q = eout(seg(t, .02, .26)); v = {**dict(MPOSE, x=lerp(-4.6, -3.20, q), y=4.05, z=.02, ry=yaw_to(.42, -1), side=.50, tilt=.02, gx=.75, gy=.1, up=0, aL=.1, sL=.1, eL=.4, aR=.1), **tk('14', T, .5, .9)}; mk(T, v); hide_arms(MO)
    p, l, L = CA; shoot((p[0] - .55, p[1] - .5 + .2 * k, p[2] + .1), (l[0] - .75, l[1], l[2] + .05), L - 1, roll=-.01, T=T); RG.set((.1, 4.8, 4.8), p, key=190 * (0.12 if off else 1), rim=520 * (.2 if off else 1), fill=110 * (.15 if off else 1), side=1); mood(.10 if off else 1.0, lamp=0 if off else None); FACING.append(('w', N, p))
def s14(T, t, d):
    """dark. ...Is she gone? -> the first picture again"""
    a = say('15', T); r = eio(seg(t, .15, .62)); k = eio(t / d); bed(T, shake=0); lk = eio(seg(t, .55, .75)); mood(.22, lamp=0, moon=.9); tmh(T, up=lerp(-1.7, .86, r), dx=lerp(-.95, -.02, eio(seg(t, .40, .75))), tilt=lerp(0, 9, r), hy=lerp(-30, 24, eio(seg(t, .60, .85))), jaw=6 + 13 * a, lid=.0, eye=1.18, gx=lerp(-.9, .9, lk), gy=.1)
    bpy.context.view_layer.update(); M = TM.o['head'].matrix_world; PLA.matrix_world = M @ Matrix.Translation((-.10, -.36, 2.56)) @ Matrix.Rotation(-.42, 4, 'X') @ Matrix.Scale(1 / 1.0, 4)
    nk(T, dict(w=lerp(-.0, .75, lk), es=1.06, pu=.85, by=lerp(.1, .7, lk), bt=.3, mc=lerp(.8, .1, lk), mw=.8, lu=lerp(.85, 0, lk), yaw=lerp(0, -.20, lk), gx=lerp(0, -.8, lk))); p, l, L = CA; shoot((p[0], p[1] + .15 * (1 - k), p[2] + .05), (l[0], l[1], l[2] + .06), L, roll=.035 * k, T=T); RG.set((.2, 4.9, 4.6), p, key=42, rim=380, fill=34, side=1, kc=(.55, .70, 1.0)); FACING.append(('w', N, p))
_t = _s[_s.index("SHOTS = [(CUT[f.__name__], f) for f in ("):].replace("(s0, s1, s2, s3, s4, s5, s6, s7a, s7b, s7c, s8, s9, s10)", "(s0, s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11, s12, s13, s14)")
exec(compile(_t.replace("MODE != 'none'", "MODE not in ('none', 'events')"), 'runner', 'exec'))
