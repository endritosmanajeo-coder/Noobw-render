# air.py - 23 Dec 2026: real air for finished pictures: a sea of clouds you can fly through, street fog with lamp glow, lightning inside the clouds, rain, and Blender's own colours.
#   Blender renders the clean picture (no volumes), then C (air.c) walks along every ray and adds the air in linear light, in front of and behind everything.
#   import air; A = air.Air()
#   rgb, dist = air.grab(scene); lin = A.render(rgb, dist, air.camera(cam, scene), T, lamps=[...], movers=[...], flash=0, rain=.6); cv2.imwrite('x.jpg', air.grade(lin))
import ctypes as C, os, re, subprocess, time
import numpy as np
_d = os.path.dirname(os.path.abspath(__file__)); _so = _d + '/_air.so'; _c = _d + '/air.c'
if not os.path.exists(_so) or os.path.getmtime(_so) < os.path.getmtime(_c): subprocess.check_call(['gcc', '-O3', '-march=native', '-ffast-math', '-fopenmp', '-shared', '-fPIC', '-o', _so + '.tmp', _c, '-lm']); os.replace(_so + '.tmp', _so)
_L = C.CDLL(_so); FAR = 9e4; NMV = 24
_body = re.sub(r'//[^\n]*', '', re.search(r'typedef struct \{(.*?)\} Par;', open(_c).read(), re.S).group(1))
_F = [(m.group(1), int(m.group(2) or 1)) for st in re.findall(r'float ([^;]*);', _body) for m in re.finditer(r'(\w+)(?:\[(\d+)\])?', re.sub(r'\s', '', st).replace(',', ' '))]
class Par(C.Structure): _fields_ = [(n, C.c_float * k if k > 1 else C.c_float) for n, k in _F]
fp = np.ctypeslib.ndpointer(np.float32, flags='C')
_L.noise_make.argtypes = [C.c_int]; _L.noise_info.argtypes = [fp]; _L.light_make.argtypes = [C.POINTER(Par), fp, fp]; _L.march.argtypes = [C.POINTER(Par), fp, fp, fp, fp, C.c_int, C.c_int, fp]; _L.slice.argtypes = [C.POINTER(Par), fp, fp, fp, fp, fp, C.c_int, C.c_int, fp]
_L.calm_.argtypes = [fp, fp, C.c_int, C.c_int, fp, fp]; _L.split.argtypes = [fp, fp, C.c_int, C.c_int, C.c_int, fp, fp, fp]; _L.join.argtypes = [C.POINTER(Par)] + [fp] * 10 + [C.c_int, C.c_int, fp, fp]; _L.refine.argtypes = [C.POINTER(Par)] + [fp] * 4 + [C.c_int, C.c_int, fp, C.c_int, C.c_int, C.c_float, C.c_float, fp, fp]; _L.refine.restype = C.c_float
_L.rain.argtypes = [C.POINTER(Par), fp, fp, C.c_int, C.c_int, fp]; _L.lut_nodes.argtypes = [fp]; _L.lut_set.argtypes = [fp]; up8 = np.ctypeslib.ndpointer(np.uint8, flags='C')
_L.finish.argtypes = [fp, C.c_int, C.c_int, fp, C.c_int, C.c_int, C.c_float, C.c_float, C.c_float, C.c_int, C.c_float, up8]
nrm = lambda v: np.asarray(v, float) / (np.linalg.norm(v) + 1e-12)
MOON = nrm((-.35, .80, .48))                                    # direction to the moon
SET = dict(
    # clouds: layer from z0 to z1; cover 1 = closed, .7 = holes; density = thickness per unit; hills, puff, wisp = strength of the valleys, the heaps and the torn edges
    z0=165, z1=215, cover=1.0, density=.75, hills=1.0, puff=1.0, wisp=1.0, soft=1.0, size=1.0, towers=1.0, wind=(3.0, 1.6, 0), boil=.8, reach=9000,
    # light: moon colour and strength, gfwd/gback/wback/glow = how light spreads in the cloud, sky = light from above, town = warm light from below around (townx, towny)
    moon=MOON, moonc=(.50, .66, .92), gfwd=.80, gback=-.25, wback=.38, glow=.40, deep=.50, inner=.22, crisp=1.0, sky=(.020, .048, .105), under=(.052, .112, .150), town=(.100, .044, .014), townx=0, towny=45, townr=140,
    haze=(.045, .085, .160), hazed=1 / 2400, hazeh=300, hazeg=.25,
    flash=0, flashp=(0, 130, 235), flashc=(.66, .78, 1.0), flashr=95, flashsee=.30, flashsil=.9, flashdark=.72,
    fog=.010, fogh=11, fogz=0, fogc=(.030, .046, .062), fogn=1.0, fogs=46, fogw=(1.2, 2.6, 0), fogr=260, lampg=.45, lampr0=.5, lampk=1.0,
    # rain 0..1, slow drizzle 0..1, rainv = wind and fall speed (units per second), camv = speed of the camera (makes the streaks lean)
    rain=0, drizzle=0, rainv=(3.0, -2.0, -36), rainc=(.10, .15, .20), raink=1.0, shutter=1 / 40, camv=(0, 0, 0))
