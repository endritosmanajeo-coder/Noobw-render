# WHEN YOU WAIT FOR THE SCENE AFTER THE CREDITS (Noob W 3.0, p35). A cinema, a furry giant with a broom, 3 hours, 3 days, 1 year ... and then it is Mom. About 28 s, 13 shots, loops.
#   python3 shots.py stills [i,j] | render a b | list | none
import sys, time; sys.path.insert(0, '/home/claude/bl')
from family import *
P = '/home/claude/p35'; MODE = sys.argv[1] if len(sys.argv) > 1 else 'stills'; TL = json.load(open(P + '/build/timeline.json')); EV, CUT, LN = TL['events'], TL['cuts'], TL['lines']; END = TL['end']; INDOOR = True; VL = json.load(open(P + '/build/voices.json'))['lines']
_s = open('/home/claude/p29/shots.py').read(); W_, H_ = 720, 1280; t0 = time.time()
SC = reset_scene((W_, H_), int(os.environ.get('SPP', 4))); exec(_s[_s.index("SC.render.resolution_percentage"):_s.index("import bedroom; H = ")]); SC.cycles.max_bounces = 4
import cinema as CI, furry as FU, face3d as F3, townsfolk as TF; H = CI.build(); N = Kid('noob', TN.NOOB, 0.8); DA = make_dad(); MO = make_mom(); [F3.upgrade(k_) for k_ in (N, DA, MO)]; CL = FU.Cleaner(.95, 50000); OM = FU.old_man(N); OD = FU.old_man(DA, 1.7, 3600)
# ---- the others who wait: our own monsters, all with a beard
AUD = []
for fn, sc, x, r, chin, w, L, zz in (('the_tall_man', 1.25, -3.7, 1, (0, -.40, 1.66), .22, 1.7, 5.5), ('the_stitched_giant', 1.25, 9.7, 1, None, .42, 1.5, 5.6), ('the_hollow', 1.35, -8.5, 2, None, .36, 1.4, 6.6), ('the_many_armed', 1.35, 5.2, 2, None, .34, 1.4, 8.0), ('the_tall_man', 1.45, .9, 3, (0, -.40, 1.66), .22, 1.7, 8.0), ('the_stitched_giant', 1.35, -3.9, 3, None, .42, 1.5, 8.6)):
    Monster.FILE = fn; M_ = Monster(sc); h_ = M_.o['head']
    if chin is None:
        jw = M_.o.get('jaw'); bb = np.array([(h_.matrix_world.inverted() @ jw.matrix_world) @ Vector(q) for q in jw.bound_box]) if jw is not None and jw.type == 'MESH' else np.array([Vector(q) for q in h_.bound_box]); chin = (float(bb[:, 0].mean()), float(bb[:, 1].min()) + .16, float(bb[:, 2].min()) + .10); w = max(.18, float(np.ptp(bb[:, 0])) * .36)
    B_ = FU.beard(h_, chin, w, L, col=(('#d2cfc8', '#9a968e'), ('#c8b9a2', '#8d7c66'), ('#bfc3c9', '#83888f'))[len(AUD) % 3], n=1900, depth=.10, rad=.013, seed=len(AUD) + 3); B_.f[0].long = True; M_.pose(dict(M_.B0, x=0, y=-900, z=0, bend=.10, hp=-6), 0); bpy.context.view_layer.update(); AUD.append((M_, B_, x, r, zz - (h_.matrix_world @ Vector(chin)).z))          # zz = how high his chin is
BK, BKP = CI.bucket(H, 'bucketN', .92); BK2, BKP2 = CI.bucket(H, 'bucketC', 1.45); CRL = light('AREA', (0, -2.4, 13.6), 0, size=5, name='crowdlight'); CRL.data.color = (.80, .86, 1.0); CRL.data.spread = math.radians(46); CRL.rotation_euler = (Vector((0, 8.4, 5.4)) - CRL.location).to_track_quat('-Z', 'Y').to_euler()          # lights the rows behind, not the front row
# ---- broom, matchsticks, sleep bubble, a tree of popcorn, loose popcorn
BR = empty('broom', (0, -900, 0)); wd = mat('#a9713c', .6); obj('br_h', cyl_mesh(.075, 5.2, 16, .02).copy(), (0, 0, 2.6), (0, 0, 0), BR, wd); hb = rbox('br_b', .72, .17, -.10, .16, .06, mat('#7a4a26', .6), BR, e=5, ink=.02); bk_ = FU._ell('br_k', .68, .15, .07, wd, BR, (0, 0, -.12)); bpy.context.view_layer.update(); BF = FU.Fur(bk_, 1500, .78, c1='#e2b45c', c2='#c48f3c', tint=lambda P_, N_: np.random.default_rng(1).random(len(P_)), keep=lambda P_, N_: (N_[:, 2] < .2) * 1.0, rad=.016, seg=4, droop=2.0, jit=.18, name='bristles')
MT = [empty('match', (0, 0, 0), N.neck) for _ in range(2)]
for q, e in zip((-1, 1), MT): a = q * .2875; e.location = (.765 * math.sin(a), -.765 * math.cos(a), .672); e.rotation_euler = (0, 0, a); obj('mt_s', cyl_mesh(.026, .37, 10, .004).copy(), (0, 0, 0), (0, 0, 0), e, mat('#e8c98d', .7)); obj('mt_h', sphere_mesh(.05, 12).copy(), (0, 0, .19), (0, 0, 0), e, mat('#d42a2a', .5), scale=(1, 1, 1.3))
BU = obj('bubble', sphere_mesh(1, 32).copy(), (0, -900, 0), (0, 0, 0), None, mat('#bfe6ff', .08, .9, .12, 0, .42))
TR = empty('tree', (0, 0, 0), BK); _r = random.Random(3); TF.tube('trunk', [(-.22, .05, .95), (-.72, .10, 1.55), (-1.02, .10, 2.35), (-.86, .12, 3.3)], .12, mat('#6b4526', .8), TR, ink=.014, taper=(1.3, 1, .8, .5))
for a_, b_ in (((-1.0, .1, 2.2), (-.25, .05, 3.15)), ((-1.0, .1, 2.5), (-1.85, .15, 3.25)), ((-.92, .1, 3.0), (-.55, .25, 3.9))): TF.tube('branch', [a_, tuple((np.array(a_) + np.array(b_)) / 2 + np.array([0, 0, -.12])), b_], .06, mat('#6b4526', .8), TR, ink=.01, taper=(1.2, 1, .6))
for c_, n_, r_ in (((-.85, .1, 3.75), 26, .70), ((-.15, .05, 3.35), 14, .40), ((-1.9, .15, 3.4), 16, .46), ((-.5, .25, 4.15), 14, .42)):
    for i in range(n_): v_ = Vector([_r.gauss(0, 1) for _ in range(3)]).normalized() * r_ * _r.uniform(.7, 1); obj('leafpop', H['pop'], tuple(Vector(c_) + v_), (_r.uniform(0, 6), _r.uniform(0, 6), 0), TR, scale=(_r.uniform(.24, .36),) * 3)
