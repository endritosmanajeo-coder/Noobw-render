# HE'S IN EVERY PHOTO OF ME (p54, 30 Dec 2026). Mystery -> laugh -> cry -> love. Three sets: A bedroom at night + photo album, B living room + snowy garden, C the town in rain and sun.
#   SET=B python3 shots.py stills 7 | render 7 8 | events        env: PCT, SPP, FR=.15,.5,.85, PRE=FAST
import sys, time, os, json; sys.path[:0] = ['/home/claude/bl', '/home/claude/p29', '/home/claude/p54']
from family import *; import soundfile as sf
P = '/home/claude/p54'; MODE = sys.argv[1] if len(sys.argv) > 1 else 'stills'; SET = os.environ.get('SET', 'B'); TL = json.load(open(P + '/build/timeline.json')); CUT, LN = TL['cuts'], TL['lines']; END = TL['end']; INDOOR = SET != 'C'; VL = json.load(open(P + '/build/voices.json'))['lines'] if os.path.exists(P + '/build/voices.json') else {}
_s = open('/home/claude/p29/shots.py').read(); W_, H_ = 720, 1280; t0 = time.time(); SC = reset_scene((W_, H_), int(os.environ.get('SPP', 4))); exec(_s[_s.index("SC.render.resolution_percentage"):_s.index("import bedroom; H = ")]); SC.cycles.max_bounces = 4
import newkid as NK, face3d as F3, little as LI, album as AL, townsfolk as TF, bmesh; PI = math.pi
if SET == 'A': import bedroom; H = bedroom.build()
elif SET == 'B': import living; H = living.build()
else: import bigtown as BT; H = BT.build(cars=False)
print('set', SET, round(time.time() - t0, 1), flush=True)
TM = Monster(1.55); sub = TM.o['head'].modifiers.new('sm', 'SUBSURF'); sub.levels = 1; sub.render_levels = 1; TM.o['head'].modifiers.move(len(TM.o['head'].modifiers) - 1, 0); [setattr(p_, 'use_smooth', True) for p_ in TM.o['head'].data.polygons]
HANDS = []
for sd in 'LRLR': o = D.objects.new('tm_grip' + sd, TM.o['hand.' + sd].data); bpy.context.scene.collection.objects.link(o); o.rotation_mode = 'XYZ'; o.location = (0, -900, 0); HANDS.append(o)
SKINM = TM.o['forearm.L'].data.materials[0]
class Noodle:
    """one of his long arms, as long as it has to be: set([p0..p3], r0, r1)"""
    N, K = 18, 40
    def __init__(s, name='noodle'):
        F = [(i * s.N + j, i * s.N + (j + 1) % s.N, (i + 1) * s.N + (j + 1) % s.N, (i + 1) * s.N + j) for i in range(s.K - 1) for j in range(s.N)]; me = D.meshes.new(name); me.from_pydata([(0, 0, 0)] * (s.N * s.K), [], F); me.materials.append(TM.o['upperarm.L'].data.materials[0]); me.materials.append(SKINM); [(setattr(p, 'use_smooth', True), setattr(p, 'material_index', 1 if s.K * .53 < p.index // s.N < s.K - 4 else 0)) for p in me.polygons]; s.o = D.objects.new(name, me); bpy.context.scene.collection.objects.link(s.o); add_ink(s.o, .016)
        uv = me.uv_layers.new(name='UVMap'); [setattr(uv.data[li], 'uv', ((l.vertex_index % s.N) / s.N, (l.vertex_index // s.N) / s.K)) for li, l in enumerate(me.loops)]
    def set(s, pts, r0=.24, r1=.15, T=0.0):
        P0 = [Vector(p) for p in pts]; n = len(P0); C = []
        for i in range(s.K):                                                            # Catmull-Rom through the points
            u = i / (s.K - 1) * (n - 1); k = min(n - 2, int(u)); f = u - k; a, b, c, d = P0[max(0, k - 1)], P0[k], P0[k + 1], P0[min(n - 1, k + 2)]; C.append(.5 * ((2 * b) + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3))
        V = []; up = Vector((.13, .22, .96)).normalized()
        for i, c in enumerate(C):
            t = (C[min(s.K - 1, i + 1)] - C[max(0, i - 1)]).normalized(); x = t.cross(up); x = x.normalized() if x.length > .02 else Vector((1, 0, 0)); y = x.cross(t).normalized(); up = y; u = i / (s.K - 1); r = r0 + (r1 - r0) * u; r *= 1 + .16 * math.exp(-((u - .5) / .07) ** 2)
            for j in range(s.N): a = 2 * PI * j / s.N; V.append(c + x * (r * math.cos(a)) + y * (r * math.sin(a)))
        s.o.data.vertices.foreach_set('co', np.array([tuple(v) for v in V], np.float32).ravel()); s.o.data.update(); s.o.location = (0, 0, 0); return C[-1], (C[-1] - C[-4]).normalized()
    def park(s): s.o.location = (0, -900, 0)
ND = [Noodle('noodle1'), Noodle('noodle2')]
def hand_to(o, pos, F, N, k=1.3): z = -Vector(F).normalized(); y = Vector(N); y = (y - y.dot(z) * z).normalized(); x = y.cross(z); o.matrix_world = Matrix.LocRotScale(Vector(pos), Matrix((x, y, z)).transposed(), Vector((k,) * 3))
ARMO = {sd: [TM.o[n] for n in TM.o if n.endswith('.' + sd) and any(q in n for q in ('upperarm', 'forearm', 'hand'))] for sd in 'LR'}
def tarm(sd, wrist, F, N, elbow, k=1.2, on=True):
    """one of his arms goes exactly to a place: wrist = world point, F = where the fingers point, N = where the palm looks, elbow = world point"""
    i = 0 if sd == 'L' else 1; [setattr(o, 'hide_render', on) for o in ARMO[sd]]
    if not on: ND[i].park(); HANDS[i].location = (0, -900, 0); return
    sh = bone('upperarm.' + sd); w = Vector(wrist); e = Vector(elbow); hand_to(HANDS[i], w, F, N, k); ND[i].set([sh, sh.lerp(e, .55) + (e - sh.lerp(w, .5)) * .10, e, e.lerp(w, .5) + (e - sh.lerp(w, .5)) * .06, w], .20 * k / 1.2, .13 * k / 1.2)
def arms_free(): [setattr(o, 'hide_render', False) for sd in 'LR' for o in ARMO[sd]]; [n.park() for n in ND]; [setattr(o, 'location', (0, -900, 0)) for o in HANDS]
exec(open('/home/claude/p51/props51.py').read().split('# ---- confetti')[0].replace("f'{P}/build/{name}.png'", "f'/home/claude/p54/build/{name}.png'"))
RG = TN.Rig(); cam = make_cam(); EV = dict(foc=6.0, ap=0.0); TRK = {}
FACEL = light('AREA', (0, -900, 0), 0, (.62, .74, 1.0), 3.0, name='face_l'); FACEL.visible_camera = False; WARM = light('AREA', (0, -900, 0), 0, (1.0, .72, .40), 1.6, name='warm_l'); WARM.visible_camera = False; EYE = light('SPOT', (0, -900, 0), 0, (1.0, .93, .76), .35, name='eye_l'); EYE.data.spot_size = math.radians(50); EYE.data.spot_blend = .55; EYE.visible_camera = False
ENV = {}
for k_ in LN:
    try: a_, sr_ = sf.read(f'{P}/v/final_{k_}.wav'); m_ = a_ if a_.ndim == 1 else a_.mean(1); n_ = sr_ // 24; e_ = np.array([np.sqrt((m_[i:i + n_] ** 2).mean()) for i in range(0, len(m_), n_)]); ENV[k_] = e_ / (np.percentile(e_, 96) + 1e-9)
    except Exception: ENV[k_] = np.zeros(1)
def say(k, T, gain=1.0): i = (T - LN[k]) * 24; e = ENV[k]; return float(min(1.0, gain * e[int(i)])) if 0 <= i < len(e) else 0.0
def talk(k, T, mx=0.8, mw=1.0): a = say(k, T); return dict(o=0.12 + mx * a, mw=mw * (0.9 + 0.2 * math.sin(T * 31)), wv=0.0) if a > 0.10 else {}
FACING = []; B0 = dict(TN.BODY0); B0.update(TN.Face.D0); yaw_to = lambda dx, dy: math.atan2(dx, -dy); bump = lambda t, d=.35: math.exp(-t / d) if t >= 0 else 0.0
def seg(t, a, b): return clamp((t - a) / max(1e-6, b - a))
def eio(u): u = clamp(u); return u * u * (3 - 2 * u)
def eout(u): u = clamp(u); return 1 - (1 - u) ** 3
def ein(u): u = clamp(u); return u ** 3
def spring(t, f=2.6, d=5.0): return 1 - math.exp(-d * t) * math.cos(2 * PI * f * t) if t > 0 else 0.0
def V3(a, b, k): return Vector(a).lerp(Vector(b), k)
def path(t, K):
    """smooth way through [(time, point), ...]"""
    if t <= K[0][0]: return Vector(K[0][1])
    if t >= K[-1][0]: return Vector(K[-1][1])
    k = max(i for i in range(len(K)) if K[i][0] <= t); P_ = [Vector(q[1]) for q in K]; T_ = [q[0] for q in K]; h = T_[k + 1] - T_[k]; u = (t - T_[k]) / h; m = lambda i: (P_[min(len(K) - 1, i + 1)] - P_[max(0, i - 1)]) / max(1e-6, T_[min(len(K) - 1, i + 1)] - T_[max(0, i - 1)]) if 0 < i < len(K) - 1 else Vector((0, 0, 0)); return P_[k] * (2 * u ** 3 - 3 * u ** 2 + 1) + m(k) * h * (u ** 3 - 2 * u ** 2 + u) + P_[k + 1] * (-2 * u ** 3 + 3 * u ** 2) + m(k + 1) * h * (u ** 3 - u ** 2)
def shoot(p, look, lens, sh=0.0, roll=0.0, T=0.0, ap=0.0, on=None): cam_set(cam, Vector(p), Vector(look), lens, roll=roll, shake=sh, t=T); EV['ap'] = ap; d = (cam.matrix_basis.to_3x3() @ Vector((0, 0, -1))); EV['foc'] = (Vector(on if on is not None else look) - Vector(p)).dot(d)
def trk(name, p): TRK[name] = tuple(Vector(p))
def headp(ch): return ch.neck.matrix_world @ Vector((0, 0, .6))
def bone(n): return TM.o[n].matrix_world.translation.copy()
def tms(T, **kw): b = dict(TM.B0); b.update(kw); TM.pose(b, T); bpy.context.view_layer.update(); return b
def tmp(v, T, at, lk=None):
    """pose the Tall Man so that the middle of his head is at the point `at`"""
    TM.pose({**TM.B0, **v, 'x': 0, 'y': 0, 'z': 0}, T); bpy.context.view_layer.update(); h = TM.o['head'].matrix_world @ (sum((Vector(c) for c in TM.o['head'].bound_box), Vector()) / 8); d = Vector(at) - h; TM.pose({**TM.B0, **v, 'x': d.x, 'y': d.y, 'z': d.z}, T); bpy.context.view_layer.update()
def on_head(ch, dx=.0, dy=-.05, z=1.24, tilt=.18, k=1.0): return ch.neck.matrix_world @ Matrix.Translation((dx, dy, z)) @ Matrix.Rotation(tilt, 4, 'Y') @ Matrix.Diagonal((k, k, k, 1))
def kid_pose(ch, T, v): q = {**B0, **v}; ch.T = T; ch.pose(q, T); ch.fc.draw(q, T); return q
def fin_materials():
    for m_ in D.materials:
        try: m_.cycles.emission_sampling = 'NONE'
        except Exception: pass
def depth_out():
    VL_ = SC.view_layers[0]; VL_.use_pass_z = True; ng = D.node_groups.new('comp', 'CompositorNodeTree'); SC.compositing_node_group = ng; rl = ng.nodes.new('CompositorNodeRLayers'); fo = ng.nodes.new('CompositorNodeOutputFile'); od = f'{P}/out/' + ('z' if MODE in ('render', 'list') and os.environ.get('OUT', 'fr') == 'fr' else 'zst') + '/'; os.makedirs(od, exist_ok=True); fo.directory = od; fo.file_name = 'z_'
    try: fo.format.color_depth = '16'
    except Exception as e: print('16 bit', e)
    for c_ in ('DWAA', 'ZIP'):
        try: fo.format.exr_codec = c_; break
        except Exception as e: print('codec', str(e)[:200])
    fo.file_output_items.new('FLOAT', 'Depth'); ng.links.new(rl.outputs['Depth'], fo.inputs[0]); ng.interface.new_socket(name='Image', in_out='OUTPUT', socket_type='NodeSocketColor'); go = ng.nodes.new('NodeGroupOutput'); ng.links.new(rl.outputs['Image'], go.inputs[0])
# ---- set B: the living room years ago, and the garden in the snow behind its window
if SET == 'B':
    import bedroom as B; from bedroom import Kit, T as TT, cbox, on_, rbox as brbox, ball, tube, wm
    BB = LI.Baby(); MO = make_mom(); F3.upgrade(MO); DA = make_dad(); F3.upgrade(DA); HC = LI.highchair(); CK = LI.Cake(); CU = LI.Cupcake(); CT = LI.coffeetable(); HB_ = Hat('#ff7ab8', '#fff3df', 6, .40, .86)
    # the outside: brick wall round the window, snow, dark pines, a fence
    BR = D.materials.new('brick'); BR.use_nodes = True; nt_ = BR.node_tree; b_ = nt_.nodes['Principled BSDF']; tx_ = nt_.nodes.new('ShaderNodeTexBrick'); tx_.inputs['Color1'].default_value = (*lin('#7d4636'), 1); tx_.inputs['Color2'].default_value = (*lin('#94523d'), 1); tx_.inputs['Mortar'].default_value = (*lin('#5d4a48'), 1); tx_.inputs['Scale'].default_value = 1.0; tx_.inputs['Mortar Size'].default_value = .035; tx_.inputs['Brick Width'].default_value = 1.05; tx_.inputs['Row Height'].default_value = .40; co_ = nt_.nodes.new('ShaderNodeTexCoord'); mp_ = nt_.nodes.new('ShaderNodeMapping'); mp_.inputs['Rotation'].default_value = (PI / 2, 0, PI / 2); nt_.links.new(co_.outputs['Object'], mp_.inputs['Vector']); nt_.links.new(mp_.outputs['Vector'], tx_.inputs['Vector']); nt_.links.new(tx_.outputs['Color'], b_.inputs['Base Color']); b_.inputs['Roughness'].default_value = .85
    OUT_ = empty('outside'); SNOWM = mat('#eaf2ff', .75); WHT = mat('#f7f3ea', .5); GLOWN = mat('#ffd38a', .5, emit=1.2)
    for y0, y1, z0, z1 in ((-14, .42, -3, 15), (4.58, 20, -3, 15), (.42, 4.58, -3, 3.52), (.42, 4.58, 8.48, 15)): rbox('o_wall', .18, (y1 - y0) / 2, z0, z1, .01, BR, OUT_, loc=(8.74, (y0 + y1) / 2, 0), e=30, ink=0)
    for a in ((8.98, .30, 3.34, 8.66, .14, .12), (8.98, 4.70, 3.34, 8.66, .14, .12)): rbox('o_fr', a[4], a[5], a[2], a[3], .03, WHT, OUT_, loc=(a[0], a[1], 0), e=14, ink=.014)
    for z in (3.40, 8.60): rbox('o_fr2', .20, 2.42, z - .13, z + .13, .04, WHT, OUT_, loc=(9.02, 2.5, 0), e=14, ink=.014)
    def lump(name, x, y, z, a, b, h, seed=1, m=SNOWM):
        r = np.random.default_rng(seed); ph = r.random(8) * 6.28; n = 34; k = 12; V = []
        for j in range(k):
            q = j / (k - 1) * PI / 2
            for i in range(n): t = 2 * PI * i / n; w = 1 + .07 * math.sin(3 * t + ph[0]) + .05 * math.sin(5 * t + ph[1]) + .03 * math.sin(9 * t + ph[2]); se = lambda c: abs(c) ** .6 * (1 if c > 0 else -1); V.append((a * w * se(math.cos(t)) * math.cos(q) ** .55, b * w * se(math.sin(t)) * math.cos(q) ** .55, h * math.sin(q) ** .8 * (1 + .10 * math.sin(2 * t + ph[3]))))
        F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(k - 1) for i in range(n)]; me = D.meshes.new(name); me.from_pydata(V, [], F); [setattr(p, 'use_smooth', True) for p in me.polygons]; me.materials.append(m); o = D.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.parent = OUT_; o.location = (x, y, z); return o
    lump('sill', 9.06, 2.5, 3.50, .24, 2.35, .30, 3); lump('drift', 9.6, 2.5, -1.2, 1.4, 9, 1.0, 4); lump('drift', 9.3, -4.6, -1.2, 1.7, 4, 1.9, 5); lump('drift', 9.4, 9.6, -1.2, 1.8, 4, 2.2, 6)
    n_ = 60; X_, Y_ = np.meshgrid(np.linspace(8.6, 80, n_), np.linspace(-45, 50, n_), indexing='ij'); Z_ = -1.2 + .30 * np.sin(X_ * .35 + 1) * np.cos(Y_ * .27) + .10 * np.sin(X_ * .9 + Y_ * .7) + np.clip((X_ - 26) / 50, 0, 1) ** 1.5 * 9; me_ = D.meshes.new('garden'); me_.from_pydata(np.stack([X_, Y_, Z_], -1).reshape(-1, 3).tolist(), [], [(i * n_ + j, (i + 1) * n_ + j, (i + 1) * n_ + j + 1, i * n_ + j + 1) for i in range(n_ - 1) for j in range(n_ - 1)]); [setattr(p, 'use_smooth', True) for p in me_.polygons]; me_.materials.append(SNOWM); o_ = D.objects.new('garden', me_); bpy.context.scene.collection.objects.link(o_); o_.parent = OUT_
    gz = lambda x, y: -1.2 + .30 * math.sin(x * .35 + 1) * math.cos(y * .27) + .10 * math.sin(x * .9 + y * .7) + clamp((x - 26) / 50) ** 1.5 * 9
    PINE, r_ = mat('#1f4a3c', .8), random.Random(6)
    for i in range(26):
        x, y = r_.uniform(22, 60), r_.uniform(-36, 42); k = r_.uniform(.8, 1.7)
        for j, (rr, z0, z1) in enumerate(((2.3, 1.2, 4.2), (1.8, 3.2, 6.0), (1.2, 5.0, 8.0))): o = LI.lathe('pine', [(rr * k, z0 * k), (0, z1 * k)], PINE, OUT_, n=11, ink=0, loc=(x, y, gz(x, y))); o = LI.lathe('pines', [(rr * .80 * k, (z0 + (z1 - z0) * .24) * k), (rr * .55 * k, (z0 + (z1 - z0) * .47) * k), (0, z1 * k + .10)], SNOWM, OUT_, n=11, ink=0, loc=(x, y, gz(x, y)))
    for i in range(15): y = -14 + i * 2.6; rbox('fence', .10, .32, -.6, 2.0, .05, WHT, OUT_, loc=(19, y, gz(19, y)), e=10, ink=.02); lump('fcap', 19, y, gz(19, y) + 1.96, .20, .40, .22, 20 + i)
    for z in (.6, 1.4): rbox('fence2', .06, 19, z - .12, z + .12, .03, WHT, OUT_, loc=(19.1, 4, gz(19, 4)), e=10, ink=.02)
    # birthday things: a table with a cloth, bunting, balloons
    BT_ = empty('btable', (0, -900, 0)); CLO = cloth('#58c2f0', 'tcloth', hex2='#fff3df', pattern='dots', folds=.3); rbox('bt', .95, 1.75, 2.02, 2.14, .05, CLO, BT_, e=16, ink=.016); rbox('bt2', .97, 1.77, 1.20, 2.03, .05, CLO, BT_, e=16, ink=.016)
    for sx in (-1, 1):
        for sy in (-1, 1): rbox('btl', .09, .09, 0, 1.3, .03, mat('#8a5a34', .4), BT_, loc=(sx * .8, sy * 1.55, 0), e=8, ink=.012)
    BUN = empty('bunting'); r_ = random.Random(3)
    for i in range(12): u = i / 11; y = 6.6 - 8.4 * u; z = 9.55 - .75 * math.sin(PI * u * 2) ** 2; o = TF.plate('bun', [(-.30, .30), (.30, .30), (0, -.42)], 0, mat(('#ff4d5e', '#ffd23a', '#58c2f0', '#7ad07a', '#ff8fb8')[i % 5], .6), BUN, ink=.010, th=.03); o.location = (7.35, y, z); o.rotation_euler = (0, 0, PI / 2 * -1)
    TF.tube('bunl', [(7.38, 6.6 - 8.4 * i / 24, 9.85 - .75 * math.sin(PI * i / 12) ** 2) for i in range(25)], .025, mat('#fff3df', .6), BUN, ink=0)
    BAL = []
    for (y, z, c, k) in ((5.3, 8.0, '#ff4d5e', 1.0), (6.1, 7.0, '#ffd23a', .9), (-.9, 7.9, '#58c26a', .95), (-1.6, 6.9, '#b06be0', .9)): e_ = empty('bal', (6.6, y, z), BUN); o = obj('balo', sphere_mesh(.72 * k, 28), (0, 0, 0), (0, 0, 0), e_, mat(c, .22, spec=.6), scale=(1, 1, 1.18)); add_ink(o, .014); TF.tube('bals', [(0, 0, -.85 * k), (.06, .05, -1.8), (-.05, 0, -3.0), (0, 0, -5.5)], .018, mat('#fff3df', .6), e_, ink=0); BAL.append(e_)
    WINL = light('AREA', (8.40, 2.5, 6.0), 0, (1.0, .70, .38), 3.6, name='win_l'); WINL.rotation_euler = (0, -PI / 2, 0); WINL.visible_camera = False                                    # the warm light that falls out of the window
    MOONL = light('AREA', (24, 16, 20), 0, (.55, .70, 1.0), 9.0, name='moon_o'); MOONL.visible_camera = False; MOONL.rotation_euler = (Vector((9, 2, 4)) - Vector((24, 16, 20))).to_track_quat('-Z', 'Y').to_euler()
    HE = {k: (H[k], H[k].data.energy) for k in ('moon', 'fill', 'lamp', 'hall', 'floorlamp')}; SOFA_ = [o for o in D.objects if o.name.split('.')[0] in ('sofa', 'cushion0', 'cushion1', 'cushion2', 'floorlamp', 'plant', 'rug', 'stand', 'vase', 'flowers')]
    RG.only(list(BB.k.root.children_recursive) + list(MO.root.children_recursive) + list(DA.root.children_recursive) + TM.all + HANDS + [n.o for n in ND])
    AWAY_ = [o for o in D.objects if any(k in o.name for k in ('floorlamp', 'plant', 'vase', 'flower', 'stand')) and o.type == 'MESH']; print('away', [o.name for o in AWAY_])
    def mood(day=1.0, **kw): [setattr(o.data, 'energy', e * kw.get(k, day)) for k, (o, e) in HE.items()]
    def park():
        for ch in (BB.k, MO, DA): ch.root.location = (0, -900, 0); ch.free()
        TM.park(); RG.off(); [o.__setattr__('location', (0, -900, 0)) for o in HANDS + [HC, CT, BT_]]; CK.at((0, -900, 0)); CU.park(); [h.park() for h in list(HT.values()) + [HB_]]; arms_free(); BUN.location = (0, -900, 0); OUT_.location = (0, 0, 0); mood(1.0); WINL.data.energy = MOONL.data.energy = FACEL.data.energy = WARM.data.energy = EYE.data.energy = 0; [setattr(o, 'hide_render', False) for o in AWAY_]; TRK.clear(); CK.flame(0, 0); CU.flame(0, 0)
    UEY = [obj('uey', sphere_mesh(.135, 20), (0, -900, 0), (0, 0, 0), None, mat('#fff8e0', .3, emit=.9)) for _ in 'LR']; UEP = [obj('uep', sphere_mesh(.058, 14), (0, -900, 0), (0, 0, 0), None, mat('#15101c', .3)) for _ in 'LR']
    BENCH = empty('bench', (0, -900, 0)); rbox('bn', .72, 1.55, 2.14, 2.36, .06, mat('#c98a4e', .45), BENCH, e=12, ink=.016); rbox('bn2', .62, 1.40, 0, 2.14, .05, mat('#a86d3a', .5), BENCH, e=12, ink=.014)
    _park = park
    def park(): _park(); [setattr(o, 'location', (0, -900, 0)) for o in UEY + UEP + [BENCH]]
# ---- set B shots
HOLD = .5                                                                              # every memory begins as a printed photo: that long nothing moves
def s7(T, t, d):
    """FIRST STEPS. The photo: a bony hand reaches for the baby. The truth: it holds his head away from the mean corner of the table"""
    t = max(0.0, t - HOLD); d -= HOLD; mood(.95); mom = seg(t, 1.45, 1.95)
    fall = .36 + .07 * math.sin(PI * seg(t, 0, .34)) - .36 * eio(seg(t, .42, .86)); back = eio(seg(t, 1.05, 1.5)); wal = clamp((t - 1.75) / 1.6); st = math.sin(t * 13) * (t > 1.75); bx = .30 + .10 * math.sin(PI * seg(t, .42, .9)) - 1.5 * wal; wob_ = .06 * math.sin(t * 6.5) * (t > .86)
    v = dict(x=bx, y=1.2, ry=.12 - .55 * eio(seg(t, 1.6, 1.9)), side=fall + wob_, aL=1.9 - .5 * eio(seg(t, .5, 1.2)) + .25 * math.sin(t * 11), aR=1.75 + .22 * math.sin(t * 12 + 1), sL=.9, sR=.9, tilt=.10 - .2 * fall, yaw=.35 * eio(seg(t, .35, .7)) * (1 - eio(seg(t, 1.45, 1.8))) - .45 * eio(seg(t, 1.5, 1.85)), up=.12 + .10 * mom, w=1.0 - .35 * eio(seg(t, .8, 1.2)), es=1.12, pu=.95, by=.7, gx=.5 * (t < 1.4) - .5 * (t >= 1.5), mc=.9, lL=.35 * st, lR=-.35 * st, uL=st > 0, uR=st < 0)
    BB.pose({**B0, **v}, T); hx = 1.62 + .10 * math.sin(PI * seg(t, 0, .34)) - .52 * eio(seg(t, .42, .84)) * (1 - back) + 2.6 * back; pat = .16 * math.sin(t * 17) * (.86 < t < 1.12); hz_ = 1.28 - .75 * back; hand_to(HANDS[1], (hx, 1.12 + .5 * back, hz_), (-.30 - .3 * pat, -.18, .93), (-.96, -.10, -.22), 1.12); q = Vector((hx, 1.12 + .5 * back, hz_)); ND[0].set([(3.0, 4.9, .30), (2.95, 3.6, .22), (2.85 + .3 * back, 2.3, .28), (q.x + .62, q.y + .30, q.z - .72 + .4 * back), q], .20, .13)
    CT.location = (4.20, 1.22, 0); CT.rotation_euler = (0, 0, -.54); CT.scale = (1, 1, 1.16)
    # his eyes in the dark gap under the sofa
    lo = eio(seg(t, .15, .6)); [setattr(o, 'location', (2.25 + sx * .19, 4.02, .235)) for o, sx in zip(UEY, (-1, 1))]; [setattr(o, 'location', (2.25 + sx * .19 - .035, 3.93, .235 + .01 * math.sin(T * 3))) for o, sx in zip(UEP, (-1, 1))]; bl = 1 - .9 * bump(abs(t - 1.32), .05); [setattr(o, 'scale', (1, 1, .9 * bl)) for o in UEY + UEP]
    if t > 1.35: m = eout(seg(t, 1.35, 1.85)); mo = talk('10', T, .75); stp = math.sin(t * 15) * (1 - m); kid_pose(MO, T, {**dict(x=-7.6 + 4.55 * m, y=1.9, ry=yaw_to(1, -.45), z=.18 * abs(stp), lL=.5 * stp, lR=-.5 * stp, lean=.18 + .10 * m, aL=1.7 * m, aR=1.8 * m, eL=1.5, eR=1.5, sL=.35, sR=.35, up=-.25, w=.9, es=1.12, by=1.0, bt=.35, mc=.95, blush=.5, gx=.3, gy=.4), **mo})
    e = eio(seg(t, .10, 1.05)); f = eio(seg(t, 1.35, 2.0)); p = V3((.25, -7.0, 2.55), (1.0, -7.9, 3.0), e).lerp(Vector((-.60, -8.2, 3.3)), f); l = V3((.32, 1.2, 1.92), (1.75, 1.6, 1.60), e).lerp(Vector((-.85, 1.6, 2.45)), f); shoot(p, l, 57 - 19 * e - 5 * f, sh=.002, T=T, ap=9, on=(bx, 1.0, 1.9)); RG.set((bx, 1.2, 2), p, 190, 420, 60, side=-1, kc=(1, .85, .66), rc=(1.0, .86, .62)); trk('circ', (1.50, 1.1, 2.05))
def garden(T, t0_=0.0, hat=True):
    WINL.data.energy = 520; MOONL.data.energy = 5200; H['moon'].data.energy = 0; HT['tm'].on(TM.o['head'].matrix_world @ Matrix.Translation(HATP) @ Matrix.Rotation(.12, 4, 'Y') @ Matrix.Scale(.62, 4)) if hat else None
_hb = [Vector(c) for c in TM.o['head'].bound_box]; HATP = (0.0, sum(c.y for c in _hb) / 8 + .06, max(c.z for c in _hb) - .075)
def party(T, wave=0.0, look=0.0):
    """inside: Mom and Dad smile at the camera, the baby stands at the window and has seen somebody"""
    BUN.location = (0, 0, 0); BT_.location = (3.6, 2.5, 0); CK.at((3.55, 2.6, 2.14), .82, .3); CK.flame(T); [setattr(o, 'hide_render', True) for o in AWAY_]; BENCH.location = (7.05, 2.7, 0)
    kid_pose(MO, T, dict(x=6.1, y=.42, ry=yaw_to(-1, .16), aL=.12, aR=.12, eL=.3, sL=.1, tilt=.07 + .02 * math.sin(T * 3), w=.35, es=1.1, by=.5, mc=1.0, o=.30, mw=1.15, blush=.4, gx=.1)); kid_pose(DA, T, dict(x=6.1, y=4.95, ry=yaw_to(-1, -.18), aL=.12, aR=.12, eR=.3, sR=.1, tilt=-.06 + .02 * math.sin(T * 2.6 + 1), w=.35, es=1.1, by=.6, mc=1.0, o=.34, mw=1.2, gx=-.1)); HT['mom'].on(on_head(MO, .16, -.02, 1.46, .22, 1.0)); HT['dad'].on(on_head(DA, -.10, -.02, 1.22, -.16, 1.05))
    w = wave; hop = .10 * abs(math.sin(T * 9)) * w; BB.pose({**B0, **dict(x=6.95, y=3.05, z=2.36 + hop, ry=yaw_to(1, -.28), yaw=-.25 * (1 - w) + .1 * w, up=.42, tilt=-.08 + .06 * math.sin(T * 9) * w, aL=2.45 + .12 * math.sin(T * 9), aR=.5 + .9 * w, eL=.10, sL=.55 + .55 * math.sin(T * 12) * w, eR=.6, w=.9, es=1.15, by=.8, mc=1.0, gx=0, gy=-.35, blush=.7)}, T); HB_.on(on_head(BB, .12, .04, 1.17, .2, 1.05))
def tmout(T, at=(9.55, 1.75, 6.25), **kw): tmp({**dict(ry=yaw_to(-1, .42), bend=.12, mid=.2, hp=10, ht=4, lid=.12, jaw=7, reachR=.35, reachL=.1, spread=-.3), **kw}, T, at)
def s13(T, t, d):
    """THE FIRST BIRTHDAY. The photo: a face at the window. The truth: he sits outside in the snow with his own party hat and his own little cake, and the baby waves"""
    t = max(0.0, t - HOLD); w = eio(seg(t, .15, .45)); mood(.95, moon=0); H['fill'].data.energy *= .75; party(T, w)
    me_ = say('17', T); lt_ = eio(seg(t, 2.05, 2.42)) * (1 - eio(seg(t, 3.15, 3.5))); wv = eio(seg(t, 3.5, 4.0)); hy = -143 * lt_
    tmout(T, (9.55 + .25 * eio(seg(t, .9, 1.5)), 1.72 - .32 * eio(seg(t, .9, 1.6)), 6.25 - 1.15 * eio(seg(t, .75, 1.5))), hy=hy, ht=4 + 8 * lt_ - 10 * wv, hp=10 - 4 * lt_, jaw=6 + 20 * me_, lid=.12 - .10 * eio(seg(t, .5, .8)), eye=1 + .16 * eio(seg(t, .5, .8)), gx=-.5 * lt_, reachL=.1 + 1.55 * wv, spread=-.4 + .9 * wv); garden(T); CU.on(Matrix.Translation((9.10, 2.12, 3.74)) @ Matrix.Scale(1.08, 4)); CU.flame(T, 1.0)
    f = seg(t, .95, 2.45); p = path(t, [(0, (-4.7, 2.62, 5.25)), (.85, (-4.1, 2.65, 5.3)), (1.40, (5.2, 3.45, 6.25)), (1.66, (8.8, 3.55, 6.25)), (2.05, (13.2, 6.2, 5.9)), (2.55, (18.3, 4.2, 5.2)), (3.4, (18.5, 3.5, 5.1)), (4.5, (16.9, 3.3, 5.2))]); l = path(t, [(0, (8, 2.62, 5.45)), (.9, (8.4, 2.5, 5.7)), (1.45, (9.6, 1.6, 6.3)), (2.05, (9.6, 1.7, 5.9)), (2.55, (9.2, 2.35, 5.05)), (3.4, (9.0, 2.35, 5.0)), (4.5, (9.0, 2.35, 5.3))]); lens = 38 - 10 * eio(seg(t, 1.1, 1.6)) + 7 * eio(seg(t, 2.0, 2.6)) + 3 * eio(seg(t, 3.4, 4.5)); shoot(p, l, lens, sh=.002, T=T, ap=8 + 4 * eio(seg(t, 1.9, 2.4)), on=(8.0, 2.5, 5.5) if t < 1.2 else (9.6, 1.6, 6.0))
    if t < 1.25: RG.set((5.3, 2.6, 4.6), p, 330, 300, 90, side=1, kc=(1, .84, .62), rc=(1, .8, .55))
    trk('circ', (9.55, 1.72, 7.75))
def s13b(T, t, d):
    """two hands on the same piece of glass"""
    mood(.95, moon=0); party(T, 0); u = eio(seg(t, .05, .62)); tch = bump(t - .62, .16) * (t > .62); BB.k.reach('R', V3((7.7, 2.7, 5.0), (8.02, 2.72, 5.35), eio(seg(t, .15, .55))), None)
    tmout(T, (9.95, 1.05, 5.45), ry=yaw_to(-1, .62), hp=12, reachR=.55, reachL=.2, lid=.18 + .5 * bump(abs(t - 1.35), .08), eye=1.08, jaw=5, gx=.35, gy=-.45); garden(T); g = V3((9.9, 3.5, 3.6), (8.90, 2.72, 4.72), u); hand_to(HANDS[1], g, (0.10, -.03, 1), (-1, 0, .08), 1.05); ND[0].set([(10.6, 1.9, 2.9), (11.0, 2.9, 1.6), (10.1, 3.1, 2.2), g], .20, .13); CU.on(Matrix.Translation((9.10, 1.72, 3.74)) @ Matrix.Scale(1.08, 4)); CU.flame(T)
    k = eio(t / d); shoot(V3((14.4, 5.6, 5.9), (13.4, 5.2, 5.8), k), V3((8.8, 2.15, 5.65), (8.7, 2.3, 5.6), k), 40 + 5 * k, sh=.0015, T=T, ap=11, on=(8.6, 2.7, 5.3))
# ---- set C: the town, one rainy morning and one sunny afternoon
if SET == 'C':
    import machine as MC, townprops as TP; from bedroom import T as TT
    TP.mats(H) if hasattr(TP, 'mats') else None; BT.MOODS['rain'] = (('#b3c1cc', '#8fa2b5', '#6a7f97'), .85, (.84, .90, 1.0), 1.25, (58, -30))
    KS = NK.make_kid(1, 'ks', .60); KS.spec['head'] = 1.42; BAG = LI.schoolbag(KS); UM = MC.Umbrella(); PV = TP.PAVE; BIKE = TP.bicycle(H, 0, -900, 0, 0, 0.0, 'teal'); PIG = TP.pigeon(H, 0, -900, 0)
    BIKE.rotation_mode = 'XYZ'; PIG.rotation_mode = 'XYZ'; PUD = [TP.puddle(H, x, y, rz, z, sd, k) for x, y, rz, z, sd, k in ((5.0, 69.5, .3, .02, 1, 1.5), (7.9, 66.6, 1.1, PV + .015, 2, .8), (9.9, 73.5, .2, PV + .015, 3, 1.0), (2.6, 76, .8, .02, 4, 1.9), (6.0, 80.5, 0, .02, 5, 1.7))]; PZ = [o.location.z for o in PUD]
    SIGN = empty('busstop', (0, -900, 0)); rbox('bs_p', .07, .07, 0, 5.2, .03, mat('#8d93a3', .35, metal=.6), SIGN, e=6, ink=.012); rbox('bs_s', .62, .07, 3.9, 5.1, .08, mat('#2f7fd0', .4), SIGN, e=8, ink=.016); studio.text('bs_t', 'BUS', (0, -.085, 4.5), .55, mat('#ffffff', .4), SIGN, extrude=.02)
    GR = [m_ for m_ in D.materials if any(k in m_.name.lower() for k in ('road', 'asphalt', 'pave', 'cobble', 'slab'))]; print('ground', [m_.name for m_ in GR], 'PAVE', PV); RGH = {}
    def wet(on):
        for m_ in GR:
            b_ = next((n for n in m_.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None) if m_.use_nodes else None
            if b_ is None: continue
            q = b_.inputs['Roughness']; RGH.setdefault(m_.name, (q.default_value, [(l.from_socket, l.to_socket) for l in q.links]))
            if on: [m_.node_tree.links.remove(l) for l in list(q.links)]; q.default_value = .22
            else: q.default_value = RGH[m_.name][0]; [m_.node_tree.links.new(a, b) for a, b in RGH[m_.name][1]]
    CLD = [o for o in D.objects if 'cloud' in o.name.lower()]; print('clouds', len(CLD))
    RG.only(list(KS.root.children_recursive) + TM.all + HANDS + [n.o for n in ND] + [BIKE])
    def park():
        KS.root.location = (0, -900, 0); KS.free(); TM.park(); arms_free(); RG.off(); UM.park(); BIKE.location = PIG.location = SIGN.location = (0, -900, 0); FACEL.data.energy = WARM.data.energy = 0; TRK.clear(); [setattr(o, 'location', (o.location.x, o.location.y, -50)) for o in PUD]; [setattr(o, 'hide_render', False) for o in BAG.children_recursive]
    def legs(T, f=13.0, a=52, lift=1.0):
        """he runs"""
        X = (1, 0, 0)
        for sd, ph in (('L', 0), ('R', PI)): q = math.sin(T * f + ph); TM.rot('thigh.' + sd, (X, -a * q - 14)); TM.rot('shin.' + sd, (X, 46 + 40 * math.cos(T * f + ph)))
# ---- set C shots
def s8(T, t, d):
    """SCHOOL. The photo: far behind him somebody stands in the rain. The truth: a very, very long arm holds an umbrella over him"""
    t = max(0.0, t - HOLD); BT.mood(H, 'rain'); [setattr(o, 'hide_render', True) for o in CLD]; BT.lamps(H, .8); BT.windows(H, .9); wet(True); [setattr(o, 'location', (o.location.x, o.location.y, z)) for o, z in zip(PUD, PZ)]; SIGN.location = (10.5, 70.6, PV); SIGN.rotation_euler = (0, 0, .12)
    X, Y = 8.75, 70.0; hnd = eio(seg(t, 1.25, 1.6)) * (1 - eio(seg(t, 2.3, 2.6))); lu = eio(seg(t, 1.65, 1.95)) * (1 - eio(seg(t, 2.55, 2.85))); tb = eio(seg(t, 2.6, 2.9)); kid_pose(KS, T, dict(x=X, y=Y, z=PV, ry=.10 + .25 * tb, aL=.25, aR=.12 + 1.25 * hnd, eL=1.9, eR=.35, sR=.3, up=.05 + .55 * lu, yaw=-1.15 * tb, tilt=.05 * math.sin(T * 2), w=.55 + .35 * lu, es=1.12, pu=1.0, by=.4 + .6 * lu, mc=.95 - .5 * lu, o=.16 * lu, gy=.5 * lu - .1, gx=-.5 * tb, blush=.35))
    tx, ty = 6.1, 82.0; sh_ = .02 * math.sin(T * 33) * (t < 2.5); tms(T, x=tx, y=ty, z=0, ry=.10, bend=.34, mid=.42, hp=6 - 34 * tb, ht=10 * math.sin(T * .9) * .4 + 12 * tb, hy=62 * tb, lid=.34, lidlow=.12, jaw=5, gx=0, gy=-.2 + 1.0 * tb, spread=.2)
    e = eio(seg(t, .12, 1.15)); uz = 6.95 + .06 * math.sin(T * 2.1); U_ = Vector((X + .05, Y + .95, uz)); UM.at(U_, (.10, -.06 + .02 * math.sin(T * 1.7), .3), .86); g = U_ + Vector((.03, .14, -1.75)); tarm('L', g + Vector((-.42, .34, .06)), (.85, -.55, .05), (.2, .2, -1), (5, 76, 10), 1.2); sh = bone('upperarm.L'); ND[0].set([sh, sh + Vector((-.5, -1.2, 3.6)), (4.7, 76.4, 11.6), (5.9, 73.6, 8.0), g + Vector((-.42, .34, .06))], .21, .14); PIG.location = TM.o['head'].matrix_world @ Vector((0, _hy, _hz)); PIG.rotation_euler = (0, 0, .5 + .3 * math.sin(T * 1.3)); PIG.scale = (1.0,) * 3
    p = V3((8.30, 63.1, 2.35), (7.9, 62.9, 2.5), e); l = V3((8.05, 70.0, 2.75), (7.55, 72.5, 4.75), e); shoot(p, l, 35 - 9.5 * e, sh=.0015, T=T, ap=10 - 5 * e, on=(X, Y, 2.6)); RG.set((X, Y, 2.4), p, 150, 260, 40, side=-1, kc=(.86, .92, 1.0), rc=(1.0, .82, .55)); trk('circ', bone('head') + Vector((0, 0, 0))); trk('head', TM.o['head'].matrix_world @ Vector((0, _hy, _hz * .72))); EV['dry'] = [U_.x, U_.y, U_.z, 2.0]
_h2 = [Vector(c) for c in TM.o['head'].bound_box]; _hy, _hz = sum(c.y for c in _h2) / 8 + .05, max(c.z for c in _h2) - .02
def s9(T, t, d):
    """THE BIKE. The photo: long arms reach for him from behind. The truth: they hold his saddle, and somebody is very out of breath"""
    t = max(0.0, t - HOLD); BT.mood(H, 'day'); [setattr(o, 'hide_render', False) for o in CLD]; BT.lamps(H, 0); BT.windows(H, .12); wet(False); [setattr(o, 'hide_render', True) for o in BAG.children_recursive]
    y0 = 66 - 8.6 * t; k = .66 / .60; w1 = math.sin(T * 5.2); th = T * 9.0; bk = .62; BIKE.location = (0, y0, .02); BIKE.scale = (bk,) * 3; BIKE.rotation_euler = (.055 * w1, 0, -PI / 2 + .05 * w1); a_ = talk('11', T, .8); u = seg(t, 1.1, 1.4)
    kid_pose(KS, T, {**dict(x=.055 * w1, y=y0 + .42, z=.40 + .04 * abs(math.sin(th)), s=k, ry=.05 * w1, side=.05 * w1, lean=.16, up=.22, lL=1.15 + .32 * math.sin(th), lR=1.15 - .32 * math.sin(th), kL=1.25 - .35 * math.sin(th), kR=1.25 + .35 * math.sin(th), w=.9, es=1.15, by=.9, mc=1.0, o=.45, mw=1.15, blush=.5, yaw=.12 * math.sin(T * 2.2)), **a_}); hb = Vector((0, y0 - .52, 1.80)); KS.reach('L', hb + Vector((-.44, 0, 0)), None, pole=(-.8, .3, -.4)); KS.reach('R', hb + Vector((.44, 0, 0)), None, pole=(.8, .3, -.4))
    e = eio(seg(t, .15, 1.25)); pa = say('12', T); bob = .22 * abs(math.sin(T * 13)); tms(T, x=.0, y=y0 + 6.1, z=-.55 + bob, ry=.03 * w1, bend=1.02, mid=.85, hp=-14 - 14 * e + 7 * math.sin(T * 13), ht=7 * math.sin(T * 6.5), lid=.22, lidlow=.10, jaw=16 + 9 * math.sin(T * 13) + 12 * pa, eye=1.05, gy=-.35); legs(T); s_ = Vector((0, y0 + .74, 1.70))
    for sd, sx in (('L', -1), ('R', 1)): sh = bone('upperarm.' + sd); tarm(sd, s_ + Vector((sx * .30, .55, .12)), (-sx * .18, -1, -.12), (-sx * .75, 0, -.65), (sx * 1.65, (sh.y + s_.y) / 2 + .3, 2.6 + .2 * bob), 1.05)
    an = .03 - 1.02 * e; R = 7.8 + .4 * e; c = Vector((0, y0 + .2 + 1.7 * e, 0)); p = c + Vector((R * math.sin(an) * 1.0, -R * math.cos(an), 2.35 + .9 * e)); l = V3((0, y0 + .4, 2.85), (0, y0 + 2.15, 2.9), e); shoot(p, l, 41 - 16 * e, sh=.004, T=T, ap=9 - 3 * e, on=(0, y0 + .2, 2.4)); RG.set((0, y0, 2.3), p, 260, 420, 80, side=1, kc=(1, .93, .80), rc=(1, .95, .8)); trk('circ', TM.o['head'].matrix_world @ Vector((0, _hy, _hz * .72))); trk('head', TM.o['head'].matrix_world @ Vector((0, _hy, _hz * .75)))

tk = lambda k, T, mx=.8, mw=1.0: talk(k, T, mx, mw)
fin_materials(); print('built', round(time.time() - t0, 1), 'objects', len(D.objects), flush=True)
_t = _s[_s.index("SHOTS = [(CUT[f.__name__], f) for f in ("):].replace("(s0, s1, s2, s3, s4, s5, s6, s7a, s7b, s7c, s8, s9, s10)", "tuple(globals().get(n_) or stub(n_) for n_ in CUT)")
def stub(n):
    def f(T, t, d): pass
    f.__name__ = n; return f
def events():
    R_ = {}; nm = [f.__name__ for _, f in SHOTS]; want = [int(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else [i for i, n in enumerate(nm) if n in globals()]
    from bpy_extras.object_utils import world_to_camera_view as WCV
    for i in want:
        LAST[0] = -1
        for f in range(FB_[i], FB_[i + 1]):
            TRK.clear(); apply(f); bpy.context.view_layer.update(); R_[f] = dict(m=[round(x, 5) for r in cam.matrix_world for x in r], lens=round(cam.data.lens, 3), foc=round(EV['foc'], 3), ap=round(EV['ap'], 2), trk={k: [round(c, 4) for c in WCV(SC, cam, Vector(p))] for k, p in TRK.items()})
    json.dump(R_, open(f'{P}/build/ev_{SET}.json', 'w')); print('EVENTS', len(R_), flush=True)
exec(compile(_t.replace("MODE != 'none'", "MODE not in ('none', 'events')").replace("if __name__ == '__main__' and MODE not in", "depth_out()\nif __name__ == '__main__' and MODE not in"), 'runner', 'exec'))
if MODE == 'events': events()
