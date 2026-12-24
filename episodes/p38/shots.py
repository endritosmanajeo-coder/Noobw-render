# NEVER TAKE OFF YOUR SHOES (Noob W, p38): two towns face to face, about 2:20, told by Noob W. Bright and sunny.
#   python3 shots.py stills a1:0.1,a2:0.6 out.jpg [W] | render a b | none
import sys, time, os, json, math, random; sys.path.insert(0, '/home/claude/bl'); sys.path.insert(0, '/home/claude/p29')
from family import *
import cv2; from mathutils import Matrix, Vector, Euler; import air as AI, doubletown as DT
P = '/home/claude/p38'; MODE = sys.argv[1] if len(sys.argv) > 1 else 'none'; TL = json.load(open(P + '/build/timeline.json')); EV, CUT, LN, DUR = TL['events'], TL['cuts'], TL['lines'], TL['dur']; END = TL['end']; VL = json.load(open(P + '/build/voices.json'))['lines']; PI = math.pi; t0 = time.time()
W_ = 720 if MODE == 'render' else int(sys.argv[4]) if len(sys.argv) > 4 else 360; H_ = W_ * 16 // 9; _s = open('/home/claude/p29/shots.py').read(); SC = reset_scene((W_, H_), int(os.environ.get('SPP', 3))); exec(_s[_s.index("SC.render.resolution_percentage"):_s.index("import bedroom; H = ")]); SC.cycles.max_bounces = 4; SC.render.resolution_x, SC.render.resolution_y, SC.render.resolution_percentage = W_, H_, 100
exec(open(P + '/cast38.py').read()); print('cast', round(time.time() - t0, 1), flush=True); exec(open(P + '/sets38.py').read())
KIDS_ = [o for c in CAST.values() for o in [c.root] + list(c.root.children_recursive)]; _gs = {id(o) for v in GROUPS.values() for o in v}; _gn = {o.name for v in GROUPS.values() for o in v}; KOB = {k: [o for o in c.root.children_recursive if o.name not in _gn] for k, c in CAST.items()}; TOWNG = [o for k, v in GROUPS.items() if k not in ('pool', 'bed', 'shelf') for o in v]
W = DT.build(list(dict.fromkeys(KIDS_ + DG.all + TOWNG))); cam = make_cam(); cam.data.clip_end = 1e6; cam.data.clip_start = .05; GAP = DT.GAP; UM = Matrix.Translation((0, 0, GAP)) @ Matrix.Rotation(PI, 4, 'Y'); print('ready to act', round(time.time() - t0, 1), flush=True)
def seg(t, a, b): return clamp((t - a) / max(1e-6, b - a))
def eio(u): u = clamp(u); return u * u * (3 - 2 * u)
def eout(u): u = clamp(u); return 1 - (1 - u) ** 3
def ein(u): u = clamp(u); return u ** 3
def kf(t, *p):
    """soft way through points: kf(t, (t0, v0), (t1, v1), ...), v = number or tuple"""
    if t <= p[0][0]: return p[0][1]
    for (a, x), (b, y) in zip(p, p[1:]):
        if t <= b: u = eio((t - a) / max(1e-6, b - a)); return tuple(i + (j - i) * u for i, j in zip(x, y)) if isinstance(x, (tuple, list)) else x + (y - x) * u
    return p[-1][1]
B0 = dict(TN.BODY0); B0.update(TN.Face.D0); yaw_to = lambda dx, dy: math.atan2(dx, -dy); bump = lambda t, d=.35: math.exp(-t / d) if t >= 0 else 0.0; R3 = lambda x=0, y=0, z=0: Euler((x, y, z)).to_matrix().to_4x4()
def kid(ch, T, v, ex=None): q = {**B0, **v, **(ex or {})}; q['bt'] = -q.get('bt', 0); q = BL.shin(q) if hasattr(ch, 'boots') and not ch.boots['L'].get('off') else q; ch.T = T; ch.pose(q, T); ch.fc.draw(q, T); return q
def tumble(ch, T, v, pos, R, h=2.6):
    """a body that flies: pos = its middle, R = 4x4 rotation"""
    q = kid(ch, T, {**v, 'x': 0, 'y': 0, 'z': 0, 'ry': 0}); s = ch.root.scale.copy(); ch.root.matrix_basis = Matrix.Translation(pos) @ R @ Matrix.Translation((0, 0, -h * s.z)) @ Matrix.Diagonal((*s, 1)); return q
