# HE'S IN EVERY PHOTO OF ME (p54, 30 Dec 2026). Mystery -> laugh -> cry -> love. Three sets: A bedroom at night + photo album, B living room + snowy garden, C the town in rain and sun.
#   SET=B python3 shots.py stills 7 | render 7 8 | events        env: PCT, SPP, FR=.15,.5,.85, PRE=FAST
import sys, time, os, json; sys.path[:0] = ['/home/claude/bl', '/home/claude/p29', '/home/claude/p54']
from family import *; import soundfile as sf
P = '/home/claude/p54'; MODE = sys.argv[1] if len(sys.argv) > 1 else 'stills'; SET = os.environ.get('SET', 'B'); TL = json.load(open(P + '/build/timeline.json')); CUT, LN = TL['cuts'], TL['lines']; END = TL['end']; INDOOR = SET != 'C'; VL = json.load(open(P + '/build/voices.json'))['lines'] if os.path.exists(P + '/build/voices.json') else {}
_s = open('/home/claude/p29/shots.py').read(); W_, H_ = 720, 1280; t0 = time.time(); SC = reset_scene((W_, H_), int(os.environ.get('SPP', 4))); exec(_s[_s.index("SC.render.resolution_percentage"):_s.index("import bedroom; H = ")]); SC.cycles.max_bounces = 4
import bmesh, newkid as NK, face3d as F3, little as LI, album as AL, townsfolk as TF, bmesh; PI = math.pi
if SET == 'A': import bedroom; H = bedroom.build()
elif SET == 'B': import living; H = living.build()
else: import bigtown as BT; H = BT.build(cars=False)
print('set', SET, round(time.time() - t0, 1), flush=True)
TM = Monster(1.55); sub = TM.o['head'].modifiers.new('sm', 'SUBSURF'); sub.levels = 1; sub.render_levels = 1; TM.o['head'].modifiers.move(len(TM.o['head'].modifiers) - 1, 0); [setattr(p_, 'use_smooth', True) for p_ in TM.o['head'].data.polygons]
# ---- his mouth can open now: the two rows of teeth go apart like a zip (closed he looks exactly as always)
def zip_mouth():
    hd = TM.o['head']; me0 = hd.data; ti = [i for i, m in enumerate(me0.materials) if m and m.name.startswith('teeth')][0]; out = []
    def part(keep, name):
        bm = bmesh.new(); bm.from_mesh(me0); bmesh.ops.delete(bm, geom=[f for f in bm.faces if not keep(f)], context='FACES'); me = me0.copy(); bm.to_mesh(me); bm.free(); me.name = name; return me
    for sx, nm in ((-1, 'head_tl'), (1, 'head_tr')):
        o = D.objects.new(nm, part(lambda f: f.material_index == ti and f.calc_center_median().x * sx > 0, nm)); bpy.context.scene.collection.objects.link(o); o.parent = hd; sb = o.modifiers.new('sm', 'SUBSURF'); sb.levels = 1; sb.render_levels = 1; add_ink(o, .016); out.append(o)
    bm = bmesh.new(); bm.from_mesh(me0); bm.faces.ensure_lookup_table(); seen = set(); RID = set()                                                 # the dark ridge behind the teeth is an island of its own
    for f in bm.faces:
        if f.index in seen: continue
        st = [f]; isl = []; seen.add(f.index)
        while st:
            a = st.pop(); isl.append(a)
            for e in a.edges:
                for b in e.link_faces:
                    if b.index not in seen: seen.add(b.index); st.append(b)
        c = sum((q.calc_center_median() for q in isl), Vector()) / len(isl); xs = max(abs(v.co.x) for q in isl for v in q.verts)
        if isl[0].material_index != ti and abs(c.x) < .05 and 1.72 < c.z < 2.18 and xs < .24: RID |= {q.index for q in isl}; print('ridge island', len(isl), [round(x, 2) for x in c], round(xs, 2))
    bm.free(); rd = D.objects.new('head_ridge', part(lambda f: f.index in RID, 'head_ridge')); bpy.context.scene.collection.objects.link(rd); rd.parent = hd; sb = rd.modifiers.new('sm', 'SUBSURF'); sb.levels = 1; sb.render_levels = 1; TM.o['head_ridge'] = rd; TM.all.append(rd)
    hd.data = part(lambda f: f.material_index != ti and f.index not in RID, 'head_bone'); hole = obj('head_hole', sphere_mesh(1, 40), (0, -.47, 2.00), (0, 0, 0), hd, mat('#020103', 1.0, spec=0.0), scale=(.001, .085, .40)); add_ink(hole, .012); tong = obj('head_tong', sphere_mesh(1, 28), (0, -.50, 1.82), (0, 0, 0), hd, mat('#8e2f3c', .35), scale=(.001, .06, .20))
    for o in (*out, hole, tong): TM.o[o.name] = o; TM.all.append(o)
    return out[0], out[1], hole, tong
ZL, ZR, ZH, ZT = zip_mouth()
def mouth(k):
    """0 shut .. 1 wide open"""
    k = max(0.0, min(1.15, k)); th = .41 * k; q = Matrix.Translation((0, -.10, 0)); qi = Matrix.Translation((0, .10, 0)); ZL.matrix_local = q @ Matrix.Rotation(-th, 4, 'Z') @ qi; ZR.matrix_local = q @ Matrix.Rotation(th, 4, 'Z') @ qi; w = max(.001, .54 * math.sin(th) + .02); ZH.scale = (w, .105, .37 + .04 * k); ZH.hide_render = k < .03; TM.o['head_ridge'].location = (0, .13 * min(1, k * 2.2), 0); ZT.hide_render = True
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
jawk = lambda v: v['mo'] if 'mo' in v else (v.get('jaw', 5) - 7) / 40
def tms(T, **kw): b = dict(TM.B0); b.update(kw); TM.pose(b, T); mouth(jawk(b)); bpy.context.view_layer.update(); return b
def tmp(v, T, at, lk=None):
    """pose the Tall Man so that the middle of his head is at the point `at`"""
    TM.pose({**TM.B0, **v, 'x': 0, 'y': 0, 'z': 0}, T); bpy.context.view_layer.update(); h = TM.o['head'].matrix_world @ (sum((Vector(c) for c in TM.o['head'].bound_box), Vector()) / 8); d = Vector(at) - h; TM.pose({**TM.B0, **v, 'x': d.x, 'y': d.y, 'z': d.z}, T); mouth(jawk(v)); bpy.context.view_layer.update()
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
    kid_pose(MO, T, dict(x=6.1, y=.42, ry=yaw_to(-1, .16), aL=.12, aR=.12, eL=.3, sL=.1, tilt=.07 + .02 * math.sin(T * 3), w=.35, es=1.1, by=.5, mc=1.0, o=.30, mw=1.15, blush=.4, gx=.1)); kid_pose(DA, T, dict(x=6.1, y=4.95, ry=yaw_to(-1, -.18), aL=.12, aR=.12, eR=.3, sR=.1, tilt=-.06 + .02 * math.sin(T * 2.6 + 1), w=.35, es=1.1, by=.6, mc=1.0, o=.34, mw=1.2, gx=-.1)); bpy.context.view_layer.update(); HT['mom'].on(on_head(MO, .16, -.02, 1.46, .22, 1.0)); HT['dad'].on(on_head(DA, -.10, -.02, 1.22, -.16, 1.05))
    w = wave; hop = .10 * abs(math.sin(T * 9)) * w; BB.pose({**B0, **dict(x=6.95, y=3.05, z=2.36 + hop, ry=yaw_to(1, -.28), yaw=-.25 * (1 - w) + .1 * w, up=.42, tilt=-.08 + .06 * math.sin(T * 9) * w, aL=2.45 + .12 * math.sin(T * 9), aR=.5 + .9 * w, eL=.10, sL=.55 + .55 * math.sin(T * 12) * w, eR=.6, w=.9, es=1.15, by=.8, mc=1.0, gx=0, gy=-.35, blush=.7)}, T); bpy.context.view_layer.update(); HB_.on(on_head(BB, .12, .04, 1.17, .2, 1.05))