# ---------------------------------------------------------------- from Blender
def camera(cam, scene=None):
    """camera object -> dict(o = place, R = right / up / forward, f = focal length in pixels, cx, cy, W, H)"""
    import bpy
    sc = scene or bpy.context.scene; r = sc.render; W, H = int(r.resolution_x * r.resolution_percentage / 100), int(r.resolution_y * r.resolution_percentage / 100); d = cam.data
    m = np.array(cam.evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world); R = np.stack([nrm(m[:3, 0]), nrm(m[:3, 1]), -nrm(m[:3, 2])]); big = max(W, H); wide = d.sensor_fit == 'HORIZONTAL' or (d.sensor_fit == 'AUTO' and W >= H)
    f = d.lens / d.sensor_height * H if d.sensor_fit == 'VERTICAL' else d.lens / d.sensor_width * (W if wide else H); k = W if wide else H
    return dict(o=m[:3, 3].copy(), R=R, f=float(f), cx=W / 2 - d.shift_x * k, cy=H / 2 + d.shift_y * k, W=W, H=H)
class Dist(np.ndarray):
    """distance picture that also remembers how much sky is in every pixel (.cov) and the colour of that sky (.env): edges stay smooth in front of the clouds"""
    def __array_finalize__(s, o): s.cov = getattr(o, 'cov', None); s.env = getattr(o, 'env', None)
def grab(scene=None, name='air', cam=None):
    """renders the scene as it is now -> rgb (linear, clean), distance along the ray (sky = 9e4)"""
    import bpy, OpenEXR
    sc = scene or bpy.context.scene; r = sc.render; im = r.image_settings; w = sc.world; vl = bpy.context.view_layer if bpy.context.scene == sc else sc.view_layers[0]; os.makedirs('/dev/shm/p37', exist_ok=True); f = f'/dev/shm/p37/{name}_{os.getpid()}.exr'
    old = [(o, k, getattr(o, k)) for o, k in ((r, 'filepath'), (im, 'media_type'), (im, 'file_format'), (im, 'color_depth'), (r, 'use_compositing'), (r, 'use_sequencer'), (r, 'use_file_extension'), (vl, 'use_pass_z'), (vl, 'use_pass_mist'), (vl, 'use_pass_environment'))]
    if w: old += [(w.mist_settings, k, getattr(w.mist_settings, k)) for k in ('start', 'depth', 'falloff')]; w.mist_settings.start = 1e6; w.mist_settings.depth = 1.0; w.mist_settings.falloff = 'LINEAR'   # nothing but the sky is that far: the mist picture = how much sky
    vl.use_pass_z = vl.use_pass_mist = vl.use_pass_environment = True; im.media_type = 'MULTI_LAYER_IMAGE'; im.file_format = 'OPEN_EXR_MULTILAYER'; im.color_depth = '32'; im.exr_codec = 'NONE'; r.use_compositing = r.use_sequencer = False; r.use_file_extension = False; r.filepath = f
    try: bpy.ops.render.render(write_still=True, scene=sc.name)
    finally: [setattr(o, k, v) for o, k, v in old[1:2] + old[:1] + old[2:]]
    P = {}
    with OpenEXR.File(f, separate_channels=True) as x:
        for p in x.parts:
            for k, c in p.channels.items(): P[k.split('.', 1)[1]] = np.array(c.pixels, np.float32)
    os.remove(f); st = lambda n: np.stack([P[f'{n}.{c}'] for c in 'RGB'], -1); rgb = np.ascontiguousarray(st('Combined')); cm = camera(cam or sc.camera, sc); H, W = rgb.shape[:2]
    X = (np.arange(W, dtype=np.float32) + .5 - cm['cx']) / cm['f']; Y = (np.arange(H, dtype=np.float32) + .5 - cm['cy']) / cm['f']; d = P['Depth.Z']; d = np.where(d > FAR * .5, FAR, d * np.sqrt(1 + X[None] ** 2 + Y[:, None] ** 2)).astype(np.float32).view(Dist)     # Cycles gives planar z, we need the way along the ray
    d.cov = np.clip(P['Mist.Z'], 0, 1); d.env = np.ascontiguousarray(st('Environment')); return rgb, d