FLOOR = [obj('fl', H['pop'], (_r.uniform(-9, 9), _r.uniform(-9.5, -1.6), .08), (_r.uniform(0, 6), _r.uniform(0, 6), 0), None, scale=(_r.uniform(.17, .27),) * 3) for _ in range(150)]
PC = [obj('pcf', H['pop'], (0, -900, 0), (0, 0, 0), None, scale=(_r.uniform(.17, .27),) * 3) for _ in range(120)]; PQ = [[_r.gauss(0, 1) for _ in range(6)] for _ in PC]
def burst(T, t0, srcs, vy=5.5, vz=7.0, sp=2.4, fall=-900):
    """popcorn explodes out of the buckets and is blown to the back"""
    for i, (o, q) in enumerate(zip(PC, PQ)):
        u = T - t0 - .012 * (i % 9)
        if u < 0: o.location = (0, -900, 0); continue
        c = Vector(srcs[i % len(srcs)]); v = Vector((sp * q[0], vy * (.5 + .22 * abs(q[1])) + .6 * q[1], vz * (.55 + .20 * abs(q[2])))); p_ = c + v * u + Vector((0, 0, -4.4 * u * u)); p_.z = max(p_.z, .1 + max(0, (p_.y - 1.4) / 2.9 * .75)); o.location = p_; o.rotation_euler = (9 * u * q[3], 8 * u * q[4], 7 * u * q[5])
# ---- the other world: the movie. Dark wet street, back light, smoke
MV = (0, 400, 0); obj('mv_floor', box_mesh(60, 60, .4), (0, 400, -.2), (0, 0, 0), None, mat('#1b2036', .42, .4)); obj('mv_back', box_mesh(90, .4, 50), (0, 422, 18), (0, 0, 0), None, mat('#2b2f63', .9, .1, .55)); _mv = [light('AREA', (0, 414, 9), 0, size=6, name='mv_rim'), light('AREA', (-7, 392, 7), 0, size=3, name='mv_key'), light('AREA', (8, 398, 3), 0, size=4, name='mv_side')]; _mv[0].data.color = (.62, .74, 1); _mv[1].data.color = (1, .80, .58); _mv[2].data.color = (.95, .35, .75)
for l_, tg in zip(_mv, ((0, 400, 2), (0, 400, 2.5), (0, 400, 2))): l_.rotation_euler = (Vector(tg) - l_.location).to_track_quat('-Z', 'Y').to_euler()
RAY = []
for i in range(9): a_ = (i - 4) * .21; me_ = D.meshes.new('ray'); me_.from_pydata([(-.10, 0, 0), (.10, 0, 0), (1.5, 0, 30), (-1.5, 0, 30)], [], [(0, 1, 2, 3)]); me_.materials.append(mat('#6f7bd8', .9, .1, .9, 0, .16)); o_ = obj('ray', me_, (0, 421, 1), (0, a_, 0)); RAY.append((o_, a_))
import walkers as WK; DU = WK.Dust(26) if hasattr(WK, 'Dust') else None; _d = DU.o[0].data.materials[0].node_tree.nodes['Principled BSDF']; _d.inputs['Base Color'].default_value = (.55, .62, .85, 1); _d.inputs['Alpha'].default_value = .42; _d.inputs['Emission Strength'].default_value = .05
# behind the window of the screen: the same world again, but huge
RAY2 = []
for i in range(11): a_ = (i - 5) * .20; me_ = D.meshes.new('ray2'); me_.from_pydata([(-.3, 0, 0), (.3, 0, 0), (3.2, 0, 60), (-3.2, 0, 60)], [], [(0, 1, 2, 3)]); me_.materials.append(mat('#8f9bff', .9, .1, .9, 0, .20)); RAY2.append((obj('ray2', me_, (0, -60, -6), (0, a_, 0)), a_))
obj('big_back', box_mesh(90, .4, 60), (0, -62, 10), (0, 0, 0), None, mat('#34387a', .9, .1, .75)); _bg = [light('AREA', (0, -58, 22), 0, size=16, name='bg_rim'), light('AREA', (-20, -16.5, 16), 0, size=9, name='bg_key'), light('AREA', (18, -17, 4), 0, size=9, name='bg_fill')]
for l_, tg in zip(_bg, ((0, -28, 8), (0, -28, 8), (0, -28, 6))): l_.rotation_euler = (Vector(tg) - l_.location).to_track_quat('-Z', 'Y').to_euler()
_bg[0].data.color = (.62, .74, 1); _bg[1].data.color = (1, .84, .66); _bg[2].data.color = (.95, .40, .75)
RG = TN.Rig(); RG.only(list(N.root.children_recursive) + list(DA.root.children_recursive) + list(MO.root.children_recursive) + list(CL.root.children_recursive) + [q for M_, B_, *_ in AUD for q in M_.all + [B_.f[0].o]] + [BK, BK2] + list(BK.children_recursive) + list(BK2.children_recursive) + [BR] + list(BR.children_recursive) + PC); cam = make_cam()
_rs = RG.set
def _rset(tg, p, key=300, rim=900, fill=150, **k): _rs(tg, tuple(Vector(tg) + (Vector(p) - Vector(tg)).normalized() * min(6.5, (Vector(p) - Vector(tg)).length)), key=key * 0.55, rim=rim * 0.8, fill=fill * 0.6, **k)
RG.set = _rset; SC.view_settings.exposure = -0.05
for m_ in D.materials:
    try: m_.cycles.emission_sampling = 'NONE'
    except Exception: pass