def above(ch): ch.root.matrix_basis = UM @ ch.root.matrix_basis                   # a person who lives in the town above
def flail(T, k=1.0, s=0.0, arm='LR'):
    q = dict(lL=.45 * k * math.sin(T * 11 + s), lR=.45 * k * math.sin(T * 11 + 2.6 + s), kL=.55 + .45 * k * math.sin(T * 9 + 1 + s), kR=.55 + .45 * k * math.sin(T * 9.7 + 3 + s), yaw=.18 * math.sin(T * 6 + s), tilt=.14 * math.sin(T * 7.3 + s), side=.10 * math.sin(T * 5 + s))
    for i, a in enumerate('LR'):
        if a in arm: q.update({'a' + a: 2.1 + .9 * k * math.sin(T * 13 + 2.1 * i + s), 's' + a: .35 + .35 * math.sin(T * 8.5 + 1.3 * i + s), 'e' + a: .5 + .4 * math.sin(T * 11 + i + s)})
    return q
def walk(d, step=2.3, k=1.0):
    """heavy steps: d = way already walked"""
    p = d / step * PI; a = math.sin(p); c = math.cos(p); return dict(lL=.55 * k * a, lR=-.55 * k * a, kL=.75 * k * max(0, c) ** .7, kR=.75 * k * max(0, -c) ** .7, aL=.10 - .55 * k * a, aR=.10 + .55 * k * a, eL=.35, eR=.35, bob=.10 * k * abs(c), side=.05 * k * a, twist=.06 * k * a)
def look(p, t, lens, roll=0.0, sh=0.0, T=0.0):
    p, t = Vector(p), Vector(t)
    if sh: p = p + Vector((math.sin(T * 61), math.sin(T * 47 + 1), math.sin(T * 53 + 2))) * sh
    cam.location = p; cam.rotation_euler = (t - p).to_track_quat('-Z', 'Y').to_euler(); cam.rotation_euler.rotate_axis('Z', roll); cam.data.lens = lens
def at(e, M): e.matrix_world = M
def carry(ch, i=8, off=(-1.28, -.62, .62), rot=(.35, .15, .35), s=1.0, spread=.52):
    """a pair of shoes under the arm of somebody"""
    bpy.context.view_layer.update(); M = ch.c.body.matrix_world
    for q, e in enumerate(SH[i]): at(e, M @ Matrix.Translation((off[0], off[1] + .04 * q, off[2] + spread * q)) @ R3(*rot) @ Matrix.Scale(s, 4))
def loud(k, T): u = T - LN[k]; return 0.0 if u < 0 or u > VL[k]['len'] else max([.25 + .75 * abs(math.sin((u - w['start']) / max(.05, w['end'] - w['start']) * PI)) for w in VL[k]['words'] if w['start'] - .02 <= u <= w['end']] + [0.0])
def talk_(k, T, mx=.9, mw=1.0): a = loud(k, T); return dict(o=a * mx, mw=mw * (1 - .18 * a)) if a > 0 else {}
LK_ = {n: light('AREA', (0, 0, 0), 0, size=s_, name='k_' + n) for n, s_ in (('key', 2.2), ('rim', 1.6), ('fill', 5.0))}; CK = DT.coll('kids_only', KIDS_ + DG.all); [setattr(l.light_linking, 'receiver_collection', CK) for l in LK_.values()]
def aim(l, p, t, e, c): l.location = p; l.rotation_euler = (Vector(t) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); l.data.energy = e; l.data.color = c; l.hide_render = e <= 0
def klight(tg, p, key=60, rim=240, fill=60, side=1, kc=(1, .86, .66), rc=(1, .95, .85), fc=(.72, .86, 1.0)):
    tg = Vector(tg); d = (Vector(p) - tg); d.z = 0; d.normalize(); s_ = Vector((-d.y, d.x, 0)) * side; aim(LK_['key'], tg + d * 3.2 + s_ * 3.4 + Vector((0, 0, 1.6)), tg, key, kc); aim(LK_['rim'], tg - d * 3.0 - s_ * 2.2 + Vector((0, 0, 3.6)), tg, rim, rc); aim(LK_['fill'], tg + d * 5 - s_ * 3 + Vector((0, 0, 1)), tg, fill, fc)