# ---------------------------------------------------------------- the air
def look(pos, at, lens=35.0, W=720, H=1280, roll=0.0):
    """a camera without Blender (for tests): place, a point to look at, lens in mm (36 mm film on the long side)"""
    p = np.array(pos, float); f = nrm(np.array(at, float) - p); r = np.cross(f, (0, 0, 1.0)); r = nrm(r) if np.linalg.norm(r) > 1e-6 else np.array((1.0, 0, 0)); u = np.cross(r, f); c, s = np.cos(roll), np.sin(roll)
    return dict(o=p, R=np.stack([r * c + u * s, u * c - r * s, f]), f=lens / 36 * max(W, H), cx=W / 2, cy=H / 2, W=W, H=H)
def lamp(pos, col=(1, .54, .19), power=1.0, r=24, cone=(64, 34), d=(0, 0, -1), omni=.30, soft=.6):
    """a lamp in the fog: place, colour, power (0 = off), how far its halo goes, light cone (outer, inner angle; None = shines to all sides), direction, omni = share that shines everywhere"""
    a, b = (180, 179) if cone is None else cone; return dict(pos=pos, col=col, power=power, r=r, cone=(a, b), d=d, omni=1.0 if cone is None else omni, soft=soft)
def mover(a, b=None, r=4.0, rb=None, v=None, push=.85, gap=None, skin=.7, drag=None, swirl=None):
    """a ball (a) or a capsule (a to b) that pushes the clouds away. v = its speed (units per second): the cloud gets dragged along; skin = shreds of cloud that stay hanging on it"""
    return dict(a=a, b=a if b is None else b, r=r, rb=r if rb is None else rb, v=v, push=push, gap=gap, skin=skin, drag=drag, swirl=swirl)
def _movers(L):
    M = np.zeros((max(1, len(L)), NMV), np.float32)
    for i, m in enumerate(L):
        m = m if isinstance(m, dict) else mover(*m); m = {**mover(m.get('a', (0, 0, 0))), **m}; a, b = np.array(m['a'], float), np.array(m['b'], float); v = np.zeros(3) if m['v'] is None else np.array(m['v'], float); sp = np.linalg.norm(v); r = max(m['r'], m['rb']); ln = np.linalg.norm(b - a)
        M[i, :3], M[i, 3:6], M[i, 6:8], M[i, 8:11] = a, b, (m['r'], m['rb']), v; M[i, 11] = m['push']; M[i, 12] = min(2.2, .25 + r * .06) if m['gap'] is None else m['gap']; M[i, 13] = m['skin']; M[i, 14] = min(44, sp * .55) if m['drag'] is None else m['drag']; M[i, 15] = .8 + min(1.6, sp * .022) if m['swirl'] is None else m['swirl']
        M[i, 16:19] = nrm(b - a) if ln > 1e-3 else nrm(v) if sp > 1e-3 else (0, 0, 1); M[i, 19] = 3 * r + 16; M[i, 20:23] = (a + b) / 2; M[i, 23] = ln / 2 + r
    return M