print('built', round(time.time() - t0, 1), 'objects', len(D.objects), flush=True)
exec(_s[_s.index("ENV = {}\n"):_s.index("def yaw_to")]); FACING = []; B0 = dict(TN.BODY0); B0.update(TN.Face.D0); yaw_to = lambda dx, dy: math.atan2(dx, -dy); bump = lambda t, d=.35: math.exp(-t / d) if t >= 0 else 0.0
def shoot(p, look, lens, sh=0.0, roll=0.0, T=0.0): cam_set(cam, Vector(p), Vector(look), lens, roll=roll, shake=sh, t=T)
def seg(t, a, b): return clamp((t - a) / max(1e-6, b - a))
def eio(u): u = clamp(u); return u * u * (3 - 2 * u)
def eout(u): u = clamp(u); return 1 - (1 - u) ** 3
def kid(ch, T, v, ex=None): q = {**B0, **v}; q.update(ex or {}); ch.T = T; ch.pose(q, T); ch.fc.draw(q, T); return q
def tk(k, T, mx=.9, mw=1.05): return talk(k, T, mx, mw)
def loud(k, T): return say(k, T)
def blinks(T, *ts): return max([math.exp(-((T - q) / .045) ** 2) for q in ts] + [0])
def away(*ks):
    for (r, k), e in H['seats'].items():
        on = (r, k) not in ks
        if e.get('on', True) != on:
            e['on'] = on
            for c_ in e.children: c_.hide_render = not on
CS = dict(x=4.40, y=.62, z=-1.15)                                               # where the giant sits: on two seats at once
def movie(k): [setattr(l_.data, 'energy', e_ * k) for l_, e_ in zip(_mv, (4200, 620, 700))]
def bigmovie(k): [setattr(l_.data, 'energy', e_ * k) for l_, e_ in zip(_bg, (60000, 74000, 26000))]
def park():
    for ch in (N, DA, MO): ch.root.matrix_parent_inverse = Matrix(); ch.root.location = (0, -900, 0); ch.free()
    CL.park(); [M_.park() if hasattr(M_, 'park') else setattr(M_.root, 'location', (0, -900, 0)) for M_, *_ in AUD]; [B_.set(0, 0) for _, B_, *_ in AUD]; OM.set(0, 0); OD.set(0, 0); N.fc.mdy = DA.fc.mdy = 0.0; RG.off(); CRL.data.energy = 0; away(); movie(0); bigmovie(0); CI.credits(H, 0); CI.lights(H)
    for e in (BK, BK2, BR, BU): e.parent = None; e.matrix_parent_inverse = Matrix(); e.location = (0, -900, 0); e.rotation_euler = (0, 0, 0)
    TR.scale = (.001,) * 3; [setattr(c_, 'hide_render', True) for c_ in TR.children]; [setattr(c_, 'hide_render', True) for e in MT for c_ in e.children]; [setattr(o, 'location', (0, -900, 0)) for o in PC]; WEB(0, 0)
    if DU: DU.set([], 0)