BOXL = light('AREA', (0, 0, 0), 0, (1, .82, .45), 1.4, name='box_glow'); SHEDL = light('POINT', SHED.matrix_world @ Vector((0, -1.4, 5.6)), 0, (1, .80, .52), .5, name='shed_l')
for m__ in D.materials:
    if m__.name.split('.')[0] not in ('pool',):
        try: m__.cycles.emission_sampling = 'NONE'
        except Exception: pass
def _patches(k):
    q = [x for x in vars(k.fc).values() if isinstance(x, F3.Patch)] + list(getattr(k.fc, 'br', []))
    for e in getattr(k.fc, 'eyes', []): q += [x for x in vars(e).values() if isinstance(x, F3.Patch)]
    return q
FACEP = [p for k in CAST.values() for p in _patches(k)]; SW = W['world']; BW = D.worlds.new('roomw'); BW.use_nodes = True; BW.node_tree.nodes['Background'].inputs[0].default_value = (.50, .58, .70, 1); BW.node_tree.nodes['Background'].inputs[1].default_value = .55
CY = SC.cycles; CY.use_fast_gi = True; CY.fast_gi_method = 'REPLACE'; CY.ao_bounces = 1; CY.ao_bounces_render = 1; CY.denoising_prefilter = 'FAST'; CY.transparent_max_bounces = 5      # soft light from the sky without real bounces: twice as fast, just as bright
for w_ in (SW, PW, BW): w_.light_settings.distance = 14.0; w_.light_settings.ao_factor = .92
SUN0 = {k: (W[k].data.energy, tuple(W[k].data.color)) for k in ('sunD', 'sunU', 'sunC')}; _vis = {}
def setup(place, kids='', *g, gold=0.0):
    """place: L = our town on the ground | U = the town above, right way up | pool | bed | shelf. kids: names like 'N DA MO'. g = groups of things. gold: late sun"""
    ks, town = set(kids.split()), place in 'LU'; g = set(g) | ({'garden'} if place == 'L' else set())
    if _vis.get('place') != place:
        DT.show(W, town); _vis['place'] = place
        if town: DT.world(W, place == 'U')
        SC.world = SW if town else PW if place == 'pool' else BW
        for ls, p_ in ((PL, 'pool'), (BLT, 'bed'), (SLT, 'shelf')): [setattr(l, 'hide_render', place != p_) for l in ls]
    for c_ in CAST.values(): c_.free(); hasattr(c_, 'boots') and c_.boots_on(True)
    for n, obs in GROUPS.items(): on = n in g or n == place; [BL.vis(o, on) for o in obs]
    for k, obs in KOB.items(): on = k in ks; [BL.vis(o, on) for o in obs]
    for p_ in FACEP:
        if not p_.on: p_.o.hide_render = True
    LU.show('LU' in ks); 'LU' in ks and [BL.vis(o, True) for o in KOB['LU']]; [BL.vis(o, 'DG' in ks) for o in DG.all]; DGB.hide_render = True
    for l in list(LK_.values()) + [BOXL, SHEDL]: l.hide_render = True
    for k in ('sunD', 'sunU', 'sunC'): e, c = SUN0[k]; W[k].data.energy = e * (1 + .10 * gold); W[k].data.color = tuple(a * (1 - gold) + b * gold for a, b in zip(c, (1, .74, .42)))