def tmout(T, at=(9.55, 1.75, 6.25), **kw): tmp({**dict(ry=yaw_to(-1, .42), bend=.12, mid=.2, hp=10, ht=4, lid=.12, jaw=7, reachR=.35, reachL=.1, spread=-.3), **kw}, T, at)
def s13(T, t, d):
    """THE FIRST BIRTHDAY. The photo: a face at the window. The truth: he sits outside in the snow with his own party hat and his own little cake, and the baby waves"""
    t = max(0.0, t - HOLD); w = eio(seg(t, .15, .45)); mood(.95, moon=0); H['fill'].data.energy *= .75; party(T, w)
    me_ = say('17', T); lt_ = eio(seg(t, 2.05, 2.42)) * (1 - eio(seg(t, 3.15, 3.5))); wv = eio(seg(t, 3.5, 4.0)); hy = -143 * lt_
    tmout(T, (9.55 + .25 * eio(seg(t, .9, 1.5)), 1.72 - .32 * eio(seg(t, .9, 1.6)), 6.25 - 1.15 * eio(seg(t, .75, 1.5))), hy=hy, ht=4 + 8 * lt_ - 10 * wv, hp=10 - 4 * lt_, jaw=6 + 20 * me_, lid=.12 - .10 * eio(seg(t, .5, .8)), eye=1 + .16 * eio(seg(t, .5, .8)), gx=-.5 * lt_, reachL=.1 + 1.55 * wv, spread=-.4 + .9 * wv); garden(T); q_ = eio(seg(t, .85, 1.5)); WINL.data.energy = lerp(120, 520, q_); MOONL.data.energy = lerp(1500, 5200, q_); CU.on(Matrix.Translation((9.10, 2.12, 3.74)) @ Matrix.Scale(1.08, 4)); CU.flame(T, 1.0)
    f = seg(t, .95, 2.45); p = path(t, [(0, (-4.7, 2.62, 5.25)), (.85, (-4.1, 2.65, 5.3)), (1.40, (5.2, 3.45, 6.25)), (1.66, (8.8, 3.55, 6.25)), (2.05, (13.2, 6.2, 5.9)), (2.55, (18.3, 4.2, 5.2)), (3.4, (18.5, 3.5, 5.1)), (4.5, (16.9, 3.3, 5.2))]); l = path(t, [(0, (8, 2.62, 5.45)), (.9, (8.4, 2.5, 5.7)), (1.45, (9.6, 1.6, 6.3)), (2.05, (9.6, 1.7, 5.9)), (2.55, (9.2, 2.35, 5.05)), (3.4, (9.0, 2.35, 5.0)), (4.5, (9.0, 2.35, 5.3))]); lens = 38 - 10 * eio(seg(t, 1.1, 1.6)) + 7 * eio(seg(t, 2.0, 2.6)) + 3 * eio(seg(t, 3.4, 4.5)); shoot(p, l, lens, sh=.002, T=T, ap=8 + 4 * eio(seg(t, 1.9, 2.4)), on=(8.0, 2.5, 5.5) if t < 1.2 else (9.6, 1.6, 6.0))
    if t < 1.25: RG.set((5.3, 2.6, 4.6), p, 330, 300, 90, side=1, kc=(1, .84, .62), rc=(1, .8, .55))
    trk('circ', (9.55, 1.72, 7.75))
def s13b(T, t, d):
    """two hands on the same piece of glass"""
    mood(.95, moon=0); party(T, 0); u = eio(seg(t, .05, .62)); tch = bump(t - .62, .16) * (t > .62); BB.k.reach('R', V3((7.7, 2.7, 5.0), (8.02, 2.72, 5.35), eio(seg(t, .15, .55))), None)
    tmout(T, (9.95, 1.05, 5.45), ry=yaw_to(-1, .62), hp=12, reachR=.55, reachL=.2, lid=.18 + .5 * bump(abs(t - 1.35), .08), eye=1.08, jaw=5, gx=.35, gy=-.45); garden(T); g = V3((9.9, 3.5, 3.6), (8.90, 2.72, 4.72), u); hand_to(HANDS[1], g, (0.10, -.03, 1), (-1, 0, .08), 1.05); ND[0].set([(10.6, 1.9, 2.9), (11.0, 2.9, 1.6), (10.1, 3.1, 2.2), g], .20, .13); CU.on(Matrix.Translation((9.10, 1.72, 3.74)) @ Matrix.Scale(1.08, 4)); CU.flame(T)
    k = eio(t / d); shoot(V3((14.4, 5.6, 5.9), (13.4, 5.2, 5.8), k), V3((8.8, 2.15, 5.65), (8.7, 2.3, 5.6), k), 40 + 5 * k, sh=.0015, T=T, ap=11, on=(8.6, 2.7, 5.3))
