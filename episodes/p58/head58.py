# SCARY STORIES UNDER THE BED (p58, 1 Jan 2027). All our monsters sit under his bed with one torch and tell scary stories about US.
#   python3 shots.py stills 3,4 | render 3 8 | events | list        env: PCT, SPP, FR=.15,.5,.85, PRE=FAST, LIST, OUT, RANGE
import sys, time, os, json; sys.path[:0] = ['/home/claude/bl', '/home/claude/p29', '/home/claude/p58']
from family import *; import soundfile as sf
P = '/home/claude/p58'; MODE = sys.argv[1] if len(sys.argv) > 1 else 'stills'; SET = 'A'; TL = json.load(open(P + '/build/timeline.json')) if os.path.exists(P + '/build/timeline.json') else dict(cuts=dict(s0=0.0), lines={}, end=1.0); CUT, LN = TL['cuts'], TL['lines']; END = TL['end']; INDOOR = True; VL = json.load(open(P + '/build/voices.json'))['lines'] if os.path.exists(P + '/build/voices.json') else {}
_s = open('/home/claude/p29/shots.py').read(); W_, H_ = 720, 1280; t0 = time.time(); SC = reset_scene((W_, H_), int(os.environ.get('SPP', 4))); exec(_s[_s.index("SC.render.resolution_percentage"):_s.index("import bedroom; H = ")]); SC.cycles.max_bounces = 4
import bmesh, newkid as NK, face3d as F3, bedroom; from boneman import T_, S_, R_, look as lookm; import flesh as FL, colossus as CO, lidless as LL, manyface as MF, teller as TE_, machine as MC; MC.OUT = P + '/build/'; PI = math.pi; H = bedroom.build(); print('room', round(time.time() - t0, 1), flush=True)
ROOM0 = [o_ for o_ in D.objects if o_.type in ('MESH', 'CURVE')]; N = NK.make_kid(2, 'w'); MO = make_mom(); F3.upgrade(MO); BL = Blanket()
RG = TN.Rig(); RG.only(list(N.root.children_recursive) + list(MO.root.children_recursive)); cam = make_cam(); EV = dict(foc=6.0, ap=0.0); TRK = {}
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
def on_head(ch, dx=.0, dy=-.05, z=1.24, tilt=.18, k=1.0): return ch.neck.matrix_world @ Matrix.Translation((dx, dy, z)) @ Matrix.Rotation(tilt, 4, 'Y') @ Matrix.Diagonal((k, k, k, 1))
def kid_pose(ch, T, v): q = {**B0, **v}; ch.T = T; ch.pose(q, T); ch.fc.draw(q, T); return q
def fin_materials():
    for m_ in D.materials:
        try: m_.cycles.emission_sampling = 'NONE'
        except Exception: pass
def depth_out():
    VL_ = SC.view_layers[0]; VL_.use_pass_z = True; ng = D.node_groups.new('comp', 'CompositorNodeTree'); SC.compositing_node_group = ng; rl = ng.nodes.new('CompositorNodeRLayers'); fo = ng.nodes.new('CompositorNodeOutputFile'); od = f'{P}/out/' + ('z' if MODE in ('render', 'list', 'film') and os.environ.get('OUT', 'fr') == 'fr' else 'zst') + '/'; os.makedirs(od, exist_ok=True); fo.directory = od; fo.file_name = 'z_'
    try: fo.format.color_depth = '16'
    except Exception as e: print('16 bit', e)
    for c_ in ('DWAA', 'ZIP'):
        try: fo.format.exr_codec = c_; break
        except Exception as e: print('codec', str(e)[:200])
    fo.file_output_items.new('FLOAT', 'Depth'); ng.links.new(rl.outputs['Depth'], fo.inputs[0]); ng.interface.new_socket(name='Image', in_out='OUTPUT', socket_type='NodeSocketColor'); go = ng.nodes.new('NodeGroupOutput'); ng.links.new(rl.outputs['Image'], go.inputs[0])