exec(open('/home/claude/p35/web.py').read())
def sit(T, v, hold_=True, grow=0.0, tree=0.0, bk=(0, -.62, 1.98)):
    """Noob in his seat with the bucket on his knees"""
    q = dict(x=0, y=.28, z=-.07, ry=yaw_to(.0, -1), lL=1.52, lR=1.52, kL=1.30, kR=1.30, aL=.75, aR=.75, eL=.9, eR=.9, sL=.10, sR=.10); q.update(v); r = kid(N, T, q); OM.set(T, grow); N.fc.mdy = 22.0 * min(1, grow * 1.8)
    bk = (bk[0], bk[1] - 1.25 * max(0, v.get('lean', 0) - .02), bk[2]); BK.location = bk; BK.rotation_euler = (0, 0, .4)
    if tree > .01: TR.scale = (tree,) * 3; [setattr(c_, 'hide_render', False) for c_ in TR.children]
    if hold_: bpy.context.view_layer.update(); [N.reach(s_, (bk[0] + sx * .78, bk[1] + .08, bk[2] + .42), None) for s_, sx in (('L', -1), ('R', 1))]
    return r
def giant(T, v, bk=None, beard_=0.0, **k):
    CL.pose({**CL.B0, **CS, **v}, T, **k)
    if bk: BK2.location = bk
def crowd(T, lean=0.0, scream=0.0, wind=(0, 0, 0), grow=1.0, lid=.45, li=1900, skip=()):
    """everybody who also waits for the scene after the credits"""
    CRL.data.energy = li
    for i, (M_, B_, x, r, zz) in enumerate(AUD):
        if i in skip: continue
        q = dict(M_.B0, x=x, y=r * CI.DY + .55, z=zz, ry=yaw_to(-x * .02, -1), bend=.10 + .16 * lean + .02 * math.sin(T * 1.1 + i), hp=-6 - 8 * lean + 14 * scream, ht=5 * math.sin(T * .9 + i * 2) * (1 - scream), lid=lid * (1 - scream) + .08 * math.sin(T * 1.7 + i), eye=1.1 + .2 * scream, jaw=5 + 34 * scream, reach=lerp(.25, (2.25, 2.0, 2.2, 1.95, 2.3, 2.1)[i], scream), spread=lerp(.2, 1.0, scream), tr=.6 * scream); M_.pose(q, T); B_.set(T, grow, wind)
    away(*[(r, k) for i_, (_, _, x, r, _) in enumerate(AUD) if i_ not in skip for k in (round(x / 2.9), round(x / 2.9 - .5), round(x / 2.9 + .5))], (0, 1), (0, 2))
def C0(k): return (lerp(.95, .55, k), lerp(-8.6, -7.4, k), lerp(3.2, 3.35, k)), (lerp(.05, .10, k), 1.2, lerp(4.35, 4.15, k)), lerp(28.0, 30.0, k)
def hook(T, up=1.0, **v):
    """the giant bends over the seat"""
    CL.pose({**CL.B0, **dict(x=.85, y=4.35, z=1.75 - 6.5 * (1 - up), lean=.27 + .03 * math.sin(T * 1.3), side=.04 * math.sin(T * .9), aL=.9, aR=.35, sL=.78, sR=.45, eL=.6, eR=.9, lid=.42, gy=.55), **v}, T); away((1, -1), (1, 0), (1, 1), (2, -1), (2, 0), (2, 1)); BR.location = (3.05, 2.6, .85); BR.rotation_euler = (-.10, .10, .3); BF.comb(T)
def s0(T, t, d):
    """HOOK: the movie is over, he does not move. Something with yellow eyes bends over him"""
    s_ = loud('01', T); op = eout(seg(t, .02, .20)); k = eio(t / d); CI.lights(H, .16, .85); CI.credits(H, .02 + .010 * t); hook(T, lid=lerp(1.0, .38, op) + .5 * blinks(T, CUT['s0'] + 1.35), low=lerp(.9, .15, op), o=.12 + .60 * s_, gx=-.05, brow=.5 * math.sin(t * 3))
    sit(T, dict(w=.95, es=1.12, pu=1.25, by=.55, mc=.75, o=.10 + .05 * math.sin(T * 9), mw=.8, gx=-.10, gy=.10, up=.10, lean=.04)); p, l, L = C0(k); shoot(p, l, L, .02 * s_, roll=lerp(.025, -.02, k), T=T); RG.set((.1, .4, 3.4), p, key=330, rim=1100, fill=130, side=1); FACING.append(('noob', N, p))
def s1(T, t, d):
    """Shhh! After the credits!"""
    s_ = loud('02', T); sh = eout(seg(t, 0, .12)); w = eio(seg(t, .62, .85)); CI.lights(H, .16, .95); CI.credits(H, .05 + .010 * t); hook(T, lid=lerp(.38, .05, w), low=.1, o=.10, gx=lerp(-.05, -.45, w), gy=lerp(.6, .05, w), brow=1.0 * w, x=1.25, z=1.55, lean=.27, sL=1.02)
    sit(T, dict(w=.85, es=1.12, pu=1.15, by=lerp(-.35, .4, w), bt=lerp(-.5, 0, w), gx=lerp(.45, -.05, w), gy=lerp(-.55, .1, w), yaw=lerp(-.30, 0, w), up=lerp(.20, .08, w), mw=.7), hold_=False, bk=(-.34, -.76, 1.98)); N.fc.draw({**B0, **dict(w=.85, es=1.12, pu=1.15, by=lerp(-.35, .4, w), bt=lerp(-.5, 0, w), gx=lerp(.45, -.05, w), gy=lerp(-.55, .1, w), mw=.7), **tk('02', T, .55, .85)}, T); bpy.context.view_layer.update(); N.reach('L', (-1.15, -.62, 2.40), None); N.reach('R', tuple(Vector((.52, -.62, 2.44)).lerp(Vector((.20, -.70, 3.40)), sh * (1 - eio(seg(t, .60, .80))))), None)
    k = eio(t / d); p = (lerp(-1.5, -1.0, k), lerp(-5.6, -4.9, k), lerp(2.9, 3.1, k)); shoot(p, (.12, .5, lerp(3.55, 3.45, k)), lerp(34, 37, k), roll=lerp(-.04, .02, k), T=T); RG.set((.0, .2, 3.3), p, key=330, rim=1000, fill=150, side=-1); FACING.append(('noob', N, p))
