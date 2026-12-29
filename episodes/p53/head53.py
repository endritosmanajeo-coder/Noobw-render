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