DGB = obj('dogs_boot', BL._boot(BM, True, False), (0, -.28, -.02), (0, 0, PI / 2), DG.mouth); DGB.scale = (.8, .8, .8)
exec(open(P + '/scenes.py').read()); [W[c].objects.link(o) for o in dict.fromkeys(TOWNG + [DGB]) for c in ('cLp', 'cUp') if o.name not in W[c].objects]; SHOTS = [(k, globals()['s_' + k]) for k in CUT if 's_' + k in globals()]; print('ready', round(time.time() - t0, 1), flush=True)
def pose_(T):
    n, f = [q for q in SHOTS if CUT[q[0]] <= T + 1e-6][-1]; A = f(T, T - CUT[n], DUR[n]) or {}; bpy.context.view_layer.update(); return n, A
def finish_(T, A, rgb, dist, C_):
    A = dict(A); mode = A.get('mode', 'day'); p = A.get('post', {}); fr = int(round(T * 24)); hz = A.get('haze', {})
    if mode == 'day': return DT.grade(DT.haze(rgb, dist, C_, **hz), fr, **p)
    if mode == 'room': return DT.grade(rgb, fr, **{'gain': 1.25, 'sat': 1.15, **p})
    if mode == 'water': im = DT.haze(rgb, dist, C_, near=7, far=18, k=.80, col=(.04, .50, .62), low=(.04, .50, .62)); return DT.grade(im, fr, **{'gain': 1.12, 'sat': 1.30, 'warm': .03, **p})
    if mode == 'dream':
        im = DT.haze(rgb, dist, C_, near=20, far=160, k=.55, col=(1.05, .90, .72), low=(1.10, .92, .70)); y = DT.grade(im, fr, **{'gain': 1.6, 'sat': 1.06, 'warm': -.045, 'bloom': .16, 'vignette': 0.0, **p}).astype(np.float32); h, w = y.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); r = np.hypot((xx / w - .5) * 1.25, (yy / h - .5) * 1.15); a = (np.clip((r - .47) / .30, 0, 1) ** 2 * .80)[..., None]; return np.clip(y * (1 - a) + np.array((214, 240, 255), np.float32) * a, 0, 255).astype(np.uint8)
    if mode == 'scope':
        y = DT.grade(DT.haze(rgb, dist, C_, near=8, far=60, k=.25), fr, **{'gain': 1.35, **p}).astype(np.float32); h, w = y.shape[:2]; l = (y @ np.array((.12, .60, .28), np.float32))[..., None]; y = (l * .86 + y * .14) * np.array((.60, .90, 1.06), np.float32); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); r = np.hypot(xx - w * .5, yy - h * .42) / (w * .60); y *= (1 - .55 * np.clip(r, 0, 1) ** 5)[..., None]; a = np.clip((1.0 - r) * w * .12, 0, 1)[..., None]; ring = np.exp(-((r - 1.02) / .018) ** 2)[..., None]; return np.clip(y * a + (1 - a) * np.array((14, 18, 26), np.float32) + ring * np.array((40, 110, 170), np.float32) * (1 - a), 0, 255).astype(np.uint8)
def frame(T, out=None):
    t1 = time.time(); n, A = pose_(T); t2 = time.time(); rgb, dist = AI.grab(SC); t3 = time.time(); im = finish_(T, A, rgb, dist, AI.camera(cam, SC)); print(f'{n} {T:.3f} set {t2 - t1:.1f} render {t3 - t2:.1f} air {time.time() - t3:.1f} mean {im.mean():.0f}', flush=True); return im
if MODE == 'window':                                                             # the view out of his bedroom window
    SC.render.resolution_x, SC.render.resolution_y = 640, 760; setup('L', ''); look((8, -62, 14), (0, 10, 62), 25); bpy.context.view_layer.update(); rgb, dist = AI.grab(SC); cv2.imwrite(P + '/build/window.png', DT.grade(DT.haze(rgb, dist, AI.camera(cam, SC)), 0, vignette=0.0))
if MODE == 'stills':
    import traceback
    def safe(T):
        try: return frame(T)
        except Exception: traceback.print_exc(); return np.zeros((H_, W_, 3), np.uint8)
    ims = [safe(round((CUT[q.split(':')[0]] + float(q.split(':')[1])) * 24) / 24) for q in sys.argv[2].split(',')]; c = min(len(ims), int(os.environ.get('COLS', 6))); ims += [np.zeros_like(ims[0])] * (-len(ims) % c); cv2.imwrite(sys.argv[3], np.vstack([np.hstack(ims[i:i + c]) for i in range(0, len(ims), c)]), [cv2.IMWRITE_JPEG_QUALITY, 88])
