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