# ---- set A: his bedroom at night, the album, the window
if SET == 'A':
    import monstermom as MMO, machine as MC, tears as TE; N = NK.make_kid(2, 'w'); BL = Blanket(); GH = MMO.GiantHead(2.42); TC = MC.Torch(); IC = AL.Camera(); TEAR = TE.Tears(N)
    pg = lambda i: f'{P}/build/page{i}.png'
    for i in range(1, 7):
        if not os.path.exists(pg(i)): AL.paper(seed=i).save(pg(i))
    ALB = AL.Album([pg(i) for i in range(1, 7)]); ALK = .66
    BLK = mat('#0b0910', .7); FING = []
    for i in range(5): o = D.objects.new('dark_hand', HANDS[i % 2].data.copy()); bpy.context.scene.collection.objects.link(o); o.data.materials.clear(); o.data.materials.append(BLK); o.location = (0, -900, 0); FING.append(o)
    EM1, EM2 = mat('#ffd84a', .4, emit=1.5), mat('#ff5a3a', .4, emit=1.4); r_ = random.Random(12); EYS = []
    for i in range(15):
        e_ = empty('dk_eye', (0, -900, 0)); k_ = r_.uniform(.10, .26); [obj('dk_e', sphere_mesh(1, 16), (0, sx * k_ * 1.35, 0), (0, 0, 0), e_, EM1 if i % 3 else EM2, scale=(k_ * .5, k_, k_ * r_.uniform(.7, 1.25))) for sx in (-1, 1)]; [obj('dk_p', sphere_mesh(1, 12), (-k_ * .42, sx * k_ * 1.35, 0), (0, 0, 0), e_, BLK, scale=(k_ * .18, k_ * .22, k_ * .6)) for sx in (-1, 1)]; EYS.append((e_, r_.uniform(.8, 4.2), r_.uniform(4.1, 8.0), r_.uniform(9.0, 11.5), r_.uniform(0, 6)))
    _w = D.objects['bd_window']; _bm = bmesh.new(); _bm.from_mesh(_w.data); _bm2 = _bm.copy(); _isb = lambda f: (lambda c, e: .60 < c.y < 4.40 and 3.80 < c.z < 8.22 and c.x > 7.9 and (abs(c.y - 2.5) < .12 or abs(c.z - 5.2) < .10 or abs(c.z - 6.8) < .10) and e < 5)(_w.matrix_world @ f.calc_center_median(), max(e_.calc_length() for e_ in f.edges))
    bmesh.ops.delete(_bm, geom=[f for f in _bm.faces if _isb(f)], context='FACES'); bmesh.ops.delete(_bm2, geom=[f for f in _bm2.faces if not _isb(f)], context='FACES'); _m2 = _w.data.copy(); _bm2.to_mesh(_m2); _bm.to_mesh(_w.data); SASH = D.objects.new('sash', _m2); SASH.matrix_world = _w.matrix_world.copy(); bpy.context.scene.collection.objects.link(SASH)
    def sash(k): SASH.location.z = 4.45 * k; SASH.hide_render = k > .98
    [setattr(o_, 'visible_camera', False) for o_ in H['front']]; HALL_E = H['hall'].data.energy; LMP = [(k, H[k], H[k].data.energy) for k in ('lamp', 'moon', 'fill', 'glow')]
    FLASHL = light('AREA', (0, -900, 0), 0, (1, .98, .94), 1.2, name='flash_l'); FLASHL.visible_camera = False; BOUNCE = light('AREA', (0, -900, 0), 0, (1.0, .86, .62), 1.5, name='bounce_l'); BOUNCE.visible_camera = False
    _h2 = [Vector(c) for c in TM.o['head'].bound_box]; _hy, _hz = sum(c.y for c in _h2) / 8 + .05, max(c.z for c in _h2) - .02
    import manyface as MF; MANY = MF.Many(3, hair=False); MCOL = D.collections.new('lit_many'); [MCOL.objects.link(o) for o in MANY.all]; MANYL = light('AREA', (5.9, 2.2, 6.6), 0, (1.0, .88, .76), 2.2, name='many_l'); MANYB = light('AREA', (15, 8.5, 12), 0, (.50, .66, 1.0), 4.0, name='many_b')
    for q_, p_ in ((MANYL, (9.9, 2.8, 5.7)), (MANYB, (9.8, 3, 6))): q_.visible_camera = False; q_.rotation_euler = (Vector(p_) - q_.location).to_track_quat('-Z', 'Y').to_euler(); q_.light_linking.receiver_collection = MCOL
    def many(T, loc, L=90, B=2300, at=(6.4, 2.6, 4.0), glow=.12, **kw): MANY.set(T, loc, **kw); MANY.glow(glow); MANYL.location = at; MANYL.rotation_euler = (Vector((loc[0] - .9, loc[1], loc[2] - .7)) - Vector(at)).to_track_quat('-Z', 'Y').to_euler(); MANYL.data.energy = L; MANYB.data.energy = B
    TDROP = D.objects.new('tm_tear', TE.drop_mesh()); bpy.context.scene.collection.objects.link(TDROP); TDROP.data.materials.append(TE.water()); RG.only(list(N.root.children_recursive) + TM.all + HANDS + [n.o for n in ND] + [q for o in GH.all for q in [o] + list(o.children)])
    def mood(k=.35, **kw): [setattr(o_.data, 'energy', e_ * kw.get(n, k)) for n, o_, e_ in LMP]
    def door(deg): H['door'].rotation_euler = (0, 0, math.radians(deg)); H['hall'].data.energy = HALL_E * clamp(deg / 25)
    def big(T, loc, ry, pitch=0, roll=0, sq=0, S=None, bend=.9, wob=0.0, say_=0.0, anc=None, **f): GH.place(loc, ry, pitch, roll, sq, S); GH.face(**{**dict(lid=.20, eye=1.15, jaw=4 + 26 * say_), **f}); GH.neck(anc or [(17, 1.5, -4), (13.5, 2.0, .8)], bend, T_=T, wob=wob)
    def lamp_to(L_, p, to, e): L_.location = p; L_.rotation_euler = (Vector(to) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); L_.data.energy = e
    def tm_tear(u, k=1.0, side='R'):
        """one big tear on his bony cheek: a ray from outside finds the skin"""
        hd = TM.o['head']; e = hd.matrix_world.inverted() @ bone('eyeball.' + side); o_ = Vector((e.x * 1.25, e.y - 3, e.z - .16 - .62 * u)); dg = bpy.context.evaluated_depsgraph_get(); ok, loc, nr, _ = hd.evaluated_get(dg).ray_cast(o_, Vector((0, 1, 0)))
        if not ok: TDROP.location = (0, -900, 0); return
        w = hd.matrix_world @ loc; n_ = (hd.matrix_world.to_3x3() @ nr).normalized(); TDROP.location = w + n_ * .03; TDROP.scale = (.11 * k, .09 * k, .125 * k)
    def park():
        N.root.location = (0, -900, 0); N.free(); TM.park(); arms_free(); RG.off(); GH.park(); TC.park(); IC.park(); ALB.park(); TEAR.set(0); TDROP.location = (0, -900, 0); FACEL.data.color = (.62, .74, 1.0); mood(); door(0); sash(0); BL.set([], T=0.0); TRK.clear(); FACEL.data.energy = WARM.data.energy = EYE.data.energy = FLASHL.data.energy = BOUNCE.data.energy = 0; [setattr(o, 'location', (0, -900, 0)) for o in FING]; [setattr(e[0], 'location', (0, -900, 0)) for e in EYS]; [setattr(o, 'visible_camera', False) for o in H['front']]; MANY.park(); MANYL.data.energy = MANYB.data.energy = 0
    def nsleep(T, v=None, x=2.0, off=.72):
        """asleep in his bed, only the head looks out"""
        br = .03 * math.sin(T * 2.2); BL.set([(x, 1.52 + br, .95)], edge=4.35, T=T); q = {**B0, **dict(aL=.9, aR=.9, eL=1.5, eR=1.5, lu=1.0, mc=.45, tilt=.24, up=-.10 + .02 * math.sin(T * 2.2), yaw=.12, x=x, y=5.05), **(v or {})}; q['z'] = BL.edge_z(x) + off + br * .4 - N.s * (4 + .62 * N.spec.get('head', 1.14)); N.T = T; N.pose(q, T); N.fc.draw(q, T); [setattr(N.arm[s_].o, 'hide_render', True) for s_ in 'LR']; [setattr(N.slv[s_].o, 'hide_render', True) for s_ in 'LR' if s_ in N.slv]
    def nsit(T, v, x=2.0, y=2.5, z=1.52, arms=True):
        """he sits on his bed, legs in front of him"""
        [setattr(q_.o, 'hide_render', False) for d_ in (N.arm, N.slv) for q_ in d_.values()]; q = {**B0, **dict(lL=1.50, lR=1.50, kL=.12, kR=.12, aL=.75, aR=.75, eL=.9, eR=.9, x=x, y=y, z=z), **v}; N.T = T; N.pose(q, T); N.fc.draw(q, T); return q
    def book(T, i=0, p=0.0, x=2.0, y=.55, z=3.02, tilt=.30, page_x=0.0): ALB.at((x + page_x, y, z), (tilt, 0, PI), ALK); ALB.set(i, p)
    def grab(T):
        for sd, u in (('L', 1.02), ('R', -1.02)):                            # both hands hold the book from the sides
            N.reach(sd, ALB.e.matrix_world @ Vector((-u * (AL.W + .02) if False else u * (AL.W + .02), -.9, .22)), None, pole=(0, .5, -1))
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
# ---- set A shots
def pcam(T, u, v, d, lens=50, off=(0, 0), sh=.0015, ap=0.0, roll=0.0, back=.0):
    """the camera looks straight at a place of the printed photo, d away"""
    M = ALB.e.matrix_world.to_3x3().normalized(); n = (M @ Vector((0, 0, 1))).normalized(); upv = (M @ Vector((0, 1, 0))).normalized(); q = ALB.photo(u, v); p = q + n * d - upv * back; shoot(p + M @ Vector((off[0], off[1], 0)), q, lens, sh=sh, T=T, ap=ap, on=q, roll=roll); [trk(k_, ALB.photo(*uv_)) for k_, uv_ in (('p00', (0, 0)), ('p10', (1, 0)), ('p01', (0, 1)), ('p11', (1, 1)))]
def torchlight(T, u=.5, v=.45, e=520, col=None): q = ALB.photo(u, v); s_ = Vector((.05 * math.sin(T * 2.3), .04 * math.sin(T * 1.7 + 1), 0)); lamp_to(EYE, q + Vector((.9, 1.9, 2.6)), q + s_, e); EYE.data.spot_size = math.radians(47)
FACE1 = (.615, .27)                                                                    # where his face is in photo 1
CIRC = {0: (.615, .275, .20), 1: (.80, .33, .20), 2: (.31, .13, .15), 3: (.47, .17, .20), 4: (.62, .30, .26)}
def s0(T, t, d): mood(.12, moon=.25); nsit(T, {}); book(T, 0); torchlight(T, .5, .40, 560); k = eio(seg(t, .15, d + .25)); pcam(T, lerp(.5, FACE1[0], k), lerp(.40, FACE1[1] + .02, k), lerp(4.45, 2.35, k), 50, sh=.002); hide_n(); trk('circ', ALB.photo(*CIRC[0][:2])); trk('circ2', ALB.photo(CIRC[0][0] + CIRC[0][2], CIRC[0][1]))
def hide_n(): N.root.location = (0, -900, 0)
def reader(T, m_=1, **v):
    """his face over the book, light comes from the page"""
    mood(.05, moon=.22, glow=.0); BOUNCE.data.size = 1.4; lamp_to(BOUNCE, (2.0, .15, 3.35), (2.0, 2.3, 4.7), 95); q = nsit(T, {**dict(up=-.16, w=1.0, es=1.18, pu=.72, by=.9, bt=.5, mc=-.45, gy=.45, tr=.35), **v}); return q