def s2(T, t, d):
    """the endless list. The giant sits down: two seats at once"""
    dn = eout(seg(t, .08, .42)); sq = .10 * bump(t - .30, .16) * (t > .30); CI.lights(H, .12, 1.0); CI.credits(H, .10 + .085 * t); giant(T, dict(z=lerp(.6, CS['z'], dn), sq=sq, aL=.5, aR=.5, lid=.3, gy=.0)); away((0, 1), (0, 2)); sit(T, dict(w=.9)); BK2.location = (4.35, -1.35, 2.35)
    k = eio(t / d); p = (lerp(2.1, 1.7, k), lerp(11.0, 9.8, k), lerp(8.2, 7.6, k)); shoot(p, (lerp(.6, .5, k), -14.9, lerp(5.0, 5.4, k)), lerp(23.5, 25, k), .10 * bump(t - .30, .14) * (t > .30), roll=lerp(.03, -.01, k), T=T); RG.set((1.6, .5, 3.6), p, key=60, rim=1500, fill=40, side=1)
def s3(T, t, d):
    """3 hours later. Who is Gary?"""
    a, b = loud('03', T), loud('04', T); e4 = LN['04'] - CUT['s3']; ch = abs(math.sin(T * 8)) * (1 - max(a, b)); eat = max(0, math.sin((T - CUT['s3']) * 3.1 + 2.0)) ** 2 * (1 - a); CI.lights(H, .14, .9 + .1 * math.sin(T * 2)); CI.credits(H, .36 + .010 * t); turn = eio(seg(t, .12, .40)) * (1 - eio(seg(t, e4 - .1, e4 + .2)))
    giant(T, dict(lid=.30 + .5 * blinks(T, CUT['s3'] + 1.9), low=.12, o=.10 + .55 * a + .22 * ch * (t < .25), gx=lerp(.05, -.75, turn), gy=lerp(.0, .45, turn), brow=.8 * turn, bt=.4 * turn, side=-.06 * turn, aL=.95, aR=lerp(1.0, 1.75, eat), eL=1.0, eR=lerp(.9, 1.5, eat), sL=.12, sR=lerp(.05, -.25, eat))); BK2.location = (4.35, -2.15, .55); away((0, 1), (0, 2))
    sit(T, dict(w=.62, es=1.08, lu=.22, by=.1, bt=.2, mc=.05, gx=.0, gy=.0, bags=.35, mw=.8, yaw=0), **{}); N.fc.draw({**B0, **dict(w=.62, es=1.08, lu=.24 + .6 * blinks(T, CUT['s3'] + .9), by=.1, bt=.2, mc=.05, bags=.35, mw=.8), **tk('04', T, .45, .8)}, T)
    k = eio(t / d); p = (lerp(1.2, 1.6, k), lerp(-11.6, -10.4, k), lerp(3.3, 3.5, k)); shoot(p, (lerp(2.35, 2.2, k), 0, lerp(3.35, 3.25, k)), lerp(26.5, 28.5, k), roll=lerp(-.015, .015, k), T=T); RG.set((1.8, -.2, 3.4), p, key=330, rim=1100, fill=150, side=1); FACING.append(('noob', N, p))
def s4(T, t, d):
    """3 days later: matchsticks"""
    CI.lights(H, .10, .8); CI.credits(H, .55 + .010 * t); sn = .5 + .5 * math.sin(t * 4.4 - 1.2); giant(T, dict(lid=1.0, low=.85, o=.10 + .20 * sn, side=-.10, lean=-.06, x=4.42, z=-1.75 + .05 * sn, cap=.10, gy=.3, brow=-.5)); away((0, 1), (0, 2)); BU.location = (3.30, -1.95, 2.95); BU.scale = (.10 + .42 * sn,) * 3; tw = .05 * math.sin(T * 31) * (.4 + .6 * math.sin(T * 3) ** 2)
    sit(T, dict(w=1.0, es=1.10, pu=.75, lu=.02, bags=1.0, by=-.1, bt=.5, mc=-.35, mw=.8, wv=.6, gx=.03 * math.sin(T * 40), tilt=.05 + tw, up=.04, tr=.18, sweat=.0)); [setattr(c_, 'hide_render', False) for e in MT for c_ in e.children]
    k = eio(t / d); p = (lerp(.2, .5, k), lerp(-8.4, -7.4, k), lerp(3.2, 3.3, k)); shoot(p, (lerp(2.05, 1.95, k), 0, lerp(3.35, 3.35, k)), lerp(26.5, 28.5, k), roll=lerp(.03, -.02, k), T=T); RG.set((.3, .1, 3.3), p, key=330, rim=1000, fill=150, side=-1); FACING.append(('noob', N, p))
