# THE MONSTER'S MOM (Noob W 2.0, p34). The Tall Man's gigantic mother puts her head through the door. Dad: nope. Mom: ... the same face mask. About 24.5 s, 13 shots, loops.
#   python3 shots.py stills [i,j] | render a b | list | none
import sys, time; sys.path.insert(0, '/home/claude/bl')
from family import *
P = '/home/claude/p34'; MODE = sys.argv[1] if len(sys.argv) > 1 else 'stills'; TL = json.load(open(P + '/build/timeline.json')); EV, CUT, LN = TL['events'], TL['cuts'], TL['lines']; END = TL['end']; INDOOR = True; VL = json.load(open(P + '/build/voices.json'))['lines']
_s = open('/home/claude/p29/shots.py').read(); W_, H_ = 720, 1280; t0 = time.time()
SC = reset_scene((W_, H_), int(os.environ.get('SPP', 4))); exec(_s[_s.index("SC.render.resolution_percentage"):_s.index("import bedroom; H = ")]); SC.cycles.max_bounces = 4
import living, monstermom as MMO; H = living.build(); N = Kid('noob', TN.NOOB, 0.8); DA = make_dad(); MO = make_mom(); import face3d as F3; [F3.upgrade(k_) for k_ in (N, DA, MO)]; Monster.FILE = 'the_tall_man'; TM = Monster(.95); PL = make_plunger(); GH = MMO.GiantHead(2.55); m = H['mats']
# ---- the two photos, beards, a wall clock, confetti
def photo(name):
    K = Kit_('photo_' + name); mt = mat('#fbf8f0', .6); im = bpy.data.images.load(f'{P}/tech/baby_{name}.png'); x = D.materials.new('photo_' + name); x.use_nodes = True; nt = x.node_tree; b = nt.nodes['Principled BSDF']; ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = im; nt.links.new(ti.outputs['Color'], b.inputs['Base Color']); nt.links.new(ti.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .22; b.inputs['Roughness'].default_value = .45
    e = empty('ph_' + name, (0, -900, 0)); w, h = 1.5, 1.8; me = D.meshes.new('ph_' + name); me.from_pydata([(-w / 2, -.021, -h / 2), (w / 2, -.021, -h / 2), (w / 2, -.021, h / 2), (-w / 2, -.021, h / 2)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(name='UVMap'); [setattr(uv.data[i], 'uv', q) for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; me.materials.append(x); o = D.objects.new('ph_' + name, me); bpy.context.scene.collection.objects.link(o); o.parent = e
    k = rbox('ph_back' + name, w / 2, .02, -h / 2, h / 2, .02, mt, e, e=9, ink=.022); return e
Kit_ = lambda n: None
PH = {n: photo(n) for n in ('monster', 'noob')}
wool = cloth('#f4f2ec', 'beard', folds=.8, scale=6.0)
def beard(parent, loc, w, S=1.0):
    e = empty('beard', loc, parent); o = loft('beard_m', [(.16, w * .80, .10, 0), (.05, w * 1.0, .16, -.02), (-.25, w * .98, .20, -.03), (-.7, w * .84, .20, -.03), (-1.2, w * .60, .17, 0), (-1.7, w * .34, .12, .03), (-2.05, w * .12, .06, .06), (-2.15, w * .03, .02, .07)], wool, e, n=60, e=2.4, ink=.014); TN.plush(o, .045, 5, 7.0); e.scale = (0, 0, 0); return e
BN = beard(N.neck, (0, -.60, .02), .60); BT = beard(TM.o['head'], (0, -.42, 1.70), .40)
import townsfolk as TF
JAW = empty('oldjaw', (0, 0, .5), N.neck)
def _jw(o): o.location.z -= .5; return o
for sx in (-1, 1):                                                         # beard round the mouth, never over it
    for a_, z_, r_ in ((1.16, .40, .15), (1.0, .22, .19), (.80, .06, .21), (.54, -.06, .22), (.26, -.12, .22)): _jw(TF.ball('old_beard', r_, TF.on_head(sx * a_, z_, .57), wool, JAW, (1, .8, 1.05), ink=.012))
    TF.tube('old_mu', [TF.on_head(sx * a_, z_ - .5, TF.HR + .07) for a_, z_ in ((.02, .52), (.18, .50), (.36, .465), (.54, .43), (.70, .44))], .075, wool, JAW, ink=.012, taper=(.9, 1.15, 1.1, .8, .35))
    _jw(TF.ball('old_brow', .10, TF.on_head(sx * .36, 1.02, TF.HR + .05), wool, JAW, (1.75, .7, .8), rot=(0, sx * .22, 0), ink=.012))
# 3. a cobweb between the two boys, with somebody living in it
_wc = D.curves.new('cobweb', 'CURVE'); _wc.dimensions = '3D'; _wc.bevel_depth = .012; _wc.bevel_resolution = 0; WEB = D.objects.new('cobweb', _wc); bpy.context.scene.collection.objects.link(WEB); _wc.materials.append(mat('#f6f6ff', .6)); NW = 9
for _ in range(2 + 8 + 4): _q = _wc.splines.new('POLY'); _q.points.add(NW * 8 if _ >= 10 else NW - 1)
SPI = empty('spider', (0, -900, 0)); _bk = mat('#1a1820', .35, .4); obj('sp_b', sphere_mesh(.10, 20).copy(), (0, 0, 0), (0, 0, 0), SPI, _bk); [obj('sp_e', sphere_mesh(.036, 14).copy(), (sx * .042, -.078, .035), (0, 0, 0), SPI, mat('#ffffff', .3)) for sx in (-1, 1)]; [obj('sp_p', sphere_mesh(.017, 10).copy(), (sx * .040, -.108, .032), (0, 0, 0), SPI, _bk) for sx in (-1, 1)]
[TF.tube('sp_l', [(sx * .06, 0, .02), (sx * (.15 + .02 * i), -.03 + .05 * (i - 1), .09 - .03 * i), (sx * (.19 + .02 * i), -.03 + .07 * (i - 1), -.06 - .02 * i)], .011, _bk, SPI, ink=0) for sx in (-1, 1) for i in range(3)]
WB = ((-.25, -.28, 1.78), (-.31, -.18, 2.55))                                # where it is tied to the monster's head: lower, upper
def web(k, T):
    on = k > .02; WEB.hide_render = not on; [setattr(c_, 'hide_render', not on) for c_ in SPI.children_recursive]
    if not on: SPI.location = (0, -900, 0); return
    bpy.context.view_layer.update(); A_, B_ = N.neck.matrix_world, TM.o['head'].matrix_world; a1, a0 = A_ @ Vector((.98, -.05, 1.18)), A_ @ Vector((.94, -.10, .28)); b1, b0 = B_ @ Vector(WB[1]), B_ @ Vector(WB[0]); sg = .03 * math.sin(T * 5)
    top = [a1.lerp(b1, i / (NW - 1)) - Vector((0, 0, (.16 + sg) * math.sin(math.pi * i / (NW - 1)))) for i in range(NW)]; bot = [a0.lerp(b0, i / (NW - 1)) + Vector((0, 0, (.14 - sg) * math.sin(math.pi * i / (NW - 1)))) for i in range(NW)]
    am, bm = a0.lerp(a1, .5), b0.lerp(b1, .5); C_ = am.lerp(bm, .48) - Vector((0, .02, .06)); ends = [a1, top[NW // 2], b1, bm, b0, bot[NW // 2], a0, am]; L_ = [top, bot] + [[C_.lerp(e_, i / (NW - 1)) for i in range(NW)] for e_ in ends]
    for q in (.24, .44, .64, .84):
        R_ = []; K_ = [C_.lerp(e_, q) for e_ in ends]
        for i in range(8):
            for j in range(NW): u_ = j / NW; m_ = K_[i].lerp(K_[(i + 1) % 8], u_); R_.append(m_.lerp(C_, .16 * math.sin(math.pi * u_)))
        L_.append(R_ + [R_[0]])
    for sp, pts in zip(_wc.splines, L_): sp.points.foreach_set('co', [c_ for p_ in pts for c_ in (*p_, 1.0)])
    _wc.bevel_depth = .013 * k; _wc.update_tag(); y_ = .10 + .10 * math.sin(T * 2.3); SPI.location = C_ + Vector((.02, -.10, -y_)); SPI.rotation_euler = (0, .12 * math.sin(T * 3.1), 0); SPI.scale = (k,) * 3
def beards(k):
    for e, s in ((BN, .92), (BT, .62)): e.scale = (s * min(1, k * 1.6), s, s * k) if k > .02 else (0, 0, 0); [setattr(c, 'hide_render', k <= .02) for c in e.children_recursive]
    JAW.scale = (lerp(.80, 1.0, min(1, k * 1.8)),) * 3; [setattr(c, 'hide_render', k <= .02) for c in JAW.children_recursive]; N.fc.mdy = 26.0 * min(1, k * 1.8)
CK = empty('clock', (1.55, 6.86, 7.35)); obj('ck_rim', cyl_mesh(1.02, .16, 56, .03), (0, 0, 0), (math.pi / 2, 0, 0), CK, mat('#7b4a2c', .5)); obj('ck_face', cyl_mesh(.88, .18, 56, .01), (0, -.02, 0), (math.pi / 2, 0, 0), CK, mat('#fff8ea', .5)); HM_ = []
for l_, w_ in ((.50, .055), (.74, .035)): h_ = empty('ck_h', (0, -.125, 0), CK); rbox('ck_hm', w_, .012, -.08, l_, .01, mat('#1c1a22', .4), h_, e=6, ink=0); HM_.append(h_)
for i in range(12): a_ = i * math.pi / 6; rbox('ck_t', .026, .012, .70, .80, .008, mat('#1c1a22', .4), CK, loc=(0, -.118, 0), rot=(0, a_, 0), e=6, ink=0)
def clock(hours): HM_[1].rotation_euler = (0, hours * 2 * math.pi, 0); HM_[0].rotation_euler = (0, hours * 2 * math.pi / 12, 0)
for o_ in list(D.objects):
    if o_.name.startswith('bd_pictures'): o_.hide_render = False
CF = []; rr = random.Random(8)
for i in range(46): c_ = ('#ff5fa2', '#ffd23c', '#35c6c0', '#7b4bb3', '#ffffff')[i % 5]; o_ = obj('conf', sphere_mesh(.10, 8), (0, -900, 0), (0, 0, 0), None, mat(c_, .6), scale=(1, .18, .7)); o_.rotation_mode = 'XYZ'; CF.append((o_, [rr.uniform(-1, 1) for _ in range(7)]))
def confetti(T, t0, c, sp=7.5):
    for o_, q in CF:
        u = T - t0
        if u < 0 or u > 2.2: o_.location = (0, -900, 0); continue
        v = Vector((sp * q[0], sp * .35 * q[1] - 1.5, 6.5 + 4 * q[2])); g = 1 - math.exp(-2.6 * u); o_.location = Vector(c) + v * g / 2.6 * 1.5 + Vector((0, 0, -2.6 * u * u * .6)); o_.rotation_euler = (9 * u * q[3], 8 * u * q[4], 7 * u * q[5])
RG = TN.Rig(); RG.only(list(N.root.children_recursive) + list(DA.root.children_recursive) + list(MO.root.children_recursive) + TM.all + [PL] + list(PL.children) + [q for o in GH.all for q in [o] + list(o.children)] + [q for e in PH.values() for q in e.children]); cam = make_cam()
for o_ in H['front']: o_.visible_camera = False
_rs = RG.set
def _rset(tg, p, key=300, rim=900, fill=150, **k): _rs(tg, tuple(Vector(tg) + (Vector(p) - Vector(tg)).normalized() * min(6.5, (Vector(p) - Vector(tg)).length)), key=key * 0.55, rim=rim * 0.8, fill=fill * 0.6, **k)
RG.set = _rset; SC.view_settings.exposure = -0.05
for m_ in D.materials:
    try: m_.cycles.emission_sampling = 'NONE'
    except Exception: pass
HALL_E = H['hall'].data.energy; LMP = [(H[k], H[k].data.energy, tuple(H[k].data.color)) for k in ('lamp', 'moon', 'fill', 'floorlamp')]; print('built', round(time.time() - t0, 1), 'objects', len(D.objects), flush=True)
exec(_s[_s.index("ENV = {}\n"):_s.index("def yaw_to")]); FACING = []; B0 = dict(TN.BODY0); B0.update(TN.Face.D0); yaw_to = lambda dx, dy: math.atan2(dx, -dy); bump = lambda t, d=.35: math.exp(-t / d) if t >= 0 else 0.0
def shoot(p, look, lens, sh=0.0, roll=0.0, T=0.0): cam_set(cam, Vector(p), Vector(look), lens, roll=roll, shake=sh, t=T)
def seg(t, a, b): return clamp((t - a) / max(1e-6, b - a))
def eio(u): u = clamp(u); return u * u * (3 - 2 * u)
def eout(u): u = clamp(u); return 1 - (1 - u) ** 3
def mood(k=1.0, lamp=1.0, moon=None, mc=None):
    for o_, e_, c_ in LMP: o_.data.energy = e_ * (lamp if o_ is H['floorlamp'] else moon if (o_ is H['moon'] and moon is not None) else k); o_.data.color = mc if (o_ is H['moon'] and mc) else c_
def park():
    for ch in (N, DA, MO): ch.root.matrix_parent_inverse = Matrix(); ch.root.location = (0, -900, 0); ch.free()
    TM.root.matrix_parent_inverse = Matrix(); TM.park(); GH.park(); PL.parent = None; PL.location = (0, -900, 0); RG.off(); mood(); H['door'].rotation_euler = (0, 0, 0); H['hall'].data.energy = 0; beards(0); web(0, 0); clock(3.0); FUR(False)
    for e in PH.values(): e.location = (0, -900, 0); e.rotation_euler = (0, 0, 0); e.scale = (1, 1, 1)
    for o_, _ in CF: o_.location = (0, -900, 0)
def door(deg): H['door'].rotation_euler = (0, 0, math.radians(deg)); H['hall'].data.energy = HALL_E * clamp(deg / 25)
def kid(ch, T, v, ex=None): q = {**B0, **v}; q.update(ex or {}); ch.T = T; ch.pose(q, T); ch.fc.draw(q, T); return q
def tall(T, **v): q = dict(TM.B0); q.update(v); TM.pose(q, T); return q
def tk(k, T, mx=.9, mw=1.05): return talk(k, T, mx, mw)
def both_(*a): d = {}; [d.update(q) for q in a]; return d
walk = lambda T, sp=1.0, ph=0.0: (lambda s_, c_: dict(z=.10 * abs(c_), lL=.62 * s_, lR=-.62 * s_, kL=.35 * max(0, -s_), kR=.35 * max(0, s_), aL=-.45 * s_, aR=.45 * s_))(math.sin(T * 8 * sp + ph), math.cos(T * 8 * sp + ph))
DX, DY = -8.0, -2.62; ANC = [(-15.0, DY - 1.0, 6.5), (-11.6, DY - .2, 5.4)]
def big(T, loc, ry, pitch=0, roll=0, sq=0, anc=None, bend=.9, S=None, wob=0.0, say_=0.0, **f):
    GH.place(loc, ry, pitch, roll, sq, S); GH.face(**{**dict(lid=.20, eye=1.15, jaw=4 + 26 * say_), **f}); GH.neck(anc or ANC, bend, T_=T, wob=wob)
def loud(k, T): return say(k, T)
def blinks(T, *ts): return max([math.exp(-((T - q) / .045) ** 2) for q in ts] + [0])
# the pose that opens and closes the film: she looks in through the door
def C0(k): return (lerp(.75, .05, k), lerp(-2.70, -2.66, k), lerp(4.45, 4.35, k)), (-7.4, DY, lerp(3.55, 3.65, k)), lerp(26.0, 28.5, k)
def boys(T, fear=1.0, hop=0.0, scream=0.0, joy=0.0, look=0.0, pop=0.0):
    """Noob left, the Tall Man right, faces to us. fear / joy / scream 0..1, look = pupils try to see what is behind them"""
    tr = .8 * fear; j = math.sin(T * 23); kid(N, T, dict(x=-4.55, y=DY - 1.22, z=-1.02 + hop, ry=yaw_to(1, -.06), w=lerp(1.05, .15, joy) + .15 * scream, es=1.18, pu=lerp(1.0, .62, fear), by=lerp(.5, .95, fear), bt=.9 * fear, mc=lerp(-.8, 1.0, joy), mw=1.1, o=.30 * fear + .85 * joy + .95 * scream, gx=.85 * look, gy=.12 * look, tr=tr, aL=lerp(.9, 2.7, max(joy, scream)), aR=lerp(.9, 2.7, max(joy, scream)), eL=.9 * (1 - joy), eR=.9 * (1 - joy), sL=.25, sR=.25, lL=1.5 * (1 - min(1, hop * 3)), lR=1.5 * (1 - min(1, hop * 3)), hs=.06 * scream, sweat=.6 * fear, pp=pop)); tall(T, x=-4.45, y=DY + 1.22, z=-3.30 + 1.15 * hop, ry=yaw_to(1, .06), lid=lerp(.0, .55, joy), eye=lerp(1.15, 1.30, max(fear, scream)), jaw=6 + 5 * fear * abs(j) + 34 * scream + 24 * joy, gx=-.8 * look, hp=-4 + 10 * scream, ht=4 * j * scream, tr=tr, hs=1.05, reach=.3 * joy)
def s0(T, t, d):
    """HOOK: her face fills the door behind the boys. Where... is my son?"""
    door(118); s_ = loud('01', T); q = eio(seg(t, .05, .30)); w = LN['01'] + VL['01']['words'][3]['start'] - CUT['s0']; e = eio(seg(t, w - .05, w + .12)); big(T, (lerp(-7.7, -6.7, eio(t / d)), DY + .10 * math.sin(T * 2.2), 3.55 + .06 * math.sin(T * 3)), yaw_to(1, -.04), pitch=.10 - .06 * e, roll=lerp(-.10, .12, eio(seg(t, .5, 1.3))) - .10 * e, lid=lerp(.10, .30, q) + .9 * blinks(T, CUT['s0'] + .52) - .28 * e, gx=lerp(-.1, .55, eio(seg(t, .3, .6))) * (1 - e), gy=-.25, eye=1.18 + .14 * e, say_=s_, sq=-.03 * s_)
    boys(T, look=eio(seg(t, .25, .45)) * (1 - eio(seg(t, .95, 1.1))), pop=.75 * eout(seg(t, w - .03, w + .07)) * (1 - eio(seg(t, w + .22, w + .50)))); k = eio(t / d); p, l, L = C0(k); shoot(p, l, L, .05 * s_ + .10 * bump(t - w, .2) * (t > w), roll=lerp(.03, -.02, k), T=T); RG.set((-6.0, DY, 3.6), p, key=430, rim=1200, fill=230, side=1); FACING.append(('noob', N, p))
def s1(T, t, d):
    """Dad: wrong house. He closes the door. On her face."""
    c = CUT['s1']; en = eio(seg(t, 0, .34)); se = seg(t, .34, .46); cl = eio(seg(t, LN['02'] - c + .72, LN['02'] - c + 1.02)); hit = bump(t - (LN['02'] - c + 1.02), .16) * (t > LN['02'] - c + 1.02); door(lerp(118, 75, cl) + 5 * hit * abs(math.cos(t * 40))); s_ = 0
    big(T, (-6.75, DY - .55 * cl, 3.55), yaw_to(1, -.10), pitch=.02, roll=-.05 - .12 * cl, sq=.0, lid=.12 + .25 * cl, gx=lerp(.0, .15, se), gy=.1, jaw=5 + 10 * hit, eye=1.15 + .2 * hit)
    w_ = walk(T, 1.6) if t < .34 else {}; v = dict(x=lerp(-.2, -2.95, en), y=lerp(-4.0, -3.10, en), z=.02, ry=lerp(yaw_to(-1, -.4), yaw_to(-.62, -1), en), yaw=-.30 * se, w=lerp(1.0, 1.28, se), es=1.12, pu=lerp(1.0, .6, se), by=lerp(-.2, 1.0, se), bt=lerp(-.7, .8, se), mc=lerp(.6, -.5, se), aL=lerp(2.5, 1.65 * cl + .3, eio(seg(t, .46, .70))), sL=.25, aR=.3, lean=lerp(.12, -.14, se) + .10 * cl, tr=.5 * se, gx=-.45 * se, pp=eout(seg(t, .37, .46)) * (1 - eio(seg(t, .66, .90)))); v.update({q: a for q, a in w_.items() if q in ('lL', 'lR', 'kL', 'kR', 'z')}); kid(DA, T, v, tk('02', T, .7, 1.0)); moustache(DA, lerp(.8, -.6, se)); (hold(DA, 'L', PL, rx=math.pi - .2) if t < .9 else None)
    if t >= .9: u = t - .9; PL.location = (-3.0, -4.6, max(.45, 3.2 - 9 * u * u)); PL.rotation_euler = (1.5 * min(1, u * 3), 0, .4)
    k = eio(t / d); p = (lerp(-2.6, -3.3, k), lerp(-9.6, -8.6, k), lerp(3.3, 3.6, k)); shoot(p, (lerp(-4.5, -4.9, k), -2.8, lerp(3.7, 3.8, k)), lerp(24, 26, k), .07 * hit, roll=lerp(-.03, .03, k), T=T); RG.set((-5.0, -3.0, 3.9), p, key=380, rim=1000, fill=190, side=1)
def s2(T, t, d):
    """slippers. It is... three... A.M."""
    c = CUT['s2']; s_ = loud('03', T); st = eio(seg(t, 0, .42)); w_ = walk(T, 1.5) if t < .42 else {}; W3 = [LN['03'] + q['start'] - c for q in VL['03']['words']]; hit = max(bump(t - q, .10) * (t > q) for q in (W3[2], W3[3])); door(66)
    v = dict(x=lerp(4.4, 1.5, st), y=-2.9, z=.02, ry=yaw_to(-1, -.28), w=lerp(.55, .62, st) + .25 * hit, es=1.0, bt=-1.0, by=-.45, mc=-.8, mw=.95, lt=-.5, lu=.12, sL=.95, eL=1.75, aL=.45, sR=.95, eR=1.75, aR=.45, hs=-.05 * hit, tilt=lerp(0, -.08, eio(t / d)), gx=-.25); v.update({q: a for q, a in w_.items() if q in ('lL', 'lR', 'kL', 'kR', 'z')}); kid(MO, T, v, tk('03', T, .8, 1.05))
    k = eio(seg(t, .0, d)); p = (lerp(-3.6, -1.7, k), lerp(-4.7, -4.0, k), lerp(2.2, 3.7, k)); shoot(p, (lerp(2.2, 1.6, k), -2.8, lerp(2.7, 4.38, k)), lerp(24, 33.5, k), .03 * hit, roll=lerp(.04, -.03, k), T=T); RG.set((1.6, -2.9, 4.0), p, key=360, rim=1000, fill=170, side=-1); FACING.append(('mom', MO, p))
def s3(T, t, d):
    """western: eyes, eyes"""
    door(100); h = d / 2
    if t < h: u = t / h; kid(MO, T, dict(x=-1.2, y=DY, z=.02, ry=yaw_to(-1, 0), w=lerp(.60, .42, u), es=1.0, bt=-1.1, by=-.5, mc=-.7, lt=-.6, gx=0, tilt=.02)); p = (-3.9, DY - .50, 4.60); shoot(p, (-1.2, DY, lerp(4.72, 4.80, u)), lerp(38, 50, eio(u)), roll=-.05, T=T); RG.set((-1.2, DY, 4.3), p, key=330, rim=1000, fill=120, side=1); big(T, (-9.5, DY, 3.6), yaw_to(1, 0))
    else: u = (t - h) / h; big(T, (-6.0, DY, 3.6), yaw_to(1, -.05), pitch=.04, lid=lerp(.35, .58, u), lidlow=.3 * u, gx=0, gy=-.10, eye=1.15); p = (-1.6, DY - .7, 4.6); shoot(p, (-6.0, DY, lerp(5.0, 5.05, u)), lerp(50, 66, eio(u)), roll=.05, T=T); RG.set((-5.6, DY, 4.9), p, key=360, rim=1000, fill=130, side=-1)
def s4(T, t, d):
    """...the same green mask"""
    door(100); c = CUT['s4']; a, b = loud('04', T), loud('05', T); t5 = LN['05'] - c; so = eio(seg(t, .30, .75)); near = eio(seg(t, 0, t5)); fr = eio(seg(t, t5 - .15, t5 + .15)); big(T, (lerp(-5.5, -4.85, near), DY, 3.75 + .05 * math.sin(T * 3)), yaw_to(.80, -.75), pitch=.05 + .05 * a, roll=.14 * so - .10 * fr, lid=lerp(.45, .06, so), gx=.05, gy=-.12 + .2 * math.sin(T * 3) * so * (1 - fr), eye=lerp(1.12, 1.25, so), say_=a, jaw=4 + 24 * a)
    kid(MO, T, dict(x=-.80, y=DY - .1, z=.02, ry=yaw_to(-.55, -1), yaw=-.32 * (1 - fr), gx=-.5 * (1 - fr), w=lerp(.55, .98, eio(seg(t, .55, 1.1))), es=1.02, bt=lerp(-1.0, .15, eio(seg(t, .6, 1.2))), by=lerp(-.45, .5, eio(seg(t, .6, 1.2))), mc=lerp(-.7, .8, fr), mw=1.0, gy=.25, tilt=-.10 * so + .16 * fr, aR=lerp(.45, 1.75, fr), eR=lerp(1.75, 1.7, fr), sR=lerp(.95, .35, fr), aL=.45, sL=.95, eL=1.75, lean=.06 * near), tk('05', T, .8, 1.1))
    k = eio(t / d); p = (lerp(-2.9, -3.0, k), lerp(-9.8, -8.5, k), lerp(3.6, 3.9, k)); shoot(p, (lerp(-2.95, -2.85, k), DY, lerp(3.75, 4.15, k)), lerp(23, 26, k), roll=lerp(.03, -.03, k), T=T); RG.set((-2.9, DY, 4.1), p, key=360, rim=1000, fill=190, side=1); FACING.append(('mom', MO, p))
def s5(T, t, d):
    """AAAAH! best friends"""
    door(100); s_ = loud('06', T); j = math.sin(T * 31); b_ = abs(math.sin(T * 13)); confetti(T, CUT['s5'] + .05, (-3.0, DY - .6, 3.4)); big(T, (-4.9, DY, 3.9 + .35 * b_), yaw_to(1, -.45), pitch=-.10, roll=.12 * j, lid=.0, eye=1.32, gx=.2, gy=.05, jaw=28 + 6 * j, sq=-.05 * b_, wob=.03)
    kid(MO, T, dict(x=-1.25, y=DY - .1, z=.02 + .30 * b_, ry=yaw_to(-1, -.75), w=1.15, es=1.1, by=.8, bt=.3, mc=.9, o=1.15, mw=1.25, aL=2.5 + .3 * j, aR=2.5 - .3 * j, sL=.4, sR=.4, blush=.7, sq=-.05 * b_))
    kid(N, T, dict(x=-4.30, y=-7.2, z=-1.0, ry=yaw_to(.12, -1), w=.75, es=1.1, by=.7, bt=.8, mc=-.8, o=.6, aL=2.45, aR=2.45, eL=1.6, eR=1.6, sL=.55, sR=.55, tr=.8)); tall(T, x=-1.70, y=-7.2, z=-3.3, ry=yaw_to(-.1, -1), hp=-4, lid=.55, jaw=14, spread=.2, tr=.9)
    k = eio(t / d); p = (-3.0, lerp(-11.6, -11.0, k), 3.7); shoot(p, (-3.0, DY, lerp(3.65, 3.8, k)), lerp(24, 27, k), .06, roll=.03 * math.sin(T * 9), T=T); RG.set((-3.0, -4.0, 4.0), p, key=380, rim=1000, fill=200, side=1)
SX, SY, SZ = 2.05, 4.55, .52                                                # Mom's place on the sofa
def FUR(off):
    for o_ in [H['stand']] + list(H['vase'].children_recursive): o_.hide_render = off
def moms(T, a=0.0, b=0.0, **k):
    """Mom sits on the sofa, the giant head lies next to her on its long neck"""
    door(118); anc = [(-13.0, DY - .4, 5.2), (-9.4, DY, 4.6), (-6.2, -1.2, 3.0), (-4.0, .6, 1.8)]; FUR(True); big(T, (-1.70, 3.0, 3.30 + .06 * math.sin(T * 2.6)), k.get('gry', yaw_to(.62, -1)), pitch=.02 + .06 * a, roll=k.get('roll', .10 + .05 * math.sin(T * 3.1)), anc=anc, bend=.55, lid=k.get('lid', .10), gx=k.get('ggx', .35), gy=k.get('ggy', -.1), say_=a, jaw=4 + 24 * a)
    kid(MO, T, {**dict(x=SX, y=SY, z=SZ, ry=k.get('mry', yaw_to(-.35, -1)), w=.95, es=1.0, by=.4, bt=.15, mc=.8, mw=1.05, lL=1.45, lR=1.45, kL=1.2, kR=1.2, aL=.8, aR=.8, blush=.4, tilt=.05 * math.sin(T * 2.4), gx=k.get('mgx', -.3)), **k.get('mom', {})}, dict(o=.15 + .8 * b, mw=1.05 + .15 * b) if b > .08 else None)
def s6(T, t, d):
    """look! my little baby"""
    a = loud('07', T); k = eio(t / d); moms(T, a, 0, mom=dict(aL=1.75, sL=.05, eL=.35, aR=1.55, sR=.05, eR=.5, gy=.3)); e = PH['monster']; rs = eio(seg(t, .15, .55)); e.location = (lerp(1.3, .75, rs), SY - 1.95, lerp(2.4, 3.35, rs)); e.rotation_euler = (lerp(-.9, -.12, rs), .06 * math.sin(T * 5), lerp(-.2, -.10, rs)); e.scale = (.92,) * 3
    p = (lerp(.3, .15, k), lerp(-4.6, -3.4, k), lerp(3.9, 3.8, k)); shoot(p, (.15, 4.0, 3.55), lerp(25, 27.5, k), roll=lerp(-.02, .02, k), T=T); RG.set((.2, 3.6, 3.8), p, key=340, rim=900, fill=190, side=1)
def pic(T, t, d, n):
    e = PH[n]; e.location = (0.4, -3.0, 3.6); k = eout(seg(t, 0, .18)); e.scale = (lerp(.6, 1, k),) * 3; e.rotation_euler = (0, .05 * math.sin(t * 9) * math.exp(-t * 2) - .04, 0); s_ = eio(t / d); p = (lerp(.4, .42, s_), lerp(-7.2, -6.6, s_), lerp(3.65, 3.72, s_)); shoot(p, (.4, -3.0, lerp(3.60, 3.68, s_)), lerp(44, 47, s_), roll=lerp(.05, -.03, s_), T=T); RG.set((.4, -3.0, 3.6), p, key=160, rim=300, fill=140, side=1); mood(.8)
def s6b(T, t, d): pic(T, t, d, 'monster')
def s6c(T, t, d):
    """MOOOM!"""
    s_ = loud('08', T); u = eio(seg(t, .0, .16)); moms(T, .25 * abs(math.sin(T * 9)), 0); tall(T, x=.55, y=-2.6, z=-.35, ry=yaw_to(.05, -1), bend=.10 + .10 * s_, mid=-.2 * u, hp=lerp(-4, 14, u), ht=6 * math.sin(T * 11) * u, lid=lerp(.1, .45, u), eye=1.2, jaw=6 + 40 * s_, reach=lerp(.2, 1.25, u), spread=lerp(.2, -.5, u), hs=1.12, tr=.4 * s_)
    k = eio(t / d); p = (lerp(.9, .6, k), lerp(-9.0, -7.9, k), lerp(4.6, 5.2, k)); shoot(p, (.55, -2.6, lerp(4.7, 5.3, k)), lerp(30, 38, k), .05 * s_, roll=lerp(-.06, .06, k), T=T); RG.set((.55, -2.8, 5.2), p, key=340, rim=1100, fill=150, side=1)
def s7(T, t, d):
    """Noob laughs. Mom takes out another photo"""
    lf = abs(math.sin(T * 17)); k = eio(t / d); moms(T, 0, 0, mom=dict(mc=.95, w=.75, gx=.1, aR=lerp(.8, 1.95, eio(seg(t, .30, .55))), sR=.12, eR=.2), ggx=.6); e = PH['noob']; rs = eio(seg(t, .30, .55)); bpy.context.view_layer.update(); e.location = (2.95, SY - 2.0, lerp(1.6, 3.95, rs)); e.rotation_euler = (-.10, -.08, .16); e.scale = (1.05,) * 3
    kid(N, T, dict(x=-1.05, y=-2.9, z=.02, ry=yaw_to(.12, -1), w=.32, es=1.05, by=.6, mc=1.0, o=.9 + .25 * lf, mw=1.35, aL=.75, eL=1.3, sL=.15, aR=.75, eR=1.3, sR=.15, lean=.12 * lf, hs=.06 * lf, blush=.4, tear=.3))
    p = (lerp(.55, .75, k), lerp(-9.0, -8.2, k), lerp(3.2, 3.4, k)); shoot(p, (lerp(.25, .40, k), -2.0, lerp(3.2, 3.45, k)), lerp(26, 28, k), roll=lerp(.02, -.02, k), T=T); RG.set((.1, -3.0, 3.2), p, key=340, rim=1000, fill=170, side=1); FACING.append(('noob', N, p))
def s7b(T, t, d):
    """his picture ... MOOOM!"""
    h = .46
    if t < h: pic(T, t, h, 'noob'); return
    u = t - h; s_ = loud('09', T); PH['noob'].location = (0, -900, 0); moms(T, .3 * abs(math.sin(T * 9)), 0); k = eio(u / (d - h)); kid(N, T, dict(x=.1, y=-3.0, z=.02, ry=yaw_to(.05, -1), w=.05, es=1.15, by=.6, bt=1.0, mc=-.9, o=.3 + 1.0 * s_, mw=1.35, aL=2.2, aR=2.2, eL=.9, eR=.9, sL=.35, sR=.35, blush=1.0, hs=.10 * s_, tilt=.05 * math.sin(T * 23), tear=.8)); p = (.1, lerp(-6.9, -6.1, k), lerp(3.15, 3.3, k)); shoot(p, (.1, -3.0, lerp(3.15, 3.35, k)), lerp(30, 36, k), .06 * s_, roll=.04 * math.sin(T * 7), T=T); RG.set((.1, -3.0, 3.3), p, key=340, rim=1000, fill=170, side=1); FACING.append(('noob', N, p))
def s8(T, t, d):
    """years later"""
    c = CUT['s8']; t10 = LN['10'] - c; t11 = LN['11'] - c; f_ = loud('11', T); da = (T - c) * 2.1; dn = .5 + .5 * math.cos(da * 2 * math.pi); g = eio(seg(t, .15, t10 + .6)) * .55 + .45 * eio(seg(t, t10 + .5, t11)); bl = lambda ph: max(0, math.sin(T * 15 + ph)) * (.5 + .5 * math.sin(T * 3.1 + ph)); on5 = t11 <= t < t11 + 1.0
    moms(T, f_ if on5 else .75 * bl(0), f_ if on5 else .8 * bl(2.1), gry=yaw_to(.05, -1) if on5 else yaw_to(.85, -.6), mry=yaw_to(-.05, -1) if on5 else yaw_to(-.75, -.75), lid=.02 if on5 else .15, mgx=0 if on5 else -.2, ggx=0 if on5 else .3, mom=dict(aL=.8 + .5 * math.sin(T * 9), aR=.8 + .5 * math.sin(T * 7.3))); clock(3 + 11 * eio(t / d) * 5); mood(lerp(.42, .95, dn), lamp=lerp(1.25, .5, dn), moon=lerp(.9, 2.6, dn), mc=(lerp(.40, 1.0, dn), lerp(.60, .82, dn), lerp(1.0, .52, dn))); beards(g)
    lk = eio(seg(t, t10 - .1, t10 + .1)); jp = bump(abs(t - t11 - .06), .12); kid(N, T, dict(x=-1.15, y=-3.2, z=-1.04, ry=yaw_to(.12, -1), w=lerp(.45, .55, lk) + .5 * jp, es=1.05, lu=.35, by=.2, bt=.9, mc=-.7, bags=.8 * g, sz=1, lL=1.5, lR=1.5, aL=.5, aR=.5, tilt=lerp(.10, -.02, lk), yaw=.35 * lk * (1 - eio(seg(t, t11 - .3, t11))), lean=.10 + .02 * math.sin(T * 2)), tk('10', T, .55, .9)); tall(T, x=1.95, y=-2.8, z=-2.45, ry=yaw_to(-.10, -1), bend=.42, mid=.3, hp=-30 + 3 * math.sin(T * 2), ht=-8, lid=.55 - .5 * jp, jaw=6, reach=.45, spread=.2, eye=1.15, gx=-.1)
    web(eio(seg(t, t10 - .3, t10 + .5)), T); k = eio(t / d); p = (lerp(.5, .45, k), lerp(-10.4, -9.2, k), lerp(3.0, 3.1, k)); shoot(p, (.16, -1.0, lerp(3.22, 3.12, k)), lerp(27, 29, k), roll=lerp(-.015, .015, k), T=T); RG.set((.4, -3.2, 2.6), p, key=260, rim=800, fill=150, side=1); FACING.append(('noob', N, p))
def s9(T, t, d):
    """bye! ... OH! Did I tell you about- NOOO. Ends in the first picture"""
    c = CUT['s9']; t12 = LN['12'] - c; t13 = LN['13'] - c; s_ = loud('12', T); s13 = loud('13', T); out = eio(seg(t, .04, .50)); bk = eout(seg(t, t12 - .12, t12 + .06)); en = eio(seg(t, d - .50, d - .04)); x = lerp(lerp(-6.9, -11.0, out), lerp(-6.5, -7.7, en), bk); door(lerp(lerp(118, 2, eio(seg(t, .32, .62))), 118, eout(seg(t, t12 - .13, t12 + .02)))); hit = bump(t - t12, .2) * (t > t12)
    big(T, (x, DY + .10 * math.sin(T * 2.2) * en, 3.55 + .15 * hit), yaw_to(1, -.04), pitch=.10 * en + .05 * (1 - bk), roll=lerp(.14 * math.sin(T * 6) * (1 - bk), -.10, en), lid=lerp(lerp(.25, .0, bk), .10, en), eye=lerp(1.12 + .18 * bk, 1.18, en), gx=lerp(.25 * bk, -.1, en), gy=-.25, say_=s_, jaw=4 + 26 * max(s_, .5 * (1 - out)), anc=[(-17.0, DY - 1.0, 6.5), (min(-11.6, x - 3.2), DY - .2, 5.2)]); GH.show(out < .97 or bk > .02)
    joy = eio(seg(t, .52, .68)) * (1 - eio(seg(t, t12 - .02, t12 + .08))); boys(T, fear=max(eio(seg(t, t12, t12 + .10)), 1 - eio(seg(t, .45, .60))), hop=.75 * abs(math.sin((t - .56) * 11)) * joy, scream=s13 * (1 - en) * (t > t13 - .05), joy=joy, pop=eout(seg(t, t12 - .02, t12 + .08)) * (1 - eio(seg(t, t12 + .30, t12 + .60))))
    k = eio(t / d); p, l, L = C0(0.0); shoot(p, l, L, .10 * hit + .05 * s13 * (1 - en), roll=.03, T=T); RG.set((-6.0, DY, 3.6), p, key=430, rim=1200, fill=230, side=1); FACING.append(('noob', N, p))
_t = _s[_s.index("SHOTS = [(CUT[f.__name__], f) for f in ("):].replace("(s0, s1, s2, s3, s4, s5, s6, s7a, s7b, s7c, s8, s9, s10)", "(s0, s1, s2, s3, s4, s5, s6, s6b, s6c, s7, s7b, s8, s9)")
exec(compile(_t.replace("MODE != 'none'", "MODE not in ('none', 'events')"), 'runner', 'exec'))