def s1(T, t, d): reader(T, m_=1, gx=.1 * math.sin(T * 9), o=.10 + .06 * math.sin(T * 17), by=1.0); book(T, 0, .16 * eio(seg(t, .25, d))); k = t / d; shoot(V3((2.0, -3.3, 3.75), (2.0, -2.7, 3.85), k), (2.0, 2.4, 4.62), 58, sh=.003, T=T, ap=10, on=(2.0, 1.9, 4.6))
def s2(T, t, d):
    mood(.12, moon=.25); nsit(T, {}); a, b, c = .34, LN['03'] - CUT['s2'], LN['04'] - CUT['s2']; F = [(0, a - .34, a + .02), (1, b - .36, b + .02), (2, c - .36, c + .02)]; i, p = 0, 0.0
    for k, x, y in F:
        if t >= x: i, p = k, eio(seg(t, x, y))
    if p >= 1: i, p = i + 1, 0.0
    book(T, i, p); torchlight(T, .5, .42, 560); j = i + (1 if p > .5 else 0); z_ = eio(seg(t, {1: a, 2: b, 3: c}.get(j, 0), {1: a, 2: b, 3: c}.get(j, 0) + .8)); u, v = CIRC[j][:2]; pcam(T, lerp(.5, u, .30 * z_), lerp(.44, v, .30 * z_), 4.5 - .55 * z_, 50, sh=.003, roll=.02 * math.sin(T * 1.3)); hide_n()
    trk('circ', ALB.photo(*CIRC[j][:2])); trk('circ2', ALB.photo(CIRC[j][0] + CIRC[j][2], CIRC[j][1]))
def s3(T, t, d): mood(.12, moon=.25); book(T, 3 if t < .5 else 4, eio(seg(t, .0, .5)) if t < .5 else 0.0); torchlight(T, .5, .45, 560); k = eio(seg(t, .55, d)); pcam(T, .5, lerp(.44, .60, k), lerp(4.5, 4.15, k), 50, sh=.003); trk('circ', ALB.photo(*CIRC[4][:2])); trk('circ2', ALB.photo(CIRC[4][0] + CIRC[4][2], CIRC[4][1]))
def s4(T, t, d):
    """nobody is behind you. somebody is behind you"""
    a = say('06', T); lo = seg(t, .28, .40); cr = eio(seg(t, .45, 1.05)); reader(T, gx=-.75 * eio(seg(t, .50, .70)), gy=.45 - .35 * eio(seg(t, .5, .7)), yaw=-.10 * eio(seg(t, .7, 1.0)), tr=.5, pu=.66, up=-.16 + .10 * eio(seg(t, .5, .8)), o=.12); book(T, 4); FACEL.data.size = 1.2; lamp_to(FACEL, (-.9, .3, 4.3), (.6, 3.4, 5.6), 9 * lo + 75 * cr)
    tmp(dict(ry=.10, bend=.25, mid=.35, hp=10, ht=-8 - 10 * cr, lid=1 - .92 * lo * (1 - .9 * bump(abs(t - .78), .04)), jaw=3 + 16 * a, gx=.4, gy=-.3, hs=.98), T, V3((.35, 4.6, 5.0), (.72, 3.25, 4.45), cr)); k = eio(t / d); shoot(V3((1.75, -3.3, 3.95), (1.45, -3.0, 4.05), k), V3((1.75, 2.4, 4.72), (1.38, 2.5, 4.92), k), 47, sh=.003, T=T, ap=9, on=(2.0, 1.9, 4.6))
def s5(T, t, d):
    mood(.55, moon=1.0, glow=.6); a, b = say('07', T), say('08', T); j = 1 - math.exp(-t * 16); s_ = math.sin(T * 61); fl = seg(t, 0, .9); nsit(T, dict(z=1.62 + .55 * math.sin(PI * seg(t, .02, .5)), aL=2.7 * j, aR=2.7 * j, sL=.5, sR=.5, eL=.2, eR=.2, up=.25, yaw=-.35 * j, w=1.2, es=1.3, pu=.5, by=1.2, bt=.6, mc=-.2, o=.2 + 1.0 * j, mw=1.15, wv=.0, tr=.8 * j, sq=-.10 * math.exp(-t * 5), pp=.5 * math.exp(-t * 4)))
    ALB.at((2.4 + 1.9 * fl, .4 - 1.2 * fl, 3.1 + 5.2 * fl - 4.4 * fl * fl), (.3 - 5.2 * fl, 1.2 * fl, PI + 2.0 * fl), ALK); ALB.set(4, 0); tmp(dict(ry=.18, bend=.10, mid=.05, hp=-4, ht=6 * s_ * .3, lid=-.75 * j, lidlow=-.5 * j, jaw=12 + 30 * j, eye=1.32, hs=1.0 + .10 * math.exp(-t * 6), tr=.7), T, (-.42 - .2 * j, 2.7, 5.05 + .35 * math.sin(PI * seg(t, 0, .45)))); tarm('L', (-2.05, 1.9, 6.0 + .06 * s_), (-.25, -.1, 1), (0, -1, .1), (-3.9, 2.9, 4.4), 1.25); tarm('R', (.72, 1.9, 6.35 - .06 * s_), (.25, -.1, 1), (0, -1, .1), (1.2, 3.6, 5.2), 1.25)
    p = V3((.75, -6.6, 4.5), (.75, -5.9, 4.6), eout(seg(t, 0, .35))); shoot(p, (.62, 2.6, 4.85), 37, sh=.012 * math.exp(-t * 2.2) + .003, T=T * 1.6, ap=6, on=(1.2, 2.2, 5)); RG.set((.6, 2.6, 5), p, 260, 420, 90, side=1, kc=(.86, .92, 1.0))
def s6(T, t, d):
    """it is not what it looks like"""
    mood(.55, moon=1.0, glow=.6); a = say('09', T); w = math.sin(T * 21); nsit(T, dict(x=3.15, y=1.7, ry=.55, yaw=-.65, aL=.6, aR=.6, eL=1.8, eR=1.8, up=.10, w=1.1, es=1.2, pu=.7, by=1.0, bt=.6, mc=-.5, o=.12, tr=.3)); tmp(dict(ry=.35, bend=.22, mid=.30, hp=8, ht=9 * math.sin(T * 7.5), lid=.04, jaw=6 + 24 * a, eye=1.18, gx=.35, gy=-.2), T, (-.55, 2.9, 5.05 + .08 * math.sin(T * 15)))
    tarm('L', (-1.75 + .28 * w, 1.05, 4.55), (-.10 + .22 * w, -.15, 1), (.1, -1, .15), (-3.5, 2.0, 3.6), 1.15); tarm('R', (.62 - .28 * w, 1.0, 4.45), (.10 - .22 * w, -.15, 1), (-.1, -1, .15), (1.5, 2.5, 3.5), 1.15); p = V3((.55, -5.2, 4.35), (.35, -4.6, 4.45), t / d); shoot(p, (-.10, 2.6, 4.75), 36, sh=.003, T=T, ap=8, on=(-.4, 2.2, 5)); RG.set((-.4, 2.6, 5), p, 240, 420, 90, side=1, kc=(.86, .92, 1.0))