def s5(T, t, d):
    """1 year later. They all wait"""
    a, b = loud('05', T), loud('06', T); u = eio(seg(t, .0, .30)); bk = eio(seg(t, .95, d - .25)); CI.lights(H, .10, .75); CI.credits(H, .80 + .012 * t); crowd(T, lid=.40); giant(T, dict(lid=.55, low=.2, o=.10 + .5 * a, gx=lerp(.0, -.6, eio(seg(t, .4, .7)) * (1 - eio(seg(t, 2.4, 2.8)))), gy=.25, brow=-.4, aL=.6, aR=.6)); BK2.location = (4.35, -2.15, .55)
    sit(T, dict(w=.60, lu=.40, es=1.02, by=.3, bt=.5, mc=.1, bags=.8), grow=1.0, tree=.25 + .75 * u); N.fc.draw({**B0, **dict(w=.60, lu=.40 + .5 * blinks(T, CUT['s5'] + .6), es=1.02, by=.3, bt=.5, mc=.1, bags=.8), **tk('06', T, .6, .8)}, T); WEB(1, T)
    p = (lerp(1.5, -.4, bk), lerp(-9.0, -13.6, bk) + .6 * (1 - eio(seg(t, 0, .6))), lerp(3.4, 7.2, bk)); shoot(p, (lerp(1.7, .6, bk), lerp(.2, 4.6, bk), lerp(3.45, 3.9, bk)), lerp(29, 23, bk), roll=lerp(-.02, .02, bk), T=T); RG.set((1.6, -.2, 3.4), p, key=235, rim=1000, fill=120, side=1); FACING.append(('noob', N, p))
def s6(T, t, d):
    """the list ends. Black. Everybody leans forward"""
    off = t > .46; ln = eio(seg(t, .55, .85)); CI.lights(H, .10 * (1 - ln), 0.10 if off else .9); CI.black(H) if off else CI.credits(H, .965 + .035 * eio(seg(t, 0, .40))); crowd(T, lean=1.4 * ln, skip=(3, 4, 5)); giant(T, dict(lean=.16 * ln, lid=.2)); sit(T, dict(lean=.20 * ln, w=.9), grow=1.0, tree=1.0); BK2.location = (4.35, -2.15, .55)
    k = eio(t / d); p = (lerp(.6, .4, k), lerp(8.0, 7.2, k), lerp(6.6, 6.2, k)); shoot(p, (.5, -15, lerp(5.0, 5.4, k)), lerp(24, 25.5, k), roll=lerp(-.02, .0, k), T=T); RG.set((1.0, .5, 3.6), p, key=20, rim=900, fill=20, side=1)
def s7(T, t, d):
    """BRAAAM. In the movie somebody lands"""
    hit = .26; y0 = 4.6; f = seg(t, 0, hit); dn = f * f; r = eio(seg(t, .72, 1.12)); im = bump(t - hit, .14) * (t > hit); movie(1 + 1.6 * im); z = lerp(y0, 0, dn) if t < hit else 0; cr = (1 - r) * (t >= hit) + .7 * f * (t < hit)
    kid(MO, T, dict(x=0, y=400, z=z - 1.10 * cr, ry=yaw_to(.30 * cr, -1), lL=1.75 * cr, kL=1.95 * cr, lR=-.55 * cr, kR=1.75 * cr, lean=.80 * cr, aL=lerp(1.0, .3, r), eL=.0, sL=-.05, aR=lerp(-1.5, .3, r), sR=.75, eR=.2, up=-.55 * cr + .45 * eio(seg(t, .55, .85)), w=.62, bt=-1.1, by=-.5, mc=-.7, lt=-.5, lu=lerp(.93, .16, eio(seg(t, .55, .75))), sq=.10 * im))
    if t >= hit - .02: bpy.context.view_layer.update(); MO.root.location.z += max(0, .30 - min(MO.shoe[q_].matrix_world.translation.z for q_ in 'LR'))          # her slippers stand on the floor, not in it
    for i, (o_, a_) in enumerate(RAY): o_.rotation_euler = (0, a_ + .05 * math.sin(T * .8 + i), 0)
    if DU: DU.set([(CUT['s7'] + hit, 0, 400, 3.0)], T)
    k = eio(t / d); p = (lerp(1.6, 1.0, k), lerp(392.6, 394.2, k), lerp(.7, 1.1, k)); shoot(p, (0, 400, lerp(2.0, 2.7, k)), lerp(26, 30, k), .28 * im, roll=lerp(.06, -.03, k), T=T); RG.set((0, 400, 2.4), p, key=70, rim=1100, fill=30, side=1); FACING.append(('mom', MO, p))