def _lamps(L, k):
    A = np.zeros((max(1, len(L)), 16), np.float32)
    for i, q in enumerate(L):
        q = q if isinstance(q, dict) else lamp(*q); q = {**lamp(q['pos']), **q}; c = np.cos(np.radians(q['cone'])); A[i, :3] = q['pos']; A[i, 3:6] = np.array(q['col'], float) * q['power'] * k; A[i, 6] = q['r']; A[i, 7:9] = c; A[i, 9:12] = nrm(q['d']); A[i, 12] = q['omni']; A[i, 13] = q['soft']
    return A
def flicker(t, seed=0):
    """brightness of one lightning strike t seconds after it starts: three quick flickers, then a short glow"""
    if t < 0: return 0.0
    q = np.random.default_rng(seed); s = 0.0
    for at, k, d in ((0, 1.0, .045), (.085 + q.uniform(0, .03), .55, .035), (.19 + q.uniform(0, .05), .85, .11)):
        if t >= at: s = max(s, k * np.exp(-(t - at) / d))
    return float(min(1, s))
class Air:
    def __init__(s, seed=1, step=2, fine=.40, **kw): _L.noise_make(seed); s.step = step; s.fine = fine; s.buf = None; s.set = dict(SET); s.set.update(kw)
    def par(s, cam, T, kw):
        bad = [k for k in kw if k not in SET]; assert not bad, f'air: unknown settings {bad}'; q = dict(s.set); q.update(kw); p = Par(); q.update(o=cam['o'], R=np.asarray(cam['R']).ravel(), f=cam['f'], cx=cam['cx'], cy=cam['cy'], T=T, step=s.step, nm=0, nl=0, nh=0, turn=0)
        for n, k in _F:
            if k > 1: getattr(p, n)[:] = [float(x) for x in q[n]]
            else: setattr(p, n, float(q[n]))
        return p
    def render(s, rgb, dist, cam, T, lamps=(), movers=(), log=False, **kw):
        """rgb linear HxWx3, dist = distance along the ray, cam = camera(...) or look(...), T = seconds. Settings: see SET. -> linear HxWx3 with the air in it"""
        import cv2
        t0 = time.time(); H, W = rgb.shape[:2]; p = s.par(cam, T, kw); st = s.step; w, h = (W + st - 1) // st, (H + st - 1) // st; mv, la = _movers(movers), _lamps(lamps, 1.0); p.nm, p.nl = len(movers), len(lamps); p.turn = (round(T * 24) * .61803) % 1
        cov, env = getattr(dist, 'cov', None), getattr(dist, 'env', None); D = np.ascontiguousarray(dist, np.float32).view(np.ndarray); rgb = np.ascontiguousarray(rgb, np.float32); cov = (D > FAR * .5).astype(np.float32) if cov is None else np.ascontiguousarray(cov, np.float32); cv2.sepFilter2D(cov, -1, np.float32((.25, .5, .25)), np.float32((.25, .5, .25)), cov);  env = rgb * cov[..., None] if env is None else np.ascontiguousarray(env, np.float32)
        dg = np.empty((H, W), np.float32); a = np.empty((h, w), np.float32); b = np.empty((h, w), np.float32); lo = np.empty((10, h, w), np.float32); out = np.empty((H, W, 3), np.float32); _L.split(D, cov, W, H, st, dg, a, b); t1 = time.time()
        _L.light_make(p, mv, la); t2 = time.time(); _L.march(p, mv, la, a, b, w, h, lo); _L.calm_(a, b, w, h, lo, np.empty_like(lo)); t3 = time.time(); sil = np.zeros((h, w), np.float32)
        if p.flash > .002:
            X = ((np.arange(w) + .5) * st - p.cx) / p.f; Y = (p.cy - (np.arange(h) + .5) * st) / p.f; R = np.asarray(cam['R'], np.float32); dz = (R[2, 2] + X[None] * R[0, 2] + Y[:, None] * R[1, 2]) / np.sqrt(1 + X[None] ** 2 + Y[:, None] ** 2); z = cam['o'][2] + dz * b; geo = b < FAR * .5; m = (geo & (z > p.z0 + .1 * (p.z1 - p.z0))).astype(np.float32); k = (~geo | (m > 0)).astype(np.float32); sg = .010 * w + .5; q = cv2.GaussianBlur(k, (0, 0), sg); m = cv2.GaussianBlur(m, (0, 0), sg) / np.maximum(q, 1e-3) * np.minimum(1, q * 20); sil = np.clip((m - .12) / .7, 0, 1); sil = (sil * sil * (3 - 2 * sil)).astype(np.float32)
        n = H * W
        if s.buf is None or len(s.buf) != 15 * n: s.buf = np.zeros(15 * n, np.float32)
        wt = np.zeros((h + 3) // 4 * ((w + 3) // 4) + 1, np.float32); used = _L.refine(p, mv, la, dg, cov, W, H, lo, w, h, .035, s.fine, s.buf[5 * n:], wt) if st == 2 and s.fine > 0 else 0.0; t5 = time.time()
        _L.join(p, rgb, env, cov, dg, a, b, lo, sil, s.buf[5 * n:], wt, W, H, out, s.buf[:5 * n]); t4 = time.time(); _L.rain(p, la, dg, W, H, out); s.lo = lo
        if log: print(f'air: light {t2 - t1:.3f} march {t3 - t2:.3f} fine {t5 - t3:.3f} ({used * 100:.0f}%) join {t4 - t5:.3f} rain {time.time() - t4:.3f} all {time.time() - t0:.3f} s', flush=True)
        return out
# ---------------------------------------------------------------- colours
_lut = [None]
def lut(look='AgX - Punchy', view='AgX', display='sRGB'):
    """fills the colour table from the OpenColorIO config that Blender itself uses"""
    if _lut[0] == (look, view, display): return
    import bpy, PyOpenColorIO as O
    c = O.Config.CreateFromFile(os.path.join(bpy.utils.resource_path('LOCAL'), 'datafiles', 'colormanagement', 'config.ocio')); g = O.GroupTransform(); src = 'Linear Rec.709'
    if look and look != 'None': dst = c.getLook(look).getProcessSpace(); g.appendTransform(O.LookTransform(src=src, dst=dst, looks=look)); src = dst
    g.appendTransform(O.DisplayViewTransform(src=src, display=display, view=view, looksBypass=bool(look and look != 'None'))); n = np.empty(65, np.float32); _L.lut_nodes(n); t = np.stack(np.meshgrid(n, n, n, indexing='ij'), -1).reshape(-1, 3).astype(np.float32).copy(); c.getProcessor(g).getDefaultCPUProcessor().applyRGB(t); _L.lut_set(np.ascontiguousarray(t)); _lut[0] = (look, view, display)
def grade(lin, frame=0, bloom=.07, vignette=.16, grain=.7, gain=1.0, film=True):
    """linear picture -> 8 bit picture (blue, green, red) for cv2.imwrite. film=False: nothing but Blender's AgX Punchy"""
    import cv2
    lut(); lin = np.ascontiguousarray(lin, np.float32); H, W = lin.shape[:2]; out = np.empty((H, W, 3), np.uint8)
    if not film: _L.finish(lin, W, H, np.zeros((1, 1, 3), np.float32), 1, 1, 0, 0, 0, 0, gain, out); return out
    w, h = W // 4, H // 4; q = cv2.resize(np.minimum(lin, 14.0), (w, h), interpolation=cv2.INTER_AREA); e = cv2.resize(q, (w // 4, h // 4), interpolation=cv2.INTER_AREA); k = W / 720; g = .5 * cv2.GaussianBlur(q, (0, 0), 1.9 * k) + cv2.resize(.32 * cv2.GaussianBlur(e, (0, 0), 1.9 * k) + .18 * cv2.GaussianBlur(e, (0, 0), 6.0 * k), (w, h), interpolation=cv2.INTER_CUBIC)
    _L.finish(lin, W, H, np.ascontiguousarray(g, np.float32), w, h, bloom, vignette, grain, int(frame), gain, out); return out