def s6b(T, t, d):
    """a very long finger points at the first photo"""
    mood(.14, moon=.35); book(T, 1); torchlight(T, .5, .42, 600); dv = ein(seg(t, .40, d + .05)); tap = .10 * abs(math.sin(PI * seg(t, .10, .40) * 2)); q = ALB.photo(.97, .40, .10 + tap); hand_to(HANDS[1], q + Vector((-.54, .06, .42 + .3 * dv)) - Vector((.9, 0, 0)) * dv, (1.0, -.10, -.42), (0, -.4, -1), .52); ND[1].set([(-3.4, 1.4, 4.9), (-1.6, 1.1, 4.2), q + Vector((-.54, .06, .42 + .3 * dv)) - Vector((.9, 0, 0)) * dv], .10, .07); pcam(T, .5, .44, 4.45 - 1.7 * dv, 50, sh=.002)
def dark(T, t, k=1.0, scare=0.0):
    """many eyes and long black fingers at the open window"""
    for i, (e, y, z, x, ph) in enumerate(EYS):
        break                                                                           # the loose eyes are gone: they belong to THE MANY now
        on = eio(seg(t, .55 + .05 * i, .75 + .05 * i)) * k; bl = 1 - bump(abs(((T * .8 + ph) % 2.6) - 1.3), .05); go = eio(seg(scare, .02 * i, .35 + .03 * i)); e.location = (x + 14 * go, y + (y - 2.5) * 1.6 * go, z - .4 * go) if on > .02 and go < .98 else (0, -900, 0); e.rotation_euler = (0, 0, .12 * math.sin(T * 1.6 + ph)); e.scale = (1, 1 + .35 * scare, max(.05, on * bl * (1 + .6 * scare)))
    for i, o in enumerate(FING):
        c = eio(seg(t, .75 + .12 * i, 1.35 + .12 * i)) * k; go = ein(seg(scare, .03 * i, .4 + .03 * i)); y = .95 + .78 * i; hand_to(o, (8.35 + .9 * (1 - c) + 5 * go, y, 3.9 - 1.5 * (1 - c) + .10 * math.sin(T * 5 + i)), (-.92, .10 * math.sin(T * 3 + i), -.42 - .25 * c + .1 * math.sin(T * 6 + 2 * i)), (-.3, 0, -1), .95 + .15 * (i % 2))
def guard(T, reach=0.0, **kw):
    """he stands between the bed and the window"""
    tmp({**dict(ry=yaw_to(-1, .25), bend=.30, mid=.42, hp=18, ht=-6, lid=.30, jaw=5, gy=-.35), **kw}, T, kw.pop('at', (3.9, 3.35, 6.2)) if False else GAT[0])
GAT = [(3.95, 3.6, 6.35)]
def s10(T, t, d):
    """TONIGHT. The photo: a long arm over the sleeping boy. The truth: the arm is a shield"""
    t = max(0.0, t - HOLD); mood(.42, moon=1.0, glow=.5); nsleep(T); sash(1); GAT[0] = (4.05, 3.7, 6.35); tr_ = eio(seg(t, .55, 1.05)); guard(T, ry=yaw_to(-1, .30) + 2.75 * tr_ * 0 , hy=-165 * tr_, lid=.30 - .22 * tr_, jaw=5 + 4 * tr_); tarm('L', (1.35, 3.35, 4.75), (-1, .20, -.35), (0, 0, -1), (2.6, 2.6, 6.1), 1.25); tarm('R', (3.35, 5.05, 4.95), (-1, .1, -.30), (0, 0, -1), (4.6, 5.3, 6.1), 1.25) if False else None
    tb = LN['23'] - CUT['s10'] - HOLD + (VL['23']['words'][-1]['start'] if VL else 1.0); li = bump(t - tb - .03, .05) * (t > tb - .06) + .7 * bump(t - tb - .30, .07) * (t > tb + .16) + .25 * bump(t - tb - .62, .10); ey = [eio(seg(t, .78 + .052 * k_, .90 + .052 * k_)) for k_ in (9, 11, 4, 2, 13, 1, 7, 5, 14, 3, 8, 0, 12, 6, 10)]; gr = eout(seg(t, tb - .04, tb + .30)); sn = eio(seg(t, tb - .02, tb + .06)); mood(.42 + .30 * li, moon=1.0 + 2.2 * li, glow=.5)
    many(T, (11.35 - .30 * eio(seg(t, .5, 2.4)) + .03 * math.sin(T * 2), 4.45, 6.62 + .05 * math.sin(T * 3)), L=9 + 46 * gr + 190 * li, B=160 + 700 * gr + 2600 * li, at=(6.6, 3.0, 4.0), glow=.42 - .30 * gr, rz=.50, tilt=.05 * math.sin(T * 1.7) + .07 * gr, k=.58, eyes=ey, smile=gr, open=.06 + .36 * gr, target=V3((2.4, 4.4, 4.6), (-1.0, -4.3, 5.0), sn), blink=.6)
    [setattr(o, 'location', (0, -900, 0)) for o in FING]; e = eio(seg(t, .30, 1.35)); p = V3((-1.55, -3.9, 5.2), (-1.0, -4.3, 5.0), e); l = V3((2.35, 4.4, 4.85), (6.3, 3.0, 5.55), e); shoot(p, l, 40 - 7 * e, sh=.002, T=T, ap=6 - 3 * e, on=V3((2.4, 4.4, 4.6), (9.6, 4.3, 6.0), eio(seg(t, .55, 1.15)))); RG.set((3.2, 3.8, 5.5), p, 120, 520, 40, side=-1, kc=(.80, .88, 1.0), rc=(.55, .74, 1.0)); trk('circ', bone('eyeball.L'))