if __name__ == '__main__' and MODE == 'render':                              # python3 shots.py render A B : slow moments: every second picture is made from its neighbours, but only where that is safe
    import between as BT
    import subprocess
    FR = '/dev/shm/p38/fr'; ARC = P + '/out/arc'; os.makedirs(FR, exist_ok=True); os.makedirs(ARC, exist_ok=True); SC.cycles.samples = int(os.environ.get('SPP', 2)); KS = list(CUT); FB_ = [round(CUT[q] * 24) for q in KS] + [round(END * 24)]; name = lambda i: f'{FR}/g_{i:04d}.jpg'; A_, B_ = int(sys.argv[2]), int(sys.argv[3]); LIM = float(os.environ.get('LIM', .165))
    def real(i): t1 = time.time(); n, A = pose_(i / 24); C_ = AI.camera(cam, SC); rgb, dist = AI.grab(SC); return i, n, A, rgb, dist, C_, time.time() - t1
    def save(i, im): cv2.imwrite(name(i) + '.tmp.jpg', im, [cv2.IMWRITE_JPEG_QUALITY, 97]); os.replace(name(i) + '.tmp.jpg', name(i))
    def pack(k, a, b):
        """a finished shot goes to the disk as one small file, its pictures (in memory) are deleted"""
        if not all(os.path.exists(name(j)) for j in range(a, b)): return False
        o = f'{ARC}/{k}.mkv'; subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '24', '-start_number', str(a), '-i', FR + '/g_%04d.jpg', '-frames:v', str(b - a), '-vf', 'scale=in_range=pc:in_color_matrix=bt601:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv444p', '-c:v', 'libx264', '-preset', 'medium', '-crf', '14', '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', o + '.tmp.mkv'], check=True)
        n = int(subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', o + '.tmp.mkv'], capture_output=True, text=True).stdout.strip() or 0)
        if n != b - a: print('PACK PROBLEM', k, n, b - a, flush=True); return False
        os.replace(o + '.tmp.mkv', o); [os.remove(name(j)) for j in range(a, b)]; print(f'PACKED {k} {b - a} pictures {os.path.getsize(o) / 1e6:.1f} MB', flush=True); return True
    for k_, a0, b0 in zip(KS, FB_[:-1], FB_[1:]):
        a, b = max(a0, A_), min(b0, B_); prev = None; i = a; bad = 0
        if a >= b or os.path.exists(f'{ARC}/{k_}.mkv'): continue
        while i < b:
            if os.path.exists(name(i)) and prev is None and all(os.path.exists(name(j)) for j in range(i, min(b, i + 3))): i += 1; continue
            t1 = time.time()
            if prev is None: r = real(i); save(i, finish_(i / 24, r[2], r[3], r[4], r[5])); prev = r; print(f'{r[1]} {i} real {time.time() - t1:.1f}', flush=True); i += 1; continue
            if i + 1 < b and bad < 3:
                n, A = pose_(i / 24); C_ = AI.camera(cam, SC); A = dict(A); r = real(i + 1); m, d = BT.mid((prev[3], prev[4]), (r[3], r[4]))
                if BT.mid.score <= LIM: im = finish_(i / 24, A, m, d, C_); how = f'made {BT.mid.score:.3f}'; bad = 0
                else: q = real(i); im = finish_(i / 24, q[2], q[3], q[4], q[5]); how = f'REAL {BT.mid.score:.3f}'; bad += 1
                save(i, im); save(i + 1, finish_((i + 1) / 24, r[2], r[3], r[4], r[5])); prev = r; print(f'{r[1]} {i} {i + 1} {how} {time.time() - t1:.1f}', flush=True); i += 2; continue
            r = real(i); save(i, finish_(i / 24, r[2], r[3], r[4], r[5])); prev = r; bad = bad + 1 if bad < 14 else 0; print(f'{r[1]} {i} real {time.time() - t1:.1f}', flush=True); i += 1
        pack(k_, a0, b0)
    print('PART DONE', flush=True)