def s8(T, t, d):
    """on the big screen: Noob ... and then right into our face: it's ... BEDTIME"""
    s_ = loud('07', T); cutb = LN['07'] - CUT['s8'] + VL['07']['words'][1]['start'] - .16
    if t >= cutb:
        u = t - cutb; D_ = d - cutb; k = eio(u / D_); w2 = LN['07'] - CUT['s8'] + VL['07']['words'][2]['start'] - cutb; hb = bump(u - w2, .28); movie(1.15 + .8 * hb); bigmovie(0); CRL.data.energy = 0; CI.lights(H, 0, 0)
        kid(MO, T, dict(x=0, y=400, z=.02, ry=yaw_to(.05, -1), aL=.45, aR=.45, sL=.95, sR=.95, eL=1.75, eR=1.75, lean=.06 + .10 * hb, w=.70 + .30 * hb, bt=-1.15, by=-.55, mc=-.6, mw=1.0, lt=-.5, lu=.10, up=.02, tilt=-.04 * hb, hs=.05 * hb), tk('07', T, 1.05, 1.15)); [setattr(o_, 'rotation_euler', (0, a_ + .10 * math.sin(T * 1.1 + i), 0)) for i, (o_, a_) in enumerate(RAY)]
        p = (lerp(.5, .3, k), lerp(395.6, 396.9, k), lerp(3.0, 3.25, k)); shoot(p, (0, 400, lerp(3.95, 4.15, k)), lerp(32, 38, k), .05 + .26 * hb, roll=lerp(-.04, .05, k), T=T); RG.set((0, 400, 3.6), p, key=130, rim=1200, fill=70, side=1); FACING.append(('mom', MO, p)); return
    H['scr'].hide_render = True; bigmovie(1.0); [setattr(o_, 'rotation_euler', (0, a_ + .10 * math.sin(T * .7 + i * .4), 0)) for i, (o_, a_) in enumerate(RAY2)]; CI.lights(H, 0, 1.05 + .15 * math.sin(T * 7), (.80, .72, 1.0)); crowd(T, lean=1.2, lid=.05, skip=(3, 4, 5)); giant(T, dict(lean=.14, lid=.0)); sit(T, dict(lean=.16, w=.9), grow=1.0, tree=1.0); BK2.location = (4.35, -2.15, .55); S_ = 5.2; w = VL['07']['words']; h1 = bump(t - (LN['07'] - CUT['s8'] + w[0]['start']), .25); h2 = bump(t - (LN['07'] - CUT['s8'] + w[2]['start']), .30)
    kid(MO, T, dict(x=0, y=-29, z=-15.6 + .15 * math.sin(T * 1.2), s=S_, ry=yaw_to(.03, 1), aL=.45, aR=.45, sL=.95, sR=.95, eL=1.75, eR=1.75, lean=.05 + .06 * eio(seg(t, 1.2, 2.2)), w=.62, bt=-1.1, by=-.5, mc=-.6, mw=.95, lt=-.5, lu=.14, up=-.06), tk('07', T, .8, 1.05))
    k = eio(t / d); p = (lerp(.7, .3, k), lerp(8.4, 5.6, k), lerp(6.9, 5.7, k)); shoot(p, (.25, -15, lerp(5.7, 6.5, k)), lerp(24, 26, k), .06 * h1 + .10 * h2, roll=lerp(.02, -.015, k), T=T); RG.set((1.0, .5, 3.6), p, key=20, rim=700, fill=20, side=1)
def s9(T, t, d):
    """AAAAAH! The wind of her voice blows through the beards"""
    a = eout(seg(t, 0, .10)); W_ = (.4 * math.sin(T * 6), 3.4 * a + .8 * math.sin(T * 13), 2.0 * a); fl = 1 - eio(seg(t, d - .3, d)); CI.lights(H, .05, 1.5 + .5 * math.sin(T * 31), (.82, .70, 1.0)); crowd(T, scream=a, wind=W_, lid=0); giant(T, dict(lid=0, low=0, o=1.05 * a, pu=.75, brow=1.4, x=4.40 + .42 * a, aL=2.75, aR=2.6, sL=-.20, sR=-.50, eL=.35, eR=.5, side=.07 * a + .04 * math.sin(T * 25), cap=.25 * a, gy=-.1), wind=(0, 1.5 * a, .4)); BK2.location = (4.35, -2.15, .55)
    q = sit(T, dict(w=1.1, es=1.12, pu=.7, by=1.0, bt=.8, mc=-.2, o=1.15 * a, mw=1.25, pp=.95 * a * (1 - .3 * eio(seg(t, .9, 1.4))), aL=2.75, aR=2.95, sL=.4, sR=.10, eL=.35, eR=.25, tr=.6, z=.10 * abs(math.sin(T * 14))), hold_=False, grow=1.0); OM.set(T, 1.0, W_); u = max(0, t - .02); fz = 1.98 + 3.4 * u - 4.6 * u * u; BK.location = (-1.75 * (1 - math.exp(-5 * u)), -.62 - 1.7 * min(u, 1.05), max(.45, fz)); BK.rotation_euler = (2.0 * min(u, 1.0), -1.7 * min(u, 1.0), .4 + u); burst(T, CUT['s9'] + .03, [(0, -.6, 3.0), (4.35, -2.1, 2.4), (0, -.6, 3.0), (-2.9, 6.0, 4.6)])
    k = eio(t / d); p = (lerp(.9, 1.4, k), lerp(-8.6, -10.6, k), lerp(3.5, 4.0, k)); shoot(p, (lerp(2.15, 2.4, k), 1.0, lerp(3.75, 4.05, k)), lerp(24.5, 23.5, k), .10 * a, roll=.05 * math.sin(T * 8) * a, T=T); RG.set((1.4, -.2, 3.5), p, key=300, rim=1100, fill=140, side=1); FACING.append(('noob', N, p))