def s10b(T, t, d):
    """NOT THIS ONE"""
    a = say('13', T); t1 = LN['13'] + VL['13']['words'][-1]['end'] - CUT['s10b'] + .10 if VL else 1.9; ro = eout(seg(t, t1, t1 + .10)) * (1 - eio(seg(t, d - .22, d))); up = eio(seg(t, .02, .75)); li = bump(t - .10, .10) * (t > .10) + .8 * bump(t - t1, .16) * (t > t1) + .5 * bump(t - t1 - .32, .10) * (t > t1 + .32)
    mood(.22 + .5 * li, moon=1.0 + 3.0 * li, glow=.5); nsleep(T, dict(yaw=-.62, tilt=.16)); sash(1); dark(T, 9, 1.0, scare=1.15 * seg(t, t1 + .02, t1 + .70)); k9 = eio(seg(t, .30, 1.7)); many(T, (10.75 + .25 * k9, 2.75, 6.85 + .05 * math.sin(T * 3)), L=105 + 230 * li, B=1300 + 2600 * li, glow=.16, rz=.02, k=.57, eyes=1.0, smile=1.0 - .9 * k9, open=.40 - .3 * k9, target=(5.2, 3.1, 5.2 + 2.2 * up), blink=.4); [setattr(o, 'location', (0, -900, 0)) for o in FING]; at = V3((5.0, 3.1, 4.9), (5.15, 3.1, 7.0), up); tu = eio(seg(t, t1 - .16, t1 + .02)) * (1 - .6 * eio(seg(t, d - .35, d))); tmp(dict(ry=PI / 2 - .10, bend=.10, mid=.10, hp=4 - 14 * ro, ht=3 * math.sin(T * 40) * ro, hy=66 * tu + 14 * eio(seg(t, .2, .8)), lid=.25 - .25 * ro, jaw=5 + 12 * a + 40 * ro, eye=1.0 + .25 * ro, hs=1.0 + .16 * ro, tr=.6 * ro), T, at + Vector((.5 * ro, 0, .1 * ro)))
    sp = eio(seg(t, .15, .85)); k_ = .5 * ro; tarm('R', V3((5.2, 4.2, 3.0), (5.5, 5.45 + k_, 6.3 + k_), sp), (.35, .55, .75), (1, 0, .1), (4.9, 5.4, 4.3), 1.35); tarm('L', V3((5.2, 2.0, 3.0), (5.5, .55 - k_, 6.4 + k_), sp), (.35, -.55, .75), (1, 0, .1), (4.9, .6, 4.4), 1.35)
    p = V3((-4.6, 3.9, 4.9), (-5.1, 4.0, 4.7), eio(t / d)); shoot(p, V3((4.8, 3.65, 4.9), (4.8, 3.65, 5.75), up), 28, sh=.002 + .012 * ro, T=T * (1 + ro), ap=4, on=(4.6, 3.2, 6)); lamp_to(FACEL, (11.5, 1.6, 8.6), (3.5, 3.6, 4.5), 700 + 5200 * li); FACEL.data.size = 2.4; lamp_to(WARM, (-.6, 3.6, 6.2), (2, 5, 4.4), 28)
    if t > t1 - .06:                                                                    # what they see from outside: his face, right in front of them
        [setattr(o, 'location', (0, -900, 0)) for o in FING]; MANY.park(); tmp(dict(ry=PI / 2 + .04, bend=.16, mid=.18, hp=14 + 10 * ro, ht=4 * math.sin(T * 43) * ro, lid=.30 - .95 * ro, lidlow=-.4 * ro, jaw=6 + 46 * ro, eye=1.05 + .15 * ro, hs=1.0 + .14 * ro, gy=-.1, tr=.7 * ro), T, V3((4.7, 2.5, 5.9), (5.6, 2.5, 5.75), ro)); tarm('R', (5.6, 4.35 + .2 * ro, 6.7), (.45, .30, .80), (1, 0, .1), (4.4, 5.6, 4.3), 1.45); tarm('L', (5.6, .65 - .2 * ro, 6.7), (.45, -.30, .80), (1, 0, .1), (4.4, -.6, 4.3), 1.45)
        q = t - t1; p = Vector((10.9 - .7 * eout(seg(q, 0, .15)), 2.5, 6.1)); shoot(p, (5.4, 2.5, 6.25), 30, sh=.018 * ro + .003, T=T * 2, ap=3, on=(5.6, 2.5, 6.5)); lamp_to(FACEL, (9.2, 1.0, 3.4), (5.4, 2.5, 6.8), 420 + 2600 * li); FACEL.data.size = 1.4; FACEL.data.color = (.66, .78, 1.0); RG.set((5.4, 2.5, 6.4), p, 60, 420, 20, side=-1, kc=(.6, .74, 1.0), rc=(1.0, .72, .42))
    if t > t1 + .27:                                                                    # and THE MANY runs away
        q = t - t1 - .27; TM.root.location = (0, -900, 0); arms_free(); RG.off(); fl = ein(seg(q, .20, .42)); many(T, (10.8 + 1.2 * fl, 2.62, 6.85 + .18 * eio(seg(q, .06, .20)) - 11.5 * fl), L=95 + 150 * li, B=2300, k=.57, rz=.02 * math.sin(T * 60), tilt=.035 * math.sin(T * 71), eyes=1.0, smile=1.0, open=.35, scare=1.0, target=(5.0, 2.6, 6.3), blow=.25 + .9 * fl, glow=.14); [setattr(o, 'location', (0, -900, 0)) for o in FING]
        shoot((1.2 + .7 * eout(seg(q, 0, .3)), 2.62, 5.95), (9.5, 2.62, 5.95), 31, sh=.010, T=T * 2, ap=5, on=(9.0, 2.6, 5.8)); mood(.5 + .6 * li, moon=1.4, glow=.6)
def s10c(T, t, d):
    """then he tucks him in, very carefully. The old camera takes a photo"""
    mood(.42, moon=1.0, glow=.8); pull = eio(seg(t, .15, .65)); pat = .10 * abs(math.sin(PI * 3 * seg(t, .75, 1.3))); BL.set([(2.0, 1.52, .95)], edge=4.12 + .25 * pull, T=T); q = nsleep(T, dict(mc=.55 + .3 * pull)); BL.set([(2.0, 1.52, .95)], edge=4.10 + .25 * pull, T=T); sash(0); GAT[0] = (3.35, 3.55, 5.85); look = eio(seg(t, 1.30, 1.48)); guard(T, ry=yaw_to(-1, .45), hp=20 - 10 * look, lid=.42 - .30 * look, lidlow=.25, jaw=5, ht=-10, hy=38 * look, gx=.2 * look)
    tarm('L', (2.75, 3.22, 4.62 + pat - .1 * (1 - pull)), (-.90, .28, -.34), (0, .2, -1), (4.1, 2.2, 5.6), 1.1); IC.at((-1.05, -1.1, 3.1), (0, 0, 2.6), .8); fl = bump(t - 1.52, .05) * (t > 1.52); lamp_to(FLASHL, (-1.4, -2.4, 4.6), (2.4, 4.2, 4.8), 9000 * fl); k = eio(t / d); p = V3((-1.5, -1.5, 5.1), (-1.2, -.9, 5.05), k); shoot(p, (2.35, 4.1, 4.85), 41, sh=.0015, T=T, ap=7, on=(2.1, 4.6, 4.4)); RG.set((2.6, 3.9, 5), p, 150, 420, 50, side=-1, kc=(1.0, .82, .60), rc=(.55, .74, 1.0))
def talkset(T): mood(.40, moon=.9, glow=1.1); BOUNCE.data.size = 1.6; lamp_to(BOUNCE, (1.0, -.6, 3.4), (1.6, 2.4, 4.9), 85); ALB.at((3.3, .35, 2.72), (.02, .02, PI + .35), ALK); ALB.set(0, 0)
def s11(T, t, d):
    """it was you. The whole time"""
    talkset(T); a = talk('14', T, .55, .8); b = talk('15', T, .5, .8); u = seg(t, .25, 1.75); u2 = seg(t, 1.5, d + .6); q = .5 + .5 * math.sin(T * 27); nsit(T, {**dict(x=2.0, y=2.4, ry=-.42, yaw=-.24 - .08 * eio(seg(t, 2.2, 2.8)), up=.20 + .02 * math.sin(T * 2.4), tilt=.06 + .05 * eio(seg(t, 2.3, 2.9)), aL=.55, aR=.55, eL=1.1, eR=1.1, w=.82, es=1.24, pu=1.28, gx=-.32, gy=-.36, by=.75, bt=1.0, bc=.1, lt=.35, ll=.16, mc=-.42 + .06 * q, mw=.72, blush=.75, wv=.35), **a, **b})
    TEAR.set(T, wet=.9, L=(ein(u) * .25 + .75 * u, .9 * min(1, u * 6)) if u > 0 else None, R=(.9 * u2, 1.05 * min(1, u2 * 6)) if u2 > 0 else None); k = eio(t / d); shoot(V3((-.35, -3.2, 5.2), (.05, -2.3, 5.1), k), V3((1.95, 2.3, 4.72), (1.98, 2.3, 4.80), k), 55, sh=.0015, T=T, ap=13, on=(1.8, 1.85, 4.8)); lamp_to(WARM, (-1.6, -.8, 5.8), (2, 2.2, 4.8), 46)
def sit_tm(T, **kw):
    """he sits at the side of the bed, small and shy"""
    v = {**dict(ry=1.02, bend=.34, mid=.40, hp=14, ht=5, lid=.42, lidlow=.10, jaw=5, gy=-.3, gx=.2), **kw}; at = v.pop('at', (-1.05, 1.75, 4.55)); tmp(v, T, at)
def s12(T, t, d):
    """you waved at me"""
    talkset(T); a = say('16', T); up = eio(seg(t, .30, .75)); u = seg(t, 1.25, d + .5); sit_tm(T, lid=.62 - .30 * up - .3 * bump(abs(t - .28), .05) + .05 * math.sin(T * 1.7), gy=-.75 + .65 * up, hp=22 - 12 * up, ht=9 - 3 * up + 1.2 * math.sin(T * 1.3), jaw=5 + 9 * a, eye=1.12, lidlow=.14); tarm('L', (.35, .55, 3.35), (.9, -.1, -.25), (0, 0, -1), (-1.9, .3, 3.0), 1.05); tarm('R', (.55, 1.55, 3.32), (.9, -.45, -.2), (0, 0, -1), (-.9, 2.8, 3.3), 1.05); nsit(T, dict(x=3.0, y=2.6, ry=-.95)); hide_n(); tm_tear(.75 * u, 1.0 * min(1, u * 5), 'R') if u > 0 else None
    k = eio(t / d); shoot(V3((2.7, -1.9, 5.25), (2.15, -1.35, 5.3), k), V3((-.50, 1.55, 5.35), (-.50, 1.55, 5.45), k), 45, sh=.0015, T=T, ap=12, on=(-.7, 1.4, 5.5)); lamp_to(WARM, (2.6, -.6, 5.0), (-1, 1.7, 5.4), 70); RG.set((-1, 1.7, 5.2), cam.location, 60, 420, 20, side=-1, kc=(1, .85, .65))
def s14(T, t, d):
    """the same little wave, many years later"""
    talkset(T); w = eio(seg(t, .30, .55)); g = eio(seg(t, .15, .6)); nsit(T, dict(x=2.0, y=2.4, ry=-.42, yaw=-.24, up=.20, tilt=.08 + .05 * math.sin(T * 8) * w, aL=.55, aR=.55 + 1.95 * w, eR=1.1 - .8 * w, sR=.1 + .5 * w + .45 * math.sin(T * 14) * w, eL=1.1, w=.70, es=1.22, pu=1.28, gx=-.32, gy=-.36, by=.8, bt=.75, lt=.2, ll=.22 + .12 * g, mc=-.3 + 1.2 * g, mw=.8 + .25 * g, o=.10 * g, blush=1.0)); TEAR.set(T, wet=.8, L=(.55 + .3 * t, 1.0), R=(.35 + .4 * t, 1.0))
    shoot(V3((-.25, -3.9, 5.1), (-.05, -3.5, 5.05), t / d), (2.42, 2.3, 4.72), 44, sh=.0015, T=T, ap=12, on=(1.8, 1.85, 4.8)); lamp_to(WARM, (-1.6, -.8, 5.8), (2, 2.2, 4.8), 60)
def s14b(T, t, d):
    """the hug: we see his face over the shoulder of the boy, two long bony hands land on a very small back"""
    talkset(T); ALB.park(); j = eio(seg(t, .02, .34)); hit = t - .34; h = eio(seg(t, .45, 1.0)); bh = bump(hit, .16) * (hit > 0); br = .03 * math.sin(T * 3.2) * h; [setattr(q_.o, 'hide_render', False) for d_ in (N.arm, N.slv) for q_ in d_.values()]
    kid_pose(N, T, dict(x=lerp(2.0, .42, j) - .05 * bh, y=2.35, z=1.62 + .55 * math.sin(PI * j) + br, ry=-PI / 2 + .10, lL=.35 + .5 * math.sin(PI * j), lR=.2, kL=.9, kR=.8, lean=.10, aL=1.85, aR=1.85, sL=.25, sR=.25, eL=.2, eR=.2, yaw=-.25, tilt=.14 * h, up=.10, lu=h, w=.6, mc=1.0, blush=1.0, sq=.07 * bh))
    sit_tm(T, ry=PI / 2 - .12, at=(-.98 - .30 * bh, 1.18, 5.45 - .18 * h + br), bend=.24, mid=.34, lid=.02 + .72 * eio(seg(t, .72, 1.12)), eye=1.28 - .18 * h, jaw=17 - 13 * h, hp=6 + 13 * h, ht=-3 - 9 * h, gy=-.35, gx=0, lidlow=.05 + .30 * h, hs=1.0 + .05 * bh); cl = eio(seg(t, .50, 1.05)); pt = .05 * math.sin(PI * 2 * seg(t, 1.1, d + .1))
    tarm('L', V3((1.5, -1.3, 4.3), (1.02, 1.72, 4.36 + pt), cl), V3((.2, .3, 1), (-.10, .75, -.62), cl), V3((-1, 0, 0), (-1, 0, .05), cl), V3((-.6, -1.6, 4.9), (.6, -.2, 4.3), cl), 1.08); tarm('R', V3((1.5, 5.6, 4.4), (1.02, 2.98, 3.70), cl), V3((.2, -.3, 1), (-.10, -.85, .25), cl), V3((-1, 0, 0), (-1, 0, .05), cl), V3((-.6, 5.4, 4.6), (.5, 4.5, 3.7), cl), 1.08); u = seg(t, 1.0, d + .7); tm_tear(.8 * u, 1.1 * min(1, u * 6), 'R') if u > 0 else None
    k = eio(t / d); p = V3((7.0, .6, 5.5), (6.3, .8, 5.45), k); shoot(p, V3((-.4, 1.85, 4.85), (-.5, 1.85, 5.0), k), 42, sh=.002, T=T, ap=8, on=(-.4, 2.0, 5.2)); lamp_to(WARM, (3.6, -1.6, 7.0), (-.6, 2, 5.2), 210); RG.set((-.3, 2, 5), p, 70, 420, 40, side=1, kc=(1, .85, .65), rc=(1.0, .80, .55))
def selfie(T, t, a18=0.0, a19=0.0, squeeze=1.0, granny=0.0):
    """he pulls him into the front: the same place in the picture as on the first birthday, only that he is in it now"""
    mood(.55, moon=1.0, glow=1.2); BL.set([], T=0.0); ALB.park(); s_ = squeeze
    tmp(dict(ry=yaw_to(-1, .10), bend=.16, mid=.22, hp=8 - 5 * s_, ht=-4 - 12 * s_, lid=.18 + .1 * s_, lidlow=.30 * s_, jaw=5 + 13 * a19 + 6 * s_, eye=1.12, gx=-.05, gy=-.1), T, (3.25, lerp(.55, 1.52, s_), 4.72)); tarm('R', V3((2.4, -.6, 3.4), (1.55, 4.35, 4.10), 0), (-.6, 0, -1), (0, 1, 0), (3.6, -.9, 4.2), 1.1) if False else None
def s15(T, t, d, still=None):
    """this time you are in front. Cheese"""
    t19 = LN['19'] - CUT['s15']; a, b = talk('18', T, .7), say('19', T); s_ = eio(seg(t, .25, .75)) if still is None else 1.0; selfie(T, t, 0, b, s_); q = 1 if still else eio(seg(t, t19 - .1, t19 + .15)); fl = 0 if still is not None else bump(t - (d - .20), .05) * (t > d - .20)
    N.free(); [setattr(q_.o, 'hide_render', False) for d_ in (N.arm, N.slv) for q_ in d_.values()]; kid_pose(N, T, {**dict(x=3.05, y=3.42, z=1.05, ry=yaw_to(-1, .02), aL=.2, aR=.35, eR=.6, sR=.1, tilt=.05 + .10 * s_ + .02 * math.sin(T * 3), up=.12, w=.45 + .1 * q, es=1.2, pu=1.15, by=.7, mc=1.0, o=.30 * q, mw=1.15, blush=1.0, ll=.12, gx=.1 * (1 - q), yaw=.35 * (1 - q)), **(a if q < .5 else {})}); TEAR.set(T, wet=.4, L=None, R=(.55, .7))
    g = eio(seg(t, t19 + .30, d - .30)) if still is None else 1.0; big(T, (10.4 - .9 * g, 3.12, 3.4 + 3.25 * g), yaw_to(-1, .0), pitch=.02, roll=.10 * math.sin(T * 5), S=1.5, lid=.12, eye=1.18, jaw=16, gx=0, gy=-.1); lamp_to(FACEL, (5.6, 2.4, 5.0), (9.6, 3.1, 6.5), 150 * g); FACEL.data.size = 1.6; FACEL.data.color = (1, .92, .8)
    lamp_to(FLASHL, (-3.4, 2.6, 5.7), (3.4, 2.5, 5.2), 14000 * fl + (260 if still is not None else 0)); k = eio(t / d); p = V3((-4.2, 2.6, 5.25), (-3.7, 2.6, 5.25), k) if still is None else Vector((-3.7, 2.6, 5.25)); shoot(p, (8, 2.6, 5.35), 37, sh=.002 if still is None else 0, T=T, ap=5, on=(3, 2.6, 5)); lamp_to(WARM, (-1.0, 1.0, 6.4), (3.3, 2.6, 5), 230)