def s10(T, t, d):
    """MOM WILL RETURN"""
    CI.lights(H, .08, .9, (1.0, .82, .60)); CI.card(H, ('MOM', 210), ('WILL RETURN', 132)); burst(T, CUT['s9'] + .55, [(x, y, 7.5) for x, y in ((-5, 2), (0, 4), (5, 1), (-2, -3), (3, -4), (7, 5))], vy=1.0, vz=1.5, sp=1.6); k = eio(t / d); im = bump(t, .12)
    p = (lerp(-.5, -.2, k), lerp(8.4, 6.6, k), lerp(5.9, 5.8, k)); shoot(p, (0, -15, lerp(6.1, 6.2, k)), lerp(25, 27, k), .10 * im, roll=lerp(.02, 0, k), T=T)
def s11(T, t, d):
    """he stands there with his broom. Every. Single. Time."""
    s_ = loud('08', T); sw = math.sin(t * 5.2) * (t < .5) + math.sin(2.6) * 0; lk = eio(seg(t, .34, .60)); CI.lights(H, .75, .35); CI.black(H); w = VL['08']['words']; nod = sum(bump(t - (LN['08'] - CUT['s11'] + q['start']), .16) for q in w); CL.pose({**CL.B0, **dict(x=.3, y=-2.4, z=0, ry=yaw_to(-.10, -1), lid=.62 - .06 * nod, low=.22, o=.10 + .55 * s_, gx=lerp(-.3, .0, lk), gy=lerp(.6, .0, lk), brow=-.6, bt=.6, lean=.08 + .05 * nod, side=.05 * sw - .05 * lk, aL=.45, aR=.85 + .22 * sw, sL=.15, sR=.10, eL=.4, eR=.85, cap=.10)}, T); BR.location = (2.1 + .75 * sw, -4.85, .95); BR.rotation_euler = (.16, .18 + .16 * sw, -.25); BF.comb(T)
    k = eio(t / d); p = (lerp(-.7, -.2, k), lerp(-14.0, -12.4, k), lerp(3.0, 3.3, k)); shoot(p, (.5, -2, lerp(3.9, 4.1, k)), lerp(30, 32, k), roll=lerp(-.02, .015, k), T=T); RG.set((.2, -2.6, 4.2), p, key=380, rim=1000, fill=190, side=1)
def s12(T, t, d):
    """Wait! There's a second one! He sits down again ... the lights go out ... and behind him"""
    s_ = loud('09', T); j = seg(t, .06, .40); up = eout(seg(t, .0, .16)); si = eio(seg(t, .16, .42)); e = eio(seg(t, 1.55, d - .06)); CI.lights(H, lerp(.75, .16, eio(seg(t, 1.0, 1.7))), lerp(.4, .85, e)); CI.credits(H, .012)
    u2 = eio(seg(t, 1.95, d - .05)); hook(T, up=eio(seg(t, 1.45, d - .08)), lid=1.0, low=.9, o=.12, gx=-.05, aL=lerp(2.75, .9, u2), aR=lerp(2.75, .35, u2), sL=lerp(-.45, .78, u2), sR=lerp(-.45, .45, u2)); v = dict(x=lerp(-2.4, 0, si), y=lerp(-1.0, .28, si), z=lerp(lerp(-1.8, 1.2, up), -.07, eio(seg(t, .22, .46))) + .16 * bump(t - .46, .10) * (t > .46), w=lerp(.7, .95, e), es=1.12, pu=1.25, by=.6, mc=.9, gx=lerp(.55, -.10, e), gy=lerp(-.05, .10, e), yaw=lerp(-.25, 0, e), up=lerp(.02, .10, e), lean=.04, mw=.95)
    sit(T, v); f_ = dict(v, **tk('09', T, .85, 1.1)); f_.update(dict(o=.10, mw=.8, mc=.75) if e > .8 else {}); N.fc.draw({**B0, **{q: a for q, a in f_.items() if q in B0}}, T); BK.location = (N.root.location.x, lerp(-2.15, -.62, si), 1.98 + max(0, N.root.location.z + .07) * .9); [N.reach(q, (BK.location.x + sx * .74, BK.location.y + .08, BK.location.z + .42), None) for q, sx in (('L', -1), ('R', 1))]
    k = eio(seg(t, .55, d - .04)); a_, l_, L_ = C0(0.0); p = tuple(Vector((-.9, -6.4, 3.0)).lerp(Vector(a_), k)); shoot(p, tuple(Vector((-.1, .2, 3.35)).lerp(Vector(l_), k)), lerp(31, L_, k), roll=lerp(-.02, .025, k), T=T); RG.set((.1, .4, 3.4), p, key=330, rim=1100, fill=130, side=1); FACING.append(('noob', N, p))
_t = _s[_s.index("SHOTS = [(CUT[f.__name__], f) for f in ("):].replace("(s0, s1, s2, s3, s4, s5, s6, s7a, s7b, s7c, s8, s9, s10)", "(s0, s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11, s12)")
exec(compile(_t.replace("MODE != 'none'", "MODE not in ('none', 'events')"), 'runner', 'exec'))