def s16(T, t, d):
    """the new photo. A heart this time. And who is that in the window?"""
    mood(.16, moon=.4); book(T, 5); torchlight(T, .5, .42, 640); t20 = LN['20'] - CUT['s16']; k = eio(seg(t, 0, .9)); g = eio(seg(t, t20 + .95, t20 + 2.4)); pcam(T, .5 + .04 * g, lerp(.56, .44, k) - .19 * g, 4.75 - .35 * k - 1.9 * g, 50, sh=.002); trk('circ', ALB.photo(.50, .22)); trk('circ2', ALB.photo(.70, .22)); trk('heart', ALB.photo(.5, .55)); trk('heart2', ALB.photo(.92, .55))
def s16b(T, t, d):
    """the photo wakes up"""
    a = say('21', T); s15(T, t, d, still=1); w = eio(seg(t, .10, .35)); big(T, (9.5, 3.12, 6.65), yaw_to(-1, 0), pitch=.02, roll=.12 * math.sin(T * 9), S=1.5, lid=.10, eye=1.2, jaw=8 + 26 * a, gx=0, gy=-.15)
    if w > 0: tmp(dict(ry=yaw_to(-1, .10), bend=.16, mid=.22, hp=3, ht=-16 + 10 * w, hy=-95 * w, lid=.28 - .2 * w, lidlow=.30 * (1 - w), jaw=11, eye=1.12 + .1 * w), T, (3.25, 1.52, 4.72)); kid_pose(N, T, dict(x=3.05, y=3.42, z=1.05, ry=yaw_to(-1, .02), aL=.2, aR=.35, eR=.6, sR=.1, tilt=.15 - .05 * w, up=.12, yaw=1.0 * w, w=.55 + .5 * w, es=1.2, pu=1.15 - .3 * w, by=.7 + .4 * w, mc=1.0 - 1.3 * w, o=.30 + .10 * w, mw=1.15 - .3 * w, blush=1.0, ll=.12 * (1 - w)))
# ---- set C shots
def s8(T, t, d):
    """SCHOOL. The photo: far behind him somebody stands in the rain. The truth: a very, very long arm holds an umbrella over him"""
    t = max(0.0, t - HOLD); BT.mood(H, 'rain'); [setattr(o, 'hide_render', True) for o in CLD]; BT.lamps(H, .8); BT.windows(H, .9); wet(True); [setattr(o, 'location', (o.location.x, o.location.y, z)) for o, z in zip(PUD, PZ)]; SIGN.location = (10.5, 70.6, PV); SIGN.rotation_euler = (0, 0, .12)
    X, Y = 8.75, 70.0; hnd = eio(seg(t, 1.25, 1.6)) * (1 - eio(seg(t, 2.3, 2.6))); lu = eio(seg(t, 1.65, 1.95)) * (1 - eio(seg(t, 2.55, 2.85))); tb = eio(seg(t, 2.6, 2.9)); kid_pose(KS, T, dict(x=X, y=Y, z=PV, ry=.10 + .25 * tb, aL=.25, aR=.12 + 1.25 * hnd, eL=1.9, eR=.35, sR=.3, up=.05 + .55 * lu, yaw=-1.15 * tb, tilt=.05 * math.sin(T * 2), w=.55 + .35 * lu, es=1.12, pu=1.0, by=.4 + .6 * lu, mc=.95 - .5 * lu, o=.16 * lu, gy=.5 * lu - .1, gx=-.5 * tb, blush=.35))
    tx, ty = 6.1, 82.0; sh_ = .02 * math.sin(T * 33) * (t < 2.5); tms(T, x=tx, y=ty, z=0, ry=.10, bend=.34, mid=.42, hp=6 - 34 * tb, ht=10 * math.sin(T * .9) * .4 + 12 * tb, hy=62 * tb, lid=.34, lidlow=.12, jaw=5, gx=0, gy=-.2 + 1.0 * tb, spread=.2)
    e = eio(seg(t, .12, 1.15)); uz = 6.95 + .06 * math.sin(T * 2.1); U_ = Vector((X + .05, Y + .95, uz)); UM.at(U_, (.10, -.06 + .02 * math.sin(T * 1.7), .3), .86); g = U_ + Vector((.03, .14, -1.75)); tarm('L', g + Vector((-.12, .30, .02)), (.35, -.93, .15), (.9, .35, .1), (5, 76, 10), 1.2); sh = bone('upperarm.L'); sh = bone('upperarm.R'); [setattr(o, 'hide_render', True) for o in ARMO['R']]; [setattr(o, 'hide_render', False) for o in ARMO['L']]; ND[0].set([sh, (7.1, 79.6, 4.6), (8.5, 76.0, 3.9 + .5 * e), (9.0, 73.2, 4.0 + .3 * e), g + Vector((.05, .75, -.55)), g + Vector((-.12, .30, .02))], .21, .14); PIG.location = TM.o['head'].matrix_world @ Vector((0, _hy, _hz)); PIG.rotation_euler = (0, 0, .5 + .3 * math.sin(T * 1.3)); PIG.scale = (1.0,) * 3
    p = V3((8.30, 63.1, 2.35), (6.3, 63.3, 2.9), e); l = V3((8.05, 70.0, 2.75), (7.95, 72.5, 4.55), e); shoot(p, l, 35 - 9.5 * e, sh=.0015, T=T, ap=10 - 5 * e, on=(X, Y, 2.6)); RG.set((X, Y, 2.4), p, 150, 260, 40, side=-1, kc=(.86, .92, 1.0), rc=(1.0, .82, .55)); trk('circ', bone('head') + Vector((0, 0, 0))); trk('head', TM.o['head'].matrix_world @ Vector((0, _hy, _hz * .72))); EV['dry'] = [U_.x, U_.y, U_.z, 2.0]
_h2 = [Vector(c) for c in TM.o['head'].bound_box]; _hy, _hz = sum(c.y for c in _h2) / 8 + .05, max(c.z for c in _h2) - .02
def s9(T, t, d):
    """THE BIKE. The photo: long arms reach for him from behind. The truth: they hold his saddle, and somebody is very out of breath"""
    t = max(0.0, t - HOLD); BT.mood(H, 'day'); [setattr(o, 'hide_render', False) for o in CLD]; BT.lamps(H, 0); BT.windows(H, .12); wet(False); [setattr(o, 'hide_render', True) for o in BAG.children_recursive]
    y0 = 66 - 8.6 * t; k = .66 / .60; w1 = math.sin(T * 5.2); th = T * 9.0; bk = .62; BIKE.location = (0, y0, .02); BIKE.scale = (bk,) * 3; BIKE.rotation_euler = (.055 * w1, 0, -PI / 2 + .05 * w1); a_ = talk('11', T, .8); u = seg(t, 1.1, 1.4)
    kid_pose(KS, T, {**dict(x=.055 * w1, y=y0 + .42, z=.40 + .04 * abs(math.sin(th)), s=k, ry=.05 * w1, side=.05 * w1, lean=.16, up=.22, lL=1.15 + .32 * math.sin(th), lR=1.15 - .32 * math.sin(th), kL=1.25 - .35 * math.sin(th), kR=1.25 + .35 * math.sin(th), w=.9, es=1.15, by=.9, mc=1.0, o=.45, mw=1.15, blush=.5, yaw=.12 * math.sin(T * 2.2)), **a_}); hb = Vector((0, y0 - .52, 1.80)); KS.reach('L', hb + Vector((-.44, 0, 0)), None, pole=(-.8, .3, -.4)); KS.reach('R', hb + Vector((.44, 0, 0)), None, pole=(.8, .3, -.4))
    e = eio(seg(t, .15, 1.25)); pa = say('12', T); bob = .22 * abs(math.sin(T * 13)); tms(T, x=.0, y=y0 + 6.1, z=-.55 + bob, ry=.03 * w1, bend=1.02, mid=.85, hp=-14 - 14 * e + 7 * math.sin(T * 13), ht=7 * math.sin(T * 6.5), lid=.22, lidlow=.10, jaw=13 + 6 * math.sin(T * 13) + 9 * pa, eye=1.05, gy=-.35); legs(T); s_ = Vector((0, y0 + .74, 1.70))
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
